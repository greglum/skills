"""Tests for the static IaC teardown preflight checker with planted defects."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('preflight_tf.py')


class PreflightTfTests(unittest.TestCase):
    def run_cli(self, *args: str):
        proc = subprocess.run(
            [sys.executable, '-B', str(SCRIPT), *args],
            text=True, capture_output=True, check=False,
        )
        return proc, (json.loads(proc.stdout) if proc.stdout.strip() else None)

    def test_planted_teardown_traps_and_comment_ignoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'main.tf').write_text(
                '# prevent_destroy = true inside a comment must be ignored\n'
                '/* import { to = aws_route53_record.ignored } */\n'
                'import {\n'
                '  to = aws_route53_record.site_apex\n'
                '  id = "Z123_example.com_A"\n'
                '}\n'
                'resource "aws_route53_record" "site_apex" {\n'
                '  zone_id = "Z123"\n'
                '  name    = "example.com"\n'
                '  type    = "A"\n'
                '}\n'
                'resource "aws_route53_record" "dmarc" {\n'
                '  zone_id = "Z123"\n'
                '  name    = "_dmarc.example.com"\n'
                '  type    = "TXT"\n'
                '}\n'
                'resource "aws_s3_bucket" "backups" {\n'
                '  bucket = "example-backups"\n'
                '  lifecycle {\n'
                '    prevent_destroy = true\n'
                '  }\n'
                '}\n'
                'resource "aws_cognito_user_pool" "operators" {\n'
                '  name                = "operators"\n'
                '  deletion_protection = "ACTIVE"\n'
                '}\n'
                'resource "aws_ecr_repository" "app" {\n'
                '  name = "app"\n'
                '}\n',
                encoding='utf-8',
            )
            state_file = tf_dir / 'state.txt'
            state_file.write_text('aws_s3_bucket.backups\naws_route53_record.dmarc\n', encoding='utf-8')

            proc, report = self.run_cli(str(tf_dir), '--state-list', str(state_file))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertFalse(report['clean'])
            counts = report['counts']
            self.assertEqual(counts['unapplied_import_block'], 1)
            self.assertEqual(counts['shared_dns_or_email_record'], 2)
            self.assertEqual(counts['lifecycle_lock'], 1)
            self.assertEqual(counts['deletion_protection'], 1)
            self.assertEqual(counts['versioned_or_nonempty_store'], 2)

            unapplied = next(f for f in report['findings'] if f['rule'] == 'unapplied_import_block')
            self.assertEqual(unapplied['severity'], 'high')
            self.assertEqual(unapplied['address'], 'aws_route53_record.site_apex')

    def test_clean_stack_and_stale_import_distinction(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'clean.tf').write_text(
                'resource "aws_s3_bucket" "scratch" {\n'
                '  bucket        = "scratch"\n'
                '  force_destroy = true\n'
                '}\n'
                'resource "aws_ecr_repository" "scratch" {\n'
                '  name         = "scratch"\n'
                '  force_delete = true\n'
                '}\n',
                encoding='utf-8',
            )
            proc, report = self.run_cli(str(tf_dir))
            self.assertEqual((proc.returncode, report['clean']), (0, True))

            (tf_dir / 'imports.tf').write_text(
                'import {\n  to = aws_s3_bucket.scratch\n  id = "scratch"\n}\n',
                encoding='utf-8',
            )
            state_file = tf_dir / 'state.txt'
            state_file.write_text('aws_s3_bucket.scratch\n', encoding='utf-8')
            proc2, report2 = self.run_cli(str(tf_dir), '--state-list', str(state_file))
            self.assertEqual(proc2.returncode, 2)
            self.assertEqual(report2['counts'].get('stale_import_block'), 1)
            self.assertIsNone(report2['counts'].get('unapplied_import_block'))

    def test_plan_json_flags_mixed_drift_and_deferred_db_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'empty.tf').write_text('terraform {}\n', encoding='utf-8')
            plan = tf_dir / 'plan.json'
            plan.write_text(json.dumps({
                'resource_changes': [
                    {
                        'address': 'aws_cloudwatch_metric_alarm.old',
                        'type': 'aws_cloudwatch_metric_alarm',
                        'change': {'actions': ['delete'], 'before': {}, 'after': None},
                    },
                    {
                        'address': 'aws_lambda_function.unrelated',
                        'type': 'aws_lambda_function',
                        'change': {'actions': ['update'], 'before': {}, 'after': {}},
                    },
                    {
                        'address': 'aws_rds_cluster.reader',
                        'type': 'aws_rds_cluster',
                        'change': {
                            'actions': ['update'],
                            'before': {'manage_master_user_password': True, 'apply_immediately': None},
                            'after': {'manage_master_user_password': None, 'apply_immediately': None},
                        },
                    },
                ],
            }), encoding='utf-8')
            proc, report = self.run_cli(str(tf_dir), '--plan-json', str(plan))
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(report['counts'].get('plan_unexpected_drift'), 2)
            self.assertEqual(report['counts'].get('deferred_db_change'), 1)

    def test_locals_data_or_import_attr_does_not_swallow_following_resource(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'locals.tf').write_text(
                'locals {\n'
                '  data   = var.input\n'
                '  import = "safe"\n'
                '}\n'
                'resource "aws_route53_record" "dmarc" {\n'
                '  zone_id = "Z123"\n'
                '  name    = "_dmarc.example.com"\n'
                '  type    = "TXT"\n'
                '}\n',
                encoding='utf-8',
            )
            proc, report = self.run_cli(str(tf_dir))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(report['counts'].get('shared_dns_or_email_record'), 1)
            self.assertIsNone(report['counts'].get('unapplied_import_block'))

    def test_snake_case_validation_and_txt_dns_records_are_high_severity(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'dns.tf').write_text(
                'resource "aws_route53_record" "apex_spf" {\n'
                '  zone_id = "Z1"\n'
                '  name    = var.domain_name\n'
                '  type    = "TXT"\n'
                '}\n'
                'resource "aws_route53_record" "site_ownership" {\n'
                '  zone_id = "Z1"\n'
                '  name    = "example.com"\n'
                '  type    = "TXT"\n'
                '}\n'
                'resource "aws_route53_record" "cert_demo_validation" {\n'
                '  zone_id = "Z1"\n'
                '  name    = local.cert_demo_validation_name\n'
                '  type    = "CNAME"\n'
                '}\n'
                'resource "aws_route53_record" "candidate_a" {\n'
                '  zone_id = "Z1"\n'
                '  name    = "mw.example.com"\n'
                '  type    = "A"\n'
                '}\n',
                encoding='utf-8',
            )
            proc, report = self.run_cli(str(tf_dir))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            by_addr = {f['address']: f['severity'] for f in report['findings']}
            self.assertEqual(by_addr['aws_route53_record.apex_spf'], 'high')
            self.assertEqual(by_addr['aws_route53_record.site_ownership'], 'high')
            self.assertEqual(by_addr['aws_route53_record.cert_demo_validation'], 'high')
            self.assertEqual(by_addr['aws_route53_record.candidate_a'], 'medium')

    def test_missing_path_exits_one(self):
        proc, _ = self.run_cli('/nonexistent/path/to/tf')
        self.assertEqual(proc.returncode, 1)
        self.assertIn('does not exist', proc.stderr)

    def test_non_tf_explicit_file_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            txt = Path(tmp) / 'notes.txt'
            txt.write_text('not terraform', encoding='utf-8')
            proc, _ = self.run_cli(str(txt))
            self.assertEqual(proc.returncode, 1)
            self.assertIn('.tf', proc.stderr)

    def test_heredoc_with_unquoted_comment_or_quote_preserves_following_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            tf_file = tf_dir / 'heredoc.tf'
            tf_file.write_text(
                'locals {\n'
                '  script = <<-EOF\n'
                '    /* unclosed comment in heredoc\n'
                '    echo "unclosed quote\n'
                '  EOF\n'
                '}resource "aws_s3_bucket" "locked" {\n'
                '  bucket = "locked-bucket"\n'
                '  lifecycle {\n'
                '    prevent_destroy = true\n'
                '  }\n'
                '}\n'
                'resource "aws_route53_zone" "main" {\n'
                '  name = "example.com"\n'
                '}\n'
                'resource "cloudflare_dns_record" "web" {\n'
                '  zone_id = "z1"\n'
                '  name    = "www"\n'
                '  type    = "CNAME"\n'
                '}\n',
                encoding='utf-8',
            )
            proc, report = self.run_cli(str(tf_file))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(report['counts'].get('lifecycle_lock'), 1)
            self.assertEqual(report['counts'].get('versioned_or_nonempty_store'), 1)
            self.assertEqual(report['counts'].get('shared_dns_or_email_record'), 2)
            lock = next(f for f in report['findings'] if f['rule'] == 'lifecycle_lock')
            self.assertEqual(lock['line'], 9)
            zone = next(f for f in report['findings'] if f['address'] == 'aws_route53_zone.main')
            self.assertEqual(zone['severity'], 'high')

    def test_quoted_map_key_import_matches_state_and_plan_create_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            tf_dir = Path(tmp)
            (tf_dir / 'imports.tf').write_text(
                'import {\n'
                '  to = aws_ssm_parameter.cfg["/prod/key"]\n'
                '  id = "/prod/key"\n'
                '}\n',
                encoding='utf-8',
            )
            state_file = tf_dir / 'state.txt'
            state_file.write_text('aws_ssm_parameter.cfg["/prod/key"]\n', encoding='utf-8')
            plan = tf_dir / 'plan.json'
            plan.write_text(json.dumps({
                'resource_changes': [
                    {
                        'address': 'aws_s3_bucket.old',
                        'type': 'aws_s3_bucket',
                        'change': {'actions': ['delete'], 'before': {}, 'after': None},
                    },
                    {
                        'address': 'aws_ssm_parameter.new_drift',
                        'type': 'aws_ssm_parameter',
                        'change': {'actions': ['create'], 'before': None, 'after': {}},
                    },
                ],
            }), encoding='utf-8')
            proc, report = self.run_cli(
                str(tf_dir), '--state-list', str(state_file), '--plan-json', str(plan)
            )
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(report['counts'].get('stale_import_block'), 1)
            self.assertIsNone(report['counts'].get('unapplied_import_block'))
            stale = next(f for f in report['findings'] if f['rule'] == 'stale_import_block')
            self.assertEqual(stale['address'], 'aws_ssm_parameter.cfg["/prod/key"]')
            self.assertEqual(report['counts'].get('plan_unexpected_drift'), 1)

    def test_cli_argument_errors_exit_one(self):
        for args in ((), ('--bogus',), ('--state-list',)):
            proc, _ = self.run_cli(*args)
            self.assertEqual(proc.returncode, 1, (args, proc.stderr))

    def test_opentofu_scanning_json_rejection_and_empty_dir_exit_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tofu_dir = root / 'tofu'
            tofu_dir.mkdir()
            (tofu_dir / 'main.tf').write_text('terraform {}\n', encoding='utf-8')
            (tofu_dir / 'dns.tofu').write_text(
                'import {\n  to = aws_route53_record.mx\n  id = "Z1"\n}\n',
                encoding='utf-8',
            )
            proc, rep = self.run_cli(str(tofu_dir))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(rep['files_scanned'], 2)
            self.assertEqual(rep['counts'].get('unapplied_import_block'), 1)

            proc_file, rep_file = self.run_cli(str(tofu_dir / 'dns.tofu'))
            self.assertEqual(proc_file.returncode, 2, proc_file.stderr)
            self.assertEqual(rep_file['files_scanned'], 1)

            for name in ('main.tf.json', 'main.tofu.json'):
                jdir = root / name.replace('.', '_')
                jdir.mkdir()
                (jdir / name).write_text('{}', encoding='utf-8')
                p_dir, _ = self.run_cli(str(jdir))
                p_arg, _ = self.run_cli(str(jdir / name))
                self.assertEqual((p_dir.returncode, p_arg.returncode), (1, 1), name)

            empty_dir = root / 'empty'
            empty_dir.mkdir()
            p_empty, _ = self.run_cli(str(empty_dir))
            self.assertEqual(p_empty.returncode, 1)

    def test_unquoted_labels_special_files_and_unreadable_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tf_file = root / 'labels.tf'
            tf_file.write_text(
                'resource aws_route53_zone main {\n  name = "example.com"\n}\n'
                'resource aws_s3_bucket "store" {\n  bucket = "b"\n}\n',
                encoding='utf-8',
            )
            proc, rep = self.run_cli(str(tf_file))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(rep['counts'].get('shared_dns_or_email_record'), 1)
            self.assertEqual(rep['counts'].get('versioned_or_nonempty_store'), 1)

            if Path('/dev/null').exists() and not Path('/dev/null').is_file():
                p_dev, _ = self.run_cli('/dev/null')
                self.assertEqual(p_dev.returncode, 1)

            if hasattr(os, 'geteuid') and os.geteuid() != 0:
                walk_dir = root / 'walk'
                (walk_dir / 'ok').mkdir(parents=True)
                (walk_dir / 'ok/m.tf').write_text('terraform {}\n', encoding='utf-8')
                locked = walk_dir / 'locked'
                locked.mkdir()
                (locked / 'm.tf').write_text('import {\n  to = aws_s3_bucket.b\n  id = "b"\n}\n', encoding='utf-8')
                locked.chmod(0o000)
                try:
                    p_locked, _ = self.run_cli(str(walk_dir))
                    self.assertEqual(p_locked.returncode, 1)
                finally:
                    locked.chmod(0o755)

                chmod400 = root / 'chmod400'
                (chmod400 / 'sub').mkdir(parents=True)
                (chmod400 / 'ok.tf').write_text('terraform {}\n', encoding='utf-8')
                (chmod400 / 'sub/z.tf').write_text('resource "aws_route53_zone" "z" {\n  name = "x"\n}\n', encoding='utf-8')
                (chmod400 / 'sub').chmod(0o400)
                try:
                    p_400, _ = self.run_cli(str(chmod400))
                    self.assertEqual(p_400.returncode, 1)
                finally:
                    (chmod400 / 'sub').chmod(0o755)

            uni = root / 'unicode.tf'
            uni.write_text(
                'resource aws_route53_zone caf\u00e9 {\n  name = "example.com"\n}\n'
                'resource "aws_\\u0072oute53_zone" "esc" {\n  name = "esc.example.com"\n}\n',
                encoding='utf-8',
            )
            p_uni, r_uni = self.run_cli(str(uni))
            self.assertEqual(p_uni.returncode, 2, p_uni.stderr)
            self.assertEqual(r_uni['counts'].get('shared_dns_or_email_record'), 2)

            if hasattr(os, 'mkfifo'):
                fifo_dir = root / 'fifo_dir'
                fifo_dir.mkdir()
                (fifo_dir / 'ok.tf').write_text('terraform {}\n', encoding='utf-8')
                os.mkfifo(fifo_dir / 'pipe.tf')
                p_fdir, _ = self.run_cli(str(fifo_dir))
                self.assertEqual(p_fdir.returncode, 1)

                pipe_state = root / 'state.fifo'
                os.mkfifo(pipe_state)
                p_state, _ = self.run_cli(str(uni), '--state-list', str(pipe_state))
                self.assertEqual(p_state.returncode, 1)

                pipe_plan = root / 'plan.fifo'
                os.mkfifo(pipe_plan)
                p_plan, _ = self.run_cli(str(uni), '--plan-json', str(pipe_plan))
                self.assertEqual(p_plan.returncode, 1)

            sym_dir = root / 'sym_dir'
            sym_target = root / 'sym_target'
            sym_target.mkdir()
            (sym_target / 'z.tf').write_text('resource "aws_route53_zone" "z" {\n  name = "x"\n}\n', encoding='utf-8')
            sym_dir.mkdir()
            (sym_dir / 'ok.tf').write_text('terraform {}\n', encoding='utf-8')
            (sym_dir / 'sub').symlink_to(sym_target)
            p_sym, _ = self.run_cli(str(sym_dir))
            self.assertEqual(p_sym.returncode, 1)

            loop_dir = root / 'loop_dir'
            loop_dir.mkdir()
            (loop_dir / 'main.tf').write_text('resource "aws_s3_bucket" "b" {}\n', encoding='utf-8')
            (loop_dir / 'loop').symlink_to('loop')
            p_loop, r_loop = self.run_cli(str(loop_dir))
            self.assertEqual(p_loop.returncode, 2, p_loop.stderr)
            self.assertGreaterEqual(sum(r_loop['counts'].values()), 1)

            esc_dir = root / 'esc_dir'
            esc_outside = root / 'outside.tf'
            esc_outside.write_text('resource "aws_s3_bucket" "b" {}\n', encoding='utf-8')
            esc_dir.mkdir()
            (esc_dir / 'ok.tf').write_text('terraform {}\n', encoding='utf-8')
            (esc_dir / 'leak.tf').symlink_to(esc_outside)
            p_esc, _ = self.run_cli(str(esc_dir))
            self.assertEqual(p_esc.returncode, 1)


if __name__ == '__main__':
    unittest.main()
