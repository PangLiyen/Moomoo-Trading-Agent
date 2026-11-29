#!/bin/sh
# One-command offline demo. No broker credentials, no network.
#
#   ./tools/demo.sh
#
# 1. Runs one full cycle on the committed fixtures (market data from
#    2026-11-19 15:50 ET) and prints the decision it made.
# 2. Rebuilds the dashboard from that cycle's ledger.
# 3. Verifies the hash chain and prints the tip.
#
# Everything is written to a temporary directory; the repository is not
# modified. Run it from anywhere in the repository.
set -eu
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

NOW=$($PY -c 'import json;print(json.load(open("fixtures/cycle.json"))["now_et"])')

echo "== 1. one cycle on fixtures, clock $NOW ET"
$PY run_cycle.py \
    --now-et "$NOW" \
    --account-json fixtures/account.json \
    --positions-json fixtures/positions.json \
    --order-ids-json fixtures/orders.json \
    --quotes-json fixtures/quotes.json \
    --bars-dir fixtures/bars \
    --ledger "$WORK/ledger.jsonl" \
    --intents-out "$WORK/outbox"

echo
echo "== 2. dashboard from the cycle's ledger"
$PY tools/build_dashboard.py --ledger "$WORK/ledger.jsonl" --out "$WORK/dashboard.html"

echo
echo "== 3. chain verification"
$PY tools/verify_chain.py --ledger "$WORK/ledger.jsonl"

echo
echo "artifacts in $WORK (removed on exit); rerun with DEMO_KEEP=1 to keep"
if [ "${DEMO_KEEP:-0}" = "1" ]; then
    trap - EXIT
    echo "kept: $WORK"
fi