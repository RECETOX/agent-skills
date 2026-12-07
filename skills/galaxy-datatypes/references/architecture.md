# Datatype Architecture Reference

References are `path:line` at release_25.1 / `ad8e40de4a` — see
`best-practices.md` header for the permalink prefix and drift warning.

## Inheritance structure

Pick the highest parent whose behavior you actually want to inherit. Trees show
the differentiator each level adds.

```
Data (lib/galaxy/datatypes/data.py:191)
│   is_binary = True (!) data.py:231 · file_ext "data" · dbkey metadata :218
│   composite_type/composite_files :233-235 · metaclass DataMeta :147
├── Text (data.py:1049)            is_binary=False :1054 · peek/blurb :1112
│   │                              data_lines metadata :1057 · split :1152
│   ├── Sequence (sequence.py:100)               seq_length/num_sequences meta
│   │   ├── Fasta (sequence.py:367)              sniff_prefix :391
│   │   ├── BaseFastq (sequence.py:722) → FastqSanger (:898) quality-scores meta
│   │   └── Genbank (sequence.py:1411)           the docs' worked example
│   ├── TabularData (tabular.py:84)   CHUNKABLE :91 · column metadata contract :94-119
│   │   ├── Tabular (tabular.py:407)  delimiter/column-type guessing set_meta :412
│   │   │   ├── Interval (interval.py:91)  @build_sniff_from_prefix :90
│   │   │   │   │   chromCol/startCol/endCol/strandCol meta · track_type · UCSC display app
│   │   │   │   ├── Bed (interval.py:450) · Gff3 (:1052) · Gtf (:1187) · Wiggle (:1274)
│   │   │   │   └── Vcf (interval.py:~1100) · VcfGz (:1109, old-style sniff :1122)
│   │   │   └── (region-like, alignment-like families hang here)
│   │   └── BaseCSV (tabular.py:1388)  csv-dialect sniffing :1409
│   │       ├── CSV (tabular.py:1496) → GeoCSV (:1508, sniff_prefix example)
│   │       └── TSV (tabular.py:1548)
│   ├── Html (text.py:49) · Json (text.py:87)   small format-specific overrides
│   └── Directory (data.py:1245) → ZarrDirectory (:1261)  directory-valued datasets
└── Binary (binary.py:114)         set_peek "Binary … file" :128 · mime octet-stream :137
    ├── magic-byte types: H5 (binary.py:1264), Bam/Cram, Mz5, … (sniff on
    │   file_prefix.magic_header / startswith_bytes)
    ├── Cel (binary.py:184)        is_binary="maybe" dual text/binary pattern
    └── CompressedArchive (binary.py:266)
        └── DynamicCompressedArchive (:371)     wraps uncompressed twin
            ├── GzDynamicCompressedArchive (:399)   compressed_format "gzip"
            └── Bz2DynamicCompressedArchive (:403)
                ↑ these two get mixed in dynamically by auto_compressed_types
                  (registry.py:363-421) — you rarely subclass them by hand
```

Module choice: put the class where its family lives — `sequence.py`,
`interval.py`, `tabular.py`, `text.py`, `binary.py`, `images.py`,
`proteomics.py`, `mothur.py`, … Only create a new module for a genuinely new
family. There is no `__init__.py` re-export layer to update
(`lib/galaxy/datatypes/__init__.py` is empty).

## `Registry` API (what an author consumes)

`lib/galaxy/datatypes/registry.py`:

| Member | Line | Notes |
|---|---|---|
| `Registry(config)` | 54 | maps: `datatypes_by_extension` :75, `sniff_order` :85, `upload_file_formats` :86, `mimetypes_by_extension` :77 |
| `load_datatypes(root_dir, config, override=True, ...)` | 114 | the parser; see best-practices §2 for every attribute it honors |
| `load_datatype_sniffers` | 530 | `<sniffers>` → front of `sniff_order` |
| `get_datatype_from_filename` | 593 | `<infer_from>` suffixes first, then extension parts |
| `get_datatype_by_extension` | 649 | main lookup |
| `change_datatype` | 653 | extension swap + `init_meta` |
| `load_datatype_converters` | 664 | converter XMLs → toolbox |
| `get_converter_by_target_type` | 889 | runtime conversion lookup |
| `to_xml_file` | 992 | serialize loaded registry (used by job-metadata round-trip test) |
| `set_default_values` | 763 | fallback registry when no conf loaded |
| `example_datatype_registry_for_sample()` | 1061 | **the** test fixture; loads the shipped sample conf |

Sniff pipeline (`lib/galaxy/datatypes/sniff.py`):

| Member | Line | Notes |
|---|---|---|
| `get_test_fname` | 62 | resolves `lib/galaxy/datatypes/test/` fixtures (used by doctests) |
| `get_headers` | 233 | delimiter-aware header reader for tabular sniffs |
| `guess_ext(fname, sniff_order)` | 302 | full detection entry point |
| `FilePrefix` | 586 | one lazy buffer: `.binary` :628, `.file_size` :646, `string_io()` :652, `line_iterator()` :664, `startswith_bytes()` :692 |
| `run_sniffers_raw` | 702 | dispatch: skips binary/text mismatches :721-728, prefers `sniff_prefix` :730-739, falls back to `sniff` :740-742 |
| `build_sniff_from_prefix` | 757 | class decorator synthesizing `sniff` from `sniff_prefix` |
| `disable_parent_class_sniffing` | 780 | opt a subclass out of the inherited sniffer |

## Dataset-side protocols

Datatype methods receive dataset objects typed by
`lib/galaxy/datatypes/protocols.py` (`DatasetProtocol` :79+,
`HasMetadata`, `HasExtraFilesAndMetadata` for composites). Code against these
attributes only (`get_file_name()`, `get_size()`, `.dataset.purged`,
`.metadata`, `.extra_files_path`) — that's what makes direct-instantiation
unit tests with mocks viable.

## Validation & API surface

- `validate()` result object: `DatatypeValidation` (`data.py:95-113`),
  module-level helper `validate()` (`data.py:116-121`), default returns
  `unvalidated()` (`data.py:1013-1014`). Surfaced via `/api/datatypes`
  validation endpoint (models in `lib/galaxy/datatypes/_schema.py:46+`).
- API representation of registered datatypes: `lib/galaxy/managers/datatypes.py`,
  `lib/galaxy/webapps/galaxy/api/datatypes.py` — populated automatically from
  registration; nothing to do there for a normal new datatype.
