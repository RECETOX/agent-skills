---
name: galaxy-datatypes
description: Write, register, test, and review Galaxy datatypes for galaxyproject/galaxy. Use when adding or modifying a datatype class, sniffer, converter, composite datatype, or datatypes_conf.xml entry; when debugging why a file is not auto-detected or typed correctly; when testing datatypes locally; or when preparing a datatype PR. Requires a local Galaxy checkout.
---

# Galaxy Datatypes

Author upstream-quality datatype support for Galaxy. Patterns below are
verified against Galaxy release_25.1 (commit `ad8e40de4a42`); re-verify symbol
names against the checkout in front of you before trusting any line number —
the API moves. Official guide: `doc/source/dev/data_types.md`
(https://docs.galaxyproject.org/en/master/dev/data_types.html).

## Prerequisites

- `GALAXY_ROOT` — path to a Galaxy checkout (default `~/dev/galaxy`).
- Python with Galaxy's dependencies (its venv, e.g. `~/dev/galaxy/.venv/bin/python`),
  because the scripts import `galaxy.datatypes`.
- Detailed docs live next to this file:
  - `references/best-practices.md` — every rule with a file/line citation.
  - `references/architecture.md` — registry API, inheritance map, conf reference.
  - `references/testing.md` — copy-paste test recipes and CI wiring.

## 1. Decide the shape

| Situation | Do |
|---|---|
| File is already handled by an existing datatype | nothing — reuse it |
| Format is identical to an existing type, you only want a distinct extension for tool I/O plumbing | add only a `<datatype ... subclass="true">` conf entry (dynamic subclass, no Python) |
| Format has distinct sniffing/metadata/peek needs | write a new class + conf registration + `<sniffer>` |

Base-class picker (most formats are `Text` or an existing `Binary` subclass):

| Parent | Use for | Key facts |
|---|---|---|
| `galaxy.datatypes.data.Text` | line-oriented plain text | `is_binary = False` already set |
| `galaxy.datatypes.tabular.Tabular` | delimited columns | column-type guessing metadata |
| `galaxy.datatypes.interval.Interval` | genomic ranges | chromCol/startCol/endCol meta, Trackster |
| `galaxy.datatypes.binary.Binary` | anything with magic bytes | override `set_peek`, keep binary mime |
| `galaxy.datatypes.data.Data` | last resort | **`is_binary = True` by default** |

Gotcha: `Data.is_binary` defaults to `True` (`lib/galaxy/datatypes/data.py:231`).
A textual datatype that doesn't set `is_binary = False` (directly or via a `Text`
parent) is skipped by the sniffer dispatch for text files
(`lib/galaxy/datatypes/sniff.py:721-728`).

## 2. Implement the class

Put the class in the module matching its family (`sequence.py`, `interval.py`,
`text.py`, `tabular.py`, `binary.py`, `proteomics.py`, `images.py`, …) or a new
module in `lib/galaxy/datatypes/` if none fits. Required/typical members:

```python
from galaxy.datatypes.binary import Binary   # or Text/Tabular/...
from galaxy.datatypes.metadata import MetadataElement
from galaxy.datatypes.sniff import build_sniff_from_prefix


@build_sniff_from_prefix                     # modern style: sniff comes from sniff_prefix
class MyFormat(Binary):
    """Short format description

    >>> from galaxy.datatypes.sniff import get_test_fname
    >>> get_test_fname is fine; use a real fixture in lib/galaxy/datatypes/test/:
    >>> MyFormat().sniff(get_test_fname('1.myformat'))
    True
    """

    file_ext = "myformat"
    edam_format = "format_XXXX"              # look it up in the EDAM ontology — never invent

    # optional, only if tools consume it (see production checklist):
    # MetadataElement(name="n_items", desc="Number of items", default=0, readonly=True, visible=True)

    def sniff_prefix(self, file_prefix):
        """Magic-byte / header check on the pre-read prefix — never read the whole file."""
        return file_prefix.startswith_bytes(b"MAGIC")

    def set_peek(self, dataset, is_multi_byte=False):
        if not dataset.dataset.purged:
            dataset.peek = "Binary myformat file"
            dataset.blurb = f"{self.file_ext} file"
        else:
            dataset.peek = "file does not exist"
            dataset.blurb = "file purged from disk"
```

Rules that decide PR acceptance (full list in `references/best-practices.md`):
- Prefer `sniff_prefix(self, file_prefix)` + `@build_sniff_from_prefix`
  (`lib/galaxy/datatypes/sniff.py:757`) over hand-rolled `sniff(filename)`.
- `sniff`/`sniff_prefix` must not read the whole file or use unbounded memory.
  `set_meta`/`set_peek` must not read the whole file without justification.
- Metadata only when tools consume it — not as a display substitute.
- Composite (multi-file) datatypes: **not** a separate base class — set
  `composite_type = "basic" | "auto_primary_file"` and call
  `add_composite_file(...)` in `__init__` (`lib/galaxy/datatypes/data.py:233-235,931`);
  `auto_primary_file` must implement `generate_primary_file()`. Real exemplar:
  `AnvioComposite` (`lib/galaxy/datatypes/anvio.py:21-110`). See
  `references/best-practices.md` for XML-side `<composite_file>` and gotchas.
- Converters (datatype→datatype transforms) are small Galaxy *tools* under
  `lib/galaxy/datatypes/converters/` (`*.xml` + optional `*.py`), referenced
  from the source datatype's conf entry via
  `<converter file="x_to_y.xml" target_datatype="y"/>`.

## 3. Register in `datatypes_conf.xml`

Edit `lib/galaxy/config/sample/datatypes_conf.xml.sample` (the tracked file —
`config/datatypes_conf.xml` is per-instance and untracked). For a local Galaxy
instance, mirror the entry into the instance's config instead/in addition.

```xml
<registration ...>
    <datatype extension="myformat" type="galaxy.datatypes.binary:MyFormat"
              mimetype="application/octet-stream" display_in_upload="true"
              description="My format." />
...
<sniffers>
    <!-- ORDER IS SIGNIFICANCE: most rigidly defined formats FIRST.
         A loose sniffer early steals detections from rigid ones later. -->
    <sniffer type="galaxy.datatypes.binary:MyFormat"/>
```

- Extension charset: lowercase letters, digits, `_`, `-`, `.`.
- `auto_compressed_types="gz"` auto-registers `myformat.gz` + conversions
  (see the `fasta` entry, conf line ~167).
- `<infer_from suffix="fa"/>` maps bare `.fa` uploads to this type.
- Subclass-only entries (`subclass="true"`) can carry `edam_format`/`edam_data`;
  non-subclass entries ignore them (`lib/galaxy/datatypes/registry.py:195-202`).
- Every snifffable datatype that should auto-detect at a **controlled priority**
  needs an explicit `<sniffer>` entry. Without one it isn't lost —
  `append_to_sniff_order` (`registry.py:451-462`) appends any non-subclass
  datatype with a `sniff` to the *tail* of the order — but it then runs after
  every listed sniffer and can lose files to looser formats earlier. And typos
  fail **silently**: `<snipper>` at conf line 1425 (real upstream bug) has been
  demoting the `auspice.json` sniffer to last-resort position since it landed.
  Validate with the script below.

## 4. Test

1. **Doctest in the class docstring** (runs in CI via `run_tests.sh` doctest
   modules). Reference fixture with `galaxy.datatypes.sniff.get_test_fname`.
2. **Real fixture** under `lib/galaxy/datatypes/test/` named `1.<ext>` —
   adding it auto-enrolls an upload/integration test case
   (`test/integration/test_datatype_upload.py`).
3. **Unit test** in `test/unit/data/datatypes/test_<name>.py` — two patterns:
   registry-level (`example_datatype_registry_for_sample()` + `sniff.guess_ext`)
   and direct (`MyFormat().sniff(...)` / `.set_meta(...)` with `MockDataset`
   from `test/unit/data/datatypes/util.py`). Recipes in `references/testing.md`.

Run:

```bash
cd "$GALAXY_ROOT"
.venv/bin/pytest test/unit/data/datatypes/test_<name>.py
.venv/bin/pytest --doctest-modules lib/galaxy/datatypes/<module>.py
tox -e lint && tox -e mypy        # datatypes are linted (ruff+flake8) and mypy-checked
```

## 5. Validate before claiming done (skill scripts)

```bash
# conf loads cleanly; reports ConfigurationErrors + swallowed warnings
"$GALAXY_ROOT/.venv/bin/python" scripts/validate_datatype.py --sample

# what will Galaxy sniff this sample file as?
"$GALAXY_ROOT/.venv/bin/python" scripts/validate_datatype.py --sniff /path/to/sample.myformat

# is extension registered, collision-free, uploadable, sniffable?
"$GALAXY_ROOT/.venv/bin/python" scripts/validate_datatype.py --sample --extension myformat

# generate a skeleton (class + conf lines + unit test), staged in /tmp
python3 scripts/scaffold_datatype.py --class MyFormat --ext myformat --base binary --sniffable
```

Exit code 1 = config problems found. Never conclude "the datatype works" from
the conf alone — run at least the `--sniff` check against a real file.

## 6. PR checklist (paste into PR, per upstream docs)

```
## Production Data Types Checklist
- Do any of your `sniff`, `set_meta`, `set_peek` implementations use an unbounded amount of memory?
  - [ ] No.
- Does your `sniff` implementation read through the entirety of the file?
  - [ ] No.
- Do `set_meta` or `set_peek` read through the entirety of the file? (discouraged; justify)
  - [ ] No.
- Does your datatype include metadata elements? (metadata must be consumed by tools, not the UI)
  - [ ] No.
```

Files a minimal add-datatype PR touches (cf. merged netcdf4 PR #23575):
1. class in `lib/galaxy/datatypes/<family>.py` (with doctest),
2. registration + `<sniffer>` lines in `lib/galaxy/config/sample/datatypes_conf.xml.sample`,
3. fixture in `lib/galaxy/datatypes/test/`,
4. unit test in `test/unit/data/datatypes/`,
5. (+ converter `.py`+`.xml` pair and CI wiring if shipping a converter).

## Anti-patterns (will get a PR rejected)

- **Tool Shed "datatype packages"** (`tool_shed_datatypes`, `register_datatypes`,
  `type="package:..."`): deprecated and ignored at install
  (`lib/galaxy/tool_shed/galaxy_install/install_manager.py:230`). Site-local
  additions today = an extra `datatypes_conf.xml` listing
  (`datatypes_config_file` accepts a list; later files override, first sniffer
  wins) pointing at classes on `sys.path`.
- **Old tutorial APIs that no longer exist**: `DatatypeRegistry`,
  `register_datatype()`, `guess_format()`, `CompositeDatatype`,
  `registry_uploadable`, `file_size`/`empty`/`binary()` datatype methods,
  `structure.py`/`expressions.py`/`ids.py` modules. Grep the checkout before
  using any name from a blog post.
- Editing only `config/datatypes_conf.xml` and expecting an upstream PR to pass CI.
- `sniff` implementations that open and scan the entire file.

## Scripts

- `scripts/validate_datatype.py` — loads any `datatypes_conf.xml` through
  Galaxy's own `Registry` (the de-facto validator Galaxy lacks), reports errors
  and warnings, checks one extension's status, sniffs a sample file.
- `scripts/scaffold_datatype.py` — modern-style skeleton generator
  (`--base {text,tabular,binary,data}`, `--sniffable`, `--composite
  {basic,auto_primary_file} --component name[:binary][:optional]`), staged in
  `/tmp`; copies into `$GALAXY_ROOT` only with `--install`.
