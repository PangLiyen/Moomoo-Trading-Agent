#!/usr/bin/env python3
"""Build the submission deck from one content list.

    python3 deck/build_deck.py            # writes .pptx and .html
    (then) Google Chrome --headless --print-to-pdf=deck/moomoo_agent_deck.pdf \
        --no-pdf-header-footer deck/moomoo_agent_deck.html

Every number on a slide is followed by its source in the speaker notes.
"""
from __future__ import annotations

import html
import os
import sys

SLIDES = [
    {
        "kicker": "Moomoo x Qoder AI Trading Agent Challenge",
        "title": "A trading agent that proves what it decided \u2014 and refused to trade",
        "bullets": [
            "Account 5832647 \u00b7 $100,000 \u00b7 five US ETFs \u00b7 long only",
            "Every decision is written to a SHA-256 hash-chained ledger",
            "The strategy failed its own pre-registered tests, so the engine never placed an order",
        ],
        "stat": None,
        "note": "Repo: github. Submission map: SUBMISSION.md. Result prose: docs/RESULTS.md. "
                "Ledger: logs/decisions_live.jsonl (152 records). The deck describes a system that "
                "declined to trade; there are no projected or hypothetical returns anywhere in it.",
    },
    {
        "kicker": "1 \u00b7 The strategy, pre-registered",
        "title": "A mean-reversion dip-buy, written down before it was tested",
        "bullets": [
            "5-minute RTH bars; universe SPY, QQQ, IWM, XLF, XLE; long only, no options, no margin",
            "Entry: close < SMA20 \u2212 1.5\u00b7ATR20, one up-tick, SPY above SMA60, quote \u2264 120 s, "
            "spread \u2264 0.05% of mid, 10:00\u201315:00 ET",
            "Exit: return to SMA20, stop at entry \u2212 ATR20, 60-minute time stop, flat by 15:50 ET",
            "Size = 0.35% of equity \u00f7 stop distance; quantity is computed by code, never by a model",
            "Seven invalidation conditions published in \u00a76 before testing began",
        ],
        "stat": None,
        "note": "docs/STRATEGY.md \u00a74 (signal), \u00a75 (sizing), \u00a76 (invalidation). The spec's hashes "
                "are pinned to the pre-trading commit 5748462; the two enforced values that later moved "
                "are documented as P-b in docs/AUDIT_FINDINGS.md, both toward conservatism.",
    },
    {
        "kicker": "2 \u00b7 What we measured about the broker API",
        "title": "Six facts that are not in the documentation",
        "bullets": [
            "No stop orders exist: order_type enum is {1: Limit, 3: Market} \u2014 stops are enforced in software",
            "No time-in-force input exists; records return 0, which we cannot set",
            "Commission is $0.99 per fill, reserved in hold as limit + 0.99; a sell settled at $1.00",
            "Aggressive limits fill at prevailing market: buy limit 716.75 filled 715.83, not the limit",
            "Cancel confirms nothing \u2014 poll until status 5 (about 2 s server-side)",
            "balance + market value + hold = total_asset reconciles exactly; realized_profit is null",
        ],
        "stat": None,
        "note": "docs/API_CAPABILITIES.md and docs/SESSION_00_PROBE.md. Probe fills: 3128953 bought 1 SPY "
                "@ 715.83, 3128956 sold 1 SPY @ 715.655. Fee reservation observed exactly twice; the sell "
                "leg implied 1.0000 against the 0.99 reservation (docs/RESULTS.md \u00a72).",
    },
    {
        "kicker": "3 \u00b7 The test",
        "title": "Train/test split: the strategy failed out of sample",
        "bullets": [
            "Same rule, unchanged, across a pre-registered date split",
            "A random-entry control hit 5 targets on TEST; the real rule hit 0 \u2014 worse than chance",
            "The signals are not independent draws: 9 of 14 tick-ups sit inside one 40-minute SPY/QQQ move",
        ],
        "stat": {"label": "TEST 25 signals \u00b7 0 targets (out of sample)", "value": "\u22121.21%",
                 "sub": "TRAIN: +3.18% on 202 signals, 92 targets"},
        "note": "docs/HYPOTHESIS_TESTS.md \u00a7H1 and the 2026-11-24 addendum; docs/RESULTS.md \u00a74; "
                "docs/DDQ.md A3. Net at engine sizing. The independence caveat is published with the "
                "result; sample counts overstate the evidence by a large factor.",
    },
    {
        "kicker": "4 \u00b7 The decision",
        "title": "Not deployed \u2014 invalidated on its own conditions",
        "bullets": [
            "I1 win rate: 0.0% net-positive on 22 regime-OK trades (9.6% on all 166) \u2014 TRIPPED",
            "I2 mean net: \u2212$2.32 per trade, gross also negative \u2014 TRIPPED",
            "I3 reversion: 90.9% failed to revert against 65.1% overall \u2014 TRIPPED",
            "Execution set to observe-only with the reason written in config, not in a memo",
            "The due-diligence answer on live P&L is \u201cuntested\u201d, not \u201cconfirmed\u201d",
        ],
        "stat": {"label": "Engine orders placed", "value": "0", "sub": "refusing to deploy is the output"},
        "note": "docs/STRATEGY.md \u00a76 and \u00a76a; docs/RESULTS.md \u00a71; config/risk_limits.yaml "
                "execution.observe_only with reason_text. Sample sizes 22 and 166 are above the "
                "pre-registered minimum of 15, so these are failures, not untestable conditions.",
    },
    {
        "kicker": "5 \u00b7 What the engine did",
        "title": "13 cycles, every decision chained, zero orders",
        "bullets": [
            "2026-11-23, 09:41\u201312:59 ET; every cycle NO_ACTION, all 65 signals NO_SETUP",
            "Each refusal records its failing conditions by name \u2014 refusals are written with the same "
            "ceremony as executions",
            "The ledger is append-only; verification names the exact record if one byte is altered",
        ],
        "stat": {"label": "152 records \u00b7 65 signals \u00b7 0 orders", "value": "13 / 29",
                 "sub": "coverage slots \u00b7 7 gaps \u00b7 longest 10,260 s"},
        "note": "logs/decisions_live.jsonl. Record counts by stage: 65 signal, 13 each of session_plan, "
                "data_quality, account_snapshot, account_guard, regime, cycle; 4 code_change; 1 genesis, "
                "genesis_provenance, incident, position_check, session_coverage. Coverage record is seq "
                "152, basis reconstructed. Verification: tools/verify_chain.py.",
    },
    {
        "kicker": "6 \u00b7 What failed (1/3) \u00b7 our own errors",
        "title": "Two unnumbered defects and one tautological measurement",
        "bullets": [
            "ATR scale error: a daily-scale ATR applied to 5-minute bars overstated expected edge 3\u201370\u00d7",
            "Non-causal outlier filter: the bad-tick filter read bars after the bar it was judging",
            "N28: the signal rate was computed with the very condition it measured \u2014 0 of 22 could "
            "return nothing else",
        ],
        "stat": {"label": "N28, measured correctly", "value": "35 / 57",
                 "sub": "signals removed by tick-up (61.4%)"},
        "note": "ATR: docs/API_CAPABILITIES.md \u00a73d (the \u201cearlier ~$7 figure was wrong by 3-70x\u201d "
                "note). Outlier filter: docs/AUDIT_2026-11-21.md \u00a75, regression test "
                "tests/test_outlier_filter_is_causal.py. N28: docs/AUDIT_FINDINGS.md. Neither of the "
                "first two has its own register number; that is stated rather than invented.",
    },
    {
        "kicker": "7 \u00b7 What failed (2/3)",
        "title": "A one-bar lag, a split record, and two paths that agreed by luck",
        "bullets": [
            "N33: bar labels are close times; the code read them as open times, so every live indicator "
            "was one bar behind the decision",
            "N33's own regression test encoded the same misreading \u2014 the suite passed while it stood",
            "N36: the 11-23 record must split at 11:29\u219211:44; the earlier half is lagged and may not be pooled",
            "N35: analysis and engine selected bars independently and agreed by coincidence; now one "
            "equivalence test over 41 dislocations",
        ],
        "stat": None,
        "note": "docs/AUDIT_FINDINGS.md N33, N36, N35. N35 is closed by tests/test_bar_selection_equivalence.py, "
                "which asserts admission equality and signal equality separately. The live 11-23 half "
                "before 11:44 is an observation of a lagged engine, not of the strategy.",
    },
    {
        "kicker": "8 \u00b7 What failed (3/3)",
        "title": "No liveness check, and a trade the chain cannot see",
        "bullets": [
            "N38: every guard is conditional on a cycle running; nothing asserts that a cycle should have "
            "started and did",
            "On 11-23 the cadence stopped at 12:59 ET; the 15:50 close cycle never ran. 13 of 29 expected "
            "slots",
            "The engine was flat, so nothing was lost \u2014 that is luck, not coverage",
            "N34: the 11-20 ANT round trip has neither leg in any chain; attribution excludes it rather "
            "than guessing",
        ],
        "stat": {"label": "Silence was", "value": "indistinguishable",
                 "sub": "from contentment, until a human read a clock"},
        "note": "docs/AUDIT_FINDINGS.md N38 (coverage audit engine/coverage.py, record seq 152) and N34. "
                "AUDIT_2026-11-21 \u00a75 names the pattern: controls correct in isolation, starved by their "
                "caller. The liveness remedy is an external scheduler, which was not built.",
    },
    {
        "kicker": "9 \u00b7 Integrity under live conditions",
        "title": "A foreign writer, detected and reconciled to the penny",
        "bullets": [
            "Two MU orders appeared at 10:52:29 ET on 11-23: empty text, order_trade_time_type 2 \u2014 a "
            "fingerprint our orders have never carried",
            "Our 10:52 cycle could not see them: its order list was read at 10:47:56. The next snapshot "
            "found them and the cycle was not run",
            "Chain record seq 59: HALT, UNATTRIBUTED_ORDERS. Detection was the operator, and the record "
            "says so (engine_detected: false)",
        ],
        "stat": {"label": "99,990.765 \u2212 99,285.720", "value": "705.045",
                 "sub": "= 1 \u00d7 704.055 fill + 0.99 fee"},
        "note": "docs/INCIDENT_2026-11-23_FOREIGN_WRITER.md; logs/decisions_live.jsonl seq 59; "
                "docs/RESULTS.md \u00a72. total_asset moved 99,990.765 \u2192 99,989.845 (\u22120.92 = \u22120.99 fee "
                "+ 0.07 mark). The writer is unidentified; trading remains halted.",
    },
    {
        "kicker": "10 \u00b7 The dashboard",
        "title": "The record drawn from the record \u2014 including its own holes",
        "bullets": [
            "Six panels generated from the 152 ledger records; no scripts, no external requests, no network",
            "Seven recorded coverage gaps render as seven segments; no line is drawn across 12:59\u201315:50",
            "A failed chain verification renders the failure and no panel at all",
            "Six tests assert on the generated HTML, not on the generator's intentions",
        ],
        "stat": None,
        "note": "tools/build_dashboard.py; reports/dashboard.html; tests/test_dashboard.py. Panels: equity "
                "vs engine-only equity, sessions, signals, indicators, gaps, findings register. The "
                "findings panel computes 41 rows (38 N-series, 3 P-series) against the register's closing "
                "line of 40 and prints both.",
    },
    {
        "kicker": "11 \u00b7 What is unfinished",
        "title": "Stated plainly",
        "bullets": [
            "No Cloud Agents deployment and no Forward Mode schedule were ever created \u2014 0 deployments, "
            "0 scheduled tasks, so nothing ever fired",
            "The 13 cycles were started by hand; the absence of a liveness check is finding N38",
            "Sessions after 2026-11-23 were not run; the trailing gap is in the chain, not just a commit message",
            "The MU position is unresolved and excluded from the sizing basis; trading is halted",
        ],
        "stat": None,
        "note": "docs/SCORING_PLAN.md (2026-11-29 status note); CONTEXT.md status note; docs/RESULTS.md "
                "\u00a73. \"Runnable\" in this submission means offline against committed fixtures "
                "(fixtures/), verified from a clean clone \u2014 see SUBMISSION.md.",
    },
    {
        "kicker": "12 \u00b7 What we would do next",
        "title": "Fix the perimeter before looking for an edge again",
        "bullets": [
            "Put the cadence under an external scheduler and assert liveness (the N38 remedy)",
            "Resolve the MU attribution with the operator; keep it out of the sizing basis until then",
            "If an edge ever appears: new pre-registration, new holdout, same gate \u2014 no re-tuning on the "
            "record that invalidated the last one",
            "The gate, the ledger, the coverage audit and the dashboard are reusable. The strategy is not",
        ],
        "stat": None,
        "note": "No return forecast is offered. The next step is operational, and the strategy would have "
                "to clear a fresh pre-registered test before any capital \u2014 paper or otherwise \u2014 moved.",
    },
]

NAVY = (0x10, 0x18, 0x28)
INK = (0x1d, 0x24, 0x33)
ACCENT = (0x2f, 0x7d, 0x6e)
MUTED = (0x5b, 0x64, 0x74)
BG = (0xf7, 0xf8, 0xfa)


def build_pptx(path: str) -> None:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def rgb(t):
        return RGBColor(*t)

    for i, s in enumerate(SLIDES, 1):
        slide = prs.slides.add_slide(blank)

        band = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.55))
        band.fill.solid()
        band.fill.fore_color.rgb = rgb(NAVY)
        band.line.fill.background()
        tf = band.text_frame
        tf.margin_left = Inches(0.6)
        tf.margin_top = Inches(0.08)
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = s["kicker"]
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = rgb((0xcf, 0xd6, 0xe2))
        r.font.name = "Helvetica Neue"

        title = slide.shapes.add_textbox(Inches(0.6), Inches(0.85), Inches(12.1), Inches(1.25))
        tf = title.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = s["title"]
        r.font.size = Pt(30 if len(s["title"]) < 58 else 26)
        r.font.bold = True
        r.font.color.rgb = rgb(INK)
        r.font.name = "Helvetica Neue"

        rule = slide.shapes.add_shape(1, Inches(0.62), Inches(2.05), Inches(1.6), Inches(0.045))
        rule.fill.solid()
        rule.fill.fore_color.rgb = rgb(ACCENT)
        rule.line.fill.background()

        text_w = Inches(7.6) if s["stat"] else Inches(12.0)
        body = slide.shapes.add_textbox(Inches(0.62), Inches(2.3), text_w, Inches(4.5))
        tf = body.text_frame
        tf.word_wrap = True
        for j, b in enumerate(s["bullets"]):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.space_after = Pt(12)
            r = p.add_run()
            r.text = "\u2014  " + b
            r.font.size = Pt(17)
            r.font.color.rgb = rgb(INK)
            r.font.name = "Helvetica Neue"

        if s["stat"]:
            box = slide.shapes.add_shape(1, Inches(8.65), Inches(2.45), Inches(4.05), Inches(3.0))
            box.fill.solid()
            box.fill.fore_color.rgb = rgb((0xee, 0xf2, 0xf0))
            box.line.color.rgb = rgb(ACCENT)
            box.line.width = Pt(1)
            tf = box.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.3)
            tf.margin_right = Inches(0.3)
            tf.margin_top = Inches(0.3)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = s["stat"]["label"]
            r.font.size = Pt(12)
            r.font.color.rgb = rgb(MUTED)
            r.font.name = "Helvetica Neue"
            p = tf.add_paragraph()
            p.space_before = Pt(10)
            r = p.add_run()
            r.text = s["stat"]["value"]
            r.font.size = Pt(34 if len(s["stat"]["value"]) < 12 else 24)
            r.font.bold = True
            r.font.color.rgb = rgb(ACCENT)
            r.font.name = "Helvetica Neue"
            p = tf.add_paragraph()
            p.space_before = Pt(10)
            r = p.add_run()
            r.text = s["stat"]["sub"]
            r.font.size = Pt(13)
            r.font.color.rgb = rgb(INK)
            r.font.name = "Helvetica Neue"

        foot = slide.shapes.add_textbox(Inches(0.62), Inches(7.0), Inches(12.0), Inches(0.35))
        tf = foot.text_frame
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = f"account 5832647  \u00b7  zero strategy trades  \u00b7  {i} / {len(SLIDES)}"
        r.font.size = Pt(10)
        r.font.color.rgb = rgb(MUTED)
        r.font.name = "Helvetica Neue"

        slide.notes_slide.notes_text_frame.text = "Source: " + s["note"]

    prs.save(path)


def build_html(path: str) -> None:
    esc = html.escape
    parts = []
    for i, s in enumerate(SLIDES, 1):
        stat = ""
        if s["stat"]:
            stat = (
                '<div class="stat"><div class="sl">' + esc(s["stat"]["label"]) +
                '</div><div class="sv">' + esc(s["stat"]["value"]) +
                '</div><div class="ss">' + esc(s["stat"]["sub"]) + "</div></div>"
            )
        bullets = "".join("<li>" + esc(b) + "</li>" for b in s["bullets"])
        wide = "" if s["stat"] else " wide"
        parts.append(
            '<section class="slide"><div class="band">' + esc(s["kicker"]) +
            '</div><h1>' + esc(s["title"]) + '</h1><div class="rule"></div>' +
            '<div class="body"><ul class="' + wide.strip() + '">' + bullets + "</ul>" + stat + "</div>" +
            '<div class="foot">account 5832647 &nbsp;&middot;&nbsp; zero strategy trades &nbsp;&middot;&nbsp; '
            + str(i) + " / " + str(len(SLIDES)) + "</div></section>"
        )

    doc = """<!doctype html><html><head><meta charset="utf-8"><title>Submission deck</title>
<style>
@page { size: 13.333in 7.5in; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html, body { margin: 0; padding: 0; background: #f7f8fa; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }
section.slide { width: 13.333in; height: 7.5in; position: relative; background: #f7f8fa;
  page-break-after: always; overflow: hidden; padding: 0 0.6in; }
section.slide:last-child { page-break-after: auto; }
.band { background: #101828; color: #cfd6e2; font-size: 15pt; font-weight: 700;
  height: 0.55in; display: flex; align-items: center; margin: 0 -0.6in; padding: 0 0.6in; }
h1 { font-size: 30pt; line-height: 1.15; color: #1d2433; margin: 0.3in 0 0 0; max-width: 12in; font-weight: 800; }
.rule { width: 1.6in; height: 4px; background: #2f7d6e; margin-top: 0.16in; }
.body { margin-top: 0.24in; display: flex; gap: 0.4in; }
ul { list-style: none; margin: 0; padding: 0; flex: 1 1 auto; }
ul.wide { max-width: 12in; }
li { font-size: 17pt; line-height: 1.38; color: #1d2433; margin-bottom: 13px; padding-left: 0.32in; position: relative; }
li:before { content: "\\2014"; position: absolute; left: 0; color: #2f7d6e; font-weight: 700; }
.stat { flex: 0 0 4.05in; background: #eef2f0; border: 1.5px solid #2f7d6e; padding: 0.3in;
  height: 3in; align-self: flex-start; }
.stat .sl { font-size: 12pt; color: #5b6474; }
.stat .sv { font-size: 34pt; font-weight: 800; color: #2f7d6e; margin-top: 10pt; line-height: 1.1; }
.stat .ss { font-size: 13pt; color: #1d2433; margin-top: 10pt; line-height: 1.35; }
.foot { position: absolute; bottom: 0.3in; left: 0.6in; font-size: 10pt; color: #5b6474; }
</style></head><body>""" + "".join(parts) + "</body></html>"
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    build_pptx(os.path.join(here, "moomoo_agent_deck.pptx"))
    build_html(os.path.join(here, "moomoo_agent_deck.html"))
    print("wrote", os.path.join(here, "moomoo_agent_deck.pptx"))
    print("wrote", os.path.join(here, "moomoo_agent_deck.html"))
    return 0


if __name__ == "__main__":
    sys.exit(main())