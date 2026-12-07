# GTN authoring workflow: idea → merged PR

Verified against `galaxyproject/training-material@main` (6a6182f, 2026-11).
Sources: `topics/contributing/tutorials/{create-new-tutorial,github-contribution,
create-new-tutorial-technical,design,learning-principles}/tutorial.md`,
`CONTRIBUTING.md`, `AI-policy.md`, `CLAUDE.md`.

## Policy frame (again, because it gates every step)

Generative AI may NOT create GTN content (tutorials, news, events, learning
pathways, images, any user-facing content) nor communication about
contributions (PR/issue/comment/chat text). LLMs MAY answer questions,
analyze, distill, check, suggest, review. All published text must be the
contributor's own words. Maintainers may reject suspected violations and give
no support on AI-referenced material. Agent-specific rules (repo CLAUDE.md):
refuse prose generation in `topics/|news/|events/|learning-pathways/`; whole
template copies only; `assisted-by: {model}` commit trailer; PR template
(`.github/pull_request_template.md`) always respected; PR body always human.

## The nine canonical steps

1. **Topic.** Look the analysis up in the ToolShed, note its categories, match
   to a directory under `topics/`. No match → discuss a new topic on Matrix
   (`#Galaxy-Training-Network_Lobby:gitter.im`) or a GitHub issue; then the
   `create-new-topic` tutorial (topic dir needs `metadata.yaml`, `README.md`,
   `docker/Dockerfile`, editorial board).
2. **Galaxy workflow first.** Build the full analysis as a workflow on a real
   server. In the editor: Tag = topic name, Annotation = tutorial title
   (the `.ga` JSON keeps these; `bin/lint.rb` GTN:015 fails a missing
   annotation). Share it (unlisted is fine) to get the workflow ID.
3. **Toy dataset.** A small subset that still shows the biology — each tool
   should finish in ≤ 10–15 min in the hands-on. Subset from real data or
   synthesize. Publish on Zenodo inside the **Galaxy Training Network**
   community: type Dataset, Open Access, CC-BY 4.0. Files are immutable after
   publish (metadata stays editable). Record the DOI → `zenodo_link`.
4. **Skeleton.** PTDK (https://ptdk.apps.galaxyproject.eu/) takes a public
   workflow ID (usegalaxy.org/.eu/.org.au) and emits `tutorial.md` with one
   hands-on box per step, `workflows/`, and `data-library.yaml` when a Zenodo
   DOI is given. CLI alternative (verified working in planemo 0.75.47):
   `planemo training_init` / `training_generate_from_wf`.
   From scratch (non-Galaxy tutorials): copy `tutorial-template/`
   (`tutorial.md`, `tutorial.bib`, `images/`, `faqs/`, `workflows/`) into
   `topics/<topic>/tutorials/<id>/`. The tutorial folder name = the tutorial
   id used in URLs; lowercase, hyphens.
5. **Write the tutorial.** Human writes; follow
   `create-new-tutorial-content` (see markdown-conventions.md). Fill front
   matter (required keys in SKILL.md §3).
6. **Preview locally.** See tooling-ci.md; `make serve-quick` or
   `make docker-up`, page at `/training-material/`.
7. **Technical files.** `workflows/*.ga` + `workflows/index.md`
   (`layout: workflow-list`) + optional `<name>-test.yml`;
   `data-library.yaml` — don't hand-write: the `update-libraries.yaml` cron
   generates it from `zenodo_link` (or run
   `bundle exec ruby bin/update-data-library update <tutorial.md>`).
   Details: technical-artefacts.md.
8. **Optional extras.** slides.html, tours/, quiz/, news post after merge.
9. **GitHub flow.** Fork `galaxyproject/training-material` → clone →
   branch per tutorial ("1 branch = 1 feature, 1 PR = 1 branch") → commit
   (+ `assisted-by:` trailer for agent-made commits) → push → PR against
   upstream **main**. New author adds themselves to root `CONTRIBUTORS.yaml`
   (key = GitHub username, `name:` and `joined: YYYY-MM` mandatory).

## Review and merge

- Topic `metadata.yaml` lists the `editorial_board`; root `CODEOWNERS`
  auto-requests them for `topics/<topic>/` paths. Framework dirs
  (`bin/ _plugins/ _layouts/ _includes/ metadata/ assets/`) owned by
  @bebatut @shiltemann @hexylena.
- Merge by a training-team member after ≥1 approval; maintainers have final
  say. Labels: bug/improvement/feature/discussion/question,
  help-wanted/newcomer-friendly/work-in-progress/review-needed + topic labels.
- **Draft PRs are encouraged for WIP** and skip the expensive build CI.
- CI must be green (jobs + commands: tooling-ci.md). The PR body must contain
  the checklist line "I have read and complied with" (enforced by
  `pr-description-validator.yml`) plus honest AI-use disclosure per policy.

## Pedagogy rules that decide acceptance

From `design` + `learning-principles` + `create-new-tutorial-content`:

- Questions + SMART objectives **before** writing; key_points after.
  Observable Bloom verbs (never "understand/know/learn"); 2C/3C form
  ("Compute … multiple assemblies … to develop big-data skills").
- Back-and-forth rhythm: short theory burst → hands-on → discuss outputs →
  question/solution. **At least one question-with-solution after every
  hands-on box**, aimed at likely failure modes (forgotten nested params);
  solutions explain, distractors = real misconceptions.
- Formative assessment every 15–20 min; chunk to protect working memory
  (7±2 items, concept maps ~7 concepts); ≥2 concrete examples; dual coding
  (words + diagrams); elaboration "why/how" questions; spaced + interleaved
  practice.
- Cut content ruthlessly — the LOs decide, not completeness.
- Hands-on prose style: short imperative sentences; tool in **bold** with
  `{% icon %}` or `{% tool %}`; per-hands-on minutes in the box title
  (`... - {% icon time %} 10 min - Silent working`); details boxes for
  skippable depth; snippets so mixed-skill classes keep up.
- GTN trains abilities, not knowledge: learners *do*. Course design loop =
  Nicholls 5 phases; alignment via Messick's 3 questions; FAIR training
  material (garcia2020ten). Document instructor notes.

## Doc drift checklist (don't relay these to authors as current)

| Stale claim (in GTN docs) | Reality |
|---|---|
| PRs to `master` | default branch is `main` |
| "tests launched on Travis" | GitHub Actions `ci-main.yml` + `ci.yml` |
| `gtn-templates/` (repo CLAUDE.md) | directory is `tutorial-template/` |
| `topics/metagenomics` | merged into `topics/microbiome` |
| link `github-command-line-contribution/...` | renamed to `github-contribution/` |
| Reveal.js slides | Remark.js (`assets/js/remark-latest.min.js`) |
| slides deck's `assets/css/slides.css#L67` class list | file is `assets/css/slides.scss`; deck's link is also malformed |
| `planemo training_*` as the live tool | PTDK webserver is the live path |
| Gitter support | Matrix (+ gxy.io/gtn-slack) |
| TailorDev tourbuilder plugin | Galaxy `/tour_builder` UI; `planemo tour_skeleton` |
| content tutorial's `contributors:` front matter | deprecated; use `contributions:` |

## Playbook: converting existing human training material → GTN tutorial

(Verified on the AOPTK tutorial build, 2026-11-27.) When the author already
owns a training script/transcript, slides or a paper, the policy-compliant
division of labour is:

1. **Machine-extractable facts you may transcribe** (no authorship question):
   tool IDs + versions from the `.ga` (`steps[*].tool_id`) or from the author's
   tool-wrapper repo (macros `@TOOL_VERSION@+galaxy@VERSION_SUFFIX@`),
   parameter names/values from `steps[*].tool_state`, ToolShed URL form,
   publication metadata from the paper's title page, workflow annotation/tags.
2. **Scaffold**: copy `tutorial-template/` whole into `topics/<topic>/tutorials/<id>/`;
   name the workflow file after its content; set `.ga` `"annotation"` to the
   tutorial title (GTN:015) and `"tags": ["<topic>"]`.
3. **Structure, not prose**: section skeleton, agenda, CYOA wiring, table
   layouts, box scaffolding are structure; the *sentences* inside must be the
   human's. Quote/condense the author's own source text, wrap every such spot
   in nothing special (it is their text) but mark every place the source is
   silent with `<!-- TODO(author): ... -->` (labels, toy data choices,
   conclusions, figures).
4. **Pilot-run gap**: UI option labels cannot be trusted from XML `tests`
   sections (they bypass labels) - mark guessed labels `TODO(author)`; the
   author must run the tutorial on a real instance before PR anyway (GTN rule).
5. **Data gap**: Zenodo record + `data-library.yaml` + `input_histories` are
   inherently human steps (upload + DOI); leave `zenodo_link: ''` and TODO
   markers rather than inventing records.
6. **Validation loop**: `scripts/check_tutorial.py` +
   `python3 bin/check-broken-boxes.py` after every edit session - the box
   checker catches closer-depth errors that writing from memory gets wrong.

## Exemplars to point authors at

- `topics/microbiome/tutorials/dada-16S/` — full technical stack (workflow +
  tests + CYOA + upload boxes).
- `tutorial-template/` — the scaffold with self-documenting front matter.
- `topics/contributing/tutorials/create-new-tutorial-content/tutorial.md` —
  canonical syntax reference (it dogfoods its own syntax).
- Schemas: `bin/schema-{tutorial,slides,quiz,topic,faq,data-library}.yaml`
  (human-readable copies in `metadata/schema-*.yaml`).
