# Plan: `galaxy-training` skill

Skill that helps a **human author** develop Galaxy Training Network (GTN)
tutorials: scope → scaffold → author-support → technical artefacts →
validate → preview → PR. Built to live at `~/dev/agent-skills/galaxy-training`
(symlinked into `~/.claude/skills/`), following the `galaxy-datatypes` house
pattern (SKILL.md + `references/` + `scripts/`).

## Hard constraint: GTN GenAI policy (shapes the whole skill)

`AI-policy.md` + `CLAUDE.md` in the repo forbid AI-generated prose in
`topics/`, `news/`, `events/`, `learning-pathways/`, and forbid AI-written
PR/issue/chat communication — no exceptions. Allowed: answering questions,
analyzing, checking, suggesting, reviewing; copying **whole** template
files/folders (never editing them in place inside `topics/`); AI-assisted code
in `bin/`, `_plugins/` with disclosure. Commits made by AI must carry an
`assisted-by: {model}` trailer.

⇒ The skill is a **copilot, not a ghostwriter**:
- it scaffolds (template copy / `planemo training_init` / PTDK),
- it checks and reviews (front matter vs schema, structure, links, CI parity),
- it explains GTN conventions with exact syntax and citations to the tutorials,
- it refuses to write tutorial prose or PR bodies and points to `AI-policy.md`.

## Evidence base

- Local repo: `~/dev/training-material` — was an empty clone; fetched
  `galaxyproject/training-material@main` (depth 1, commit `6a6182f`) on branch
  `gtn-main`. Note: default branch is **main** though tutorials still say
  *master*; repo's CLAUDE.md references a nonexistent `gtn-templates/`
  (real scaffold is `tutorial-template/`).
- https://training.galaxyproject.org/.../create-new-tutorial/tutorial.html +
  contributing topic index (21 tutorials) — fetched.
- Slides: GTN ships **no PDFs**; slide decks are Reveal.js HTML in-repo
  (e.g. `topics/contributing/tutorials/github-contribution/slides.html`,
  `create-new-tutorial-slides/slides.html`, `introduction/slides.html`, each
  with a `slides-plain.html`). Read the in-repo HTML/markdown instead.

## Skill layout

```
galaxy-training/
├── SKILL.md                      # guardrails-first, then the author workflow
├── PLAN.md                       # this file
├── references/
│   ├── authoring-workflow.md     # idea → merged PR, topic choice, review flow, pedagogy rules
│   ├── markdown-conventions.md   # front-matter fields, Liquid components (exact syntax), section rules
│   ├── technical-artefacts.md    # .ga/GA2GA workflows, data-library.yaml, Zenodo, tours, quizzes, slides
│   └── tooling-ci.md             # Makefile targets, bin/ scripts, CI checks, local preview
└── scripts/
    └── check_tutorial.py         # offline validator for one tutorial folder:
                                  # front matter completeness vs template, required files/sections,
                                  # data-library.yaml sanity, common markdown-lint traps;
                                  # maps failures to the CI job that would flag them
```

## SKILL.md outline

1. Front matter: name `galaxy-training`, description with triggers (create/
   update/review a GTN tutorial, slides, tour, quiz, workflow/data prep, PR
   readiness).
2. **Policy box first** — allowed vs forbidden actions, `assisted-by:` trailer,
   PR body is always the human's.
3. Phased workflow (mirror GTN's own steps): choose topic → build workflow in
   Galaxy + toy dataset + Zenodo DOI → scaffold (template copy, or
   `planemo training_init` / PTDK from a workflow ID) → author support loop →
   local validation (`make` targets / scripts; CI parity) → `make serve`
   preview → human-written PR against **upstream main**, GTN checklist.
4. Exact syntax quick tables (front matter, hands-on box, question/answer,
   solution, callouts, figure/tool links) with pointers to references.
5. Known doc drift (main vs master, `gtn-templates/`, PTDK URL) + where to ask
   humans (Matrix/Slack).

## Steps

1. ✅ Load create-new-tutorial + contributing topic index from the web.
2. ✅ Locate repo (`~/dev/training-material`), restore empty clone via shallow fetch of upstream `main`.
3. ✅ Subagent A: mine contributing tutorials (content conventions, front matter, pedagogy, AI rules, doc drift).
   ✅ Subagent B: mine tooling (Makefile, bin/, CI workflows, schemas, lint configs, planemo usage).
   (2 of the allowed 3 subagents used.)
4. ✅ PLAN.md finalized with findings (this section).
5. ✅ SKILL.md + 4 references written, citing repo paths and tutorial URLs.
6. ✅ `check_tutorial.py` written and tested:
   - `tutorial-template/` → its single FAIL is an **upstream typo the script
     correctly caught** (`tutorial.md:149` unterminated `{% link … %}`; the
     template is outside CI's `find topics/` scope, so it ships broken);
   - `topics/microbiome/tutorials/dada-16S` → 0 fail / 0 warn, rc=0;
   - planted broken fixture (bad zenodo/api URL, unknown contributors,
     missing key_points, empty alt, testtoolshed URL, `# Introduction`,
     unbalanced Liquid, dangling `{% link %}`, misnamed `Data-library.yaml`,
     >pattern time_estimation) → 13 mapped FAILs, rc=1.
7. ✅ Symlinked into `~/.claude/skills/galaxy-training`; MEMORY.md pointer added.
8. ✅ Docs consistent; limitations documented (SKILL.md §5).

## Deviations from plan discovered while executing

- Slides engine is **Remark.js**, not Reveal.js; no PDFs exist — slide decks
  are markdown-in-`.html` files with `layout: tutorial_slides` front matter.
- `planemo training_*` commands exist and work in local planemo 0.75.47
  (`~/planemo` venv, verified); PTDK is nonetheless GTN's maintained path.
  `planemo tour_skeleton` (recommended by the tours tutorial) does NOT exist.
- No markdownlint/Vale exist in GTN — `bin/lint.rb` codes GTN:000–046 are the
  de-facto markdown rules (the web tutorial's "lint-markdown" is `bin/lint.rb`
  + reviewdog).
- The repo ships its own `CLAUDE.md`/`AGENTS.md` with hard agent rules
  (refuse prose generation, `assisted-by:` trailer, no AI-authored PR text) —
  this is now §0 of the skill and overrides any generic commit-attribution
  habits inside that repo.

## Success criteria

- Skill triggers on GTN tutorial requests; guardrails enforce the GTN AI policy.
- `check_tutorial.py` runs with only stdlib + PyYAML and gives actionable,
  CI-mapped errors.
- All commands in the skill verified against the local checkout before being written down.
