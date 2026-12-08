#!/usr/bin/env python3
"""Pre-flight checks for bioconda/conda meta.yaml recipes.

Catches the traps bioconda CI only surfaces after a ~35 min build,
most of them mulled/biocontainer test failures (see
references/bioconda-ci.md):

  E  folder name != package name
  E  git_url source (bioconda uses_vcs_url)
  E  build.sh AND build/script both present (conda-build refuses)
  E  missing sha256
  E  license missing / GPL without license_file
  E  test command that is really a YAML mapping (unquoted ": " trap)
  E  test command referencing a `test: files:` entry (never ships to mulled)
  E  $SRC_DIR used in a test command (not rewritten in mulled -> /x)
  W  test: requires: present (NOT installed in the mulled container)
  W  compiler('..') without stdlib('..')
  W  version constraint without whitespace (`numpy>=1.20`)
  W  version starting with 'v'
  W  missing recipe-maintainers
  W  missing build/number

Exit code: 1 if any ERROR, else 0.

Usage: check_recipe.py recipes/<pkg>/meta.yaml [more/meta.yaml ...]
       check_recipe.py recipes/<pkg>            # dir containing meta.yaml

This is a fast shadow of a subset of `bioconda-utils lint` plus the mulled
semantics that lint does NOT check. Always still run the real thing:
  bioconda-utils lint recipes/ config.yml --packages <pkg>
"""

from __future__ import annotations

import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml")

SET_RE = re.compile(r"""{%-?\s*set\s+(\w+)\s*=\s*(["'])(.*?)\2\s*-?%}""")
ANY_VAR_RE = re.compile(r"{{\s*(.*?)\s*}}")


def render_minimal(text: str) -> str:
    """Expand {% set %} + plain {{ var|lower }} just enough to parse YAML.

    Falls back to leaving tokens intact; unknown expressions (compiler(...),
    pin_*) become a placeholder string so yaml parsing does not choke.
    """
    sets = {k: v for k, _, v in SET_RE.findall(text)}

    def sub_var(m: re.Match) -> str:
        expr = m.group(1).strip()
        parts = [p.strip() for p in expr.split("|")]
        val = sets.get(parts[0])
        if val is None:
            # arbitrary expression (compiler('c'), pin_subpackage(...), PYTHON…)
            # — keep identifiers intact (word chars only ⇒ safe plain YAML
            # scalar anywhere, incl. inline inside already-quoted strings)
            return f"__JINJA_{re.sub(chr(92) + 'W+', '_', expr)}__"
        for f in parts[1:]:
            if f == "lower":
                val = val.lower()
            elif f == "upper":
                val = val.upper()
        return val

    text = SET_RE.sub("", text)
    # strip remaining jinja control lines ({% if %}, {% set x = ... non-literal %})
    text = re.sub(r"{%.*?%}", "", text)
    text = ANY_VAR_RE.sub(sub_var, text)
    return text


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def e(self, msg: str) -> None:
        self.errors.append(msg)

    def w(self, msg: str) -> None:
        self.warnings.append(msg)


def check(meta_path: str, rep: Report) -> None:
    recipe_dir = os.path.dirname(os.path.abspath(meta_path))
    raw = open(meta_path, encoding="utf-8").read()
    rendered = render_minimal(raw)
    try:
        doc = yaml.safe_load(rendered)
    except yaml.YAMLError as exc:
        rep.e(f"meta.yaml does not parse even after jinja-stripping: {exc}")
        return
    if not isinstance(doc, dict):
        rep.e("meta.yaml did not parse to a mapping")
        return

    name = str((doc.get("package") or {}).get("name") or "")
    version = str((doc.get("package") or {}).get("version") or "")
    skips = {str(s) for s in ((doc.get("extra") or {}).get("skip-lints")) or []}

    folder = os.path.basename(recipe_dir)
    if name and folder not in (name, "recipes") and not recipe_dir.rstrip("/").endswith(f"recipes/{name}"):
        add = rep.w if "folder_and_package_name_must_match" in skips else rep.e
        add(f"E-folder: recipe folder '{folder}' != package name '{name}'"
            + (" (skip-lints claims this is intentional)" if "folder_and_package_name_must_match" in skips else ""))
    if version.lower().startswith("v"):
        rep.w(f"W-version: '{version}' starts with v (version_starts_with_v)")

    build = doc.get("build") or {}
    if "number" not in build:
        rep.w("W-build: build/number missing (defaults 0; add it explicitly)")

    # build.sh + inline script conflict
    has_buildsh = any(
        f in os.listdir(recipe_dir) for f in ("build.sh", "build.bat")
    )
    if has_buildsh and build.get("script"):
        rep.e("E-script: build.sh AND build/script both present — conda-build refuses")

    # sources
    sources = doc.get("source")
    src_list = sources if isinstance(sources, list) else [sources] if sources else []
    for s in src_list:
        if not isinstance(s, dict):
            continue
        if "git_url" in s:
            add = rep.w if "uses_vcs_url" in skips else rep.e
            add("E-source: git_url used (bioconda uses_vcs_url; tarball+sha256 required)"
                + (" — has skip-lints entry" if "uses_vcs_url" in skips else ""))
        if "git_url" not in s:  # missing_hash applies to URL sources only
            if "sha256" not in s:
                if "md5" in s:
                    rep.w("W-source: md5 only — sha256 preferred (missing_hash accepts either)")
                else:
                    rep.e("E-source: no sha256/md5 hash (missing_hash)")
            elif not re.fullmatch(r"[0-9a-f]{64}", str(s["sha256"]).strip()):
                rep.e("E-source: sha256 does not look like 64 hex chars")

    # compilers need stdlib
    reqs = doc.get("requirements") or {}
    build_reqs = " ".join(str(r) for r in (reqs.get("build") or []))
    if "compiler(" in build_reqs or "__JINJA_compiler" in build_reqs:
        if "stdlib(" not in build_reqs and "__JINJA_stdlib" not in build_reqs:
            rep.w("W-stdlib: compiler() in build but no stdlib('c') (compiler_needs_stdlib_c)")

    # whitespace in constraints (crude but effective on the rendered text)
    for sect in ("host", "run"):
        for dep in reqs.get(sect) or []:
            d = str(dep)
            if re.match(r"^[A-Za-z0-9_.\-]+[<>=!]=\S", d.replace(" ", "")) and " " not in d:
                rep.w(f"W-constraint: '{d}' lacks whitespace around version spec")

    # tests
    test = doc.get("test") or {}
    commands = test.get("commands") or []
    files = test.get("files") or []
    if not commands and not test.get("imports") and "run_test.sh" not in os.listdir(recipe_dir):
        rep.e("E-tests: no test commands/imports/run_test.sh (missing_tests)")
    if test.get("requires"):
        rep.w("W-mulled: test/requires deps are NOT installed in the mulled container — "
              "commands must not need them (move such tests to run_test.sh)")
    if files:
        rep.w("W-mulled: test/files stages only into conda-build test_tmp; "
              "verify nothing in commands depends on them")

    file_basenames = {os.path.basename(str(f)) for f in files}
    for cmd in commands if isinstance(commands, list) else [commands]:
        if isinstance(cmd, dict):
            rep.e(f"E-yaml: test command parsed as YAML mapping: {cmd!r} — "
                  "quote it (embedded ': ' is the usual culprit)")
            continue
        cmd = str(cmd)
        if "$SRC_DIR" in cmd or "${SRC_DIR}" in cmd:
            rep.e(f"E-mulled: $SRC_DIR in test command (degrades in mulled): {cmd[:60]}")
        for tok in re.split(r"[\s'\"]+", cmd):
            base = os.path.basename(tok)
            if base and base in file_basenames:
                rep.e(f"E-mulled: command references '{base}' from test/files "
                      f"— never present in the mulled container: {cmd[:60]}")

    # about
    about = doc.get("about") or {}
    if not about.get("license"):
        rep.e("E-license: about/license missing (missing_license)")
    lic = str(about.get("license") or "")
    if lic.lower().startswith(("gpl", "agpl", "lgpl", "rust")) and not about.get("license_file"):
        rep.e("E-license: GPL-family license needs license_file shipped (gpl_requires_license_distributed)")
    if not about.get("home") or not about.get("summary"):
        rep.w("W-about: home/summary missing")

    maintainers = ((doc.get("extra") or {}).get("recipe-maintainers")) or []
    if not maintainers:
        rep.w("W-maintainers: extra/recipe-maintainers empty — fill your GitHub handle")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    rep = Report()
    for arg in argv:
        path = os.path.join(arg, "meta.yaml") if os.path.isdir(arg) else arg
        if not os.path.isfile(path):
            rep.e(f"not found: {path}")
            continue
        check(path, rep)
    for msg in rep.errors:
        print(f"ERROR   {msg}")
    for msg in rep.warnings:
        print(f"warning {msg}")
    print(f"\n{len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
