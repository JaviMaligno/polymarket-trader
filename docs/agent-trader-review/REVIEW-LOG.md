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

_Updated 2026-12-28 (cloud routine, chained from run 52406911503/1 — Mon 12-28 cron, Run 41, the
second research run under Sonnet 5.6)._

- **Record:** 23 bets, 18 resolved, 11-7, P&L −$48.35, bankroll $951.65, verdict `too_few`
  (mean −$2.69/bet, CI [−11.46, +6.17]). **5 open ($125):**
  - Bet 19, NO 678416 (Avengers top 2026 gross) at 0.880: YES 0.0015, effectively won (+$3.20,
    ends 2027-01-08).
  - Bet 20, YES 2431414 (OpenAI best Arena text model, style control off) at 0.602: now 0.868/0.869;
    Arena Dec 28 (agent): GPT-6.3 Astra 1,551, Gemini 4 Carbon 1,531. If won +$16.03, lost −$25.50.
  - Bet 21, NO 7506658 (Hasina enters Bangladesh by Dec 31) at 0.780: YES 0.011/0.014; France 24
    Dec 28: denied entry at Petrapole. If won +$7.05, lost −$25.00.
  - Bet 22, YES 7488575 (no US strike on Iranian land through Dec 31) at 0.820: now 0.91/0.92. The
    US struck Cuba on Dec 28, not Iran. If won +$5.49, lost −$25.00.
  - Bet 23, NO 8091304 (House passes articles of impeachment by Jan 31) at 0.900 (1 − bid 0.10),
    p̂ 0.01 (reviewer 0.02), fee $0.025; if won +$2.75, lost −$25.03. Criterion verified on Gamma
    (passage only). Weak point: the market at 0.115 prices a forced privileged vote after the Cuba
    strikes; the agent's own family of "leadership will not act fast" reads is the same tone-reading
    that just failed on Cuba (below). Concentration OK: five different stories.
- **Regime:** since 2026-12-22 (operator, #368) Sonnet 5.6 for researcher and reviewer. Mon + Thu
  13:07 UTC; Run 41 started ~10.2 h late. Count of this regime: 3 placed (Bets 21-23), 0 resolved.
- **Funnel (Run 41):** 6 candidates, 6 stories (target met exactly, so no resume), 20 pages with
  content in one pass (278 s, vs 62 pages / 22 candidates in Run 40), 20 searches, decoder 133/136,
  2 insufficient-evidence (Commanders: game not played; Huang: NYT/Reuters/BBC blocked), 1 proposal,
  1 review, 1 bet, audit complete. Three declines rest on one opened page each (the agent says so).
  Runs since 11-30: Bets 19-23 ≈ 1 bet/week.
- **Forecast scoring:** 50 forecasts, 21 resolved / 12 stories, Brier agent 0.3375 vs market 0.3154
  (diff +0.022, 97.5 % CI [−0.011, +0.063]), `collecting` (first look at 50 / 25 stories; ~Feb 2027).
  The two new resolutions are Run 40's Cuba declines (p_yes 0.015 and 0.01, market ~0.07, resolved
  YES after the Dec 28 strike): the 0.05 bar alone kept them from being −$50. Lessons correction +
  rule folded.
- **Verdict bar arrives Jan 1-2:** Bets 20-22 end Jan 1 → 21 resolved. Reads `no_edge` in every case
  (all three win: mean ≈ −$0.94/bet over 21). The review that reaches it brings the decision with
  numbers; forecast scoring stays the headline (12-01).
- **Cloud network:** Gamma, CLOB, job logs and `gh api` (REST) work.

### ⏰ Pendientes

1. **Bets 20, 21, 22 post-mortems (Jan 1-4; Bet 22's market stays open to Jan 3 IRST):** Bet 20 —
   if it loses, lessons correction on the leaderboard view. Bet 21 — expected win; note the market
   held 0.25 until Dec 27 against p̂ 0.04. Bet 22 — if a strike happens, note the uncaused Dec 24
   repricing it faded and the Cuba strike as a precedent.
2. **Verdict at n≥20 (first review after Jan 1):** bring the decision (it reads `no_edge`) with the
   forecast state and the first resolutions of the Sonnet 5.6 regime.
3. **Bet 19 post-mortem (~Jan 8):** expected win; note p̂ 0.02 vs a market that traded 0.12-0.45;
   fold the Run 31 calendar-year/domestic rule then.
4. **#369 effect:** no wide-spread candidate in Run 41, so untested. Check at the next run that has one.
5. **Run depth (Run 42):** Run 41 had 6 candidates and 20 pages, a third of Run 40. If Run 42 again
   lists ≤6 candidates, check whether step 2's filter shrank (holiday market supply vs a harness
   cause) before calling it discipline.
6. **Bet 23 (Jan 3-31):** watch for a Judiciary markup or leadership backing a floor vote (the
   falsifier). Post-mortem at resolution (~Feb 1).
7. **`forecast_clusters.json`:** extend every review with the new `declines.jsonl` receipts.
8. **Near-miss band (all resolve Dec 31, check Jan 1-2):** 1796706 Lutnick, 666659 Hegseth,
   7287077 Huang, 5426105 Syria-Yemen.
9. **Review fire on skipped catch-up (PR #363):** confirm the 2027-01-02 catch-up skips and fires
   nothing.

## Histórico

### 2026-12-28 — cloud routine, chained from run 52406911503/1 (Mon 12-28 cron, Run 41)

<!-- reviewed-run: 52406911503/1 -->

- Step 0: run 52406911503 attempt 1 (schedule, created 23:17 UTC, ~10.2 h late; start SHA 9160728,
  track-record commit cef12a0) ran the LLM: AGENT_OK=1, `## Run 41`, model
  `anthropic/claude-sonnet-5.6`, 20 searches, 33 fetches, 20 with content in one pass, 278 s,
  decoder 133/136, lessons guard OK, entry audit 1 entry, audit complete, no failure signatures (the
  `--oprator` line is a workflow test).
- Integrity OK: 23 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics 12-28
  row ($951.65). No open bet past its end date. Forecast update in the run added 1107582 and 1439093
  (both YES). Gamma marks match the run's `positions`.
- Bet 23: criterion re-read (passage by simple majority; tabling/referral do not count); entry 0.90
  = 1 − bid 0.10 with 1 % fee, reviewed edge +0.079. Declines recomputed from bid/ask: Cuba blackout
  YES 0.45 vs cons. 0.40, Crimean Bridge YES 0.73 vs 0.68, Israel airspace NO 0.84 vs cons. 0.85
  (+0.01) — all below the bar. No injected instructions in run text. Blind intact; suite 346 OK.
- Found: Run 40's two Cuba declines (p_yes 0.01-0.015) resolved YES four days later; lessons
  correction + rule in `rules.md` (a sub-0.03 p_yes on an action a leader is weighing needs a
  concrete blocker).
- ⏰ closed: chained delivery CONFIRMED (Runs 40 and 41 chained and landed the same day; the 12-17
  gap stays unexplained, not recurring); blocked publishers CLOSED (2/6 insufficient, 1 from blocked
  publishers, below 50 % twice). #369 untested → ⏰4. New ⏰5 (run depth), ⏰6 (Bet 23).
- Done: observation row (Run 41); clusters +5 markets; 1 rule in `rules.md`; lessons correction.
- Asked: nothing; heads-up that the verdict bar arrives Jan 1-2 and will read `no_edge`.


### 2026-12-24 — cloud routine, chained from run 51653031063/1 (Thu 12-24 cron, Run 40)

<!-- reviewed-run: 51653031063/1 -->

- Step 0: run 51653031063 attempt 1 (schedule, created 19:29 UTC, ~6.4 h late; start SHA e189572 =
  #368, track-record commit d065b41) ran the LLM: AGENT_OK=1, `## Run 40` + two `### Continued
  research`, model `anthropic/claude-sonnet-5.6`, 45 searches, 93 fetches, 62 with content over
  3 passes, 1,488 s, decoder 216/226, lessons guard OK, entry audit 2 entries, no failure signatures
  (the `--oprator` line is a workflow test). `Decision audit incomplete`: only `unlogged` 1426260.
- Integrity OK: 22 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics 12-24
  row ($951.65). No open bet past its end date (no evaluate). Forecast update added 678445 NO.
  Quoted if won/lost/bankroll for all four open bets match `positions`.
- Bets 21-22: criteria re-read on Gamma and match the agent's reading; narrative risks in Estado
  actual. No injected instructions in run text. Blind intact (no side split in Run 40); suite 344 OK.
- Found: `decline` reused the entry gate's 3 % spread cap, so 1426260 (0.521/0.577 after the 18:00
  UTC Trump-NBC jump) could not get a receipt in three attempts → PR #369. The agent's retry script
  also re-appended five receipts (harmless: audit and scoring keep one per market) → rule folded.
- ⏰ closed: six stories CONFIRMED met (11); blocked publishers not decisive this run → ⏰6; Run 37-38
  missing reviews unexplained → ⏰5; Bets 19/20 carried (now ⏰1, ⏰3); verdict date moved to Jan 1-2.
- Done: PR #369 (decline receipts at any spread); observation row (Run 40); clusters +16 markets;
  1 rule in `rules.md` (retry only the failed decline). No lessons correction (no resolution).
- Asked: nothing; heads-up that the verdict bar arrives Jan 1-2 and will read `no_edge`.

### 2026-12-21 — cloud routine, chained from run 50905134774 (Mon 12-21 cron, Run 39) + Runs 37-38

- Step 0, three runs, all ran the LLM (AGENT_OK=1, new `## Run` sections, lessons guard OK, no
  failure signatures; the `--oprator` line is a workflow test):
  - 50124867495 (schedule, Thu 12-17, created 18:20 UTC, start 9c2ccb7, commit c93db73): Run 37,
    16 searches, 15 pages with content over 2 passes (10 before the resume), decoder 105/106. Audit
    incomplete: 2431414 (rejected by `record`) and 6439064 without receipts.
  - 50134601636 (operator dispatch after #367, start e3195e4, commit 3168d28): Run 38, 10 searches,
    13 pages over 2 passes (3 before the resume), audit complete.
  - 50905134774 (schedule, Mon 12-21, created 21:37 UTC, start 3168d28, commit b06342b): Run 39,
    13 searches, 14 pages in one pass, decoder 73/74, audit complete, Bet 20 placed.
- Found: the retired CLOB `prices-history` (HTTP 410) blocked every `record` from about Runs 35-36
  until #367; the 12-11 and 12-15 reviews read the empty history as an upstream gap and missed it.
  The operator fixed it the same day (#367). Rule folded so the agent reads the status code.
- Found: Runs 37 and 38 fired the review routine (HTTP 200) but no review reached this log, and the
  Fri 12-18 backup did not either → ⏰4. I cannot see those sessions from here.
- Integrity OK: 20 rows, settlement formula matches on 18 resolved, Σpnl −$48.35 = metrics 12-21 row
  ($951.65). No open bet past its end date (no evaluate needed); forecast update on a snapshot: +0
  (Run 37 had already added 6367369 YES). Quoted if won/lost/bankroll for Bets 19-20 match
  `positions`. Gamma at review time: 2431414 bid/ask 0.601/0.602, Anthropic 0.365, Google 0.038.
- Bet 20 narrative check (see Estado actual): plausible but weaker than its rationale reads; ⏰1.
  Concentration OK (unrelated to Bet 19). No injected instructions in run text (the agent's own
  conflict note about Anthropic is a disclosure, not an instruction). Blind intact; suite 329 OK.
- ⏰ closed: #366 effect CONFIRMED (Run 38 counted ~60 in the full filtered set); six stories
  PARTIAL → ⏰5; audit-incomplete of Run 37 CLOSED by #367 (Runs 38-39 complete); blocked publishers
  PARTIAL → ⏰6; near-miss band still open (all four end Dec 31) → ⏰8.
- Done: observation rows (Runs 37, 38, 39); clusters +9 markets; 2 rules folded into `rules.md`
  (Run 37 HTTP status, Run 39 sibling news). No lessons correction (no resolution).
- Asked: nothing; heads-up that the verdict bar arrives ~Jan 8 and will read `no_edge`.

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
