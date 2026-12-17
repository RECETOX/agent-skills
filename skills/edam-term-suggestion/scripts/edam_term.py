#!/usr/bin/env python3
"""Search EDAM_dev.owl and validate proposed EDAM concept blocks.

Examples:
    python3 edam_term.py search "compound identification"
    python3 edam_term.py search "spectrum" --branch format
    python3 edam_term.py show topic_4065
    python3 edam_term.py next-id
    python3 edam_term.py validate proposal.owl
    python3 edam_term.py validate modified_EDAM_dev.owl --all

The ontology is downloaded from edamontology/edamontology main on first use and
cached under ~/.cache/edam-term/. Set EDAM_DEV_OWL or pass --ontology to use a
local file. The script uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
OWL = "{http://www.w3.org/2002/07/owl#}"
XSD = "{http://www.w3.org/2001/XMLSchema#}"
SKOS = "{http://www.w3.org/2004/02/skos/core#}"
OBO = "{http://www.geneontology.org/formats/oboInOwl#}"
EDAM = "{http://edamontology.org/}"
DOAP = "{http://usefulinc.com/ns/doap#}"

EDAM_NS = "http://edamontology.org/"
DEFAULT_URL = (
    "https://raw.githubusercontent.com/edamontology/edamontology/main/EDAM_dev.owl"
)

NAMESPACES = """<rdf:RDF
    xmlns=\"http://edamontology.org/\"
    xmlns:edam=\"http://edamontology.org/\"
    xmlns:rdf=\"http://www.w3.org/1999/02/22-rdf-syntax-ns#\"
    xmlns:rdfs=\"http://www.w3.org/2000/01/rdf-schema#\"
    xmlns:owl=\"http://www.w3.org/2002/07/owl#\"
    xmlns:xsd=\"http://www.w3.org/2001/XMLSchema#\"
    xmlns:skos=\"http://www.w3.org/2004/02/skos/core#\"
    xmlns:oboInOwl=\"http://www.geneontology.org/formats/oboInOwl#\"
    xmlns:dc=\"http://purl.org/dc/elements/1.1/\"
    xmlns:dcterms=\"http://purl.org/dc/terms/\"
    xmlns:doap=\"http://usefulinc.com/ns/doap#\"
    xmlns:foaf=\"http://xmlns.com/foaf/0.1/\"
    xmlns:oboLegacy=\"http://purl.obolibrary.org/obo/\">"""

BRANCH_SUBSET = {
    "topic": {"topics"},
    "operation": {"operations"},
    "data": {"data"},
    "identifier": {"data", "identifiers"},
    "format": {"formats"},
}

BASIC_FORMAT_PARENTS = {
    "format_2330",
    "format_2331",
    "format_2332",
    "format_2333",
    "format_3464",
    "format_2376",
    "format_3750",
    "format_3475",
    "format_3751",
}

IDENTIFIER_BASIC = {"data_2091", "data_2099", "data_2109"}
IDENTIFIER_ROOTS = {"data_0842", "data_2091", "data_2099", "data_2109", "data_0976"}

AMERICANISMS = {
    "analyze": "analyse",
    "analyzes": "analyses",
    "analyzed": "analysed",
    "analyzing": "analysing",
    "characterize": "characterise",
    "characterizes": "characterises",
    "characterized": "characterised",
    "characterizing": "characterising",
    "organize": "organise",
    "organizes": "organises",
    "organized": "organised",
    "organizing": "organising",
    "standardize": "standardise",
    "standardizes": "standardises",
    "standardized": "standardised",
    "standardizing": "standardising",
    "normalize": "normalise",
    "normalizes": "normalises",
    "normalized": "normalised",
    "normalizing": "normalising",
    "visualize": "visualise",
    "visualizes": "visualises",
    "visualized": "visualised",
    "visualizing": "visualising",
    "optimize": "optimise",
    "optimizes": "optimises",
    "optimized": "optimised",
    "optimizing": "optimising",
    "summarize": "summarise",
    "summarizes": "summarises",
    "summarized": "summarised",
    "summarizing": "summarising",
    "categorize": "categorise",
    "categorizes": "categorises",
    "categorized": "categorised",
    "categorizing": "categorising",
    "prioritize": "prioritise",
    "prioritizes": "prioritises",
    "prioritized": "prioritised",
    "prioritizing": "prioritising",
    "minimize": "minimise",
    "minimizes": "minimises",
    "minimized": "minimised",
    "minimizing": "minimising",
    "maximize": "maximise",
    "maximizes": "maximises",
    "maximized": "maximised",
    "maximizing": "maximising",
    "utilize": "utilise",
    "utilizes": "utilises",
    "utilized": "utilised",
    "utilizing": "utilising",
    "modeling": "modelling",
    "labeled": "labelled",
    "labeling": "labelling",
    "behavior": "behaviour",
    "behaviors": "behaviours",
    "color": "colour",
    "colors": "colours",
    "center": "centre",
    "centers": "centres",
    "license": "licence",
    "defense": "defence",
    "fiber": "fibre",
    "catalog": "catalogue",
    "dialog": "dialogue",
    "fulfill": "fulfil",
    "enroll": "enrol",
    "artifact": "artefact",
    "artifacts": "artefacts",
}


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #


def default_cache() -> Path:
    base = os.environ.get("XDG_CACHE_HOME")
    if base:
        return Path(base) / "edam-term" / "EDAM_dev.owl"
    return Path.home() / ".cache" / "edam-term" / "EDAM_dev.owl"


def resolve_ontology(path: str | None, refresh: bool = False) -> Path:
    if path:
        p = Path(path).expanduser()
        if not p.exists():
            raise SystemExit(f"ontology not found: {p}")
        return p
    env = os.environ.get("EDAM_DEV_OWL")
    if env:
        p = Path(env).expanduser()
        if p.exists():
            return p
    cache = default_cache()
    if cache.exists() and not refresh:
        return cache
    print(f"Downloading EDAM_dev.owl -> {cache}", file=sys.stderr)
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(".tmp")
    req = urllib.request.Request(
        DEFAULT_URL, headers={"User-Agent": "edam-term-suggestion/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            tmp.write_bytes(response.read())
        tmp.replace(cache)
    except Exception as exc:  # noqa: BLE001
        if tmp.exists():
            tmp.unlink()
        raise SystemExit(
            f"could not download ontology: {exc}\n"
            "Download EDAM_dev.owl manually and pass --ontology PATH, "
            "or set EDAM_DEV_OWL."
        )
    return cache


def local(uri: str) -> str:
    return uri.rsplit("/", 1)[-1] if uri else ""


def branch_from_uri(uri: str) -> str | None:
    name = local(uri)
    for prefix in ("topic", "operation", "format", "data"):
        if name.startswith(prefix + "_"):
            return prefix
    return None


def text_of(elem) -> str:
    return (elem.text or "").strip() if elem is not None else ""


def values_of(elem) -> list[tuple[str, str]]:
    """Return (kind, value) pairs for a predicate element."""
    out: list[tuple[str, str]] = []
    res = elem.get(RDF + "resource")
    if res:
        out.append(("resource", res))
    txt = text_of(elem)
    if txt:
        out.append(("text", txt))
    return out


def parse_concept(elem) -> dict:
    uri = elem.get(RDF + "about", "")
    c = {
        "uri": uri,
        "local": local(uri),
        "branch": branch_from_uri(uri),
        "label": "",
        "definition": "",
        "parents": [],
        "subsets": [],
        "synonyms": {"exact": [], "narrow": [], "broad": [], "related": []},
        "restrictions": [],
        "props": defaultdict(list),
        "element": elem,
    }
    for ch in elem:
        tag = ch.tag
        if tag == RDFS + "label":
            c["label"] = text_of(ch)
        elif tag == OBO + "hasDefinition":
            c["definition"] = text_of(ch)
        elif tag == RDFS + "subClassOf":
            res = ch.get(RDF + "resource")
            if res:
                c["parents"].append(res)
            else:
                restriction = ch.find(OWL + "Restriction")
                if restriction is None:
                    restriction = ch.find(".//" + OWL + "Restriction")
                if restriction is not None:
                    prop = restriction.find(OWL + "onProperty")
                    target = restriction.find(OWL + "someValuesFrom")
                    c["restrictions"].append(
                        (
                            prop.get(RDF + "resource") if prop is not None else None,
                            target.get(RDF + "resource") if target is not None else None,
                        )
                    )
        elif tag == OBO + "inSubset":
            res = ch.get(RDF + "resource")
            if res:
                subset = local(res)
                if "#" in subset:
                    subset = subset.split("#")[-1]
                c["subsets"].append(subset)
        elif tag == OBO + "hasExactSynonym":
            c["synonyms"]["exact"].append(text_of(ch))
        elif tag == OBO + "hasNarrowSynonym":
            c["synonyms"]["narrow"].append(text_of(ch))
        elif tag == OBO + "hasBroadSynonym":
            c["synonyms"]["broad"].append(text_of(ch))
        elif tag == OBO + "hasRelatedSynonym":
            c["synonyms"]["related"].append(text_of(ch))
        else:
            name = tag.split("}")[-1]
            for kind, value in values_of(ch):
                c["props"][name].append((kind, value))
    if c["branch"] == "data" and "identifiers" in c["subsets"]:
        c["branch"] = "identifier"
    return c


def header_info(root) -> dict:
    info = {"next_id": None, "version": None, "date": None}
    for elem in root:
        if elem.tag != OWL + "Ontology":
            continue
        nid = elem.find(EDAM + "next_id")
        if nid is not None and text_of(nid).isdigit():
            info["next_id"] = int(text_of(nid))
        ver = elem.find(DOAP + "Version")
        if ver is not None:
            info["version"] = text_of(ver)
        date = elem.find("{http://purl.obolibrary.org/obo/}date")
        if date is not None:
            info["date"] = text_of(date)
    return info


class Ontology:
    def __init__(self, root):
        self.root = root
        self.header = header_info(root)
        self.concepts: dict[str, dict] = {}
        self.label_index: dict[str, list[str]] = defaultdict(list)
        self.synonym_index: dict[str, list[str]] = defaultdict(list)
        self.children: dict[str, list[str]] = defaultdict(list)
        for elem in root:
            if elem.tag != OWL + "Class":
                continue
            c = parse_concept(elem)
            if not c["uri"]:
                continue
            self.concepts[c["uri"]] = c
            if c["label"]:
                self.label_index[c["label"].casefold()].append(c["uri"])
            for vals in c["synonyms"].values():
                for s in vals:
                    if s:
                        self.synonym_index[s.casefold()].append(c["uri"])
            for parent in c["parents"]:
                self.children[parent].append(c["uri"])
        self._desc_cache: dict[tuple[str, str], bool] = {}
        self._ancestor_rel_cache: dict[tuple[str, str], bool] = {}

    def label(self, uri: str) -> str:
        c = self.concepts.get(uri)
        return c["label"] if c else ""

    def is_identifier(self, uri: str) -> bool:
        c = self.concepts.get(uri)
        if not c:
            return False
        if "identifiers" in c["subsets"] or uri in IDENTIFIER_ROOTS:
            return True
        return any(
            self.descendant_of(uri, EDAM_NS + root)
            for root in ("data_0842", "data_0976", "data_2091", "data_2099", "data_2109")
        )

    def descendant_of(self, uri: str, ancestor: str) -> bool:
        key = (uri, ancestor)
        if key in self._desc_cache:
            return self._desc_cache[key]
        if uri == ancestor:
            self._desc_cache[key] = True
            return True
        c = self.concepts.get(uri)
        if not c:
            self._desc_cache[key] = False
            return False
        seen = set()
        stack = list(c["parents"])
        found = False
        while stack:
            p = stack.pop()
            if p == ancestor:
                found = True
                break
            if p in seen:
                continue
            seen.add(p)
            pc = self.concepts.get(p)
            if pc:
                stack.extend(pc["parents"])
        self._desc_cache[key] = found
        return found

    def ancestor_has_relation(self, parents: list[str], prop: str) -> bool:
        key = ("|".join(sorted(parents)), prop)
        if key in self._ancestor_rel_cache:
            return self._ancestor_rel_cache[key]
        seen = set()
        stack = list(parents)
        found = False
        while stack:
            p = stack.pop()
            if p in seen:
                continue
            seen.add(p)
            c = self.concepts.get(p)
            if not c:
                continue
            if any(rp and local(rp) == prop for rp, _ in c["restrictions"]):
                found = True
                break
            stack.extend(c["parents"])
        self._ancestor_rel_cache[key] = found
        return found

    def clone_with(self, concepts: list[dict]) -> Ontology:
        """Shallow clone plus extra concepts, so new parents/targets resolve."""
        clone = object.__new__(Ontology)
        clone.root = self.root
        clone.header = dict(self.header)
        clone.concepts = dict(self.concepts)
        clone.label_index = defaultdict(list, {k: list(v) for k, v in self.label_index.items()})
        clone.synonym_index = defaultdict(
            list, {k: list(v) for k, v in self.synonym_index.items()}
        )
        clone.children = defaultdict(list, {k: list(v) for k, v in self.children.items()})
        clone._desc_cache = {}
        clone._ancestor_rel_cache = {}
        for c in concepts:
            uri = c["uri"]
            if uri in clone.concepts:
                continue
            clone.concepts[uri] = c
            if c["label"]:
                clone.label_index[c["label"].casefold()].append(uri)
            for vals in c["synonyms"].values():
                for s in vals:
                    if s:
                        clone.synonym_index[s.casefold()].append(uri)
            for parent in c["parents"]:
                clone.children[parent].append(uri)
        return clone


def load_ontology(path: str | None, refresh: bool = False) -> Ontology:
    p = resolve_ontology(path, refresh=refresh)
    try:
        tree = ET.parse(p)
    except ET.ParseError as exc:
        raise SystemExit(f"could not parse {p}: {exc}")
    return Ontology(tree.getroot())


# --------------------------------------------------------------------------- #
# Search / show / next-id
# --------------------------------------------------------------------------- #


def score_concept(c: dict, query: str) -> int:
    q = query.casefold().strip()
    if not q:
        return 0
    tokens = [t for t in re.split(r"\s+", q) if t]
    label = c["label"].casefold()
    syns = [s.casefold() for vals in c["synonyms"].values() for s in vals if s]
    related = [
        value.casefold()
        for kind, value in c["props"].get("related_term", [])
        if kind == "text"
    ]
    definition = c["definition"].casefold()
    combined = " ".join([label, *syns, *related, definition])
    if any(t not in combined for t in tokens):
        return 0
    score = 1
    if label == q:
        score += 1000
    elif label.startswith(q):
        score += 700
    elif q in label:
        score += 500
    for s in syns:
        if s == q:
            score += 800
        elif s.startswith(q):
            score += 400
        elif q in s:
            score += 250
    if definition:
        score += 5 * sum(1 for t in tokens if t in definition)
    return score


def cmd_search(args) -> int:
    onto = load_ontology(args.ontology, refresh=args.refresh)
    branch = args.branch
    rows = []
    for c in onto.concepts.values():
        if branch and c["branch"] != branch:
            continue
        s = score_concept(c, args.query)
        if s:
            rows.append((s, c))
    rows.sort(key=lambda x: (-x[0], x[1]["label"].casefold(), x[1]["uri"]))
    if not rows:
        print(f"No concepts matched {args.query!r}.")
        return 0
    print(
        f"{len(rows)} match(es) for {args.query!r}"
        + (f" in branch {branch}" if branch else "")
        + f" (version {onto.header.get('version') or '?'}, next_id {onto.header.get('next_id') or '?'}):\n"
    )
    for _, c in rows[: args.limit]:
        parents = ", ".join(
            f"{local(p)} ({onto.label(p)})" if onto.label(p) else local(p)
            for p in c["parents"]
        )
        print(f"{c['local']:<20} {c['label']}  [{c['branch']}]")
        if parents:
            print(f"  parents: {parents}")
        if c["definition"]:
            d = re.sub(r"\s+", " ", c["definition"])
            print(f"  definition: {d[:220]}{'…' if len(d) > 220 else ''}")
        print()
    if len(rows) > args.limit:
        print(f"… {len(rows) - args.limit} more; raise --limit or narrow the query.")
    return 0


def resolve_uri(value: str) -> str:
    if value.startswith(("http://", "https://")):
        return value
    if re.fullmatch(r"(topic|operation|data|format)_\d+|topic_XXXX|operation_XXXX|data_XXXX|format_XXXX", value):
        return EDAM_NS + value
    return value


def cmd_show(args) -> int:
    onto = load_ontology(args.ontology, refresh=args.refresh)
    uri = resolve_uri(args.id)
    c = onto.concepts.get(uri)
    if c is None:
        # allow label lookup
        uris = onto.label_index.get(args.id.casefold(), [])
        hits = [onto.concepts[u] for u in uris if u in onto.concepts]
        if len(hits) == 1:
            c = hits[0]
        else:
            print(f"No concept {args.id!r}. Try: python3 edam_term.py search \"{args.id}\"")
            return 1
    print(f"URI:        {c['uri']}")
    print(f"ID:         {c['local']}")
    print(f"Label:      {c['label']}")
    print(f"Branch:     {c['branch']}")
    if c["definition"]:
        print(f"Definition: {c['definition']}")
    if c["parents"]:
        print("Parents:")
        for p in c["parents"]:
            print(f"  {local(p):<20} {onto.label(p)}")
    kids = onto.children.get(c["uri"], [])
    if kids:
        print("Children:")
        for k in sorted(kids, key=lambda u: onto.label(u).casefold()):
            print(f"  {local(k):<20} {onto.label(k)}")
    if c["subsets"]:
        print("Subsets:    " + ", ".join(c["subsets"]))
    for kind in ("exact", "narrow", "broad", "related"):
        vals = c["synonyms"][kind]
        if vals:
            print(f"{kind.capitalize()} synonyms: " + "; ".join(vals))
    if c["restrictions"]:
        print("Relations:")
        for prop, target in c["restrictions"]:
            prop_name = local(prop) if prop else "(missing onProperty)"
            if target:
                print(f"  {prop_name} -> {local(target):<20} {onto.label(target)}")
            else:
                print(f"  {prop_name} -> (missing someValuesFrom)")
    xrefs = []
    for name in ("exactMatch", "closeMatch", "broadMatch", "narrowMatch", "relatedMatch", "related", "seeAlso"):
        for _, value in c["props"].get(name, []):
            xrefs.append((name, value))
    if xrefs:
        print("Cross-references:")
        for name, value in xrefs:
            print(f"  {name}: {value}")
    interesting = [
        "created_in",
        "created_by",
        "creation_date",
        "savedBy",
        "documentation",
        "citation",
        "example",
        "file_extension",
        "information_standard",
        "ontology_used",
        "organisation",
        "repository",
        "media_type",
        "regex",
        "related_term",
        "editorialNote",
        "comment",
        "notRecommendedForAnnotation",
    ]
    shown = False
    for name in interesting:
        vals = c["props"].get(name, [])
        if not vals:
            continue
        if not shown:
            print("Properties:")
            shown = True
        rendered = [value for _, value in vals]
        print(f"  {name}: " + "; ".join(rendered))
    return 0


def cmd_next_id(args) -> int:
    onto = load_ontology(args.ontology, refresh=args.refresh)
    nums = []
    for uri in onto.concepts:
        m = re.search(r"_(\d+)$", uri)
        if m:
            nums.append((int(m.group(1)), uri))
    max_n, max_uri = max(nums) if nums else (0, "")
    nid = onto.header.get("next_id")
    print(f"version:        {onto.header.get('version') or '?'}")
    print(f"header next_id: {nid if nid is not None else '?'}")
    print(f"max used ID:    {max_n} ({max_uri})")
    if nid is not None:
        print(f"suggested IDs:  topic_{nid}, operation_{nid}, data_{nid}, format_{nid}")
        print(f"then bump <next_id> to {nid + 1} (one concept) or higher.")
    return 0


# --------------------------------------------------------------------------- #
# Validation
# --------------------------------------------------------------------------- #


class Findings:
    def __init__(self):
        self.items: list[tuple[str, str, str, str]] = []

    def add(self, severity: str, code: str, uri: str, message: str) -> None:
        self.items.append((severity, code, uri, message))

    def error(self, code: str, uri: str, message: str) -> None:
        self.add("ERROR", code, uri, message)

    def warn(self, code: str, uri: str, message: str) -> None:
        self.add("WARN", code, uri, message)

    def counts(self) -> Counter:
        return Counter(s for s, _, _, _ in self.items)

    def print(self, strict: bool = False) -> int:
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        self.items.sort(key=lambda x: (order.get(x[0], 9), x[2], x[1]))
        for severity, code, uri, message in self.items:
            print(f"{severity:<5} [{code}] {local(uri) or '(file)'}: {message}")
        counts = self.counts()
        print(
            f"\nSummary: {counts.get('ERROR', 0)} error(s), "
            f"{counts.get('WARN', 0)} warning(s), "
            f"{counts.get('INFO', 0)} info."
        )
        if counts.get("ERROR", 0) or (strict and counts.get("WARN", 0)):
            return 1
        return 0


def detect_americanisms(text: str) -> list[tuple[str, str]]:
    hits = []
    for m in re.finditer(r"\b[A-Za-z]+\b", text):
        word = m.group(0)
        low = word.casefold()
        if low in AMERICANISMS:
            hits.append((word, AMERICANISMS[low]))
    return hits


def check_text_style(label: str, definition: str, findings: Findings, uri: str) -> None:
    if label != label.strip():
        findings.warn("label-whitespace", uri, "label has leading/trailing whitespace")
    if label.endswith("."):
        findings.warn("label-period", uri, "label should not end with a period")
    if "  " in label:
        findings.warn("label-spaces", uri, "label contains double spaces")
    if definition:
        if len(definition) < 20:
            findings.warn("definition-short", uri, "definition is very short")
        if len(definition) > 600:
            findings.warn("definition-long", uri, "definition is >600 characters; aim for 1–2 sentences")
        sentences = len(re.findall(r"[.!?](\s|$)", definition))
        if sentences > 3:
            findings.warn("definition-sentences", uri, f"definition looks like {sentences} sentences; aim for 1–2")
        for word, brit in detect_americanisms(label + " " + definition):
            findings.warn("british-spelling", uri, f"use British spelling: {word!r} -> {brit!r}")
        if re.search(r"\b(this term|this concept|we propose|our tool)\b", definition, re.IGNORECASE):
            findings.warn("definition-meta", uri, "definition contains meta-language; state what the concept is")


def check_required(c: dict, findings: Findings, header: dict) -> None:
    uri = c["uri"]
    if not c["label"]:
        findings.error("missing-label", uri, "missing rdfs:label")
    if not c["definition"]:
        findings.error("missing-definition", uri, "missing oboInOwl:hasDefinition")
    created = c["props"].get("created_in", [])
    if not created:
        findings.error("missing-created-in", uri, "missing created_in")
    else:
        ver = ""
        for kind, value in created:
            if kind == "text":
                ver = value
                break
        current = header.get("version") or ""
        m = re.search(r"(\d+\.\d+)", current)
        if m and ver and ver != m.group(1):
            findings.warn(
                "created-in-version",
                uri,
                f"created_in is {ver!r}; current dev version is {m.group(1)!r}",
            )
    if not c["subsets"]:
        findings.error("missing-subset", uri, "missing oboInOwl:inSubset")
    else:
        need = BRANCH_SUBSET.get(c["branch"], set())
        missing = need - set(c["subsets"])
        if missing:
            findings.error(
                "branch-subset",
                uri,
                f"missing branch subset(s): {', '.join(sorted(missing))}",
            )
        if "bio" not in c["subsets"]:
            findings.warn("bio-subset", uri, "missing 'bio' subset (add unless intentionally non-bio)")
    if not c["parents"]:
        findings.error("missing-parent", uri, "missing rdfs:subClassOf parent")
    provenance = any(
        c["props"].get(k) for k in ("created_by", "creation_date", "savedBy")
    )
    if not provenance:
        findings.warn(
            "missing-provenance",
            uri,
            "no created_by/creation_date/savedBy; add at least created_by and creation_date",
        )
    dates = c["props"].get("creation_date", [])
    for kind, value in dates:
        if kind == "text" and not re.match(
            r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?Z?)?$", value
        ):
            findings.warn(
                "creation-date-format",
                uri,
                f"creation_date {value!r} is not YYYY-MM-DD or ISO datetime",
            )


def check_id(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    local_id = c["local"]
    m = re.search(r"_(\d+)$", local_id)
    if "XXXX" in local_id or not m:
        findings.warn(
            "placeholder-id",
            uri,
            "placeholder/non-numeric ID; assign <next_id> before opening a PR",
        )
        return
    n = int(m.group(1))
    if uri in onto.concepts:
        findings.error("duplicate-uri", uri, "URI already exists in EDAM_dev.owl")
        return
    nid = onto.header.get("next_id")
    if nid is not None:
        if n > nid:
            findings.error(
                "id-out-of-range",
                uri,
                f"ID {n} is above next_id {nid}; use {nid} and bump <next_id>",
            )
        elif n < nid:
            findings.warn(
                "id-below-next",
                uri,
                f"ID {n} is below next_id {nid}; new concepts normally use next_id (maintainers may renumber)",
            )


def check_duplicates(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    label = c["label"]
    if not label:
        return
    low = label.casefold()
    existing = [u for u in onto.label_index.get(low, []) if u != uri]
    same = [u for u in existing if onto.concepts.get(u, {}).get("branch") == c["branch"]]
    other = [u for u in existing if u not in same]
    if same:
        findings.error(
            "duplicate-label",
            uri,
            f"label already used in branch by {', '.join(local(u) for u in same)}",
        )
    elif other:
        findings.warn(
            "label-other-branch",
            uri,
            f"label also used in another branch: {', '.join(local(u) for u in other)}",
        )
    syn_hits = [u for u in onto.synonym_index.get(low, []) if u != uri]
    if syn_hits and not same:
        findings.warn(
            "label-is-synonym",
            uri,
            f"label already exists as a synonym of {', '.join(local(u) for u in syn_hits[:5])}",
        )
    seen = set()
    for kind in ("exact", "narrow", "broad", "related"):
        for s in c["synonyms"][kind]:
            key = s.casefold()
            if key == low:
                findings.warn("synonym-equals-label", uri, f"{kind} synonym repeats the label: {s!r}")
            if key in seen:
                findings.warn("duplicate-synonym", uri, f"synonym appears more than once: {s!r}")
            seen.add(key)
            if kind == "exact":
                hits = [
                    u
                    for u in onto.synonym_index.get(key, [])
                    if u != uri and onto.concepts.get(u, {}).get("branch") == c["branch"]
                ]
                if hits:
                    findings.warn(
                        "duplicate-synonym-existing",
                        uri,
                        f"exact synonym {s!r} already used by {', '.join(local(u) for u in hits[:5])}",
                    )


def check_parents(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    branch = c["branch"]
    parents = c["parents"]
    if not parents:
        return
    if branch == "data" and len(parents) > 1:
        findings.error("data-parent-count", uri, "Data concepts must have exactly one parent")
    if branch == "topic" and len(parents) > 2:
        findings.warn("topic-parent-count", uri, "Topic has more than two parents")
    if branch == "topic" and len(parents) == 2:
        findings.warn(
            "topic-two-parents",
            uri,
            "two Topic parents are only for exceptional cases; justify it",
        )
    if branch == "operation" and len(parents) > 2:
        findings.warn("operation-parent-count", uri, "Operation has more than two parents")
    if branch == "format" and len(parents) > 2:
        findings.warn("format-parent-count", uri, "Format has more than two parents")
    if branch == "identifier" and len(parents) < 2:
        findings.warn(
            "identifier-parent-count",
            uri,
            "Identifier normally has two parents: Accession/Name + type-of-entity",
        )
    for p in parents:
        pc = onto.concepts.get(p)
        if pc is None:
            findings.error("parent-missing", uri, f"parent {local(p)} not found in EDAM_dev.owl")
            continue
        if branch == "identifier":
            if not onto.is_identifier(p):
                findings.warn(
                    "identifier-parent-kind",
                    uri,
                    f"parent {local(p)} is not an identifier root/type-of-entity concept",
                )
        elif branch == "data":
            if pc["branch"] == "identifier":
                findings.error(
                    "data-parent-is-identifier",
                    uri,
                    f"Data parent {local(p)} is an Identifier; use a Data parent",
                )
            elif pc["branch"] != "data":
                findings.error(
                    "data-parent-branch",
                    uri,
                    f"Data parent {local(p)} is in branch {pc['branch']}",
                )
        elif branch == "topic" and pc["branch"] != "topic":
            findings.error("topic-parent-branch", uri, f"Topic parent {local(p)} is in branch {pc['branch']}")
        elif branch == "operation" and pc["branch"] != "operation":
            findings.error(
                "operation-parent-branch",
                uri,
                f"Operation parent {local(p)} is in branch {pc['branch']}",
            )
        elif branch == "format" and pc["branch"] != "format":
            findings.error("format-parent-branch", uri, f"Format parent {local(p)} is in branch {pc['branch']}")
    if branch == "identifier":
        has_basic = any(
            local(p) in IDENTIFIER_BASIC
            or onto.descendant_of(p, EDAM_NS + "data_2091")
            or onto.descendant_of(p, EDAM_NS + "data_2099")
            or onto.descendant_of(p, EDAM_NS + "data_2109")
            for p in parents
        )
        has_type = any(
            onto.descendant_of(p, EDAM_NS + "data_0976") and p != EDAM_NS + "data_0976"
            for p in parents
        )
        if not has_basic:
            findings.warn(
                "identifier-basic-parent",
                uri,
                "no basic-type parent (data_2091 Accession, data_2099 Name, or data_2109 Hybrid)",
            )
        if not has_type:
            findings.warn(
                "identifier-type-parent",
                uri,
                "no type-of-entity parent under data_0976",
            )
    if branch == "format" and len(parents) == 1:
        p = parents[0]
        if local(p) in BASIC_FORMAT_PARENTS:
            findings.warn(
                "format-single-basic-parent",
                uri,
                "single parent is only a basic type; formats normally also need a type-of-data parent",
            )


def check_relations(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    branch = c["branch"]
    explicit = set()
    for prop, target in c["restrictions"]:
        if not prop:
            findings.error("restriction-missing-property", uri, "owl:Restriction without owl:onProperty")
            continue
        name = local(prop)
        explicit.add(name)
        if not target:
            findings.error(
                "restriction-missing-target",
                uri,
                f"{name} restriction without owl:someValuesFrom",
            )
            continue
        tc = onto.concepts.get(target)
        if tc is None:
            findings.error("relation-target-missing", uri, f"{name} target {local(target)} not found")
            continue
        if name in ("has_input", "has_output"):
            if branch != "operation":
                findings.error("relation-domain", uri, f"{name} is only allowed on Operation, not {branch}")
            if tc["branch"] not in ("data", "identifier"):
                findings.error("relation-range", uri, f"{name} target {local(target)} is not Data")
            elif tc["branch"] == "identifier":
                findings.warn("relation-target-identifier", uri, f"{name} target {local(target)} is an Identifier")
        elif name == "has_topic":
            if branch == "topic":
                findings.error("relation-domain", uri, "has_topic is not allowed on Topic")
            if tc["branch"] != "topic":
                findings.error("relation-range", uri, f"has_topic target {local(target)} is not a Topic")
        elif name == "is_format_of":
            if branch != "format":
                findings.error("relation-domain", uri, f"is_format_of is only allowed on Format, not {branch}")
            if tc["branch"] not in ("data", "identifier"):
                findings.error("relation-range", uri, f"is_format_of target {local(target)} is not Data")
        elif name == "is_identifier_of":
            if branch != "identifier":
                findings.error(
                    "relation-domain", uri, f"is_identifier_of is only allowed on Identifier, not {branch}"
                )
            if tc["branch"] not in ("data", "identifier"):
                findings.error("relation-range", uri, f"is_identifier_of target {local(target)} is not Data")
        else:
            findings.warn("unknown-relation", uri, f"unexpected relation property: {name}")

    if branch == "operation":
        if not ({"has_input", "has_output"} & explicit) and not (
            onto.ancestor_has_relation(c["parents"], "has_input")
            or onto.ancestor_has_relation(c["parents"], "has_output")
        ):
            findings.warn(
                "operation-no-io",
                uri,
                "no has_input/has_output and none inherited; concrete operations normally declare at least one",
            )
        if "has_topic" not in explicit and not onto.ancestor_has_relation(c["parents"], "has_topic"):
            findings.warn("operation-no-topic", uri, "no has_topic and none inherited")
    if branch == "data" and "has_topic" not in explicit and not onto.ancestor_has_relation(
        c["parents"], "has_topic"
    ):
        findings.warn("data-no-topic", uri, "no has_topic and none inherited")
    if branch == "format" and "is_format_of" not in explicit and not onto.ancestor_has_relation(
        c["parents"], "is_format_of"
    ):
        findings.warn("format-no-is-format-of", uri, "no is_format_of and none inherited")
    if branch == "identifier" and "is_identifier_of" not in explicit and not onto.ancestor_has_relation(
        c["parents"], "is_identifier_of"
    ):
        findings.warn(
            "identifier-no-is-identifier-of",
            uri,
            "no is_identifier_of and none inherited",
        )


def check_format(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    if c["synonyms"]["narrow"]:
        findings.error("format-narrow-synonym", uri, "Format must not have hasNarrowSynonym")
    if c["synonyms"]["broad"]:
        findings.error("format-broad-synonym", uri, "Format must not have hasBroadSynonym")
    if not c["props"].get("documentation"):
        findings.warn(
            "format-no-documentation",
            uri,
            "Format needs at least one public specification/documentation URL",
        )
    labels = {c["label"].casefold()} | {
        s.casefold() for s in c["synonyms"]["exact"] if s
    }
    labels_no_dot = {s.lstrip(".") for s in labels}
    for kind, value in c["props"].get("file_extension", []):
        if kind != "text":
            findings.error("file-extension-not-text", uri, "file_extension must be a text literal")
            continue
        ext = value.strip()
        if ext.startswith("."):
            findings.error("file-extension-dot", uri, f"file_extension {ext!r} must not start with a dot")
        if ext != ext.lower():
            findings.warn("file-extension-case", uri, f"file_extension {ext!r} should be lowercase")
        if not re.fullmatch(r"[A-Za-z0-9._+-]+", ext):
            findings.error("file-extension-chars", uri, f"file_extension {ext!r} has unexpected characters")
        if ext.casefold() not in labels and ext.casefold() not in labels_no_dot:
            findings.warn(
                "file-extension-not-synonym",
                uri,
                f"file_extension {ext!r} is not the label or an exact synonym",
            )
    if not c["parents"]:
        findings.error("format-no-parent", uri, "Format needs at least one parent")
    if c["props"].get("media_type"):
        for kind, value in c["props"]["media_type"]:
            if kind == "text" and "iana.org/assignments/media-types" not in value:
                findings.warn("media-type-not-iana", uri, f"media_type {value!r} is not an IANA URL")


def check_identifier(c: dict, onto: Ontology, findings: Findings) -> None:
    uri = c["uri"]
    regexes = c["props"].get("regex", [])
    if not regexes:
        findings.warn("identifier-no-regex", uri, "Identifier should have a regex when a meaningful pattern exists")
    for kind, value in regexes:
        if kind != "text":
            findings.error("regex-not-text", uri, "regex must be a text literal")
            continue
        try:
            re.compile(value)
        except re.error as exc:
            findings.error("regex-invalid", uri, f"regex does not compile: {exc}")


def check_legacy(c: dict, findings: Findings) -> None:
    uri = c["uri"]
    if c["props"].get("hasDbXref"):
        findings.warn("legacy-hasdbxref", uri, "hasDbXref is legacy; use skos:exactMatch/closeMatch/…")
    if c["props"].get("hasHumanReadableId"):
        findings.warn("legacy-humanreadable", uri, "hasHumanReadableId is derived; do not add it")
    if c["props"].get("notRecommendedForAnnotation"):
        findings.warn(
            "not-recommended",
            uri,
            "notRecommendedForAnnotation is for placeholders; remove it for a concrete concept",
        )
    for name in ("seeAlso", "exactMatch", "closeMatch", "broadMatch", "narrowMatch", "relatedMatch"):
        for kind, value in c["props"].get(name, []):
            if kind == "text" and name != "seeAlso":
                findings.warn("xref-not-resource", uri, f"{name} should use rdf:resource, not text")
            if name == "seeAlso" and kind == "text":
                findings.warn("seealso-not-resource", uri, "rdfs:seeAlso should use rdf:resource, not text")
            if name == "exactMatch":
                low = value.casefold()
                if "wikipedia.org" in low:
                    findings.warn("exactmatch-wikipedia", uri, "use rdfs:seeAlso for Wikipedia, not skos:exactMatch")
                if "doi.org/" in low and "10.25504/fairsharing" not in low:
                    findings.warn(
                        "exactmatch-doi",
                        uri,
                        "use rdfs:seeAlso/citation for a DOI, not skos:exactMatch "
                        "(FAIRsharing DOIs are the exception)",
                    )
                if "iana.org/assignments/media-types" in low:
                    findings.warn("exactmatch-iana", uri, "use media_type for IANA media types")
    for elem in c["element"].iter():
        if any(k.startswith(RDF + "datatype") for k in elem.attrib):
            findings.warn("rdf-datatype", uri, "remove rdf:datatype from string annotations")
            break
    if c["props"].get("documentation") and c["branch"] != "format":
        findings.warn(
            "documentation-outside-format",
            uri,
            "documentation is mostly a Format property; use rdfs:seeAlso unless a formal spec/documentation URL is intended",
        )
    if c["props"].get("file_extension") and c["branch"] != "format":
        findings.warn("file-extension-outside-format", uri, "file_extension is a Format property")
    if c["props"].get("regex") and c["branch"] != "identifier":
        findings.warn("regex-outside-identifier", uri, "regex is an Identifier property")


def check_id_in_file(c: dict, baseline: Ontology, next_id: int | None, findings: Findings) -> None:
    """ID checks for a concept inside a modified full EDAM_dev.owl."""
    uri = c["uri"]
    m = re.search(r"_(\d+)$", c["local"])
    if "XXXX" in c["local"] or not m:
        findings.warn("placeholder-id", uri, "placeholder/non-numeric ID")
        return
    n = int(m.group(1))
    if next_id is not None and n >= next_id:
        findings.error(
            "id-out-of-range",
            uri,
            f"ID {n} >= modified <next_id> {next_id}; bump <next_id>",
        )
    base_next = baseline.header.get("next_id")
    if base_next is not None and n < base_next:
        # A concept can legitimately move branches and keep its number
        # (e.g. operation_3923 -> topic_3923); only flag genuinely unused
        # old numbers.
        same_number = [u for u in baseline.concepts if local(u) == c["local"]]
        if not same_number:
            findings.warn(
                "id-reuses-old-range",
                uri,
                f"ID {n} is below the baseline next_id {base_next}; verify that this is not an unused/reserved number",
            )


def validate_concept(
    c: dict, onto: Ontology, findings: Findings, header: dict | None = None
) -> None:
    check_required(c, findings, header or onto.header)
    check_text_style(c["label"], c["definition"], findings, c["uri"])
    check_duplicates(c, onto, findings)
    check_parents(c, onto, findings)
    check_relations(c, onto, findings)
    if c["branch"] == "format":
        check_format(c, onto, findings)
    if c["branch"] == "identifier":
        check_identifier(c, onto, findings)
    check_legacy(c, findings)


# --------------------------------------------------------------------------- #
# Proposal loading
# --------------------------------------------------------------------------- #


def read_proposal(path: Path):
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", raw)
    if "<rdf:RDF" in raw:
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            raise SystemExit(f"could not parse {path}: {exc}")
        full = root.find(".//" + OWL + "Ontology") is not None
        return root, full
    if "<owl:Ontology" in raw:
        wrapped = NAMESPACES + raw + "</rdf:RDF>"
        try:
            root = ET.fromstring(wrapped)
        except ET.ParseError as exc:
            raise SystemExit(f"could not parse {path}: {exc}")
        return root, True
    wrapped = NAMESPACES + raw + "</rdf:RDF>"
    try:
        root = ET.fromstring(wrapped)
    except ET.ParseError as exc:
        raise SystemExit(
            f"could not parse {path}: {exc}\n"
            "Check XML escaping (&amp;, &lt;, &gt;) and that every element is closed."
        )
    return root, False


def validate_file(path: Path, onto: Ontology, args, findings: Findings) -> int:
    root, full = read_proposal(path)
    classes = [e for e in root if e.tag == OWL + "Class"]
    if not classes:
        print("No owl:Class elements found in proposal.")
        return 1

    header = header_info(root) if full else onto.header
    nid = header.get("next_id")

    if full:
        nums = []
        for e in classes:
            uri = e.get(RDF + "about", "")
            m = re.search(r"_(\d+)$", uri)
            if m:
                nums.append(int(m.group(1)))
        max_n = max(nums) if nums else 0
        if nid is None:
            findings.error("header-next-id", "", "full ontology has no <next_id>")
        elif nid <= max_n:
            findings.error(
                "header-next-id-range",
                "",
                f"next_id {nid} must be greater than max used ID {max_n}",
            )
        elif nid != max_n + 1:
            findings.warn(
                "header-next-id-gap",
                "",
                f"next_id {nid} is not max used ID + 1 ({max_n + 1}); check for reserved IDs",
            )
        if args.all:
            proposal_elems = classes
            combined = Ontology(root)
        else:
            proposal_elems = [
                e for e in classes if e.get(RDF + "about", "") not in onto.concepts
            ]
            combined = onto.clone_with([parse_concept(e) for e in proposal_elems])
            combined.header = header
            if not proposal_elems:
                print(
                    "Full ontology: every class already exists in the baseline; "
                    "header checks only. Use --all to validate every class."
                )
    else:
        proposal_elems = classes
        combined = onto.clone_with([parse_concept(e) for e in proposal_elems])

    if proposal_elems:
        names = ", ".join(local(e.get(RDF + "about", "")) for e in proposal_elems[:12])
        more = "…" if len(proposal_elems) > 12 else ""
        print(f"Checking {len(proposal_elems)} class(es): {names}{more}\n")

    seen_ids = set()
    seen_labels: dict[str, str] = {}
    for e in proposal_elems:
        c = parse_concept(e)
        if not c["uri"]:
            findings.error("missing-uri", "", "owl:Class without rdf:about")
            continue
        if c["local"] in seen_ids:
            findings.error("duplicate-id-in-proposal", c["uri"], "ID appears more than once in the proposal")
        seen_ids.add(c["local"])
        low = c["label"].casefold()
        if low:
            if low in seen_labels:
                findings.error(
                    "duplicate-label-in-proposal",
                    c["uri"],
                    f"label duplicates {local(seen_labels[low])} in this proposal",
                )
            else:
                seen_labels[low] = c["uri"]
        if full and not args.all:
            check_id_in_file(c, onto, nid, findings)
        elif not full:
            check_id(c, onto, findings)
        validate_concept(c, combined, findings, header=header)

    return findings.print(strict=args.strict)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Search EDAM_dev.owl and validate proposed EDAM concepts.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--ontology",
        help="path to a local EDAM_dev.owl (default: cached download from main)",
    )
    common.add_argument(
        "--refresh",
        action="store_true",
        help="re-download the cached ontology",
    )
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("search", parents=[common], help="search labels, synonyms and definitions")
    s.add_argument("query")
    s.add_argument(
        "--branch",
        choices=["topic", "operation", "data", "identifier", "format"],
        help="restrict to one branch",
    )
    s.add_argument("--limit", type=int, default=20)
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("show", parents=[common], help="show one concept by ID or label")
    s.add_argument("id")
    s.set_defaults(func=cmd_show)

    s = sub.add_parser("next-id", parents=[common], help="show header next_id and max used ID")
    s.set_defaults(func=cmd_next_id)

    s = sub.add_parser("validate", parents=[common], help="validate a proposal or a modified EDAM_dev.owl")
    s.add_argument("proposal", help="file containing one or more owl:Class blocks, or a full ontology")
    s.add_argument("--all", action="store_true", help="in full-ontology mode, validate every class")
    s.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    s.set_defaults(func=cmd_validate)

    return p


def cmd_validate(args) -> int:
    onto = load_ontology(args.ontology, refresh=args.refresh)
    path = Path(args.proposal).expanduser()
    if not path.exists():
        raise SystemExit(f"proposal not found: {path}")
    findings = Findings()
    print(
        f"Validating {path} against the reference ontology "
        f"(version {onto.header.get('version') or '?'}, next_id {onto.header.get('next_id') or '?'})\n"
    )
    return validate_file(path, onto, args, findings)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
