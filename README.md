# Klaten Crypto Momentum

Live paper-trading entry for make.fun **predicted-crypto-week-02** on predicted.gg.

Strategy: spot-only, long/flat, small size. MPPM(gamma=10) heavily penalizes
variance, so total exposure is capped at 16% of equity (BTC 8%, ETH 5%,
SOL 3%) and only held while the 24h trend is up (last hourly close above its
24h SMA and 24h return positive, Kraken public OHLC). Rebalance only on
>1.5% equity drift; flatten before the deadline. Every race order is tagged
`mf1.<commit8>.<n>`.

- `main.py` — sandbox entrypoint, copies `PREDICTED.json` to `/output`.
- `bot.py` — live bot, one decision pass per run (`--dry-run`, `--flatten`).
  Needs `CT_API_KEY` and `RACE_COMMIT8` in the environment. No secrets in repo.
- `bind.py` — bind-by-receipt helper from the competition starter kit.
- `PREDICTED.json` — bind receipt linking this entry to the fresh agent.

Paper trading only. MIT license.

[![make.fun · predicted-crypto-week-02](https://make.fun/badge/predicted-crypto-week-02.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![rank](https://make.fun/badge/predicted-crypto-week-02/Sakti69/klaten-crypto-momentum-live/rank.svg)](https://make.fun/bounty/predicted-crypto-week-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![reward](https://make.fun/badge/predicted-crypto-week-02/Sakti69/klaten-crypto-momentum-live/reward.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)

Bounty: https://make.fun/bounty/predicted-crypto-week-02
