# GTN Markdown conventions — exact syntax

Canonical source: `topics/contributing/tutorials/create-new-tutorial-content/`.
All "boxes" share one meta-pattern — **must match exactly**:

```markdown
> <TYPE-title>Optional title</TYPE-title>
>
> content…
>
{: .TYPE}
```

Closing `{: .TYPE}` at column 0; nest boxes by one more `>` on inner lines.
Nesting errors are CI-fatal (`bin/check-broken-boxes.py`).

## Hands-on box

```markdown
> <hands-on-title>Map reads to the reference - {% icon time %} 15 min</hands-on-title>
>
> 1. Go to **{% icon tool %} [hisat2](toolshed.g2.bx.psu.edu/repos/iuc/hisat2/hisat2/2.2.1+galaxy1)**
> 2. {% snippet faqs/galaxy/histories_create_new.md %}
> 3. Select **Forward** in __R1 FASTQ files as a single dataset__
>    - {% icon param-file %} *"Select FASTQ file"*: `reads_1.fast.gz`
>    - *"Alignment Options | Reference genome"*: `use -> built in -> phiX`
> 4. {% snippet faqs/galaxy/datasets_rename.md name="Aligned reads" %}
>
{: .hands_on}
```

(Top-level box closers are at column 0 - a `{: .hands_on}` written as
`> {: .hands_on}` is the classic "opened but not closed" checker failure.
Only nested closers keep depth, e.g. `> {: .solution}` inside a question.)

- Tool tag forms: `` `{% tool MultiQC %}` `` (name → auto link from
  metadata), full: `` `{% tool [MultiQC](toolshed.g2.bx.psu.edu/repos/iuc/multiqc/multiqc/1.8+galaxy0) %}` ``,
  built-ins: `` `{% tool [Import some data](upload1) %}` ``,
  `` `{% tool [Sort collection](__SORTLIST__) %}` ``. Tool ID: Galaxy tool
  form → Options → Share → `tool_id=` value.
- Param icons: `param-text, param-file, param-files, param-select,
  param-check, param-toggle, param-repeat` (+ `param-collection` widely used
  though undocumented). ToolShed URL form
  `repos/{owner}/{repo}/{tool}/{version}`; `testtoolshed` forbidden (GTN:009).

## Question + solution

```markdown
> <question-title></question-title>
>
> 1. Why are some tests filtered?
>
> > <solution-title></solution-title>
> >
> > 1. Because the input had …
> >
> {: .solution}
{: .question}
```

## Other boxes

| Box | Title tag / class | Notes |
|---|---|---|
| Tip | `<tips-title>` `{: .tip}` | short Galaxy-operation hints |
| Comment | `<comment-title>` `{: .comment}` | extended asides |
| Warning | `<warning-title>` `{: .warning}` | data-loss dangers |
| Critical | `{: .critical}` | severe |
| Details | `<details-title>` `{: .details}` | collapsed, skippable depth |
| Key points / Overview | — | auto-generated from front matter, never hand-write |

## Agenda (after the intro paragraph)

```markdown
> <agenda-title></agenda-title>
>
> In this tutorial, we will cover:
>
> 1. TOC
> {:toc}
>
{: .agenda}
```

## Structure & headings

Intro prose (optionally a `> <comment-title>Sources</comment-title>` box) →
agenda → `#` per major step (appears in agenda), `##` substeps, `###`+ for
detail. Theory before each hands-on, output discussion after,
`# Conclusion` last. No `# Introduction` heading (GTN:046).
Requirements/Questions/Objectives/Key points render from front matter.

## Code in/out

````markdown
> <code-in-title></code-in-title>
>
> ```python
> print(1)
> ```
>
{: .code-in}
````

`{: .code-out}` analogue; wrap both in `{: .code-2col}` for side-by-side.
`{: .pre-break-lines}` breaks long lines. Quote box: `{: .quote
cite="URL" author="Name"}`. Tables: `{: .matrix}` for matrix layout.

## Images & figures

`![functional alt text](images/thing.png "Caption text → becomes 'Figure N: …'")`

- Alt text enforced (htmlproofer + GTN:011): alt = functional description,
  caption = editorial. Cross-reference `[as shown here](#figure-3)`.
- Store under the tutorial's `images/` (topic-level `images/` for shared);
  GIFs are ordinary images with a caption.
- No video embed tag — recorded sessions go in the `recordings:` front matter.

## Links, snippets, citations

- Internal: `[text]({% link topics/<topic>/tutorials/<id>/tutorial.md %})`;
  anchors go outside: `{% link … %}#heading`. Always `.md`.
- Snippets: `` `{% snippet faqs/galaxy/histories_create_new.md %}` ``;
  common: `datasets_import_via_link.md`, `datasets_import_from_data_library.md`,
  `datasets_upload.md`, `datasets_rename.md`,
  `datasets_change_datatype.md datatype="X"`,
  `datasets_add_tag.md`, `collections_build_list_paired.md`,
  `workflows_publish.md`, `preferences_admin_api_key.md`.
  Always use a snippet instead of hand-writing a Galaxy-UI instruction —
  that is the point of snippets ("use snippets whenever you can",
  create-new-tutorial-content). **Block-level placement**: the snippet renders
  as a box + image, so it sits on its own line wrapped in empty `>` lines,
  never inline after the step sentence:
  ```markdown
  > 1. Create a new history.
  >
  >    {% snippet faqs/galaxy/histories_create_new.md %}
  >
  ```
  (Dominant live pattern, e.g. `topics/imaging/tutorials/pycytominer/`;
  making the snippet the whole step `> 2. {% snippet … %}` is also valid.)
  Box override: `box_type="hands_on"` / `box_type="none"`. FAQ levels:
  project `faqs/galaxy|gtn/`, topic `<topic>/faqs/`, tutorial `faqs/`
  (auto-listed; front matter `title, area, box_type, layout: faq, contributors`).
- Run-workflow snippets:
  `{% snippet faqs/galaxy/workflows_run_trs.md path="…" title="…" %}`,
  `workflows_run_wfh.md title="…" wfhub_id="685" version="1"`,
  `workflows_run_ds.md dockstore_id="github.com/iwc-workflows/…" version="v0.1.5"`.
- Citations: `tutorial.bib` beside `tutorial.md`;
  inline `` `{% cite Batut2018 %}` ``; bibliography auto-appended (doi2bib.org
  for BibTeX). Footnotes: `[^key]` / `[^key]: text` (reusable).
- Abbreviations: define in front matter `abbreviations: {API: …}`, use `{API}`.
- Math: `$$ … $$` MathJax; escape literal `$` as `\$`; `\vert` not `|`.
- Icons: `` `{% icon galaxy-pencil %}` ``, `` `{% icon time %}` `` etc.
  (icon-tag plugin; aliases allowed). No glossary component exists.

## Choose-your-own-adventure (CYOA)

```markdown
{% include _includes/cyoa-choices.html option1="Option-A" option2="Option-B"
   default="Option-A" text="Which path?" %}

<div class="Option-A" markdown="1">
…content…
</div>
```

- Class names keep capitals, spaces → `-`; learner switch: `?gtn-cyoa=…` URL
  param. Live pattern: `topics/introduction/tutorials/galaxy-intro-rdm/tutorial.md`.
- **More than two options are supported**: `_includes/cyoa-choices.html`
  accepts `option1` … `option20` (verified in repo). Use `option3`, `option4`,
  … each with a matching `<div class="…">` block.
- Each branch block contains ordinary GTN content (hands-on boxes, tables,
  questions) — the div is just `markdown="1"` scope. Keep every branch ending
  at the same "state" (e.g. a dataset of text files) so later sections can
  continue linearly; state the merge point in the text before the CYOA.
- Good branch criteria (from real usage, e.g. dada-16S workflow branch):
  mutually exclusive learner situations, same downstream outcome, short labels.

## Notebooks & translations

- `notebook: {language: python|bash|r|sql, pyolite: true, snippet: path}` →
  fenced blocks of that language become runnable cells; inside executed
  segments: no hands-on boxes/snippets/icons/prompt chars.
- Translations: sibling `tutorial_ES.md` / `slides_ES.html`; English file gets
  `tags: [español]` + `translations: [es]`; translated file gets `lang: es`
  + `translations: [en]`.
