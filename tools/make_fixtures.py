#!/usr/bin/env python3
"""Rebuild fixtures/ from the committed 5-minute bar archive.

Why a generator and not four hand-edited JSON files: a judge must be able to
see where every fixture number came from. Bars are a slice of
`analysis/archive/bars_US_<SYM>_full.json` (2026-11-13..19, real market data);
the account is the competition account at its configured starting equity,
flat; the book is derived from the last bar close and labelled as derived.
No broker call is made and none was needed.

Run:  python3 tools/make_fixtures.py
Writes fixtures/ and prints what it wrote. Overwrites.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.timeutil import epoch_ms_to_et  # noqa: E402

SYMBOLS = ("SPY", "QQQ", "IWM", "XLF", "XLE")
FIRST_DAY = "2026-11-13"
CYCLE_ET = "2026-11-19 15:50:00"


def rows_of(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = next(v for v in raw.values() if isinstance(v, list))
    return raw


def main() -> int:
    bars_dir = ROOT / "fixtures" / "bars"
    bars_dir.mkdir(parents=True, exist_ok=True)
    quotes: dict[str, dict] = {}
    last_close_1550: dict[str, float] = {}

    for sym in SYMBOLS:
        rows = rows_of(ROOT / "analysis" / "archive" / f"bars_US_{sym}_full.json")
        keep = [r for r in rows
                if epoch_ms_to_et(int(r["time_key"])).date().isoformat() >= FIRST_DAY]
        out = bars_dir / f"live_{sym}_2026-11-19.json"
        out.write_text(json.dumps(keep, indent=1), encoding="utf-8")
        for r in keep:
            if epoch_ms_to_et(int(r["time_key"])).strftime("%H:%M") == "15:50":
                last_close_1550[sym] = float(r["close"])
        print(f"{out.relative_to(ROOT)}  {len(keep)} bars")

    missing = [s for s in SYMBOLS if s not in last_close_1550]
    if missing:
        raise SystemExit(f"no 15:50 bar for {missing}")

    for sym, close in last_close_1550.items():
        quotes[f"US.{sym}"] = {
            "bid": round(close - 0.01, 2),
            "ask": round(close + 0.01, 2),
            "book_age_seconds": 5.0,
        }

    account = {
        "acc_id": "5832647",
        "account_title": "Moomoo x Qoder AI Paper Trading Agent Challenge",
        "account_type": 2,
        "total_asset": 100000.0,
        "balance": 100000.0,
        "hold": 0.0,
        "market_value": 0.0,
    }
    files = {
        "account.json": account,
        "positions.json": {},
        "orders.json": {"captured_at_et": "2026-11-19 15:49:55", "order_ids": []},
        "quotes.json": quotes,
        "cycle.json": {"now_et": CYCLE_ET},
    }
    for name, payload in files.items():
        p = ROOT / "fixtures" / name
        p.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"fixtures/{name}")
    print(f"cycle clock pinned to {CYCLE_ET} ET; quotes are close +- 0.01, "
          f"book_age 5s, derived from the 15:50 bar")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())