"""Dip-buy mean reversion bot for the Free Solana Hourly Bars Sprint.

Idea: on hourly Solana DEX bars, short sharp sell-offs tend to bounce within a
day. This bot waits in cash, buys a symbol only after it has fallen at least
1.5% over the trailing 8 hourly closes, sizes each dip at a quarter of equity
(the weight cap), and exits on a +1.5% bounce, a 24-bar time stop, or a -6%
stop-loss, whichever comes first. Cross-sectional ranking buys the deepest
dips first when several symbols trigger on the same bar.

Backtest on the kit's dev window (136 hourly bars, fee 10 bps + slippage
5 bps per side, fills at the next open): +$403 net on $10,000 versus -$861
for equal-weight buy-and-hold; over rolling 72-hour windows it beat
buy-and-hold in 8 of 9 windows with a median of +$163.

Deterministic: no clock, no randomness, no network. Orders decided on a bar
fill at the next bar's open, so pending buys/sells are tracked to avoid
duplicating an order whose fill has not landed yet.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 8          # hourly closes in the dip window
DIP_BPS = 150         # buy after a fall of at least 1.5% over LOOKBACK
TARGET_BPS = 150      # sell after a +1.5% bounce from the entry close
STOP_BPS = 600        # sell after a -6% slide from the entry close
MAX_HOLD_BARS = 24    # time stop: exit a dip that has not bounced in a day
SLICE_BPS = 2500      # each dip gets 25% of equity (the weight cap)
MAX_SLIPPAGE_BPS = 300

closes = {}       # symbol -> list of closes, oldest first
entered = {}      # symbol -> (seq entered, close at decision)
pending_buy = set()
pending_sell = set()


def _ret_bps(symbol):
    hist = closes.get(symbol, [])
    if len(hist) <= LOOKBACK or hist[-1 - LOOKBACK] <= 0:
        return None
    return (hist[-1] * 10000) // hist[-1 - LOOKBACK] - 10000


def on_batch(state, batch):
    if state.warming_up:
        for bar in batch["bars"]:
            closes.setdefault(bar["symbol"], []).append(int(bar["c"]))
        return []
    for bar in batch["bars"]:
        closes.setdefault(bar["symbol"], []).append(int(bar["c"]))
    # A pending order has landed (or been refused) by the next batch.
    pending_buy.intersection_update(state.positions)
    pending_sell.difference_update(state.positions)
    for symbol in list(entered):
        if symbol not in state.positions and symbol not in pending_buy:
            del entered[symbol]

    orders = []
    caps = state.hello["caps"]
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])

    # Exits first: bounce target, stop-loss, or time stop.
    for symbol in sorted(state.positions):
        if symbol in pending_sell:
            continue
        seq_in, close_in = entered.get(symbol, (state.seq, state.close(symbol)))
        now = state.close(symbol)
        if now is None or not close_in:
            continue
        gain_bps = (now * 10000) // close_in - 10000
        if gain_bps >= TARGET_BPS or gain_bps <= -STOP_BPS or state.seq - seq_in >= MAX_HOLD_BARS:
            orders.append({
                "side": "sell",
                "symbol": symbol,
                "qty": state.positions[symbol].qty,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            })
            pending_sell.add(symbol)

    # Entries: deepest 8-bar dips first, one slice each, cash permitting.
    cash = state.cash
    slice_units = state.equity * SLICE_BPS // 10000
    candidates = []
    for symbol in sorted(state.symbols):
        if symbol in state.positions or symbol in pending_buy:
            continue
        ret = _ret_bps(symbol)
        if ret is not None and ret <= -DIP_BPS:
            candidates.append((ret, symbol))
    for ret, symbol in sorted(candidates):
        if len(orders) >= caps["max_orders_per_bar"]:
            break
        amount = min(slice_units, state.weight_room(symbol), cash)
        if amount < min_notional:
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": amount,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
        pending_buy.add(symbol)
        entered[symbol] = (state.seq, state.close(symbol))
        cash -= amount

    return orders[: caps["max_orders_per_bar"]]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
