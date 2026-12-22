#!/usr/bin/env bash
# Run the Agent-Trader weekly loop on a local machine.
#
# The GitHub Actions workflow (.github/workflows/agent-trader-weekly.yml) is the
# authoritative runner — this script exists for reproducing a run by hand: recovering a
# missed week, debugging a bet, or re-rendering the email. It deliberately does NOT
# commit or push anything; inspect `git diff` and commit yourself if you want to keep it.
#
#   ./run-local.sh              # deterministic only: evaluate -> summary -> metrics -> email
#   ./run-local.sh --agent      # also run the LLM research loop (needs a model provider)
#   ./run-local.sh --dry        # evaluate + summary; no metrics row, no email file
#
# --dry is NOT read-only: `evaluate` still books any market that resolved and refreshes
# every open bet's mark, i.e. it can write bets.jsonl. What it skips is the run history
# (the metrics.jsonl row) and the email.
#
# Deterministic mode needs no API key — only network access to gamma-api.polymarket.com.
set -uo pipefail
cd "$(dirname "$0")"

# Private, unpredictable run directory: a fixed /tmp/agent-run-local.log can be
# pre-created as a symlink by any local user and redirect what we write. Kept after the
# run on purpose — the log and the email preview are the point of running this by hand.
RC=0
RUN_TMP=$(mktemp -d "${TMPDIR:-/tmp}/agent-trader.XXXXXX") || exit 1
AGENT_LOG="$RUN_TMP/agent-run-local.log"
AGENT_TRANSCRIPT="$RUN_TMP/agent-transcript.jsonl"
EMAIL_OUT="$RUN_TMP/email.html"

AGENT=0; DRY=0
for a in "$@"; do
  case "$a" in
    --agent) AGENT=1 ;;
    --dry)   DRY=1 ;;
    -h|--help) sed -n '2,17p' "$0"; exit 0 ;;
    *) echo "unknown flag: $a (try --help)"; exit 2 ;;
  esac
done

PY=${PYTHON:-python3}
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || {
  echo "Need Python >= 3.10 (got $("$PY" -V 2>&1)). Set PYTHON=/path/to/python3.12"; exit 1; }
"$PY" -c 'import requests' 2>/dev/null || {
  echo "Missing deps. Run:  $PY -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt"
  exit 1; }

export AGENT_TRADER_RUN_STATE="$RUN_TMP/run-state.json"
"$PY" entry_gate.py begin || exit 1

echo "=== 1. Evaluate open bets (resolve + mark to market) ==="
# Deterministic: re-fetches every open bet from Gamma, books the ones Polymarket has
# formally resolved, and snapshots the rest as `mark_yes_price`. Safe to run any day —
# a mid-week resolution shows up here instead of waiting for Monday's cron.
# Tolerated on purpose: without network you can still read the record from disk. Every
# other step below is required — its failure sets RC and the script exits nonzero.
"$PY" agent_trader.py evaluate || echo "warn: evaluate failed (network?) — continuing"

if [ "$AGENT" = "1" ]; then
  echo
  echo "=== 2. LLM research loop ==="
  command -v claude >/dev/null || {
    echo "The 'claude' CLI is not on PATH. Install: npm install -g @anthropic-ai/claude-code"; exit 1; }
  # Match scheduled model stamps and provider translation even for a local replay.
  AGENT_MODEL=${AGENT_MODEL:-$("$PY" -c 'import entry_gate; print(entry_gate.DEFAULT_MODEL)')} || exit 1
  export AGENT_MODEL AGENT_REVIEW_MODEL="${AGENT_REVIEW_MODEL:-$AGENT_MODEL}"
  MODEL_ID=$("$PY" -c 'import os, entry_gate; print(entry_gate.provider_model(os.environ["AGENT_MODEL"]))') || exit 1
  export AGENT_WEB_SEARCH="${AGENT_WEB_SEARCH:-mcp}"
  source search-flags.sh || exit 1
  AGENT_OK=1
  cat agent-trader-prompt.md | claude \
    --model "$MODEL_ID" \
    --print --output-format stream-json --verbose \
    --permission-mode acceptEdits \
    "${SEARCH_FLAGS[@]}" --allowedTools "Bash WebFetch Read Write Edit $SEARCH_TOOLS" \
    > "$AGENT_TRANSCRIPT" 2> "$RUN_TMP/agent-run.err" || AGENT_OK=0
  "$PY" transcript_stats.py "$AGENT_TRANSCRIPT" "$AGENT_LOG" \
    "$RUN_TMP/agent-transcript.redacted.jsonl" || AGENT_OK=0
  cat "$AGENT_LOG" "$RUN_TMP/agent-run.err"
  # `claude --print` can exit 0 on an API error (spend cap, overload), so check the log
  # content too — the same silent-null-run trap the workflow guards against.
  if [ "$AGENT_OK" = "0" ] || grep -qiE "API Error|usage limit|rate limit|Execute error|Overloaded|Not logged in" "$AGENT_LOG"; then
    echo
    echo "!! The LLM run did NOT complete — this produced no research."
    echo "!! See $AGENT_LOG. Do not treat the output below as a real run."
    AGENT_OK=0
    # Keep going: the deterministic reporting below is still worth having. The nonzero
    # exit at the end is what stops a null run from passing for a healthy one.
    RC=1
  fi
fi

echo
"$PY" entry_gate.py audit || {
  echo "Entry audit failed. Inspect $RUN_TMP; no metrics or email generated."
  exit 1
}
echo "=== 3. Record ==="
"$PY" agent_trader.py summary || RC=1

if [ "$DRY" = "1" ]; then
  echo; echo "(--dry: no metrics row appended, no email rendered; bets.jsonl may have"
  echo " changed — evaluate books resolutions and refreshes marks in every mode)"
  exit "$RC"
fi

if [ "$AGENT" = "1" ]; then
  "$PY" decision_audit.py snapshot "$AGENT_TRANSCRIPT" --agent-ok "$AGENT_OK" \
    --event local > "$RUN_TMP/decision-audit.json" || RC=1
  cat "$RUN_TMP/decision-audit.json"
  "$PY" decision_audit.py report || RC=1
fi

echo
echo "=== 4. Metrics ==="
# Appends one row to metrics.jsonl — the trajectory. Skip it with --dry when you are
# just poking at state, so a debugging session doesn't pollute the run history.
"$PY" agent_trader.py metrics "$(date -u +%Y-%m-%d)" || RC=1

echo
echo "=== 5. Email preview ==="
if "$PY" agent_trader.py email_html "$EMAIL_OUT"; then
  echo "Open it: file://$EMAIL_OUT"
else
  RC=1
fi

echo
echo "Track-record changes (not committed):"
git -C ../.. status --short -- scripts/agent-trader/ || true

# `git status` succeeding must not mask a failed step above.
exit "$RC"
