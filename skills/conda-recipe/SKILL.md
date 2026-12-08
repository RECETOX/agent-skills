---
name: conda-recipe
description: Write, debug, lint, and build conda recipes (meta.yaml/recipe.yaml) for bioconda and conda-forge. Use when creating or fixing a meta.yaml, debugging mulled/biocontainer test failures, running bioconda-utils lint/build, or scaffolding recipes with grayskull or conda skeleton.
---

# Conda recipe authoring (bioconda / conda-forge)

Three version facts change everything downstream: bioconda CI pins
**bioconda-utils v4.4.1** while docs describe 5.x; CI builds **v0
`meta.yaml`** while grayskull 3.2+ emits **v1 `recipe.yaml`** by default; and
the mulled container test has semantics no other test shares.

## Workflow

| Step | Do | Tool |
|---|---|---|
| 1. Scaffold | Pick the scaffolder row below, generate, strip skeleton junk | grayskull / bioconda-utils |
| 2. Author | Fill the per-language template from `references/recipe-authoring.md` | — |
| 3. Pre-check | Trap checker first (fast), then the real linter | `scripts/check_recipe.py`, `bioconda-utils lint recipes/ config.yml --packages <pkg>` |
| 4. Build | Native: `conda mambabuild recipes/<pkg>`; full CI reproduction: `bioconda-utils build recipes/ config.yml --docker --mulled-test --packages '<pkg>' --force` | — |
| 5. Version update | bump `version`, update `sha256`, reset `build/number` to 0, verify deps still resolve | — |

Channel priority everywhere: conda-forge > bioconda > defaults.

## Pick the scaffolder

| Upstream | Command | Gotcha |
|---|---|---|
| PyPI / GitHub python | `grayskull pypi <pkg>=<ver> --no-use-v1-format` | V1 output is the default — bioconda needs the flag; `-o DIR` must pre-exist |
| CRAN (has Bioconductor deps) | `grayskull cran <Pkg>` or `conda skeleton cran` | then `bioconda-utils clean-cran-skeleton` |
| Bioconductor | `bioconda-utils bioconductor-skeleton recipes/ config.yml --packages <Name>` | grayskull has **no** Bioconductor support |
| CPAN | `conda skeleton cpan <Dist>` | |
| C/C++/autotools, Java, anything else | hand-write from the universal skeleton | tarball + sha256, never git_url |

## The mulled rule (most-failed build stage — internalize first)

After the conda build passes, CI re-runs **only `test: commands` +
`test: imports`** in a minimal BusyBox container built from **the package +
its `run` deps alone**:

- `test: requires:` is NOT installed; `run_test.sh` and `test: files:` do not
  exist. **A test command must never touch a `test: files:` input** (verified
  failure: GNU MCSim — green conda tests, mulled died on
  `File not found "perc.model"`; 47 upstream recipes carry the latent bug).
- `$PREFIX` → `/usr/local` and `$R ` → `Rscript ` are rewritten textually;
  **`$SRC_DIR` is not** — it silently degrades. CWD is `/`, BusyBox userland.
- Every test must be self-contained from the installed package:
  `${PREFIX}`-absolute paths, fixtures generated inline (`mktemp -d`), or
  examples installed under `$PREFIX/share/<pkg>/` by `build.sh`.
- This same image is published as the quay.io biocontainer — mulled green is
  the only signal that the runtime image works.

Full semantics: `references/bioconda-ci.md`.

## Hard rules (lint ERRORs or silent wrongness)

1. Checksummed release **tarball, never `git_url`**; sha256 over md5; no
   downloads inside `build.sh`; patches beside `meta.yaml`.
2. Build number **0 on every version bump**, +1 for recipe-only changes —
   wrong number = silently no rebuild.
3. Tests mandatory, functional-light (`--version`/`--help`/`import`); no test
   data in the repo; full upstream suites discouraged.
4. Pure python → `noarch: python` + `python_min` pattern; jars/data →
   `noarch: generic`; compilers in `build:` with `{{ stdlib('c') }}` beside
   them; never hardcode gcc.
5. Exact-case SPDX `license:`; `license_file:` for GPL-family.
6. `--no-deps --no-build-isolation` on pip installs; `pip check` in tests.
7. Library recipes ship `run_exports` with
   `pin_subpackage(name, max_pin=...)` — use the `name` variable, not a
   hardcoded string (mismatched string → `ValueError: Didn't find subpackage
   version info`). A new pin/run_exports must be **built and published before**
   any dependent recipe can resolve it; CI cannot see pins introduced in the
   same change.
8. Quote any test command containing `": "` — YAML parses it as a mapping.

## Build-failure triage

| Symptom | Cause → fix |
|---|---|
| mulled `File not found` | test uses `test: files:`/`test: requires:` → make self-contained or move to `run_test.sh` |
| `Found a build.sh script and a build/script section` | keep exactly one of the two |
| `ValueError: Didn't find subpackage version info` | `pin_subpackage` string ≠ package name; use the `{{ name }}` variable |
| `zlib.h: No such file` | `export CPATH=${PREFIX}/include` (+`-I/-L` in CFLAGS/LDFLAGS) |
| `/usr/bin/perl: bad interpreter` | `sed -i.bak '1 s\|.*\|#!/usr/bin/env perl\|' $PREFIX/bin/foo` |
| `g++ not found` / wrong compiler | use `$CC`/`$CXX`, `make CC=$CC` — never hardcode in Makefiles |
| source 404 / vanished | add the Cargo Port mirror `https://depot.galaxyproject.org/software/...` + its sha256 |
| autoconf result depends on container | pin `ac_cv_lib_*` cache vars explicitly (MCSim lesson) |
| exit 127 in `make` | missing `makeinfo` → `touch` the `.info` target |
| `BUILD SKIP: ... for additional platform osx-arm64` | expected for local non-docker builds; use `--docker --force` |
| anaconda.org HTTP 500 | transient upload flakiness; re-run |
| need system libs | last resort: `extra: container: extended-base: True` |

## Known failure modes

- `git_url`/`hg_url` source; unhashed URL; md5 where sha256 is available.
- Test commands needing anything beyond the package + its `run` deps.
- Hand-written upper-bound pins in `run:` — global pins live in the shared
  `conda_build_config.yaml` files; new pins belong there, not in recipes.
- `java-jdk` (use `openjdk`), `perl-threaded`, `matplotlib` (→ `-base`),
  `setup.py install` (→ pip), setuptools at runtime without skip-lints.
- Windows `.bat` files in bioconda recipes; `skip:` combined with `noarch:`.
- "Fixing" WARNING-severity lints by guessing — only ERRORs fail builds.
- Depending on a package version without checking it is actually packaged
  (query anaconda.org / depot.galaxyproject.org first).

## References

- `references/recipe-authoring.md` — skeletons (universal, Python, R,
  compiled, Maven-from-source), full metadata field list, pinning policy,
  verified env vars.
- `references/bioconda-ci.md` — CI pipeline, source-verified mulled semantics,
  lint severity model, version-pinned flag tables.
- `references/tooling.md` — grayskull + bioconda-utils + conda-build command
  reference (verified flags, nonexistent-flag watchlist), lint check catalog,
  Docker notes.
- `scripts/check_recipe.py` — pre-lint trap checker (mulled traps, YAML trap,
  hash/license/source rules); validated against real upstream recipes.
