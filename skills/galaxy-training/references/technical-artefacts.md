# GTN technical artefacts

What can live in a tutorial folder and what CI expects of each.

## Folder shape

```
topics/<topic>/tutorials/<id>/
├── tutorial.md            # required
├── tutorial.bib           # if {% cite %} used
├── slides.html            # optional deck (Remark.js, despite .html name)
├── data-library.yaml      # usually NOT hand-written (cron generates it)
├── images/                # figures referenced by tutorial.md
├── workflows/
│   ├── index.md           # exactly: --- \n layout: workflow-list \n ---
│   ├── <name>.ga
│   ├── <name>-test.yml    # planemo tests (optional but valued)
│   └── test-data/         # ≤ 10 MB per file (bin/check-file-sizes.sh)
├── tours/*.yaml           # optional interactive tours
├── quiz/*.yaml            # optional quizzes
└── faqs/*.md              # tutorial-level FAQs, auto-listed
```

Filename rules: no spaces, no `?`, no symlinks; `data-library.yaml` named
exactly (GTN:012/013/014/023).

## Galaxy workflows (`.ga`)

- Still classic `"a_galaxy_workflow": true`, format-version 0.1 JSON (no
  GA2GA/`.gt` in this repo: 371 `.ga`, 0 `.gt`). Store under `workflows/`.
- The `.ga` must carry the tutorial title in `"annotation"` (GTN:015) and the
  topic as a tag; `"creator"` needs a name (GTN:025); must be valid JSON
  (GTN:019).
- `workflows/index.md` = `layout: workflow-list` page (lists the `.ga` files).
- If the tutorial has no workflow, `bin/validate-has-workflow.sh` warns —
  exempted only for dev/admin/contributing/galaxy-interface/instructors.

### Workflow tests (valued, not mandatory)

`<name>-test.yml` beside `<name>.ga` (shared prefix wins matching):

```yaml
- doc: "Test with toy inputs"
  job:
    <step-label>:
      class: File            # or Collection
      path: test-data/reads.fastq.gz   # or location: https://…
      filetype: fastqsanger
  outputs:
    <output-label>:
      asserts:
        has_text:
          text: "expected"
```

Requires the `.ga` to expose named inputs (`label`/`name`/`inputs[0].name`
kept in sync) and `workflow_outputs` with labels. Run:

```bash
planemo test --galaxy_url "$GALAXY_URL" --galaxy_user_key "$GALAXY_USER_KEY" \
  --no_shed_install --engine external_galaxy workflows/<name>.ga
```

Skip reason: comment `GTN_RUN_SKIP_REASON:` in the test file.
`bin/workflow-test.rb` (manual, needs a usegalaxy.eu key) is not wired
into PR CI. Tool install for a local server:
`bin/install_tutorial_requirements.sh <tutorial> <galaxy_url> <admin_key>`
(workflow-to-tools + shed-tools, needs ephemeris).

## Input data: Zenodo + data libraries

- Author uploads toy data to the **GTN Zenodo community** (Dataset, Open
  Access, CC-BY 4.0); `zenodo_link` front matter points at the DOI/record.
- `data-library.yaml` is auto-generated from `zenodo_link` by the weekly
  `update-libraries.yaml` cron; manual refresh:
  `bundle exec ruby bin/update-data-library update <tutorial.md>`.
  Shape: `destination: {type: library, name: GTN - Material, …}` + nested
  `items:` topic → tutorial → DOI folder → per-file
  `{url: https://zenodo.org/record/<id>/files/<f>, src: url, ext: <ext>}`
  (schema `bin/schema-data-library.yaml`). On servers it appears as shared
  library GTN - Material → <Topic> → <Tutorial>; learners import via
  `{% snippet faqs/galaxy/datasets_import_from_data_library.md %}`.
- Local copy for testing: `bin/data_libarary_download.sh` (typo is upstream).
- Large files: `location:` URL links, never committed test-data > 10 MB.
- Optional `data-manager.yaml` for bundled reference data
  (`data_managers: - id: <toolshed url>, params: {…}, items: […],
  data_table_reload: [all_fasta, __dbkeys__]`).

## Slides (`slides.html`)

Full authoring guide: **`slides-authoring.md`**. Summary: Remark.js deck;
required front matter `layout: tutorial_slides`, `title`, `logo: GTN`,
`contributions` (schema `bin/schema-slides.yaml`); slides split by `---`,
incremental `--`, presenter notes after `???`, layout classes from
`assets/css/slides.scss` (`.pull-left[…]`, `.image-50[…]`, `.footnote[…]`);
adjacent file auto-links as the tutorial's Slides tab; `video: true` →
auto-narrated Video Library entry; check with `make check-slides`.

## Tours (`tours/*.yaml`)

Bootstrap-Tour format: `id, name, description, title_default`, `steps:` with
`title, content` (`<br>` breaks), `element` (jQuery selector), `position`,
`placement`, `preclick/postclick`, `textinsert`, `backdrop`. Author via
Galaxy's `/tour_builder` UI (the tours tutorial's TailorDev tourbuilder
plugin is dead, and `planemo tour_skeleton` no longer exists in planemo
0.75.47 - verified). Deployed under Galaxy `config/plugins/tours`.

## Quizzes (`quiz/*.yaml`)

Front matter `title`, `contributors`; `questions:` each `{title, answers: […],
correct: <member(s) of answers>, timeout: <int, required>,
type: choose-1|choose-many|free-text|poll, image: /training-material/…,
live: true (polls)}`. Embed inline:
`{% include _includes/quiz.html id="a.yaml" %}` (default placement: bottom).
Schema: `bin/schema-quiz.yaml`; player lives in repo `quiz/`.

## Citations file

`tutorial.bib` beside `tutorial.md`; every `{% cite KEY %}` must resolve or
the linter complains; bibliography auto-rendered. New contributors' papers:
doi2bib.org exports BibTeX.
