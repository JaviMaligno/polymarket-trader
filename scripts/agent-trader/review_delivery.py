"""Verify durable review publication independently of the routine's HTTP response."""
import json
import os
import re
import sys
import time
import urllib.request


def published(log, run_id):
    history = log.partition('## Histórico')[2]
    return bool(re.search(rf'(?m)^### [^\n]*\bchained from run {run_id}\b|'
                          rf'<!--\s*reviewed-run:\s*{run_id}\s*-->', history))


def verify(run_id, read_log, retry, sleep=time.sleep, polls=16):
    """Wait 15 minutes per attempt. An unreadable log cannot justify another fire."""
    for attempt in range(2):
        for i in range(polls):
            if i:
                sleep(60)
            log = read_log()
            if log and published(log, run_id):
                return True
        if not log or '## Histórico' not in log:
            raise RuntimeError('Cannot verify review history on main')
        if not attempt:
            print(f'::warning::Review for run {run_id} missing. Requesting review once more.', flush=True)
            retry()
    return False


def read_main():
    repo = os.environ['GITHUB_REPOSITORY']
    req = urllib.request.Request(
        f'https://api.github.com/repos/{repo}/contents/docs/agent-trader-review/REVIEW-LOG.md?ref=main',
        headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                 'Accept': 'application/vnd.github.raw+json', 'Cache-Control': 'no-cache'})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return response.read().decode('utf-8')
    except (OSError, UnicodeError) as exc:
        print(f'::warning::Cannot read review history ({type(exc).__name__})')
        return None


def recover():
    token = os.environ.get('REVIEW_ROUTINE_TOKEN')
    if not token:
        raise RuntimeError('Missing review routine token')
    run_id = os.environ['GITHUB_RUN_ID']
    text = (f'Agent-Trader review recovery: run_id={run_id} event={os.environ["GITHUB_EVENT_NAME"]} '
            f'sha={os.environ["GITHUB_SHA"]}. Review this exact run, even if another run on the '
            'same day was reviewed. Fetch main first and recheck before publishing. If already '
            'reviewed, exit without changes or email. Never dispatch research. Include '
            f'<!-- reviewed-run: {run_id} --> in the completed Histórico entry.')
    req = urllib.request.Request(
        f'https://api.anthropic.com/v1/claude_code/routines/{os.environ["REVIEW_ROUTINE_ID"]}/fire',
        data=json.dumps({'text': text}).encode(),
        headers={'Authorization': 'Bearer ' + token, 'anthropic-beta': 'experimental-cc-routine-2026-04-01',
                 'anthropic-version': '2023-06-01', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            print(f'Recovery request returned HTTP {response.status}. Checking publication.', flush=True)
    except OSError as exc:
        # A timeout can follow acceptance. Keep checking without another POST.
        print(f'::warning::Recovery request failed ({type(exc).__name__})', flush=True)


if __name__ == '__main__':
    run = os.environ['GITHUB_RUN_ID']
    if not verify(run, read_main, recover):
        sys.exit(f'::error::No review published for run {run} after recovery. Check the routine sessions.')
    print(f'Confirmed review for run {run} on main.')
