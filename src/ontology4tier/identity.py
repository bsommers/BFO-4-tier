"""Merge guest records that share a loyalty number. Names are never compared."""

from rdflib import Graph, URIRef

LOYALTY = URIRef("https://example.org/o4t/hosp#loyaltyNumber")


def canonical(graph: Graph):
    """A function from a node to the lowest IRI among the records that are the same guest."""
    parent: dict = {}

    def root(node):
        while node in parent:
            node = parent[node]
        return node

    holders: dict = {}
    for record, number in sorted(graph.subject_objects(LOYALTY)):
        if not str(number).strip():
            continue
        first = holders.setdefault(str(number), record)
        low, high = sorted((root(first), root(record)), key=str)
        if low != high:
            parent[high] = low
    return root


def merge_guests(graph: Graph) -> Graph:
    """A new graph where records joined by a loyalty number use the lowest of their IRIs."""
    root = canonical(graph)
    merged = Graph()
    for prefix, namespace in graph.namespaces():
        merged.bind(prefix, namespace)
    for s, p, o in graph:
        merged.add((root(s), p, root(o)))
    return merged
