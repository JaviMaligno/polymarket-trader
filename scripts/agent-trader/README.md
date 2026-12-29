# Agent-Trader — local runbook

LLM-as-trader benchmark on Polymarket: **Claude is the trading signal.** A twice-weekly GitHub
Actions cron runs a headless Claude that researches liquid markets and places hold-to-resolution
paper bets net of spread; a deterministic Python layer resolves them and snapshots metrics.
Paper only — hypothetical $1000 bankroll, flat $25/bet, no real funds.

`.github/workflows/agent-trader-weekly.yml` is the authoritative runner. Everything here is for
reproducing a run by hand.

## Setup

Needs **Python ≥ 3.10** and network access to `gamma-api.polymarket.com`. No database, no API
key for the deterministic commands.

```bash
cd scripts/agent-trader
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

To also run the LLM research loop, add the CLI and log in as you normally would:

```bash
npm install -g @anthropic-ai/claude-code
claude       # once, to authenticate
```

## Running

```bash
./run-local.sh          # evaluate -> summary -> metrics row -> email preview
./run-local.sh --dry    # evaluate + summary only; no metrics row, no email file
./run-local.sh --agent  # the full weekly loop, including the LLM research run
```

The script never commits or pushes — inspect `git diff` and commit yourself. Use `--dry` when
poking at state, so a debugging session doesn't append a bogus row to `metrics.jsonl`.

`--dry` is not read-only: `evaluate` runs in every mode, so it can still write `bets.jsonl`
(book a market that resolved, refresh the open marks). What `--dry` skips is the run history
and the email. Nothing here is destructive — but if you want a genuinely untouched tree, run
the individual read-only commands below instead.

Individual commands, if you prefer them raw:

| Command | What it does | Network | Writes |
|---|---|---|---|
| `python agent_trader.py evaluate` | Re-fetch open bets: book the formally resolved ones, snapshot the rest as `mark_yes_price` | yes | `bets.jsonl` |
| `python agent_trader.py summary` | Record, P&L, bankroll, Brier, mark-to-market | no | — |
| `python metrics.py` | Calibration, by-confidence, cost-aware bootstrap verdict | no | — |
| `python metrics.py --operator` | The same **plus the YES/NO split**. Operator-only — see `HYPOTHESIS-side-bias.md` | no | — |
| `python agent_trader.py history --open` | Price path of each open position's own market, headed by its id, question and creation date | yes | — |
| `python agent_trader.py history <market_id> [entry_date] [fidelity]` | YES prices from Data API v2. Default daily view takes the last observation per UTC day from the full 12-hour series. Use `"" 60` for the hourly window used by the entry gate. | yes | — |
| `python lessons_guard.py <before> lessons.md` | Enforce append-only on the learning history; restores the prefix and keeps new sections | no | `lessons.md` |
| `python agent_trader.py metrics <YYYY-MM-DD>` | Same, and appends the dated row to `metrics.jsonl` | no | `metrics.jsonl` |
| `python agent_trader.py candidates --research` | Liquid, ≤45d, spread ≤3%, non-sports candidate markets | yes | — |
| `python agent_trader.py email_html out.html` | Render the weekly email | no | `out.html` |

`evaluate` is deterministic and safe to run any day: it rewrites `bets.jsonl` atomically (temp
file + `os.replace`), so an interrupted run cannot truncate the track record. It only evaluates
on the cron's own schedule, so a bet that resolves mid-week sits `open` until the next scheduled
run (Monday, or the 2nd-of-month catch-up) unless you run it yourself.

## Guarded entries and independent review

### Verifiable declines and research coverage

For every candidate actually researched and declined, write a packet using
`decline.example.json` and run `python decision_audit.py decline <packet.json>`.
The command fetches its own Gamma quote, applies the existing per-market fee model,
and appends `declines.jsonl` with the run UUID, quote/fee provenance, considered side,
original and conservative YES probabilities, deterministic net edges and the reason.
Null estimates are allowed for evidence/uncertainty vetoes; `below_threshold` requires
a conservative calculation strictly below the existing 5% gate. An above-threshold
calculation cannot be recorded as a threshold failure. Declines never place a bet.
Repeated receipts retain history; reporting uses the latest per run/market.
For a rejected proposal, use `record_rejected` with the genuine reason and estimates.
It requires a matching rejected attempt in this run and the usual fresh quote.
An attempt by itself never counts as a receipt.

Before finishing (and after continued research), submit `coverage.example.json` via
`python decision_audit.py coverage <packet.json>`. It merges the candidate IDs,
shared story slugs, criterion-read flags and opened source URLs into private run state. The coverage is
explicitly self-reported. Blocked pages and headlines do not qualify as opened sources.
After saving, the command checks the entire run and exits nonzero on gaps. Add
missing receipts or coverage for the listed market IDs and repeat the command.
If a quote is unavailable, report the unresolved ID and preserve the incomplete audit.
The runner snapshots research counts and decision coverage after final run checks;
missing coverage or unlogged candidates are surfaced as incomplete, not inferred zero.

The scheduled runner uses up to two continuations of the same session. It checks
12 successful fetches, six distinct stories and missing decision or coverage records.
Each story needs a decision on a new candidate, a reported criterion read and a
source URL matching a successful WebFetch in this run. Story grouping is self-reported.
The first pass also triggers a retry if at least half the new decisions lack evidence.
Use `web_search` with `exclude_domains` to look for independent coverage after a block.
Keep the evidence veto when alternatives fail. The final snapshot reports shortfalls
separately from accounting completeness.

On main, the review delivery job checks the published review history for this
GitHub run ID and research attempt every minute. It looks for a marker such as
`<!-- reviewed-run: 123/2 -->` in the history. This verifies publication only.
The backup routine checks private delivery separately. After 15 minutes without a matching review the job requests
one recovery from the review routine and checks for another 15 minutes. A missing
review fails that job. An unreadable history at the retry point fails without
starting a second session. Validation, rehearsal and skipped catch-ups are excluded.

`python decision_audit.py report` is read-only and shows the four-week observation
window; see [RESEARCH-MONITORING.md](RESEARCH-MONITORING.md). The scheduled runner
publishes `declines.jsonl` and `research_runs.jsonl` with the paper track record.
No paid model call is needed for any of these deterministic audit commands; only
`decline` fetches a public market quote. `coverage` writes private run state and
`snapshot` writes research history. `snapshot --rehearsal` prints without persisting
history. Local `--dry` skips the research snapshot; deterministic local runs never
create one. CLI failures preserve nonzero status; inspect the warning/error rather
than declaring the audit complete.

### Entry evidence

Every new entry must pass three gates: frozen concentration exposure, structured
evidence, and a fresh independent Claude reviewer. Both runners create private
run state **before** `evaluate`; a position resolved during the run continues to
block its underlying risk group. A new scheduled/manual run releases resolved
groups. Open groups and markets in the same Gamma event also block new entries.
The group is a semantic judgement: the independent reviewer assigns it (reusing an
open row's slug when the outcomes share a driver), and that group, not the
researcher's label, is enforced and stored. There is no keyword classification.
Exposure without a stored group stops the run until one is supplied through a
reviewed data migration. Historical entry probabilities are never rewritten.

The investigator writes a proposal. `record` launches a separate CLI session with
search and WebFetch, without Bash, Write, Edit or conversation reuse. Both models
default to `claude-sonnet-5-6` (`anthropic/claude-sonnet-5.6` on OpenRouter).
Each bet records `model` and `review_model`. Older unstamped bets used Sonnet 4.6.
Use `validation_only` for the short model, search and risk-group checks.
`rehearsal` runs full research without publishing and incurs additional usage.
The scheduled and local defaults use `AGENT_WEB_SEARCH=mcp` for both researcher
and reviewer through `search_mcp.py` (DuckDuckGo/Bing and Google News RSS).
Allow up to 10 minutes per review — the workflow
raises the agent's Bash timeout to 15 minutes so `record` is never backgrounded.

Python requires the full current description and paragraph count, sourced payout
conditions, recently checked URLs, justified probability scenarios, counterargument,
falsifier and price-history analysis. It fetches the market's own history around
the motivating news and passes it to the reviewer. It then refreshes the rules and
quote; **both** probability estimates must clear 5% net edge, spread must be at
most 3%, and stake is fixed at $25 paper. Missing data, malformed output, timeouts,
provider errors and vetoes all reject the entry.

Each accepted row retains the proposal, independent verdict, reviewed market and
price history, risk group, event IDs, reviewed edge and run ID. Rejected reviews
and provider errors remain in private run state; record veto reasons in lessons.
A final audit compares entries with per-run receipts and
protects historical entry fields. Failed audits stop metrics/email/persistence.
These controls prevent accidental bypass; shared filesystem access is not an
adversarial security boundary. Source truth, scenario weights and previously unseen
correlations still require sound reviewer judgment.

## Placing a bet by hand

Use one state file per complete run, shared by all proposals. Do not initialize
again between bets or after evaluation. Run-state files expire after 12 hours.

```bash
cd scripts/agent-trader
RUN_TMP=$(mktemp -d)
export AGENT_TRADER_RUN_STATE="$RUN_TMP/run-state.json"
python entry_gate.py begin
python agent_trader.py evaluate
# Write a fully researched JSON proposal using proposal.example.json as the schema.
python agent_trader.py record "$RUN_TMP/proposal.json"
python entry_gate.py audit
```

The example is fictional and deliberately not tradeable. Source IDs must resolve
within `sources`; scenario weights must sum to 1 and reproduce `p_hat_yes` within
0.005. `accessed_at` timestamps must include a timezone and be within 48 hours.
For an edge above 0.25, `sibling_markets` is required: each item needs `market_id`,
`url`, `criterion`, `comparison`, `yes_price`, `liquidity`, and `source_ids`.
For seat markets, `seat_model` requires `chamber_size`, `method`, and `parties`:
each party needs `party`, `baseline`, `list_seats`, `constituency_seats`, and
`source_ids`. Include all parties/others so projected seats sum to the chamber.
For pure proportional systems, constituency seats are zero. The reviewer checks
the mechanisms, thresholds and joint feasibility beyond this arithmetic.
The old multi-argument CLI
and imported `record_bet(...)` now reject instead of appending unreviewed prose.

**Never pass the rationale as a shell argument.** It was inlined in a double-quoted string until
2026-08-03, and bash expanded `$4`, `$1`, `$7`, `$6` to empty positional parameters — every
dollar figure in four bets' rationales silently lost its leading digit (`$4.7M` → `.7M`). The
`record` subcommand decodes a JSON file, preserving dollar figures in its rationale;
the corrupted historical rows are left in place because the log is never rewritten by hand, and
are documented in `lessons.md`.

## Files

| File | Role |
|---|---|
| `bets.jsonl` | The track record — the source of truth. `record` only ever appends; `evaluate` updates a row in place (status/P&L on resolution, `mark_yes_price` weekly). Rows are never deleted |
| `lessons.md` | The learning loop: one `## Run N — <date>` per run, fed into every decision prompt |
| `metrics.jsonl` | Trajectory: one row per **date** (a re-run replaces that date's row), carrying the headline metrics and the `yes_*`/`no_*` split |
| `agent-trader-prompt.md` | The decision prompt handed to headless Claude |
| `agent_trader.py` | Candidates, `record`, `evaluate`, `summary`, `email_html` |
| `metrics.py` | Calibration, mark-to-market, bootstrap CI, snapshots. `render_text` is the **agent-facing** view; `render_operator_text` adds the side split |
| `lessons_guard.py` | Append-only guard for `lessons.md` — the file is state, not a log: all of it goes into every future decision prompt |
| `HYPOTHESIS-side-bias.md` | Pre-registration of the YES/NO hypothesis: the prediction, the bar, the stopping rule and why the agent is kept blind |
| `forecast_score.py` | Operator-only. Scores every decline receipt's `p_hat_yes` against resolution, paired with the market mid at the same quote (`update` fetches outcomes, `report` is offline) |
| `forecast_outcomes.jsonl` | Final outcome (YES/NO/VOID) and Polymarket event of each forecast market, appended once by `forecast_score.py update` |
| `forecast_clusters.json` | Operator map (market or event id → story) so forecasts on one real-world story are resampled together |
| `STOP-RULE.md` | Pre-registered stop rule (2026-11-16): looks at 50 and 100 resolved forecasts, decides whether the agent forecasts better than the market |

## Reading the output honestly

- **`n_resolved < 20` means there is no verdict.** The bar is `mean_pnl_per_bet > 0` **and**
  bootstrap lower bound `> 0`. Below n=20 a hot or cold streak means nothing either way.
- **`edge_per_contract` is theoretical** — computed at entry from the agent's own `p_hat`. Only
  `pnl_net` is realized. Never add up edges and call it profit.
- **Mark-to-market is disclosure, not statistics.** Polymarket's formal resolution can lag the
  real-world outcome by weeks, so `summary`/email/metrics flag open positions the market has
  already decided (≤0.02 / ≥0.98) as pending wins/losses beside the headline. Calibration, Brier
  and the verdict stay on formally-resolved bets only: a mark is a price, not an outcome.
- **A green CI check does not mean the LLM ran.** `claude --print` can exit 0 on a spend cap or
  overload. The workflow detects this and prefixes the email subject with
  `⚠️ AGENT DID NOT RUN`; the corroborating tell is a weekly commit that touched only
  `metrics.jsonl`, with no new `## Run` section in `lessons.md`. `run-local.sh --agent` applies
  the same check to a local run.

## Operator calibration

Run `python forecast_score.py report` offline to see the registered result followed by
the exploratory Brier scores. The weekly log and operator email use this same report.
`python forecast_score.py shadow` replays each forecast as JSONL, including unresolved
rows. The existing logs are the permanent record. Replay never fetches a quote or
writes to the track record.

The two fixed blends use 75% agent plus 25% market and 50% of each, always in YES
probabilities. Each sample includes the raw agent and market benchmarks. Declines
use the first numeric forecast and quote midpoint per market, as in the official
score. Placed bets use the recorded `my_prob_yes` and `market_yes_price` at entry,
even for a NO bet. A market may appear in both samples. Keep them separate.
Only binary settlements enter Brier scores. Open and void observations stay in
the total. Lower Brier is better.

The historical replay covers forecasts made before 2026-12-29 UTC, including those
that settle later. The prospective comparison starts on that date. For agent
confidence of at least 90% in either outcome, compare observed misses with the
mean predicted chance of a miss. Related markets can fail together, so the decline
diagnostic also counts distinct stories using the same map as the official score.
These descriptive comparisons never select a weight, change a bet, or enter the
registered stop rule.

## CI

Schedules: Mondays and Thursdays 13:07 UTC (Thursday added 2026-11-02 to raise the bet rate),
plus a 2nd-of-month catch-up that researches **only** if the last real research run is more than
4 days old (self-heal for a month-end spend-cap null run).
Secrets: `OPENROUTER_API_KEY` (Claude via OpenRouter since 2026-10-26; Microsoft Foundry
2026-07-20 to 2026-10-19), `GMAIL_USERNAME`, `GMAIL_APP_PASSWORD`, `GMAIL_TO_ADDRESS`.

Manual trigger: the Actions "Run workflow" button, or `gh workflow run agent-trader-weekly.yml`.

Deployment validation (tests only, no research, bets, email or history writes):
`gh workflow run agent-trader-weekly.yml -f validation_only=true`.
