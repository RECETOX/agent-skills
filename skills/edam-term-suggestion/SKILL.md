---
name: edam-term-suggestion
description: Research, draft, and validate a new EDAM ontology term (Topic, Operation, Data, Identifier, or Format) for submission as a GitHub issue or EDAM_dev.owl pull request. Use when someone wants to add or propose an EDAM concept, asks where a term belongs or which parent to use, needs an EDAM-style definition, synonyms, relations and cross-references, or must produce a submission-ready OWL RDF/XML block with correct IRIs.
---

# Suggest an EDAM term

EDAM's source of truth is `EDAM_dev.owl` (RDF/XML) in `edamontology/edamontology`, not the released OWL or the docs. Terms are proposed as a GitHub issue (issue templates) or as a PR adding one `owl:Class` to `EDAM_dev.owl`. This skill turns a rough concept into a complete proposal and checks it before submission.

Verified against `EDAM_dev.owl` on `main` (2026-12-11): 3,539 classes, `<next_id>` 4076, `doap:Version` `dev(1.26)`; Data 1,496 / Format 751 / Operation 806 / Topic 484. Re-check the header and `next_id` before using an ID.

## Non-negotiables (the four that cause most rejections)

1. **Search before adding.** EDAM already has ~3,500 concepts; many requests are closed as duplicates or better handled as a synonym/definition update. Run `scripts/edam_term.py search "<term>"` and check labels, synonyms and definitions.
2. **One branch, one parent rule.** Topic/Operation/Data/Format concepts must have a parent in the same branch. Data has exactly one parent. Format normally has two (basic type + type-of-data). Identifier has two (Accession/Name + type-of-entity) and uses the `data_` prefix.
3. **The definition says what, not how.** One or two lucid sentences, British spelling, no acronyms/jargon/marketing, no algorithm names. The label and definition must reflect each other.
4. **Required metadata is not optional in practice.** Every new class needs `rdfs:label`, `oboInOwl:hasDefinition`, `created_in` and `oboInOwl:inSubset` (the branch subset; usually `bio` too). Formats also need `documentation`; identifiers should have `regex`.

## Workflow

| Step | Do |
|---|---|
| 1. Classify | Use the branch picker below. A label/accession of data is **Identifier**, not Data. |
| 2. Duplicate check | `python3 scripts/edam_term.py search "<term>"`, then `show <id>` for close hits. If an existing concept covers it, propose a synonym/definition change instead. |
| 3. Pick parent(s) | Use `references/parent-options.md` + `search`; verify the parent exists and is in the right branch. |
| 4. Draft fields | Definition, exact/narrow/broad synonyms, cross-references, relations, branch-specific properties. Rules: `references/ontology-structure.md`; IRIs: `references/vocabulary.md`. |
| 5. Write the block | Start from `references/templates.md`; insert at the end of the branch block and bump `next_id`. |
| 6. Validate | Write the block to a file and run `python3 scripts/edam_term.py validate proposal.owl`. Fix every ERROR; justify WARNs. |
| 7. Submit | Issue: fill the matching template. PR: edit `EDAM_dev.owl`, update `next_id` and `oboLegacy:date`, run the pre-commit hook. |

The script downloads `EDAM_dev.owl` from `main` and caches it. Use `--refresh`
to update the cache, or `--ontology PATH` to point at a local checkout.

## Branch picker

| If the concept is... | Branch | Parent(s) | Key relations |
|---|---|---|---|
| A broad field/domain/category | Topic | `topic_*` | none (just `rdfs:subClassOf`) |
| A function/process a tool performs | Operation | `operation_*` | `has_input`/`has_output` Data, `has_topic` Topic |
| A type of data (not a label) | Data | `data_*` (single) | `has_topic` Topic |
| A label/accession/name identifying data | Identifier (`data_*`) | Accession/Name + type-of-entity | `is_identifier_of` Data, `regex` |
| A file/message layout/syntax | Format | basic type + type-of-data | `is_format_of` Data |

Datasets, diseases, cell types, organisms and biological processes are **not** EDAM topics by default; they usually belong in domain ontologies and can be EDAM synonyms.

## Parent quick reference

**Topic tier 1 (12):** `topic_0605` Informatics; `topic_3068` Literature and language; `topic_3071` Data management; `topic_3077` Data acquisition; `topic_3314` Chemistry; `topic_3315` Mathematics; `topic_3316` Computer science; `topic_3318` Physics; `topic_3678` Experimental design and studies; `topic_3855` Environmental sciences; `topic_4010` Open science; `topic_4019` Biosciences.

**Operation tier 1 (22):** `operation_0226` Annotation; `operation_0227` Indexing; `operation_0337` Visualisation; `operation_2409` Data handling; `operation_2423` Prediction and recognition; `operation_2424` Comparison; `operation_2425` Optimisation and refinement; `operation_2426` Modelling and simulation; `operation_2428` Validation; `operation_2429` Mapping; `operation_2430` Design; `operation_2928` Alignment; `operation_2945` Data analysis; `operation_2990` Classification; `operation_3429` Generation; `operation_3432` Clustering; `operation_3434` Conversion; `operation_3438` Calculation; `operation_3465` Correlation; `operation_3760` Service management; `operation_3799` Quantification; `operation_4042` Data management planning.

**Data tier 1:** see `references/parent-options.md` (46 concepts with IRIs). **Identifier roots:** `data_0842` Identifier; `data_2091` Accession; `data_2099` Name; `data_2109` Identifier (hybrid); `data_0976` Identifier (by type of entity).

**Format basic types:** `format_2330` Textual, `format_2333` Binary, `format_2332` XML, `format_2331` HTML, `format_3464` JSON, `format_2376` RDF, `format_3750` YAML. For delimited tables, `format_3475` (TSV) is the usual basic-type parent. Type-of-data parents: full list in `references/parent-options.md` (children of `format_2350`).

## Definition and term rules

- Use British spelling (`organisation`, `standardised`, `analyse`, `modelling`).
- Primary label: most common term, short, unique within the branch, no trailing period; abbreviations in CAPITALS only when usual (`gVCF`).
- Synonyms: exact = same meaning (include spelling/case variants); narrow = specialisations; broad = generalisations (rare). **Formats must never have narrow or broad synonyms.**
- Cross-references: `skos:exactMatch` for the same concept in Wikidata/MeSH/FAIRsharing/OBO; `closeMatch`/`broadMatch`/`narrowMatch`/`relatedMatch` when not exact; `rdfs:seeAlso` for Wikipedia, publication DOIs, filext and general pages. Never use `skos:exactMatch` for Wikipedia; FAIRsharing DOIs are the DOI exception.
- Do not add `oboInOwl:hasDbXref` or `hasHumanReadableId` to new terms; they are legacy. Use `skos:*Match`.
- **Topics:** at most one parent except the strongest cases (e.g. Biochemistry under Biology and Chemistry). Do not conflate two existing topics in the label.
- **Operations:** include `has_input`/`has_output` only when not inherited; `has_topic` when clear.
- **Data:** exactly one parent; add `has_topic`; add a Format (and Identifier if one exists) in the same proposal or a follow-up.
- **Formats:** at least one public specification/documentation URL; common use by multiple tools; no tool-specific formats unless heavily used. `file_extension` lowercase, no leading dot, and also present as a label/exact synonym.
- **Identifiers:** two parents (Accession/Name + child of `data_0976`), `is_identifier_of` Data, often `regex`.

## IDs, placement, formatting

- IDs are global across branches (one counter). Use the header `<next_id>` and bump it by one per concept. `format_4076` and `topic_4076` share the numeric space, so never reuse a number.
- Maintainers often renumber on merge. Keeping `XXXX` in an issue is fine; a PR should use `next_id`.
- Insert at the **end of the branch block**, in file order Data → Format → Operation → Topic:
  - Data: immediately before `<!-- http://edamontology.org/format_1196 -->`.
  - Format: immediately before `<!-- http://edamontology.org/operation_0004 -->`.
  - Operation: immediately before `<!-- http://edamontology.org/topic_0003 -->`.
  - Topic: immediately before `<!-- http://www.geneontology.org/formats/oboInOwl#ObsoleteClass -->`.
- Leave 3 blank lines before/after each class, one blank line between the comment and `<owl:Class>`, no blank lines inside. Use 4-space indentation and no XML datatype attributes on strings.
- Update `oboLegacy:date` and `next_id`; run `./.githooks/pre-commit` (or set `git config core.hooksPath .githooks`).

## Output

For a suggestion, return:

1. **Recommendation** — branch, parent(s), and one sentence on why (or "already covered by X; update its synonyms instead").
2. **Issue-ready proposal** — the fields from the matching issue template (name, description, parents, inputs/outputs/topics, synonyms, Wikipedia, comment).
3. **OWL block** — a complete `<owl:Class>` from `references/templates.md`, with a placeholder or `next_id`.
4. **Validation** — the actual output of `scripts/edam_term.py validate` (not a claim that it passes).
5. **Submission path** — issue vs PR, and what remains for the maintainer.

## References

- `references/ontology-structure.md` — branch rules, depth limits, relation matrix, subsets, IDs, placement, doc-vs-live drift.
- `references/parent-options.md` — tier-1 lists and all Format/Identifier parent placeholders with IRIs.
- `references/vocabulary.md` — every EDAM/oboInOwl/SKOS/RDFS/DC IRI used on concepts, plus external cross-reference URL patterns and controlled values.
- `references/templates.md` — copy-paste RDF/XML templates for Topic, Operation, Data, Identifier, Format.
- `references/issue-proposals.md` — fill-in fields for the five GitHub issue templates.
- `references/examples.md` — real merged/open-PR examples with annotations.
- `scripts/edam_term.py` — search/show/next-id/validate against the live `EDAM_dev.owl`.

## Sources checked

- `edamontology/edamontology` `EDAM_dev.owl` (main, 2026-12-11), README, CONTRIBUTING.md, HOW_TO_EDIT.md, `.github/ISSUE_TEMPLATE/*`.
- 203 open/closed PRs; merged term PRs #949, #942, #937, #936, #931, #926, #919, #904, #888, #797, #691, #686; open PR #961.
- `edamontologyDocs`: `getting_involved.rst`, `editors_guide.rst`, `developers_guide.rst`, `technical_details.rst`, `what_is_edam.rst`.
