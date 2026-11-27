import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).with_name("score.py")
spec = importlib.util.spec_from_file_location('quality_score', SCRIPT)
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

class ScoreContract(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'proof.log').write_text('actual checked fixture result\n')
        self.proof = [{'path': 'proof.log', 'sha256': hashlib.sha256((self.root/'proof.log').read_bytes()).hexdigest()}]
        self.plan = {'schema_version': 1, 'assessment_id': 'fixture', 'frozen_at': '2026-10-20T00:00:00Z', 'target': 9.5, 'scope': {'files': ['fixture.py'], 'exclusions': []}, 'dimensions': []}
        for d in score.DIMENSIONS:
            self.plan['dimensions'].append({'id': d, 'applicable': True, 'criteria': [{'id': d+'.large', 'weight': 99, 'critical': False, 'pass_condition': 'fixture contract holds', 'evidence_level': 'executed contract log', 'raw_measure': 'passed / total'}, {'id': d+'.boundary', 'weight': 1, 'critical': True, 'pass_condition': 'boundary holds', 'evidence_level': 'executed boundary log', 'raw_measure': 'passed / total'}]})
        self.observations = {'schema_version': 1, 'assessment_id': 'fixture', 'plan_sha256': score.digest(self.plan), 'scope_sha256': score.digest(self.plan['scope']), 'observed_at': '2026-10-20T01:00:00Z', 'source': {'revision': 'fixture-revision', 'diff_sha256': '0'*64}, 'criteria': [{'id': c['id'], 'status': 'PASS', 'reason': 'verified fixture', 'raw': {'passed': 1, 'total': 1}, 'evidence': copy.deepcopy(self.proof)} for d in self.plan['dimensions'] for c in d['criteria']]}

    def run_score(self):
        return score.score(self.plan, self.observations, self.root)

    def test_all_pass(self):
        result = self.run_score()
        self.assertTrue(result['all_applicable_dimensions_met'])
        self.assertEqual([r['score'] for r in result['dimensions']], [10.0]*8)

    def test_task_harness_profile_preserves_full_inventory_and_unknown_weight(self):
        self.plan['dimension_profile'] = 'task-harness'
        for dimension, identifier in zip(self.plan['dimensions'], score.DIMENSION_PROFILES['task-harness']):
            dimension['id'] = identifier
        self.observations['plan_sha256'] = score.digest(self.plan)
        self.observations['criteria'][0].update(status='NOT RUN', evidence=[], raw={'missing': 'fresh trial'})
        row = self.run_score()['dimensions'][0]
        self.assertEqual(row['id'], 'task-contract')
        self.assertEqual(row['total_weight'], 100)
        self.assertEqual(row['unknown_weight'], 99)
        self.assertFalse(row['target_met'])
        self.observations['criteria'].pop()
        with self.assertRaisesRegex(ValueError, 'missing observed IDs'):
            self.run_score()
        self.plan['dimensions'].pop()
        with self.assertRaisesRegex(ValueError, 'all eight dimensions'):
            score.validate_plan(self.plan, self.root)

    def test_profiles_reject_unknown_and_mixed_dimension_sets(self):
        for profile in ['unknown', None, [], 'task-harness']:
            with self.subTest(profile=profile):
                self.plan['dimension_profile'] = profile
                with self.assertRaises(ValueError):
                    score.validate_plan(self.plan, self.root)

    def test_critical_fail_and_unknown_block_high_score(self):
        for status in ['FAIL', 'UNAVAILABLE', 'NOT RUN']:
            with self.subTest(status=status):
                self.observations['criteria'][1]['status'] = status
                row = self.run_score()['dimensions'][0]
                self.assertEqual(row['score'], 9.9)
                self.assertFalse(row['target_met'])
                self.assertEqual(row['critical_blockers'][0]['status'], status)

    def test_unknown_preserves_denominator(self):
        self.observations['criteria'][0].update(status='UNAVAILABLE', evidence=[], raw={'passed': None, 'total': 1, 'missing': 'runtime'})
        row = self.run_score()['dimensions'][0]
        self.assertEqual(row['total_weight'], 100)
        self.assertEqual(row['unknown_weight'], 99)
        self.assertEqual(row['possible_interval'], [0.1, 10.0])
        self.assertFalse(row['target_met'])

    def test_noncritical_failure_stays_in_denominator(self):
        self.observations['criteria'][0]['status'] = 'FAIL'
        row = self.run_score()['dimensions'][0]
        self.assertEqual(row['score'], 0.1)
        self.assertEqual(row['status_weights']['FAIL'], 99)

    def test_evidence_refusals(self):
        mutations = [[], [{'path': 'absent.log', 'sha256': '0'*64}], [{'path': 'proof.log', 'sha256': '0'*64}], [{'path': '../escape.log', 'sha256': '0'*64}]]
        for evidence in mutations:
            with self.subTest(evidence=evidence):
                self.observations['criteria'][0]['evidence'] = evidence
                with self.assertRaises(ValueError): self.run_score()

    def test_unknown_with_supplied_missing_evidence_is_rejected(self):
        self.observations['criteria'][0].update(status='NOT RUN', evidence=[{'path': 'absent.log', 'sha256': '0'*64}])
        with self.assertRaises(ValueError): self.run_score()

    def test_inventory_and_hash_refusals(self):
        original = copy.deepcopy(self.observations)
        for mutation in ['missing', 'extra', 'duplicate', 'scope_hash', 'plan_hash', 'assessment_id']:
            with self.subTest(mutation=mutation):
                self.observations = copy.deepcopy(original)
                if mutation == 'missing': self.observations['criteria'].pop()
                elif mutation == 'extra': self.observations['criteria'].append({**self.observations['criteria'][0], 'id': 'extra'})
                elif mutation == 'duplicate': self.observations['criteria'].append(self.observations['criteria'][0])
                elif mutation == 'scope_hash': self.observations['scope_sha256'] = '0'*64
                elif mutation == 'plan_hash': self.observations['plan_sha256'] = '0'*64
                else: self.observations['assessment_id'] = 'other'
                with self.assertRaises(ValueError): self.run_score()

    def test_changed_threshold_requires_new_assessment_hash(self):
        self.plan['target'] = 1
        with self.assertRaisesRegex(ValueError, 'plan_sha256 mismatch'): self.run_score()

    def test_na_requires_evidence_and_is_not_ten(self):
        self.plan['dimensions'][0] = {'id': 'functional', 'applicable': False, 'criteria': [], 'reason': 'fixture application has no scoped functional contracts', 'evidence': self.proof}
        self.observations['plan_sha256'] = score.digest(self.plan)
        self.observations['criteria'] = [c for c in self.observations['criteria'] if not c['id'].startswith('functional.')]
        row = self.run_score()['dimensions'][0]
        self.assertEqual(row['status'], 'N/A')
        self.assertIsNone(row['score'])
        self.plan['dimensions'][0]['evidence'] = []
        with self.assertRaises(ValueError): score.validate_plan(self.plan, self.root)

    def test_cli_codes_and_strict_json(self):
        plan_path, obs_path = self.root/'plan.json', self.root/'observations.json'
        plan_path.write_text(json.dumps(self.plan))
        obs_path.write_text(json.dumps(self.observations))
        prefix = ['python3', str(SCRIPT)]
        def call(mode, observations=True):
            return subprocess.run(prefix+[mode, str(plan_path)]+([str(obs_path)] if observations else [])+['--evidence-root', str(self.root)], capture_output=True, text=True)
        self.assertEqual(call('freeze', False).returncode, 0)
        self.assertEqual(call('score').returncode, 0)
        self.observations['criteria'][0]['status'] = 'FAIL'
        obs_path.write_text(json.dumps(self.observations))
        result = call('score')
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)['all_applicable_dimensions_met'])
        for invalid in ['{"schema_version": 1, "schema_version": 1}', '{"target": NaN}']:
            plan_path.write_text(invalid)
            result = call('score')
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertIn('error', json.loads(result.stderr))

    def test_symlink_loop_runtime_error_exits_two_with_json(self):
        argv = ['score.py', 'freeze', str(self.root/'plan.json'), '--evidence-root', str(self.root)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(score.sys, 'argv', argv), mock.patch.object(score.Path, 'resolve', side_effect=RuntimeError('Symlink loop from evidence')), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            self.assertEqual(score.main(), 2)
        self.assertEqual((stdout.getvalue(), json.loads(stderr.getvalue())), ('', {'error': 'Symlink loop from evidence'}))

    def test_huge_integer_scores_exit_two_with_json_not_traceback(self):
        huge = 10 ** 400
        report = self.run_score()
        broken = dict(report, dimensions=[dict(report['dimensions'][0], score=huge)] + report['dimensions'][1:])
        with self.assertRaisesRegex(ValueError, 'possible_interval in \\[0, 10\\]'): score.compare(report, broken)
        paths = [self.root/'plan.json', self.root/'before.json', self.root/'after.json']
        paths[0].write_text(json.dumps(dict(self.plan, target=huge)))
        paths[1].write_text(json.dumps(report))
        paths[2].write_text(json.dumps(broken))
        for args in (['freeze', str(paths[0]), '--evidence-root', str(self.root)], ['compare', str(paths[1]), str(paths[2])]):
            with self.subTest(mode=args[0]):
                result = subprocess.run(['python3', str(SCRIPT), *args], capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout), (2, ''))
                self.assertIn('[0, 10]', json.loads(result.stderr)['error'])

    def test_compare_requires_matching_hashes_and_reports_deltas(self):
        self.observations['criteria'][0]['status'] = 'FAIL'
        before = self.run_score()
        self.observations['criteria'][0]['status'] = 'PASS'
        after = self.run_score()
        result = score.compare(before, after)
        self.assertTrue(result['comparable'])
        self.assertEqual(result['deltas']['dimensions'][0], {'id': 'functional', 'score': 9.9, 'possible_interval': [9.9, 9.9]})
        self.assertEqual(result['deltas']['dimensions'][1]['score'], 0.0)
        self.assertNotIn('overall', result['deltas'])
        self.assertNotIn('overall_basis', result)
        broken = dict(after, dimensions=[{'id': 'functional', 'score': 1.0}] + after['dimensions'][1:])
        with self.assertRaisesRegex(ValueError, 'possible_interval'): score.compare(before, broken)
        for field, value, reason in [('plan_sha256', '0'*64, 'plan_sha256 mismatch'), ('scope_sha256', '0'*64, 'scope_sha256 mismatch'), ('plan_sha256', None, 'plan_sha256 missing'), ('scope_sha256', '', 'scope_sha256 missing')]:
            with self.subTest(field=field, value=value):
                changed = dict(after)
                if value is None: del changed[field]
                else: changed[field] = value
                self.assertEqual(score.compare(before, changed), {'comparable': False, 'reasons': [reason]})
        both_missing = {k: v for k, v in after.items() if k not in ('plan_sha256', 'scope_sha256')}
        self.assertEqual(score.compare(both_missing, both_missing)['reasons'], ['plan_sha256 missing', 'scope_sha256 missing'])
        paths = [self.root/'before.json', self.root/'after.json']
        def call():
            return subprocess.run(['python3', str(SCRIPT), 'compare', *map(str, paths)], capture_output=True, text=True)
        for path, report in zip(paths, (before, after)): path.write_text(json.dumps(report))
        result = call()
        self.assertEqual((result.returncode, json.loads(result.stdout)['comparable']), (0, True))
        paths[1].write_text(json.dumps(dict(after, plan_sha256='0'*64)))
        result = call()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('deltas', json.loads(result.stdout))
        paths[1].write_text('{"plan_sha256": NaN}')
        self.assertEqual(call().returncode, 2)

    def test_target_met_uses_exact_integer_ratio_for_large_weights(self):
        dim = self.plan['dimensions'][0]
        dim['criteria'] = [
            {'id': 'functional.keep', 'weight': 1, 'critical': True, 'pass_condition': 'boundary holds', 'evidence_level': 'executed boundary log', 'raw_measure': 'passed / total'},
            {'id': 'functional.pass', 'weight': 95 * (10 ** 26) - 2, 'critical': False, 'pass_condition': 'large pass', 'evidence_level': 'executed contract log', 'raw_measure': 'passed / total'},
            {'id': 'functional.fail', 'weight': 5 * (10 ** 26) + 1, 'critical': False, 'pass_condition': 'large fail', 'evidence_level': 'executed contract log', 'raw_measure': 'passed / total'},
        ]
        self.observations['plan_sha256'] = score.digest(self.plan)
        self.observations['criteria'] = [
            row for row in self.observations['criteria'] if not row['id'].startswith('functional.')
        ] + [
            {'id': cid, 'status': st, 'reason': 'verified fixture', 'raw': {'passed': 1, 'total': 1}, 'evidence': copy.deepcopy(self.proof)}
            for cid, st in [('functional.keep', 'PASS'), ('functional.pass', 'PASS'), ('functional.fail', 'FAIL')]
        ]
        result = self.run_score()
        row = result['dimensions'][0]
        self.assertFalse(row['target_met'])
        self.assertFalse(result['all_applicable_dimensions_met'])

    def test_unrepresentable_float_target_exits_two_in_freeze_and_score(self):
        for bad_target in ('9.80000000000000000001', '0e1000000000000000000'):
            plan_path, obs_path = self.root / 'precision-plan.json', self.root / 'precision-obs.json'
            precise = json.dumps(self.plan).replace('"target": 9.5', f'"target": {bad_target}')
            plan_path.write_text(precise)
            obs_path.write_text(json.dumps(self.observations))
            for args in (['freeze', str(plan_path), '--evidence-root', str(self.root)],
                         ['score', str(plan_path), str(obs_path), '--evidence-root', str(self.root)]):
                with self.subTest(bad_target=bad_target, mode=args[0]):
                    res = subprocess.run(['python3', str(SCRIPT), *args], capture_output=True, text=True)
                    self.assertEqual((res.returncode, res.stdout), (2, ''))
                    self.assertIn('precision', json.loads(res.stderr)['error'])

    def test_compare_rejects_inconsistent_bounds_and_na_intervals(self):
        before, after = self.run_score(), self.run_score()
        paths = [self.root / 'cmp-before.json', self.root / 'cmp-after.json']
        cases = [
            (before, dict(after, dimensions=[{'id': 'functional', 'score': 5.0, 'possible_interval': [8.0, 2.0]}] + after['dimensions'][1:])),
            (before, dict(after, dimensions=[{'id': 'functional', 'score': 9.0, 'possible_interval': [8.0, 10.0]}] + after['dimensions'][1:])),
            (dict(before, dimensions=[{'id': 'functional', 'score': None}] + before['dimensions'][1:]),
             dict(after, dimensions=[{'id': 'functional', 'score': None, 'possible_interval': [0.0, 0.0]}] + after['dimensions'][1:])),
        ]
        for idx, (lhs, rhs) in enumerate(cases):
            paths[0].write_text(json.dumps(lhs))
            paths[1].write_text(json.dumps(rhs))
            res = subprocess.run(['python3', '-B', str(SCRIPT), 'compare', *map(str, paths)], capture_output=True, text=True)
            self.assertEqual((res.returncode, res.stdout), (2, ''), idx)
            self.assertTrue(json.loads(res.stderr)['error'], idx)

if __name__ == '__main__': unittest.main(verbosity=2)
