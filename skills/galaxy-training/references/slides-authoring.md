# GTN slides authoring (`slides.html`)

Verified against `galaxyproject/training-material@main`: the deck
`topics/contributing/tutorials/create-new-tutorial-slides/slides.html`
(it dogfoods everything below), `bin/schema-slides.yaml`,
`assets/css/slides.scss`, `_plugins/jekyll-topic-filter.rb`, Makefile.

## Policy first (slides are topic content!)

`slides.html` lives under `topics/`, so SKILL.md §0 applies to *every* slide
bullet and every `???` presenter note: the human writes the prose; you
scaffold, check, and explain syntax. A deck is not "presentation code" you
may fill in.

## Creating a deck

- One file: `topics/<topic>/tutorials/<id>/slides.html` — **Remark.js**
  despite the `.html` extension. No `slides.html` exists in
  `tutorial-template/`; start by copying a whole `slides.html` from any
  tutorial (whole-file copies are policy-OK) — or from the
  create-new-tutorial-slides deck itself, which is a working example.
- Association is automatic: `_plugins/jekyll-topic-filter.rb` merges an
  adjacent `slides.html` into the tutorial's "material" and the tutorial page
  gains a **Slides** button — no topic `metadata.yaml` registration needed.
- Lint/`make lint` validates the front matter against
  `bin/schema-slides.yaml`.

## Front matter

Required by the schema: `layout: tutorial_slides` (the enum also has
`introduction_slides` and a branded `tutorial_slides_ai4life`), `title`,
`logo` (enum: `GTN` or specific `assets/images/*.png`), `contributions`
(same roles as tutorials; usernames must exist in `CONTRIBUTORS.yaml`).
Customary extras (see the reference deck): `questions`, `objectives`,
`key_points`, `time_estimation` (may be empty), `subtopic`, `priority`,
`video`, `recordings`.

## Remark.js syntax (from the reference deck)

- Slide = `### Slide Title` … content … terminated by `---` on its own line;
  `#`/`##` work as section-break slides. Standard markdown inside (lists,
  links, tables incl. `:`-aligned columns, images).
- Incremental reveal: separate points with `--` on its own line.
- Presenter notes: `???` then text — presenter view only; press `p`.
  Player keys: `?` help, `Esc` closes help, `f` fullscreen, `c` clone window
  (notes on one screen, slides on the other).
- Layout classes (real source: `assets/css/slides.scss`):
  columns `.pull-left[…]`/`.pull-right[…]` (+ `-large`/`-small` variants,
  fractional `.left-column50[…]`/`.right-column70[…]` …), alignment
  `.left[…] .center[…] .right[…]`, images `.image-05…image-100[…]`,
  text size `.enlarge120/150/200[…]`, `.reduce50/70/90[…]`,
  `.footnote[…]` (ideal for references), `.red/.green/.blue/.orange[…]`,
  `.strike[…]`, `.packed`, `.table-100`.
- Images: repo-wide assets via `{{ site.baseurl }}/assets/images/…`;
  deck-specific figures in the tutorial's own `images/` referenced as
  `images/x.png` (URLs resolve relative to `slides.html`; the reference
  deck's `../../images/…` reaches the *topic*-level images dir).

## Video pipeline

`video: true` → GTN auto-renders the deck into a narrated video (AWS Polly
reads the `???` notes verbatim) for the Video Library. Consequence:
presenter notes must read as a script; `recordings:` front matter documents
human-recorded versions.

## Pedagogy (deck's own advice)

Slides precede the hands-on: motivation + concepts the tutorial assumes,
audience-relevant examples ("if you want to visualise SVs in cancer, …"),
images over text walls. Dry detail and external links belong in
`tutorial.md` (learner-paced), not the deck (presenter-paced).

## Checking

- `make check-slides` — awesome_bot link check over built `**/slides*.html`.
- `make lint` front-matter pass covers the slides schema.
- Doc drift: the reference deck links "other CSS classes" at
  `assets/css/slides.css#L67` — that file does not exist (it is
  `slides.scss`) and the link is malformed (`github.com/galaxyproject{{
  site.baseurl }}/…`); don't relay it to authors.
