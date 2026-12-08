# Bioconda CI pipeline and mulled test semantics

Compiled 2026-12-07 from bioconda contributor docs (current page set),
bioconda-utils source (clone at master `f0c756da`, tags v4.4.1–v5.4.1),
`bioconda_utils/pkg_test.py`, and first-hand session evidence
(GNU MCSim, 2026-11-05, verified against the live CI log).

## Version warning

Bioconda CI pins **bioconda-utils v4.4.1** (`BIOCONDA_UTILS_TAG` in
`bioconda-common/common.sh`), while the contributor docs describe the 5.x
typer CLI. Quote flags per version:

| Task | CI / v4.4.1 | 5.x |
|---|---|---|
| build w/ container tests | `--docker --mulled-test` | `--docker --mulled-build-and-test` |
| CLI framework | `argh` | `typer` |
| recipe schema | `meta.yaml` (v0) | also rattler-build `recipe.yaml` |

## Pipeline anatomy (PR.yml)

1. **Lint** job: `bioconda-utils lint recipes/ config.yml --git-range <base>...HEAD`.
2. **Linux Tests** (~35 min): `bioconda-utils build recipes/ config.yml --docker --mulled-test --git-range origin/$BASE HEAD`.
3. **OSX-64 Tests**: same without docker.
4. Merge triggers upload of the conda package **and** a BusyBox-based
   biocontainer image on quay.io (mulled-build). Old versions are never
   deleted (broken ones move to `bioconda/label/broken`).

Selection logic: `--packages` globs ∩ recipes changed in `--git-range`, minus
the skiplist, built in dependency-DAG order. `--force` also ignores git-range.
CI failures that abort with anaconda.org **HTTP 500** are transient upload
flakiness — a re-run succeeds.

Reproduce the pipeline locally from the repo root:

```bash
bioconda-utils lint  recipes/ config.yml --git-range master...HEAD
bioconda-utils build recipes/ config.yml --docker --mulled-test \
    --packages '<pkg>' --force        # v4.4.1 flags
```

Docker is required to reproduce the mulled stage. On machines without a
usable Docker daemon, mulled semantics can still be established by reading
`pkg_test.py` and simulating (CWD `/`, minimal env) — this matched the real
harness exactly in the MCSim session.

## Mulled / container test semantics — the decisive facts

`pkg_test.py` runs **only** `test/commands` and `test/imports` inside a
minimal BusyBox container created **from the package alone** (plus its `run`
deps):

- `test/requires:` is NOT installed there (it only affects the conda-build
  native test phase).
- `test/run_test.sh`, `run_test.py`, and `test/files:` never exist in the
  container. `test/files:` stages files into conda-build's `test_tmp` only.
  **Never reference `test: files:` content from `test: commands`** — the MCSim
  recipe passed build + 22/22 in-container conda tests and still failed the
  mulled stage with `File not found "perc.model"`. 47 existing recipes carry
  the latent bug; workarounds seen upstream: generate inputs inline (`htslib`)
  or guard with `if [ -f ... ]` (`d4tools`).
- Commands are joined with `" && "` under `bash -c`, **CWD `/`**, and prefixed
  with `/usr/local/env-execute true` + `source env-activate.sh`.
- Textual rewrites before execution: `$PREFIX`/`${PREFIX}` → `/usr/local`
  (involucro convention) and `$R ` → `Rscript `. **`$SRC_DIR` is NOT
  rewritten** — it silently degrades (to `/x`); never use it in test commands.
- Debug a failing container interactively:
  `docker run -it quay.io/biocontainers/<pkg>:<ver>--<build> bash`.

Consequence for recipe authoring: every test must be **self-contained from the
installed package**: `${PREFIX}`-absolute paths, fixtures generated inline
(`echo ... > $(mktemp -d)/x`) or shipped *inside the package* (e.g. install an
example under `$PREFIX/share/<pkg>/examples/` in `build.sh`). The MCSim
differential test became one self-contained `mktemp -d` + `cd` +
relative-path command — beware tools that stamp absolute input/output paths
into their outputs (MCSim's `mod` bakes the model path into `model.c`, which
breaks naive reference diffs).

Native conda-build test phase (what `conda build` runs): `run_test.sh`/test
section with `test/requires` installed; there `PREFIX` and `SRC_DIR` env vars
*are* rewritten per test (`conda_build/build.py:2563` —
`rewrite_vars = ["PREFIX", "SRC_DIR"]`).

## YAML traps in `test:` sections

- A test command containing `": "` parses as a YAML **mapping**, not a string —
  silent until rendering/lint. Quote such commands.
- Always render the recipe (`conda render recipes/<pkg>` or
  `bioconda-utils lint`) before trusting test content.

## Lint severity

Only ERROR-severity checks fail the build (e.g. `should_use_compilers`,
`missing_tests`, `build_number_needs_bump`, `should_be_noarch_python`,
`in_other_channels`, `missing_hash`, and — now enforced — missing
`{{ stdlib('c') }}`/`run_exports`). WARNINGS are advisory; do not "fix" by
guessing. `bioconda-utils lint --list-checks` enumerates all checks;
`--try-fix` applies mechanical fixes.

## R/Bioconductor CI notes

- CRAN packages belong on conda-forge unless they depend on
  Bioconductor/bioconda packages (lint-enforced); then bioconda with `r-` /
  `bioconductor-` prefixes.
- Generate skeletons with `bioconda-utils bioconductor-skeleton` (see
  tooling.md), clean `.bat` entries and `posix`/`native` selector lines.
- Data packages download at post-link via curl and use archive mirrors
  (bioarchive/depot — see Cargo Port section in tooling.md); the classic
  failure is `curl -L` redirect handling.
