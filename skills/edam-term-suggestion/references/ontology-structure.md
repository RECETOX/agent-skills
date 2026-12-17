# EDAM ontology structure and rules

This is the working reference behind `SKILL.md`. It reflects the live
`EDAM_dev.owl` and merged PR practice, not the (partly stale) ReadTheDocs pages.

## Source of truth and header

- File: `EDAM_dev.owl` (RDF/XML) in `edamontology/edamontology`, branch `main`.
- The released `EDAM.owl`, `EDAM_unstable.owl`, TSV/CSV and BioPortal/OLS
  views are generated artefacts. Edit the dev file.
- Header facts to read before drafting:

| Field | Where | Example (2026-12-11) |
|---|---|---|
| Next numeric ID | `<next_id>` under `<owl:Ontology>` | `4076` |
| Dev version | `<doap:Version>` | `dev(1.26)` |
| Save timestamp | `<oboLegacy:date>` | `15.06.2025 18:40 UTC` |
| Version IRI | `<owl:versionIRI>` | `http://edamontology.org/1.25-...-dev(1.26)` |
| Id spaces | `<oboLegacy:idspace>` | `EDAM_data`, `EDAM_format`, `EDAM_operation`, `EDAM_topic` |

`created_in` is the version **without** `_dev`/`dev(...)`, e.g. `1.26`.

## Concept anatomy

A concrete `owl:Class` in `EDAM_dev.owl` typically carries:

| Field | Predicate | Required? | Notes |
|---|---|---|---|
| URI/ID | `rdf:about` | yes | `http://edamontology.org/<branch>_<number>` |
| Label | `rdfs:label` | yes | primary term |
| Definition | `oboInOwl:hasDefinition` | yes | plain text, no `rdf:datatype` |
| Parent(s) | `rdfs:subClassOf` | yes | same branch; Data exactly one |
| Created in | `edam:created_in` | yes | current dev version |
| Subset(s) | `oboInOwl:inSubset` | yes | `bio` + branch (`topics`, `operations`, `data`, `formats`); identifiers add `identifiers` |
| Synonyms | `oboInOwl:hasExactSynonym` / `hasNarrowSynonym` / `hasBroadSynonym` / `hasRelatedSynonym` | recommended | formats: exact only |
| Comment | `rdfs:comment` | optional | peripheral context, not the definition |
| See also | `rdfs:seeAlso` | recommended | Wikipedia, DOI, filext, general page (as `rdf:resource`) |
| External match | `skos:exactMatch` / `closeMatch` / `broadMatch` / `narrowMatch` / `relatedMatch` | recommended | Wikidata, MeSH, FAIRsharing, OBO |
| Internal related | `skos:related` | rare | EDAM-to-EDAM associative link |
| Editorial note | `skos:editorialNote` | optional | TODOs/questions; dev-only |
| Creator | `oboInOwl:created_by` | recommended | GitHub handle |
| Creation date | `oboInOwl:creation_date` | recommended | `YYYY-MM-DD` or ISO datetime |
| Saved by | `oboInOwl:savedBy` | optional | maintainers add dated names |
| Search terms | `edam:related_term` | optional | free-text terms users may search |
| Annotation flag | `edam:notRecommendedForAnnotation` | placeholders only | `true` |

## Branches

| Branch | URI prefix | Root | Scope | Parent rule | Relations |
|---|---|---|---|---|---|
| Topic | `topic_` | `topic_0003` | broad domain/field/category | 1; 2 only in exceptional cases | none beyond `rdfs:subClassOf` |
| Operation | `operation_` | `operation_0004` | function/process a tool performs | 1; a tier-1 operation may be a second parent | `has_input`/`has_output` Data; `has_topic` Topic |
| Data | `data_` | `data_0006` | type of data | exactly 1 | `has_topic` Topic |
| Identifier | `data_` | `data_0842` | label/accession/name identifying data | 2: Accession or Name + type-of-entity | `is_identifier_of` Data; `regex` |
| Format | `format_` | `format_1915` | file/message layout/syntax | 2: basic type + type-of-data; variants may have 1 | `is_format_of` Data; optional `has_topic` Topic |

The Identifier branch is a sub-branch of Data and therefore uses `data_` IRIs
and the `data` subset plus the `identifiers` subset.

## Relation matrix

`is_a` is `rdfs:subClassOf`. These are the only relations used to define new
concepts:

| Subject | Property | Object | IRI |
|---|---|---|---|
| Operation | `has_input` | Data | `http://edamontology.org/has_input` |
| Operation | `has_output` | Data | `http://edamontology.org/has_output` |
| Operation, Data, Format | `has_topic` | Topic | `http://edamontology.org/has_topic` |
| Format | `is_format_of` | Data | `http://edamontology.org/is_format_of` |
| Identifier | `is_identifier_of` | Data | `http://edamontology.org/is_identifier_of` |

Restrictions are written as:

```xml
<rdfs:subClassOf>
    <owl:Restriction>
        <owl:onProperty rdf:resource="http://edamontology.org/has_input"/>
        <owl:someValuesFrom rdf:resource="http://edamontology.org/data_2044"/>
    </owl:Restriction>
</rdfs:subClassOf>
```

All relations are inherited over `is_a`: if an ancestor already declares the
relation, **do not repeat it** on the child. Check with `show <parent>` or
search the file. In particular, many identifiers omit `is_identifier_of` and
many formats omit `is_format_of` because the parent already has it.

`has_topic` is documented for Operation and Data, but the live ontology also
uses it on six formats (mzTab, mzTab-M, mzTab-L, mwTab, MHD, MetaboLights MAF).
It is optional on a format; do not treat it as an error.

## Placeholder vs concrete concepts

- **Placeholder**: broad, primarily for navigation, not recommended for
  annotation. Often has `notRecommendedForAnnotation` `true`.
- **Concrete**: narrower, intended for annotation. All leaves are concrete.
- Topic is exempt: topics are broad categories and the placeholder/concrete
  distinction does not apply.
- Formats and identifiers use type-of-data placeholders to provide a second
  navigation axis. Do not add a new format placeholder unless a concrete format
  descends from it.

## Hierarchy depth limits

| Branch | Placeholder chain | Concrete chain | Max depth |
|---|---|---|---|
| Topic | n/a | n/a | 4 normally, 5 in exceptional cases |
| Operation | max 3 | max 3 | 6 |
| Data | max 2 | max 2 | 4 |
| Identifier | max 4 | max 2 | 6 |
| Format | max 4 | max 2 | 6 |

Leaf nodes must be concrete. Do not create a single child with no realistic
siblings; EDAM avoids patchy coverage.

## Definition and term rules

- Primary label: the most common term; short; unique within the branch and
  usually across branches; British spelling; no trailing period; no marketing
  or buzzwords.
- Definition: concise and lucid, 1–2 sentences, British spelling, no acronyms;
  states **what** the concept is/does, not **how** (no algorithm names).
- Exact synonym: same meaning, including spelling/case/hyphenation variants.
- Narrow synonym: a specialisation; use to avoid over-specialised concepts.
- Broad synonym: a generalisation; exceptional only.
- Related synonym: a related but non-equivalent term.
- Formats: **no narrow or broad synonyms**; specialisations become child
  concepts with their own specification.
- Cross-references: use `skos:*Match`; do not use `oboInOwl:hasDbXref` for new
  terms. Use `rdfs:seeAlso` for Wikipedia/DOI/filext/general pages.

## Subsets

The live file uses these `inSubset` values (short IRIs):

| Subset | IRI | Use |
|---|---|---|
| Biology | `http://edamontology.org/bio` | most concepts (add unless intentionally non-bio) |
| Topics | `http://edamontology.org/topics` | every Topic |
| Operations | `http://edamontology.org/operations` | every Operation |
| Data | `http://edamontology.org/data` | every Data and Identifier |
| Formats | `http://edamontology.org/formats` | every Format |
| Identifiers | `http://edamontology.org/identifiers` | every Identifier |
| Events | `http://edamontology.org/events` | events/learning materials (legacy) |
| Obsolete | `http://edamontology.org/obsolete` | deprecated concepts only |
| Properties | `http://edamontology.org/properties` | annotation/object properties only |

## IDs and URIs

- IDs are **global** across branches; one `<next_id>` counter.
- URI form: `http://edamontology.org/<branch>_<number>`; the numeric part is
  unique across all branches.
- New concept: use `<next_id>`, then increment `<next_id>` by one per concept.
- IDs and URIs persist; never renumber an existing concept.
- Maintainers often renumber proposals on merge. `XXXX` is acceptable in an
  issue; a PR should use the current `next_id`.
- In a multi-concept PR, use `next_id`, `next_id+1`, … and update `next_id`
  accordingly.

## Placement and formatting in EDAM_dev.owl

Despite the old HOW_TO_EDIT wording, new concepts are appended at the **end of
their branch block** (not alphabetically):

| Branch | Insert immediately before |
|---|---|
| Data | `<!-- http://edamontology.org/format_1196 -->` |
| Format | `<!-- http://edamontology.org/operation_0004 -->` |
| Operation | `<!-- http://edamontology.org/topic_0003 -->` |
| Topic | `<!-- http://www.geneontology.org/formats/oboInOwl#ObsoleteClass -->` |

Formatting pattern:

- three blank lines before the `<!-- http://edamontology.org/... -->` comment;
- one blank line between the comment and `<owl:Class>`;
- no blank lines inside `<owl:Class>`;
- three blank lines after `</owl:Class>`;
- 4-space indentation, one predicate per line;
- no `rdf:datatype` on string literals;
- `rdfs:seeAlso` and `skos:*Match` use `rdf:resource`, not text content.

Update `<oboLegacy:date>` to the save time in UTC and `<next_id>` to the next
free number. Run `./.githooks/pre-commit` (or configure
`git config core.hooksPath .githooks`); it checks that the file still contains
`owl:Class` after the edit.

## Documentation drift (follow the live file/PRs)

| ReadTheDocs / old guide says | Live file and merged PRs use |
|---|---|
| Subsets `edam`, `concrete`, `placeholder`, branch `topic`/`operation`/`format` | `bio` + `topics`/`operations`/`data`/`formats`; identifiers add `identifiers` |
| Wikipedia link via `<documentation>` | `rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/..."` |
| Concepts sorted alphabetically by URI | appended at the end of the branch block |
| `oboOther:date` | `oboLegacy:date` |
| `Identifier (by type of data)` / `Identifier (typed)` | label is `Identifier (by type of entity)` (`data_0976`) |
| “Tabular format” as a basic type | no such root; use `format_3475` TSV or `format_3751` DSV |
| `has_topic` only on Operation/Data | also used on six formats |
| Formats need a `specification` element | live file uses `<documentation>` (there is no `specification` predicate) |
| `hasDbXref` for external links | `skos:exactMatch`/`closeMatch`/… |

## Common rejection reasons (from the PR tracker)

- Duplicate of an existing concept, or better as a synonym/definition update.
- No public specification/documentation for a format.
- Format specific to a single tool and not heavily used.
- Wrong branch (e.g. a data label proposed as Data instead of Identifier).
- No valid parent, or a parent in another branch.
- Definition says *how* (algorithm) or is a marketing sentence.
- Multiple parents where the branch allows one.
- Format with narrow/broad synonyms.
- Identifier without a regex or without `is_identifier_of`.
- ID collision / not using `next_id`.
- American spelling or legacy annotation properties.
- Adding a placeholder with no concrete child.

## PR mechanics (from CONTRIBUTING.md and merged PRs)

- Fork the repository; a shallow clone is fine (`git clone --depth 1`).
- Create one branch per coherent change/issue. A set of inter-related concepts
  may share one branch and one PR. Draft PRs are welcome.
- Edit `EDAM_dev.owl` in a text editor, not Protege, to avoid whole-file
  reformatting and merge conflicts.
- Configure and run the pre-commit hook:
  `git config core.hooksPath .githooks` then `./.githooks/pre-commit`.
- Update `<next_id>` and `<oboLegacy:date>`; commit with a meaningful message
  and reference the issue (`Closes #...`).
- Maintainers may renumber IDs and polish definitions on merge. Do not treat
  your proposed ID or wording as final.

## Deprecation (out of scope for new terms)

Deprecating an existing concept is a different workflow: `owl:deprecated true`,
`oboInOwl:inSubset` `obsolete`, `obsolete_since`, `oboInOwl:replacedBy` or
`consider`, `oldParent`, optional `deprecation_comment`, and moving the parent
to `ObsoleteClass`. See `developers_guide.rst`. Do not mix deprecation edits
into a new-term PR.
