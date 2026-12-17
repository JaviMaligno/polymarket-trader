#!/usr/bin/env python3
"""Agent-Trader experiment — Claude (the agent) IS the signal.

LLM-as-trader benchmark on Polymarket. The harness fetches researchable candidate
markets (free Gamma API), records the agent's hold-to-resolution paper bets net of
spread, and evaluates calibration + P&L as markets resolve. The DECISION layer is the
agent itself (research per market via web + reasoning), not a hardcoded signal.

Bankroll: $1000 hypothetical, flat $25/bet to start (clean evaluation; evolve to
edge-sized once calibration data exists). Universe: researchable (politics/geo/macro/
policy/tech) + crypto catalysts; per-market research. Cadence: weekly + short-horizon.

Log: bets.jsonl — rows are only ever appended by `record`; `evaluate` updates an existing
row in place (status/pnl on resolution, mark_yes_price weekly) and never deletes one.
Lessons: lessons.md (loaded into future decisions).
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import tempfile
import requests

HERE = Path(__file__).resolve().parent
BETS = HERE / "bets.jsonl"
GAMMA = "https://gamma-api.polymarket.com/markets"
BANKROLL0 = 1000.0
DEFAULT_STAKE = 25.0


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_dt(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def fetch_candidates(horizon_days=45, min_liquidity=20000, max_spread=0.03,
                     min_vol24=5000, pages=6, page_size=100):
    """Active binary markets resolving within horizon, liquid, tradeable spread."""
    now = _now()
    out = []
    for p in range(pages):
        r = requests.get(GAMMA, params={
            "closed": "false", "active": "true", "limit": page_size,
            "offset": p * page_size, "order": "volume24hr", "ascending": "false",
        }, timeout=30)
        if r.status_code != 200:
            break
        batch = r.json()
        if not batch:
            break
        for m in batch:
            try:
                end = _parse_dt(m.get("endDate"))
                if end is None or end <= now:
                    continue
                if (end - now).days > horizon_days:
                    continue
                if m.get("closed") or not m.get("acceptingOrders", True):
                    continue
                outs = json.loads(m.get("outcomes", "[]"))
                if [o.lower() for o in outs] != ["yes", "no"]:
                    continue
                liq = float(m.get("liquidityNum") or m.get("liquidity") or 0)
                spread = float(m.get("spread") or 1)
                v24 = float(m.get("volume24hr") or 0)
                if liq < min_liquidity or spread > max_spread or v24 < min_vol24:
                    continue
                prices = json.loads(m.get("outcomePrices", "[]"))
                events = m.get("events")
                events = [e for e in (events if isinstance(events, list) else [])
                          if isinstance(e, dict) and e.get("id") is not None]
                out.append({
                    "event_id": str(events[0]["id"]) if events else None,
                    "event_title": events[0].get("title") if events else None,
                    "market_id": str(m.get("id")), "slug": m.get("slug"),
                    "question": m.get("question"), "end_date": m.get("endDate"),
                    "days_left": (end - now).days,
                    "yes_price": float(prices[0]) if prices else None,
                    "best_bid": float(m.get("bestBid") or 0),
                    "best_ask": float(m.get("bestAsk") or 0),
                    "spread": spread, "liquidity": round(liq),
                    "volume24hr": round(v24), "condition_id": m.get("conditionId"),
                    "feesEnabled": m.get("feesEnabled"), "feeType": m.get("feeType"),
                    "feeSchedule": m.get("feeSchedule"),
                    "description": (m.get("description") or "")[:300],
                })
            except (ValueError, TypeError, KeyError):
                continue
    # de-dup by market_id, sort by liquidity
    seen, uniq = set(), []
    for c in sorted(out, key=lambda x: -x["liquidity"]):
        if c["market_id"] not in seen:
            seen.add(c["market_id"])
            uniq.append(c)
    return uniq


def diversify(cands):
    """Round-robin over Polymarket events: the most liquid market of every event first,
    then each event's second market, and so on; liquidity order inside each round.

    Sorted by liquidity alone, a few stories fill the list (November 2026: 6 resolved
    forecasts from 3 stories), and correlated forecasts add little evidence. A market
    without an event counts as its own story."""
    rounds, seen = [], {}
    for c in sorted(cands, key=lambda x: -x["liquidity"]):
        key = c.get("event_id") or f"market:{c['market_id']}"
        depth = seen.get(key, 0)
        seen[key] = depth + 1
        if depth == len(rounds):
            rounds.append([])
        rounds[depth].append(c)
    return [c for r in rounds for c in r]


import re

_SPORTS_NOISE = re.compile(
    r"world cup|win on \d{4}-\d{2}-\d{2}| vs\.? | vs | end in a draw|"
    r"\bnba\b|\bnfl\b|\bmlb\b|\bnhl\b|premier league|champions league|"
    r"super bowl|\bufc\b|\bf1\b|grand prix|tennis|golf|cricket|"
    r"\bup or down\b|hit \$.* (?:today|by end of (?:the )?(?:day|hour))", re.I)


CANDIDATES_PRINTED = 60


def _price(x):
    return '  -  ' if x is None else f"{x:.3f}"


def candidate_lines(cands, limit=CANDIDATES_PRINTED):
    """The `candidates` listing. It prints the first `limit` rows only, so when it cuts
    it says so: Run 36 (2026-12-15) read the 60 printed rows of 231 as the whole list and
    reported "only 5 between 0.10 and 0.90" when the full list held about 75."""
    lines = [f"  [{c['market_id']}] ev={c.get('event_id') or '-':>7} "
             f"yes={_price(c['yes_price'])} spr={c['spread']:.3f} "
             f"liq={c['liquidity']:>7d} {c['days_left']:>3d}d  {c['question'][:62]}"
             for c in cands[:limit]]
    if len(cands) > limit:
        lines.append(f"  ... {len(cands) - limit} more not printed (showing {limit} of "
                     f"{len(cands)}). This listing is not the whole set: filter the full "
                     f"list in Python as step 2 says.")
    return lines


def is_researchable(question: str) -> bool:
    """Exclude pure-sports / intraday-noise markets where research gives no edge."""
    return not _SPORTS_NOISE.search(question or "")


def _entry_and_pnl_factors(side, best_bid, best_ask):
    """Entry price you actually pay (cross the spread), and the gross payout multiple
    if you win. YES: pay ask. NO: pay (1 - bid) [= No ask]."""
    if side.upper() == "YES":
        entry = best_ask if best_ask > 0 else None
    else:
        entry = (1 - best_bid) if best_bid > 0 else None
    return entry


# Polymarket taker fees. The exchange charges fee = C x feeRate x p x (1-p) per
# https://docs.polymarket.com/polymarket-learn/trading/fees — takers only, makers
# never, and nothing on winnings. Every bet here crosses the spread, so every bet
# is a taker; hold-to-resolution means the entry leg is the only one charged.
# The rate is PER MARKET, not global. Gamma's `feeSchedule.rate` is the rate the
# exchange charges on that market and is authoritative; `feeType` is only a label
# (e.g. `zero_fees` carries rate 0). Whole categories (geopolitics) are fee-free.
# The label table below is the fallback for payloads without a usable schedule,
# from https://docs.polymarket.com/trading/fees (read 2026-12-01).
FEE_RATES = {
    "zero_fees": 0.0,
    "politics_fees": 0.01,
    "politics_elections_fees": 0.05,
    "economics_fees": 0.01,
    "finance_prices_fees": 0.05,
    "sports_fees_v2": 0.05,
    "crypto_fees_v2": 0.01,
    "crypto_btc_5m_15m_fees": 0.05,
    "culture_fees": 0.01,
    "tech_fees": 0.05,
}
# An unrecognised label without a schedule is charged at the dearest published rate
# rather than waved through at zero: a fee model may only ever overstate cost.
FEE_RATE_UNKNOWN = 0.05


def _schedule_rate(market):
    schedule = market.get("feeSchedule")
    if not isinstance(schedule, dict):
        return None
    rate = schedule.get("rate")
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        return None
    if not 0 <= rate < 1:
        return None
    return float(rate)


def fee_rate(market):
    """Taker fee rate for a Gamma market payload. 0.0 when fees are off."""
    if not market.get("feesEnabled"):
        return 0.0
    scheduled = _schedule_rate(market)
    if scheduled is not None:
        return scheduled
    fee_type = market.get("feeType")
    if not fee_type:
        return 0.0
    return FEE_RATES.get(fee_type, FEE_RATE_UNKNOWN)


def fee_amount(stake, entry, rate):
    """Entry taker fee in dollars.

    shares = stake / entry and p = entry, so shares x rate x p x (1 - p)
    collapses to stake x rate x (1 - entry). p(1-p) is symmetric, so the side
    taken cannot change the per-share fee.
    """
    return round(stake * rate * (1 - entry), 4)


def resolve_pnl(stake, entry, won, fee):
    """Realised P&L at resolution, net of the entry fee."""
    gross = (stake / entry - stake) if won else -stake
    return round(gross - fee, 2)


def record_bet(market, side, my_prob, rationale, stake=DEFAULT_STAKE, confidence=None):
    """Legacy prose-only entry is intentionally disabled."""
    raise ValueError('structured proposal required: use record <proposal.json>')


def _build_bet(market, side, my_prob, rationale, stake=DEFAULT_STAKE, confidence=None):
    """Construct a row; only entry_gate may append after independent review."""
    entry = _entry_and_pnl_factors(side, market["best_bid"], market["best_ask"])
    if not entry or entry <= 0 or entry >= 1:
        raise ValueError(f"bad entry price {entry}")
    yes_p = market["yes_price"]
    fair = my_prob if side.upper() == "YES" else (1 - my_prob)
    edge = fair - entry  # expected value per $1 of contract, net of spread
    bet = {
        "bet_id": f"b{int(_now().timestamp())}_{market['market_id']}",
        "placed_at": _now().isoformat(),
        "market_id": market["market_id"], "slug": market["slug"],
        "question": market["question"], "end_date": market["end_date"],
        "side": side.upper(), "my_prob_yes": round(my_prob, 4),
        "market_yes_price": yes_p, "entry_price": round(entry, 4),
        "spread": market["spread"], "stake": stake,
        "edge_per_contract": round(edge, 4), "confidence": confidence,
        "rationale": rationale, "status": "open",
        "resolved_outcome": None, "pnl_net": None,
    }
    rate = fee_rate(market)
    bet["fee_rate"] = rate
    bet["fee_paid"] = fee_amount(stake, entry, rate)
    return bet


def load_bets():
    if not BETS.exists():
        return []
    with BETS.open(encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def _fetch_market(market_id):
    r = requests.get(f"{GAMMA}/{market_id}", timeout=30)
    return r.json() if r.status_code == 200 else None


def _write_bets(bets):
    """Rewrite the track record atomically.

    `evaluate` updates rows in place, so it has to rewrite the whole file — and a
    truncated `bets.jsonl` is the only unrecoverable failure this experiment has.
    Write a sibling temp file and `os.replace` it in, so an interrupted run leaves
    the previous track record intact.
    """
    fd, tmp = tempfile.mkstemp(dir=str(BETS.parent), prefix=".bets-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            for b in bets:
                fh.write(json.dumps(b, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, BETS)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def evaluate():
    """Re-fetch open bets; if resolved, compute pnl_net and update the log in place.

    Also snapshots the current YES price of every still-open bet into `mark_yes_price`.
    Polymarket's formal resolution can lag the real-world outcome by weeks (Bet 1 traded
    at 0.0005 for a fortnight after expiry while `closed` stayed false), and a decided-
    but-unbooked position silently flatters the headline record. The mark is what lets
    the summary/email/metrics disclose those without touching the resolved-only stats.
    """
    bets = load_bets()
    changed = False
    for b in bets:
        if b["status"] != "open":
            continue
        try:
            # RequestException also covers requests' JSONDecodeError: a transport
            # failure and a garbled body are the same "try again next run" case.
            # Anything else (schema drift, a bug here) propagates instead of being
            # silently swallowed into a stale record.
            m = _fetch_market(b["market_id"])
        except requests.RequestException as e:
            print(f"  warn: fetch failed for {b['market_id']}: {e}")
            continue
        if not m:
            continue
        prices = json.loads(m.get("outcomePrices", "[]"))
        if not prices:
            continue
        if not m.get("closed"):
            mark = round(float(prices[0]), 4)
            # marked_at is the date the mark was last OBSERVED, not last changed —
            # an unchanged price still means "this is today's price".
            marked_at = _now().date().isoformat()
            if b.get("mark_yes_price") != mark or b.get("marked_at") != marked_at:
                b["mark_yes_price"] = mark
                b["marked_at"] = marked_at
                changed = True
            continue
        yes_won = float(prices[0]) > 0.5
        won = (yes_won and b["side"] == "YES") or ((not yes_won) and b["side"] == "NO")
        entry = b["entry_price"]
        # Rows predating the fee model carry no fee_paid; treat it as zero rather
        # than re-deriving it here, so evaluate stays deterministic and offline.
        b["pnl_net"] = resolve_pnl(b["stake"], entry, won, b.get("fee_paid") or 0.0)
        b["resolved_outcome"] = "YES" if yes_won else "NO"
        b["status"] = "won" if won else "lost"
        changed = True
    if changed:
        _write_bets(bets)
    return bets


def summary():
    bets = load_bets()
    closed = [b for b in bets if b["status"] in ("won", "lost")]
    openb = [b for b in bets if b["status"] == "open"]
    pnl = sum(b["pnl_net"] for b in closed if b["pnl_net"] is not None)
    wins = sum(1 for b in closed if b["status"] == "won")
    # Brier on resolved (my_prob_yes vs actual yes outcome)
    brier = None
    if closed:
        sq = [(b["my_prob_yes"] - (1 if b["resolved_outcome"] == "YES" else 0)) ** 2
              for b in closed]
        brier = round(sum(sq) / len(sq), 4)
    print(f"bets: {len(bets)}  open: {len(openb)}  resolved: {len(closed)}")
    if closed:
        print(f"record: {wins}-{len(closed)-wins}  hit_rate: {wins/len(closed):.2%}")
        print(f"P&L net: ${pnl:+.2f}  bankroll: ${BANKROLL0 + pnl:.2f}  Brier: {brier}")
    hr = _honest_record(bets)
    if hr and hr["n_pending"]:
        print(f"mark-to-market: {hr['wins']}-{hr['losses']}  P&L ${hr['pnl']:+.2f}  "
              f"bankroll: ${hr['bankroll']:.2f}  "
              f"({hr['n_pending']} open position(s) already decided by the market)")
    print(f"capital at risk (open): ${sum(b['stake'] for b in openb):.0f}")


def _honest_record(bets):
    """Resolved record plus open positions the market has already decided (mark-to-market).

    Lives in metrics.py (pure, no network); imported lazily so this module keeps working
    if metrics.py is unavailable. Returns None when it can't be computed — but says so:
    silently dropping the disclosure is how a flattered headline gets shipped.
    """
    try:
        import metrics as _metrics
        return _metrics.honest_record(bets)
    except ImportError:
        return None
    except Exception as e:
        print(f"  warn: mark-to-market unavailable ({type(e).__name__}: {e})")
        return None


def _mark_outcome(b):
    try:
        import metrics as _metrics
        return _metrics.mark_outcome(b)
    except ImportError:
        return None
    except Exception as e:
        print(f"  warn: mark unavailable for {b.get('bet_id')} "
              f"({type(e).__name__}: {e})")
        return None


# --- Open positions: every price tagged with the frame it lives in -------------------
#
# Two frames exist and they are NOT interchangeable:
#   HELD frame  — the price of the token you actually own (YES token for a YES bet, NO
#                 token for a NO bet). `entry_price` is always in this frame.
#   YES frame   — the market's YES price. `market_yes_price` and `mark_yes_price` are
#                 always in this frame, whichever side was taken.
# Mixing them is not hypothetical. lessons.md quotes bet 7 (a NO position) in the YES frame
# twice: Run 11 "current YES=0.595" and Run 12 "mark YES=0.325". Read as this position's
# entry and mark they imply a 0.27 move; in the held frame the move is 0.620 -> 0.675, i.e.
# +0.055 — about a fifth of that. The old email table invited precisely that subtraction:
# an unlabelled "Entry" column (held frame, 0.62 on a NO) sat next to "Mark (YES)".
# Anything that reports on an open position must go through these two functions.

_MISSING = "—"


def open_positions(bets):
    """One row per OPEN bet, with every price labelled by frame. Pure — no network.

    Returned keys:
      bet_id, side, question, end_date, stake, confidence
      entry_held  — entry in the HELD-token frame (= entry_price, as logged)
      mark_held   — last mark in the HELD-token frame (mark_yes_price for YES,
                    1 - mark_yes_price for NO); None when there is no mark
      delta_held  — mark_held - entry_held, i.e. the move in your favour; None w/o a mark
      entry_yes   — entry in the YES frame (= market_yes_price at the time of the bet)
      mark_yes    — last mark in the YES frame (= mark_yes_price, as logged)
      marked_at   — the date the mark was last observed
      decided     — metrics.mark_outcome(): 'pending_win' / 'pending_loss' / None

    CAVEAT, and it is not cosmetic: `entry_held` is the price actually PAID, i.e. the ask
    after crossing the spread, while `mark_held` derives from `outcomePrices` (a mid),
    which crosses nothing. So `delta_held` is APPROXIMATE and slightly PESSIMISTIC versus
    a like-for-like mid-to-mid comparison — by roughly the half-spread paid on entry. It
    is a position-tracking number, not a realisable P&L; the realisable figure only exists
    at resolution (`pnl_net`) or in metrics' mark-to-market for already-decided positions.
    """
    # Bankroll from FORMALLY RESOLVED bets only — the same base metrics reports. The
    # projections below are what that bankroll becomes if one position resolves; every
    # other open position stays open in both branches, so they are per-position figures,
    # not a portfolio scenario.
    resolved_pnl = sum(b.get("pnl_net") or 0.0
                       for b in bets if b.get("status") in ("won", "lost"))
    bankroll_now = BANKROLL0 + resolved_pnl

    rows = []
    for b in bets:
        if b.get("status") != "open":
            continue
        entry_held = b.get("entry_price")
        mark_yes = b.get("mark_yes_price")
        if mark_yes is None:
            mark_held = delta = None
        else:
            mark_yes = float(mark_yes)
            # Case-normalised on purpose: a lowercase "yes" compared exactly would fall
            # into the NO branch and complement the mark — a silent frame inversion, the
            # one failure this whole function exists to make impossible. record_bet
            # writes side.upper(), so this only ever matters for hand-edited rows.
            is_yes = str(b.get("side") or "").upper() == "YES"
            mark_held = round(mark_yes if is_yes else 1 - mark_yes, 4)
            delta = (round(mark_held - float(entry_held), 4)
                     if entry_held is not None else None)
        rows.append({
            "bet_id": b.get("bet_id"), "side": b.get("side"),
            "question": b.get("question"), "end_date": b.get("end_date"),
            "stake": b.get("stake"), "confidence": b.get("confidence"),
            "entry_held": entry_held, "mark_held": mark_held, "delta_held": delta,
            "entry_yes": b.get("market_yes_price"), "mark_yes": mark_yes,
            # NOT `or 0.0`: a missing edge would print as "+0.000", i.e. a measured zero,
            # inventing the one number this view exists to stop inventing. None renders
            # as the em-dash in both the ASCII table and the email.
            "edge_at_entry": b.get("edge_per_contract"),
            "marked_at": b.get("marked_at"), "decided": _mark_outcome(b),
            # Both branches of the resolution, computed by the same resolve_pnl() the
            # evaluator will use, so the agent quotes them instead of doing the
            # arithmetic in prose. Run 18 projected "+$15 / bankroll ~$942" for a
            # position whose payout is stake/entry - stake = +$5.12 (bankroll $932.29).
            **_projection(b, entry_held, bankroll_now),
        })
    return rows


def _projection(b, entry_held, bankroll_now):
    """What this position books on each outcome, and the bankroll it leaves behind."""
    if not entry_held:
        return {"payout_if_won": None, "loss_if_lost": None,
                "bankroll_if_won": None, "bankroll_if_lost": None}
    stake, fee = b.get("stake"), b.get("fee_paid") or 0.0
    won = resolve_pnl(stake, entry_held, True, fee)
    lost = resolve_pnl(stake, entry_held, False, fee)
    return {"payout_if_won": won, "loss_if_lost": lost,
            "bankroll_if_won": round(bankroll_now + won, 2),
            "bankroll_if_lost": round(bankroll_now + lost, 2)}


def format_positions(rows) -> str:
    """Deterministic ASCII table of `open_positions` rows. Frames named in the headers."""
    if not rows:
        return "no open positions."

    def num(v, sign=False):
        if v is None:
            return _MISSING
        return f"{v:+.3f}" if sign else f"{v:.3f}"

    def money(v, sign=False):
        if v is None:
            return _MISSING
        return f"{v:+.2f}" if sign else f"{v:.2f}"

    hdr = ["side", "entry(held)", "mark(held)", "delta(held)", "edge@entry",
           "entry(YES)", "mark(YES)", "decided", "stake", "if won", "if lost",
           "bankroll if won", "bankroll if lost", "marked", "resolves", "question"]
    body = [[
        str(r["side"]), num(r["entry_held"]), num(r["mark_held"]),
        num(r["delta_held"], sign=True), num(r["edge_at_entry"], sign=True),
        num(r["entry_yes"]), num(r["mark_yes"]),
        {"pending_win": "WIN", "pending_loss": "LOSS"}.get(r["decided"], ""),
        f"${r['stake']:.0f}" if r["stake"] is not None else _MISSING,
        money(r["payout_if_won"], sign=True), money(r["loss_if_lost"], sign=True),
        money(r["bankroll_if_won"]), money(r["bankroll_if_lost"]),
        str(r["marked_at"] or _MISSING), str(r["end_date"] or "")[:10],
        (r["question"] or "")[:60],
    ] for r in rows]
    w = [max(len(h), *(len(row[i]) for row in body)) for i, h in enumerate(hdr)]
    line = "  ".join(h.ljust(w[i]) for i, h in enumerate(hdr)).rstrip()
    out = [line, "-" * len(line)]
    out += ["  ".join(c.ljust(w[i]) for i, c in enumerate(row)).rstrip() for row in body]
    out += [
        "",
        "(held) = frame of the token you own: YES token for a YES bet, NO token for a NO "
        "bet.",
        "(YES)  = the market's YES price, whichever side was taken. entry(YES) is the YES "
        "price when the bet was placed; mark(YES) is the latest observed YES price.",
        "delta(held) = mark(held) - entry(held). APPROXIMATE and slightly pessimistic: "
        "entry(held) is the ask actually paid (spread crossed), the mark is a mid "
        "(spread not crossed). Not a realisable P&L.",
        "The entry(YES)/mark(YES) pair is mid-to-mid, so the move it implies is LARGER "
        "than delta(held) by the half-spread paid on entry. delta(held) is the position's "
        "number; the YES pair is the market's quote.",
        "Never subtract across frames — entry(held) minus mark(YES) is meaningless.",
        "if won / if lost = the P&L this position books on each outcome, from the same "
        "resolve_pnl() the evaluator uses (payout = stake/entry - stake, net of the "
        "entry fee already paid). Quote these; do not recompute them in prose.",
        "bankroll if won / if lost = today's resolved-only bankroll plus that outcome. "
        "One position at a time: every OTHER open position is still open in both "
        "columns, so these are not a portfolio scenario.",
        "edge@entry is the edge as of ENTRY. Never re-derive an edge by comparing p_hat "
        "to today's mark — that number grows as the position wins and is not an edge.",
    ]
    return "\n".join(out)


PRICE_HISTORY = "https://data-api.polymarket.com/v2/prices-history"


def yes_history(market, interval="max", fidelity=60):
    """Read all Data API pages for this market's YES token, in the review packet format."""
    tokens = market.get("clobTokenIds")
    if isinstance(tokens, str):
        tokens = json.loads(tokens)
    if not isinstance(tokens, list) or not tokens or not tokens[0]:
        raise ValueError("price history requires a YES token")
    # For max, 12h buckets cover the full lifetime. Keep the last observation
    # per UTC day for the daily view. The entry gate always requests hourly data.
    daily = fidelity == 1440
    params = {"token_id": tokens[0], "interval": interval, "limit": 1000,
              "bucket_seconds": 43200 if daily else fidelity * 60}
    seen = set()
    points = {}
    while True:
        response = requests.get(PRICE_HISTORY, params=params, timeout=30)
        response.raise_for_status()
        page = response.json()
        if not isinstance(page, dict) or not isinstance(page.get("data"), list):
            raise ValueError("invalid price history response")
        for point in page["data"]:
            if not isinstance(point, dict):
                raise ValueError("invalid price history point")
            t, p = point.get("timestamp"), point.get("price")
            if (type(t) is not int or t <= 0 or type(p) not in (int, float)
                    or not 0 <= p <= 1):
                raise ValueError("invalid price history timestamp or price")
            points[t] = float(p)
        pagination = page.get("pagination")
        if not isinstance(pagination, dict) or type(pagination.get("has_more")) is not bool:
            raise ValueError("invalid price history pagination")
        if not pagination["has_more"]:
            break
        cursor = pagination.get("next_cursor")
        if not isinstance(cursor, str) or not cursor or cursor in seen:
            raise ValueError("missing or repeated price history cursor")
        seen.add(cursor)
        params = {**params, "cursor": cursor}
    timestamps = sorted(points)
    if daily:
        timestamps = {t // 86400: t for t in timestamps}.values()
    return [{"t": t, "p": points[t]} for t in timestamps]


def price_history(market_id, interval="max", fidelity=1440):
    """(meta, series) for a market id. YES-token series, oldest first.

    Daily by default for lifetime coverage. Hourly history can be truncated.

    Resolving the CLOB token from the market id is the whole point: the prompt used to
    have the agent assemble that URL by hand from `clobTokenIds`, and a hand-assembled
    identifier is where a sibling market substitutes itself — Run 18 answered Bet 16's
    before-vs-after-entry question with the October-31 sibling's series.
    """
    m = _fetch_market(market_id)
    if not m or str(m.get("id")) != str(market_id):
        raise ValueError(f"cannot verify price history market {market_id}")
    meta = {"market_id": str(market_id), "question": m.get("question"),
            "created_at": m.get("createdAt")}
    return meta, [(p["t"], p["p"]) for p in yes_history(m, interval, fidelity)]


def _day(ts) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")


def format_price_history(meta, series, entry_date=None) -> str:
    """The series under a header naming the market that produced it.

    The header is load-bearing, not decoration: a series quoted from the wrong market is
    only detectable if the quote carries the market's own id, question and creation date.
    """
    head = [f"price history — market {meta.get('market_id')} — "
            f"{meta.get('question') or '(question unavailable)'}",
            f"market created: {str(meta.get('created_at') or 'unknown')[:10]}"]
    if not series:
        return "\n".join(head + ["no price history returned for this market."])

    series = sorted(series, key=lambda x: x[0])
    lo = min(series, key=lambda x: x[1])
    hi = max(series, key=lambda x: x[1])
    head.append(f"{len(series)} point{'s' if len(series) != 1 else ''}, "
                f"{_day(series[0][0])} to {_day(series[-1][0])} (YES frame)")
    head.append(f"first observed: {series[0][1]:.3f} on {_day(series[0][0])}")
    # A finer history window can start after market creation. In the legacy CLOB,
    # market 3128887 starts 2026-08-21 at fidelity=60 and 2026-07-28 at fidelity=1440,
    # having been created 2026-07-27. Run 18 read the hourly window's left edge and
    # reported "the market opened Aug 21". Say so when the series cannot see that far
    # back, because a before-vs-after-entry claim needs the part that is missing.
    created = str(meta.get("created_at") or "")[:10]
    # One day of slack: a daily series legitimately starts the day after creation, and a
    # warning that fires on every healthy fetch is one nobody reads.
    created_dt = _parse_dt(meta.get("created_at"))
    first_dt = datetime.fromtimestamp(series[0][0], tz=timezone.utc)
    if created_dt and (first_dt - created_dt).days >= 1:
        head.append(
            f"WARNING: series is TRUNCATED — it starts {_day(series[0][0])} but the "
            f"market was created {created}. The first point above is the left edge of "
            f"the window this fidelity returns, not the market's opening price. Re-fetch "
            f"with a coarser fidelity before making any claim about the earlier period.")
    if len(series) > 1:
        head.append(f"max {hi[1]:.3f} on {_day(hi[0])}   "
                    f"min {lo[1]:.3f} on {_day(lo[0])}")
    head.append(f"latest: {series[-1][1]:.3f} on {_day(series[-1][0])}")
    if entry_date:
        at = [p for p in series if _day(p[0]) <= entry_date]
        head.append(
            f"at entry ({entry_date}): "
            + (f"{at[-1][1]:.3f}" if at else "no observation on or before that date")
            + "  — everything before this line is what the market already knew.")
    # The path itself, one line per observation, so a claim about the path can be
    # checked against it rather than remembered.
    body = [f"  {datetime.fromtimestamp(t, timezone.utc):%Y-%m-%d %H:%M UTC}  {p:.3f}"
            for t, p in series]
    return "\n".join(head + ["path (oldest first):"] + body)


def _latest_lessons_section() -> str:
    p = HERE / "lessons.md"
    if not p.exists():
        return ""
    lines = p.read_text(encoding="utf-8").splitlines()
    idxs = [i for i, l in enumerate(lines) if l.startswith("## Run")]
    return "\n".join(lines[idxs[-1]:]) if idxs else ""


# Module level, not inline in the f-string below: a backslash inside an f-string
# expression is a syntax error before Python 3.12, which made the whole module
# unparseable on a stock 3.11 (CI pins 3.12; a laptop usually doesn't).
_LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s+")


_BLOCKQUOTE = re.compile(r"^\s*>\s?")
# Italic runs AFTER bold, so every '**' is already consumed and a lone '*' is unambiguous.
# The lookarounds refuse a marker that hugs whitespace or a word character, which is what
# keeps arithmetic ("2 * 3") and leftover list markers from being read as emphasis.
_ITALIC = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")


def _md_to_html(md: str) -> str:
    """Minimal Markdown -> HTML for the lessons section.

    Assembles BLOCKS first and renders inline spans once per block, rather than rendering
    line by line. That ordering is the whole point: lessons.md is hard-wrapped prose written
    by a different author every week, so an inline span routinely straddles a line break.
    The old line-based version emitted the 2026-08-10 audit correction with 10 literal '**',
    24 literal '*', 11 escaped '&gt;' and 14 fragmented <ul> blocks — no exception, no lost
    text, just silent fidelity loss in the one artefact a human actually reads.

    Supports headers, bold, italic, code, bullet/numbered lists (with wrapped continuations)
    and blockquotes. Anything else degrades to a paragraph, which is the safe direction.
    """
    def inline(t):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"`([^`]+?)`", r"<code>\1</code>", t)
        t = _ITALIC.sub(r"<em>\1</em>", t)
        return t

    out = []
    kind = None          # None | 'p' | 'li' | 'quote'
    buf = []
    in_ul = False

    def flush():
        nonlocal kind, buf
        if kind and buf:
            text = inline(" ".join(s.strip() for s in buf if s.strip()))
            if kind == "li":
                out.append(f"<li>{text}</li>")
            elif kind == "quote":
                out.append("<blockquote style='margin:6px 0 6px 12px;padding-left:10px;"
                           f"border-left:3px solid #d0d7de;color:#444'>{text}</blockquote>")
            else:
                out.append(f"<p style='margin:6px 0'>{text}</p>")
        kind, buf = None, []

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush(); close_ul()
            continue
        if line.startswith("### ") or line.startswith("## "):
            flush(); close_ul()
            tag, text = ("h4", line[4:]) if line.startswith("### ") else ("h3", line[3:])
            margin = "10px 0 4px" if tag == "h4" else "12px 0 4px"
            out.append(f"<{tag} style='margin:{margin}'>{inline(text)}</{tag}>")
        elif _LIST_ITEM.match(line):
            flush()
            if not in_ul:
                out.append("<ul style='margin:4px 0;padding-left:20px'>")
                in_ul = True
            kind, buf = "li", [_LIST_ITEM.sub("", line)]
        elif _BLOCKQUOTE.match(line):
            if kind != "quote":
                flush(); close_ul()
                kind = "quote"
            buf.append(_BLOCKQUOTE.sub("", line))
        elif kind in ("li", "quote", "p"):
            # A continuation line: same block, joined with a space. This is what lets a
            # bold span, a code span or a list item survive the author's line wrapping.
            buf.append(line)
        else:
            close_ul()
            kind, buf = "p", [line]
    flush(); close_ul()
    return "\n".join(out)


def email_html(bets=None) -> str:
    """Build an HTML weekly summary email body (record + open bets + latest lessons).

    `bets` defaults to the real track record; it is a parameter so the frame contract of
    the open-bets table can be pinned by a test without touching bets.jsonl. The email is
    the artefact a human actually reads, so its frames need a test of their own.
    """
    use_real_files = bets is None
    bets = load_bets() if bets is None else bets
    closed = [b for b in bets if b["status"] in ("won", "lost")]
    openb = [b for b in bets if b["status"] == "open"]
    pnl = sum(b["pnl_net"] for b in closed if b["pnl_net"] is not None)
    wins = sum(1 for b in closed if b["status"] == "won")
    brier = ""
    if closed:
        sq = [(b["my_prob_yes"] - (1 if b["resolved_outcome"] == "YES" else 0)) ** 2
              for b in closed]
        brier = f"{sum(sq)/len(sq):.4f}"
    rec = (f"{wins}-{len(closed)-wins} ({wins/len(closed):.0%})" if closed else "0-0 (n/a)")

    def esc(s):
        return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    # Open bets: entry and mark side by side ONLY in the same frame (the held token).
    # The YES-frame pair is kept for reference but labelled so it can't be mistaken for
    # the position's own prices — the previous table put an unlabelled "Entry" (held
    # frame) next to "Mark (YES)", which is a subtraction across frames waiting to happen
    # (see the frames note above open_positions for the bet-7 case).
    def num(v, sign=False):
        if v is None:
            return "—"
        return f"{v:+.3f}" if sign else f"{v:.3f}"

    def mark_cell(r):
        if r["mark_held"] is None:
            return "<td>—</td>"
        note = {"pending_win": " ✅ decided", "pending_loss": " ❌ decided"}.get(
            r["decided"], "")
        return (f"<td>{num(r['mark_held'])}{note}"
                f"<br><span style='color:#888;font-size:11px'>"
                f"{esc(r.get('marked_at') or '?')}</span></td>")

    rows = "".join(
        f"<tr><td>{esc(r['side'])}</td><td>{num(r['entry_held'])}</td>{mark_cell(r)}"
        f"<td>{num(r['delta_held'], sign=True)}</td>"
        f"<td>{num(r['edge_at_entry'], sign=True)}</td>"
        f"<td style='color:#888'>{num(r['entry_yes'])} → {num(r['mark_yes'])}</td>"
        f"<td>{esc(str(r['end_date'] or '')[:10])}</td>"
        f"<td>{esc((r['question'] or '')[:70])}</td></tr>"
        for r in open_positions(bets))
    resolved_rows = "".join(
        f"<tr><td>{esc(b['status'].upper())}</td><td>${b['pnl_net']:+.2f}</td>"
        f"<td>{esc(b['side'])}</td><td>{esc(b['question'][:70])}</td></tr>"
        for b in closed[-8:])

    # The metrics block already opens with the mark-to-market paragraph when there is
    # anything pending (metrics.render_html), and it is rendered directly under the
    # headline — so it stays the single place that disclosure is written. Don't add a
    # second copy here: two different-looking lines with the same numbers read as two
    # findings.
    try:
        import metrics as _metrics
        metrics_block = _metrics.render_html(_metrics.compute_metrics(bets))
    except ImportError:
        metrics_block = ""
    except Exception as e:
        print(f"  warn: metrics block unavailable ({type(e).__name__}: {e})")
        metrics_block = ""

    # Forecast scoring + stop rule (STOP-RULE.md): reads the committed audit files, so
    # only the real email carries it, not a test that passes its own bets.
    forecast_block = ""
    if use_real_files:
        try:
            import forecast_score as _fs
            text, _rule = _fs.report()
            forecast_block = ("<h3>Forecast scoring (all receipts, STOP-RULE.md)</h3><pre>"
                              f"{esc(text)}</pre>")
        except Exception as e:
            print(f"  warn: forecast block unavailable ({type(e).__name__}: {e})")

    return f"""<html><body style="font-family:sans-serif;max-width:720px">
<h2>Agent-Trader — weekly run</h2>
<p><b>Record:</b> {rec} &nbsp;|&nbsp; <b>P&amp;L net:</b> ${pnl:+.2f} &nbsp;|&nbsp;
<b>Bankroll:</b> ${BANKROLL0 + pnl:.2f} &nbsp;|&nbsp; <b>Brier:</b> {brier or 'n/a'} &nbsp;|&nbsp;
<b>Open:</b> {len(openb)} (${sum(b['stake'] for b in openb):.0f} at risk)</p>
{metrics_block}
{forecast_block}
<h3>Open bets</h3>
<p style="color:#666;font-size:12px;margin:4px 0">Entry and mark are both in the
<b>held-token frame</b> (the YES token on a YES bet, the NO token on a NO bet), so the
delta is the move in your favour. The greyed column is the same position in the
<b>YES frame</b> for reference only — never subtract across the two.</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Side</th><th>Entry<br>(held)</th><th>Mark<br>(held)</th><th>Δ<br>(held)</th><th>Edge<br>at entry</th><th>Market mid at entry →<br>latest mid (YES frame)</th><th>Resolves</th><th>Market</th></tr>{rows or '<tr><td colspan=8>none</td></tr>'}</table>
<p style="color:#888;font-size:11px;margin:4px 0">Δ is approximate and slightly
pessimistic: entry is the ask actually paid (spread crossed), the mark is a mid (spread
not crossed). Not a realisable P&amp;L. The greyed YES-frame pair is mid-to-mid, so the
move it implies is <b>larger</b> than Δ(held) by the half-spread paid on entry — Δ(held)
is the position's number, the greyed pair is the market's quote.</p>
{"<h3>Recently resolved</h3><table border=1 cellpadding=4 cellspacing=0><tr><th>Result</th><th>P&amp;L</th><th>Side</th><th>Market</th></tr>" + resolved_rows + "</table>" if closed else ""}
<h3>This run's notes (from lessons.md)</h3>
<div style="background:#f6f8fa;padding:10px 14px;border-radius:6px;line-height:1.45">{_md_to_html(_latest_lessons_section())}</div>
<p style="color:#888;font-size:12px">Paper experiment — hypothetical $1000 bankroll, no real funds.
Track record: scripts/agent-trader/bets.jsonl</p>
</body></html>"""


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "candidates"
    if cmd == "candidates":
        cands = fetch_candidates()
        research = "--research" in sys.argv
        if research:
            cands = [c for c in cands if is_researchable(c["question"])]
        cands = diversify(cands)
        events = {c.get("event_id") or f"market:{c['market_id']}" for c in cands}
        print(f"{len(cands)} candidates from {len(events)} events (liquid, <=45d, spread<=3%"
              f"{', researchable' if research else ''}; one market per event first)")
        print("\n".join(candidate_lines(cands)))
    elif cmd == "record":
        # The CLI and imported API share the same mandatory entry gate.
        if len(sys.argv) != 3:
            raise SystemExit("use: record <proposal.json>; prose-only recording is disabled")
        from entry_gate import record_proposal
        run_state = os.environ.get("AGENT_TRADER_RUN_STATE")
        if not run_state:
            raise SystemExit("initialize run state before evaluate/research (see README)")
        try:
            proposal = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
            bet = record_proposal(proposal, run_state)
        except (ValueError, OSError, requests.RequestException) as exc:
            raise SystemExit(f"entry rejected: {exc}")
        print(f"recorded {bet['bet_id']}: {bet['side']} @ {bet['entry_price']:.3f} "
              f"(reviewed edge={bet['reviewed_edge']:+.3f})")
    elif cmd == "fee":
        # `fee <market_id> [stake] [entry]` — the authoritative cost of an entry.
        # Never guess the rate: it is per-market and whole categories are free.
        mid = sys.argv[2]
        stake = float(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_STAKE
        m = requests.get(f"{GAMMA}/{mid}", timeout=30).json()
        rate = fee_rate(m)
        print(f"market {mid} feesEnabled={m.get('feesEnabled')} "
              f"feeType={m.get('feeType')} rate={rate}")
        if len(sys.argv) > 4:
            entry = float(sys.argv[4])
            amount = fee_amount(stake, entry, rate)
            print(f"entry {entry} stake ${stake}: fee ${amount:.4f} "
                  f"({amount / stake:.2%} of stake), effective entry "
                  f"{entry + rate * entry * (1 - entry):.4f}")
    elif cmd == "evaluate":
        evaluate(); summary()
    elif cmd == "summary":
        summary()
    elif cmd == "positions":
        # The ONLY sanctioned source for any claim about an open position. Reciting
        # entries/marks from memory or from a previous run is what produced the Run 12
        # error; paste this output instead.
        text = format_positions(open_positions(load_bets()))
        try:
            print(text)
        except UnicodeEncodeError:
            print(text.encode("ascii", "replace").decode())
    elif cmd == "history":
        # The ONLY sanctioned source for a claim about a market's price PATH. The agent
        # used to assemble the CLOB URL from clobTokenIds by hand, and Run 18 answered
        # Bet 16's before-vs-after-entry question with the sibling October-31 market's
        # series. Resolving the token from the market id — and printing the id, question
        # and creation date above the path — makes that substitution visible in the quote.
        arg = sys.argv[2] if len(sys.argv) > 2 else "--open"
        if arg == "--open":
            targets = [(b["market_id"], (b.get("placed_at") or "")[:10])
                       for b in load_bets() if b.get("status") == "open"]
            if not targets:
                print("no open positions.")
        else:
            targets = [(arg, sys.argv[3] if len(sys.argv) > 3 else None)]
        # history <market_id> [entry_date] [fidelity] — a coarser fidelity returns a
        # LONGER window, which is what a TRUNCATED warning asks for.
        fidelity = int(sys.argv[4]) if len(sys.argv) > 4 else 1440
        for market_id, entry_date in targets:
            try:
                meta, series = price_history(market_id, fidelity=fidelity)
            except (ValueError, requests.RequestException) as exc:
                raise SystemExit(f"price history unavailable for market {market_id}: {exc}")
            text = format_price_history(meta, series, entry_date=entry_date)
            try:
                print(text + "\n")
            except UnicodeEncodeError:
                print(text.encode("ascii", "replace").decode() + "\n")
    elif cmd == "email_html":
        out = sys.argv[2] if len(sys.argv) > 2 else "email.html"
        Path(out).write_text(email_html(), encoding="utf-8")
        print(f"wrote {out}")
    elif cmd == "metrics":
        import metrics as _metrics
        m = _metrics.compute_metrics()
        date = sys.argv[2] if len(sys.argv) > 2 else _now().date().isoformat()
        # Persist first (robust to console issues). One row per date: a re-run of the
        # same date replaces that row rather than appending beside it.
        _metrics.append_snapshot(m, date)
        try:
            print(_metrics.render_text(m))
        except UnicodeEncodeError:
            print(_metrics.render_text(m).encode("ascii", "replace").decode())
        print(f"\nwrote snapshot ({date}) to metrics.jsonl")
