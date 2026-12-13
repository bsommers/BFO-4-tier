"""Load Turtle files into one graph, or fail without returning any of it."""

from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from rdflib import OWL, XSD, Graph, Literal, URIRef

MAX_BYTES = 10 * 1024 * 1024
# Terms in these namespaces must be described by some loaded file.
OWN_NAMESPACES = ("https://example.org/o4t/", "http://purl.obolibrary.org/obo/BFO_")


class LoadError(ValueError):
    def __init__(self, file: str, reason: str) -> None:
        super().__init__(f"{file}: {reason}")
        self.file = file
        self.reason = reason


def load(paths: Iterable[Path]) -> Graph:
    parts: list[tuple[Path, Graph]] = []
    for path in map(Path, paths):
        try:
            with path.open("rb") as stream:
                data = stream.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise LoadError(path.name, f"larger than {MAX_BYTES} bytes")
            parts.append((path, Graph().parse(data=data.decode("utf-8"), format="turtle")))
        except LoadError:
            raise
        except Exception as error:  # rdflib raises several unrelated parser types
            raise LoadError(path.name, str(error)) from error

    # A time without a zone cannot be compared, and SPARQL would skip it without saying so.
    for path, part in parts:
        for term in part.objects():
            if isinstance(term, Literal) and term.datatype == XSD.dateTime:
                value = term.toPython()
                if not isinstance(value, datetime) or value.utcoffset() is None:
                    raise LoadError(path.name, f"time without a timezone: {term}")

    merged = Graph()
    for _, part in parts:
        for prefix, namespace in part.namespaces():
            merged.bind(prefix, namespace)
        merged += part

    described = set(merged.subjects())
    for path, part in parts:
        unknown = sorted(
            str(term)
            for s, p, o in part
            if p != OWL.imports
            for term in (s, p, o)
            if isinstance(term, URIRef)
            # str(): rdflib's own startswith does not accept a tuple
            and str(term).startswith(OWN_NAMESPACES)
            and term not in described
        )
        if unknown:
            raise LoadError(path.name, f"unknown term {unknown[0]}")
    return merged
