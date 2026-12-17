# EDAM RDF/XML templates

Copy one template, replace every `...`/`XXXX`/`PARENT` placeholder, delete what
you do not use, and keep the formatting rules from
`references/ontology-structure.md`.

In `EDAM_dev.owl` the namespace prefixes are declared on the root `<rdf:RDF>`,
so a block pasted into that file needs no `xmlns` attributes. For a standalone
validation file, `scripts/edam_term.py validate` wraps the block with the
standard namespaces; if you validate with another tool, add them yourself:

```xml
<rdf:RDF
    xmlns="http://edamontology.org/"
    xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
    xmlns:owl="http://www.w3.org/2002/07/owl#"
    xmlns:xsd="http://www.w3.org/2001/XMLSchema#"
    xmlns:skos="http://www.w3.org/2004/02/skos/core#"
    xmlns:oboInOwl="http://www.geneontology.org/formats/oboInOwl#">
    ...
</rdf:RDF>
```

## Minimal required core (all branches)

| Element | Required | Note |
|---|---|---|
| `rdf:about` | yes | correct branch, unique numeric ID |
| `rdfs:label` | yes | primary term |
| `oboInOwl:hasDefinition` | yes | 1–2 sentences, British spelling |
| `rdfs:subClassOf` (parent) | yes | same branch; Data exactly one |
| `created_in` | yes | current dev version, e.g. `1.26` |
| `oboInOwl:inSubset` ×2 | yes | `bio` + branch subset (`data`+`identifiers` for Identifier) |

Also recommended: `oboInOwl:created_by`, `oboInOwl:creation_date`,
`rdfs:seeAlso`, `skos:exactMatch` (if a real external match exists).

## Topic

```xml
    <!-- http://edamontology.org/topic_XXXX -->

    <owl:Class rdf:about="http://edamontology.org/topic_XXXX">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/topic_PARENT"/>
        <created_in>1.26</created_in>
        <related_term>Search term</related_term>
        <oboInOwl:created_by>github-handle</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-12-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>One or two sentences defining the topic.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:hasNarrowSynonym>Narrow synonym</oboInOwl:hasNarrowSynonym>
        <oboInOwl:hasBroadSynonym>Broad synonym</oboInOwl:hasBroadSynonym>
        <oboInOwl:hasRelatedSynonym>Related synonym</oboInOwl:hasRelatedSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/topics"/>
        <oboInOwl:savedBy>2026-12-11 Your Name</oboInOwl:savedBy>
        <rdfs:comment>Optional context not in the definition.</rdfs:comment>
        <rdfs:label>Preferred label</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Page_name"/>
        <skos:editorialNote>TODO / open question for maintainers.</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://www.wikidata.org/wiki/Q123"/>
        <skos:closeMatch rdf:resource="https://..."/>
        <skos:narrowMatch rdf:resource="https://..."/>
        <skos:broadMatch rdf:resource="https://..."/>
        <skos:relatedMatch rdf:resource="https://..."/>
    </owl:Class>
```

Notes:

- One parent normally; a second only for the strongest cases.
- `hasBroadSynonym`/`hasRelatedSynonym` are optional and rare.
- Drop the match predicates you cannot verify; a wrong QID is worse than none.
- Put Wikipedia under `rdfs:seeAlso`, not `documentation`.

## Operation

```xml
    <!-- http://edamontology.org/operation_XXXX -->

    <owl:Class rdf:about="http://edamontology.org/operation_XXXX">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/operation_PARENT"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_input"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/data_INPUT"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_output"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/data_OUTPUT"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_topic"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/topic_TOPIC"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <created_in>1.26</created_in>
        <oboInOwl:created_by>github-handle</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-12-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>What is done, not how it is done.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:hasNarrowSynonym>Narrow synonym</oboInOwl:hasNarrowSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/operations"/>
        <oboInOwl:savedBy>2026-12-11 Your Name</oboInOwl:savedBy>
        <rdfs:comment>Optional context.</rdfs:comment>
        <rdfs:label>Preferred label</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Page_name"/>
        <skos:editorialNote>Optional note.</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://www.wikidata.org/wiki/Q123"/>
    </owl:Class>
```

Notes:

- Delete `has_input`/`has_output`/`has_topic` when an ancestor already declares
  them; inherited relations must not be repeated.
- `has_topic` can repeat for multiple topics.
- A tier-1 operation may be a second `rdfs:subClassOf` only when the specific
  parent does not already subsume it.
- No algorithm names, tools or “how” in the definition.

## Data

```xml
    <!-- http://edamontology.org/data_XXXX -->

    <owl:Class rdf:about="http://edamontology.org/data_XXXX">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/data_PARENT"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_topic"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/topic_TOPIC"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <created_in>1.26</created_in>
        <oboInOwl:created_by>github-handle</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-12-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>One or two sentences defining the type of data.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:hasNarrowSynonym>Narrow synonym</oboInOwl:hasNarrowSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/data"/>
        <oboInOwl:savedBy>2026-12-11 Your Name</oboInOwl:savedBy>
        <rdfs:comment>Optional context.</rdfs:comment>
        <rdfs:label>Preferred label</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Page_name"/>
        <skos:editorialNote>Optional note.</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://www.wikidata.org/wiki/Q123"/>
    </owl:Class>
```

Notes:

- Exactly one parent.
- Add `has_topic` unless an ancestor already has it.
- Data should have a Format concept (and an Identifier if one exists). Propose
  those in the same PR or a linked follow-up rather than leaving a dangling
  data type.

## Identifier

Identifier concepts use the `data_` prefix but the `identifiers` subset. They
have two parents: `data_2091` Accession (or `data_2099` Name), and a
type-of-entity parent under `data_0976`.

```xml
    <!-- http://edamontology.org/data_XXXX -->

    <owl:Class rdf:about="http://edamontology.org/data_XXXX">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/data_2091"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/data_IDTYPE"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/is_identifier_of"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/data_DATA"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <created_in>1.26</created_in>
        <regex>REGEX</regex>
        <oboInOwl:created_by>github-handle</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-12-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>What the identifier identifies, and in which database/context.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:hasBroadSynonym>Optional broad synonym</oboInOwl:hasBroadSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/data"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/identifiers"/>
        <oboInOwl:savedBy>2026-12-11 Your Name</oboInOwl:savedBy>
        <rdfs:comment>Optional context.</rdfs:comment>
        <rdfs:label>Preferred label</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://.../identifier-documentation"/>
        <skos:editorialNote>Optional note.</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://..."/>
    </owl:Class>
```

Notes:

- `data_IDTYPE` is a child of `data_0976` (list in
  `references/parent-options.md`). Choose the closest entity type.
- Use `data_2109` Identifier (hybrid) only when the identifier is reused for
  fundamentally different data types served by one database.
- `is_identifier_of` is often inherited from the type-of-entity parent; keep it
  only if the parent does not already declare it.
- Add `regex` whenever a meaningful pattern exists. Escape `&`, `<`, `>`.
- Documentation URL goes under `rdfs:seeAlso`, not `documentation`.

## Format

A new format normally has two parents: a basic type and a type-of-data parent.
Use `format_3475` TSV (or `format_3751` DSV) for delimited tables.

```xml
    <!-- http://edamontology.org/format_XXXX -->

    <owl:Class rdf:about="http://edamontology.org/format_XXXX">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_BASICTYPE"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_DATATYPE"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/is_format_of"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/data_DATA"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <citation rdf:resource="https://doi.org/10.xxxx/xxxxx"/>
        <created_in>1.26</created_in>
        <documentation rdf:resource="https://.../specification"/>
        <documentation rdf:resource="https://.../documentation"/>
        <example rdf:resource="https://.../example"/>
        <file_extension>ext</file_extension>
        <information_standard rdf:resource="https://..."/>
        <media_type rdf:resource="https://www.iana.org/assignments/media-types/application/json"/>
        <ontology_used rdf:resource="https://..."/>
        <organisation rdf:resource="https://..."/>
        <repository rdf:resource="https://github.com/..."/>
        <oboInOwl:created_by>github-handle</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-12-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>What the format is and which type of data it represents.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:hasExactSynonym>Alternative exact synonym</oboInOwl:hasExactSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/formats"/>
        <oboInOwl:savedBy>2026-12-11 Your Name</oboInOwl:savedBy>
        <rdfs:comment>Optional context.</rdfs:comment>
        <rdfs:label>Preferred label</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Page_name"/>
        <skos:editorialNote>Optional note.</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://doi.org/10.25504/FAIRsharing.xxxxx"/>
    </owl:Class>
```

Notes:

- **Never** add `hasNarrowSynonym` or `hasBroadSynonym` to a Format.
- `documentation` is mandatory (at least one public specification or
  comprehensive documentation URL). `citation`, `example`, `media_type`,
  `information_standard`, `ontology_used`, `organisation`, `repository` are
  recommended when available.
- `is_format_of` is often inherited from the type-of-data parent; keep it only
  if the parent does not already declare it.
- `file_extension` is lowercase and has no leading dot. It must also appear as
  the label or an exact synonym. One `<file_extension>` per extension.
- `ontology_used` and `information_standard` may be a URL (`rdf:resource`) or
  text; use text only when no stable URL exists.
- Do not add a format for a single tool unless it is heavily used; do not add
  one without a public specification/documentation.
- A format variant may have one parent (the format it specialises) instead of
  the two-parent pattern.

## Insertion and next_id

- Data block: before `<!-- http://edamontology.org/format_1196 -->`.
- Format block: before `<!-- http://edamontology.org/operation_0004 -->`.
- Operation block: before `<!-- http://edamontology.org/topic_0003 -->`.
- Topic block: before
  `<!-- http://www.geneontology.org/formats/oboInOwl#ObsoleteClass -->`.

Change:

```xml
<next_id>4076</next_id>
```

to `4077` for one concept, `4078` for two, etc. Use the current value from the
file, not the value in this snapshot. Update `<oboLegacy:date>` at the same
time.

## Issue-template mapping

The GitHub issue templates ask for a subset of these fields:

| Issue field | OWL field |
|---|---|
| Name | `rdfs:label` |
| Short description | `oboInOwl:hasDefinition` |
| Parent URI(s) | `rdfs:subClassOf` |
| Has Input / Has Output | `has_input` / `has_output` restrictions |
| Has Topic | `has_topic` restriction |
| exactSynonym(s) | `oboInOwl:hasExactSynonym` |
| narrowSynonym(s) | `oboInOwl:hasNarrowSynonym` |
| Wikipedia | `rdfs:seeAlso` |
| Is Format Of / Data represented | `is_format_of` restriction |
| Is Identifier Of / Data identified | `is_identifier_of` restriction |
| Specification / Documentation | `documentation` |
| Publication | `citation` |
| File extension(s) | `file_extension` |
| Media type | `media_type` |
| Information standard(s) | `information_standard` |
| Ontologies used | `ontology_used` |
| Governing organisation(s) | `organisation` |
| Regular expression | `regex` |
