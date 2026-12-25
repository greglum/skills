"""Regression checks for the scanner's target scope and CLI status contract."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCANNER = Path(os.environ.get("UI_TELLS_SCANNER") or Path(__file__).with_name("ui-tells.sh"))


class ScannerContractTests(unittest.TestCase):
    def scan(self, root, *targets):
        return subprocess.run(
            ["bash", str(SCANNER), *map(str, targets)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dash_named_target_is_a_path_not_a_find_expression(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "-delete"
            target.mkdir()
            source = target / "App.tsx"
            source.write_text('<p>Ship it \U0001F680</p>\n')
            result = self.scan(root, "-delete")
            self.assertTrue(source.exists(), "the scan deleted a file under the target")
            self.assertEqual(result.returncode, 1)
            self.assertIn("V8 emoji", result.stdout)

    def test_invalid_target_is_failure_even_with_valid_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "App.tsx"
            source.write_text('<h1 className="bg-clip-text">Title</h1>\n')
            missing = root / "missing"
            for targets in [(missing,), (source, missing)]:
                with self.subTest(targets=targets):
                    result = self.scan(root, *targets)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(str(missing), result.stderr)
                    self.assertNotIn("no strong hits", result.stdout)

    def test_scan_does_not_treat_pattern_metadata_as_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            requested = root / "App.tsx"
            requested.write_text('<h1 className="text-neutral-900">Tasks</h1>\n')
            unrelated = root / "strong"
            unrelated.mkdir()
            (unrelated / "Other.tsx").write_text(
                '<h1 className="bg-clip-text">Other</h1>\n'
            )
            result = self.scan(root, requested)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertNotIn("Other.tsx", result.stdout)

    def test_weak_and_strong_hits_keep_their_status_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "App.tsx"
            cases = [
                ('<div className="rounded-2xl">Tasks</div>\n', 0, "V6"),
                ('<h1 className="bg-clip-text">Tasks</h1>\n', 1, "V2"),
                ('<h1>Tasks ✅</h1>\n', 1, "V8"),
            ]
            for content, status, group in cases:
                with self.subTest(group=group):
                    source.write_text(content)
                    result = self.scan(root, source)
                    self.assertEqual(result.returncode, status)
                    self.assertIn(group, result.stdout)
                    self.assertIn("App.tsx:1:", result.stdout)
                    self.assertEqual(result.stderr, "")

    def test_pipe_filename_does_not_execute_command(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hostile = root / "|touch pwned #.tsx"
            hostile.write_text("<h1>Safe ✅</h1>\n", encoding="utf-8")
            result = self.scan(root, hostile.name)
            self.assertFalse((root / "pwned").exists(), "scanner executed shell pipe in filename")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("V8", result.stdout)
            self.assertEqual(result.stderr, "")

    def test_dash_prefixed_target_scans_safely(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dashed = root / "-name.tsx"
            dashed.write_text('<h1 className="bg-clip-text">Title</h1>\n', encoding="utf-8")
            result = self.scan(root, dashed.name)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("V2", result.stdout)
            self.assertEqual(result.stderr, "")

    def test_css_and_scss_files_scan_for_v8_emoji(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("App.css", "App.scss"):
                with self.subTest(name=name):
                    target = root / name
                    target.write_text("/* ✅ */\n", encoding="utf-8")
                    result = self.scan(root, target)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("V8", result.stdout)
                    self.assertEqual(result.stderr, "")

    def test_new_weak_tells_detect_arrow_cta_italic_heading_and_layout_hazards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "Hero.tsx"
            cases = [
                ('<a href="/docs">Learn more →</a>\n', "V15"),
                ('<a href="/docs">Learn More -></a>\n', "V15"),
                ('<a href="/docs">GET STARTED →</a>\n', "V15"),
                ('<h1>Design <em>faster</em> today</h1>\n', "V16"),
                ('<div className="transition-all w-[100vw]">Box</div>\n', "V17"),
                ('<section className="w-screen">Wide</section>\n', "V17"),
            ]
            for content, group in cases:
                with self.subTest(group=group):
                    source.write_text(content, encoding="utf-8")
                    result = self.scan(root, source)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn(group, result.stdout)
                    self.assertEqual(result.stderr, "")

    def test_colored_left_border_covers_tokens_order_and_css(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, content, hit in [
                ("A.tsx", '<li className="border-l-4 border-red-500">Late</li>\n', True),
                ("B.tsx", '<blockquote className="mt-6 border-l-2 border-primary pl-5">Hi</blockquote>\n', True),
                ("C.tsx", '<li className="border-l-2 pl-4 border-accent">Row</li>\n', True),
                ("D.tsx", '<li className="border-primary border-l-2">Row</li>\n', True),
                ("e.css", "blockquote { border-left: 2px solid var(--primary); }\n", True),
                ("F.tsx", '<blockquote className="border-l-2 border-border pl-4">Hi</blockquote>\n', False),
                ("G.tsx", '<li className="border-l-2 border-input">Hi</li>\n', False),
                ("h.css", "blockquote { border-left: 1px solid var(--border); }\n", False),
                ("I.tsx", '<li className="border-l-2 hover:border-primary">Hi</li>\n', True),
                ("j.css", "a { border-left: 0 } b { color: var(--primary) }\n", False),
            ]:
                with self.subTest(name=name):
                    source = root / name
                    source.write_text(content, encoding="utf-8")
                    result = self.scan(root, source)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual("V10" in result.stdout, hit, result.stdout)

    def test_inert_controls_are_strong_and_real_controls_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "Controls.tsx"
            for label, body in [
                ("hash-href", '<a href="#">Billing</a>\n'),
                ("empty-click", '<button onClick={() => {}}>Export</button>\n'),
                ("null-submit", '<form onSubmit={null}><button>Save</button></form>\n'),
                ("todo-button", '<button>Coming soon</button>\n'),
            ]:
                with self.subTest(case=label):
                    source.write_text(body, encoding="utf-8")
                    result = self.scan(root, source)
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn("C6 inert or unfinished control", result.stdout)
            source.write_text(
                '<a href="#pricing">Pricing</a>\n'
                '<button onClick={() => openModal()}>Export</button>\n',
                encoding="utf-8",
            )
            clean = self.scan(root, source)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertNotIn("C6 inert", clean.stdout)

    def test_missing_data_view_states_flag_as_weak_and_skip_non_ui_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            view = root / "Invoices.tsx"
            view.write_text(
                "export function Invoices() {\n"
                "  const { data } = useQuery({ queryKey: ['inv'], queryFn: fetchInv });\n"
                "  return <ul>{data?.map(i => <li key={i.id}>{i.name}</li>)}</ul>;\n"
                "}\n",
                encoding="utf-8",
            )
            result = self.scan(root, view)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("C6 data-driven view missing state markers", result.stdout)
            self.assertIn("loading, empty, error", result.stdout)

            complete = root / "Complete.tsx"
            complete.write_text(
                "export function Complete() {\n"
                "  const { data, isLoading, error } = useQuery({ queryKey: ['x'] });\n"
                "  if (isLoading) return <p>Loading</p>;\n"
                "  if (error) return <p>Failed</p>;\n"
                "  if (!data?.length === 0) return <p>No items</p>;\n"
                "  return <div>{data.length}</div>;\n"
                "}\n",
                encoding="utf-8",
            )
            clean = self.scan(root, complete)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertNotIn("C6 data-driven", clean.stdout)

            api = root / "api.ts"
            api.write_text("export const load = () => fetch('/api/items');\n", encoding="utf-8")
            non_ui = self.scan(root, api)
            self.assertEqual(non_ui.returncode, 0, non_ui.stdout + non_ui.stderr)
            self.assertNotIn("C6 data-driven", non_ui.stdout)

    def test_conflicting_action_labels_flag_as_weak_and_consistent_labels_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Header.tsx").write_text("<a href='/login'>Sign in</a>\n", encoding="utf-8")
            (root / "Footer.tsx").write_text("<a href='/login'>Log in</a>\n", encoding="utf-8")
            drift = self.scan(root, root)
            self.assertEqual(drift.returncode, 0, drift.stdout + drift.stderr)
            self.assertIn("C10 conflicting action labels for one intent", drift.stdout)
            self.assertIn("sign-in", drift.stdout)

            (root / "Footer.tsx").write_text("<a href='/login'>Sign in</a>\n", encoding="utf-8")
            consistent = self.scan(root, root)
            self.assertEqual(consistent.returncode, 0, consistent.stdout + consistent.stderr)
            self.assertNotIn("C10 conflicting", consistent.stdout)

    def test_hand_rolled_widget_roles_flag_outside_primitives_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pages = root / "src" / "pages"
            ui_dir = root / "src" / "components" / "ui"
            pages.mkdir(parents=True)
            ui_dir.mkdir(parents=True)

            bad = pages / "Filter.tsx"
            bad.write_text('<div role="listbox" aria-label="Filters"></div>\n', encoding="utf-8")
            bad_multi = pages / "Panel.tsx"
            bad_multi.write_text(
                '<div\n  className="p-2"\n  onClick={() => close()}\n  role="dialog"\n/>\n',
                encoding="utf-8",
            )
            bad_switch = pages / "Toggle.tsx"
            bad_switch.write_text('<button type="button" role="switch">Toggle</button>\n', encoding="utf-8")
            flagged = self.scan(root, bad, bad_multi, bad_switch)
            self.assertEqual(flagged.returncode, 0, flagged.stdout + flagged.stderr)
            self.assertIn("S12 hand-rolled ARIA widget role", flagged.stdout)
            self.assertIn("Filter.tsx:1:", flagged.stdout)
            self.assertIn("Panel.tsx:1:", flagged.stdout)
            self.assertIn("Toggle.tsx:1:", flagged.stdout)

            prim = ui_dir / "listbox.tsx"
            prim.write_text('<div role="listbox">{children}</div>\n', encoding="utf-8")
            selector = pages / "App.tsx"
            selector.write_text(
                "const dlg = target.closest('[role=\"dialog\"]');\n"
                "export const el = <div data-role=\"dialog\" test-role=\"menu\" />;\n",
                encoding="utf-8",
            )
            clean = self.scan(root, prim, selector)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertNotIn("S12 hand-rolled", clean.stdout)

    def test_hand_rolled_chat_scroll_follow_flags_only_custom_scroll_hooks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pages = root / "src" / "pages"
            ui_dir = root / "src" / "components" / "ui"
            pages.mkdir(parents=True)
            ui_dir.mkdir(parents=True)

            custom = pages / "ChatTranscript.tsx"
            custom.write_text(
                "export const useStickToBottom = () => {\n"
                "  return null;\n"
                "};\n",
                encoding="utf-8",
            )
            observer = pages / "ConversationPane.tsx"
            observer.write_text(
                "import type { ResizeObserverEntry } from 'lib';\n"
                "export function ConversationPane(el: HTMLElement) {\n"
                "  const ro = new ResizeObserver(() => {\n"
                "    el.scrollTop = el.scrollHeight;\n"
                "  });\n"
                "  return ro;\n"
                "}\n",
                encoding="utf-8",
            )
            flagged = self.scan(root, custom, observer)
            self.assertEqual(flagged.returncode, 0, flagged.stdout + flagged.stderr)
            self.assertIn("S13 hand-rolled chat scroll-follow", flagged.stdout)
            self.assertIn("ChatTranscript.tsx:1:", flagged.stdout)
            self.assertIn("ConversationPane.tsx:3:", flagged.stdout)

            prim = ui_dir / "message-scroller.tsx"
            prim.write_text(
                "export function MessageScroller(el: HTMLElement) {\n"
                "  return new ResizeObserver(() => { el.scrollTop = el.scrollHeight; });\n"
                "}\n",
                encoding="utf-8",
            )
            clean_chat = pages / "AssistantFeed.tsx"
            clean_chat.write_text(
                "import { useStickToBottom } from 'use-stick-to-bottom';\n"
                "export function AssistantFeed() {\n"
                "  useStickToBottom();\n"
                "  return <MessageScroller><MessageScrollerContent /></MessageScroller>;\n"
                "}\n",
                encoding="utf-8",
            )
            clean = self.scan(root, prim, clean_chat)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertNotIn("S13 hand-rolled", clean.stdout)


if __name__ == "__main__":
    unittest.main()
