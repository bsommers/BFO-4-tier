"""Lesson 7: a new domain sits on Tiers 1-2 without touching them, and shows in the export.

The checker does not ask for the solution's names. It asks for the shape of the result: new
Tier 3 classes that climb to Tier 1, new Tier 4 instances of them, a link into the hotel data, and
a model the rules still accept.
"""

from collections import deque
from datetime import UTC, datetime
from pathlib import Path

from rdflib import Graph

from ontology4tier.export import to_scene
from ontology4tier.loader import LoadError, load_parts
from ontology4tier.model import ROOT, load_model, model_files
from ontology4tier.rules import check

DURING = datetime(2026, 11, 25, 12, 0, tzinfo=UTC)
# The graph ids of the main model: anything else in the export is the learner's.
MAIN_GRAPHS = {
    "bfo-core",
    "cco-bridge",
    "hosp-domain",
    "iot-sec-domain",
    "vocabulary",
    "hotel-ops",
    "smart-building-iot",
    "security-network",
    "shapes",
}
HOTEL_GRAPHS = {"hotel-ops", "smart-building-iot", "security-network"}
PROTECTED = ("https://example.org/o4t/mid#", "http://purl.obolibrary.org/obo/BFO_")


def overlay_files(work: Path) -> list[Path]:
    return sorted(p for kind in ("ontology", "data") for p in (work / kind).glob("*.ttl"))


def assert_tiers_untouched(work: Path) -> None:
    for path in overlay_files(work):
        assert not path.name.startswith(("tier1-", "tier2-")), (
            f"{path.name}: a new domain does not replace or edit a Tier 1 or Tier 2 file"
        )
        try:
            graph = Graph().parse(path, format="turtle")
        except Exception as problem:  # noqa: BLE001 - rdflib raises several unrelated parser types
            raise AssertionError(f"{path.name} does not parse: {problem}") from None
        for subject in set(graph.subjects()):
            assert not str(subject).startswith(PROTECTED), (
                f"{path.name} describes {subject}, a Tier 1 or Tier 2 term; add terms of your own instead"
            )


def climbs_to_tier_1(start: str, up: dict[str, set[str]], tier_of: dict[str, int]) -> bool:
    seen, queue = {start}, deque([start])
    while queue:
        node = queue.popleft()
        if tier_of[node] == 1:
            return True
        for parent in up.get(node, ()):
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    return False


def test_exercise(work: Path) -> None:
    assert_tiers_untouched(work)

    try:
        schema, instances = model_files(ROOT / "data", work)
        parts, _ = load_parts(schema + instances)
        scene = to_scene(parts[: len(schema)], parts[len(schema) :])
    except (LoadError, ValueError) as problem:
        raise AssertionError(f"your files do not load or do not export: {problem}") from None

    graphs = {g["id"]: g for g in scene["graphs"]}
    new_3 = {i for i, g in graphs.items() if i not in MAIN_GRAPHS and g["tier"] == 3}
    new_4 = {i for i, g in graphs.items() if i not in MAIN_GRAPHS and g["tier"] == 4}
    assert new_3, "the export has no new Tier 3 graph: declare your classes in an ontology/ file"
    assert new_4, "the export has no new Tier 4 graph: add your instances in a data/ file"

    nodes = {n["id"]: n for n in scene["nodes"]}
    tier_of = {i: n["tier"] for i, n in nodes.items()}
    up: dict[str, set[str]] = {}
    for edge in scene["edges"]:
        if edge["predicate"] == "rdfs:subClassOf":
            up.setdefault(edge["source"], set()).add(edge["target"])

    classes = {i for i, n in nodes.items() if n["graphId"] in new_3 and n["kind"] == "class"}
    assert classes, "your Tier 3 file declares no class (a term typed owl:Class)"
    for cls in sorted(classes):
        assert climbs_to_tier_1(cls, up, tier_of), (
            f"{cls} does not reach Tier 1: follow its rdfs:subClassOf upward and connect it to a "
            "mid: or BFO term"
        )

    mine = {i for i, n in nodes.items() if n["graphId"] in new_4}
    typed = {
        e["source"]
        for e in scene["edges"]
        if e["predicate"] == "rdf:type" and e["source"] in mine and e["target"] in classes
    }
    assert typed, "no Tier 4 instance is typed by one of your classes"

    linked = [
        e
        for e in scene["edges"]
        if (e["source"] in mine and nodes.get(e["target"], {}).get("graphId") in HOTEL_GRAPHS)
        or (e["target"] in mine and nodes.get(e["source"], {}).get("graphId") in HOTEL_GRAPHS)
    ]
    assert linked, (
        "nothing in your data points at the hotel's guests, reservations or rooms, "
        "and nothing points back"
    )

    graph, _ = load_model(overlay=work)
    findings = check(graph, DURING)
    assert not findings, f"the rules report: {[f.rule for f in findings]}"
