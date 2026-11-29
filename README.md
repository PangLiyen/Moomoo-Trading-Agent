# Moomoo x Qoder AI Trading Agent Challenge — submission

A paper-trading engine for account **5832647** (Moomoo x Qoder AI Paper Trading
Agent Challenge, $100,000, long-only ETF universe), built so that every
decision it takes can be checked after the fact, and so that it refuses to act
outside the rules it was given.

## The result, first

**The strategy was invalidated on its own pre-registered conditions and was
never traded.** Zero strategy orders were placed. The engine ran 13
observe-only cycles on 2026-11-23, evaluated 65 signals, refused all of them,
and recorded every refusal in a hash-chained ledger. That is the outcome of
this project, not a gap in it: a risk process whose output is "do not deploy
this" has done its job when that is what the measurement says.

The three published invalidation conditions and the measured numbers against
them are in [docs/RESULTS.md](docs/RESULTS.md) §1 and
[docs/STRATEGY.md](docs/STRATEGY.md) §6. The short form: on the 22 signals that
cleared every filter, 0.0% were net-positive (9.6% on the unfiltered 166);
mean net per trade was −$2.32; and 90.9% of entering trades failed to revert
toward the mean against 65.1% of the signals that were not taken.

The train/test split that decided it: **+3.18% in-sample, −1.21%
out-of-sample**, with 92 targets in train and 0 in test
([docs/RESULTS.md](docs/RESULTS.md) §4, [docs/HYPOTHESIS_TESTS.md](docs/HYPOTHESIS_TESTS.md)).

## What exists

| Item | Where |
|---|---|
| Strategy, pre-committed, with 3 addenda | [docs/STRATEGY.md](docs/STRATEGY.md) |
| Enforced risk limits (single source of truth) | [config/risk_limits.yaml](config/risk_limits.yaml) |
| Decision ledger — 152 hash-chained records | [logs/decisions_live.jsonl](logs/decisions_live.jsonl) |
| Fills and results, stated plainly | [docs/RESULTS.md](docs/RESULTS.md) |
| Self-commissioned audit + findings register | [docs/AUDIT_2026-11-21.md](docs/AUDIT_2026-11-21.md), [docs/AUDIT_FINDINGS.md](docs/AUDIT_FINDINGS.md) |
| Evidence dashboard (generated from the ledger) | [reports/dashboard.html](reports/dashboard.html) |
| One-command offline demo + failure walkthrough | [tools/demo.sh](tools/demo.sh), [docs/DEMO.md](docs/DEMO.md) |
| Six-item map and judge commands | [SUBMISSION.md](SUBMISSION.md) |

## The five-minute verification

Requires Python 3.10+ and nothing else. No broker account, no credentials, no
network after install.

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 -m pytest tests/ -q                  # 322 passed
python3 tools/verify_chain.py                # {"intact": true, "records": 152, ...}
./tools/demo.sh                              # one offline cycle + dashboard + chain check
python3 tools/build_dashboard.py --ledger logs/decisions_live.jsonl --out reports/dashboard.html
```

`./tools/demo.sh` runs a full decision cycle against committed fixtures
(`fixtures/`, clock pinned to 2026-11-13 15:50 ET): regime passing, five
`no setup` verdicts on the entry conditions, observe-only, coverage 1 of 1, 14
records, chain intact. It writes to a temporary directory and leaves the
repository untouched.

## What the ledger contains — and what it does not

The 152 records cover 2026-11-20 (probe session) and 2026-11-23 (13
observe-only cycles). There are **no strategy fill records**; the only orders
that exist are the 11-20 API capability probes, documented in
[docs/API_CAPABILITIES.md](docs/API_CAPABILITIES.md), and a 1-share MU pair
placed by an unidentified second actor, whose detection and penny-exact
reconciliation are in
[docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md](docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md).
Strategy P&L is $0.00 because no strategy order was placed — but the engine's
submission path is not cost-free: the probe orders it carried lost $7.23
realised, and the account also carries $2.01 of foreign ANT loss. From
$100,000.000 to the $99,990.765 the 11-23 record opened at, every fill is
itemised to the half-cent in [docs/RESULTS.md](docs/RESULTS.md) §2–3. Account
equity moved on its own to $99,991.535 by 12:59 on the MU mark. The MU
position is still open and is excluded from the engine's sizing basis.

## What is unfinished

- **No cloud runtime and no schedule.** Nothing was deployed to Qoder Cloud
  Agents; no Forward Mode schedule was ever created, so none ever fired. The
  13 cycles were run by hand. The absence of a liveness check is itself a
  finding (N38, [docs/AUDIT_FINDINGS.md](docs/AUDIT_FINDINGS.md)).
- **The run stopped on 2026-11-23.** Sessions after that date were not run.
  The trailing gap is recorded in the chain as a `session_coverage` record
  (seq 152), not left silent.
- **The MU position is unresolved.** The writer is unidentified; trading is
  halted pending operator instruction.

## A note on repository history

An earlier draft directory, `Claude outputs/`, was tracked from commit
`0a91ffc` (2026-11-21). It has been removed from the working tree and added to
`.gitignore`. It was **not** purged from history: the ledger pins commit SHAs,
and rewriting history would invalidate every provenance record in it. Nothing
in the current tree depends on it.

## Reading order for a judge with fifteen minutes

1. This page.
2. [docs/RESULTS.md](docs/RESULTS.md) — zero trades, the fills that do exist,
   and the train/test failure.
3. `./tools/demo.sh` and [docs/DEMO.md](docs/DEMO.md) — a cycle you can run,
   then the six defects we found in ourselves, by finding number.
4. [reports/dashboard.html](reports/dashboard.html) — the record drawn from
   the record, including its own coverage holes.