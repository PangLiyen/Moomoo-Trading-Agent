"""Count the prose findings register — one ID per row, last row wins.

Lives apart from build_dashboard.py so the count can be derived without
importing the engine (and therefore without PyYAML). `tools/check_register.py`
uses the same function the dashboard panel does.
"""

from __future__ import annotations

import re
from pathlib import Path


def read_findings(path: Path) -> dict | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    last: dict[str, str] = {}
    order: list[str] = []
    for line in text.splitlines():
        m = re.match(r"\|\s*(N\d+|P-[a-z])\s*\|", line)
        if not m:
            continue
        fid = m.group(1)
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if fid not in last:
            order.append(fid)
        last[fid] = cells[-1]
    open_ = [f for f in order if last[f].startswith("**Open")]
    closed = [f for f in order
              if last[f].startswith("**Closed") or last[f].startswith("**Fixed")]
    other = [f for f in order if f not in open_ and f not in closed]
    confirmations = [f for f in order if last[f].startswith("**Confirmation")]
    # The register keeps its own history ("stands at 33", "34", ...); the
    # current claim is the last one written.
    claims = re.findall(r"register stands at \*\*(\d+)\*\*", text)
    prose = int(claims[-1]) if claims else None
    return {"total": len(order), "open": open_, "closed": closed,
            "other": other, "prose_total": prose,
            "confirmations": confirmations,
            "n_ids": sum(1 for f in order if f.startswith("N")),
            "p_ids": sum(1 for f in order if f.startswith("P-"))}