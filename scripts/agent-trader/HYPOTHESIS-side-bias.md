# Pre-registration — the side-bias hypothesis

Registered **2026-09-21**, from the weekly review of Run 18. Nothing below may be edited
except the *Observations* table and the *Verdict* section, and only by adding rows.

The point of writing it down before collecting the data is that this is a **post-hoc
split**: the record was cut by side *after* seeing that one side looked bad. On a sample
of 15 there are many such cuts — by side, by confidence label, by market family, by
horizon, by fee status — and the most extreme one always looks significant. So the split
below is a **hypothesis to test on future bets**, not a finding, and this file fixes the
prediction, the bar and the stopping rule in advance so the answer cannot be negotiated
after the fact.

## The observation that motivated it (frozen at n=15)

Record as of 2026-09-21, from `metrics.jsonl` (`date: 2026-09-21`):

| side | n | record | P&L | mean/bet | bootstrap 95% CI |
|------|---|--------|-----|----------|------------------|
| NO   | 6 | 5-1    | +$43.98  | +7.33   | [−6.72, +18.31] |
| YES  | 9 | 3-6    | −$116.81 | −12.98  | **[−25.18, −0.54]** |

Seven of the eight losses are YES bets. The YES subset is the first in this experiment
whose bootstrap CI excludes zero. Overall: 15 resolved, 8-7, −$72.83, verdict `too_few`.

## The hypothesis

**H1.** The agent's edge is concentrated in bets that a **strict formal criterion will
NOT be met inside the window**, and it loses on bets that a **discrete event WILL
happen inside the window**. On this market structure those map almost exactly onto NO
and YES respectively.

The mechanism it claims: the agent's documented wins are Family (i) — Bolojan, the
Israel–Hezbollah "permanent" wording, Sulyok's effective date, the US–Iran MOU
extension — all of which are NO bets on a market pricing the casual reading of a
question. Its losses are forecasts that something specific happens by a date. If H1 is
true, "Family (i) edge" and "NO-side edge" are the same statement, and the YES bleed is
the agent paying for the privilege of forecasting events.

**H0.** The split is sampling noise. The true mean P&L per bet does not differ
materially by side, and the 2026-09-21 gap is what a post-hoc cut of 15 observations
looks like.

## Rival explanations that must be ruled out before H1 is believed

These are not separate hypotheses; they are ways H1 could be **right about the numbers
and wrong about the cause**. Each is checked at the decision point.

1. **Family, not side.** If the wins are Family (i) regardless of side, the rule to draw
   is about criterion-reading, not about YES/NO. Check: tabulate resolved bets by
   declared family × side. A NO bet that is *not* Family (i) losing, or a YES Family (i)
   bet winning, argues for family.
2. **Price level, not side.** NO bets here tend to sit at high held-prices (0.62–0.86),
   i.e. short-odds favourites, which win more often by construction and pay less. If the
   split is really "favourites vs longshots", the edge is a payoff-profile artefact and
   does not survive. Check: mean entry(held) by side, and P&L against entry price.
3. **One bet carrying the result.** Check: remove the single largest loser and the
   single largest winner and re-run the CI on each side.
4. **Fee asymmetry.** 7 of the first 16 markets charge no fee. Check: whether fee-paying
   markets cluster on one side.
5. **Model, not side** (added 2026-10-03, before any bet from another model existed). All
   bets so far are Sonnet 4.6. The move to Sonnet 5.5 (with a different search backend,
   `search_mcp.py`) changes two things at once; if it lands mid-sample, a different YES/NO
   record may be the model or the search changing, not
   the side effect being real or false. Check: every bet carries `model` (absent = 4.6);
   report the split within one model and do not pool across models to reach the threshold.

## Decision rule (fixed in advance)

Evaluated **only on bets placed on or after 2026-10-05** (restart, see *Observations*):
the first run after the agent's memory was made blind again. The 15 above are the
motivating sample, and bets placed 2026-09-07 → 2026-10-04 saw the split, so neither can
be the test. "Placed", not "resolved": what contaminates a bet is what the agent knew
when it chose the side.

- **Minimum sample:** 20 resolved bets from that cohort, with **n ≥ 8 on each side**. Below that,
  no verdict, regardless of how the numbers look. If a side has fewer than 8 because the
  agent stopped taking it, see *Contamination* below.
- **H1 supported** if, on the new sample alone, the YES mean P&L/bet is negative with a
  bootstrap upper bound **below zero**, AND the NO mean is positive, AND none of the five
  rival explanations accounts for the gap.
- **H1 rejected** if the two sides' CIs overlap materially, or if the YES mean is not
  negative.
- **Indeterminate** otherwise — which is a real outcome, and keeps the experiment blind
  for another cycle rather than promoting a coin flip to a rule.

Only on **H1 supported** does anything change in how bets are selected. The change would
then be argued and written down as its own design note, not applied from this file.

## Contamination rule — why the agent is not told

Telling the agent "your YES bets lose" would make it stop taking YES bets. The future
sample would then contain no YES bets to test, and any improvement could not be
separated from "the agent was told". So the split is computed and persisted for the
operator and kept out of every surface the agent reads:

- `metrics.render_text` — the agent-facing view (`python metrics.py`, and the
  `agent_trader.py metrics` snapshot print) — **does not** carry it.
- `metrics.render_operator_text` (`python metrics.py --operator`) and the weekly email
  **do**. The workflow prints the operator view only after the agent's turn has ended.
- `tests/test_side_bias.py` pins that separation, so it cannot drift into the agent's
  view on a later edit to the renderer.
- **Human corrections appended to `lessons.md` are a surface too** — that is how the blind
  broke (2026-08-31). A review may record anything about families, criteria or process
  there, but never the record split by side or a side-specific rule.

This is blind by construction, not by secrecy: the agent has `bets.jsonl` and could
compute the split itself. Nothing in the prompt asks it to, and no output hands it over.
If a future `lessons.md` section shows the agent has derived it independently, the blind
is broken — record that date in *Observations* and treat every bet after it as
contaminated.

## Observations

One row per weekly run. Only resolved bets **placed on or after 2026-10-05** count toward
the decision rule (filter `bets.jsonl` by `placed_at`; the cumulative `yes_*`/`no_*`
columns of `metrics.jsonl` include the contaminated history).

| run date | new resolved | YES n / P&L (new only) | NO n / P&L (new only) | blind intact? | note |
|----------|--------------|------------------------|-----------------------|---------------|------|
| 2026-09-21 | — | baseline 9 / −$116.81 | baseline 6 / +$43.98 | **no** (see below) | pre-registration; counters start at zero |
| 2026-10-02 | 1 | 0 / $0.00 | 1 / +$5.12 | **no** | Bet 16 (Iran blockade Sep-30 NO), Sonnet 4.6. The 09-28 run was null (reviewer backgrounded); Run 19 came from the day-2 catch-up |
| 2026-10-05 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 20, first 5.5 + MCP run. Bet 17 placed (Iran blockade Oct-31 NO, entry 0.78): first bet of the restart cohort, open until 2026-11-01. No side split in the Run 20 section |
| 2026-10-12 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 21, 0 new bets. No side split in the Run 21 section; `test_blindness_surfaces.py` green |
| 2026-10-13 | — (no run) | — | — | yes | **Regime change, operator decision.** The decision prompt gains a research-depth section, because 5.5 researched ~5-7× less than 4.6 under the same harness. Same reasoning as rival 5: the count restarts at zero with bets placed by the first scheduled run after that prompt reaches `main` (its date goes in that run's row). Bet 17 was placed under the old prompt and stays out of the count |
| 2026-10-19 | — (no run) | — | — | yes | Null run: `npm install -g @anthropic-ai/claude-code` failed, the agent never started |
| 2026-10-26 | 0 | 0 / $0.00 | 0 / $0.00 | yes | The scheduled run was null (Foundry 401). Run 22 is the manual recovery on OpenRouter (#350) and the first run under the depth prompt; 0 new bets. It was dispatched, not scheduled, but with no bets placed the distinction does not matter yet: the count starts with bets placed from Run 22 on. No side split in the Run 22 section |
| 2026-11-02 | 1 (out of count) | 0 / $0.00 | 0 / $0.00 | yes | Run 23, 0 new bets. Bet 17 resolved a win (+$7.05), placed before the depth prompt, so it stays out. The cron fired at 22:16 UTC, 9 h late. Research was shallow (12 searches, 8 fetches, 108 s). No side split in the Run 23 section; `test_blindness_surfaces.py` green. Counters still at zero |
| 2026-11-02 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 24 (manual dispatch), 0 new bets; it ran with #351 but before #353 |
| 2026-11-02 | — (no run) | — | — | yes | **Regime change, operator decision.** Three changes the same day: the entry gate accepts markets created after the motivating news (#351); a Thursday run is added and a rejected `record` no longer ends a run (#352); the agent reads a curated `rules.md` in full instead of `lessons.md`, of which it now reads only the last two runs (#353). The `rules.md` change alters what the agent knows when it decides, which is the same kind of change as the 2026-10-13 depth prompt. Same reasoning as rival 5: the count restarts at zero with bets placed by the first scheduled run with all three, **Thursday 2026-11-05**. The restart costs nothing: no bet was placed under the 2026-10-13 regime. `rules.md` was checked for the side split and dropped a rule that prioritized "formal-act" markets, a family that maps almost one-to-one onto one side; `test_blindness_surfaces.py` now also covers `rules.md` |
| 2026-11-05 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 25, first scheduled run of the 2026-11-02 regime (Thursday cron), 0 new bets, so the count is still at zero. Research was shallow again (6 searches, 7 fetches of which 4 failed on URLs the agent built itself, 67 s). No side split in the Run 25 section; `test_blindness_surfaces.py` green |
| 2026-11-05 | — (no run) | — | — | yes | **Regime change, operator decision.** The workflow resumes a run that opened fewer than 12 pages with content (up to two resumed passes), and `news_search` returns each headline's publisher URL. Both change how much and what the agent reads before deciding, the same kind of change as the 2026-10-13 depth prompt, so the count restarts at zero with bets placed by the first scheduled run after this reaches `main`. No bet was placed under the previous regime, so the restart costs nothing. The continuation prompt carries no side information (`test_transcript_stats.py` checks it) |
| 2026-11-09 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 26, first scheduled run after #354: the regime announced on 2026-11-05 starts here. No new bets or resolutions; counters remain zero. Research resumed once: 3 pages with content before continuation, 15 total (12 added), 9 searches, 26 fetches, 146 s, publisher URLs 72/72. Continued research recorded; rules.md read in full, lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-11-12 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 27, no new bets or resolutions; counters remain zero. Research resumed once: 7 pages with content before continuation, 13 total (6 added), 15 searches, 21 fetches, 202 s, publisher URLs 111/111. Continued research recorded; rules.md read in full, lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-11-16 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 28, no new bets or resolutions; counters remain zero. Research resumed once: 7 pages with content before continuation, 13 total, 12 searches, 18 fetches, 143 s, publisher URLs 36/68 (decoder partly blocked; search backend returned 429 late in the run). First run with complete decision audit: 9 candidates, 9 decline receipts, 0 proposals. Continued research recorded; lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-11-19 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 29, first bet of the regime that started 2026-11-09 (Bet 18, 6831495, open until the 14-day window settles, ~2026-12-04 at the earliest); it counts once it resolves. No resolutions. Research resumed once: 6 pages with content before continuation, 18 total, 16 searches, 32 fetches, 307 s, publisher URLs 123/123 (decoder recovered from 36/68). Decision audit complete: 6 candidates, 5 decline receipts, 1 proposal, 1 independent review, 1 entry. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-11-24 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 30 (Monday 2026-11-23 cron, started 00:44 UTC on the 24th), no new bets or resolutions; counters remain zero. Bet 18 still open (Gamma closed=False, YES 0.46). Research resumed once: 9 pages with content before continuation, 16 total, 16 searches, 28 fetches, 270 s, publisher URLs 120/120. Decision audit complete: 10 candidates, 10 decline receipts (5 below threshold, 5 insufficient evidence), 0 proposals. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-11-26 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 31, no resolutions; counters remain zero. Bet 19 placed (678416, Avengers: Doomsday top domestic calendar gross 2026, open until ~2027-01-08); it counts once it resolves. Bet 18 still open (Gamma closed=False, YES 0.615). First pass researched only the open position (4 pages with content); the resumed pass added 5 candidates + 1 proposal, 14 total, 11 searches, 18 fetches, 185 s, publisher URLs 88/88. Decision audit marked incomplete only because the open position 6831495 was listed in coverage without a receipt: 7 candidates, 5 decline receipts, 1 proposal, 1 independent review, 1 entry. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-01 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 32 (Monday 2026-11-30 cron, started 03:45 UTC on 12-01, ~14.6 h late), no new bets or resolutions; counters remain zero. Bet 18 still open (Gamma closed=False, YES 0.855), Bet 19 open (YES 0.171). Research resumed once: 9 pages with content before continuation, 16 total, 12 searches, 21 fetches, 260 s, publisher URLs 95/95. Decision audit complete: 8 candidates, 8 decline receipts (5 below threshold, 2 insufficient evidence, 1 uncertainty), 0 proposals. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-01 | — (no run) | — | — | yes | **Regime change, operator decision** (closing the November window). Two changes the same day: fees are priced from each market's Gamma `feeSchedule.rate` (#360; the old label table over-charged most markets and under-charged finance), which moves the effective entry bar; and the decision prompt asks for six candidates from six different stories, with the candidate list ordered one market per event first (#361). The 5% bar, sizing and model are unchanged. The count restarts at zero with bets placed by the first scheduled run after #361 reaches `main`. Bets 18 and 19 were placed under the previous regime and stay out of the count |
| 2026-12-04 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 33 (Thursday 2026-12-03 cron, started 08:17 UTC on 12-04, ~19 h late), the first scheduled run after #360/#361: no new bets or resolutions, so the new-regime count stays at zero. Bet 18 still open (Gamma closed=False, UMA resolution `disputed`, YES 0.145), Bet 19 open (YES 0.231). Research resumed once: 7 pages with content before continuation, 14 total, 12 searches, 19 fetches, 157 s, publisher URLs 94/96. First pass covered 5 stories (below the six-story ask), 9 after the resume. Decision audit complete: 9 candidates, 9 decline receipts (7 numerical, 2 insufficient evidence), 0 proposals. Fee rates in receipts match each market's `feeSchedule.rate`. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-08 | 1 (earlier regime) | 0 / $0.00 | 0 / $0.00 | yes | Run 34 (Monday 2026-12-07 cron, started 02:54 UTC on 12-08, ~13.8 h late), no new bets, so the count of the 2026-12-01 regime stays at zero. Bet 18 (6831495, NO, placed 2026-11-19 under the 2026-11-09 regime) resolved NO on Gamma (closed 2026-12-07 after 16 UMA proposed/disputed flips) and settled +$12.31; it belongs to the 11-09 → 11-30 regime, not to the current count. Bet 19 open (YES 0.245). One research pass: 12 pages with content (depth floor met, no resume), 16 searches, 19 fetches, 202 s, publisher URLs 76/77. Decision audit complete: 6 candidates, 7 decline receipts (6 numerical, 1 insufficient evidence), 0 proposals. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-11 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 35 (Thursday 2026-12-10 cron, started 06:32 UTC on 12-11, ~17.4 h late), no new bets or resolutions, so the count of the 2026-12-01 regime stays at zero. Bet 19 open (YES 0.371). One research pass: 12 pages with content (depth floor met, no resume), 14 searches, 21 fetches, 174 s, publisher URLs 80/80. 6 candidates (5 new stories plus the held Bet 19 market), 5 decline receipts (1 numerical, 4 insufficient evidence, mostly blocked publishers), 0 proposals. The audit reported incomplete only because the held market sat in coverage without a receipt (fixed in #365). Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-15 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 36 (Monday 2026-12-14 cron, started 10:44 UTC on 12-15, ~21.6 h late), no new bets or resolutions, so the count of the 2026-12-01 regime stays at zero. Bet 19 open (YES 0.163). Research resumed once: 1 page with content before continuation, 15 total, 10 searches, 24 fetches, 176 s, publisher URLs 79/80. The first pass took the 60 printed rows of the candidate listing for the whole list (fixed in #366). Decision audit complete: 7 candidates, 8 decline receipts (6 numerical, 2 insufficient evidence on the same market), 0 proposals. Lessons guard OK, no side split in the new run section; blindness tests pass |
| 2026-12-17 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 37 (Thursday 2026-12-17 cron, started 18:20 UTC, ~5.2 h late), no new bets or resolutions; the count of the 2026-12-01 regime stays at zero. `record` was rejected for every proposal by the retired CLOB `prices-history` endpoint (HTTP 410), so one proposal (2431414) could not reach the reviewer; fixed by #367 (operator, merged 18:58 UTC). #367 restores the price path and adds `record_rejected` receipts; it does not change entry criteria, so it is not a regime change. 15 pages with content over 2 passes (10 before the resume), 16 searches, 105/106 publisher URLs. Decision audit incomplete (2431414 and 6439064 without receipts). Lessons guard OK, no side split; blindness tests pass |
| 2026-12-17 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 38 (operator `workflow_dispatch` at 19:09 UTC after #367), no new bets or resolutions. 13 pages with content over 2 passes (3 before the resume), 10 searches; 4 candidates, all with receipts (2431414 declined at conservative edge +0.034). Audit complete. Lessons guard OK, no side split |
| 2026-12-21 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 39 (Monday 2026-12-21 cron, started 21:37 UTC, ~8.5 h late). Bet 20 placed (2431414, ends 2027-01-01): the first bet of the 2026-12-01 regime, so that regime's count is 1 placed, 0 resolved. Bet 19 (earlier regime) YES 0.007. 14 pages with content in one pass, 13 searches, 73/74 publisher URLs. Audit complete: 4 candidates, 3 insufficient-evidence receipts, 2 proposal attempts, 1 review, 1 entry. Lessons guard OK, no side split; blindness tests pass |
| 2026-12-22 | — (no run) | — | — | yes | **Regime change, operator decision.** Sonnet 5.6 for researcher and reviewer plus alternative-source search and bounded resumes for missing evidence or story coverage. Count starts at zero with the first published research run under this configuration after merge. Bet 20 remains in the prior regime even if it resolves later. Entry, stake and forecast stopping rule unchanged. |
| 2026-12-24 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 40 (Thursday 2026-12-24 cron, started 19:29 UTC, ~6.4 h late): the first research run of the 2026-12-22 regime (Sonnet 5.6). Bets 21 (7506658) and 22 (7488575) placed, both end 2027-01-01, so this regime's count is 2 placed, 0 resolved. 62 pages with content over 3 passes (42 before the first resume), 45 searches, 216/226 publisher URLs, 11 stories. Audit incomplete only because `decline` refused 1426260 (spread over 3% after listing; harness fix #369). Lessons guard OK, no side split; blindness tests pass |
| 2026-12-28 | 0 | 0 / $0.00 | 0 / $0.00 | yes | Run 41 (Monday 2026-12-28 cron, started 23:18 UTC, ~10.2 h late), second run of the 2026-12-22 regime (Sonnet 5.6). Bet 23 placed (8091304, ends 2027-02-01), so this regime's count is 3 placed, 0 resolved. 20 pages with content in one pass (no resume: 6 stories, target met), 20 searches, 133/136 publisher URLs. Audit complete: 6 candidates, 2 insufficient-evidence receipts, 1 proposal, 1 review, 1 entry. Lessons guard OK, no side split; blindness tests pass |
| 2026-12-31 | 2 (1 this regime, 1 the 2026-12-01 regime) | 0 / $0.00 | 1 / +$7.05 | yes | Run 42 (Thursday 2026-12-31 cron, started 20:29 UTC, ~7.4 h late), third run of the 2026-12-22 regime (Sonnet 5.6). Bet 21 (7506658, NO, this regime) won +$7.05, the regime's first resolution; Bet 20 (2431414, placed 2026-12-21 under the 12-01 regime) won +$16.03 and is not counted here. Bet 24 placed (8102656, ends 2027-02-01), so this regime's count is 4 placed, 1 resolved. Bet 22 (7488575) marked 0.005 with a disputed UMA NO proposal, not settled. 42 pages with content over 2 passes (36 before the resume), 37 searches, 184/200 publisher URLs. Audit: 1 vetoed then corrected proposal, 1 entry, 6 declines. Lessons guard OK, no side split; blindness tests pass |

**The blind was broken before this file was written.** Found 2026-10-03. The human review
of Run 15 (commit `b30ef29`, 2026-08-31) appended to `lessons.md` — which the agent reads in
full every run — "NO 5-0, YES 3-6 — all six losses are YES bets … Treat a YES bet as needing
a higher bar than a NO bet of the same nominal edge." Every run from Run 16 (2026-09-07) on
has seen it. The 2026-10-03 rehearsal shows it is used: the agent declined a YES candidate
because "all 6 track-record losses are YES bets". So every bet placed from 2026-09-07 is
contaminated under the rule above, and the 20-bet test cannot run as designed until the
agent's memory is blind again.

**Restart (operator decision, 2026-10-03).** The side paragraph and the one Run 16 decline
that cited it ("YES bet requiring higher bar per side-asymmetry rule") were removed from
`lessons.md`, with no marker in the file — the record of the edit is this note and the
commit. Remaining residue: run sections still name each bet's side and outcome, and
`bets.jsonl` has everything, so the agent *can* re-derive the split; the blind is by
construction again, not by secrecy. The same PR moves the agent to Sonnet 5.5 with
`search_mcp.py`, so the restart cohort is also a single model/search regime (rival 5).
The count starts at zero with bets placed on or after **2026-10-05**.

## Verdict

Not reached. Requires 20 resolved bets placed on or after 2026-10-05, with at least 8 per
side.
