#!/usr/bin/env python3
"""Small starting point for exploring frame semantics resources.

The script is intentionally useful without any third-party dependency:

    python scripts/explore_frame_semantics.py
    python scripts/explore_frame_semantics.py --query risk --json
    python scripts/explore_frame_semantics.py --framester-query "Motion"

Install the optional dependencies from requirements.txt to try the live
Framester SPARQL example.
"""

from __future__ import annotations

import argparse
import json
import textwrap
from dataclasses import asdict, dataclass
from typing import Iterable


@dataclass(frozen=True)
class Resource:
    name: str
    category: str
    description: str
    url: str
    access: str
    notes: str


RESOURCES: tuple[Resource, ...] = (
    Resource(
        name="Berkeley FrameNet",
        category="lexical database / annotated corpus",
        description="The canonical English frame-semantic lexicon: frames, frame elements, lexical units, and annotated examples.",
        url="https://framenet.icsi.berkeley.edu/",
        access="Downloadable releases; also available through NLTK after accepting FrameNet's license.",
        notes="Best first stop for understanding frames such as Commerce_buy, Motion, or Risky_situation.",
    ),
    Resource(
        name="Global FrameNet",
        category="community portal",
        description="International FrameNet community hub covering FrameNet projects and related multilingual work.",
        url="https://www.globalframenet.org/",
        access="Web portal with project links and publications.",
        notes="Useful for finding language-specific FrameNets and current community activity.",
    ),
    Resource(
        name="Framester",
        category="linked data / RDF",
        description="A large RDF knowledge graph integrating FrameNet, WordNet, VerbNet, PropBank, BabelNet, DBpedia, YAGO, and related resources.",
        url="https://framester.github.io/",
        access="RDF dumps, ontology documentation, and SPARQL examples.",
        notes="Good bridge from frame semantics to the Semantic Web and knowledge graphs.",
    ),
    Resource(
        name="FrameBase",
        category="linked data / RDF schema",
        description="An RDFS schema and linked open knowledge base for representing situations and n-ary relations with FrameNet- and WordNet-derived frames.",
        url="https://www.framebase.org/",
        access="Schema, documentation, data, and examples.",
        notes="Useful when you want to model structured knowledge using frame-like event and relation patterns.",
    ),
    Resource(
        name="Open Multilingual FrameNet",
        category="multilingual lexical resource",
        description="A multilingual frame-semantic resource aligned with Berkeley FrameNet-style frames.",
        url="https://github.com/icsi-berkeley/OMF",
        access="GitHub repository.",
        notes="Useful when you want multilingual lexical units and frame-semantic coverage.",
    ),
    Resource(
        name="FrameNet Brasil",
        category="language-specific FrameNet",
        description="Brazilian Portuguese FrameNet project with datasets and tools around frame semantics.",
        url="https://webtool.framenetbr.ufjf.br/",
        access="Web tools and project resources.",
        notes="A strong example of a mature non-English FrameNet project.",
    ),
    Resource(
        name="SweFN",
        category="language-specific FrameNet",
        description="Swedish FrameNet lexical resource.",
        url="https://spraakbanken.gu.se/en/resources/swefn",
        access="Download through Sprakbanken resource pages.",
        notes="Useful for exploring frame semantics in Swedish NLP pipelines.",
    ),
    Resource(
        name="VerbNet",
        category="verb classes / thematic roles",
        description="Verb class resource that is frequently aligned with FrameNet and PropBank.",
        url="https://verbs.colorado.edu/verbnet/",
        access="Downloadable data and online search.",
        notes="Great for comparing frame elements with verb-class role inventories.",
    ),
    Resource(
        name="Princeton WordNet",
        category="lexical database",
        description="A lexical database of English organized into synsets connected by conceptual-semantic and lexical relations.",
        url="https://wordnet.princeton.edu/",
        access="Freely downloadable under WordNet's license; also packaged in NLTK.",
        notes="Not frame-semantic by itself, but deeply connected to frame resources through lexical sense alignment.",
    ),
    Resource(
        name="PropBank",
        category="semantic role labeling corpus",
        description="Predicate-argument annotation resource used heavily in semantic role labeling.",
        url="https://propbank.github.io/",
        access="Project documentation and release pointers.",
        notes="Contrasts nicely with FrameNet: predicate rolesets instead of broader conceptual frames.",
    ),
    Resource(
        name="BabelNet",
        category="multilingual semantic network",
        description="Large multilingual lexical-semantic network often used for lexical linking in frame resources.",
        url="https://babelnet.org/",
        access="Web search, API, and data access subject to BabelNet terms.",
        notes="Useful for cross-lingual lexical identity and sense linking.",
    ),
)


def matching_resources(query: str | None) -> Iterable[Resource]:
    if not query:
        return RESOURCES

    needle = query.casefold()
    return (
        resource
        for resource in RESOURCES
        if needle in " ".join(asdict(resource).values()).casefold()
    )


def print_resources(resources: Iterable[Resource]) -> None:
    for resource in resources:
        print(f"\n{resource.name}")
        print("-" * len(resource.name))
        print(textwrap.fill(resource.description, width=88))
        print(f"Category: {resource.category}")
        print(f"Access:   {resource.access}")
        print(f"URL:      {resource.url}")
        print(f"Note:     {resource.notes}")


def query_framester(label: str, limit: int = 10) -> list[dict[str, str]]:
    """Find Framester resources whose URI or label mentions a phrase.

    This uses SPARQLWrapper if installed. The endpoint can occasionally move or
    be unavailable; treat this as a starter pattern and check Framester's docs
    when doing serious work.
    """
    try:
        from SPARQLWrapper import JSON, SPARQLWrapper
    except ImportError as exc:
        raise SystemExit(
            "Install optional dependencies first: python -m pip install -r requirements.txt"
        ) from exc

    endpoint = "http://etna.istc.cnr.it/framester2/sparql"
    escaped = label.replace('"', '\\"')
    query = f"""
    SELECT DISTINCT ?resource ?label WHERE {{
      ?resource ?p ?o .
      OPTIONAL {{ ?resource rdfs:label ?label }}
      FILTER (
        CONTAINS(LCASE(STR(?resource)), LCASE("{escaped}")) ||
        CONTAINS(LCASE(STR(?label)), LCASE("{escaped}"))
      )
    }}
    LIMIT {int(limit)}
    """

    sparql = SPARQLWrapper(endpoint)
    sparql.setQuery("PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n" + query)
    sparql.setReturnFormat(JSON)
    results = sparql.query().convert()
    rows: list[dict[str, str]] = []
    for binding in results["results"]["bindings"]:
        rows.append(
            {
                "resource": binding.get("resource", {}).get("value", ""),
                "label": binding.get("label", {}).get("value", ""),
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Explore a small catalog of frame semantics resources."
    )
    parser.add_argument("--query", help="Filter the local resource catalog.")
    parser.add_argument("--json", action="store_true", help="Print catalog rows as JSON.")
    parser.add_argument(
        "--framester-query",
        help="Optional live SPARQL search against Framester, e.g. 'Motion'.",
    )
    parser.add_argument("--limit", type=int, default=10, help="Limit live SPARQL rows.")
    args = parser.parse_args()

    resources = list(matching_resources(args.query))

    if args.json:
        print(json.dumps([asdict(resource) for resource in resources], indent=2))
    else:
        print_resources(resources)

    if args.framester_query:
        print(f"\nFramester results for {args.framester_query!r}")
        print("=" * 40)
        for row in query_framester(args.framester_query, limit=args.limit):
            label = f" ({row['label']})" if row["label"] else ""
            print(f"- {row['resource']}{label}")


if __name__ == "__main__":
    main()
