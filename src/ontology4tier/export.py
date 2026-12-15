"""The model as a scene document (`schemaVersion` 1.0.0) for the ontology graph visualizer.

The same files give the same bytes: nothing depends on load order or on rdflib's iteration order.
"""

import json
import math
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from rdflib import OWL, RDF, RDFS, SKOS, Graph, Literal, URIRef

from ontology4tier.rules import SH, SHAPES

SCHEMA_VERSION = "1.0.0"
DOCUMENT_ID = "o4t-hotel-4tier"
TITLE = "Hotel 4-tier ontology"

# The visualizer rejects a document over any of these. Read at call time.
MAX_NODES = 10_000
MAX_EDGES = 40_000
MAX_BYTES = 10 * 1024 * 1024

DATA_NAMESPACE = "https://example.org/o4t/data#"
OBO = "http://purl.obolibrary.org/obo/"
PROCESS = URIRef(OBO + "BFO_0000015")

# File name -> graph id, label, domain. Any other file is described by its own name.
GRAPHS = {
    "tier1-bfo.ttl": ("bfo-core", "BFO Core Upper Ontology", "foundation"),
    "tier2-middle.ttl": ("cco-bridge", "Middle Tier", "middle"),
    "tier3-hospitality.ttl": ("hosp-domain", "Hospitality Domain Ontology", "hospitality"),
    "tier3-iot-security.ttl": ("iot-sec-domain", "IoT & Security Domain Ontology", "iot-security"),
    "tier3-vocabulary.ttl": ("vocabulary", "Tag Vocabulary", "vocabulary"),
    "hotel-ops.ttl": ("hotel-ops", "Hotel Operations Graph", "hospitality-ops"),
    "smart-building.ttl": ("smart-building-iot", "Smart Building IoT Graph", "smart-building"),
    "security-network.ttl": ("security-network", "Security & Network Graph", "cybersecurity"),
}
TIER_PREFIX = re.compile(r"tier([1-4])-")

# Subjects of these types describe the model itself and are not drawn.
HIDDEN_TYPES = frozenset(
    {
        OWL.Ontology,
        OWL.ObjectProperty,
        OWL.DatatypeProperty,
        OWL.AnnotationProperty,
        RDF.Property,
    }
)

SHAPES_GRAPH = {
    "id": "shapes",
    "label": "Rules R1-R4",
    "tier": 3,
    "domain": "rules",
    "colorToken": "tier-3",
}

PREFIXES = {
    str(RDF): "rdf",
    str(RDFS): "rdfs",
    str(OWL): "owl",
    str(SKOS): "skos",
    "http://www.w3.org/ns/shacl#": "sh",
    OBO: "obo",
    "https://example.org/o4t/mid#": "mid",
    "https://example.org/o4t/hosp#": "hosp",
    "https://example.org/o4t/iot#": "iot",
    "https://example.org/o4t/vocab#": "voc",
    "https://example.org/o4t/rules#": "rules",
}

Parts = list[tuple[Path, Graph]]


def local_name(iri: str) -> str:
    return re.split(r"[#/]", iri.rstrip("#/"))[-1]


def prefix_table(parts: Parts) -> dict[str, str]:
    """Namespace -> prefix: the fixed table, then what the files declare, in file-name order."""
    table = dict(PREFIXES)
    for _, part in sorted(parts, key=lambda pair: pair[0].name):
        for prefix, namespace in sorted((p, str(n)) for p, n in part.namespaces()):
            if prefix and namespace not in table and prefix not in table.values():
                table[namespace] = prefix
    return table


def prefixed(iri: str, table: dict[str, str]) -> str:
    """`prefix:local`, or the whole IRI when no known namespace fits."""
    for namespace in sorted(table, key=len, reverse=True):
        rest = iri.removeprefix(namespace)
        if rest and rest != iri and not set(rest) & {"/", "#"}:
            return f"{table[namespace]}:{rest}"
    return iri


def smallest(graph: Graph, subject: URIRef, predicate: URIRef) -> str | None:
    return min((str(value) for value in graph.objects(subject, predicate)), default=None)


def node_id(iri: URIRef, graph: Graph, table: dict[str, str]) -> str:
    text = str(iri)
    if text.startswith(DATA_NAMESPACE) and text != DATA_NAMESPACE:
        return text.removeprefix(DATA_NAMESPACE)
    if text.startswith(OBO + "BFO_") and (label := smallest(graph, iri, RDFS.label)):
        return "bfo:" + "".join(word[:1].upper() + word[1:] for word in label.split())
    return prefixed(text, table)


def describe_file(path: Path, is_data: bool) -> tuple[str, str, str, int]:
    """Graph id, label, domain and tier of one model file."""
    graph_id, label, domain = GRAPHS.get(path.name, (path.stem, path.stem, path.stem))
    if is_data:
        return graph_id, label, domain, 4
    match = TIER_PREFIX.match(path.name)
    return graph_id, label, domain, int(match[1]) if match else 3


def json_value(literal: Literal) -> str | int | float | bool:
    value = literal.toPython()
    if isinstance(value, bool | int):
        return value
    if isinstance(value, datetime) and value.utcoffset() is not None:
        return value.isoformat()  # always an explicit offset: +00:00, never Z
    if isinstance(value, Decimal | float) and math.isfinite(value):
        return float(value)
    return str(literal)


def properties(graph: Graph, subject: URIRef, used: set[URIRef], table: dict[str, str]) -> dict:
    """The literal values not already shown as the label or description."""
    values: dict[URIRef, list[Literal]] = {}
    for predicate, value in graph.predicate_objects(subject):
        if isinstance(value, Literal) and predicate not in used:
            values.setdefault(predicate, []).append(value)
    names = [local_name(str(predicate)) for predicate in values]
    result = {}
    for predicate, found in values.items():
        name = local_name(str(predicate))
        if names.count(name) > 1:
            name = prefixed(str(predicate), table)
        if len(found) == 1:
            result[name] = json_value(found[0])
        else:
            result[name] = sorted({str(value) for value in found})
    return result


def shape_nodes(ids: dict[URIRef, str], table: dict[str, str]) -> tuple[list[dict], dict]:
    """One node per rule shape that targets a class, and an edge to each class it targets."""
    shapes = Graph().parse(SHAPES, format="turtle")
    nodes, edges = [], {}
    for shape in sorted(
        set(shapes.subjects(RDF.type, SH.NodeShape)) & set(shapes.subjects(SH.targetClass, None))
    ):
        if not isinstance(shape, URIRef):
            continue
        parts = {shape, *shapes.objects(shape, SH.property), *shapes.objects(shape, SH.sparql)}
        messages = {str(m) for part in parts for m in shapes.objects(part, SH.message)}
        ident = prefixed(str(shape), table)
        node = {
            "id": ident,
            "uri": str(shape),
            "label": local_name(str(shape)),
            "tier": SHAPES_GRAPH["tier"],
            "graphId": SHAPES_GRAPH["id"],
            "kind": "shape",
            "sourceRef": SHAPES.name,
            "constraints": sorted(messages),
        }
        if (comment := smallest(shapes, shape, RDFS.comment)) is not None:
            node["description"] = comment
        nodes.append(node)
        for target in shapes.objects(shape, SH.targetClass):
            if target in ids:
                name = prefixed(str(SH.targetClass), table)
                edge = f"{ident}|{name}|{ids[target]}"
                edges[edge] = {
                    "id": edge,
                    "source": ident,
                    "target": ids[target],
                    "predicate": name,
                }
    return nodes, edges


def to_scene(schema: Parts, data: Parts) -> dict:
    """The scene document for these files. Raises ValueError if two things would share an id.

    `schema` holds the ontology files and `data` the instance files, each as (path, graph).
    A node's tier and graph are those of the file that defines it.
    """
    files = [
        (describe_file(path, is_data), path, part)
        for parts, is_data in ((schema, False), (data, True))
        for path, part in parts
    ]
    # Lowest tier first, then file name: the first file that fits is the defining one.
    files.sort(key=lambda entry: (entry[0][3], entry[1].name))
    names = [info[0] for info, _, _ in files]
    if twice := sorted({name for name in names if names.count(name) > 1}):
        raise ValueError(f"two files would both be graph {twice[0]}")

    merged = Graph()
    typed: dict[URIRef, tuple] = {}
    mentioned: dict[URIRef, tuple] = {}
    for info, path, part in files:
        merged += part
        for subject, predicate, _ in part:
            if not isinstance(subject, URIRef):
                continue
            mentioned.setdefault(subject, (info, path))
            if predicate == RDF.type:
                typed.setdefault(subject, (info, path))

    table = prefix_table(schema + data)
    hidden = {s for kind in HIDDEN_TYPES for s in merged.subjects(RDF.type, kind)}
    ids: dict[URIRef, str] = {}
    owners: dict[str, URIRef] = {}
    for subject in sorted(set(mentioned) - hidden):
        ident = node_id(subject, merged, table)
        if ident in owners:
            raise ValueError(f"two nodes would both be {ident}: {owners[ident]} and {subject}")
        ids[subject] = ident
        owners[ident] = subject

    graphs = {}
    nodes = []
    for subject, ident in ids.items():
        (graph_id, graph_label, domain, tier), path = typed.get(subject) or mentioned[subject]
        graphs[graph_id] = {
            "id": graph_id,
            "label": graph_label,
            "tier": tier,
            "domain": domain,
            "colorToken": f"tier-{tier}",
        }
        types = set(merged.objects(subject, RDF.type))
        if OWL.Class in types:
            kind = "class"
        elif any(PROCESS in merged.transitive_objects(cls, RDFS.subClassOf) for cls in types):
            kind = "event"
        else:
            kind = "instance"
        used = {RDFS.label, RDFS.comment}
        label = smallest(merged, subject, RDFS.label)
        if label is None and (label := smallest(merged, subject, SKOS.prefLabel)) is not None:
            used.add(SKOS.prefLabel)
        node = {
            "id": ident,
            "uri": str(subject),
            "label": label if label is not None else local_name(str(subject)),
            "tier": tier,
            "graphId": graph_id,
            "kind": kind,
            "sourceRef": path.name,
        }
        if (comment := smallest(merged, subject, RDFS.comment)) is not None:
            node["description"] = comment
        if values := properties(merged, subject, used, table):
            node["properties"] = values
        nodes.append(node)

    edges = {}
    for source, predicate, target in merged:
        if source in ids and target in ids:
            name = prefixed(str(predicate), table)
            ident = f"{ids[source]}|{name}|{ids[target]}"
            edges[ident] = {
                "id": ident,
                "source": ids[source],
                "target": ids[target],
                "predicate": name,
            }

    extra_nodes, extra_edges = shape_nodes(ids, table)
    if extra_nodes:
        graphs[SHAPES_GRAPH["id"]] = dict(SHAPES_GRAPH)
    for node in extra_nodes:
        if node["id"] in owners:
            raise ValueError(f"two nodes would both be {node['id']}")
        owners[node["id"]] = URIRef(node["uri"])
    nodes += extra_nodes
    edges.update(extra_edges)

    if len(nodes) > MAX_NODES:
        raise ValueError(f"{len(nodes)} nodes is over MAX_NODES ({MAX_NODES})")
    if len(edges) > MAX_EDGES:
        raise ValueError(f"{len(edges)} edges is over MAX_EDGES ({MAX_EDGES})")
    return {
        "schemaVersion": SCHEMA_VERSION,
        "id": DOCUMENT_ID,
        "title": TITLE,
        "graphs": sorted(graphs.values(), key=lambda graph: (graph["tier"], graph["id"])),
        "nodes": sorted(nodes, key=lambda node: node["id"]),
        "edges": [edges[ident] for ident in sorted(edges)],
    }


def dumps(doc: dict) -> str:
    """The document as text, byte for byte the same for the same content."""
    text = json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
    text += "\n"
    size = len(text.encode("utf-8"))
    if size > MAX_BYTES:
        raise ValueError(f"{size} bytes is over MAX_BYTES ({MAX_BYTES})")
    return text
