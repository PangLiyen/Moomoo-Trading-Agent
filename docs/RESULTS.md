# Results — fills, P&L, and the test that ended the strategy

Every number here is traceable to a ledger record or a committed document.
The cited file and section is given next to each claim. Nothing on this page
describes a trade the engine did not make.

**The headline is a refusal.** The strategy was pre-registered, measured,
found edgeless out of sample, and invalidated on its own conditions before any
strategy order was placed. It placed none. Account P&L exists; strategy P&L is
zero, while the engine's own submission path lost $7.23 on the API probes in
§2.

---

## 1. Strategy trades: zero

- Strategy orders placed: **0**. The live ledger (`logs/decisions_live.jsonl`,
  152 records) contains no `execute` record, no fill record with an engine
  `order_id`, and no exit record. (The 2026-11-20 probe orders are separate
  and itemised in §2.)
- Decision cycles run: **13**, 2026-11-23 09:41–12:59 ET — every cycle ended
  `NO_ACTION`; 65 signal records, all `NO_SETUP`. Evidence: `stage: cycle` /
  `stage: signal` records; dashboard panels (b) and (c).
- Why no orders: `execution.observe_only: true` with the reason recorded in
  `config/risk_limits.yaml` — "no demonstrated edge on train or test, gross or
  net; holdout observation only". The gate refused before sizing.

**The pre-registered reason.** `docs/STRATEGY.md` §6 committed to three
invalidation conditions before testing, and §6a records the outcome:

| Condition | Result | Verdict |
|---|---|---|
| I1 win rate < 40% (n ≥ 15) | 0.0% on 22 regime-OK trades; 9.6% on all 166 | **TRIPPED** |
| I2 mean realised R < 0 (n ≥ 15) | mean net −2.32/trade; gross also negative | **TRIPPED** |
| I3 failure to revert to SMA20 > 55% | 90.9% failed (regime-OK); 65.1% (all) | **TRIPPED** |

Source: `docs/STRATEGY.md` §6 and §6a. The sample sizes were adequate for I1–I3
(22 and 166 closed trades against a threshold of 15), so these are failures,
not "untestable".

## 2. The fills that do exist — capability probes, and one foreign pair

On 2026-11-20 the Session 00 probe placed five `S00-` tagged orders to measure
the API (`docs/SESSION_00_PROBE.md`); four filled and one was cancelled. In
the same window an unidentified actor placed an untagged ANT round trip
(§3c of `docs/API_CAPABILITIES.md`). Those six fills account for the whole
path from $100,000.000 to the $99,990.765 balance the first 2026-11-23 cycle
saw, exactly at the three decimals the API reports:

| Order | Side | Symbol | Price | Fee | Balance after | Ours |
|---|---|---|---|---|---|---|
| 3128921 | buy | ANT | 91.640 | 0.99 | 99,907.370 | no — untagged, time type 2 |
| 3128953 | buy | SPY | 715.830 | 0.99 | 99,190.550 | yes |
| 3128956 | sell | SPY | 715.655 | 1.00 | 99,905.205 | yes |
| 3128965 | sell | ANT | 91.625 | 1.00 | 99,995.830 | no — untagged, time type 2 |
| 3128955 | buy | SPY | 709.500 | 0.99 | 99,285.340 | yes |
| 3129367 | sell | SPY | 706.425 | 1.00 | 99,990.765 | yes |

By round trip, realised:

| Round trip | Price | Fees | Realised | Whose |
|---|---|---|---|---|
| SPY 715.830 → 715.655 | −0.175 | −1.99 | **−2.165** | ours, `S00-PROBE-001` |
| SPY 709.500 → 706.425 | −3.075 | −1.99 | **−5.065** | ours, `S00-PROBE-002` and its flatten |
| ANT 91.640 → 91.625 | −0.015 | −1.99 | **−2.005** | foreign |
| **Total** | **−3.265** | **−5.970** | **−9.235** | |

$100,000.000 − $9.235 = $99,990.765. The third decimal is real: broker cash is
reported to the half-cent, so the line-by-line sum is $9.235, which is $9.24
at cent precision — the table keeps the third decimal so the walk closes
exactly rather than rounding at every step. Fees are $5.97: three buys at $0.99 and
three sells at $1.00, the split measured in §3 of `docs/API_CAPABILITIES.md`.
The balance after the fifth fill, 99,285.340, is the same number that document
records before the flatten, which is the independent check that this table is
the same cash the broker moved.

What the fills measured: the $0.99 buy / $1.00 sell commission model; that an
aggressive limit fills at prevailing market (716.75 limit → 715.83 fill;
715.30 → 715.655; 704.85 → 706.425); that `order_type` has no stop values;
that cancel returns no status; and that the resting buy (3128955) was charged
only when it filled at 10:25:18, not when submitted.

**Correction, 2026-11-29.** An earlier version of this section counted only
the first SPY round trip and reported the probe cost as $2.16, and said
3128955 never filled. Both were wrong: 3128955 filled at 10:25:18
(`config/risk_limits.yaml`), the engine flattened it with 3129367 at 706.425
for a $5.065 loss, and the probe cost is $7.23, not $2.16.
`docs/API_CAPABILITIES.md` §3 item 3 still carries the pre-10:25 statement
("never filled"); a correction is appended there. The stale figure understated
a realised loss, which is the direction that matters.

The 2026-11-23 MU pair (`3131737` filled 1 @ 704.055, `3131738` cancelled) is
also not ours: empty `text`, `order_trade_time_type: 2`, created 15.6 s before
and 2.3 s after our cycles with no submission record in any chain. It is the
foreign-writer incident (`docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md`) and it
comes after the balance above.

## 3. P&L: strategy zero, and the engine's submission path not zero

- **Strategy P&L: $0.00.** No strategy order was ever placed. The live ledger
  (`logs/decisions_live.jsonl`) contains no execute, fill or exit record, and
  the engine refused all 65 signals (§1).
- **Probe P&L: −$7.230 realised.** The four SPY fills in §2 went through the
  engine's executor (`engine/executor.py`) under a supervised operator on
  2026-11-20, before the live ledger existed, so they left no record in it.
  $3.98 of commission and $3.25 of price, all of it a loss. The engine's own
  submission path did not cost nothing: it lost $7.23 measuring the API.
- **Foreign ANT: −$2.005.** Not ours; separated in §2, not counted in the
  engine's figure.
- **Account equity moved on its own.** 99,990.765 at 09:41 ET → 99,991.535 at
  12:59 ET, on the manually held 1-share MU position plus its mark.
- **Residual to the engine.** Engine-only equity (strategy $0.00 + probes
  −$7.23) is 99,992.77. The account is −$2.005 below that at 09:41, which is
  the ANT round trip exactly; −$1.235 below at 12:59, which is the ANT plus
  the MU position's mark. The MU position is outside the universe, excluded
  from the sizing basis (`equity_basis_for_sizing` on every
  `account_snapshot`), and was never traded by the engine.
- **What the dashboard's panel (a) plots.** It draws the account against a
  $100,000 baseline and prints residuals of −9.23 and −8.46, because the probe
  fills predate the ledger and no submission record exists for them. That
  baseline is the attribution script's blind spot — stated here rather than
  fixed in the series — not a claim that the engine cost nothing.

## 4. The train/test result

`docs/HYPOTHESIS_TESTS.md` §H1, `docs/DDQ.md` A3:

| Split | Signals | Targets hit | Net at engine sizing |
|---|---|---|---|
| TRAIN (2026-11-09..13) | 202 | 92 | **+3.18%** |
| TEST (2026-11-16..20) | 25 | **0** | **−1.21%** |

The same rule, unchanged, made money in-sample and lost money out of sample.
A random-entry control hit **5 targets on TEST to the real rule's zero**, so
on the holdout the entry signal selected worse than chance.

**The independence caveat, stated as published.** The underlying signals are
not independent draws: they cluster into a handful of price moves (e.g. 9 of
14 tick-up signals are consecutive bars inside one 40-minute SPY/QQQ move).
Sample counts overstate the evidence by a large factor; the honest sample is
closer to a handful of moves (`docs/HYPOTHESIS_TESTS.md`, Addendum 2026-11-24).

**The TRAIN-only addendum.** Measuring the tick-up condition separately
(37 dislocated, regime-OK, above-ATR-floor bars): zero net-positive signals in
either group, gross negative in both, and the passing group *worse* —
mean gross −0.395 (ticked up, n=14) vs −0.215 (did not, n=23). At 1 share
with a $1.99 round trip, net is a fee count; gross is the statistic that
describes the entries, and it is negative in both groups. Source:
`docs/HYPOTHESIS_TESTS.md`, Addendum 2026-11-24.

## 5. What this section is not

No projected returns, no hypothetical P&L, no "would have" figures presented
as results. The only money that moved is the probe cost in §2 and the manual
MU mark in §3; neither is a strategy trade. The strategy's measured result is
the invalidation table in §1, and the decision that followed from it — do not
deploy — is the output of the risk function, not a gap in it.