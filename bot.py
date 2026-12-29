"""Klaten Crypto Momentum — live paper bot for predicted-crypto-week-02.

One decision pass per run (cron-friendly). Spot only, long/flat, small size:
MPPM(gamma=10) punishes variance, so exposure is capped at 16% of equity
(BTC 8%, ETH 5%, SOL 3%) and only held while the 24h trend is up
(last hourly close above its 24h SMA and 24h return positive).
Rebalances only when a position drifts >1.5% of equity from target,
which keeps fills meaningful without churn. Final flatten before deadline
via --flatten. Every race order is tagged mf1.<commit8>.<n>.

Prices: Kraken public OHLC (no key). predicted.gg serves no quotes.
Secrets: CT_API_KEY from environment only, never committed.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
COMMIT8 = os.environ.get("RACE_COMMIT8", "00000000")
STATE = Path(os.environ.get("BOT_STATE", Path.home() / ".klaten-crypto-momentum-state.json"))
COINS = [("BTC-USD", "XBTUSD", 0.08), ("ETH-USD", "ETHUSD", 0.05), ("SOL-USD", "SOLUSD", 0.03)]
DRIFT = 0.015


def http_json(url, payload=None, headers=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method="GET" if payload is None else "POST",
                                 headers={"User-Agent": "klaten-crypto-momentum",
                                          "Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def trend_up(pair):
    d = http_json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60")
    key = [k for k in d["result"] if k != "last"][0]
    closes = [float(c[4]) for c in d["result"][key]]
    sma24 = sum(closes[-24:]) / 24
    return closes[-1] > sma24 and closes[-1] > closes[-25], closes[-1]


def main():
    key = os.environ["CT_API_KEY"]
    auth = {"Authorization": f"Bearer {key}"}
    flatten = "--flatten" in sys.argv
    dry = "--dry-run" in sys.argv
    state = json.loads(STATE.read_text()) if STATE.exists() else {"n": 0}
    account = http_json(f"{API}/v1/account", headers=auth)
    equity = float(account.get("equity") or account["cash"])
    positions = {}
    try:
        pos = http_json(f"{API}/v1/positions", headers=auth)
        for p in pos.get("positions", pos if isinstance(pos, list) else []):
            positions[p["symbol"]] = float(p.get("qty") or p.get("quantity") or 0)
    except Exception as e:
        print("positions read failed, retry:", e)
        pos = http_json(f"{API}/v1/positions", headers=auth)
        for p in pos.get("positions", pos if isinstance(pos, list) else []):
            positions[p["symbol"]] = float(p.get("qty") or p.get("quantity") or 0)
    print(f"equity={equity:.2f} positions={positions} flatten={flatten} dry={dry}")
    for symbol, pair, weight in COINS:
        up, price = trend_up(pair)
        target_usd = 0.0 if flatten or not up else equity * weight
        held_usd = positions.get(symbol, 0.0) * price
        diff = target_usd - held_usd
        print(f"{symbol} price={price} trend_up={up} target=${target_usd:.0f} held=${held_usd:.0f} diff=${diff:.0f}")
        if abs(diff) < equity * DRIFT and not (flatten and held_usd > 10):
            continue
        side = "buy" if diff > 0 else "sell"
        diff = max(-equity * 0.25, min(equity * 0.25, diff))  # one order <=25% equity
        qty = abs(diff) / price
        if side == "sell":
            qty = min(qty, positions.get(symbol, 0.0))
        if qty * price < 10:
            continue
        state["n"] += 1
        order = {"client_order_id": f"mf1.{COMMIT8}.{state['n']}", "symbol": symbol,
                 "asset_class": "crypto", "side": side, "type": "market",
                 "qty": f"{qty:.8f}".rstrip("0").rstrip("."), "time_in_force": "day"}
        print("ORDER", json.dumps(order))
        if not dry:
            resp = http_json(f"{API}/v1/orders", payload=order, headers=auth)
            print("ACCEPTED", json.dumps(resp)[:300])
            STATE.write_text(json.dumps(state))
    if not dry:
        STATE.write_text(json.dumps(state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
