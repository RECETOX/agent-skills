# EDAM vocabulary and IRIs

Fixed IRIs, predicates and cross-reference patterns used by `EDAM_dev.owl`.
Everything here is taken from the live file (2026-12-11) and merged PRs, so you
do not need to query the ontology to look up a predicate.

## Namespace prefixes

| Prefix | IRI |
|---|---|
| (default) | `http://edamontology.org/` |
| `rdf` | `http://www.w3.org/1999/02/22-rdf-syntax-ns#` |
| `rdfs` | `http://www.w3.org/2000/01/rdf-schema#` |
| `owl` | `http://www.w3.org/2002/07/owl#` |
| `xsd` | `http://www.w3.org/2001/XMLSchema#` |
| `skos` | `http://www.w3.org/2004/02/skos/core#` |
| `oboInOwl` | `http://www.geneontology.org/formats/oboInOwl#` |
| `oboLegacy` | `http://purl.obolibrary.org/obo/` |
| `dc` | `http://purl.org/dc/elements/1.1/` |
| `dcterms` | `http://purl.org/dc/terms/` |
| `doap` | `http://usefulinc.com/ns/doap#` |
| `foaf` | `http://xmlns.com/foaf/0.1/` |

## EDAM object properties

| Property | IRI | Allowed subject → object | Use on new terms |
|---|---|---|---|
| `has_input` | `http://edamontology.org/has_input` | Operation → Data | yes, when not inherited |
| `has_output` | `http://edamontology.org/has_output` | Operation → Data | yes, when not inherited |
| `has_topic` | `http://edamontology.org/has_topic` | Operation/Data → Topic (also used on formats) | yes |
| `is_format_of` | `http://edamontology.org/is_format_of` | Format → Data | yes, when not inherited |
| `is_identifier_of` | `http://edamontology.org/is_identifier_of` | Identifier → Data | yes, when not inherited |
| `has_format` | `http://edamontology.org/has_format` | resource → Format | no |
| `has_function` | `http://edamontology.org/has_function` | resource → Operation | no |
| `has_identifier` | `http://edamontology.org/has_identifier` | data → Identifier | no |
| `is_function_of` | `http://edamontology.org/is_function_of` | Operation → resource | no |
| `is_input_of` | `http://edamontology.org/is_input_of` | Data → Operation | no |
| `is_output_of` | `http://edamontology.org/is_output_of` | Data → Operation | no |
| `is_topic_of` | `http://edamontology.org/is_topic_of` | Topic → resource | no |

For new concepts, only the five forward relations above are needed. The
inverses are maintained for querying; do not add them by hand.

## EDAM annotation properties (new-concept relevant)

| Property | IRI | Value | Notes |
|---|---|---|---|
| `created_in` | `http://edamontology.org/created_in` | version string | current dev version, e.g. `1.26` |
| `related_term` | `http://edamontology.org/related_term` | text | search terms, usually on Topics/Data/Operations |
| `notRecommendedForAnnotation` | `http://edamontology.org/notRecommendedForAnnotation` | `true` / `false` | placeholders only |
| `regex` | `http://edamontology.org/regex` | text | Identifier instance syntax |
| `documentation` | `http://edamontology.org/documentation` | URL (`rdf:resource`) | Format specification/documentation; can repeat |
| `citation` | `http://edamontology.org/citation` | URL/DOI (`rdf:resource`) | Format publication |
| `example` | `http://edamontology.org/example` | URL (`rdf:resource`) | Format example; can repeat |
| `file_extension` | `http://edamontology.org/file_extension` | text | lowercase, no leading dot; one element per extension |
| `information_standard` | `http://edamontology.org/information_standard` | URL or text | Format standard |
| `ontology_used` | `http://edamontology.org/ontology_used` | URL or text | ontology used inside a Format |
| `organisation` | `http://edamontology.org/organisation` | URL (`rdf:resource`) | Format governing organisation |
| `repository` | `http://edamontology.org/repository` | URL (`rdf:resource`) | Format source repository |
| `media_type` | `http://edamontology.org/media_type` | URL (`rdf:resource`) | IANA media type |

## oboInOwl predicates

| Predicate | IRI | Use |
|---|---|---|
| `hasDefinition` | `http://www.geneontology.org/formats/oboInOwl#hasDefinition` | required definition |
| `hasExactSynonym` | `.../oboInOwl#hasExactSynonym` | same-meaning synonym |
| `hasNarrowSynonym` | `.../oboInOwl#hasNarrowSynonym` | specialisation; forbidden on Format |
| `hasBroadSynonym` | `.../oboInOwl#hasBroadSynonym` | generalisation; forbidden on Format |
| `hasRelatedSynonym` | `.../oboInOwl#hasRelatedSynonym` | related but non-equivalent |
| `inSubset` | `.../oboInOwl#inSubset` | subset membership (`rdf:resource`) |
| `created_by` | `.../oboInOwl#created_by` | GitHub handle |
| `creation_date` | `.../oboInOwl#creation_date` | `YYYY-MM-DD` or ISO datetime |
| `savedBy` | `.../oboInOwl#savedBy` | maintainer/date note |
| `hasDbXref` | `.../oboInOwl#hasDbXref` | **legacy — do not add**; use `skos:*Match` |
| `hasHumanReadableId` | `.../oboInOwl#hasHumanReadableId` | **derived — do not add** |
| `hasAlternativeId` | `.../oboInOwl#hasAlternativeId` | old IDs only |
| `replacedBy` | `.../oboInOwl#replacedBy` | deprecation only |
| `consider` | `.../oboInOwl#consider` | deprecation only |
| `comment` | `.../oboInOwl#comment` | legacy; use `rdfs:comment` |

## RDFS / OWL / SKOS / DC predicates

| Predicate | IRI | Use |
|---|---|---|
| `rdfs:label` | `http://www.w3.org/2000/01/rdf-schema#label` | primary label |
| `rdfs:subClassOf` | `http://www.w3.org/2000/01/rdf-schema#subClassOf` | parent / `owl:Restriction` |
| `rdfs:comment` | `http://www.w3.org/2000/01/rdf-schema#comment` | comment |
| `rdfs:seeAlso` | `http://www.w3.org/2000/01/rdf-schema#seeAlso` | Wikipedia/DOI/filext/general URL |
| `owl:Restriction` | `http://www.w3.org/2002/07/owl#Restriction` | relation wrapper |
| `owl:onProperty` | `http://www.w3.org/2002/07/owl#onProperty` | relation property |
| `owl:someValuesFrom` | `http://www.w3.org/2002/07/owl#someValuesFrom` | relation target |
| `owl:deprecated` | `http://www.w3.org/2002/07/owl#deprecated` | deprecation only |
| `owl:disjointWith` | `http://www.w3.org/2002/07/owl#disjointWith` | rare logical axiom |
| `skos:exactMatch` | `http://www.w3.org/2004/02/skos/core#exactMatch` | same external concept |
| `skos:closeMatch` | `http://www.w3.org/2004/02/skos/core#closeMatch` | close, not exact |
| `skos:broadMatch` | `http://www.w3.org/2004/02/skos/core#broadMatch` | external concept is broader |
| `skos:narrowMatch` | `http://www.w3.org/2004/02/skos/core#narrowMatch` | external concept is narrower |
| `skos:relatedMatch` | `http://www.w3.org/2004/02/skos/core#relatedMatch` | associative external link |
| `skos:related` | `http://www.w3.org/2004/02/skos/core#related` | associative **internal** EDAM link |
| `skos:editorialNote` | `http://www.w3.org/2004/02/skos/core#editorialNote` | TODO/open question |
| `dc:creator` | `http://purl.org/dc/elements/1.1/creator` | ontology header only |
| `dc:contributor` | `http://purl.org/dc/elements/1.1/contributor` | ontology header only |
| `dc:title` | `http://purl.org/dc/elements/1.1/title` | ontology header only |
| `dc:format` | `http://purl.org/dc/elements/1.1/format` | ontology header only |
| `dcterms:license` | `http://purl.org/dc/terms/license` | ontology header only |
| `doap:Version` | `http://usefulinc.com/ns/doap#Version` | ontology header only |
| `foaf:page` | `http://xmlns.com/foaf/0.1/page` | ontology header only |
| `foaf:logo` | `http://xmlns.com/foaf/0.1/logo` | ontology header only |

## SKOS mapping semantics

| Predicate | Meaning | Typical use |
|---|---|---|
| `exactMatch` | same concept, interchangeable | Wikidata item for the same thing; FAIRsharing record; MeSH descriptor |
| `closeMatch` | close but not exactly the same | overlapping OBO class |
| `broadMatch` | the external concept is broader than the EDAM concept | Wikidata class, umbrella term |
| `narrowMatch` | the external concept is narrower | specific subtype in another ontology |
| `relatedMatch` | associative, not hierarchical | MeSH topic, related Wikidata item |
| `related` | internal EDAM association | link to another EDAM format/concept |

Rules:

- Wikipedia, DOIs, filext and general pages → `rdfs:seeAlso`, **never**
  `skos:exactMatch`.
- IANA media types → `media_type`, not `skos:exactMatch`.
- Publication DOI for a Format → `citation`; DOI for a Topic/Operation/Data →
  `rdfs:seeAlso`.
- Do not invent a Wikidata QID. Only add one you have verified.

## External cross-reference URL patterns

| Source | URL pattern | Preferred predicate |
|---|---|---|
| Wikidata | `https://www.wikidata.org/wiki/Q123` | `skos:exactMatch` (or close/related) |
| MeSH | `https://id.nlm.nih.gov/mesh/D000001` | `skos:exactMatch` / `relatedMatch` |
| FAIRsharing | `https://doi.org/10.25504/FAIRsharing.xxxxx` | `skos:exactMatch` |
| Wikipedia | `https://en.wikipedia.org/wiki/Page_name` | `rdfs:seeAlso` |
| DOI | `https://doi.org/10.xxxx/...` | `rdfs:seeAlso` (or `citation` for Format) |
| IANA media type | `https://www.iana.org/assignments/media-types/type/subtype` | `media_type` |
| filext | `http://filext.com/file-extension/EXT` | `rdfs:seeAlso` |
| OBO ontology class | `http://purl.obolibrary.org/obo/XXXX_0000000` | `skos:exactMatch` / close/broad/narrow/related |
| BioPortal | `http://purl.bioontology.org/ontology/ABBR/ID` | `skos:*Match` |
| SIO | `http://semanticscience.org/resource/SIO_000000` | `skos:*Match` |
| EDAM internal | `http://edamontology.org/<branch>_<n>` | `skos:related` (rare) |

Legacy forms such as `http://id.nlm.nih.gov/mesh/...` and
`http://doi.org/...` exist in older concepts; prefer `https://` for new ones.

## Controlled values

| Field | Allowed / current value |
|---|---|
| `created_in` | `1.26` (current dev version; no `dev`) |
| `doap:Version` | `dev(1.26)` |
| `inSubset` | `http://edamontology.org/bio`, `/topics`, `/operations`, `/data`, `/formats`, `/identifiers`, `/events`, `/obsolete`, `/properties` |
| `notRecommendedForAnnotation` | `true` (placeholders) |
| `owl:deprecated` | `true` (deprecation) |
| `file_extension` | lowercase; no leading dot; dots inside are acceptable (`mhd.json`) |
| `media_type` | IANA URL |
| `regex` | XML-escape `&`, `<`, `>` as `&amp;`, `&lt;`, `&gt;` |
| `creation_date` | `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ` |

## Do not use on a new concept

- `oboInOwl:hasDbXref` → use `skos:*Match`.
- `oboInOwl:hasHumanReadableId` → derived by tooling.
- `oboInOwl:hasAlternativeId` → only when managing old IDs.
- `oboInOwl:comment` → use `rdfs:comment`.
- `rdf:datatype` on string annotations → plain literals only.
- `edam:created_by` (without `oboInOwl`) → use `oboInOwl:created_by`.
- `edam:oldParent`, `oldRelated`, `obsolete_since`, `replacedBy`, `consider`,
  `deprecation_comment`, `is_deprecation_candidate` → deprecation only.
- `edam:thematic_editor`, `comment_handle`, `refactor_comment`,
  `is_refactor_candidate`, `isdebtag` → maintenance/legacy only.
- `edam:notRecommendedForAnnotation` on a concrete concept → leave it off.

## Appendix: predicates observed on `owl:Class` (snapshot)

Counts are from `EDAM_dev.owl` on 2026-12-11 and are useful for spotting
legacy patterns, not as a target.

| Predicate | Count | Category |
|---|---|---|
| `oboInOwl:inSubset` | 6583 | subset |
| `rdfs:subClassOf` | 5247 | hierarchy |
| `edam:created_in` | 3538 | provenance |
| `oboInOwl:hasDefinition` | 3538 | definition |
| `rdfs:label` | 3538 | label |
| `oboInOwl:hasExactSynonym` | 1510 | synonym |
| `edam:oldParent` | 1138 | deprecation |
| `owl:deprecated` | 1120 | deprecation |
| `edam:obsolete_since` | 1119 | deprecation |
| `oboInOwl:hasNarrowSynonym` | 1104 | synonym |
| `oboInOwl:consider` | 831 | deprecation |
| `rdfs:comment` | 771 | comment |
| `rdfs:seeAlso` | 566 | xref |
| `oboInOwl:hasDbXref` | 425 | legacy xref |
| `oboInOwl:replacedBy` | 343 | deprecation |
| `edam:documentation` | 309 | format |
| `oboInOwl:hasHumanReadableId` | 250 | legacy |
| `edam:notRecommendedForAnnotation` | 206 | control |
| `edam:isdebtag` | 129 | legacy |
| `edam:file_extension` | 118 | format |
| `edam:regex` | 107 | identifier |
| `oboInOwl:hasBroadSynonym` | 62 | synonym |
| `edam:related_term` | 57 | search |
| `edam:example` | 56 | format |
| `oboInOwl:hasRelatedSynonym` | 45 | synonym |
| `oboInOwl:savedBy` | 44 | provenance |
| `skos:exactMatch` | 42 | xref |
| `edam:deprecation_comment` | 38 | deprecation |
| `edam:citation` | 38 | format |
| `oboInOwl:creation_date` | 31 | provenance |
| `skos:relatedMatch` | 30 | xref |
| `oboInOwl:created_by` | 28 | provenance |
| `edam:organisation` | 28 | format |
| `skos:broadMatch` | 20 | xref |
| `skos:editorialNote` | 19 | note |
| `edam:ontology_used` | 19 | format |
| `edam:media_type` | 19 | format |
| `edam:repository` | 19 | format |
| `owl:disjointWith` | 14 | logic |
| `skos:closeMatch` | 8 | xref |
| `skos:narrowMatch` | 7 | xref |
| `oboInOwl:hasAlternativeId` | 7 | legacy |
| `edam:is_deprecation_candidate` | 5 | control |
| `edam:information_standard` | 5 | format |
| `skos:related` | 2 | xref |
| `edam:created_by` | 1 | legacy |
| `edam:comment_handle` | 1 | legacy |
| `edam:is_refactor_candidate` | 1 | maintenance |
| `edam:refactor_comment` | 1 | maintenance |
| `edam:obsolete` | 1 | deprecation |
