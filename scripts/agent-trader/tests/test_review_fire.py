"""The workflow's last step fires the review routine; a skipped catch-up must not.

On 2026-12-03 the 2nd-of-month catch-up cron started 26 h late, skipped correctly (the last
research run was 2 days old: no research, no commit, no email) and still fired a full review
of a run that did nothing. The fire step now exits early when /tmp/agent-skip exists.
"""
import os
import shutil
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[3] / ".github" / "workflows" / "agent-trader-weekly.yml"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def fire_block(skip_file: str) -> str:
    lines = WORKFLOW.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    name = next(i for i, l in enumerate(lines) if l.strip() == "- name: Fire the review routine")
    start = next(i for i in range(name, len(lines)) if lines[i].strip() == "run: |") + 1
    indent = len(lines[start]) - len(lines[start].lstrip())
    end = start
    while end < len(lines) and (not lines[end].strip()
                                or len(lines[end]) - len(lines[end].lstrip()) >= indent):
        end += 1
    body = "\n".join(l[indent:] for l in lines[start:end])
    return body.replace("/tmp/agent-skip", skip_file)


@unittest.skipUnless(shutil.which("bash"), "needs bash")
class ReviewFireTests(unittest.TestCase):
    def test_delivery_is_separate_from_acceptance_and_skips_non_research_runs(self):
        wf = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('needs.agent-trader.outputs.review_expected', wf)
        body = fire_block('agent-skip')
        self.assertLess(body.index('nothing to review'), body.index('review_expected=1'))
        self.assertIn('inputs.rehearsal != true && inputs.validation_only != true', wf)
        self.assertIn('python scripts/agent-trader/review_delivery.py', wf)

    def run_step(self, skip: bool):
        with tempfile.TemporaryDirectory() as tmp:
            skip_file = (Path(tmp) / "agent-skip").as_posix()
            if skip:
                Path(skip_file).touch()
            marker = os.path.join(tmp, "curl-called")
            # A shell function stands in for curl: it records the call and answers 200.
            script = (f"curl() {{ touch '{marker}'; echo 200; }}\n"
                      + fire_block(skip_file).replace("/tmp/fire-response.json",
                                                      os.path.join(tmp, "resp.json")))
            env = dict(os.environ, REVIEW_ROUTINE_TOKEN="x", REVIEW_ROUTINE_ID="trig_test",
                       GITHUB_OUTPUT=(Path(tmp) / 'outputs').as_posix(),
                       JOB_STATUS="success", GITHUB_RUN_ID="1", GITHUB_EVENT_NAME="schedule",
                       GITHUB_SHA="abc")
            out = subprocess.run([shutil.which("bash"), "-e", "-s"], input=script.encode("utf-8"),
                                 capture_output=True, timeout=30, env=env)
            return out.returncode, os.path.exists(marker), out.stdout.decode("utf-8", "replace")

    def test_skipped_catch_up_does_not_fire(self):
        code, called, out = self.run_step(skip=True)
        self.assertEqual(code, 0)
        self.assertFalse(called)
        self.assertIn("nothing to review", out)

    def test_a_run_that_researched_still_fires(self):
        code, called, _ = self.run_step(skip=False)
        self.assertEqual(code, 0)
        self.assertTrue(called)


class DeliveryTests(unittest.TestCase):
    missing = '## Estado actual\nPending 123\n## Histórico\n### Review from run 1234\n'
    reviewed = missing + '### 2026-12-17 — chained from run 123\n<!-- reviewed-run: 123/1 -->\n'

    def verify(self, logs):
        import review_delivery
        self.retries = []
        return review_delivery.verify('123/1', iter(logs).__next__, lambda: self.retries.append(1),
                                      sleep=lambda _: None, polls=2)

    def test_late_review_does_not_trigger_another_session(self):
        self.assertTrue(self.verify([self.missing, self.reviewed]))
        self.assertEqual(self.retries, [])

    def test_acceptance_without_publication_retries_just_once(self):
        self.assertFalse(self.verify([self.missing] * 4))
        self.assertEqual(self.retries, [1])

    def test_recovery_can_cover_two_same_day_runs(self):
        recovered = self.missing + '<!-- reviewed-run: 123/1 -->\n'
        self.assertTrue(self.verify([self.missing, self.missing, recovered]))
        self.assertEqual(self.retries, [1])

    def test_unavailable_log_never_triggers_a_duplicate(self):
        with self.assertRaises(RuntimeError):
            self.verify([None, None])
        self.assertEqual(self.retries, [])

    def test_another_attempt_needs_its_own_receipt(self):
        import review_delivery
        log = self.reviewed + '<!-- reviewed-run: 123/1 -->\n'
        self.assertTrue(review_delivery.published(log, '123/1'))
        self.assertFalse(review_delivery.published(log, '123/2'))
        self.assertIn('reviewed-run: ${GITHUB_RUN_ID}/${GITHUB_RUN_ATTEMPT}', fire_block('skip'))
        self.assertIn('needs.agent-trader.outputs.review_attempt', WORKFLOW.read_text(encoding='utf-8'))


if __name__ == "__main__":
    unittest.main()
