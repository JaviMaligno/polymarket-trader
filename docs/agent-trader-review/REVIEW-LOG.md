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

_Updated 2026-12-15 (cloud routine, chained from run 49521756245 — Mon 12-14 cron, Run 36)._

- **Record:** 19 bets, 18 resolved, 11-7, P&L −$48.35, bankroll $951.65, verdict `too_few`
  (mean −$2.69/bet, CI [−11.46, +6.17]). **1 open ($25):**
  - Bet 19, NO on 678416 (Avengers: Doomsday top **domestic calendar-2026** gross, Box Office
    Mojo as of Dec 31) at 0.880, fee 0.07, p̂ YES 0.02; if won +$3.20, if lost −$25.21. Ends
    2027-01-08. 12-15: YES 0.163 (bid/ask 0.161/0.164), back down from 0.371 on 12-11; neither
    the agent nor I found why (Doomsday opens Dec 18; the opening-weekend ≥$400M market is at
    0.85). The entry p̂ 0.02 still looks overconfident whatever the outcome (see 12-11 entry).
    CLOB `prices-history` empty for this market (upstream gap).
- **Regime:** Sonnet 5.5 via OpenRouter + `search_mcp.py`, Mon + Thu 13:07 UTC. Since 12-01:
  per-market fees (#360) + six-stories shortlist (#361); side-bias count of this regime still 0
  bets (Runs 33-36). GitHub delays: Run 33 ~19 h, Run 34 ~13.8 h, Run 35 ~17.4 h, Run 36 ~21.6 h.
- **Funnel:** Run 36: 7 candidates/stories, 8 receipts (6 below threshold, 2 insufficient
  evidence on the same market 3399468), 0 proposals; no conservative edge above −0.01. First pass
  only 1 page with content and 2 stories: it read the 60 printed rows of the `candidates`
  listing as the whole list ("only 5 of 231 in 0.10-0.90"; the full list had ~75, ~12 of them
  non-noise) and then widened to 0.04-0.06 longshots, where a NO at ≥0.95 cannot clear 0.05 by
  construction. Fixed (#366) + rule/correction. Runs since 11-02: 14, bets 2 (≈0.5 bets/week).
- **Forecast scoring (#356):** 33 forecasts, 17 resolved / 10 stories, Brier agent 0.2837 vs
  market 0.2669 (diff +0.017, 97.5 % CI [−0.016, +0.055]), `collecting` (first look at 50 / 25
  stories). Run 36 added 3 outcomes (6947944, 2243897 YES; 6364436 NO). Clusters unchanged:
  Run 36's new markets (1117222 Cuba, 6072056 Anthropic valuation, 666824 US-Vietnam) are
  singletons; the rest already mapped.
- **November window: closed 2026-12-01 (operator, "sí a todo").** Keep the 0.05 bar on the
  conservative estimate, sizing and model; forecast scoring is the headline metric.
- **Fees:** per-market `feeSchedule.rate` since #360; Run 36 receipts consistent (the prose
  said "fee 0" for 6072056; its receipt correctly uses 0.05).
- **Cloud network:** Gamma, CLOB and job logs reachable anonymously; `gh api` (REST) works,
  including PR create/merge. No `mcp__github__*` tools in this environment.

### ⏰ Pendientes

1. **Bet 19 post-mortem (~Jan 1-8):** if it loses, append a lessons correction on the entry
   p̂ (record-opening + holiday multiple not modelled). Fold the Run 31 calendar-year/domestic
   rule then. Even if it wins, note the p̂ 0.02 vs a market that traded 0.12-0.37.
2. **#366 effect (Run 37):** its candidate count must come from the full filtered list (dozens
   in 0.10-0.90 before noise), not the printed rows; the shortlist should reach six stories in
   the first pass without longshot padding.
3. **Blocked publishers:** Run 36 1/7 candidates insufficient evidence (below the 50 % trigger),
   but 10 outlets blocked/empty and a first pass with 1 page. If a run is ≥50 % insufficient
   evidence from blocking again, implement a fetch fallback (inside Authority, 11-26 note).
4. **`forecast_clusters.json`:** extend every review with the new `declines.jsonl` receipts.
5. **Near-miss band:** 1796706 / 666659 / 7287077 / 5426105 (Dec 31).
6. **Review fire on skipped catch-up (PR #363):** confirm the next skipped catch-up (2027-01-02)
   logs "nothing to review" and fires no routine.
7. **Verdict bar:** 18/20 resolved. Bet 19 (Jan 8) + one more resolved bet reaches 20.

## Histórico

### 2026-12-15 — cloud routine, chained from run 49521756245 (Mon 12-14 cron, Run 36)

- Step 0: run 49521756245 (schedule, created 10:44 UTC 12-15, ~21.6 h late; start SHA 3fd5ea9,
  track-record commit 871461b) ran the LLM: AGENT_OK=1, `## Run 36` + `### Continued research`,
  10 searches, 24 fetches, 15 with content over 2 passes (1 before the resume), 176 s, decoder
  79/80, lessons guard OK, audit complete (7 candidates, `unlogged_candidate_ids` []), no failure
  signatures (the `--oprator` line is a workflow test).
- Integrity OK: 19 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics
  12-15 row ($951.65); bets delta only Bet 19's mark. Evaluate + forecast update on a snapshot:
  nothing new. Quoted if won/lost/bankroll for Bet 19 match `positions`.
- Declines: 8 receipts recomputed from bid/fee (e.g. 1117222 NO 0.899, cons. p 0.14 → −0.039 ✓;
  6072056 NO 0.959 + fee → 0.961, cons. 0.08 → −0.041 ✓). No injected instructions in run text.
  Blind intact (Run 36 section has no side split); suite 321 OK after #366.
- Finding: the first pass took the 60 printed rows of `candidates --research` (233 rows, no
  truncation notice) as the whole list. Verified by running step 2's filter on the full list the
  same morning: ~75 in band, ~12 non-noise stories never looked at (US x Iran ceasefire 7488575
  0.45, Avengers opening weekend, AI bubble, Venezuela leader, BoE/Fed January). It then padded
  with 0.04-0.06 longshots, structurally unable to clear 0.05.
- ⏰ closed: diversity (#361) CONFIRMED met (7 stories, but only after the resume → new ⏰2);
  prose-vs-measured CLOSED (close again: 5 + ~15 vs 10 searches / 15 pages); #365 CONFIRMED (no
  spurious unlogged id); near-miss 6364436 resolved NO, the side the agent leaned (cons. +0.039).
- Done: PR #366 squash-merged as 822e715 (listing says how many rows it did not print; also
  survives a priceless row — both CodeRabbit findings fixed, its re-review did not come back
  within ~7 min; CI green; branch `claude/candidates-truncation-notice` left on remote);
  observation row (Run 36); lessons correction (full-list filter, longshot padding); 2 rules
  folded into `rules.md` (Tooling and process). Clusters unchanged (new markets are singletons).
- Asked: nothing.

### 2026-12-11 — cloud routine, chained from run 48729180141 (Thu 12-10 cron, Run 35)

- Step 0: run 48729180141 (schedule, created 06:32 UTC 12-11, ~17.4 h late; start SHA 487aeea,
  track-record commit 4baf99d) ran the LLM: AGENT_OK=1, `## Run 35`, 14 searches, 21 fetches,
  12 with content, one pass (floor met), 174 s, decoder 80/80, lessons guard OK. Closes ⏰9 of
  the backup review (Thu run late, not missing). `Decision audit incomplete` warning: only cause
  `unlogged_candidate_ids: ["678416"]`, the held Bet 19 market in coverage (as Run 31 did).
- Integrity OK: 19 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics
  12-11 row ($951.65). Evaluate on a snapshot: no settlements. Quoted P&L/bankroll for Bet 19
  match `positions`. Forecast update: nothing beyond the 5 outcomes Run 35 committed.
- Declines: 6364436 recomputed (NO 0.90 + fee 0.0009 → 0.9009 vs held 0.94 → +0.039 ✓); 4
  evidence vetoes with null estimates, reasons consistent with blocked sources. No injected
  instructions in run text. Blind intact; suite 318 OK.
- Bet 19 criterion re-read (domestic calendar gross, BOM, Dec 31). Narrative check: the
  agent's own Run 35 revision ("coin flip") is plausible; the entry p̂ 0.02 was not → ⏰1.
- ⏰ closed: Thu-run-missing (late). Open-position-in-coverage recurred → fixed (PR #365,
  pre-agreed in the 11-26 review). Prose-vs-measured: close this run → ⏰7.
- Done: PR #365 squash-merged as 8b06788 (held market in coverage no longer counts as unlogged; CodeRabbit no findings, CI green; branch `claude/audit-held-position-coverage` left on remote); observation row
  (Run 35); clusters +6991847 (Russia-Ukraine). No proposed rules → `rules.md` untouched. No
  lessons correction (no resolution).
- Asked: nothing.

### 2026-12-11 — cloud routine, backup schedule (no chained fire)

- Step 0: **no run for Thu 2026-12-10** at 03:10 UTC (`actions/runs`: latest 47974559260, the
  Mon 12-07 run). Not a null run: never created. Not dispatched (⏰9).
- Snapshot of origin/main b45d109: summary unchanged (19 bets, 11-7, −$48.35, $951.65);
  `evaluate` no settlements; `forecast_score.py update` +5 → 14/8, diff +0.008, `collecting`.
  Suite 317 OK. Bet 19 YES 0.371 (against). 6364436 (near-miss, Dec 12) YES 0.105.
- No new run → no observation row, clusters, rules or lessons correction.
- Asked: nothing new.

### 2026-12-08 — cloud routine, chained from run 47974559260 (Mon 12-07 cron, Run 34)

- Step 0: run 47974559260 (schedule, created 02:54 UTC 12-08, ~13.8 h late; start SHA d04822d,
  track-record commit 2689211) ran the LLM: AGENT_OK=1, `## Run 34`, 16 searches, 12 pages with
  content in one pass (floor met, no resume), decoder 76/77, lessons guard OK, audit complete,
  no failure signatures (the `--oprator` error line is a workflow test).
- Integrity OK: 19 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics
  12-08 row ($951.65). Quoted P&L/bankroll for Bet 19 match. Evaluate already settled Bet 18 in
  the run; Gamma confirms (closed, NO).
- Declines spot-checked (2243499: NO 0.129 + fee → 0.1346 vs held p 0.14 → +0.005 ✓). No
  injected instructions in run text. Blind intact; suite 317 OK.
- ⏰ closed: Bet 18 CONFIRMED won (+$12.31, via a long UMA dispute; underlying strike not
  verified). Diversity PARTIAL → ⏰1. Near-miss: 5784291 resolved against the agent. Prose vs
  measured counts recurred → ⏰7.
- Done: observation row (Run 34); clusters +7643930/6935423 (Iran war), +691340 (Nvidia). No
  proposed rules → `rules.md` untouched. No lessons correction (Bet 18 exposed no process error).
- Asked: nothing.

### 2026-12-04 — cloud routine, chained from run 47296193269 (Thu 12-03 cron, Run 33)

- Step 0: run 47296193269 (schedule, created 08:17 UTC 12-04, ~19 h late; start SHA 408137d,
  track-record commit 1c113de) ran the LLM: AGENT_OK=1, `## Run 33` + `### Continued
  research`, 12 searches, 14 pages with content over 2 passes (7 before the resume), decoder
  94/96, lessons guard OK, audit complete, no failure signatures. Closes "Thu run missing" (late).
- Integrity OK: 19 rows, settlement formula matches on 17 resolved, Σpnl −$60.66 = metrics
  12-04 row; bets delta only marks. Quoted P&L/bankroll numbers match `positions`.
  `evaluate` on a snapshot: no settlements. Bet 18 still UMA-disputed (YES 0.145).
- Declines spot-checked (5784291: NO 0.78 + fee 0.01 → 0.7817 vs cons. 0.82 → +0.038 ✓).
  No injected instructions in run text (Anthropic markets self-declined as "my developer").
  Blind intact; suite 317 OK.
- ⏰ closed: fees (#360) CONFIRMED on 9/9 receipts; open-position-in-coverage CLOSED (clean in
  Runs 32-33); Thu-run-missing CLOSED (late). Diversity (#361) PARTIAL → ⏰2.
- Done: observation row (Run 33, first of the new regime); clusters +666659 (personnel),
  +7287077 (Nvidia), +5426105 (Iran war). No proposed rules → `rules.md` untouched. No lessons
  correction (no resolution).
- Asked: nothing.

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
