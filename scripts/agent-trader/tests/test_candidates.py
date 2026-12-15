import json
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_trader as trader


def cand(mid, event, liq):
    return {'market_id': mid, 'event_id': event, 'event_title': f'event {event}',
            'liquidity': liq, 'question': f'q{mid}'}


class DiversifyTests(unittest.TestCase):
    """The November window (2026-11-02..30) found 3 distinct stories in 6 resolved
    forecasts: the liquidity-sorted list is dominated by a few events (the Iran war
    alone filled several slots per run). Distinct events must come first."""

    def test_one_market_per_event_before_any_second(self):
        cands = [cand('a1', 'A', 900), cand('a2', 'A', 800), cand('a3', 'A', 700),
                 cand('b1', 'B', 600), cand('c1', 'C', 500), cand('b2', 'B', 400)]
        order = [c['market_id'] for c in trader.diversify(cands)]
        self.assertEqual(order[:3], ['a1', 'b1', 'c1'])
        self.assertEqual(sorted(order), sorted(c['market_id'] for c in cands))

    def test_second_round_keeps_liquidity_order(self):
        cands = [cand('a1', 'A', 900), cand('a2', 'A', 800),
                 cand('b1', 'B', 600), cand('b2', 'B', 400)]
        self.assertEqual([c['market_id'] for c in trader.diversify(cands)],
                         ['a1', 'b1', 'a2', 'b2'])

    def test_market_without_event_is_its_own_story(self):
        cands = [cand('x', None, 900), cand('y', None, 800), cand('a1', 'A', 700)]
        self.assertEqual([c['market_id'] for c in trader.diversify(cands)], ['x', 'y', 'a1'])


class FetchCarriesEventTests(unittest.TestCase):
    def test_candidate_records_its_polymarket_event(self):
        end = (trader._now() + timedelta(days=10)).isoformat()
        market = {'id': 1, 'slug': 's', 'question': 'Will X happen?', 'endDate': end,
                  'outcomes': json.dumps(['Yes', 'No']), 'outcomePrices': json.dumps(['0.4', '0.6']),
                  'liquidityNum': 50000, 'spread': 0.01, 'volume24hr': 10000,
                  'bestBid': 0.39, 'bestAsk': 0.40, 'acceptingOrders': True,
                  'events': [{'id': 77, 'title': 'Story X'}]}
        responses = [mock.Mock(status_code=200, json=mock.Mock(return_value=[market])),
                     mock.Mock(status_code=200, json=mock.Mock(return_value=[]))]
        with mock.patch.object(trader.requests, 'get', side_effect=responses):
            out = trader.fetch_candidates()
        self.assertEqual(out[0]['event_id'], '77')
        self.assertEqual(out[0]['event_title'], 'Story X')


    def test_odd_event_payloads_do_not_break_the_fetch(self):
        end = (trader._now() + timedelta(days=10)).isoformat()
        base = {'slug': 's', 'question': 'Will X happen?', 'endDate': end,
                'outcomes': json.dumps(['Yes', 'No']), 'outcomePrices': json.dumps(['0.4', '0.6']),
                'liquidityNum': 50000, 'spread': 0.01, 'volume24hr': 10000,
                'bestBid': 0.39, 'bestAsk': 0.40, 'acceptingOrders': True}
        markets = [dict(base, id=i, events=ev) for i, ev in
                   enumerate([None, [], [None], ['x'], {}, [{'title': 'no id'}]])]
        responses = [mock.Mock(status_code=200, json=mock.Mock(return_value=markets)),
                     mock.Mock(status_code=200, json=mock.Mock(return_value=[]))]
        with mock.patch.object(trader.requests, 'get', side_effect=responses):
            out = trader.fetch_candidates()
        self.assertEqual(len(out), len(markets))
        self.assertTrue(all(c['event_id'] is None for c in out))



class CandidateListingTests(unittest.TestCase):
    """Run 36 (2026-12-15) took the 60 printed rows of 231 for the whole list."""

    def row(self, i):
        return {'market_id': str(i), 'event_id': str(i), 'yes_price': 0.5, 'spread': 0.01,
                'liquidity': 1000, 'days_left': 10, 'question': f'q{i}'}

    def test_truncated_listing_says_how_many_were_not_printed(self):
        lines = trader.candidate_lines([self.row(i) for i in range(231)])
        self.assertEqual(len(lines), trader.CANDIDATES_PRINTED + 1)
        self.assertIn('171 more not printed', lines[-1])
        self.assertIn('of 231', lines[-1])

    def test_full_listing_has_no_notice(self):
        lines = trader.candidate_lines([self.row(i) for i in range(5)])
        self.assertEqual(len(lines), 5)
        self.assertNotIn('not printed', '\n'.join(lines))

    def test_a_row_without_a_price_does_not_break_the_listing(self):
        rows = [self.row(0), dict(self.row(1), yes_price=None)]
        lines = trader.candidate_lines(rows)
        self.assertEqual(len(lines), 2)
        self.assertIn('yes=  -  ', lines[1])


if __name__ == '__main__':
    unittest.main()
