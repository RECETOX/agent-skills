# Real EDAM term examples

These are actual blocks from merged PRs (or one open PR) in
`edamontology/edamontology`. Use them as style models, not as text to copy.
IDs and definitions may have been renumbered/edited by maintainers between the
PR and `main`; that is normal.

## Topic: Exposomics (`topic_4065`, merged PR #931)

Why it is a good model: two parents only because the concept genuinely bridges
Omics and Environmental sciences; `related_term` captures search vocabulary;
external matches are verified; the editorial note records open questions.

```xml
    <!-- http://edamontology.org/topic_4065 -->

    <owl:Class rdf:about="http://edamontology.org/topic_4065">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/topic_3391"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/topic_3855"/>
        <created_in>1.26</created_in>
        <oboInOwl:created_by>Jonathan Hunter</oboInOwl:created_by>
        <oboInOwl:creation_date>2025-11-25</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>Exposomics is the systematic and comprehensive study of the exposome and the associated biological responses (exposure-phenotype interaction). Exposome is the totality of environmental exposures, that is, the cumulative (e.g. life-long) totality of contacts between external factors (e.g. chemical agents) and a living organism, a population, or a biological taxon.</oboInOwl:hasDefinition>
        <oboInOwl:hasNarrowSynonym>Functional exposomics</oboInOwl:hasNarrowSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/topics"/>
        <oboInOwl:savedBy>2026-06-11 Jonathan Hunter, Helge Hecht, Matúš Kalaš</oboInOwl:savedBy>
        <related_term>Environmental exposure</related_term>
        <related_term>Environmental factor</related_term>
        <related_term>Environment-wide association study (EWAS)</related_term>
        <related_term>Exposome</related_term>
        <related_term>Gene–environment interaction (GxE)</related_term>
        <related_term>Genotype-environment interaction (G×E)</related_term>
        <rdfs:label>Exposomics</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Exposome"/>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Environmental_factor"/>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Gene%E2%80%93environment_interaction"/>
        <rdfs:seeAlso rdf:resource="https://doi.org/10.1016/j.isci.2022.103976"/>
        <skos:editorialNote>TODO add concepts Exposure assessment, Environmental monitoring, Pollution, etc.; improve Toxicology and its placement; re-assess the related terms/synonyms/links here...</skos:editorialNote>
        <skos:exactMatch rdf:resource="https://www.wikidata.org/wiki/Q115452339"/>
        <skos:relatedMatch rdf:resource="http://id.nlm.nih.gov/mesh/D000081413"/>
        <skos:relatedMatch rdf:resource="https://www.wikidata.org/wiki/Q1384754"/>
        <skos:relatedMatch rdf:resource="https://www.wikidata.org/wiki/Q2142347"/>
        <skos:relatedMatch rdf:resource="https://www.wikidata.org/wiki/Q5533121"/>
        <skos:relatedMatch rdf:resource="https://www.wikidata.org/wiki/Q96377315"/>
    </owl:Class>
```

Points to copy:

- Multiple `related_term` entries are normal and useful.
- `rdfs:seeAlso` holds both Wikipedia and a DOI.
- `skos:exactMatch` only for the one Wikidata item judged equivalent; the rest
  are `relatedMatch`.
- `skos:editorialNote` is for maintainers, not for the definition.

## Topic: Long-read sequencing (`topic_4056`, merged PR #919)

A simpler, single-parent topic with exact and narrow synonyms.

```xml
    <!-- http://edamontology.org/topic_4056 -->

    <owl:Class rdf:about="http://edamontology.org/topic_4056">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/topic_3168"/>
        <created_in>1.26</created_in>
        <oboInOwl:created_by>Claire Rioualen</oboInOwl:created_by>
        <oboInOwl:creation_date>2025-08-21T12:10:00.851802Z</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>Long-read sequencing is a sequencing method that produces reads thousands to millions of base pairs long, allowing for better resolution of complex regions, structural variants, and full-length transcripts.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Third-generation sequencing</oboInOwl:hasExactSynonym>
        <oboInOwl:hasNarrowSynonym>Nanopore sequencing</oboInOwl:hasNarrowSynonym>
        <oboInOwl:hasNarrowSynonym>Single-molecule real-time sequencing</oboInOwl:hasNarrowSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/topics"/>
        <oboInOwl:savedBy>Claire Rioualen</oboInOwl:savedBy>
        <rdfs:label>Long-read sequencing</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://en.wikipedia.org/wiki/Long-read_sequencing"/>
        <skos:exactMatch rdf:resource="https://www.wikidata.org/wiki/Q104925505"/>
    </owl:Class>
```

Points to copy:

- One parent, because the specialisation is unambiguous.
- `Nanopore sequencing` and `Single-molecule real-time sequencing` are narrow
  synonyms, not new topics — this avoids over-specialisation.
- `created_by` can be a name rather than a GitHub handle; both occur.

## Operation: Compound identification (`operation_4074`, merged PR #942)

Why it is a good model: concrete operation, definition says what not how,
has a clear topic, exact and narrow synonyms.

```xml
    <!-- http://edamontology.org/operation_4074 -->

    <owl:Class rdf:about="http://edamontology.org/operation_4074">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/operation_3214"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_topic"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/topic_3172"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <created_in>1.26</created_in>
        <oboInOwl:created_by>jonathan-hunter</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-02-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>Compound identification is the process of determining the chemical identity of compounds detected in analytical experiments such as mass spectrometry or NMR spectroscopy. Identification is typically achieved by matching experimental spectral or physicochemical features against reference databases, spectral libraries, or predicted molecular properties.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Small molecule identification</oboInOwl:hasExactSynonym>
        <oboInOwl:hasNarrowSynonym>Metabolite annotation</oboInOwl:hasNarrowSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/operations"/>
        <rdfs:label>Compound identification</rdfs:label>
        <skos:editorialNote>Is this valid only for small molecules and only metabolomics?</skos:editorialNote>
    </owl:Class>
```

Points to copy:

- The definition states the function, then the general approach; it does not
  name a specific algorithm or tool.
- `has_topic` points to the metabolomics topic; input/output relations were
  omitted because the parent already covers them (or because they were not
  clear enough to assert).
- `skos:editorialNote` records the scope question instead of guessing.

## Identifier: RefMet ID (`data_4075`, merged PR #949)

Why it is a good model: two parents (Accession + type-of-entity), regex,
definition names the database, documentation via `seeAlso`.

```xml
    <!-- http://edamontology.org/data_4075 -->

    <owl:Class rdf:about="http://edamontology.org/data_4075">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/data_2894"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/data_2091"/>
        <created_in>1.26</created_in>
        <regex>RM\d{7}</regex>
        <oboInOwl:created_by>jonathan-hunter</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-02-26</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>RefMet ID is the unique, persistent identifier used by the RefMet database (A Reference list of Metabolite names), a standardised reference nomenclature for metabolites.</oboInOwl:hasDefinition>
        <oboInOwl:hasBroadSynonym>RefMet identifier</oboInOwl:hasBroadSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/data"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/identifiers"/>
        <oboInOwl:savedBy>2026-06-15 Jonathan Hunter, Helge Hecht, Matúš Kalaš</oboInOwl:savedBy>
        <rdfs:label>RefMet ID</rdfs:label>
        <rdfs:seeAlso rdf:resource="https://metabolomicsworkbench.org/databases/refmet"/>
    </owl:Class>
```

Points to copy:

- `data_2894` is the type-of-entity parent (molecule/metabolite identifier);
  `data_2091` is Accession. Both are needed.
- `regex` is simple and valid: `RM\d{7}`.
- The definition says which database and what the identifier is for.
- `is_identifier_of` is omitted because an ancestor (`data_1086`, Compound
  identifier) already declares it (inheritance).

## Format: Bakta JSON (`format_4076`, open PR #961)

This is an **open** PR (not yet merged) that shows the current full format
pattern: two parents, explicit `is_format_of`, spec + docs + example, file
extension, media type, repository.

```xml
    <!-- http://edamontology.org/format_4076 -->

    <owl:Class rdf:about="http://edamontology.org/format_4076">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_1920"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_3464"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/is_format_of"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/data_1270"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <citation rdf:resource="https://doi.org/10.1099/mgen.0.000685"/>
        <created_in>1.26</created_in>
        <documentation rdf:resource="https://bakta.readthedocs.io/en/latest/cli/index.html"/>
        <documentation rdf:resource="https://github.com/oschwengers/bakta#output"/>
        <example rdf:resource="https://doi.org/10.5281/zenodo.5253552"/>
        <file_extension>json</file_extension>
        <media_type rdf:resource="https://www.iana.org/assignments/media-types/application/json"/>
        <repository rdf:resource="https://github.com/oschwengers/bakta"/>
        <oboInOwl:created_by>mquirosq</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-10-21</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>JSON format of the genome annotation written by the bacterial genome annotation tool Bakta. It contains the annotated features of a bacterial genome or plasmid (genes, coding sequences, small ORFs, RNAs and others) with their positions, database cross-references and inference details, together with the sequences and run metadata.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Bakta annotation JSON</oboInOwl:hasExactSynonym>
        <oboInOwl:hasExactSynonym>Bakta JSON output</oboInOwl:hasExactSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/formats"/>
        <rdfs:comment>Bakta JSON is the most complete of the Bakta outputs: the GFF3, GenBank, EMBL and TSV outputs can be regenerated from it with bakta_io, and the Bakta plotting tool and web viewer read it.</rdfs:comment>
        <rdfs:label>Bakta JSON</rdfs:label>
        <skos:editorialNote>No formal schema of the format is published. The examples on Zenodo were produced with Bakta v1.1; the JSON structure has evolved in later versions.</skos:editorialNote>
    </owl:Class>
```

Points to copy:

- Parents are `format_1920` Sequence feature annotation format and
  `format_3464` JSON.
- `is_format_of data_1270` (Feature table) is explicit.
- `documentation` can repeat; one link is a spec-ish CLI page, the other the
  output description.
- `file_extension` `json` is not exactly the label or an exact synonym, so the
  validator emits a style warning. That is acceptable here because the JSON
  parent already expresses the relation; treat it as a warning, not a blocker.
- The editorial note honestly records the lack of a formal schema — a reason a
  maintainer might still request changes.

## Format: MetaboLights MAF (`format_4073`, merged PR #942)

Why it is a good model: tabular/experiment-annotation format with two parents,
`documentation`, `file_extension`, `information_standard`, a comment, and an
optional `has_topic` on a format.

```xml
    <!-- http://edamontology.org/format_4073 -->

    <owl:Class rdf:about="http://edamontology.org/format_4073">
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_2330"/>
        <rdfs:subClassOf rdf:resource="http://edamontology.org/format_3167"/>
        <rdfs:subClassOf>
            <owl:Restriction>
                <owl:onProperty rdf:resource="http://edamontology.org/has_topic"/>
                <owl:someValuesFrom rdf:resource="http://edamontology.org/topic_3172"/>
            </owl:Restriction>
        </rdfs:subClassOf>
        <created_in>1.26</created_in>
        <documentation rdf:resource="https://ebi-metabolights.github.io/guides/MAF"/>
        <file_extension>tsv</file_extension>
        <information_standard rdf:resource="https://github.com/MSI-Metabolomics-Standards-Initiative/CIMR"/>
        <oboInOwl:created_by>jonathan-hunter</oboInOwl:created_by>
        <oboInOwl:creation_date>2026-02-11</oboInOwl:creation_date>
        <oboInOwl:hasDefinition>MetaboLights MAF (Metabolite Annotation File) is a tab-separated file format used to report metabolites identified or annotated in a metabolomics study, including compound identifiers, chemical structure representations, mass-to-charge ratios, retention times, and per-sample quantitative measurements.</oboInOwl:hasDefinition>
        <oboInOwl:hasExactSynonym>Metabolite Annotation File format</oboInOwl:hasExactSynonym>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/bio"/>
        <oboInOwl:inSubset rdf:resource="http://edamontology.org/formats"/>
        <rdfs:comment>The MAF format is used by the MetaboLights repository as a companion to ISA-Tab metadata, and follows the Metabolomics Standards Initiative reporting guidelines.</rdfs:comment>
        <rdfs:label>MetaboLights MAF</rdfs:label>
    </owl:Class>
```

Points to copy:

- `format_2330` Textual + `format_3167` Experiment annotation.
- `has_topic` is allowed on formats in live EDAM even though the old rules list
  it only for Operation/Data.
- `information_standard` points to the CIMR standard.
- The comment carries the repository/standards context that does not belong in
  the definition.

## What a PR actually changes

A typical one-concept PR diff is tiny:

1. `<next_id>` bumped by one (and `<oboLegacy:date>` updated).
2. One `owl:Class` block inserted at the end of the branch section.
3. Nothing else.

Example: PR #961 changes `next_id` 4076 → 4077 and inserts `format_4076` before
`<!-- http://edamontology.org/operation_0004 -->`.

Maintainers may **renumber and edit** on merge. PR #942 proposed
`operation_4061` and `format_4062`; `main` now has `operation_4074` and
`format_4073`, with polished definitions and comments. Do not treat the PR
number or the ID you proposed as final.
