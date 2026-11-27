"""Strict YAML frontmatter parity tests for block indents, metadata, tools, and control chars."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from test_bundle_hygiene import INSPECTOR, codes, write_skill


class SkillFrontmatterParityTests(unittest.TestCase):
    """Exercise YAML edge cases added alongside PyYAML parity checks."""

    def test_yaml_block_indent_metadata_tools_hooks_and_ctrl_chars(self) -> None:
        """Over-indented leading blank lines, misaligned metadata/tool lists, hooks tabs, and YAML control chars fail."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad_cases = (
                ("lb-0", "name: lb-0\ndescription: |\n    \n  Does a thing.", "catalog"),
                ("lb-1", "name: lb-1\ndescription: >\n   \n  # c", "catalog"),
                ("lb-2", "name: lb-2\ndescription: Y.\nmetadata:\n  k: |\n      \n    x", "catalog"),
                ("md-0", "name: md-0\ndescription: Y.\nmetadata:\n  a: one\n    b: two", "catalog"),
                ("md-1", "name: md-1\ndescription: Y.\nmetadata:\n    a: one\n  b: two", "catalog"),
                ("md-2", "name: md-2\ndescription: Y.\nmetadata:\n  note: first line\n    example: value", "catalog"),
                ("md-3", "name: md-3\ndescription: Y.\nmetadata:\n  a: |\n    hello\n  # c\n    b: two", "catalog"),
                ("md-4", "name: md-4\ndescription: Y.\nmetadata:\n  # todo", "catalog"),
                ("at-0", "name: at-0\ndescription: T.\nallowed-tools:\n  - Read\n    - Bash", "claude"),
                ("at-1", "name: at-1\ndescription: T.\nallowed-tools:\n    - Read\n  - Bash", "claude"),
                ("at-2", "name: at-2\ndescription: T.\nallowed-tools: TRUE", "catalog"),
                ("at-3", "name: at-3\ndescription: T.\nallowed-tools: null", "catalog"),
                ("at-4", "name: at-4\ndescription: T.\nallowed-tools: 1.5", "catalog"),
                ("at-5", "name: at-5\ndescription: T.\nallowed-tools:\n  - true", "claude"),
                ("hk-0", "name: hk-0\ndescription: H.\nhooks:\n\tpre: echo hi", "claude"),
                ("cc-0", "name: cc-0\ndescription: Does a thing.\x0blicense: MIT", "catalog"),
                ("cc-1", "name: cc-1\ndescription: a\x0cb", "catalog"),
                ("cc-2", "name: cc-2\ndescription: a\x01b", "catalog"),
                ("cc-3", "name: cc-3\ndescription: a\x7fb", "catalog"),
            )
            for name, front, prof in bad_cases:
                skill = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(skill, prof), "error"), (name, front))
            ok_exp = write_skill(root, "ok-exp", "name: ok-exp\ndescription: |2\n    \n  Does a thing.")
            self.assertEqual(codes(INSPECTOR.inspect(ok_exp), "error"), set())

    def test_duplicate_meta_tool_mappings_nums_ctrl_and_hooks_tabs(self) -> None:
        """Duplicate metadata keys, tool-list colons, YAML nums/specials, U+FFFE/FFFF, and hooks block tabs match PyYAML."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad = (
                ("dm-0", "name: dm-0\ndescription: D.\nmetadata:\n  a: '1'\n  a: '2'", "catalog"),
                ("dm-1", 'name: dm-1\ndescription: D.\nmetadata:\n  a: "1"\n  "a": "2"', "catalog"),
                ("tm-0", "name: tm-0\ndescription: T.\nallowed-tools:\n  - Bash(a: b)", "claude"),
                ("tm-1", "name: tm-1\ndescription: T.\nallowed-tools:\n  - Read:", "auto"),
                ("tm-2", "name: tm-2\ndescription: T.\nallowed-tools:\n  - Bash(a:\tb)", "claude"),
                ("nu-0", "name: nu-0\ndescription: -0x1F", "catalog"),
                ("nu-1", "name: nu-1\ndescription: +0xE", "catalog"),
                ("nu-2", "name: nu-2\ndescription: 0x1_F", "catalog"),
                ("nu-3", "name: nu-3\ndescription: 1_0:30", "catalog"),
                ("nu-4", "name: nu-4\ndescription: .5_0", "catalog"),
                ("nu-5", "name: nu-5\ndescription: 1._", "catalog"),
                ("nu-6", "name: nu-6\ndescription: 0.0_", "catalog"),
                ("sp-0", "name: sp-0\ndescription: =", "catalog"),
                ("sp-1", "name: sp-1\ndescription: <<", "catalog"),
                ("uc-0", "name: uc-0\ndescription: a\ufffeb", "catalog"),
                ("uc-1", "name: uc-1\ndescription: a\uffffb", "catalog"),
                ("bt-0", "name: bt-0\ndescription: |\n  \tfoo", "catalog"),
                ("bt-1", "name: bt-1\ndescription: >\n  \t\n  foo", "catalog"),
                ("bt-2", "name: bt-2\ndescription: D.\nmetadata:\n  k: |\n    \tfoo", "catalog"),
            )
            for name, front, prof in bad:
                skill = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(skill, prof), "error"), (name, front))
            ok_cases = (
                ("ok-tb", "name: ok-tb\ndescription: |2\n  \tfoo", "catalog"),
                ("ok-qt", 'name: ok-qt\ndescription: T.\nallowed-tools:\n  - "Bash(a: b)"', "claude"),
                ("ok-hk1", "name: ok-hk1\ndescription: H.\nhooks:\n  cmd: |\n    foo\n    \tbar", "claude"),
                ("ok-hk2", 'name: ok-hk2\ndescription: H.\nhooks:\n  cmd: "foo\n\tbar"', "claude"),
            )
            for name, front, prof in ok_cases:
                skill = write_skill(root, name, front)
                self.assertEqual(codes(INSPECTOR.inspect(skill, prof), "error"), set(), (name, front))

    def test_round21_compact_mapping_tabs_nbsp_zero_indent_tools_and_mid_quote(self) -> None:
        """Compact mapping block indents, NBSP isolation, zero-indent tool lists, =/<< checks, and mid-scalar apostrophes match YAML."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad = (
                ("cm-0", "name: cm-0\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |2\n      \tbad", "claude"),
                ("cm-1", "name: cm-1\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |2\n       \tbad", "claude"),
                ("cm-2", "name: cm-2\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |\n      ok\n      \tbad", "claude"),
                ("nb-0", "name: \xa0nb\ndescription: D.", "catalog"),
                ("nb-1", "name: nb-1\ndescription: D.\nallowed-tools: Read\xa0#Bash", "catalog"),
                ("ex-0", "name: ex-0\ndescription: H.\nhooks: =", "claude"),
                ("ex-1", "name: ex-1\ndescription: H.\nhooks: <<", "claude"),
                ("ex-2", "name: ex-2\ndescription: M.\nmodel: =", "claude"),
                ("zt-cat", "name: zt-cat\ndescription: T.\nallowed-tools:\n- Read\n- Bash", "catalog"),
            )
            for name, front, prof in bad:
                skill = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(skill, prof), "error"), (name, front, prof))

            ok_nb = write_skill(root, "nb2", "name: nb2\n# ok\ndescription: nb2\xa0#x")
            self.assertEqual(codes(INSPECTOR.inspect(ok_nb), "error"), set())

            ok_q = write_skill(root, "ok-q", "name: ok-q\ndescription: Don't use # see: docs")
            self.assertEqual(codes(INSPECTOR.inspect(ok_q), "error"), set())

            zt_ok = write_skill(root, "zt-ok", "name: zt-ok\ndescription: T.\nallowed-tools:\n- Read\n- Bash")
            rep = INSPECTOR.inspect(zt_ok, "claude")
            self.assertEqual(codes(rep, "error"), set(), rep)
            self.assertIn("allowed-tools-portability", codes(rep, "warning"))

    def test_round22_nested_leading_blank_and_quote_flow_tracking(self) -> None:
        """Compact-mapping blank width, quote-less continuation lines, and non-leading multiline quotes match YAML."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad = (
                ("cb-0", "name: cb-0\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |\n            \n        echo x", "claude"),
                ("fq-0", "name: fq-0\ndescription: H.\nhooks:\n  a: b\n    'c\n  PreToolUse:\n    - command: |2\n      \tbad", "claude"),
                ("fq-1", 'name: fq-1\ndescription: H.\nhooks:\n  a: b\n    "c\n\td', "claude"),
            )
            for name, front, prof in bad:
                skill = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(skill, prof), "error"), (name, front))

            ok_exp = write_skill(root, "cb-ok", "name: cb-ok\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |2\n            \n        echo x")
            self.assertEqual(codes(INSPECTOR.inspect(ok_exp, "claude"), "error"), set())

            ok_flow = (
                ("fl-0", 'name: fl-0\ndescription: H.\nhooks:\n  a: ["x\n\ty"]'),
                ("fl-1", "name: fl-1\ndescription: H.\nhooks:\n  a: ['x\n\ty']"),
                ("fl-2", 'name: fl-2\ndescription: H.\nhooks:\n  a: [b, "x\n\ty"]'),
                ("fl-3", 'name: fl-3\ndescription: H.\nhooks:\n  a: {k: "x\n\ty"}'),
                ("fl-4", 'name: fl-4\ndescription: H.\nhooks:\n  a: !!str "x\n\ty"'),
                ("fl-5", 'name: fl-5\ndescription: H.\nhooks:\n  a: &q "x\n\ty"'),
                ("fl-6", 'name: fl-6\ndescription: H.\nhooks:\n  ? "x\n\ty"\n  : v'),
            )
            for name, front in ok_flow:
                skill = write_skill(root, name, front)
                self.assertEqual(codes(INSPECTOR.inspect(skill, "claude"), "error"), set(), (name, front))

    def test_closeout_mixed_seq_block_scalar_and_nested_indent_fixes(self) -> None:
        """Reject mixed indented/col-0 sequences, preserve block trailing spaces/folds, and reject under-indented nested blocks."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, front, prof in (
                ("mx-0", 'name: mx-0\ndescription: Use it.\npaths:\n  - "*.py"\n- "*.md"', "auto"),
                ("mx-1", "name: mx-1\ndescription: Use it.\nhooks:\n  a: 1\n- b", "claude"),
                ("mx-2", "name: mx-2\ndescription: Use it.\nallowed-tools:\n  - Read\n- Bash", "claude"),
                ("ui-0", "name: ui-0\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |2\n       bad", "claude"),
                ("ui-1", "name: ui-1\ndescription: H.\nhooks:\n  PreToolUse:\n    - command: |2\n       \tbad", "claude"),
            ):
                skill = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(skill, prof), "error"), (name, prof, front))

            col0_then_map = write_skill(root, "ok-c0", "name: ok-c0\ndescription: H.\nhooks:\n- a: 1\n  b: 2")
            self.assertEqual(codes(INSPECTOR.inspect(col0_then_map, "claude"), "error"), set())

            tr_lines = "\n".join(["  Use it." + " " * 50] * 20)
            tr_skill = write_skill(root, "tr-len", f"name: tr-len\ndescription: |-\n{tr_lines}")
            self.assertIn("description-long", codes(INSPECTOR.inspect(tr_skill, "catalog"), "error"))

            p_blk = root / "blk.md"
            raw_blk = "name: blk\ndescription: >1\n    lead\n\n next\n  ind\n end\n"
            flds = INSPECTOR.parse_frontmatter(raw_blk, p_blk, [])
            self.assertEqual(flds["description"].value, "   lead\n\nnext\n ind\nend\n")
            eof_flds = INSPECTOR.parse_frontmatter(raw_blk[:-1], p_blk, [])
            self.assertEqual(eof_flds["description"].value, "   lead\n\nnext\n ind\nend")

            for name, front in (
                ("sp-0", "name: sp-0\ndescription: >\n  \n"),
                ("sp-1", "name: sp-1\ndescription: |\n   \n"),
                ("sp-2", "name: sp-2\ndescription: |+\n  \n  \n"),
                ("sp-3", "name: sp-3\ndescription: ok.\ncompatibility: |2\n   \n"),
            ):
                s = write_skill(root, name, front)
                self.assertTrue(codes(INSPECTOR.inspect(s, "catalog"), "error") & {"description-empty", "compatibility-empty"}, name)

            n_bad = write_skill(root, "nn-bad", "name: nn-bad\ndescription: D.\nhooks:\n  - - |2\n    bad")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(n_bad, "claude"), "error"))
            n_short = write_skill(root, "nn-short", "name: nn-short\ndescription: D.\nhooks:\n  - - |2\n     bad")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(n_short, "claude"), "error"))
            n_ok = write_skill(root, "nn-ok", "name: nn-ok\ndescription: D.\nhooks:\n  - - |2\n      ok")
            self.assertEqual(codes(INSPECTOR.inspect(n_ok, "claude"), "error"), set())
            n_sib = write_skill(root, "nn-sib", "name: nn-sib\ndescription: D.\nhooks:\n  - - |2\n    - next")
            self.assertEqual(codes(INSPECTOR.inspect(n_sib, "claude"), "error"), set())

            cmt_end = write_skill(root, "cmt-end", "name: cmt-end\ndescription: D.\nhooks:\n  a: |\n    line1\n  # comment\n  b: 2")
            self.assertEqual(codes(INSPECTOR.inspect(cmt_end, "claude"), "error"), set())
            cmt_seq = write_skill(root, "cmt-seq", "name: cmt-seq\ndescription: D.\nhooks:\n- a\n# c\n- b")
            self.assertEqual(codes(INSPECTOR.inspect(cmt_seq, "claude"), "error"), set())
            top_blk_cmt_ok = write_skill(root, "top-blk-cmt-ok", "name: top-blk-cmt-ok\ndescription: |2\n    ok\n # comment\nlicense: MIT")
            self.assertEqual(codes(INSPECTOR.inspect(top_blk_cmt_ok, "claude"), "error"), set())
            top_blk_cmt_bad = write_skill(root, "top-blk-cmt-bad", "name: top-blk-cmt-bad\ndescription: |2\n    ok\n # comment\n    bad")
            self.assertIn("frontmatter-indent", codes(INSPECTOR.inspect(top_blk_cmt_bad, "claude"), "error"))
            top_auto_cmt_bad = write_skill(root, "top-auto-cmt-bad", "name: top-auto-cmt-bad\ndescription: |\n    ok\n # comment\n    bad")
            self.assertIn("frontmatter-indent", codes(INSPECTOR.inspect(top_auto_cmt_bad, "claude"), "error"))
            nest_seq_cmt_ok = write_skill(root, "nest-seq-cmt-ok", "name: nest-seq-cmt-ok\ndescription: D.\nhooks:\n  - |2\n      ok\n   # comment\n  - next")
            self.assertEqual(codes(INSPECTOR.inspect(nest_seq_cmt_ok, "claude"), "error"), set())
            nest_seq_cmt_bad = write_skill(root, "nest-seq-cmt-bad", "name: nest-seq-cmt-bad\ndescription: D.\nhooks:\n  - |2\n      ok\n   # comment\n     bad")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(nest_seq_cmt_bad, "claude"), "error"))
            nest_map_cmt_bad = write_skill(root, "nest-map-cmt-bad", "name: nest-map-cmt-bad\ndescription: D.\nhooks:\n  a: |2\n      ok\n   # comment\n    bad")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(nest_map_cmt_bad, "claude"), "error"))
            compact_ok = write_skill(root, "compact-ok", "name: compact-ok\ndescription: D.\nhooks:\n  k:\n  - |\n    s\n  a: 1")
            self.assertEqual(codes(INSPECTOR.inspect(compact_ok, "claude"), "error"), set())
            compact_multi = write_skill(root, "compact-multi", "name: compact-multi\ndescription: D.\nhooks:\n  k:\n  - k: >\n  - |\n      s\n  # c\n  a: 1")
            self.assertEqual(codes(INSPECTOR.inspect(compact_multi, "claude"), "error"), set())
            compact_anchor = write_skill(root, "compact-anchor", "name: compact-anchor\ndescription: D.\nhooks:\n  PreToolUse: &pre\n  - |\n    echo hi\n  PostToolUse: *pre")
            self.assertEqual(codes(INSPECTOR.inspect(compact_anchor, "claude"), "error"), set())
            noncompact_bad = write_skill(root, "noncompact-bad", "name: noncompact-bad\ndescription: D.\nhooks:\n  - |\n    s\n  a: 1")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(noncompact_bad, "claude"), "error"))
            noncompact_empty = write_skill(root, "noncompact-empty", "name: noncompact-empty\ndescription: D.\nhooks:\n  - |\n  a: 1")
            self.assertIn("frontmatter-syntax", codes(INSPECTOR.inspect(noncompact_empty, "claude"), "error"))
            meta_cmt_ok = write_skill(root, "meta-cmt-ok", "name: meta-cmt-ok\ndescription: D.\nmetadata:\n  a: |2\n      ok\n   # comment\n  b: two")
            self.assertEqual(codes(INSPECTOR.inspect(meta_cmt_ok, "claude"), "error"), set())
            meta_cmt_bad = write_skill(root, "meta-cmt-bad", "name: meta-cmt-bad\ndescription: D.\nmetadata:\n  a: |2\n      ok\n   # comment\n      bad")
            self.assertIn("frontmatter-indent", codes(INSPECTOR.inspect(meta_cmt_bad, "claude"), "error"))


if __name__ == "__main__":
    unittest.main()
