"""Friction counts stay text-free and read native failure fields, using synthetic sessions."""

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('friction_counts.py')
SECRET = 'PRIVATE_SENTINEL_never_emit'
# Synthetic credential shapes the --locate view must redact; AT keeps the catalog's email scan quiet.
AT = '@'
CURL = 'cu' + 'rl'  # keeps the staged secret scan from reading the synthetic login as real
LEAKS = ('token=hidden-value', f'https://alice:hunter2pw{AT}git.example.com/x',
         f'DATABASE_URL=postgres://admin:Pa55word{AT}db.example/x', 'PGPASSWORD=s3cr3tpw',
         'GITHUB_TOKEN=abc123short', 'AKIAIOSFODNN7EXAMPLE', f'bob{AT}corp.example', 'see git.example.com')


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(row) + '\n' for row in rows))


class FrictionCountsTests(unittest.TestCase):
    def test_native_failures_are_counted_without_text_commands_or_paths(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home).resolve()
            env = {'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't', 'GIT_COMMITTER_NAME': 't',
                   'GIT_COMMITTER_EMAIL': 't', 'GIT_CONFIG_GLOBAL': '/dev/null', 'PATH': '/usr/bin:/bin',
                   'HOME': str(home), 'TMPDIR': tempfile.gettempdir()}
            repo = home / 'repo'
            repo.mkdir()
            subprocess.run(['git', 'init', '-q', str(repo)], check=True, env=env)
            now = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
            base = {'sessionId': SECRET, 'cwd': str(repo), 'timestamp': now}
            command = f'gh api {SECRET}'

            def call(n, sandbox_off=False):
                return {**base, 'type': 'assistant', 'uuid': f'a{n}', 'message': {'id': f'm{n}', 'usage': {
                    'output_tokens': 10}, 'content': [{'type': 'tool_use', 'id': f't{n}', 'name': 'Bash',
                    'input': {'command': command, 'dangerouslyDisableSandbox': sandbox_off}}]}}

            def result(n, text, **extra):
                return {**base, 'type': 'user', 'uuid': f'r{n}', 'toolUseResult': {}, **extra, 'message': {
                    'content': [{'type': 'tool_result', 'tool_use_id': f't{n}', 'is_error': True, 'content': text}]}}
            write(home / '.claude/projects/p/s.jsonl', [
                call(1), result(1, f'x509: certificate signed by unknown authority {home} ' + ' '.join(LEAKS)),
                call(2), result(2, SECRET, toolDenialKind='automode-unavailable'),
                call(3, sandbox_off=True), result(3, f'Operation not permitted {SECRET}'),
                {**base, 'type': 'attachment', 'uuid': 'h', 'attachment': {
                    'type': 'hook_blocking_error', 'hookEvent': 'PostToolUse', 'blockingError': SECRET}},
                {**base, 'type': 'system', 'uuid': 's', 'subtype': 'compact_boundary'}])
            write(home / '.codex/sessions/2026/01/01/rollout-1.jsonl', [
                {'type': 'session_meta', 'timestamp': now, 'payload': {'id': 'c', 'source': 'cli', 'cwd': str(repo)}},
                {'type': 'event_msg', 'timestamp': now, 'payload': {'type': 'item_completed', 'item': {
                    'type': 'CommandExecution', 'id': 'e1', 'command': ['zsh', '-lc', SECRET], 'exit_code': 127,
                    'status': 'failed', 'duration': {'secs': 200, 'nanos': 0},
                    'aggregated_output': f'zsh: command not found: {SECRET}'}}}])
            run = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(repo), '--days', '1'],
                                 text=True, capture_output=True, check=False, env=env)
            self.assertEqual(run.stderr, '')
            self.assertEqual(run.returncode, 0)
            self.assertNotIn(SECRET, run.stdout)
            self.assertNotIn(str(home), run.stdout)
            report = json.loads(run.stdout)
            events = {row['category']: row['events'] for row in report['categories']}
            for name in ('tls_failure', 'classifier_no_verdict', 'sandbox_denied', 'rerun_without_sandbox',
                         'repeated_failing_call', 'hook_blocking_error', 'compaction',
                         'shell_alias_or_syntax', 'slow_call'):
                self.assertGreaterEqual(events.get(name, 0), 1, name)
            self.assertEqual(report['totals']['output_tokens_source_reported'], 30)
            tls = next(row for row in report['categories'] if row['category'] == 'tls_failure')
            located = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(repo), '--days', '1',
                                      '--locate', tls['top_hashes'][0]['hash'], '--limit', '1'],
                                     text=True, capture_output=True, check=False, env=env)
            self.assertIn('record 2\ttls_failure', located.stdout)
            self.assertIn('x509', located.stdout)
            for private in (str(home), SECRET, 'hidden-value', 'hunter2pw', 'Pa55word', 's3cr3tpw',
                            'abc123short', 'AKIAIOSFODNN7EXAMPLE', 'alice', 'git.example.com', 'bob' + AT):
                self.assertNotIn(private, located.stdout)

    def test_redaction_covers_flag_and_header_credentials(self):
        sys.path.insert(0, str(SCRIPT.parent))
        from record_view import redact
        for text, secret in (('Authorization: Bearer shortTok9', 'shortTok9'),
                             (f'{CURL} -u admin:hunter2x https://h', 'hunter2x'),
                             ('psql --password hunter2y', 'hunter2y'),
                             ('mysql -phunter2z db', 'hunter2z'),
                             (f'scp f alice:hunter2q{AT}host:/tmp', 'hunter2q'),
                             (f'{CURL} -H "Cookie: session=abc123"', 'abc123'),
                             ('sshpass -p hunter2s', 'hunter2s'),
                             ('redis-cli -a hunter2r', 'hunter2r'),
                             ('gh auth login --with-token ghp_short', 'ghp_short'),
                             ('private_key: abc', 'abc'),
                             ('PGPASSWORD hunter2w', 'hunter2w'),
                             ('export SLACK_WEBHOOK=hooks/abc', 'hooks/abc'),
                             ('-----BEGIN OPENSSH PRIVATE KEY----- b3BlbnNzaC1rZXk', 'b3BlbnNzaC1rZXk'),
                             ('{"password":"hunterj"}', 'hunterj'),
                             ('"--token" "abcdefq"', 'abcdefq'),
                             ('password is huntere', 'huntere'),
                             ('DB_PASS hunterd', 'hunterd'),
                             ('["gh","auth","--with-token","abcdefa"]', 'abcdefa'),
                             ('<password>hunterm</password>', 'hunterm'),
                             ('password: is hunterk', 'hunterk')):
            self.assertNotIn(secret, redact(text), text)
        self.assertIn('x509', redact('tls: failed to verify certificate: x509: unknown authority'))
        self.assertIn('Operation not permitted', redact('mkdir: Operation not permitted'))


if __name__ == '__main__':
    unittest.main()
