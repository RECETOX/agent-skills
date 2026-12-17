# Recipe authoring reference

Compiled 2026-12-07 from conda-forge docs (verified pages), bioconda
contributor docs (current page set), conda-build source, and first-hand
session evidence (GNU MCSim PR #71257; jmzTab-M source recipe).

## Source strategy first — pick the row

| Upstream | Source strategy | Template below |
|---|---|---|
| PyPI package | sdist tarball + sha256 | §Python |
| CRAN R (has Bioconductor/bioconda dep) | CRAN tarball + sha256 | §R |
| Bioconductor | release tarball via skeleton | §R |
| C/C++/Fortran autotools/make | release tarball + patches in recipe dir | §Compiled |
| Java/Maven/Gradle | release-tag tarball, build from source | §JVM-from-source |
| Java with only published jars | jar URL + sha256 (accepted fallback) | §JVM |
| Disappeared upstream tarball | add Cargo Port mirror as extra URL | `references/bioconda-ci.md` |

Hard rules (bioconda + conda-forge agree): checksummed **tarball, never
`git_url`** (lint `uses_vcs_url`); sha256 over md5; no downloads inside
`build.sh`; patches live next to `meta.yaml`.

## Universal skeleton (meta.yaml, v0 — the format bioconda CI builds)

```yaml
{% set name = "pkgname" %}
{% set version = "1.2.3" %}

package:
  name: {{ name|lower }}
  version: {{ version }}

source:
  url: https://.../pkgname-{{ version }}.tar.gz
  sha256: <64-hex>

build:
  number: 0            # 0 for every NEW version; +1 for recipe-only changes

requirements:
  build: []            # compilers + build tools only; omit if empty
  host: []             # interpreters, libs linked at build time
  run: []              # everything needed at runtime

test:
  commands:
    - pkgname --help   # must be self-contained — see bioconda-ci.md

about:
  home: https://...
  license: SPDX-id     # exact case
  license_file: LICENSE
  summary: One line.

extra:
  recipe-maintainers:
    - your-github-handle
```

`build.number` discipline: 0 on version bump, increment for any recipe change
at the same version — otherwise CI silently does not rebuild
(`build_number_needs_bump`/`_needs_reset` lints).

## §Python (PyPI)

```yaml
build:
  number: 0
  noarch: python
  script: {{ PYTHON }} -m pip install . -vv --no-deps --no-build-isolation
  entry_points:
    - toolname = pkg.cli:main

requirements:
  host:
    - python {{ python_min }}.*
    - pip
    - setuptools       # only if the build needs it
  run:
    - python >={{ python_min }}
    - numpy            # NO version — pinning comes from global config

test:
  imports:
    - pkg
  commands:
    - pip check
    - toolname --help
```

- `--no-deps --no-build-isolation` is mandatory (conda-forge verified): pip
  must not resolve PyPI; every runtime dep must appear in `run`.
- Pure Python + no platform-specific build ⇒ `noarch: python`
  (lint `should_be_noarch_python`); noarch forbids `skip:` — express old
  Python exclusions as `python >3` instead; non-noarch recipes must `skip`
  and must not pin Python ranges (lints `should_not_be_noarch_skip`,
  `should_not_use_skip_python`).
- `cython` goes in `host` and requires a `c` compiler in `build`
  (`cython_must_be_in_host`/`cython_needs_compiler`).
- setuptools in `run` is a lint error unless genuinely used at runtime
  (`pkg_resources`) — then `extra: skip-lints: [uses_setuptools]`.
- `setup.py install` (legacy builds) needs
  `--single-version-externally-managed --record=record.txt`
  (`setup_py_install_args`).
- Version from setuptools_scm/git metadata:
  `build: script_env: - SETUPTOOLS_SCM_PRETEND_VERSION={{ version }}`.
- Dependency spec style: `python >=3.9` with spaces
  (`version_constraints_missing_whitespace`).

## §R (CRAN / Bioconductor)

```yaml
{% set version = "1.30.0" %}

package:
  name: bioconductor-deseq2
  version: {{ version }}

source:
  url: https://bioconductor.org/packages/release/bioc/src/contrib/DESeq2_{{ version }}.tar.gz
  sha256: <hash>

build:
  number: 0

requirements:
  host:
    - r-base
    - r-ggplot2        # all R deps as r- prefixed packages
  run:
    - r-base
    - r-ggplot2

test:
  commands:
    - $R -e "library('DESeq2')"           # $R rewritten to Rscript in mulled
```

- CRAN packages go to bioconda **only** if they depend on
  Bioconductor/bioconda packages (`cran_packages_to_conda_forge` lint).
- Prefixes: `r-`, `bioconductor-`; names lowercased by the skeletons.
- Remove skeleton junk: `bld.bat`, `{% set posix %}`/`{% set native %}` lines,
  win conditionals, the whole `requirements.build` block — or
  `bioconda-utils clean-cran-skeleton recipes/r-mypkg/meta.yaml --no-windows`.
- Bioconductor *data* packages are not shipped as data: a `post-link.sh`
  curls the tarball at install time (with bioarchive/depot mirrors + md5).
  Known trap: post-link curl without `-L` broke when servers moved.
- R version is part of the build string (`r41...`); pinning
  `=version=rXXhash_0` exactly can fail — relax to `=version` or bump `_0`→`_1`.

## §Compiled (C/C++/autotools)

```yaml
requirements:
  build:
    - {{ compiler('c') }}
    - {{ stdlib('c') }}
    - make
    - autoconf-archive        # as needed
  host:
    - zlib
    - ncurses
  run:
    - zlib
```

- Never hardcode `gcc`/`clang`; activation scripts set
  `$CC $CXX $FC $CFLAGS $LDFLAGS`. Override Make vars from the command line
  (`make CC=$CC`) instead of patching Makefiles; prefer `make CC=$CC` to
  sed-patching, and `CFLAGS +=` patches over clobbering `CFLAGS =`.
- `stdlib('c')` next to compilers is now lint-enforced
  (`compiler_needs_stdlib_c`).
- Headers/libs not found (`zlib.h`):
  `export CFLAGS="$CFLAGS -I$PREFIX/include"`, `export LDFLAGS="$LDFLAGS -L$PREFIX/lib"`,
  or `export CPATH=${PREFIX}/include`.
- Hardcoded `#!/usr/bin/perl` shebangs:
  `sed -i.bak '1 s|^.*$|#!/usr/bin/env perl|' $PREFIX/bin/foo` (`-i.bak` works
  on both BSD and GNU sed).

### Autoconf cache variables discipline (MCSim lesson — generalizes!)

`configure` probes of *optional* libraries (`AC_CHECK_LIB`/`AC_CHECK_HEADER`)
bake results into `config.h` and generated scripts, so **what else happens to
be in the container changes the built package** — and can even change numerics
(MCSim: `HAVE_LIBGSL` flipped `SEED_DEFAULT`). Determinism recipe:

```bash
export ac_cv_lib_gsl_main=no \
       ac_cv_lib_z_zlibVersion=no \
       ...        # every probe you care about, explicit yes/no
./configure --prefix=$PREFIX --with-mpi=no
```

Then assert build-time coherence (`grep HAVE_LIBGSL config.h` etc.). Also:
re-assert installed `config.h` if the tarball ships a stale one, and check
whether installed headers actually *need* it before removing it.

Other autotools/build traps from the same session:
- `makemcsim`-style installed scripts carrying `@CC@` placeholders → patch to
  `${CC:-cc}` and add explicit rpath.
- texinfo target failing with exit 127 when `makeinfo` missing → `touch`
  the generated `.info` file.
- Tools that stamp absolute paths into outputs break naive reference-diff
  tests — run such tests in a `mktemp -d` sandbox with relative paths.

## §JVM

Jar-install (what the old jmztab-m recipe did): download jar, install under
`$PREFIX/share/$PKG_NAME-$PKG_VERSION-$PKG_BUILDNUM`, symlink a wrapper script
into `$PREFIX/bin`, `noarch: generic`, run dep `openjdk` (bioconda `java-jdk`
is deprecated, lint `uses_javajdk`).

### §JVM-from-source (Maven; verified end-to-end on jmzTab-M, 2026-12-03)

```yaml
build:
  number: 0
  script: build.sh          # real compilation ⇒ drop noarch: generic

requirements:
  build:
    - maven
    - openjdk >=24          # match the tag's target bytecode, not master
    - git                   # maven plugins reading SCM metadata
  run:
    - openjdk >=24
```

`build.sh`: `mvn -B package -DskipTests` (tests hit network/CV web services);
shade/fat-jar module gives a self-contained artifact.
Proven pitfalls:
- `buildnumber-maven-plugin` runs at `validate` and **aborts without `.git`**
  → pass `-Dmaven.buildNumber.revisionOnScmFailure="${PKG_VERSION}"` and keep
  `git` as build dep.
- Maven needs network at build time — fine on bioconda, **not allowed** on
  conda-forge.
- Building from a tarball loses upstream dependency pinning; the source hash
  is your only pin.
- Raising the `openjdk` floor is a user-visible behavior change: it invalidates
  every existing env resolution that pinned lower. (jmztab-m: 11 → 24 when
  replacing a jar recipe with a source build.)
- Wrapper scripts: test their argument passthrough with a local `java` shim;
  `mvnw` pins matter — conda-forge `maven` version should match
  (`3.10.2` == upstream pin, lucky case).

## Pinning & run_exports policy

- Do **not** hand-write upper bounds in `run:` — global pins come from the
  shared `conda_build_config.yaml` files (conda-forge-pinning + bioconda's
  override); new pins live there, not in individual recipes. Reference pinned
  packages by bare name. Exception: an explicit `>=1.2,<2` range is
  legitimate where upstream ABI is *known* unstable; `>=`-only floors are
  always fine (`python >=3.9`).
- `pin_subpackage(...)`: outputs of the *same* recipe.
  `pin_compatible(...)`: external host deps built against.
- Library recipes should publish
  `build: run_exports: [{{ pin_subpackage(name, max_pin='x.x') }}]`
  (missing = lint `missing_run_exports`). Use the `name` variable, not a
  hardcoded string — a string that doesn't match a built subpackage fails with
  `ValueError: Didn't find subpackage version info for '<string>'`.
  `max_pin`: `x` for semver ≥1, `x.x` for 0.x, `None` for calendar versioning.
  Downstream then lists the dep version-free. **The run_exports must be built
  and published before a dependent recipe resolves it** — CI cannot see pins
  introduced in the same change.
- `run_constrained:` = optional-but-constrained deps
  (`optional-sub =={{ version }}`).
- ABI ambiguity (`x.*` vs `x.x.*`) → check abi-laboratory.

## Environment variables (verified against conda-build `environ.py`)

In `build.sh` / recipe Jinja (source: `conda_build/environ.py:405-450`):
`PREFIX` (install prefix = host prefix in cross builds), `BUILD_PREFIX`,
`SRC_DIR`, `SP_DIR`, `PYTHON`, `STDLIB_DIR`, `PY_VER`, `SUBDIR`,
`PKG_NAME`/`PKG_VERSION`/`PKG_BUILDNUM`, plus `CPU_COUNT`, `RECIPE_DIR`, and
compiler-set `CC/CXX/CFLAGS/LDFLAGS`.
In tests, conda-build rewrites `PREFIX` and `SRC_DIR` per test env
(`conda_build/build.py:2563`). **In mulled containers only `$PREFIX` survives
the rewrite** — see `references/bioconda-ci.md` before writing any
`test:` command with paths.

## Naming & metadata details that cause lint churn

- Name lowercase, hyphens preferred; folder must equal package name
  (`folder_and_package_name_must_match`); `python-` prefix resolves PyPI
  name collisions (weblogo → `python-weblogo`).
- Version PEP 386, must not start with `v` (`version_starts_with_v`).
- `should_not_use_fn`: no `source/fn` (exception: multiple URLs sharing a
  filename).
- Duplicate names across channels → `in_other_channels` lint; suffix
  `-bio` if unavoidable.
- Java/data/noarch ⇒ `noarch: generic` (`should_be_noarch_generic`).
- Full `about:` field vocabulary: `home`, `summary` (one line — long text goes
  to `description` with `|` block scalar), `license` (exact-case SPDX),
  `license_family`, `license_file`, `dev_url` (code repo), `doc_url`.
- Identifiers block: `extra: identifiers: [doi:10.1234/..., biotools:Name]` —
  no whitespace around `:`.
- Lint skips: `extra: skip-lints: [name]  # justification`, or per-commit
  `[lint skip <func> for recipes/<name>]` in the HEAD commit message.
- Find reference recipes by GitHub search:
  `org:bioconda path:meta.yaml "noarch: python"`, or grep all 11k+ local
  recipes — they are the de-facto style corpus (all still legacy `meta.yaml`).

## recipe.yaml (v1) status

Bioconda CI still builds v0 `meta.yaml` (bioconda-utils v4.4.1); the lone v1
recipe in the repo (`recipes/onkopus`) is the exception. conda-forge docs show
both syntaxes (`${{ }}` templating, `if:/then:`); bioconda-utils 5.x adds
rattler-build support. **Default to meta.yaml for bioconda today**; v1 applies
only to conda-forge feedstocks that explicitly opt in.
