# Galaxy Datatype Best Practices

All `path:line` references are relative to the Galaxy root at release_25.1,
commit `ad8e40de4a42e80e4064716d5342ad0952f53ce2`. Resolve any of them on
GitHub via the permalink prefix
`https://github.com/galaxyproject/galaxy/blob/ad8e40de4a42e80e4064716d5342ad0952f53ce2/`
(e.g. `lib/galaxy/datatypes/registry.py:1061` → `.../lib/galaxy/datatypes/registry.py#L1061`)
or in your checkout at `$GALAXY_ROOT`. Line numbers drift — verify the symbol
before trusting the line.

Official guide: `doc/source/dev/data_types.md`
(https://docs.galaxyproject.org/en/master/dev/data_types.html). This document
supplements it with what the *code* actually requires, verified against 25.x.

## 1. Registration is declarative — there is no register hook

- Datatypes are mapped extension → instance by
  [`Registry`](../architecture.md#registry)
  (`lib/galaxy/datatypes/registry.py:54`). Registration happens only in
  `Registry.load_datatypes` (`lib/galaxy/datatypes/registry.py:114`), which
  parses a `datatypes_conf.xml`. There is no `register_datatype()` API.
- The app calls it per configured file at startup:
  `lib/galaxy/app.py:432-448` — `datatypes_config_file` accepts a **list**;
  with `override=True` later files win for extensions, while the **first**
  sniffer definition is kept (schema doc `lib/galaxy/config/schemas/config_schema.yml:772-779`).
  This list is the only supported "external datatype" mechanism today.
- The tracked canonical config is
  `lib/galaxy/config/sample/datatypes_conf.xml.sample` (root element
  `<datatypes>` line 2, `<registration ...>` line 3, `<sniffers>` lines
  1211-1519). `config/datatypes_conf.xml.sample` is a symlink to it; a live
  `config/datatypes_conf.xml` exists only per-instance and is **not** what a
  PR should change.
- Config errors only surface when a `Registry` loads the file:
  `ConfigurationError` for missing converters dir / bad `infer_from` suffix /
  unnamed composite file / unknown compression type
  (`lib/galaxy/datatypes/registry.py:166,292-294,311-313,375`), but *misspelled
  elements are silently ignored* — see §9.

## 2. `<datatype>` element reference

Parsed at `lib/galaxy/datatypes/registry.py:172-421`.

| Attribute / child | Meaning | Reference |
|---|---|---|
| `extension` | lowercased automatically; keep to `[a-z0-9_.-]` | `registry.py:180,1020-1034` |
| `type` | `module.path:ClassName`, resolved with plain `__import__` — the module must be importable | `registry.py:181,215-228` |
| `type_extension` | reuse the class already registered for another extension | `registry.py:182,234-243` |
| `subclass="true"` | dynamic empty subclass; carries its own `edam_format`/`edam_data`; excluded from sniff order | `registry.py:250-262,459` |
| `mimetype` | default from `datatype.get_mime()` if absent | `registry.py:190,275-278` |
| `display_in_upload` | appears in the upload "File Format" list (`upload_file_formats`) | `registry.py:191,281-282` |
| `auto_compressed_types="gz,bz2"` | auto-creates `ext.gz`/`ext.bz2` types by mixing in `Gz/Bz2DynamicCompressedArchive` + both-direction converters | `registry.py:363-421`; example `datatypes_conf.xml.sample:167` (fasta) |
| `sniff_compressed_types` | whether compressed variants are sniffed | `registry.py:184-189` |
| `edam_format` / `edam_data` | EDAM ontology terms — honored **only** with `subclass="true"` | `registry.py:195-202` |
| `description`, `description_url` | shown in upload UI | e.g. `datatypes_conf.xml.sample:42` (bam) |
| `<infer_from suffix="fa"/>` | bare `.fa` filenames infer this type (tried before direct extension match) | `registry.py:287-296,593-612`; example `datatypes_conf.xml.sample:33-37` |
| `<converter file target_datatype depends_on/>` | attach a converter tool | `registry.py:297-307`; example `datatypes_conf.xml.sample:75` (bed→gff) |
| `<composite_file name optional mimetype/>` | declare components (alternative to `add_composite_file` in code) | `registry.py:308-319` |
| `<visualization plugin/>` | vis plugin target | `registry.py:320-336` |
| `<display file inherit/>` | legacy display app container | `registry.py:338-340` |
| `<upload_warning>` | warning shown at upload | `datatypes_conf.xml.sample:56` (bam) |

## 3. Class-attribute best practices

Base class `Data`: `lib/galaxy/datatypes/data.py:191`. Set:

- `file_ext` — must match the registered `extension` (`data.py:209`).
- `edam_format` / `edam_data` — real EDAM ontology IDs
  (`data.py:207-208`; per-family defaults on `Text` `format_2330` `data.py:1050`,
  `Binary` `format_2333` `binary.py:117`). Look them up at
  https://edamontology.org — **never invent an ID**; scripts/edam_mapping.py
  consumes these mappings.
- `is_binary` — **default `True`** (`data.py:231`); `Text` sets `False`
  (`data.py:1054`); use `"maybe"` for dual text/binary formats (e.g. `Cel`,
  `binary.py:184`). The sniffer dispatch skips candidates whose binary-ness
  doesn't match the sample (`sniff.py:721-728`) — a text type left binary is
  invisible to `guess_ext`.
- `track_type` for Trackster-viewable types (`data.py:247`; `interval.py:98`).
- `data_sources` when an index data source applies, e.g.
  `{"data": "tabix", "index": "bigwig"}` (`data.py:250`).
- `display_behavior` `"inline"|"download"` derived from `is_binary`
  (`data.py:244,270-285`).
- `allow_datatype_change` / `is_datatype_change_allowed()` — set `False` for
  composites whose component names depend on upload-time metadata
  (`data.py:238,260-268`).

## 4. Method-override reference

| Method | Base | Override when |
|---|---|---|
| `sniff_prefix(file_prefix)` | — (add with decorator) | you want auto-detection; preferred over `sniff` |
| `sniff(filename)` | `data.py` (absent → not sniffable) | only when prefix sniffing is impossible (e.g. compressed containers needing full decompression: `VcfGz` `interval.py:1122`, BGZF probes `binary.py:704`) |
| `set_meta(dataset, **kwd)` | `data.py:304` | computing the metadata elements you declared |
| `set_peek(dataset, is_multi_byte)` | `data.py:349` / `Text:1112` / `Binary:128` | custom blurb; **must handle `dataset.dataset.purged`** |
| `init_meta(dataset, copy_from)` | `data.py:294` | rarely; metadata inheritance |
| `get_mime()` | `data.py:731` | non-default MIME (text/plain, octet-stream are inherited) |
| `validate(filename)` | `data.py:1013` (returns `unvalidated`) | you can cheaply assert content validity; result type `DatatypeValidation` `data.py:95-121`, surfaced to the API |
| `generate_primary_file(dataset)` | `data.py:967` (raises) | required for `composite_type="auto_primary_file"` |
| `dataset_content_needs_grooming` / `groom_dataset_content` | `data.py:287-292` | post-job fixups (e.g. BAM indexing) |

Metadata: declare bare `MetadataElement(name=..., desc=..., default=...)`
statements in the class body — the `DataMeta` metaclass collects them
(`data.py:147-157`; spec class `lib/galaxy/model/metadata.py:378`). Options
that matter: `default`, `no_value`, `visible`, `optional`, `set_in_upload`
(the latter makes it user-settable at upload and is required for composite
filename substitution, §7). Every dataset already gets `dbkey`
(`data.py:218-226`).

## 5. Sniffing rules (the production-killer section)

Order of detection: extension inference from filename
(`Registry.get_datatype_from_filename` `registry.py:593`, `<infer_from>` first),
then content sniffing via `sniff.guess_ext(fname, registry.sniff_order)`
(`lib/galaxy/datatypes/sniff.py:302`), which iterates `sniff_order` and calls
`sniff_prefix` when available, else `sniff` (`sniff.py:702-746`).

- **`sniff_order` is `<sniffers>` order in the conf**, then remaining
  sniffable non-subclass types appended (`registry.py:451-464`). Most rigidly
  defined formats first — a loose sniffer placed early *steals* detections
  from everything after it. Upstream bug class: issue #13958 ("phylip and XYZ
  datatypes sniffer too wide").
- **New style**: decorate with `@build_sniff_from_prefix`
  (`sniff.py:757`) and implement `sniff_prefix(self, file_prefix: FilePrefix)`.
  `FilePrefix` (`sniff.py:586-693`) lazily reads one header buffer and gives
  you `binary`, `file_size`, `string_io()`, `line_iterator()`,
  `startswith_bytes()`, `magic_header` — use it instead of opening the file.
  Examples: `Interval` (`interval.py:90`), `GeoCSV` (`tabular.py:1508`),
  `Fasta.sniff_prefix` (`sequence.py:391`), `Nexus` (`data.py:1411`).
- **Never read the whole file in `sniff`** and never buffer unboundedly in
  `sniff`/`set_meta`/`set_peek` (production checklist,
  `doc/source/dev/data_types.md:20-42`). `sniff` runs on every 'auto' upload.
- To opt a subclass out of an inherited sniffer: `@disable_parent_class_sniffing`
  (`sniff.py:780`); to deliberately refuse sniffing (format too generic, like
  `Newick`): make `sniff` return `False` (`data.py:1405-1407`).
- Register the sniffer: `<sniffer type="module:Class"/>` in
  `<sniffers>` (`datatypes_conf.xml.sample:1211-1519`; loader
  `registry.py:530-591`). A snifffable datatype *without* an explicit entry is
  still appended to the **tail** of `sniff_order` (`registry.py:451-462`), so
  it "works" in isolation but has no priority protection — it loses to any
  earlier sniffer that matches (§9.2).
- Compressed types: `auto_compressed_types` gives gz/bz2 detection for free
  (`registry.py:363-421`); compressed sniffers may be skipped entirely
  depending on `sniff_compressed_dynamic_datatypes_default`
  (`sniff.py:731-736`, test `test_datatypes_registry.py:86-99`).

## 6. Metadata, peek, blurb

- `set_meta` runs in the job's metadata job — assume the file may be large;
  stream, don't slurp (`Text.count_data_lines` `data.py:1091` pattern;
  `Tabular.set_meta` column guessing `tabular.py:412`).
- `set_peek` sets `dataset.blurb` (one-line summary) + `dataset.peek`
  (preview). Always branch on `dataset.dataset.purged` — both `Text`
  (`data.py:1112`) and every binary type do this.
- `missing_meta`/`check_required` semantics: metadata marked required blocks
  the dataset as `failed_metadata` (`data.py:307-332`; test
  `test/unit/data/datatypes/test_check_required.py`).
- **Production rule**: metadata must serve *tools that consume the format*,
  not pretty UI. Each new `MetadataElement` needs a justification in the PR
  (`data_types.md:20-42`).

## 7. Composite datatypes (multi-file datasets)

No `CompositeDatatype` base class exists anymore. A datatype *is* composite by
setting `composite_type` (`data.py:233-235`):

- `"basic"` — primary file written by tools/uploaded; components declared via
  `add_composite_file(name, ...)` in `__init__` (`data.py:931`) or
  `<composite_file>` XML (`registry.py:308-319`).
- `"auto_primary_file"` — Galaxy generates the primary file via your
  `generate_primary_file(dataset)` (`data.py:967`; base raises). Exemplar:
  `AnvioComposite` (`lib/galaxy/datatypes/anvio.py:21-84`,
  `composite_type` line 28, `generate_primary_file` line 30) and its binary
  component user `AnvioDB` (`anvio.py:86-110`).
- Component names can substitute a metadata value:
  `add_composite_file('%s.ped', substitute_name_with_metadata='base_name', ...)
  ` with a `set_in_upload=True` `MetadataElement` (`data_types.md:487-518`,
  `get_composite_files` applies it `data.py:952-965`). Changing datatype then
  loses the value → set `allow_datatype_change = False` (`data.py:238`).
- Tool command lines reach components through
  `$input1.extra_files_path` (`data_types.md:443-455,483`).
- Tests: composites exercise the upload path — unit-test with a
  `HasExtraFilesAndMetadata`-shaped mock or rely on the integration upload test
  (`test/integration/test_datatype_upload.py`); a MockDataset with only
  `file_name` is not enough.

## 8. Converters (different thing from datatypes)

- A converter is a small Galaxy **tool** (`*.xml`, often + `*.py`) under
  `lib/galaxy/datatypes/converters/`, registered from the *source* datatype:
  `<converter file="bed_to_gff_converter.xml" target_datatype="gff"/>`
  (`datatypes_conf.xml.sample:75`; parse `registry.py:297-307`).
- Loaded as tools at app startup (`Registry.load_datatype_converters`
  `registry.py:664-686`, called from `lib/galaxy/app.py:779-782`); runtime
  conversion goes through `Data.convert_dataset` (`data.py:843-894`).
- Anatomy from a merged PR (pearson_fasta #24967): converter `*.py` +
  `*.xml` pair with a `<tests>` section, a `test-data/` sample, and registration
  in `.github/workflows/converter_tests.yaml` (CI runs `planemo lint` +
  `planemo test` over every converter XML, workflow lines 52-68).
- `auto_compressed_types` synthesizes `<ext>_to_<ext>` uncompressed⇄compressed
  converters implicitly (`registry.py:407-417`) — don't hand-write those.

## 9. Failure modes that are silent (always run the validator)

1. **Typo'd conf elements** — `load_datatype_sniffers` iterates only
   `findall("sniffer")` (`registry.py:544`), so a misspelled element
   (`<snipper>`, real bug at `datatypes_conf.xml.sample:1425`) is skipped with
   no warning. The datatype still registers and its sniffer still *runs* — but
   only from the auto-appended tail of `sniff_order`, at whatever priority
   remains after every explicitly listed sniffer. Detection looks fine until a
   loose format matches first.
2. **Sniffer ordered too loose/early** — other formats stop detecting; a
   datatype's own `<sniffer>` line missing/typo'd puts *it* at the tail and it
   loses files instead. Both directions: verify with `guess_ext`-based tests
   (`test_datatypes_registry.py:86-99`), not just "my file uploads right".
3. **`edam_format` on a non-subclass entry** — logged and skipped
   (`registry.py:195-202`).
4. **Class importable but conf `type` string wrong** — raises at startup
   (`registry.py` import walk `:224-228`), *not* at lint time.
5. **`is_binary` left True on a text type** — sniff skipped (§3).

`scripts/validate_datatype.py` reproduces the Registry load + sniff pipeline
without starting Galaxy and surfaces 1-5 deterministically.

## 10. Deprecations and dead APIs

- Tool Shed datatype repositories: install is a no-op with a warning
  (`lib/galaxy/tool_shed/galaxy_install/install_manager.py:230`); the doc
  section `data_types.md:522-526` says explicitly not to use them.
- Gone from modern Galaxy (do not code against them; they survive only in old
  tutorials): `DatatypeRegistry`, `register_datatype`, `guess_format`,
  `CompositeDatatype`/`CompositeDatatypeWithText`, `registry_uploadable`,
  `importable`/`get_importable_filenames`/`from_workbook`, `display_container`,
  `Binary.register_sniffable_binary_format` (now no-op, `binary.py:120-126`),
  modules `structure.py`, `expressions.py`, `ids.py`.
- Shim modules that linger *for* old external code: `lib/galaxy/datatypes/metadata.py`
  (re-export shim, see its docstring) and `lib/galaxy/datatypes/checkers.py`
  (proxy to `galaxy.util.checkers`). New code imports the real locations
  (`galaxy.model.metadata`, `galaxy.util.checkers`).

## 11. PR anatomy (from merged upstream PRs)

Minimal binary type — netcdf4, PR #23575: `NetCDF4(H5)` class with doctest
(`lib/galaxy/datatypes/binary.py`, class near `H5` at :1264), conf registration +
`<sniffer>` lines, one fixture `lib/galaxy/datatypes/test/test_tas.nc`.

Text/tabular type with converter — pearson_fasta, PR #24967: class in
`sequence.py`, sniff tweak in `sniff.py`, converter `.py`+`.xml`, workflow
registration, `test-data/` samples, unit test `test/unit/data/datatypes/test_sequence.py`,
MANIFEST tweak for the package build.

Multiple formats + validation — mzSpecLib, PR #22888: `proteomics.py`, two
fixtures, `test/unit/data/datatypes/test_mzspeclib.py`.

Common denominator: **class + conf (registration *and* sniffer) + fixture in
`lib/galaxy/datatypes/test/` + unit test**; converter PRs add the XML/py pair
and CI wiring. PRs that skip fixture+test get asked for them.

## 12. Reproducibility notes for this document

Verified 2026-11-26 against `galaxyproject/galaxy` release_25.1
(`ad8e40de4a`). `dev` already contains newer datatypes (NetCDF4, pearson_fasta,
mzlite, TensorBoardEvents, warc.gz) — when the checkout moves, re-run
`scripts/validate_datatype.py --sample` and re-grep symbols before editing
cited line numbers.
