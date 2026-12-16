#!/usr/bin/env python3
"""Validate every skill and catalog manifest. Exit 1 on any error."""

import os
import re
import stat
import sys
import types
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

REPO = Path(__file__).resolve().parent.parent
_DF = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_FF = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)


def _verify_fd_path(fd: int, path: Path) -> Path:
    """Verify an open fd matches path resolved strictly inside REPO."""
    try:
        res = path.resolve(strict=True)
        ok = res.is_relative_to(REPO) and res != REPO and os.path.samestat(os.fstat(fd), os.stat(res))
    except (OSError, RuntimeError) as e:
        sys.exit(f"{path}: cannot verify helper: {e}")
    if not ok:
        sys.exit(f"{path}: helper path resolves outside repository")
    return res


def _open_dir_chain(fd: int, base: Path, parts: tuple[str, ...], fds: list[int]) -> tuple[int, Path]:
    """Walk parts via O_NOFOLLOW | O_DIRECTORY and verify containment in REPO."""
    cur = base
    for p in parts:
        cur = cur / p
        try:
            fds.append(fd := os.open(p, _DF, dir_fd=fd))
        except OSError as e:
            sys.exit(f"{cur}: helper symbolic link or invalid dir: {e}")
    return fd, _verify_fd_path(fd, cur)


def _load_verified_helpers() -> dict[str, object]:
    """Open helpers via O_NOFOLLOW dir_fds and compile verified source bytes."""
    fds: list[int] = []
    loaded: dict[str, object] = {}
    try:
        try:
            fds.append(rfd := os.open(REPO, _DF))
        except OSError as e:
            sys.exit(f"{REPO}: cannot open root: {e}")
        groups = (
            (_open_dir_chain(rfd, REPO, ("scripts",), fds), ("check_leaks", "manifests", "check_catalog_rules")),
            (_open_dir_chain(rfd, REPO, ("skills", "harden-skill", "scripts"), fds),
             ("markdown_blocks", "frontmatter_blocks", "skill_frontmatter", "codex_policy", "markdown_comments", "bundle_hygiene", "inspect_skill")),
        )
        for (pfd, pdir), names in groups:
            for name in names:
                path, fd = pdir / f"{name}.py", -1
                try:
                    fd = os.open(path.name, _FF, dir_fd=pfd)
                    if not stat.S_ISREG(os.fstat(fd).st_mode):
                        sys.exit(f"{path}: expected helper file")
                    res = _verify_fd_path(fd, path)
                    ex = sys.modules.get(name)
                    ef = getattr(ex, "__file__", None)
                    if isinstance(ef, str):
                        try:
                            if Path(ef).resolve(strict=True) == res:
                                loaded[name] = ex
                                continue
                        except (OSError, RuntimeError):
                            pass
                    with os.fdopen(fd, encoding="utf-8") as h:
                        fd = -1
                        src = h.read()
                except (OSError, RuntimeError, UnicodeDecodeError) as e:
                    sys.exit(f"{path}: cannot load helper: {e}")
                finally:
                    if fd >= 0:
                        os.close(fd)
                mod = types.ModuleType(name)
                mod.__file__ = str(res)
                sys.modules[name] = mod
                exec(compile(src, str(res), "exec"), mod.__dict__)
                loaded[name] = mod
    finally:
        for fd in reversed(fds):
            os.close(fd)
    return loaded


_h = _load_verified_helpers()
_cl, _is, _mf, _cr = _h["check_leaks"], _h["inspect_skill"], _h["manifests"], _h["check_catalog_rules"]
LEAK_ROOTS, PRIVATE_NAMES, TEXT_SUFFIXES = _cl.LEAK_ROOTS, _cl.PRIVATE_NAMES, _cl.TEXT_SUFFIXES
_check_private_names, leak_errors, text_files = _cl.check_private_names, _cl.leak_errors, _cl.text_files
load_json_object_unique = _mf.load_json_object_unique

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
AUTO_BUDGET, EXPLICIT_BUDGET = 360, 600
SKILL_CHAR_LIMIT = 20000
EM_DASH = "\u2014"
HEADING_RE = re.compile(r"^ {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
CATALOG_CELL_RE = re.compile(r"^\[`?([^`\]]+)`?\]\(\.\./skills/([^/)]+)/SKILL\.md\)$")


def check_private_names(
    names_file: Path | None = None,
    root: Path | None = None,
) -> tuple[list[str], str | None]:
    """Scan every text file for locally listed private names, honoring check.PRIVATE_NAMES and check.REPO."""
    return _check_private_names(
        PRIVATE_NAMES if names_file is None else names_file,
        REPO if root is None else root,
    )


def heading_anchors(path: Path) -> set[str]:
    """GitHub heading slugs in a Markdown file; fenced code is skipped, repeats get -1, -2."""
    anchors, seen, fenced = set(), Counter(), False
    for line in path.read_text(errors="replace").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and (heading := HEADING_RE.match(line)):
            slug = re.sub(r"[^\w\- ]", "", heading[1].lower()).replace(" ", "-")
            anchors.add(f"{slug}-{seen[slug]}" if seen[slug] else slug)
            seen[slug] += 1
    return anchors


def frontmatter(text: str) -> dict[str, "_is.Field"] | None:
    findings = []
    path = Path("SKILL.md")
    raw, _ = _is.split_frontmatter(text, path, findings)
    fields = _is.parse_frontmatter(raw, path, findings)
    return None if any(f.severity == "error" for f in findings) else fields


def check_links(path: Path, body: str, boundary: Path, scope: str) -> list[str]:
    """Validate relative Markdown links and heading anchors; report symlink loops instead of raising."""
    errors = []
    try:
        resolved_boundary = boundary.resolve()
    except (OSError, RuntimeError):
        return [f"{path}: cannot resolve {scope} (symlink loop?)"]
    for raw_target in _is.extract_markdown_links(body):
        target, _, fragment = unquote(raw_target).partition("#")
        if not target and not fragment:
            continue
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith(("~", "$")):
            continue
        try:
            resolved = (path.parent / target if target else path).resolve()
        except (OSError, RuntimeError):
            errors.append(f"{path}: cannot resolve link '{target}' (symlink loop?)")
            continue
        if not resolved.is_relative_to(resolved_boundary):
            errors.append(f"{path}: link leaves {scope} '{target}'")
        elif not resolved.exists():
            errors.append(f"{path}: broken relative link '{target}'")
        elif fragment and resolved.suffix.lower() == ".md" and resolved.is_file() and fragment not in heading_anchors(resolved):
            errors.append(f"{path}: broken heading anchor '{target}#{fragment}'")
    return errors


def _read_regular_utf8(path: Path, errors: str = "strict") -> str:
    fd = os.open(path, _FF)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(f"not a regular file: {path}")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            return handle.read().decode("utf-8", errors=errors)
    finally:
        if fd >= 0:
            os.close(fd)


def check_skill(skill: Path, explicit_out: set[str] | None = None) -> list[str]:
    errors = []
    findings = []
    if not _is.check_bundle_entries(skill, findings):
        return [f"{f.path}: {f.message}" for f in findings]
    md = skill / "SKILL.md"
    try:
        text = _read_regular_utf8(md)
    except (OSError, UnicodeDecodeError) as error:
        return [f"{md}: cannot read UTF-8 SKILL.md: {error}"]
    if len(text) > SKILL_CHAR_LIMIT:
        errors.append(f"{md}: {len(text)} characters; the limit is {SKILL_CHAR_LIMIT}")
    fields = frontmatter(text)
    if fields is None:
        return [f"{md}: invalid frontmatter; inspect with harden-skill/scripts/inspect_skill.py"]
    findings = []
    _is.check_booleans(fields, md, findings)
    _h["skill_frontmatter"].validate_field_types(fields, md, findings)
    errors += [f"{f.path}: {f.message}" for f in findings if f.code not in {"description-empty", "compatibility-long"}]
    fm = {key: field.value for key, field in fields.items()}
    for key in sorted(fm.keys() - (_is.STANDARD_FIELDS | _is.CLAUDE_FIELDS)):
        errors.append(f"{md}: unknown frontmatter field '{key}'")
    for key in sorted(fm.keys() & {"model", "effort"}):
        errors.append(f"{md}: '{key}' overrides the user's setting; omit it in catalog skills")
    errors += _cr.check_disallowed_portability_fields(fm, md)
    errors += _cr.check_bundle_file_limit(skill) + _cr.check_skill_script_tests(skill)
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != skill.name:
        errors.append(f"{md}: name '{name}' does not match folder '{skill.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{md}: name must be lowercase hyphen-case, at most 64 characters")
    if "description" not in fields or (fields["description"].style != "mapping" and not desc.strip()):
        errors.append(f"{md}: description is empty")
    elif len(desc) > 1024:
        errors.append(f"{md}: description is {len(desc)} characters; the limit is 1024")
    claude_explicit = fm.get("disable-model-invocation", "").lower() == "true"
    if claude_explicit and explicit_out is not None:
        explicit_out.add(skill.name)
    budget = EXPLICIT_BUDGET if claude_explicit else AUTO_BUDGET
    if len(desc) > budget and len(desc) <= 1024:
        errors.append(f"{md}: description is {len(desc)} characters; the catalog budget is {budget}")
    if len(fm.get("compatibility", "")) > 500:
        errors.append(f"{md}: compatibility exceeds the 500-character limit")
    findings = []
    policy = skill / "agents/openai.yaml"
    implicit = _is.openai_policy(policy, findings, required=claude_explicit)
    if claude_explicit and implicit is not False:
        errors.append(f"{policy}: explicit-only skill needs policy.allow_implicit_invocation: false")
    elif implicit is False and not claude_explicit:
        errors.append(f"{md}: Codex explicit-only skill needs disable-model-invocation: true")
    errors += [f"{f.path}: {f.message}" for f in findings if f.severity == "error"]
    for f in skill.rglob("*"):
        if (
            not f.is_file()
            or f.is_symlink()
            or "__pycache__" in f.relative_to(skill).parts
            or f.suffix.lower() not in TEXT_SUFFIXES
        ):
            continue
        body = text if f == md else _read_regular_utf8(f, errors="replace") if f.suffix.lower() == ".md" else f.read_text(errors="replace")
        lines = _h["bundle_hygiene"].markdown_lines(body)
        for n, line in enumerate(lines, 1):
            errors += leak_errors(f, line, n)
        if f.suffix.lower() == ".md":
            fence, html_block = None, False
            for n, line in enumerate(lines, 1):
                fence, html_block, inside = _h["skill_frontmatter"].markdown_transition(line, fence, html_block)
                if not inside and EM_DASH in line:
                    errors.append(f"{f}:{n}: em dash in prose; use plain punctuation")
            errors += check_links(f, body, skill, "its skill bundle")
    _h["bundle_hygiene"].check_bundle_hygiene(skill, hygiene := [])
    errors += [
        f"{f.path}:{f.line}: {f.message}" if f.line else f"{f.path}: {f.message}"
        for f in hygiene if f.severity == "error"
    ]
    return errors


def check_reader_links(root: Path = REPO) -> list[str]:
    """Check the public entry points, including in an extracted source archive, plus maintainer docs when present."""
    md = lambda items: [p for p in sorted(items) if p.is_file() and not p.is_symlink() and p.suffix.lower() == ".md"]
    paths = md(root.iterdir())
    docs = root / "docs"
    if not docs.is_symlink() and docs.is_dir():
        paths += md(docs.iterdir())
        for sub in ("examples", "maintainers"):
            sub_dir = docs / sub
            if not sub_dir.is_symlink() and sub_dir.is_dir():
                paths += md(sub_dir.rglob("*"))
    errors = []
    for path in paths:
        errors += check_links(path, path.read_text(errors="replace"), root, "the repository")
    errors += _cr.check_reader_doc_prose(paths, _h["bundle_hygiene"].markdown_lines, _h["skill_frontmatter"].markdown_transition)
    return errors


def skill_table_cells(text: str) -> list[str] | None:
    """First cells of the first table headed `Skill`; None when there is no such table."""
    cells, fenced, commented, inside = [], False, False, False
    for line in text.splitlines():
        stripped = line.strip()
        if commented:
            commented = "-->" not in stripped
        elif stripped.startswith("<!--"):
            commented = "-->" not in stripped
        elif stripped.startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and stripped.startswith("|") and len(line) - len(line.lstrip(" ")) <= 3:
            cell = stripped.strip("|").split("|")[0].strip()
            if not inside:
                inside = cell.lower() == "skill"
            elif not (cell and set(cell) <= set("-: ")):
                cells.append(cell)
        elif inside:
            break
    return cells if inside else None


def check_catalog(root: Path, names: set[str]) -> list[str]:
    """Verify docs/catalog.md table matches skills/."""
    path = root / "docs/catalog.md"
    if path.is_symlink():
        return [f"{path}: catalog/workflow guide must not be a symbolic link"]
    if path.is_file():
        try:
            cells = skill_table_cells(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as error:
            return [f"{path}: cannot read UTF-8: {error}"]
    else:
        cells = None
    if cells is None:
        return [f"{path}: no skill table"]
    errors, rows = [], Counter()
    for cell in cells:
        match = CATALOG_CELL_RE.match(cell)
        if not match:
            errors.append(f"{path}: row '{cell}' does not link a skill name to its SKILL.md")
        elif match[1] != match[2]:
            errors.append(f"{path}: row '{match[1]}' links to the '{match[2]}' folder")
        else:
            rows[match[1]] += 1
    errors += [f"{path}: more than one row for skill '{n}'" for n, count in sorted(rows.items()) if count > 1]
    errors += [f"{path}: no row for skill '{n}'" for n in sorted(names - rows.keys())]
    return errors + [f"{path}: row for '{n}', which is not a catalog skill" for n in sorted(rows.keys() - names)]


def check_workflows(root: Path, names: set[str]) -> list[str]:
    """Verify docs/workflows.md links every skill."""
    path = root / "docs/workflows.md"
    if path.is_symlink():
        return [f"{path}: catalog/workflow guide must not be a symbolic link"]
    if path.is_file():
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            return [f"{path}: cannot read UTF-8: {error}"]
        linked = set(re.findall(r"\.\./skills/([^/)#\s]+)/SKILL\.md", text))
    else:
        linked = set()
    return [f"{path}: no link to ../skills/{n}/SKILL.md" for n in sorted(names - linked)]


def check_packs(root: Path, names: set[str]) -> list[str]:
    """packs.json drives install.py --pack and its companion warnings."""
    path = root / "packs.json"
    if not os.path.lexists(path):
        return []
    try:
        data = load_json_object_unique(path)
    except ValueError as error:
        return [str(error)]
    except OSError as error:
        return [f"{path}: invalid JSON: {error}"]
    return _mf.validate_packs_data(path, data, names)


def only_leftovers(path: Path) -> bool:
    """A folder a pull emptied of tracked files: nothing left but caches, Finder files or empty folders."""
    return all("__pycache__" in f.relative_to(path).parts or f.name == ".DS_Store"
               for f in path.rglob("*") if f.is_file())


def main() -> int:
    skills_dir = REPO / "skills"
    if skills_dir.is_symlink():
        print(f"{skills_dir}: skills root must not be a symbolic link")
        return 1
    if not skills_dir.is_dir():
        print(f"{skills_dir}: missing skills directory")
        return 1
    errors, skills = [], []
    for p in sorted(skills_dir.iterdir()):
        if p.is_symlink():
            errors.append(f"{p}: skill root must not be a symbolic link")
        elif p.is_dir() and not only_leftovers(p):
            skills.append(p)
    catalog = {p.name for p in skills}
    docs = REPO / "docs"
    errors += check_reader_links(REPO) + check_packs(REPO, catalog)
    if docs.is_symlink():
        errors.append(f"{docs}: docs directory must not be a symbolic link")
    else:
        errors += check_catalog(REPO, catalog) + check_workflows(REPO, catalog)
    explicit_skills: set[str] = set()
    for skill in skills:
        if not os.path.lexists(skill / "SKILL.md"):
            errors.append(f"{skill}: no SKILL.md")
            continue
        errors += check_skill(skill, explicit_skills)
    for root in LEAK_ROOTS:
        target = REPO / root
        if target.is_symlink():
            if root != "docs":
                errors.append(f"{target}: leak scan root must not be a symbolic link")
            continue
        if target.exists():
            for f in text_files(target, include_hidden=(root == "docs")):
                for n, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                    errors += leak_errors(f, line, n)
    private, notice = check_private_names()
    errors += private
    if notice:
        print(notice)
    vendor_path = REPO / "vendor.json"
    if os.path.lexists(vendor_path):
        try:
            vendor = load_json_object_unique(vendor_path)
            skills_list = vendor.get("skills", [])
            clash = {
                s["name"] for s in skills_list if isinstance(s, dict) and isinstance(s.get("name"), str)
            } & catalog
            errors += [f"vendor.json: '{n}' is also a catalog skill" for n in sorted(clash)]
        except ValueError as error:
            errors.append(str(error))
        except (OSError, TypeError) as error:
            errors.append(f"{vendor_path}: invalid JSON: {error}")
    harnesses_path = REPO / "harnesses.json"
    try:
        harnesses_data = load_json_object_unique(harnesses_path)
    except ValueError as error:
        errors.append(str(error))
    except OSError as error:
        errors.append(f"{harnesses_path}: invalid JSON: {error}")
    else:
        errors += _mf.validate_harnesses_data(harnesses_path, harnesses_data, catalog)
        codex_only = (
            {item for item in harnesses_data.get("codex_only", []) if isinstance(item, str)}
            if isinstance(harnesses_data.get("codex_only"), list)
            else set()
        )
        if not docs.is_symlink():
            mt = _h["skill_frontmatter"].markdown_transition
            errors += _cr.check_catalog_modes(REPO, explicit_skills, codex_only, mt)
            errors += _cr.check_workflows_placement(REPO, catalog, explicit_skills, mt)
        errors += _cr.check_claude_marketplace(REPO, catalog, codex_only, load_json_object_unique)
    for e in errors:
        print(e)
    print(f"{len(skills)} skills checked, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    if sys.argv[1:] in (["-h"], ["--help"]):
        print("Usage: check.py\n\n" + __doc__)
        sys.exit(0)
    sys.exit(main())
