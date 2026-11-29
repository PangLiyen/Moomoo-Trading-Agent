# SUBMISSION — the six required items, and how to check each

Nothing on this page is aspirational. Every command was run from a clean clone
on 2026-11-29 and its observed result is quoted.

## The six items

| # | Required item | File | How to check it |
|---|---|---|---|
| 1 | **Presentation deck** | `deck/moomoo_agent_deck.pdf` (rendered), `deck/moomoo_agent_deck.pptx` (editable), source `deck/build_deck.py` | Open the PDF on GitHub — it previews. Numbers on every slide trace to a ledger record or a committed doc, cited in the speaker notes. |
| 2 | **Runnable package** | The repository; `requirements.txt`; fixtures in `fixtures/` | Install and run, below. No broker credentials, no network after install. |
| 3 | **Strategy explanation** | `docs/STRATEGY.md` — specification, §6 invalidation conditions, and three addenda (invalidation report 11-21, spec corrections 11-21, entry-price correction 11-24) | Read §2–§6. `docs/DDQ.md` answers the due-diligence questions. |
| 4 | **Risk limits, enforced** | `config/risk_limits.yaml`; refused at load if a limit is missing (`engine/config.py`); enforced by `engine/risk_gate.py` | `python3 -m pytest tests/test_risk_gate.py tests/test_config_fails_closed.py -q`. The gate may tighten a proposal, never loosen it, and asserts that. |
| 5 | **Log of trading decisions** | `logs/decisions_live.jsonl` — 152 records, SHA-256 chained. Format: `docs/DECISION_LOG_SCHEMA.md` | `python3 tools/verify_chain.py` |
| 6 | **Trade fills and results** | `docs/RESULTS.md` — zero strategy trades, with the pre-registered reason; the probe fills that do exist; engine P&L $0.00 against account equity; the train/test failure | Read it. The supporting data is in `analysis/` and the ledger. |
| — | **Demo** (supporting) | `tools/demo.sh`, walkthrough in `docs/DEMO.md` | `./tools/demo.sh` |

## The commands, in order

All four work from a fresh clone with no environment variables set.

```sh
# 1. install (the only step that needs the network)
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# 2. the test suite
python3 -m pytest tests/ -q
# -> 322 passed

# 3. verify the decision ledger
python3 tools/verify_chain.py
# -> {"intact": true, "records": 152, "tip": "a57b9f3c98d0...", ...}; exit 0

# 4. one full cycle offline, then dashboard, then chain check
./tools/demo.sh
```

`./tools/demo.sh` uses the committed fixtures under `fixtures/` — real bars for
the 2026-11-13 session sliced from `analysis/archive/`, a synthetic account
snapshot for 5832647, and quotes derived from that session's 15:50 close and
labelled as derived (`fixtures/README.md`). It prints:

```
REGIME SPY 753.44 vs SMA60 751.9132 -> OK
OBSERVE-ONLY  entries disabled: no demonstrated edge on train or test, gross or net; holdout observation only
... five symbols: no setup (dislocated_below_sma20, ask_below_threshold, ...)
COVERAGE COVERED: 1 of 1 slots, 0 gap(s), longest 0s
ledger: 14 records, intact=True, tip=<16 hex chars>...
```

and exits 0. This is the shape of the live 2026-11-23 record — regime passing,
every refusal coming from the entry conditions — with one difference the
output states itself: the fixture cycle is at 15:50, so `within_entry_window`
is also false. The fixture ledger's tip depends on the commit hash pinned in
its genesis record, so it changes when the repository does; the live ledger's
152 records and their tip do not. Output goes to a temporary directory;
`DEMO_KEEP=1` keeps it.

## Regenerate the dashboard

```sh
python3 tools/build_dashboard.py --ledger logs/decisions_live.jsonl --out reports/dashboard.html
```

Writes one self-contained HTML file (no scripts, no external requests, no
network). On an unchanged ledger the only thing that differs between runs is
the embedded "verified at" timestamp. On the live ledger it renders six panels
across 152 records and **cuts every series at the seven recorded coverage
gaps** — the 2026-11-23 equity and d_atr lines are seven segments, not one
line drawn across the 12:59–15:50 hole. If chain verification fails it renders
the failure and no panel at all. Exit code 1 on a failed chain. Six tests
assert on the generated HTML (`tests/test_dashboard.py`).

## What a judge can and cannot run

**Can run, offline:** the test suite, chain verification, a complete decision
cycle on fixtures, the dashboard generator, every analysis script in
`analysis/` that reads the committed archive.

**Cannot run:** live cycles against the broker. That needs an authenticated
Moomoo session and account 5832647, which a judge does not have. The
"runnable" claim above is therefore about the offline path, and it has been
verified from a clean clone — the commands and their observed output are at
the top of this file.

## Honest ledger

- Zero strategy orders. The strategy failed its own pre-registered tests
  before trading began. `docs/RESULTS.md` §1.
- 13 observe-only cycles on 2026-11-23; 65 signals, 65 refusals, each with
  failing conditions recorded. `docs/RESULTS.md` §1.
- The only orders in the account are the 2026-11-20 capability probes
  (`docs/API_CAPABILITIES.md`) and a foreign MU pair placed by an unidentified
  actor (`docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md`).
- No cloud runtime, no schedule. Never deployed to Cloud Agents; no Forward
  Mode schedule was ever created. The cadence is a human action (N38).
- Sessions after 2026-11-23 were not run; the gap is recorded in the chain
  (seq 152), and the dashboard draws it.
- `Claude outputs/` existed in history from `0a91ffc`; removed from the tree
  on 2026-11-29; history not rewritten, because the ledger pins commit SHAs.