# Results — fills, P&L, and the test that ended the strategy

Every number here is traceable to a ledger record or a committed document.
The cited file and section is given next to each claim. Nothing on this page
describes a trade the engine did not make.

**The headline is a refusal.** The strategy was pre-registered, measured,
found edgeless out of sample, and invalidated on its own conditions before any
engine order was placed. It placed none. Account P&L exists; engine P&L is
zero.

---

## 1. Strategy trades: zero

- Orders placed by the engine: **0**. The live ledger (`logs/decisions_live.jsonl`,
  152 records) contains no `execute` record, no fill record with an engine
  `order_id`, and no exit record.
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

## 2. The fills that do exist — capability probes, not trades

On 2026-11-20 the Session 00 probe placed five orders under its own `S00-`
tags to measure the API (`docs/SESSION_00_PROBE.md`). Two of ours filled:
`3128953` bought 1 SPY at 715.83; `3128956` sold 1 SPY at 715.655. The rest
were cancelled or left to expire. What they measured:

| Fact measured | Value | Source |
|---|---|---|
| Commission per filled order | **$0.99**, reserved in `hold` at submission as limit + 0.99 (two exact hits) | `docs/API_CAPABILITIES.md` §Commission |
| Sell-side implied fee | **$1.00** — cash delta on the sell leg implied 1.0000 against a 0.99 reservation | `engine/executor.py` `implied_fee` docstring |
| Aggressive limit fill price | **prevailing market, not the limit** — buy limit 716.75 filled 715.83; sell limit 715.30 filled 715.655 | `docs/API_CAPABILITIES.md` §Fill price |
| Stop order types | **none exist** — `order_type` enum is `{1: Limit, 3: Market}` | `docs/API_CAPABILITIES.md` §Order types |
| Cancel confirmation | **none in the response** — only an order-id echo; status must be polled (`status == 5`) | `AGENTS.md` §4; `docs/API_CAPABILITIES.md` |

**Probe cost, all of it:** two filled orders × $0.99 = $1.98 in fees, plus
$0.175 of adverse price on the SPY round trip — **$2.16 realised** on a
$100,000 account (0.0022%). The account's total movement of −$3.435 across
that window also contains a $0.99 fee and a −$0.280 mark belonging to the
foreign ANT share, which are not ours (`docs/API_CAPABILITIES.md` §Commission,
cash residual table).

The 2026-11-23 MU pair (`3131737` filled 1 @ 704.055, `3131738` cancelled) is
also not ours: empty `text`, `order_trade_time_type: 2`, created 15.6 s before
and 2.3 s after our cycles with no submission record in any chain. It is the
foreign-writer incident (`docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md`).

## 3. Engine P&L against account equity

- **Engine P&L: $0.00.** No engine fill, so no engine cash effect. Attribution
  script: `analysis/agent_attribution.py` (agent equity flat at $100,000.00 at
  all 13 snapshots).
- **Account equity moved without the engine.** 99,990.76 at 09:41 ET →
  99,991.54 at 12:59 ET, on a manually held 1-share MU position plus the
  residual probe fees. At the close the residual between account and
  engine-only equity was −$8.46; the dashboard's panel (a) prints the series
  and the residual per snapshot.
- **The MU position is separated, not counted.** It is outside the universe,
  excluded from the sizing basis (`equity_basis_for_sizing` on every
  `account_snapshot`), and it was never traded by the engine.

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