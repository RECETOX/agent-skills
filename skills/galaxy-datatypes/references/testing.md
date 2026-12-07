# Datatype Testing Reference

References verified at release_25.1 / `ad8e40de4a` (see `best-practices.md`
header for the permalink prefix). Run everything from `$GALAXY_ROOT`
(`pytest.ini:7` puts `lib` on `pythonpath`, so plain `pytest` works in the
Galaxy venv).

## Where tests live

| What | Where | CI hook |
|---|---|---|
| Doctests in datatype modules | class docstrings in `lib/galaxy/datatypes/*.py` | `run_tests.sh -u` runs `--doctest-modules` over `lib` + `test/unit` (`run_tests.sh:492-509`) |
| Format fixtures | `lib/galaxy/datatypes/test/` (resolved by `sniff.get_test_fname`, `sniff.py:62`) | auto-collected by `test/integration/test_datatype_upload.py` |
| Unit tests | `test/unit/data/datatypes/test_*.py` | `run_tests.sh -u` |
| Upload integration | `test/integration/test_datatype_upload.py` — one parametrized case per fixture file, matched to the longest registered extension (:28-70) | integration CI lane |
| Converter tools | `<conv>.xml` `<tests>` in `lib/galaxy/datatypes/converters/` | `.github/workflows/converter_tests.yaml:52-68` (`planemo lint` + `planemo test` for every converter XML) |
| Static checks | ruff + flake8 (`tox -e lint`), mypy (`tox -e mypy`; datatypes modules have per-module entries in `mypy.ini`) | lint CI |

## Pattern 1 — direct class instantiation (sniff / set_meta / validate)

The dominant pattern; no registry, no server. Helpers from
`test/unit/data/datatypes/util.py`:
`get_input_files(*names)` copies fixtures to a tmpdir **and asserts their MD5s
are unchanged afterwards** (catches in-place mutation, util.py:73-87);
`get_dataset(filename, index_attr=...)` yields a `MockDataset` with
`.metadata` (:54-62); `MockDataset` implements the dataset protocol surface
(:34-52).

Real example, `test/unit/data/datatypes/test_vcf.py:13-23`:

```python
from galaxy.datatypes.tabular import Vcf, VcfGz
from .util import get_dataset, get_input_files

def test_vcf_sniff():
    vcf_datatype = Vcf()
    vcf_bgzip_datatype = VcfGz()
    with get_input_files("1.vcf_bgzip", "1.vcf", "vcf_gzipped.vcf.gz") as input_files:
        vcf_bgzip, uncompressed, compressed = input_files
        assert vcf_bgzip_datatype.sniff(vcf_bgzip) is True
        assert vcf_bgzip_datatype.sniff(uncompressed) is False
        assert vcf_datatype.sniff(uncompressed) is True
```

Template for a new type:

```python
from galaxy.datatypes.<module> import MyFormat
from .util import get_dataset, get_input_files

def test_myformat_sniff():
    myformat = MyFormat()
    with get_input_files("1.myformat", "1.<lookalike_that_must_not_match>") as (good, bad):
        assert myformat.sniff(good) is True
        assert myformat.sniff(bad) is False

def test_myformat_set_meta():
    with get_input_files("1.myformat") as input_files, get_dataset(input_files[0]) as dataset:
        MyFormat().set_meta(dataset)
        assert dataset.metadata.<element> == <expected>
```

Validation methods get their own assertions via
`galaxy.datatypes.data.validate(dataset)` (pattern:
`test/unit/data/datatypes/test_validation.py:42-64`).

## Pattern 2 — registry-level (registration, sniff order, extension mapping)

Use the shipped sample config as ground truth — it doubles as the de-facto
config validator, since every one of these calls fails if
`datatypes_conf.xml.sample` is malformed:

```python
from galaxy.datatypes import sniff
from galaxy.datatypes.registry import example_datatype_registry_for_sample  # registry.py:1061

def test_myformat_registration():
    registry = example_datatype_registry_for_sample()
    datatype = registry.get_datatype_by_extension("myformat")          # registry.py:649
    assert datatype is not None
    assert "myformat" in registry.upload_file_formats
    with get_input_files("1.myformat") as (fname,):
        assert sniff.guess_ext(fname, registry.sniff_order) == "myformat"  # sniff.py:302
```

`test/unit/data/datatypes/test_datatypes_registry.py` shows inheritance
(`matches_any`), compressed-dynamic types (`fastqsanger.gz`), and
`sniff_compressed_dynamic_datatypes_default=False` behavior (:5-116).
Filename→type inference (including `<infer_from>`) is exercised in
`test/unit/data/datatypes/test_sniff.py:103-112`.

## Pattern 3 — doctest in the class (cheapest, runs in CI)

```python
class MyFormat(Binary):
    """Describe the format.

    >>> from galaxy.datatypes.sniff import get_test_fname
    >>> fname = get_test_fname('1.myformat')
    >>> MyFormat().sniff(fname)
    True
    >>> fname = get_test_fname('1.vcf')
    >>> MyFormat().sniff(fname)
    False
    """
```

The negative case against a real, similar fixture is what makes this valuable —
copy the netcdf4 docstring style (`NetCDF4` in `lib/galaxy/datatypes/binary.py`).

## Metadata-required semantics without touching the conf

`test/unit/data/datatypes/test_check_required.py:21-42` instantiates
`GalaxyDataTestApp` (`lib/galaxy/model/unittest_utils/data_app.py:109`) and
injects a datatype straight into `app.datatypes_registry.datatypes_by_extension`
— the shortcut for testing `missing_meta`/`check_required` behavior.

## Fixture rules

- Name: `1.<ext>` (multiple: `2.<ext>`, `multi_<something>.<ext>`) in
  `lib/galaxy/datatypes/test/`. Keep small — it is uploaded by an integration
  test and copied by every `get_input_files` call.
- Including a *negative* fixture (similar format that must not sniff True) is
  standard practice in recent PRs (see pearson_fasta's three `sequence_comment_*`
  fixtures).
- Binary fixtures must be real files of the format (magic bytes matter);
  commit them under `lib/galaxy/datatypes/test/` only.

## Commands

```bash
cd "$GALAXY_ROOT"
# one test file + module doctests
.venv/bin/pytest test/unit/data/datatypes/test_<name>.py \
    --doctest-modules lib/galaxy/datatypes/<module>.py
# full unit lane (also validates the sample conf via registry tests)
./run_tests.sh -u
# static gates
tox -e lint && tox -e mypy
# a converter (planemo on PATH, inside Galaxy venv)
planemo lint lib/galaxy/datatypes/converters/my_to_other_converter.xml
planemo test --biocontainers lib/galaxy/datatypes/converters/my_to_other_converter.xml
```

Quick non-pytest smoke test (what the skill's validator script does internally):
load `example_datatype_registry_for_sample()`, then
`sniff.guess_ext(your_file, registry.sniff_order)` and
`registry.get_datatype_by_extension("<ext>")`.
