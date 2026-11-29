# Fixtures — an offline decision cycle a judge can run

These files let `run_cycle.py` execute one complete cycle with **no broker
account, no credentials and no network**. They are committed so the demo is
reproducible from a clean clone.

| File | What it is |
|---|---|
| `bars/live_<SYM>_2026-11-13.json` | 5-minute bars for the 2026-11-13 session, through the 15:50 bar, sliced from `analysis/archive/bars_US_<SYM>_full.json`; real market data (76 bars per symbol) |
| `account.json` | The competition paper account shape at its configured $100,000 starting equity, flat |
| `positions.json` | `{}` — no positions |
| `orders.json` | An empty order list with `captured_at_et` 15:49:55 ET, five seconds before the cycle clock |
| `quotes.json` | A book per symbol **derived** from the 15:50 bar close: bid = close − $0.01, ask = close + $0.01, `book_age_seconds` pinned to 5 |
| `cycle.json` | The clock the demo runs at: `2026-11-13 15:50:00` ET |

**Why 11-13, and why 15:50.** The demo is meant to show the same shape the
live record has: the regime gate passing, and the refusals coming from the
entry conditions. Of the five archived sessions, only 11-13 closes with SPY
above its SMA60 (753.44 vs 751.91); 11-16 through 11-19 all close below it, so
a close cycle there blocks at the regime gate before evaluating any symbol.
15:50 is also the flat-by cycle, so the run writes a `session_coverage` record.

The quote file is a stand-in, not a captured broker book: no book capture for
that date was committed. It is labelled as derived here so nothing on a slide
or in a report can mistake it for a live quote. Everything else — bars,
account shape, the bar labels, the RTH boundary — is real data from the
committed archive.

Rebuild with `python3 tools/make_fixtures.py`. The cycle is deterministic:
same inputs and the same pinned code commit give the same records. The genesis
record pins the commit, so the fixture ledger's tip changes when the
repository does.

Why a cycle and not a backtest: a backtest is a research artifact; the cycle
is the thing the submission claims, namely that the decision path runs
end-to-end on disk inputs and writes an evaluable record.