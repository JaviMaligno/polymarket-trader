"""The workflow's last step fires the review routine; a skipped catch-up must not.

On 2026-12-03 the 2nd-of-month catch-up cron started 26 h late, skipped correctly (the last
research run was 2 days old: no research, no commit, no email) and still fired a full review
of a run that did nothing. The fire step now exits early when /tmp/agent-skip exists.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[3] / ".github" / "workflows" / "agent-trader-weekly.yml"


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
    def run_step(self, skip: bool):
        with tempfile.TemporaryDirectory() as tmp:
            skip_file = os.path.join(tmp, "agent-skip")
            if skip:
                Path(skip_file).touch()
            marker = os.path.join(tmp, "curl-called")
            # A shell function stands in for curl: it records the call and answers 200.
            script = (f"curl() {{ touch '{marker}'; echo 200; }}\n"
                      + fire_block(skip_file).replace("/tmp/fire-response.json",
                                                      os.path.join(tmp, "resp.json")))
            env = dict(os.environ, REVIEW_ROUTINE_TOKEN="x", REVIEW_ROUTINE_ID="trig_test",
                       JOB_STATUS="success", GITHUB_RUN_ID="1", GITHUB_EVENT_NAME="schedule",
                       GITHUB_SHA="abc")
            out = subprocess.run(["bash", "-e", "-s"], input=script.encode("utf-8"),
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


if __name__ == "__main__":
    unittest.main()
