# Issue-ready proposals

EDAM accepts suggestions as GitHub issues (`.github/ISSUE_TEMPLATE/`) or as a
PR to `EDAM_dev.owl`. An issue can keep `XXXX` as the ID; a PR should use the
current `<next_id>`.

The bare minimum for any branch (from `getting_involved.rst`) is:

- sub-ontology (Topic, Operation, Data, Identifier, Format)
- term (the most common name)
- short description (a couple of sentences)

The issue template selects the sub-ontology for you; if you open a regular
issue instead, state it explicitly.

More information speeds up review: parent URI(s), exact synonyms, narrow
synonyms, Wikipedia, and for formats the specification/documentation.

## Topic

```markdown
**Topic name:** <topic_name>

**Short description:** <one or two sentences; a broad domain/field, not a
specific project, disease, cell type or biological process>

**Parent URI(s):** <EDAM Topic URI1 | EDAM Topic URI2>

**exactSynonym(s):** <synonym1 | synonym2>

**narrowSynonym(s):** <synonym1 | synonym2>

**Wikipedia:** <URL1 | URL2>

**Comment:** <anything the maintainers should know>
```

Guidance: one parent normally; two only in exceptional cases. Use
`narrowSynonym` for specialisations instead of adding fine-grained topics.

## Operation

```markdown
**Operation name:** <operation_name>

**Short description:** <what is done, not how>

**Parent URI(s):** <EDAM Operation URI1 | EDAM Operation URI2>

**Has Input:** <EDAM Data URI1 | EDAM Data URI2>

**Has Output:** <EDAM Data URI1 | EDAM Data URI2>

**Has Topic:** <EDAM Topic URI1 | EDAM Topic URI2>

**exactSynonym(s):** <synonym1 | synonym2>

**Wikipedia:** <URL1 | URL2>

**Comment:** <anything the maintainers should know>
```

Guidance: omit input/output when the parent already declares them; do not name
algorithms or tools in the definition.

## Data

```markdown
**Data name:** <data_name>

**Short description:** <one or two sentences defining the type of data>

**Parent URI(s):** <EDAM Data URI>

**Has Topic(s):** <EDAM Topic URI1 | EDAM Topic URI2>

**exactSynonym(s):** <synonym1 | synonym2>

**Wikipedia:** <URL1 | URL2>

**Comment:** <anything the maintainers should know>
```

Guidance: exactly one parent. Data should have a Format (and an Identifier if
one exists); propose those too or link a follow-up.

## Identifier

```markdown
**Identifier name:** <identifier_name>

**Short description:** <what the identifier identifies and in which
database/context>

**Parent URI(s):** <EDAM Accession/Name URI | EDAM type-of-entity URI>

**Is Identifier Of:** <EDAM Data URI1 | EDAM Data URI2>

**exactSynonym(s):** <synonym1 | synonym2>

**Regular expression:** <regexp>

**Documentation:** <URL1 | URL2>

**Data identified:** <EDAM Data URI1 | EDAM Data URI2>

**Comment:** <anything the maintainers should know>
```

Guidance: two parents, one from Accession (`data_2091`) or Name (`data_2099`)
and one from a type-of-entity concept under `data_0976`. Use
`data_2109` Identifier (hybrid) only when the identifier is reused across
fundamentally different data types.

## Format

```markdown
**Format name:** <format_name>

**Short description:** <what the format is and which type of data it
represents>

**Parent URI(s):** <basic type URI | type-of-data URI>

**Is Format Of:** <EDAM Data URI1 | EDAM Data URI2>

**exactSynonym(s):** <synonym1 | synonym2>

**Specification:** <URL>

**Documentation:** <URL1 | URL2>

**Wikipedia:** <URL1 | URL2>

**Publication:** <DOI1 | DOI2>

**Data represented:** <EDAM Data URI1 | EDAM Data URI2>

**File extension(s):** <ext1 | ext2>

**Example(s):** <URL1 | URL2>

**Information standard(s):** <URL1 | URL2>

**Ontologies used:** <URL1 | URL2>

**Governing organisation(s):** <URL1 | URL2>

**Media type:** <media_type>

**Comment:** <anything the maintainers should know>
```

Guidance: normally two parents (basic type + type-of-data), except variants of
an existing format. A public specification/documentation is mandatory. Do not
add a tool-specific format unless it is heavily used. No narrow/broad synonyms.
File extensions are lowercase and have no leading dot.

## Before opening the issue

1. `python3 scripts/edam_term.py search "<term>"` — is it already covered?
2. Check the parent exists and is in the right branch.
3. Fill as many optional fields as you can verify; do not invent Wikidata
   QIDs, DOIs or specifications.
4. If the concept is really a specialisation of an existing one, request a
   narrow synonym or a definition update instead.
5. If you need many concepts, do not file dozens of separate issues: contact
   edam@elixir-dk.org (or use one shared sheet/PR) so the maintainers can agree
   on a batch workflow.
