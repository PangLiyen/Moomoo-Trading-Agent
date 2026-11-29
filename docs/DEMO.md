# Demo — one command, then what it shows

```
./tools/demo.sh
```

No broker account, no credentials, no network. It runs one full decision
cycle on the committed fixtures (`fixtures/`, clock pinned to 2026-11-13
15:50 ET), prints the decision, rebuilds the dashboard from that cycle's
ledger, and verifies the chain. Everything lands in a temporary directory;
the repository is not modified. `DEMO_KEEP=1 ./tools/demo.sh` keeps it.

Expected features of the output: a `SESSION 2026-11-13 regular` line,
`REGIME ... -> OK`, five `no setup` verdicts naming the failing conditions,
`OBSERVE-ONLY` as the reason entries are disabled, `COVERAGE COVERED: 1 of 1
slots`, and a chain report with `"intact": true`.

**Why the fixture clock is 11-13 15:50 and not 11-19 or 11-23.** The point of
the fixture is to exercise the refusal path the live record actually took: on
2026-11-23 SPY traded above its SMA60 all session, so the regime gate passed
and every refusal came from the entry conditions. Of the five archived
sessions (11-13..19), only 11-13 closes with SPY above SMA60; 11-16 through
11-19 close below it, so a close cycle on any of those blocks at the regime
gate with no symbol evaluated. Within 11-13 the clock is 15:50 because that is
the flat-by cycle, which is what writes the `session_coverage` record. The one
way the fixture differs from a live 11-23 mid-session cycle is that the entry
window has closed, so `within_entry_window` is false as well as
`dislocated_below_sma20` and `ask_below_threshold`; the output names all three
rather than masking it.

The live record is bigger than the fixture cycle:
`python3 tools/verify_chain.py` → 152 records spanning 2026-11-20 and 11-23;
`python3 tools/build_dashboard.py --ledger logs/decisions_live.jsonl --out
reports/dashboard.html` → the six-panel page.

---

## What worked

**The chain.** 152 records, tip `a57b9f3c…`, verification intact. Edit one
byte anywhere and verification names the record (`engine/ledger.py:verify`).
What it does not prove — that a record was true when written — is stated in
the module docstring rather than overclaimed.

**The account guard.** The cycle refuses unless `acc_id 5832647`, the exact
title, and `account_type 2` all match the broker's own response
(`engine/account.py`). It exists because an agent once chose a plausible wrong
paper account and reported a $1,000,000 balance as the competition's.

**The refusal path.** On 2026-11-23 every one of 65 signals was refused with
its failing conditions recorded, and the engine placed zero orders while
observe-only was on. Refusals are written with the same ceremony as
executions.

**The foreign-order record and its reconciliation.** At 10:52:29 ET on
2026-11-23 two MU orders appeared that no ledger record can account for
(empty `text`, `order_trade_time_type: 2`). The 10:52 cycle could not have
seen them — its order list was read at 10:47:56, before the orders existed.
The next snapshot, at 10:56:58, found them; the cycle was not run, and the
chain recorded `HALT` with `reason_code: UNATTRIBUTED_ORDERS` (seq 59). The
record says plainly that detection was the operator, not the engine
(`engine_detected: false`), and that the gate would have refused at
`assert_no_foreign_activity` before any proposal. The cash reconciles to the
penny:

```
balance 99,990.765 -> 99,285.720   delta 705.045 = 1 x 704.055 + 0.99 fee
total_asset          99,990.765 -> 99,989.845   delta -0.92 = -0.99 fee + 0.07 mark
```

Source: `docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md`, ledger seq 59.

## What failed, and why — our errors, by finding

**The ATR scale error** *(unnumbered; `docs/API_CAPABILITIES.md` §3d, the
"earlier ~$7 figure was wrong by 3-70x" note)*. The first cost table priced a
5-minute strategy with a **daily-scale** ATR20, overstating expected edge by
3–70×. Caught by computing the per-bar ATR directly; the corrected values are
in the same section.

**The non-causal outlier filter** *(unnumbered in the register;
`docs/AUDIT_2026-11-21.md` §5; regression test
`tests/test_outlier_filter_is_causal.py`)*. The bad-tick filter read bars
*after* the bar being judged — a filter that used the future to clean the past.
Fixed to a trailing window; the audit names it as one of three "correct in
isolation, starved by its caller" defects.

**The circular measurement — N28** *(`docs/AUDIT_FINDINGS.md`)*. The signal
rate was counted using the same condition it was measuring: the counter only
counted bars that already passed the tick-up test. The funnel numbers were
therefore a description of the filter, not of the market. Every affected
report is listed in the register.

**The one-bar lag — N33**. `engine/bars.py` treated the bar label as an
opening time when the feed's labels are closing times, so the live path
refused the newest final bar on every cycle and computed indicators one bar
behind the decision. Its regression test encoded the same wrong reading, so
the suite passed while the defect stood. Fixed by close-label semantics; the
live 11-23 half of the record is labelled as lagged (`N36`).

**The backtest/live divergence — N35**. The analysis scripts and the engine
selected bars independently and agreed in the backtest **by coincidence**.
Fixed with `tests/test_bar_selection_equivalence.py`, which runs both paths
over the same archive and asserts admission and signal equality separately.

**The liveness gap — N38**. Every guard in the engine is a conditional a
*running* cycle evaluates. `kill_switch.max_cycle_gap_seconds` is a safety
bound measured by a cycle; with a flat book even that is silent. Nothing
asserts a cycle *should* have started. On 2026-11-23 the cadence stopped at
12:59 ET and no cycle ever ran again: 13 of 29 expected slots, 7 gaps, the
longest 10,260 s. The `session_coverage` record is the audit of that absence;
the remedy is an external scheduler, which was not built.

**The foreign writer — N34 and the 11-23 incident**. A second actor placed
untagged orders in the competition account (an ANT round trip on 11-20, the
MU pair on 11-23). Detection is the `text` tag plus `order_trade_time_type: 1`
on our orders; the engine halts on anything it cannot attribute. What remains
open is that the 11-20 ANT entry's origin cannot be proven from any chain —
the ledger holds neither leg — so attribution excludes it rather than guessing
(`analysis/agent_attribution.py`).

**The register count.** 41 is the table rows (38 N-series, 3 P-series); 40 is
the same set less N22, which the register records as a confirmation, not a
defect. The dashboard counts rows, so it prints 41. `python3
tools/check_register.py` derives both from the file and exits 1 if the closing
line disagrees, so neither number is hand-maintained.

## What the dashboard adds

`reports/dashboard.html` is generated from records only. Two properties are
deliberate: a series is **cut** wherever a `session_coverage` record lists a
gap — the 11-23 equity and d_atr lines are seven segments, not one line across
the 12:59–15:50 hole — and a failed chain verification renders the failure
and **no panel at all**. Six tests assert on the generated HTML
(`tests/test_dashboard.py`).