# Agent-Trader review log

Operator-only memory of the `agent-trader-review` skill: what each review found, decided and
left pending (⏰). It lives outside `scripts/agent-trader/` on purpose: the betting agent's
tools are scoped to that directory and it must never read review findings (blind rule,
`HYPOTHESIS-side-bias.md`). Never paste the record split by side here either.

Every review — the cloud routine or a local session — reads **Estado actual** first, closes
or carries each ⏰ with evidence, rewrites **Estado actual** to the state that holds today,
and prepends one dated entry to **Histórico**. Keep entries short: numbers, run ids, commits,
decisions. Older detail lives in git history.

## Estado actual

_Updated 2026-12-04 (cloud routine, backup schedule 03:10 UTC — the Thu 12-03 run did not exist yet; no new research since Run 32)._

- **Record:** 19 bets, 17 resolved, 10-7, P&L −$60.66, bankroll $939.34, verdict `too_few`
  (mean −$3.57/bet, CI [−12.54, +5.52]). **2 open ($50):**
  - Bet 18, NO on 6831495 (US x Iran Effective Ceasefire by Nov 22) at 0.670, p̂ YES 0.20;
    if won +$12.31, if lost −$25. Gamma 12-01: YES 0.855 ("heading to a loss"). **12-02: YES
    fell 0.96 → 0.16 in one hour** (hourly `history`); 12-03 bid/ask 0.158/0.159, closed=False.
    **12-04: cause is the UMA resolution, not a new event** — Gamma `umaResolutionStatus`
    `disputed`, history of 16 proposed/disputed flips (bond $500); closed=False, bid/ask
    0.113/0.139. Outcome now depends on the dispute (likely UMA DVM vote); not yet a win.
  - Bet 19, NO on 678416 (Avengers: Doomsday top domestic calendar gross 2026) at 0.880,
    fee 0.07, p̂ YES 0.02; if won +$3.20, if lost −$25.21. Ends 2027-01-08. Gamma 12-03 YES 0.21.
- **Regime:** Sonnet 5.5 via OpenRouter + `search_mcp.py`, Mon + Thu 13:07 UTC. GitHub delays
  grew: Run 32 started 03:45 UTC on Tue (~14.6 h late), after the 03:00 backup review.
  First pass 9 pages, resume to 16.
- **Funnel:** Run 32: 8 candidates, 8 declines (5 below threshold, 2 insufficient evidence,
  1 uncertainty), 0 proposals, audit complete. Since receipts began (11-16, 5 runs): 37
  declines, 26 numerical, conservative edge max +0.034; only 3 in [0.02, 0.05), none ≥0.05.
  Runs since 11-02: 10, bets 2 (≈0.5 bets/week).
- **Forecast scoring (#356):** 21 forecasts, 6 resolved, 3 stories, Brier agent 0.2735 vs market
  0.2892 (diff −0.016, 97.5 % CI [−0.033, +0.039]), `collecting` (first look at 50 / 25 stories).
  Clusters: Iran war (incl. Netanyahu, Israeli government, Israel-Iran ceasefire), Taiwan
  elections, Trump personnel, Nvidia/Huang (incl. Powell), Spain election, Russia-Ukraine
  (incl. Russia vs EU). Singletons: 7277636 Ornn, 2363844 TIME POY, 4418549 Riemann.
- **November window: closed 2026-12-01 (operator, "sí a todo").** Keep the 0.05 bar on the
  conservative estimate, sizing and model; forecast scoring is the headline metric. Candidate
  diversity: PR #361 merged (regime change row 2026-12-01; count restarts with bets placed by the first scheduled run after #361 reaches `main`). Recorded in
  `scripts/agent-trader/RESEARCH-MONITORING.md`.
- **Fees:** since PR #360 (`3077f71`, 2026-12-01) `fee_rate` reads Gamma's per-market
  `feeSchedule.rate`; the label table (docs.polymarket.com/trading/fees) is only the fallback,
  unknown label 0.05. Old table was stale both ways (finance 0.04 vs real 0.05). Past bets not
  rewritten (Bet 19 fee $0.21, real $0.03).
- **Cloud network:** Gamma 200 from the routine (2026-12-01).

### ⏰ Pendientes

1. **Bet 18 (6831495):** reversed on 12-02 (YES 0.96 → 0.16): likely settles NO (win, +$12.31)
   instead of the loss expected on 12-01. Run `evaluate` on a snapshot once Gamma closes it;
   post-mortem: which event, does it meet the criterion (air/missile strike that impacts
   Iran), and was the agent's p̂ 0.20 right for the right reason or rescued by late news.
2. **Candidate diversity (#361, merged 12-01):** compare the story count of forecasts in the
   runs after it with November (3 stories / 6); check each run shortlists six distinct stories.
3. **Fees (#360):** first run after 12-01: confirm decline receipts show `fee_rate` equal to
   the market's `feeSchedule.rate` (e.g. culture 0.01, zero_fees 0).
4. **`forecast_clusters.json`:** extend every review with the new `declines.jsonl` receipts.
5. **Open position in coverage:** not repeated in Run 32 (audit complete). Close if Run 33 is
   also clean.
6. **Proposed rule from Run 31** (calendar-year/domestic scope for "top grossing" markets):
   fold when Bet 19 resolves (~2027-01-08).
7. **Insufficient-evidence declines:** 2/8 (+1 uncertainty) in Run 32; 10/37 since 11-16.
   Below the 50 % trigger; keep watching.
8. **Cron lag / Thu 12-03 run missing:** at 03:10 UTC 12-04 no run for Thu 12-03 exists
   (latest 47142797927, the catch-up). Lag record: 26.7 h. Not dispatched (same reasons as
   12-01: GitHub may still create it; a dispatch would duplicate). Next: chained review when it
   lands; if no run by the Tue 12-08 03:00 backup, the Thu slot is lost (Mon 12-07 covers).
9. **Review fire on skipped catch-up (PR #363):** confirm the next skipped catch-up (2027-01-02)
   logs "nothing to review" and fires no routine.

## Histórico

### 2026-12-04 — cloud routine, backup schedule (no chained fire)

- Step 0: **no run for Thu 2026-12-03** at 03:10 UTC (`actions/runs`: latest 47142797927, the
  12-02 catch-up, 12-03 15:47). Not a null run: it was never created. Not dispatched (⏰8).
- Snapshot of origin/main 4c10f03: summary unchanged (19 bets, 10-7, −$60.66, $939.34);
  `evaluate` no settlements; `forecast_score.py update` +0 (21/6, `collecting`). Suite 317 OK.
- Bet 18: the 12-02 collapse is a **UMA dispute** (`umaResolutionStatus` disputed, 16
  proposed/disputed flips), not a verified new US action — corrects the 12-03 reading.
  Bet 19 YES 0.21.
- No new run → no observation row, clusters, rules or lessons correction.
- Asked: nothing new.

### 2026-12-03 — cloud routine, chained from run 47142797927 (the 12-02 catch-up)

- Step 0: run 47142797927 was the **2nd-of-month catch-up** (`7 13 2 * *`), not the Thu run:
  created 12-03 15:47 UTC (~26.7 h late), 42 s, start SHA 662bf9a. Log: `Catch-up: last research
  run (2026-12-01) was 2d ago (<=4) … skipping.` No LLM call, no commit, no email, no
  transcript — correct by design, not a null run. The Thu 12-03 scheduled run had not started.
- Snapshot of origin/main 662bf9a: integrity unchanged (19 bets, 10-7, −$60.66, $939.34);
  `evaluate` no settlements. Forecasts 21/6 resolved, `collecting`. Blind not re-checked (no new
  lessons section).
- Bet 18 moved hard: YES 0.96 → 0.16 on 12-02 (now likely a win). Bet 19 YES 0.21.
- Found: the fire step reviews skipped catch-ups (this review was a review of nothing). Fixed:
  PR #363 merged (`e9e8fdb`: `/tmp/agent-skip` → no fire; test `test_review_fire.py`; suite 317 OK; CI and CodeRabbit clean). Branch `fix/review-fire-skip-catchup` left on the remote.
- No new run → no observation row, no clusters, no rules, no lessons correction.
- Asked: nothing.

### 2026-12-01 — local session (operator answers to the 12-01 email)

- Operator: "sí a todo". November window closed: bar 0.05, sizing and model unchanged;
  forecast scoring is the headline metric (`RESEARCH-MONITORING.md`).
- Fees: Gamma carries `feeSchedule.rate` per market; the label map was stale both ways.
  PR #360 merged (`3077f71`): rate read from the schedule, table refreshed as fallback.
- Candidate diversity: PR #361 opened as draft (round-robin by event in the candidate list +
  "six candidates, six stories" in the prompt). Merged the same day: the operator does not
  review PRs; a "sí" to the email is the approval (skill updated).

### 2026-12-01 — cloud routine, chained from run 46570862135 (Mon 2026-11-30 cron, Run 32)

- Step 0: run 46570862135 (schedule, created 03:45 UTC 12-01, start SHA 04d4470, track-record
  commit aab4ce7) ran the LLM: AGENT_OK=1, `## Run 32` + `### Continued research`, 12 searches,
  16 pages with content over 2 passes (9 before the resume), decoder 95/95, lessons guard OK,
  decision audit complete, no failure signatures. Closes the 03:10 "run missing" (it was late).
- Integrity OK: 19 rows, settlement formula matches on 17 resolved, Σpnl −$60.66 = metrics
  12-01 row. Only bets change: marks. Quoted numbers (+12.31/−25, +3.20/−25.21, bankrolls)
  match. `evaluate` on a snapshot: no settlements.
- Declines audited against receipts: all 5 numerical edges recompute (7350592 cons +0.034,
  3128886 +0.012, 567688 −0.020, 4713962 −0.008, 6367369 0.000). Riemann decline is an
  uncertainty veto with null estimates; it cites "my developer" (self-imposed, harmless).
  No injected instructions in the run text. Blind intact.
- ⏰ closed: Taiwan forecasts committed by the run — CONFIRMED (5 outcomes in aab4ce7).
  Run-missing — CLOSED (late, not missing). Open-position-in-coverage: not repeated.
- Done: observation row (Run 32); clusters +7350592/6367369 (Iran war), +6975336 (Nvidia),
  +4713962 (Russia-Ukraine). No proposed rules → `rules.md` untouched. No lessons correction.
  Suite 306 OK.
- Asked: window decision with numbers (⏰2); `zero_fees` charged 0.07 (⏰3).

### 2026-12-01 — cloud routine, backup schedule (no chained fire)

- Step 0: **no run for Mon 2026-11-30.** `actions/runs` at 03:10 UTC: latest Agent-Trader run
  45903641285 (11-26); no run of any workflow created since. Workflow state `active`. Prior
  max cron delay seen: ~11.6 h (11-24 00:44). Not dispatched: GitHub may still create the
  late scheduled run (concurrency would queue a second full research run), and the 12-02
  catch-up researches by itself (last research 6 d > 4). Operator asked in the email.
- Snapshot of origin/main 2c86e20: summary unchanged (19 bets, 10-7, −$60.66, $939.34);
  `evaluate` no settlements. Gamma: 6831495 YES 0.845 (open), 678416 YES 0.17 (open).
- `forecast_score.py update` on snapshot: +5 Taiwan outcomes → 6 resolved / 3 stories,
  Brier 0.2735 vs 0.2892 (diff −0.016, CI [−0.033, +0.039]), `collecting`. Not committed.
- Window-close decision (⏰2) put to the operator by email with Run ≤31 numbers.

### 2026-11-26 — cloud routine, chained from run 45903641285 (Thu 2026-11-26 cron, Run 31)

- Step 0: run 45903641285 (schedule, start SHA 4e84003, track-record commit ad802ad, started
  22:15 UTC) ran the LLM: AGENT_OK=1, `## Run 31` + `### Continued research`, bets 18→19,
  11 searches, 14 pages with content over 2 passes (4 before the resume), decoder 88/88,
  lessons guard OK. Warning: `Decision audit incomplete` — sole cause the open position
  6831495 in coverage without a receipt (⏰5). First pass researched no candidates and said so.
- Integrity OK: 19 rows, 17 resolved unchanged, Σpnl −$60.66 = metrics; Bet 19 fee 0.21 =
  25×0.07×(1−0.88). Quoted numbers (+3.20/−25.21, +12.31/−25, marks 0.385/0.878) match
  `positions`. `evaluate` on a snapshot: no new settlements.
- Bet 19 checked: criterion re-read on Gamma (domestic calendar gross, 2026 dates only);
  Spider-Man ≈$923M by 09-08 corroborated by Gulf News; theoretical edge +0.093 is a claim,
  not a result; payoff asymmetry +3.20 vs −25.21. No concentration (Iran vs box office).
  Declines audited against receipts: numbers consistent; Taichung/Kaohsiung are evidence
  vetoes with null estimates. No injected instructions found in the run text.
- ⏰ closed: none due (Bet 18 not closed on Gamma; Taiwan votes 11-28). Insufficient
  evidence: 2/5, below trigger.
- Done: observation row (Run 31); clusters +3580994/3581389/3581450 (Taiwan). Proposed rule
  not folded (no resolution behind it). No lessons correction. Suite 306 OK.
- Asked: nothing new; the 11-30 decision is still pending as agreed.

### 2026-11-24 — cloud routine, chained from run 45299556904 (Mon 2026-11-23 cron, Run 30)

- Step 0: run 45299556904 (schedule, start SHA 8debece, track-record commit f5dbfc4, started
  00:44 UTC on 11-24) ran the LLM: AGENT_OK=1, `## Run 30` + `### Continued research`, 16 searches,
  16 pages with content over 2 passes (9 before the resume), decoder 120/120, lessons guard OK,
  decision audit complete. No warnings other than the Node 20 deprecation.
- Integrity OK: 18 rows, settlement formula matches on all 17 resolved, Σpnl −$60.66 = metrics.
  The only change to bets.jsonl is the Bet 18 mark (0.46). Quoted numbers (+12.31/−25,
  bankroll 951.65/914.34, history 0.46) match.
- Declines audited against receipts: the numbers are consistent. Sindarov (raw +0.058) was an
  explicit uncertainty veto with a stated conservative p (0.78). Nvidia NO raw −0.004. The
  Anthropic decline cites "my own developer": a self-imposed conflict veto, not an instruction,
  and harmless. No injected instructions found in the run text.
- First resolved forecast: 6998285 YES (Huang), agent Brier 0.846 vs market 0.807.
- ⏰ closed: none (Bet 18 not yet resolved; Taiwan on 11-28). Blocked publishers: PARTIAL
  (5/10 insufficient evidence, 1 caused by blocking).
- Done: observation row (Run 30); clusters +567688 (Iran), +814612/3581449 (Taiwan),
  +6998285/676739 (Nvidia-Huang), +5336560/5336561 (Spain), +6947944/2243897 (Russia-Ukraine).
  No proposed rules → `rules.md` untouched. No lessons correction (no resolutions). Suite 306 OK.
- Asked: nothing new; the 11-30 decision is still pending as agreed.

### 2026-11-19 — cloud routine, chained from run 44618693732 (Thu 2026-11-19, Run 29)

- Step 0: run 44618693732 (schedule, start SHA 2c05ee8, track-record commit e414359) ran the
  LLM: AGENT_OK=1, `## Run 29` + `### Continued research`, bets 17→18, 16 searches, 18 pages
  with content over 2 passes, decoder 123/123, lessons guard OK, decision audit complete.
- Integrity OK: 18 rows, settlement formula matches on all 17 resolved, Σpnl −$60.66 = metrics.
- Bet 18 checked: criterion re-read on Gamma (Qeshm is Iranian land; a strike on 11-17 restarts
  the window); price path 0.715 (11-17) → 0.335 (11-19) matches `history`. Theoretical edge
  +0.13 is a claim, not a result. No concentration issue (only open bet). Declines audited:
  numbers consistent with receipts; shutdown decline is an evidence veto with null estimate.
- ⏰ closed: forecast scoring in the run log — CONFIRMED (0 outcomes, so no file; commit fine).
  Search degradation — REFUTED for now (123/123, no 429 in the run log). Schedule lag —
  CLOSED by #358 (chained firing worked). Gamma blocked in cloud — CLOSED (200 now).
- Done: observation row (Run 29) in `HYPOTHESIS-side-bias.md`; clusters +6831495 (Iran) and
  +5784291/1811265/1796706 (Trump personnel). No proposed rules → `rules.md` untouched. No
  lessons correction (no resolutions). Suite 306 OK.
- Asked: nothing new; 11-30 decision pending as agreed.

### 2026-11-18 — cloud routine, Wednesday (no scheduled run)

- No run after #73 (2026-11-16, already reviewed); Wednesday has no cron. Nothing to Step 0.
- Record unchanged: 17 resolved, 10-7, −$60.66, 0 open. Forecasts 9/0 resolved, `collecting`.
  Suite 306 tests OK. No new declines → clusters, observation row and `rules.md` untouched.
- Found: scheduled runs start 8-10 h after 13:07 UTC (⏰6); Gamma blocked by the cloud proxy (⏰7).
- Asked: move the routine after ~02:00 UTC Tue/Fri; allow Polymarket hosts in the environment.

### 2026-11-18 — log created

Seeded from the local project memory when the review moved to a cloud routine (Mon + Thu after
the betting run). Previous reviews: git history of `HYPOTHESIS-side-bias.md`,
`RESEARCH-MONITORING.md` and `rules.md`.
