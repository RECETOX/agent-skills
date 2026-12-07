#!/usr/bin/env python3
"""Offline pre-PR check for one Galaxy Training Network (GTN) tutorial folder.

Dependency-light (stdlib; PyYAML if available) subset of the checks GTN CI
runs, so an author gets fast feedback before pushing. It is NOT authoritative:
the repo's own tooling is —

  bundle exec ruby bin/lint.rb -p <tutorial.md>   # full linter, GTN:000-046
  python3 bin/check-broken-boxes.py <tutorial.md> # box nesting (stdlib-only)
  bundle exec ruby bin/validate-frontmatter.rb    # kwalify schema validation

This script DELEGATES to those when they can run in the current environment
(inside the training-material checkout), then adds standalone checks that
never need ruby/gems. Exit code: 1 if any FAIL, 0 otherwise.

Usage:
  check_tutorial.py PATH_TO_TUTORIAL_DIR [PATH2 ...] [--repo ROOT] [--quick]
  check_tutorial.py PATH_TO/tutorial.md            # file arg also accepted

Checks map to CI jobs:
  "GTN Tutorial Linting"  -> bin/lint.rb, check-broken-boxes, frontmatter,
                             contributors   (this script's front-matter part)
  "[CI] GTN Build Testing" -> build errors mirrored here: unmatched Liquid
                             tags, broken image refs, file sizes, url shapes
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml  # optional; membership checks degrade gracefully without it
except ImportError:  # pragma: no cover
    yaml = None

TIME_EST_RE = re.compile(r"^(?:([0-9]+)[Hh])?(?:([0-9]+)[Mm])?(?:([0-9.]+)[Ss])?$")
ZENODO_RE = re.compile(
    r"^$|^https://zenodo.org/records?/[0-9]+/?$|^https://doi.org/10.5281/zenodo\.[0-9]+/?$"
)
REQUIRED_KEYS = ("layout", "title", "questions", "objectives", "key_points",
                 "time_estimation", "contributions")
CONTRIB_KEYS = {"authorship", "editing", "testing", "ux", "infrastructure",
                "reviewing", "funding", "translation", "data"}
ORG_GRANT_ONLY = {"funding"}
MAX_TESTDATA_BYTES = 10 * 1024 * 1024  # bin/check-file-sizes.sh


class Report:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.warns: list[str] = []
        self.notes: list[str] = []

    def fail(self, msg: str) -> None:
        self.fails.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def note(self, msg: str) -> None:
        self.notes.append(msg)

    def dump(self) -> int:
        for tag, items in (("FAIL", self.fails), ("WARN", self.warns), ("NOTE", self.notes)):
            for m in items:
                print(f"[{tag}] {m}")
        print(f"-- {len(self.fails)} fail, {len(self.warns)} warn, {len(self.notes)} note")
        return 1 if self.fails else 0


def find_repo_root(start: Path) -> Path | None:
    for p in [start.resolve(), *start.resolve().parents]:
        if (p / "bin" / "schema-tutorial.yaml").is_file() and (p / "Makefile").is_file():
            return p
    return None


def split_front_matter(text: str) -> tuple[str | None, str]:
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)(.*)$", text, re.S)
    if not m:
        return None, text
    return m.group(1) + "\n", m.group(2)


def load_contributor_ids(repo: Path) -> tuple[set, set, set]:
    ids: list[set] = [set(), set(), set()]
    if yaml is None:
        return tuple(ids)
    for i, fname in enumerate(("CONTRIBUTORS.yaml", "ORGANISATIONS.yaml", "GRANTS.yaml")):
        f = repo / fname
        if f.is_file():
            try:
                ids[i] = set(yaml.safe_load(f.read_text()) or {})
            except Exception:
                pass
    return tuple(ids)


def check_front_matter(fm_text: str, tutorial: Path, repo: Path | None, rep: Report) -> dict | None:
    data = None
    if yaml is None:
        for key in REQUIRED_KEYS:
            if not re.search(rf"^{key}:", fm_text, re.M):
                rep.fail(f"front matter missing required key `{key}` (bin/schema-tutorial.yaml)")
        rep.warn("PyYAML not installed - only key presence was checked")
        return None
    try:
        data = yaml.safe_load(fm_text) or {}
    except yaml.YAMLError as e:
        rep.fail(f"front matter is not parseable YAML: {e}")
        return None
    if not isinstance(data, dict):
        rep.fail("front matter is not a YAML mapping")
        return None

    for key in REQUIRED_KEYS:
        if key not in data:
            rep.fail(f"missing required field `{key}` -> CI 'GTN Tutorial Linting' (validate-frontmatter)")
    if data.get("layout") != "tutorial_hands_on" and "layout" in data:
        rep.fail(f"layout must be `tutorial_hands_on`, got {data.get('layout')!r}")
    if data.get("hands_on") == "external":
        rep.note("external tutorial (hands_on: external) - reduced expectations")

    te = data.get("time_estimation", "")
    if "time_estimation" in data and (not isinstance(te, str) or not TIME_EST_RE.match(te) or not te):
        rep.fail(f"time_estimation {te!r} does not match schema pattern (e.g. 10M, 1H30M)")

    zl = data.get("zenodo_link", "")
    if "zenodo_link" in data and not (isinstance(zl, str) and ZENODO_RE.match(zl)):
        rep.fail(f"zenodo_link {zl!r} must be '' or https://zenodo.org/records/<id> "
                 f"or https://doi.org/10.5281/zenodo.<id> (bin/lint.rb GTN:029/040)")

    for key in ("questions", "objectives", "key_points"):
        v = data.get(key)
        if v is not None and (not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v) or not v):
            rep.fail(f"`{key}` must be a non-empty list of strings")

    contrib = data.get("contributions")
    if contrib is not None:
        if not isinstance(contrib, dict) or not contrib:
            rep.fail("`contributions` must be a non-empty map (authorship/editing/testing/...)")
        else:
            bad = set(contrib) - CONTRIB_KEYS
            if bad:
                rep.fail(f"contributions has unknown subkeys: {sorted(bad)}")
            if not contrib.get("authorship"):
                rep.warn("contributions has no `authorship` list")
            if repo is not None:
                cids, oids, gids = load_contributor_ids(repo)
                if cids:  # empty => files missing or yaml failed
                    valid = cids | oids | gids
                    for sub, names in contrib.items():
                        for n in names or []:
                            pool = (oids | gids) if sub in ORG_GRANT_ONLY else valid
                            if n not in pool:
                                rep.fail(f"contributions.{sub} lists `{n}` which is not in "
                                         f"CONTRIBUTORS/ORGANISATIONS/GRANTS.yaml -> "
                                         f"CI 'GTN Tutorial Linting' (validate-contributors)")

    lvl = data.get("level")
    if lvl is not None and lvl not in ("Introductory", "Intermediate", "Advanced"):
        rep.fail(f"level {lvl!r} not in Introductory/Intermediate/Advanced")

    # subtopic must match the topic metadata (best effort from the path)
    sub = data.get("subtopic")
    if sub and repo:
        parts = tutorial.relative_to(repo).parts if repo in tutorial.resolve().parents or repo == tutorial.parent else ()
        topic = next((p for p in tutorial.resolve().parts if (repo / "topics" / p).is_dir()
                      and p != "topics"), None)
        meta = repo / "topics" / str(topic) / "metadata.yaml" if topic else None
        if meta and meta.is_file() and yaml is not None:
            try:
                tmeta = yaml.safe_load(meta.read_text()) or {}
                subs = {s.get("id") for s in tmeta.get("subtopics", [])}
                if subs and sub not in subs:
                    rep.fail(f"subtopic {sub!r} not among {sorted(x for x in subs if x)} in {meta.relative_to(repo)}")
            except yaml.YAMLError:
                pass
    return data


def check_markdown(md: str, tutorial: Path, repo: Path | None, rep: Report, data: dict | None) -> None:
    body = md
    lines = md.splitlines()
    for pat, tag, msg in (
        (r"\{%", r"%\}", "unmatched `{%` Liquid tag (GTN:005)"),
        (r"\{\{", r"\}\}", "unmatched `{{` Liquid interpolation (GTN:006)"),
    ):
        if len(re.findall(pat, body)) != len(re.findall(tag, body)):
            culprits = [f"L{i}" for i, l in enumerate(lines, 1)
                        if len(re.findall(pat, l)) != len(re.findall(tag, l))][:3]
            rep.fail(msg + f" - candidate line(s): {', '.join(culprits) or 'spans lines'}"
                     " -> check CI 'GTN Tutorial Linting' bin/lint.rb")

    if re.search(r"^#\s+Introduction\s*$", body, re.M):
        rep.fail("leading `# Introduction` heading is not allowed (GTN:046)")
    if re.search(r"!\[\s*\]\(", body):
        rep.fail("image with empty alt text (GTN:011) -> htmlproofer enforces alt text")
    if "testtoolshed" in body:
        rep.fail("testtoolshed.g2.bx.psu.edu link found - only toolshed.g2 is allowed (GTN:009)")

    for m in re.finditer(r"toolshed\.g2\.bx\.psu\.edu/repos/([^\s\")#]+)", body):
        segs = [s for s in m.group(1).split("/") if s]
        if len(segs) < 4:
            rep.warn(f"ToolShed URL not in full form repos/{{owner}}/{{repo}}/{{tool}}/{{version}}: "
                     f"toolshed.g2.bx.psu.edu/repos/{m.group(1)} (GTN:008)")

    if "zenodo.org/api" in body:
        rep.fail("zenodo.org/api links forbidden, use zenodo.org/records/... (GTN:029/040)")

    # image refs resolve (relative to tutorial dir; ../.. paths as-is)
    for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", body):
        target = m.group(1)
        if target.startswith(("http://", "https://", "/", "{%", "{{")):
            continue  # absolute or Liquid-generated URL ({% link %}/{% icon %})
        if not (tutorial / target).exists():
            rep.fail(f"image not found: {target} (resolved from {tutorial})")

    # {% link path [extra] %} targets exist relative to repo root
    if repo:
        for m in re.finditer(r"\{%\s*link\s+([^\s%\"']+[^\s%\"]*)", body):
            rel = m.group(1)
            if not (repo / rel).exists():
                rep.fail(f"{{% link %}} target does not exist: {rel}")

    # {% cite KEY %} resolvable in tutorial.bib
    if (tutorial / "tutorial.bib").is_file():
        bib = (tutorial / "tutorial.bib").read_text(errors="replace")
        keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
        for m in re.finditer(r"\{%\s*cite\s+([^%]+?)\s*%\}", body):
            for key in m.group(1).split():
                if key not in keys:
                    rep.warn(f"{{% cite {key} %}} not found in tutorial.bib")
    elif re.search(r"\{%\s*cite\s", body):
        rep.warn("uses {% cite %} but no tutorial.bib next to tutorial.md")


def check_folder(tutorial: Path, repo: Path | None, rep: Report, data: dict | None) -> None:
    for f in tutorial.rglob("*"):
        if f.is_file() and (" " in f.name or "?" in f.name):
            rep.fail(f"filename contains space or '?': {f.relative_to(tutorial)} (GTN:012/014)")
        if f.is_symlink():
            rep.fail(f"symlink in tutorial folder (GTN:013): {f.relative_to(tutorial)}")

    wf = tutorial / "workflows"
    if wf.is_dir():
        if not (wf / "index.md").is_file():
            rep.warn("workflows/ exists but workflows/index.md (`layout: workflow-list`) is missing")
        gas = sorted(wf.glob("*.ga"))
        if not gas:
            rep.warn("no *.ga workflow in workflows/ (validate-has-workflow exempts dev/contributing only)")
        title = (data or {}).get("title", "") if isinstance(data, dict) else ""
        for ga in gas:
            try:
                doc = json.loads(ga.read_text(errors="replace"))
            except json.JSONDecodeError:
                rep.fail(f"{ga.name} is not valid JSON (GTN:019)")
                continue
            ann = doc.get("annotation") or ""
            if title and title not in ann and ann != "":
                rep.warn(f"{ga.name}: annotation {ann!r} should contain the tutorial title (GTN:015)")
            elif not ann:
                rep.warn(f"{ga.name}: missing \"annotation\": \"{title}\" (GTN:015)")
            tests = list(wf.glob(ga.stem + "*test*.yml")) + list(wf.glob("*workflow-tests.yml"))
            if not tests:
                rep.note(f"{ga.name}: no planemo test file (<name>-test.yml) -> CI workflow-test not covering it")
        td = wf / "test-data"
        if td.is_dir():
            for f in td.rglob("*"):
                if f.is_file() and f.stat().st_size > MAX_TESTDATA_BYTES:
                    rep.fail(f"{f.relative_to(tutorial)} > 10MB - put it on Zenodo and use a "
                             f"`location:` link (bin/check-file-sizes.sh)")
    elif (tutorial / "data-library.yaml").exists():
        rep.note("data-library.yaml without workflows/ - fine, it is generated from zenodo_link")

    dl = [f for f in tutorial.iterdir() if f.name.lower().startswith("datalib") or "data-library" in f.name.lower()]
    for f in dl:
        if f.name != "data-library.yaml":
            rep.fail(f"data library file must be named exactly `data-library.yaml`, got {f.name} (GTN:023)")

    for name in ("tutorial.md",):
        if not (tutorial / name).exists():
            rep.fail(f"{name} missing - not a tutorial folder")

    slides = tutorial / "slides.html"
    if slides.exists():
        s_fm, _ = split_front_matter(slides.read_text(errors="replace"))
        if s_fm is None:
            rep.fail("slides.html has no front matter block")
        elif "tutorial_slides" not in s_fm:
            rep.fail("slides.html front matter must use `layout: tutorial_slides`")


def delegate(tutorial: Path, repo: Path, rep: Report) -> None:
    """Run the repo's own validators when possible; failures there are final."""
    tmd = tutorial / "tutorial.md"
    r = subprocess.run(["python3", str(repo / "bin" / "check-broken-boxes.py"), str(tmd)],
                       capture_output=True, text=True, timeout=120, cwd=repo)
    out = (r.stdout + r.stderr).strip()
    if "Traceback" in r.stderr or "ModuleNotFoundError" in r.stderr:
        rep.note("bin/check-broken-boxes.py could not run: " + r.stderr.strip().splitlines()[-1])
    elif out:
        rep.fail("bin/check-broken-boxes.py reported:\n" +
                 "\n".join("    " + l for l in out.splitlines()[:20]))
    # full linter needs the bundle; only try when bundler is present
    if (repo / "Gemfile.lock").exists() and subprocess.run(["which", "bundle"], capture_output=True).returncode == 0:
        r = subprocess.run(["bundle", "exec", "ruby", "bin/lint.rb", "-p", str(tmd)],
                           capture_output=True, text=True, timeout=600, cwd=repo)
        if r.stdout.strip() or r.returncode != 0:
            tag = "WARN" if r.returncode == 0 else "FAIL"
            entry = "bin/lint.rb -p output:\n" + "\n".join("    " + l for l in
                    (r.stdout + r.stderr).strip().splitlines()[:30])
            (rep.fails if tag == "FAIL" else rep.warns).append(entry)
    else:
        rep.note("bundler unavailable - skipped `bundle exec ruby bin/lint.rb -p` "
                 "(the authoritative linter; run it via `make lint` in the GTN env or docker)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", help="tutorial dir or tutorial.md path")
    ap.add_argument("--repo", help="GTN repo root (default: auto-detect from path)")
    ap.add_argument("--quick", action="store_true", help="skip delegating to repo tools")
    args = ap.parse_args()

    rep = Report()
    rc = 0
    for raw in args.paths:
        p = Path(raw).resolve()
        tutorial = p.parent if p.is_file() else p
        repo = Path(args.repo).resolve() if args.repo else find_repo_root(tutorial)
        print(f"== {tutorial}")
        if repo:
            print(f"   repo: {repo}")
        else:
            rep.warn("could not detect GTN repo root - repo-dependent checks skipped")
        tmd = tutorial / "tutorial.md"
        if not tmd.is_file():
            rep.fail(f"{tutorial}: no tutorial.md")
            rc |= 1
            continue
        md = tmd.read_text(errors="replace")
        fm, _ = split_front_matter(md)
        data = check_front_matter(fm, tutorial, repo, rep) if fm else None
        if fm is None:
            rep.fail("no YAML front matter block found in tutorial.md")
        check_markdown(md, tutorial, repo, rep, data)
        check_folder(tutorial, repo, rep, data)
        if repo and not args.quick:
            delegate(tutorial, repo, rep)
    rc |= rep.dump()
    return rc


if __name__ == "__main__":
    sys.exit(main())
