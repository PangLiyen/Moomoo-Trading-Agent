#!/usr/bin/env python3
"""Verify a ledger's hash chain. Prints the report as JSON.

Run:  python3 tools/verify_chain.py                     # logs/decisions_live.jsonl
      python3 tools/verify_chain.py --ledger /tmp/x/ledger.jsonl
Exit 0 intact, 1 broken (the report carries the reason and record number).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.ledger import Ledger  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default="logs/decisions_live.jsonl")
    args = ap.parse_args()
    report = Ledger(Path(args.ledger)).verify_report()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report.get("intact") else 1


if __name__ == "__main__":
    raise SystemExit(main())