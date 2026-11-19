"""Public CLI boundaries using synthetic exports only."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('analyze_history.py')
FIXTURES = Path(__file__).with_name('fixtures')


class HistoryCliTests(unittest.TestCase):
    def invoke(self, *paths):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, paths)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.stderr, '')
        return result, json.loads(result.stdout)

    def write(self, directory, name, rows):
        path = Path(directory) / name
        path.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        return path

    def test_native_formats_exclude_machine_and_duplicate_views(self):
        result, report = self.invoke(FIXTURES / 'codex.jsonl', FIXTURES / 'copilot.jsonl')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report['totals']['eligible_messages'], 2)
        self.assertEqual(report['distinct_eligible_sessions'], 2)
        categories = {row['category']: row for row in report['candidate_categories']}
        self.assertEqual(categories['preservation_request']['messages'], 1)
        self.assertEqual(categories['repeated_request']['distinct_sessions'], 1)
        self.assertEqual(report['totals']['excluded_messages'], 3)
        self.assertNotIn('synthetic-', result.stdout)

    def test_child_inherited_and_harness_envelopes_are_not_human_incidents(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for n, extra in enumerate(({'source': {'subagent': {'thread_spawn': {}}}},
                                       {'source': 'cli', 'forked_from_id': 'parent'},
                                       {'source': 'exec'}, {'source': 'cli'})):
                paths.append(self.write(directory, str(n), [
                    {'type': 'session_meta', 'payload': {'id': str(n), **extra}},
                    {'type': 'event_msg', 'timestamp': '2026-10-30T00:00:01Z',
                     'payload': {'type': 'user_message',
                     'message': '# AGENTS.md instructions\nPreserve the existing files.'}},
                ]))
            result, report = self.invoke(*paths)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(report['distinct_eligible_sessions'], 0)
            self.assertEqual(report['totals']['excluded_envelopes'], 1)
            self.assertTrue(all(row['messages'] == 0 for row in report['candidate_categories']))

    def test_repeated_exports_do_not_inflate_distinct_incidents(self):
        with tempfile.TemporaryDirectory() as directory:
            first = FIXTURES / 'copilot.jsonl'
            copy = Path(directory) / 'copy.jsonl'
            copy.write_bytes(first.read_bytes())
            extended = Path(directory) / 'extended.jsonl'
            extended.write_bytes(first.read_bytes() + b'{"type":"session.idle","data":{}}\n')
            result, report = self.invoke(first, copy, extended)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(report['totals']['eligible_messages'], 1)
            self.assertEqual(report['distinct_eligible_sessions'], 1)
            self.assertEqual(report['totals']['duplicate_exports'], 1)
            self.assertEqual(report['totals']['duplicate_messages'], 1)

    def test_conflicting_versions_do_not_masquerade_as_distinct_messages(self):
        with tempfile.TemporaryDirectory() as directory:
            rows = [json.loads(line) for line in (FIXTURES / 'copilot.jsonl').read_text().splitlines()]
            first = self.write(directory, 'first', rows)
            rows[1]['data']['content'] = 'Preserve the existing files.'
            second = self.write(directory, 'second', rows)
            result, report = self.invoke(first, second)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['totals']['eligible_messages'], 1)
            self.assertEqual(report['totals']['conflicting_message_versions'], 1)
            self.assertEqual(report['inputs'][1]['status'], 'conflicting_message_versions')

    def test_partial_unsupported_and_unreadable_inputs_report_no_private_strings(self):
        secret = 'PRIVATE_SENTINEL_never_emit'
        with tempfile.TemporaryDirectory() as directory:
            malformed = Path(directory) / (secret + '.jsonl')
            malformed.write_bytes((FIXTURES / 'codex.jsonl').read_bytes() +
                                  ('{"' + secret + '\n').encode())
            unknown = self.write(directory, 'unknown', [{'type': secret}])
            result, report = self.invoke(malformed, unknown, Path(directory) / secret)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['status'], 'partial')
            self.assertNotIn(secret, result.stdout)
            self.assertEqual([item['status'] for item in report['inputs']],
                             ['partial', 'unsupported_format', 'unreadable_input'])

    def test_quoted_examples_do_not_become_candidates_and_unknown_provenance_stays_partial(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write(directory, 'quotes', [
                {'type': 'session.start', 'data': {'sessionId': 'one', 'version': 1}},
                {'id': 'one', 'type': 'user.message', 'data': {
                    'content': '> I already asked\n```text\nPreserve the existing files\n```\nNormal request.'}},
            ])
            result, report = self.invoke(path)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(all(row['messages'] == 0 for row in report['candidate_categories']))
            path = self.write(directory, 'unknown-source', [
                {'type': 'session_meta', 'payload': {'id': 'unknown'}},
                {'type': 'event_msg', 'payload': {'type': 'user_message', 'message': 'I already asked'}},
            ])
            result, report = self.invoke(path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['distinct_eligible_sessions'], 0)

    def test_ambiguous_json_and_unidentified_events_cannot_inflate_candidates(self):
        with tempfile.TemporaryDirectory() as directory:
            ambiguous = Path(directory) / 'ambiguous'
            ambiguous.write_text(
                '{"type":"session_meta","payload":{"id":"one","source":"exec","source":"cli"}}\n'
                '{"type":"event_msg","timestamp":"2026-10-30T00:00:00Z",'
                '"payload":{"type":"user_message","message":"I already asked"}}\n')
            result, report = self.invoke(ambiguous)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['totals'].get('eligible_messages', 0), 0)
            untimed = self.write(directory, 'untimed', [
                {'type': 'session_meta', 'payload': {'id': 'one', 'source': 'cli'}},
                {'type': 'event_msg', 'payload': {'type': 'user_message', 'message': 'I already asked'}},
            ])
            result, report = self.invoke(untimed)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['totals'].get('eligible_messages', 0), 0)
            self.assertEqual(report['totals']['malformed_records'], 1)

    def test_oversized_record_stops_without_traceback_or_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'large'
            path.write_text('X' * (1024 * 1024 + 1))
            result, report = self.invoke(path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(report['inputs'][0]['status'], 'record_limit')

    def test_repo_mode_matches_worktrees_not_lookalikes_and_keeps_only_typed_prompts(self):
        secret = 'PRIVATE_SENTINEL_never_emit'
        with tempfile.TemporaryDirectory() as home:
            home = Path(home).resolve()
            git = {'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't', 'GIT_COMMITTER_NAME': 't',
                   'GIT_COMMITTER_EMAIL': 't', 'GIT_CONFIG_GLOBAL': '/dev/null', 'PATH': '/usr/bin:/bin', 'TMPDIR': tempfile.gettempdir()}
            repo, twin, linked = home / 'repo', home / 'repo-bare', home / 'linked'
            sibling = home / 'sibling'  # beside the main worktree and the linked one, later deleted
            for folder in (repo, twin, sibling):
                folder.mkdir()
                subprocess.run(['git', 'init', '-q', str(folder)], check=True, env=git)
                subprocess.run(['git', '-C', str(folder), 'commit', '-q', '--allow-empty', '-m', 'x'],
                               check=True, env=git)
            gone, nested = home / 'wts' / 'gone', repo / 'vendor' / 'other'
            for worktree in (linked, gone):
                subprocess.run(['git', '-C', str(repo), 'worktree', 'add', '-q', str(worktree)], check=True, env=git)
            nested.mkdir(parents=True)
            subprocess.run(['git', 'init', '-q', str(nested)], check=True, env=git)
            # a separate clone of the same remote matches; a folder this run cannot read is reported
            origin = 'ssh://' + 'git' + '@' + 'github.com/example/repo.git'  # parts keep the email scan quiet
            subprocess.run(['git', '-C', str(repo), 'remote', 'add', 'origin', origin], check=True, env=git)
            clone, locked = home / 'clone', home / 'locked'
            subprocess.run(['git', 'clone', '-q', str(repo), str(clone)], check=True, env=git)
            subprocess.run(['git', '-C', str(clone), 'remote', 'set-url', 'origin', origin], check=True, env=git)
            (locked / 'work').mkdir(parents=True)

            def claude(cwd, rows):
                base = {'sessionId': cwd.name + secret, 'cwd': str(cwd), 'userType': 'external',
                        'timestamp': '2026-10-30T00:00:00Z'}
                return [{**base, 'type': 'user', 'uuid': f'{cwd.name}-{n}', **row} for n, row in enumerate(rows)]
            cue = {'message': {'role': 'user', 'content': 'I already asked ' + secret}}
            sessions = {
                'p1/a.jsonl': claude(linked, [cue, {**cue, 'isMeta': True}, {**cue, 'turnOrigin': 'peer'},
                                              {**cue, 'origin': {'kind': 'task-notification'}},
                                              {**cue, 'promptSource': 'system'}, {**cue, 'isCompactSummary': True},
                                              {'message': {'content': [{'type': 'tool_result', 'content': 'I already asked'}]}},
                                              {'message': {'content': [{'type': 'text', 'text': '<command-name>/x I already asked'}]}}]),
                'p1/fork.jsonl': claude(linked, [cue]),  # same uuid replayed by a fork: counted once
                'p2/b.jsonl': claude(gone / 'x', [{'message': {'content': 'Normal request.'}}]),
                # a separate repository nested in this one, later deleted: unresolved, not matched
                'p4/d.jsonl': claude(nested / 'sub', [cue]),
                # a sibling repository next to this one, later deleted: unresolved, not matched
                'p5/e.jsonl': claude(sibling / 'src', [cue]),
                'p3/c.jsonl': claude(twin, [cue]),
                'p6/f.jsonl': claude(clone, [{'message': {'content': 'Normal request.'}}]),
                'p7/g.jsonl': claude(locked / 'work', [cue]),
                'p1/a/subagents/agent-1.jsonl': claude(linked, [{**cue, 'isSidechain': True}]),
            }
            sessions['p1/fork.jsonl'][0]['sessionId'] = 'fork'
            for name, rows in sessions.items():
                self.write_nested(home / '.claude/projects' / name, rows)
            shutil.rmtree(gone)  # deleted worktree, still listed as prunable
            shutil.rmtree(nested)
            shutil.rmtree(sibling)
            self.write_nested(home / '.codex/sessions/2026/10/30/rollout-1.jsonl', [
                {'type': 'session_meta', 'payload': {'id': 'codex-1', 'source': 'cli', 'cwd': str(linked)}},
                {'type': 'event_msg', 'payload': {'type': 'item_completed', 'item': {
                    'type': 'UserMessage', 'id': 'u1', 'content': [{'type': 'text', 'text': 'Normal request.'}]}}},
                {'type': 'token_usage_record', 'payload': {}}])
            locked.chmod(0)
            try:
                result = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(linked), '--days', '1'],
                                        text=True, capture_output=True, check=False, env={**git, 'HOME': str(home)})
            finally:
                locked.chmod(0o755)
            self.assertEqual(result.stderr, '')
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 0)
            found = report['discovery']['harnesses']
            self.assertEqual((found['claude']['matched'], found['claude']['other_repository']), (4, 1))
            self.assertEqual(found['claude']['matched_other_clone'], 1)
            self.assertEqual(found['claude']['matched_via_deleted_worktree'], 1)
            self.assertEqual(found['claude']['unresolved_cwd'], 2)
            self.assertEqual(found['claude']['unreadable_cwd'], 1)
            self.assertEqual(found['claude']['subagent_transcripts_skipped'], 1)
            self.assertEqual(found['codex']['matched'], 1)
            self.assertEqual(report['totals']['eligible_messages'], 4)
            self.assertEqual(report['totals']['duplicate_messages'], 1)
            categories = {row['category']: row for row in report['candidate_categories']}
            self.assertEqual(categories['repeated_request']['messages'], 1)
            self.assertNotIn(secret, result.stdout)
            self.assertNotIn(str(home), result.stdout)

    def test_store_that_cannot_be_listed_is_blocked_not_empty(self):
        # macOS sandboxes allow stat on a blocked folder and refuse only the listing; 0o111 does the same
        with tempfile.TemporaryDirectory() as home:
            home = Path(home).resolve()
            git = {'GIT_CONFIG_GLOBAL': '/dev/null', 'PATH': '/usr/bin:/bin', 'TMPDIR': tempfile.gettempdir()}
            repo, store = home / 'repo', home / '.codex' / 'sessions'
            repo.mkdir()
            subprocess.run(['git', 'init', '-q', str(repo)], check=True, env=git)
            store.mkdir(parents=True)
            store.chmod(0o111)
            try:
                result = subprocess.run([sys.executable, str(SCRIPT), '--repo', str(repo), '--days', '1'],
                                        text=True, capture_output=True, check=False, env={**git, 'HOME': str(home)})
            finally:
                store.chmod(0o755)
            report = json.loads(result.stdout)
            self.assertEqual(report['discovery']['blocked'], ['codex session store'])
            self.assertEqual((result.returncode, report['status']), (2, 'partial'))

    def write_nested(self, path, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(''.join(json.dumps(row) + '\n' for row in rows))


if __name__ == '__main__':
    unittest.main()
