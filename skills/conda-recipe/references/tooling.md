# Tooling reference — scaffolding, linting, building, debugging

Compiled 2026-12-07 from grayskull 3.2.0 (local install, `--help` + source +
real generation runs), bioconda-utils source at tags v4.4.1/v5.4.1, and the
bioconda contributor docs. Commands marked ✓ were run or read from source;
mark UNVERIFIED otherwise.

## Install matrix (this machine, 2026-12-07)

| Tool | Status | Install / location |
|---|---|---|
| grayskull 3.2.0 | ✓ installed | micromamba env `grayskull` → `~/micromamba/envs/grayskull/bin/grayskull` |
| bioconda-utils | not installed | `mamba create -n bioconda -c conda-forge -c bioconda --strict-channel-priority bioconda-utils` (CI pins `v4.4.1`; upstream v5.4.1) |
| conda-build (`conda skeleton`) | via any conda env | `conda skeleton cran\|cpan` (pypi skeleton is deprecated → grayskull) |
| conda-smithy | feedstocks only | `conda smithy rerender` in conda-forge feedstocks after any config change |

Caches/creds: bioconda-utils caches repodata 8 h under
`$XDG_CACHE_HOME/bioconda-utils` (`--cache DIR`, `--refresh-repodata`);
upload/maintenance commands read `ANACONDA_TOKEN`, `QUAY_LOGIN`/`QUAY_OAUTH_TOKEN`,
`GITHUB_TOKEN`; build image override `BUILD_ENV_IMAGE`/`--docker-base-image`.

## grayskull — recipe scaffolding (PyPI, GitHub, local sdist, CRAN)

```bash
grayskull pypi <pkg>                      # → ./<pkg>/recipe.yaml   (V1 default!)
grayskull pypi <pkg>=1.2.3 -o recipes     # pinned version; -o DIR must PRE-EXIST (3.2.0 bug)
grayskull pypi https://github.com/org/repo --tag v1.2.3
grayskull pypi --list-missing-deps <pkg>  # deps absent on checked indexes
grayskull pypi --recursive <pkg>          # generate recipes for missing deps too
grayskull cran <Pkg>                      # → r-<Pkg>, R CMD INSTALL build
```

Facts that change how you use it (all ✓ verified against 3.2.0):

- **Default output is recipe V1 (`recipe.yaml`)** since 3.2.0. Bioconda CI
  builds v0 → always pass **`--no-use-v1-format`** for bioconda recipes.
- Version target is positional `pkg=1.2.3` — there is no `--version-pinning`,
  `--str-off`, `-i`, `--setup-py`, or `--use-vcs` flag (checked full git
  history; commonly cited tutorials are stale).
- No stdout pipe mode: `--stdout` only toggles progress print; output always
  lands in `<output>/<pkg>/recipe.yaml`.
- **No Bioconductor support** (zero hits in entire git history) — use
  `bioconda-utils bioconductor-skeleton` instead.
- sha256 is always auto-filled (PyPI digests; download+compute otherwise).
  Re-check when switching source (GitHub archive tarball hashes change if the
  ref moves).
- Maintainer is guessed from `git config user.name` via a GitHub API lookup —
  verify `extra.recipe-maintainers`.
- `pin_compatible('numpy')` in run is added automatically only when a compiler
  is present; all other pins need manual review (see recipe-authoring.md
  §Pinning).
- Metadata merge (PyPI JSON + setup.py/cfg/pyproject) is automatic, no flag.
- CRAN: Imports/Depends → host+run verbatim constraints, `Suggests` dropped,
  `r-base` unpinned, archived packages fail outright. For bioconda CRAN recipes
  still finish with `bioconda-utils clean-cran-skeleton`.
- Typical fixups after any generation: review license pick, drop bogus
  `pip`/`setuptools` host deps, adjust `tests`, replace PyPI-only deps found
  via `--list-missing-deps`, sanity-check the python lower bound.
- No user config file exists (no `.grayskull`); name mapping table lives in
  the package's `strategy/config.yaml`.

## bioconda-utils — lint / build / maintenance

Run from a bioconda-recipes checkout root (defaults `recipes/` + `config.yml`).
**CI pins v4.4.1** (argh CLI); upstream is 5.x (typer). Flag split:

| Task | v4.4.1 = CI | 5.x |
|---|---|---|
| build + container tests | `--docker --mulled-test` | `--docker --mulled-build-and-test` |
| recipe format | meta.yaml only | + rattler-build `recipe.yaml` |
| extras missing in 4.x | — | `diagnostics`, `create-mulled-manifests` |

```bash
# reproduce a PR pipeline locally (v4.4.1 flags):
bioconda-utils lint  recipes/ config.yml --git-range master...HEAD
bioconda-utils build recipes/ config.yml --docker --mulled-test \
                   --packages '<pkg>' --force
```

- `--git-range BASE REF`: only recipes whose meta.yaml/build.sh changed since
  merge-base. `--force` **ignores git-range entirely** — then only
  `--packages GLOB` selects. Build order = dependency DAG.
- `lint --list-checks` enumerates all checks; `lint --try-fix` applies
  mechanical fixes; `--exclude CHECK` repeats. **Only ERROR severity fails**;
  WARNING/INFO advisory.
- Command inventory (v5.4.1, ✓ from cli.py): `lint build diagnostics dag
  dependent duplicates update-pinning bioconductor-skeleton
  clean-cran-skeleton autobump create-mulled-manifests
  annotate-build-failures list-build-failures bulk-trigger-ci
  handle-merged-pr`. Legacy `dosecheck`/`check-build-environment`/`blacklists`
  do not exist in any retrievable tag.
- Skeletons: `bioconda-utils bioconductor-skeleton recipes/ config.yml
  --packages DESeq2 [--recursive --bioc-version N]`;
  `bioconda-utils clean-cran-skeleton recipes/r-mypkg/meta.yaml --no-windows`.

### Lint check catalog (v5.4.1, grouped; default severity ERROR)

| Group | Checks |
|---|---|
| completeness | `missing_build_number home summary license tests hash`, `missing_version_or_name`, `empty_meta_yaml`, `missing_meta_yaml` |
| build/help | `should_use_compilers`, `compilers_must_be_in_build`, `compiler_needs_stdlib_c`, `missing_run_exports`, `cython_must_be_in_host`, `cython_needs_compiler`(W), `uses_setuptools`(I), `setup_py_install_args` |
| noarch | `should_be_noarch_python/_generic`, `should_not_be_noarch_compiler/_skip/_source`, `should_not_use_skip_python` |
| policy | `uses_vcs_url`, `folder_and_package_name_must_match`, `version_starts_with_v`, `should_not_use_fn`, `has_windows_bat_file`, `cran_packages_to_conda_forge`, `gpl_requires_license_distributed`(W), `long_summary`(W), `extra_identifiers_*`, `outputs_name_same_as_package_name` |
| deprecation | `uses_javajdk`, `uses_perl_threaded`, `uses_matplotlib`(W), `deprecated_numpy_spec` |
| repo (needs repodata) | `in_other_channels`, `build_number_needs_bump`, `build_number_needs_reset`, `recipe_is_blacklisted` |
| syntax/render | `version_constraints_missing_whitespace`, `duplicate_key_in_meta_yaml`, `unknown_selector`, `jinja_render_failure`, `conda_render_failure` |

(`uses_vcs_url` has no Bioconductor exception — ~old git_url recipes predate
the lint; new recipes must use tarballs.)

Skip mechanisms: `extra: skip-lints: [check_name]  # justification`, or HEAD
commit-message trailer `[lint skip <func> for recipes/<name>]`.

## conda-build / general utilities

- `conda render recipes/<pkg>` — render jinja+selectors; always do this before
  trusting `test:` content (catches the YAML `": "` mapping trap early).
- `conda mambabuild recipes/<pkg>` (boa solver, fast) or `conda build` —
  native single-recipe build+test without bioconda-utils' selection/DAG logic;
  needs the channels in `.condarc` yourself and never covers the mulled stage.
- Smoke-test a freshly built package before touching a shared env:
  `conda create -n <pkg>-test -c local <pkg>` then run it from that env.
- `openssl sha256 <file>` / `sha256sum` — hashes (or copy from PyPI).
- `conda debug <recipe>` — drop into a broken build environment.
- `conda skeleton cran <Pkg>` / `conda skeleton cpan <Dist>` — when grayskull
  doesn't cover it (CPAN, archived CRAN — UNVERIFIED whether cpan still works
  in current conda-build).
- rattler-build — local builds of v1 `recipe.yaml` (conda-forge feedstocks
  opting in; bioconda not yet).
- `conda build --old-build / skiplist`: bioconda's "blacklist" concept is the
  git-tracked skiplist (`skiplist.py`).

## Debugging built packages & containers

```bash
docker images | head                    # find the mulled image hash from the log
docker run -it <hash> bash              # reproduce a failing mulled test by hand
# (inside: prefix is /usr/local, CWD /, busybox userland)
```

- Find the real error: first `BIOCONDA ERROR` in the job log; output until
  next `BIOCONDA BUILD START/SUMMARY`.
- anaconda.org HTTP 500: transient upload flakiness — re-run.
- `BUILD SKIP: skipping recipes/<pkg> for additional platform osx-arm64`:
  expected for local non-docker builds; use `--docker --force` to build the
  Linux container anyway.
- Docker build cost: build-env + mulled images consume ~3–11 GB disk; on
  macOS, Docker Desktop must share the build root (e.g. `/opt`) or mounts fail
  with "path ... is not shared from the host".
- Dead source 404: add `https://depot.galaxyproject.org/software/<pkg>/...`
  (Cargo Port) as an extra `source: url:` entry with its sha256.

## scripts/check_recipe.py (this skill)

Fast pre-lint for the traps CI finds 35 min later — mulled test semantics
(`test: files:` referenced from commands, `$SRC_DIR`, `test: requires:`),
the YAML `": "` mapping trap, missing sha256, `build.sh`+`script` clash, GPL
without `license_file`, compiler-without-stdlib. Honors `extra: skip-lints`
for `uses_vcs_url`/`folder_and_package_name_must_match`. Validated 2026-12-07
against a synthetic all-traps recipe (5/5 errors) and 40 random upstream
recipes (1 true positive: a genuinely old git_url recipe).

```bash
python3 scripts/check_recipe.py recipes/<pkg>     # exit 1 on ERRORs
```

Shadow only — never replaces `bioconda-utils lint` + a docker/mulled build.
