#!/usr/bin/env python3
"""Derive the findings register's closing count from its own tables.

The register's closing line ("stands at **40**") is a number a person typed,
and it was typed wrong twice before. This checker recomputes it instead:
distinct IDs with a table row, less the rows the register records as a
confirmation rather than a defect. The register has 41 rows and one
confirmation (N22), so the claim is 40. Exit 1 if the prose disagrees.

Run:  python3 tools/check_register.py [--register docs/AUDIT_FINDINGS.md]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from register_count import read_findings  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", default=str(ROOT / "docs" / "AUDIT_FINDINGS.md"))
    args = ap.parse_args()

    f = read_findings(Path(args.register))
    if f is None:
        print(f"register not found: {args.register}")
        return 1
    derived = f["total"] - len(f["confirmations"])
    ok = f["prose_total"] == derived
    print(json.dumps({
        "rows": f["total"],
        "n_series": f["n_ids"],
        "p_series": f["p_ids"],
        "confirmations": f["confirmations"],
        "findings": derived,
        "closing_line": f["prose_total"],
        "ok": ok,
    }))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())