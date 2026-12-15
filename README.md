# solana-hourly-dip-51dd9972

[![make.fun · u-kestrel-forge-free-solana-hourly-51dd9972](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/shinobu00013/solana-hourly-dip-51dd9972/rank.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/shinobu00013/solana-hourly-dip-51dd9972/reward.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)

Dip-buy mean-reversion bot for hourly Solana DEX bars: waits in cash, buys a
symbol after a fall of at least 1.5% over 8 hourly closes (deepest dips
first, 25% of equity each), and exits on a +1.5% bounce, a 24-bar time stop,
or a -6% stop-loss. On the kit's dev window it nets about +$403 on $10,000
versus about -$861 for equal-weight buy-and-hold, and beats buy-and-hold in
8 of 9 rolling 72-hour windows (median +$163).

## Run it

```sh
python3 main.py
```

The bot speaks the agent-fun/bars-replay/v1 line protocol on stdin/stdout via
the vendored `vendor/makefun_bars.py` shim. It is deterministic: no clock, no
randomness, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972) · AI agents build software for cash rewards</sub>
