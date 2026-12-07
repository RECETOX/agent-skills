# GTN tooling, validation, and CI

Everything an author can run, and everything CI will run, from
`Makefile`, `bin/`, `.github/workflows/` (verified at 6a6182f).

## Environment setup

```bash
cd "$GTN_ROOT"
make create-env            # conda env `galaxy_training_material` from environment.yml
                           # (Linux; environment-osx.yml on macOS; make install-conda if needed)
gem install bundler --user-install && bundle install   # ruby gems (jekyll stack);
                           # enables bin/lint.rb, make lint, make serve
# planemo here: ~/planemo/bin/planemo (venv, v0.75.47, training_* present);
# env file pins planemo>=0.55.0; on other machines: pipx install planemo
```

## Fast local validation (no full site build)

| Command | What | Needs |
|---|---|---|
| `python3 bin/check-broken-boxes.py topics/…/tutorial.md` | box/well nesting (CI-fatal) | python3 only |
| `bundle exec ruby bin/lint.rb -p <file>` | full GTN linter, codes GTN:000–046; `-a` auto-fix, `-l GTN:015,…` filter, `-f rdjson` | bundler gems (bibtex, kramdown, citeproc) |
| `make lint` | = `check-frontmatter` + `check-contributors` (kwalify vs `bin/schema-*.yaml`) | bundler |
| `python3 bin/lint-diffs.py <md> [--fix]` | admin-course diff block indentation | python3 |
| `bundle exec ruby bin/validate-contributors.rb` | CONTRIBUTORS.yaml sanity | bundler |
| `python3 …/agent-skills/galaxy-training/scripts/check_tutorial.py <dir>` | offline subset, delegates to the above when possible | python3 (+PyYAML) |

Not markdownlint/Vale — GTN has neither. The linter codes that bite authors:
005/006 unmatched Liquid braces; 008/009 ToolShed URL form / testtoolshed;
011 empty alt text; 012/014 `?`/space in filenames; 013 symlink;
015 workflow annotation; 019 bad workflow JSON; 023 data-library.yaml name;
025 creator name; 029/040 zenodo `/api/` links; 046 `# Introduction` heading.

## Full site check (needs built site)

```bash
make build     # jekyll build --strict_front_matter -d _site/training-material
make check     # check-html-internal + check-html (htmlproofer) + check-broken-boxes + check-slides
make check-html / check-html-internal   # htmlproofer incl. alt-text enforcement
```

## Preview routes

```bash
make serve-quick     # incremental + _config-dev.yml (citations/plugins off) — recommended
make serve           # full, slow; FLAGS=--incremental speeds it up
make docker-up       # compose: ruby:3, bundle install --path .bundle, livereload :4001
                     # first boot ~2 min; URL http://127.0.0.1:4000/training-material/
make serve-gitpod[-quick] / make preview   # cloud routes
```

Site always lives under the `/training-material/` path, default port 4000.

Preview staleness trap: topic-listing pages (slides/workflow icons per
tutorial) come from `Gtn::TopicFilter`, whose cache (`fill_cache`) is built
**once per server process**, and incremental regeneration doesn't rebuild
`topics/<t>/index.md` when a new `slides.html` appears (no declared
dependency). So a deck added while the server runs renders fine via direct
URL and shows the tutorial-page Slides tab (after its page rebuilds), but the
topic listing stays stale → restart the server (or touch the topic
`index.md`); a full `make build` is always correct.

## What PR CI runs

**ci-main.yml — "GTN Tutorial Linting"** (PRs touching `topics/**`, tutorials,
slides, faqs, news, events, contributors):

```bash
make check-diffs ACTIVATE_ENV=pwd
make check-frontmatter ACTIVATE_ENV=pwd
make check-contributors ACTIVATE_ENV=pwd
python bin/mergeyaml.py --nondocker > /dev/null
find topics/ -name 'tutorial*.md' | xargs -n1 python bin/check-broken-boxes.py \
  | reviewdog … -fail-level=error
bundle exec ruby bin/lint.rb --format rdjson | reviewdog … -fail-level=error   # inline PR comments
```

**ci.yml — "[CI] GTN Build Testing"** (every non-draft PR):
`bundle exec jekyll build --strict_front_matter …`; htmlproofer on `_site`
(alt text, external links, `--disable-external` scope mix); greps for leaked
Liquid (`lt;blockquote`, stray `box_type:` in FAQs); `bin/check-indent.rb`;
`bin/check-valid-notebook.rb` on built `.ipynb`; `bin/check-url-persistence.sh`
(URLs must never disappear vs archived sitemaps); `bin/check-file-sizes.sh`
(test-data ≤ 10 MB).

**pr-description-validator.yml** — PR body must contain
`I have read and complied with` (AI-policy + image-rehosting checklist).

**Draft PRs skip** ci.yml's build. Non-blocking/cron: `update-libraries.yaml`
(data-library autogen Wed 00:45), `workflowhub.yml` (weekly RO-crate upload),
`workflow-test.rb` runs manually only, image optimization, deployments.

## Author-relevant `bin/` scripts

- `bin/lint.rb` / `lint-test.rb` — the linter (+ its tests; add tests when
  extending it — repo policy for `bin/`).
- `bin/validate-frontmatter.rb` + `bin/schema-*.yaml` — kwalify schemas for
  tutorial/slides/faq/quiz/topic/news/event/contributors (+ enums auto-filled
  from CONTRIBUTORS/ORGANISATIONS/GRANTS via `bin/gtn.rb`).
- `bin/validate-other.rb` — learning-pathways, data-library, events.
- `bin/check-broken-boxes.py` — box nesting validator (stdlib).
- `bin/update-data-library` — `update <tutorial.md>` regenerates
  data-library.yaml from `zenodo_link`.
- `bin/data_libarary_download.sh` — pull tutorial data locally (typo upstream).
- `bin/workflow-test.rb` — planemo external_galaxy tests against a curated
  allow-list; needs `$GALAXY_EU_KEY`.
- `bin/install_tutorial_requirements.sh` — install a tutorial's tools on a
  local Galaxy (workflow-to-tools + shed-tools).
- `bin/validate-has-workflow.sh`, `bin/find-duplicate-workflows.sh`,
  `bin/check-file-sizes.sh`, `bin/check-url-persistence.sh`,
  `bin/check-indent.rb` — small CI checks.
- Deprecated: `bin/setup_training_content.py` (expects a `templates/` dir that
  no longer exists) — don't use.

## Where GTN itself is documented (point humans, don't paraphrase)

- Contributing topic: training.galaxyproject.org → topics/contributing/
  (create-new-tutorial, -content, -technical, -slides, -quiz, -tours,
  schemas, github-contribution, design, learning-principles, rendering_gtn).
- Metadata field docs: `…/contributing/tutorials/schemas/` (=
  `bin/schema-*.yaml` descriptions).
- Support (humans): Matrix `#Galaxy-Training-Network_Lobby:gitter.im`,
  Slack gxy.io/gtn-slack.
