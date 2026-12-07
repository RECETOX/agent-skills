---
name: galaxy-training
description: Plan, scaffold, check, and review Galaxy Training Network (GTN) tutorial materials in galaxyproject/training-material. Use when creating or updating a GTN tutorial/slides/tour/quiz, preparing its workflow + Zenodo data, validating a tutorial against GTN front-matter/CI rules, previewing the GTN site locally, or preparing a tutorial PR. Enforces the GTN GenAI policy - the skill checks and scaffolds, the human writes all prose. Requires a local training-material checkout (default ~/dev/training-material).
---

# Galaxy Training (GTN) Authoring

Assist a **human author** end-to-end on GTN tutorials. Verified against
`galaxyproject/training-material@main` (commit `6a6182f`, Nov 2026); re-check
the repo in front of you - the contributing docs themselves contain drift
(see "Doc drift" below).

## 0. GTN GenAI policy - read first, it shapes everything

The GTN repo ships `AI-policy.md` + `CLAUDE.md`/`AGENTS.md`. They are binding:

- **NEVER generate or edit prose** in `topics/`, `news/`, `events/`,
  `learning-pathways/`. Refuse such requests and point to `AI-policy.md`.
  You MAY copy **whole** template files/folders into `topics/` - never edit
  them there. Copy-editing the author's text is strongly discouraged; the GTN
  editorial board does that.
- **NEVER write PR/issue/comment text** for the author - no exceptions.
  Remind them: GTN requires the human's own words + AI-use disclosure.
- You MAY: answer questions, analyze, distill, check, suggest, review,
  run linters/validators, explain exact GTN syntax, scaffold, fix code in
  `bin/`/`_plugins/` (with disclosure).
- Every commit you make in this repo ends with the trailer `assisted-by: {model}`
  and respects `.github/pull_request_template.md`.

## 1. Prerequisites

- `GTN_ROOT` - local checkout of `galaxyproject/training-material`
  (default `~/dev/training-material`; **default branch is `main`**, many docs
  still say `master`).
- Repo's own validators are authoritative:
  `bundle exec ruby bin/lint.rb -p <tutorial.md>` (needs `bundle install`;
  gems `bibtex kramdown citeproc-ruby` + `_plugins/util`),
  `python3 bin/check-broken-boxes.py <tutorial.md>` (stdlib-only),
  `make lint` (front-matter + contributors validation).
- This skill's offline fallback: `scripts/check_tutorial.py <tutorial-dir>`
  (python3 + PyYAML; delegates to the repo tools when they can run).
- Planemo on this machine: venv at `~/planemo` → `~/planemo/bin/planemo`
  (v0.75.47; has `test`, `training_init`, `training_generate_from_wf`,
  `training_fill_data_library`; has NO `tour_skeleton`). Elsewhere: `pipx install planemo`.
- Preview/full-lint needs Ruby deps: `gem install bundler --user-install`
  then `bundle install` in `$GTN_ROOT` (jekyll stack), or just `make docker-up`.

## 2. Workflow phases

For a new tutorial the GTN sequence is (details in
`references/authoring-workflow.md`):

1. **Scope** - map the analysis's ToolShed categories to an existing topic
   (`ls "$GTN_ROOT/topics"`); new topic = separate `create-new-topic` flow.
   Have the author state SMART 2C/3C objectives and questions **before**
   writing (pedagogy rules in the reference).
2. **Workflow + data** - author builds a Galaxy workflow (Tag = topic name,
   Annotation = tutorial title - CI checks it in the `.ga`, GTN:015), prepares
   a toy dataset (tool runtimes ≤ 10-15 min), uploads it to the GTN Zenodo
   community (Open Access, CC-BY 4.0), records the DOI.
3. **Scaffold** - either:
   - copy the whole `tutorial-template/` folder to
     `topics/<topic>/tutorials/<id>/` (allowed by policy - copy only, don't fill in prose), or
   - **PTDK** https://ptdk.apps.galaxyproject.eu/ generates `tutorial.md` +
     hands-on boxes + `data-library.yaml` from a published workflow ID —
     GTN's live recommendation. CLI equivalent works too:
     `~/planemo/bin/planemo training_init` / `training_generate_from_wf`
     (verified present in planemo 0.75.47, though the contributing docs
     still describe them as *the* way - PTDK is the maintained path).
4. **Author (human) + check loop (you)** - author writes prose; you run
   `scripts/check_tutorial.py` after each session and report violations
   mapped to CI jobs, plus review against `references/markdown-conventions.md`
   (as review suggestions for the author to apply themselves - don't edit
   prose in `topics/`).
5. **Optional artefacts** - slides (Remark.js - see
   `references/slides-authoring.md`; its prose is topic content under §0!),
   tours, quiz, bib citations: formats in `references/technical-artefacts.md`.
6. **Validate + preview** -
   ```bash
   python3 scripts/check_tutorial.py "$GTN_ROOT/topics/<t>/tutorials/<id>"
   cd "$GTN_ROOT" && make lint                              # needs bundle
   bundle exec ruby bin/lint.rb -p topics/<t>/tutorials/<id>/tutorial.md -a
   make docker-up          # or: make create-env && make serve-quick
   # preview at http://localhost:4000/training-material/
   ```
7. **PR** - author forks, one branch per tutorial, PR to upstream `main`.
   **Author writes the PR body** (CI requires the literal "I have read and
   complied with" checklist + AI-use disclosure). Commits made on their
   behalf get `assisted-by: {model}`. New contributors add themselves to
   root `CONTRIBUTORS.yaml` (`name`, `joined: YYYY-MM`). Topic
   `editorial_board` reviews via CODEOWNERS; draft PRs skip heavy CI.

## 3. Non-negotiable format rules (full list: references)

- Front matter **required** keys (`bin/schema-tutorial.yaml`): `layout:
  tutorial_hands_on`, `title`, `questions`, `objectives`, `key_points`,
  `time_estimation` (`10M`, `1H30M`), `contributions` (use `contributions:`,
  NOT the deprecated `contributors:`); every username must exist in
  `CONTRIBUTORS.yaml` (funding → `ORGANISATIONS`/`GRANTS` only).
  `zenodo_link` (if set) must be `https://zenodo.org/records/<id>` or
  `https://doi.org/10.5281/zenodo.<id>` - never `/api/`.
- Boxes follow the exact pattern (note: the closing marker of a TOP-LEVEL box
  is at **column 0**, outside the blockquote; only nested boxes' closers keep
  one `>`):
  ```markdown
  > <hands-on-title>Task description</hands-on-title>
  >
  > 1. Go to **{% icon tool %} My Tool**
  >    - *"Parameter"*: `value`
  >
  {: .hands_on}
  ```
  Run `check-broken-boxes.py` after every editing session - it flags
  "opened on L, not closed on L" exactly when a closer sits at the wrong depth.
- Front-matter list items containing `": "` are parsed as YAML maps, not
  strings (e.g. `- Search first: reuse IDs`) -> schema validation fails;
  quote such items.
- Question/solution, tip, warning, details, agenda - exact syntax in
  `references/markdown-conventions.md`.
- No `# Introduction` heading (GTN:046); no empty image alt text (GTN:011);
  no `testtoolshed` URLs (GTN:009); filenames without spaces/`?`;
  `test-data/` files ≤ 10 MB; workflow file must carry the tutorial-title
  annotation; `data-library.yaml` named exactly that (or better: don't write
  it by hand - set `zenodo_link`, the GTN cron generates it).
- Internal links: `[text]({% link topics/<t>/tutorials/<id>/tutorial.md %})`,
  anchors outside the tag.

## 4. Doc drift to not repeat to authors

- Default branch `main` (docs say `master`); Travis CI is dead (GitHub
  Actions: `ci-main.yml` linting, `ci.yml` build); `gtn-templates/` in the
  repo's CLAUDE.md doesn't exist (it's `tutorial-template/`); the template's
  own `tutorial.md:149` has an unterminated `{% link … %}` typo (not CI-covered -
  `tutorial-template/` lives outside `topics/`);
  `topics/metagenomics` → `microbiome`; `github-command-line-contribution`
  links are stale; slides engine is **Remark.js**; there is no markdownlint/
  Vale/spellcheck - `bin/lint.rb` codes GTN:000-046 are the de-facto rules;
  community moved from Gitter to Matrix (also Slack via gxy.io/gtn-slack).

## 5. References & scripts

- `references/authoring-workflow.md` - phases, pedagogy, review/CI process, PR.
- `references/markdown-conventions.md` - every GTN component with exact syntax.
- `references/technical-artefacts.md` - workflows/tests, data-library, tours,
  quizzes, slides, citations.
- `references/slides-authoring.md` - GTN slides deck: policy fit, front
  matter, Remark.js syntax, CSS classes, video pipeline, checking.
- `references/tooling-ci.md` - every Makefile target, `bin/` script, CI job,
  env setup, local preview routes.
- `scripts/check_tutorial.py` - offline folder/tutorial check + delegation to
  repo validators; CI-mapped output. Run it before declaring anything ready.

Limitations: `check_tutorial.py` mirrors a subset of CI (front matter, folder
hygiene, link/image/citation sanity); full fidelity needs `make build` +
`make check` (htmlproofer) or a PR's CI run. GTN policy prohibits AI
support for AI-referenced content questions - route those to humans on Matrix.
