# EDAM parent options

Snapshot of `EDAM_dev.owl` on `main` (2026-12-11). IRIs are shown without the
`http://edamontology.org/` prefix; add it in XML, e.g.
`rdf:resource="http://edamontology.org/topic_0605"`.

These lists cover tier 1 plus the Format and Identifier placeholder layers.
Use them to shortlist a parent, then verify with:

```bash
python3 scripts/edam_term.py search "<term>" --branch topic
python3 scripts/edam_term.py show topic_0605
```

## Topic

Topics are broad. Pick **one** parent; a second is allowed only in the
strongest cases (Biochemistry under Biology and Chemistry is the canonical
example). If the best match is a tier-2 topic, use `search` to find it.

| IRI | Label |
|---|---|
| `topic_0605` | Informatics |
| `topic_3068` | Literature and language |
| `topic_3071` | Data management |
| `topic_3077` | Data acquisition |
| `topic_3314` | Chemistry |
| `topic_3315` | Mathematics |
| `topic_3316` | Computer science |
| `topic_3318` | Physics |
| `topic_3678` | Experimental design and studies |
| `topic_3855` | Environmental sciences |
| `topic_4010` | Open science |
| `topic_4019` | Biosciences |

## Operation

Tier 1 operations are broad placeholders. Prefer a more specific operation
found with `search`; a tier-1 operation may be added as a second parent only
when the specific parent does not already subsume it.

| IRI | Label |
|---|---|
| `operation_0226` | Annotation |
| `operation_0227` | Indexing |
| `operation_0337` | Visualisation |
| `operation_2409` | Data handling |
| `operation_2423` | Prediction and recognition |
| `operation_2424` | Comparison |
| `operation_2425` | Optimisation and refinement |
| `operation_2426` | Modelling and simulation |
| `operation_2428` | Validation |
| `operation_2429` | Mapping |
| `operation_2430` | Design |
| `operation_2928` | Alignment |
| `operation_2945` | Data analysis |
| `operation_2990` | Classification |
| `operation_3429` | Generation |
| `operation_3432` | Clustering |
| `operation_3434` | Conversion |
| `operation_3438` | Calculation |
| `operation_3465` | Correlation |
| `operation_3760` | Service management |
| `operation_3799` | Quantification |
| `operation_4042` | Data management planning |

## Data

Data has **exactly one** parent. The tier-1 concepts below are broad; most new
data types belong under a narrower existing data concept found with `search`.

| IRI | Label |
|---|---|
| `data_0842` | Identifier |
| `data_0850` | Sequence set |
| `data_0860` | Sequence signature data |
| `data_0883` | Structure |
| `data_0889` | Structural profile |
| `data_0914` | Codon usage data |
| `data_0950` | Mathematical model |
| `data_0955` | Data index |
| `data_0968` | Keyword |
| `data_1255` | Sequence features |
| `data_1274` | Map |
| `data_1352` | Regular expression |
| `data_1772` | Score |
| `data_1916` | Alignment |
| `data_2012` | Sequence coordinates |
| `data_2019` | Map data |
| `data_2042` | Evidence |
| `data_2044` | Sequence |
| `data_2048` | Report |
| `data_2080` | Database search results |
| `data_2082` | Matrix |
| `data_2087` | Molecular property |
| `data_2093` | Data reference |
| `data_2353` | Ontology data |
| `data_2523` | Phylogenetic data |
| `data_2526` | Text data |
| `data_2534` | Sequence attribute |
| `data_2589` | Hierarchy |
| `data_2600` | Pathway or network |
| `data_2603` | Expression data |
| `data_2884` | Plot |
| `data_2914` | Sequence features metadata |
| `data_2968` | Image |
| `data_2978` | Reaction data |
| `data_3028` | Taxonomy |
| `data_3108` | Experimental measurement |
| `data_3483` | Spectrum |
| `data_3498` | Sequence variations |
| `data_3669` | Learning material |
| `data_3707` | Biodiversity data |
| `data_3736` | Ecological data |
| `data_3753` | Over-representation data |
| `data_3786` | Query script |
| `data_3842` | Molecular simulation data |
| `data_3869` | Simulation |
| `data_4040` | Data management plan |

## Identifier

Identifier concepts use the `data_` prefix but are a distinct branch. They have
**two parents**:

1. a basic type: `data_2091` Accession or `data_2099` Name (and, only when the
   identifier is reused for fundamentally different data types served by one
   database, `data_2109` Identifier (hybrid)); and
2. a type-of-entity parent under `data_0976` Identifier (by type of entity).

The type-of-entity parent mirrors the Data branch. Pick the closest one below;
if none fits, propose a new type-of-entity placeholder *and* the concrete data
concept it mirrors, or discuss with the EDAM maintainers first.

### Identifier roots

| IRI | Label |
|---|---|
| `data_0842` | Identifier |
| `data_2091` | Accession |
| `data_2099` | Name |
| `data_2109` | Identifier (hybrid) |
| `data_0976` | Identifier (by type of entity) |

### Identifier (by type of entity)

| IRI | Label |
|---|---|
| `data_1073` | Amino acid index ID |
| `data_1088` | Article ID |
| `data_0983` | Atom ID |
| `data_1085` | Biological model ID |
| `data_2587` | Blot ID |
| `data_2633` | Book ID |
| `data_2596` | Catalogue ID |
| `data_2655` | Cell type identifier |
| `data_2111` | Codon usage table ID |
| `data_1084` | Data resource definition ID |
| `data_1048` | Database ID |
| `data_3667` | Disease identifier |
| `data_1079` | Electron microscopy model ID |
| `data_1078` | Experiment annotation ID |
| `data_3358` | Format identifier |
| `data_2790` | Gel ID |
| `data_1080` | Gene expression report ID |
| `data_1025` | Gene identifier |
| `data_2127` | Genetic code identifier |
| `data_2749` | Genome identifier |
| `data_1081` | Genotype and phenotype annotation ID |
| `data_2382` | Genotype experiment ID |
| `data_2098` | Job identifier |
| `data_1893` | Locus ID |
| `data_2117` | Map identifier |
| `data_3036` | Matrix identifier |
| `data_2630` | Mobile genetic element ID |
| `data_2110` | Molecular property identifier |
| `data_0982` | Molecule identifier |
| `data_2538` | Mutation identifier |
| `data_3025` | Ontology concept identifier |
| `data_2338` | Ontology identifier |
| `data_2795` | ORF identifier |
| `data_1869` | Organism identifier |
| `data_1082` | Pathway or network identifier |
| `data_2118` | Person identifier |
| `data_1068` | Phylogenetic tree ID |
| `data_2727` | Promoter ID |
| `data_1038` | Protein domain ID |
| `data_1075` | Protein family identifier |
| `data_1074` | Protein interaction ID |
| `data_2618` | Protein modification ID |
| `data_2638` | PubChem bioassay ID |
| `data_2108` | Reaction ID |
| `data_2355` | RNA family identifier |
| `data_3273` | Sample ID |
| `data_1066` | Sequence alignment ID |
| `data_3034` | Sequence feature identifier |
| `data_1063` | Sequence identifier |
| `data_1114` | Sequence motif identifier |
| `data_1115` | Sequence profile ID |
| `data_1064` | Sequence set ID |
| `data_2294` | Sequence variation ID |
| `data_2373` | Spot ID |
| `data_2779` | Stock number |
| `data_1071` | Structural (3D) profile ID |
| `data_1072` | Structure alignment ID |
| `data_3035` | Structure identifier |
| `data_0977` | Tool identifier |
| `data_1077` | Transcription factor identifier |
| `data_2785` | Virus identifier |
| `data_1083` | Workflow ID |

## Format

A new format normally has **two parents**:

1. a basic type (below), or `format_3475` TSV / `format_3751` DSV for
   delimited/tabular formats; and
2. a type-of-data parent under `format_2350` Format (by type of data).

Variants of an existing format may instead have a single parent (the format
they specialise). Do **not** add a new child of `format_2350` unless a concrete
format descends from it.

### Format basic types

| IRI | Label |
|---|---|
| `format_2330` | Textual format |
| `format_2333` | Binary format |
| `format_2332` | XML |
| `format_2331` | HTML |
| `format_3464` | JSON |
| `format_2376` | RDF format |
| `format_3750` | YAML |

### Tabular convenience parents

| IRI | Label |
|---|---|
| `format_3475` | TSV |
| `format_3751` | DSV |

### Format (by type of data)

| IRI | Label |
|---|---|
| `format_1921` | Alignment format |
| `format_3780` | Annotated text format |
| `format_2020` | Article format |
| `format_2848` | Bibliographic reference format |
| `format_3706` | Biodiversity data format |
| `format_2013` | Biological pathway or network format |
| `format_3166` | Biological pathway or network report format |
| `format_2030` | Chemical data format |
| `format_2035` | Chemical formula format |
| `format_3326` | Data index format |
| `format_2066` | Database hits (sequence) format |
| `format_2074` | Dirichlet distribution format |
| `format_3507` | Document format |
| `format_2027` | Enzyme kinetics report format |
| `format_3167` | Experiment annotation format |
| `format_3884` | FF parameter format |
| `format_2031` | Gene annotation format |
| `format_2058` | Gene expression report format |
| `format_3617` | Graph format |
| `format_2075` | HMM emission and transition counts format |
| `format_3547` | Image format |
| `format_3287` | Individual genetic data format |
| `format_3748` | Linked data format |
| `format_2060` | Map format |
| `format_3245` | Mass spectrometry data format |
| `format_3033` | Matrix format |
| `format_3841` | NLP format |
| `format_3824` | NMR data format |
| `format_2061` | Nucleic acid features (primers) format |
| `format_2158` | Nucleic acid features (restriction sites) format |
| `format_2195` | Ontology format |
| `format_2036` | Phylogenetic character data format |
| `format_2006` | Phylogenetic tree format |
| `format_2049` | Phylogenetic tree report (tree distances) format |
| `format_3097` | Protein domain classification format |
| `format_2052` | Protein family report format |
| `format_2054` | Protein interaction format |
| `format_2062` | Protein report format |
| `format_2077` | Protein secondary structure format |
| `format_2065` | Protein structure report (quality evaluation) format |
| `format_3787` | Query language |
| `format_3828` | Raw microarray data format |
| `format_2571` | Raw sequence format |
| `format_3865` | RNA annotation format |
| `format_2076` | RNA secondary structure format |
| `format_2055` | Sequence assembly format |
| `format_2170` | Sequence cluster format |
| `format_2067` | Sequence distance matrix format |
| `format_1920` | Sequence feature annotation format |
| `format_2155` | Sequence features (repeats) format |
| `format_2068` | Sequence motif format |
| `format_2069` | Sequence profile format |
| `format_3606` | Sequence quality report format (text) |
| `format_2078` | Sequence range format |
| `format_1919` | Sequence record format |
| `format_2921` | Sequence variation annotation format |
| `format_2014` | Sequence-profile alignment format |
| `format_2033` | Tertiary structure format |
| `format_2021` | Text mining report format |
| `format_3879` | Topology format |
| `format_3866` | Trajectory format |
| `format_2032` | Workflow format |
