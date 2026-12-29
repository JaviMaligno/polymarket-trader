"""Fixed, descriptive blends for the operator. No fitting or trading decisions."""
from datetime import datetime, timezone

# Freeze before the first new decision. An old open bet stays in the backtest.
START = datetime(2026, 12, 29, tzinfo=timezone.utc)
METHODS = ('p_agent', 'p_75_25', 'p_50_50', 'p_market')


def _row(source, record, at, agent, market, outcome):
    timestamp = datetime.fromisoformat(at)
    if timestamp.tzinfo is None or not (0 <= agent <= 1 and 0 <= market <= 1):
        raise ValueError('invalid forecast timestamp or probability')
    return {
        'source': source, 'market_id': str(record['market_id']), 'at': at,
        'run_id': record.get('run_id'), 'bet_id': record.get('bet_id'),
        'period': 'prospective' if timestamp >= START else 'historical',
        'p_agent': agent, 'p_75_25': (3 * agent + market) / 4,
        'p_50_50': (agent + market) / 2, 'p_market': market,
        'outcome': outcome,
    }


def rows(forecasts, outcomes, bets):
    """Replay saved inputs, including unresolved forecasts, with no price lookups."""
    final = {str(r['market_id']): r['outcome'] for r in outcomes}
    result = [_row('declines', f, f['at'], f['p_agent'], f['p_market'],
                   final.get(f['market_id'])) for f in forecasts]
    for b in bets:
        outcome = b['resolved_outcome'] if b['status'] in ('won', 'lost') else None
        result.append(_row('bets', b, b['placed_at'], b['my_prob_yes'],
                           b['market_yes_price'], outcome))
    return result


def render(records, decline_stories=None):
    lines = [
        'Shadow calibration (exploratory, no effect on stop rule)',
        f'Prospective from {START.date()} UTC by forecast time. Brier: lower is better.',
        'Weights are agent/market. Samples overlap. Only binary outcomes count.',
        'Sample               binary/total      Agent    75/25    50/50    Market',
    ]
    for period in ('historical', 'prospective'):
        for source in ('declines', 'bets'):
            sample = [r for r in records if r['period'] == period and r['source'] == source]
            binary = [r for r in sample if r['outcome'] in ('YES', 'NO')]
            counts = f'{len(binary)}/{len(sample)}'
            label = f'{period} {source}'
            scores = 'n/a'
            if binary:
                scores = ' '.join(
                    f"{sum((r[key] - (r['outcome'] == 'YES')) ** 2 for r in binary) / len(binary):.6f}"
                    for key in METHODS)
            lines.append(f'{label:<23} {counts:>9}   {scores}')
            # Use the same extreme subset for both tails of the original agent.
            tails = [r for r in binary if r['p_agent'] <= 0.1 or r['p_agent'] >= 0.9]
            if tails:
                misses = [r for r in tails if (r['p_agent'] >= 0.9) != (r['outcome'] == 'YES')]
                expected = sum(min(r['p_agent'], 1 - r['p_agent']) for r in tails) / len(tails)
                lines.append(f'  Agent confidence >=90%: {len(misses)}/{len(tails)} misses, '
                             f'predicted miss rate {expected:.1%}')
                if source == 'declines' and decline_stories is not None:
                    stories = {decline_stories[r['market_id']] for r in tails}
                    missed = {decline_stories[r['market_id']] for r in misses}
                    lines.append(f'  These misses span {len(missed)} of {len(stories)} stories.')
    return '\n'.join(lines)
