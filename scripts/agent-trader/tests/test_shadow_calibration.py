"""Operator-only comparisons on the same saved YES probabilities."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import forecast_score as fs
import shadow_calibration as shadow


def receipt(mid, p, day='2026-12-28'):
    return dict(market_id=mid, at=day + 'T12:00:00+00:00', p_hat_yes=p,
                best_bid=0.10, best_ask=0.13, side='NO')


def bet():
    return dict(market_id='A', bet_id='b1', placed_at='2026-12-29T01:00:00+00:00',
                side='NO', my_prob_yes=0.01, market_yes_price=0.115, entry_price=0.90,
                mark_yes_price=0.999, status='open', resolved_outcome=None)


class ShadowTests(unittest.TestCase):
    def test_mix_uses_first_numeric_receipt_even_if_it_resolves_after_cutoff(self):
        forecasts = fs.forecasts([receipt('A', None, '2026-12-27'), receipt('A', 0.01),
                                  receipt('A', 0.5, '2026-12-30'), receipt('B', None)])
        [row] = shadow.rows(forecasts, [dict(market_id='A', outcome='YES',
                                             checked_on='2027-01-03')], [])
        self.assertEqual(row['period'], 'historical')
        self.assertEqual(row['outcome'], 'YES')
        self.assertAlmostEqual(row['p_75_25'], 0.03625)
        self.assertAlmostEqual(row['p_50_50'], 0.0625)

    def test_same_market_can_have_a_separate_bet_without_leaking_its_mark(self):
        decline, placed = shadow.rows(fs.forecasts([receipt('A', 0.2)]),
                                      [dict(market_id='A', outcome='NO')], [bet()])
        self.assertEqual(decline['source'], 'declines')
        self.assertEqual(placed['source'], 'bets')
        self.assertEqual(placed['period'], 'prospective')
        self.assertIsNone(placed['outcome'])
        self.assertEqual(placed['p_market'], 0.115)
        self.assertAlmostEqual(placed['p_75_25'], 0.03625)
        self.assertIn('0/1', shadow.render([placed]))

    def test_only_binary_outcomes_contribute_to_each_brier_and_extreme_rate(self):
        forecasts = fs.forecasts([receipt('A', 0.01), receipt('B', 0.99),
                                  receipt('C', 0.4), receipt('D', 0.2)])
        outcomes = [dict(market_id=k, outcome=v) for k, v in
                    [('A', 'YES'), ('B', 'YES'), ('C', 'VOID')]]
        rows = shadow.rows(forecasts, outcomes, [])
        text = shadow.render(rows, {'A': 'shared', 'B': 'shared'})
        self.assertIn('1 of 1 stories', text)
        self.assertIn('2/4', text)
        for key in ('p_agent', 'p_75_25', 'p_50_50', 'p_market'):
            expected = sum((r[key] - 1) ** 2 for r in rows[:2]) / 2
            self.assertIn(f'{expected:.6f}', text)
        self.assertIn('1/2', text)
        self.assertIn('1.0%', text)
        self.assertIn('n/a', shadow.render([]))

    def test_period_uses_utc_and_scoring_uses_yes_even_on_lost_no_bets(self):
        placed = dict(bet(), placed_at='2026-12-29T00:01:00+01:00',
                      status='lost', resolved_outcome='YES')
        [row] = shadow.rows([], [], [placed])
        self.assertEqual(row['period'], 'historical')
        self.assertIn('0.980100', shadow.render([row]))

    def test_report_and_replay_are_read_only_and_leave_primary_rule_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / s for s in ('declines', 'outcomes', 'bets')]
            for path, obj in zip(paths, [receipt('A', 0.01), dict(market_id='A', outcome='NO'), bet()]):
                path.write_text(json.dumps(obj), encoding='utf-8')
            before = [p.read_bytes() for p in paths]
            with patch.object(fs, 'stop_rule', wraps=fs.stop_rule) as rule:
                text, status = fs.report(*paths)
                rule.assert_called_once()
                self.assertEqual(rule.call_args.args[0]['brier_agent'], 0.0001)
            self.assertIn('Shadow calibration', text)
            self.assertEqual(status['status'], 'collecting')
            self.assertEqual(fs.report(*paths), (text, status))
            self.assertEqual([p.read_bytes() for p in paths], before)

    def test_replay_cli_exports_pending_rows_without_writing_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            status = Path(tmp) / 'status'
            with patch.object(fs, 'read_jsonl', side_effect=[[receipt('A', 0.01)], [], [bet()]]), \
                    patch('sys.stdout', new_callable=io.StringIO) as stdout:
                self.assertEqual(fs.main(['shadow', '--status-file', str(status)]), 0)
            rows = [json.loads(line) for line in stdout.getvalue().splitlines()]
            self.assertEqual([r['source'] for r in rows], ['declines', 'bets'])
            self.assertTrue(all(r['outcome'] is None for r in rows))
            self.assertFalse(status.exists())

    def test_comparison_stays_out_of_agent_inputs(self):
        for name in ('agent-trader-prompt.md', 'critical-review-prompt.md', 'rules.md'):
            text = (fs.HERE / name).read_text(encoding='utf-8').lower()
            for word in ('shadow_calibration', 'shadow calibration', 'forecast_score.py'):
                self.assertNotIn(word, text)

    def test_missing_shadow_data_cannot_suppress_official_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'missing'
            with patch.object(shadow, 'rows', side_effect=ValueError('bad input')):
                text, rule = fs.report(missing, missing, missing)
        self.assertIn('STOP RULE: ' + rule['status'], text)
        self.assertIn('unavailable', text)
