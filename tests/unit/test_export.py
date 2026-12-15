"""Edge behaviour of the export: limits, numbers, duplicates, empty input and ordering."""

import json
import math
from pathlib import Path

import pytest
from rdflib import Graph

from ontology4tier import export
from ontology4tier.cli import ROOT, main
from ontology4tier.export import dumps, to_scene

PREFIXES = """
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix hosp: <https://example.org/o4t/hosp#> .
@prefix data: <https://example.org/o4t/data#> .
"""

SCHEMA = (
    "tier3-test.ttl",
    "hosp:Room a owl:Class ; rdfs:label 'Room' . hosp:p a owl:ObjectProperty .",
)


def part(name: str, turtle: str) -> tuple[Path, Graph]:
    graph = Graph(bind_namespaces="none")
    graph.parse(data=PREFIXES + turtle, format="turtle")
    return Path(name), graph


def scene(schema=(SCHEMA,), data=()):
    return to_scene([part(*p) for p in schema], [part(*p) for p in data])


def by_id(items):
    return {item["id"]: item for item in items}


CHAIN = (
    "chain.ttl",
    "data:A hosp:p data:B . data:B hosp:p data:C . data:A a hosp:Room . data:C a hosp:Room .",
)


# EXP-01, boundary


@pytest.mark.parametrize("limit", ["MAX_NODES", "MAX_EDGES"])
def test_count_limit_is_inclusive(monkeypatch, limit):
    doc = scene(data=[CHAIN])
    count = len(doc["nodes" if limit == "MAX_NODES" else "edges"])
    monkeypatch.setattr(export, limit, count)
    assert scene(data=[CHAIN]) == doc
    monkeypatch.setattr(export, limit, count - 1)
    with pytest.raises(ValueError, match=limit):
        scene(data=[CHAIN])


def test_byte_limit_is_inclusive_and_counts_utf8_bytes(monkeypatch):
    doc = scene(data=[("chain.ttl", CHAIN[1] + " data:A rdfs:label 'Zoë' .")])
    size = len(dumps(doc).encode("utf-8"))
    assert size > len(dumps(doc))  # the non-ASCII letter takes two bytes
    monkeypatch.setattr(export, "MAX_BYTES", size)
    assert dumps(doc)
    monkeypatch.setattr(export, "MAX_BYTES", size - 1)
    with pytest.raises(ValueError, match="MAX_BYTES"):
        dumps(doc)


def test_limits_are_the_visualizers():
    assert (export.MAX_NODES, export.MAX_EDGES, export.MAX_BYTES) == (
        10_000,
        40_000,
        10 * 1024 * 1024,
    )


@pytest.mark.parametrize("limit", ["MAX_NODES", "MAX_EDGES", "MAX_BYTES"])
def test_over_a_limit_exits_2_and_writes_nothing(tmp_path, monkeypatch, capsys, limit):
    monkeypatch.setattr(export, limit, 5)
    out = tmp_path / "out" / "scene.json"
    assert main(["export", "--out", str(out)]) == 2
    assert limit in capsys.readouterr().err
    assert not out.exists()
    assert not any(out.parent.glob("*")) if out.parent.exists() else True


def test_over_a_limit_leaves_an_existing_file_unchanged(tmp_path, monkeypatch):
    out = tmp_path / "scene.json"
    out.write_bytes(b"previous")
    monkeypatch.setattr(export, "MAX_NODES", 5)
    assert main(["export", "--out", str(out)]) == 2
    assert out.read_bytes() == b"previous"
    assert [p.name for p in tmp_path.iterdir()] == ["scene.json"]


# EXP-01, precision

VALUES = (
    "values.ttl",
    (
        "data:A a hosp:Room ; hosp:level 21.0 ; hosp:count 204 ; hosp:flag true ;"
        " hosp:at '2026-11-24T15:00:00Z'^^xsd:dateTime ;"
        " hosp:ratio '0.1'^^xsd:double ; hosp:name 'x' ."
    ),
)


def test_numbers_booleans_and_times_keep_their_json_type():
    doc = scene(data=[VALUES])
    values = by_id(doc["nodes"])["A"]["properties"]
    assert values["level"] == 21.0 and isinstance(values["level"], float)
    assert values["count"] == 204 and type(values["count"]) is int
    assert values["flag"] is True
    assert values["ratio"] == 0.1
    assert values["at"] == "2026-11-24T15:00:00+00:00"
    assert values["name"] == "x"
    text = dumps(doc)
    assert '"level": 21.0' in text
    assert '"count": 204,' in text or '"count": 204\n' in text
    assert '"flag": true' in text
    assert '"at": "2026-11-24T15:00:00+00:00"' in text


def test_a_time_with_a_non_utc_offset_keeps_it():
    turtle = "data:A a hosp:Room ; hosp:at '2026-11-24T15:00:00+02:00'^^xsd:dateTime ."
    doc = scene(data=[("t.ttl", turtle)])
    assert by_id(doc["nodes"])["A"]["properties"]["at"] == "2026-11-24T15:00:00+02:00"


@pytest.mark.parametrize("text", ["NaN", "INF", "-INF"])
def test_non_finite_numbers_are_never_written_as_numbers(text):
    turtle = f"data:A a hosp:Room ; hosp:x '{text}'^^xsd:double ."
    doc = scene(data=[("t.ttl", turtle)])
    assert isinstance(by_id(doc["nodes"])["A"]["properties"]["x"], str)

    def refuse(constant):
        raise AssertionError(f"bare {constant} in the document")

    json.loads(dumps(doc), parse_constant=refuse)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_dumps_refuses_a_non_finite_number(bad):
    with pytest.raises(ValueError):
        dumps({"nodes": [{"properties": {"x": bad}}]})


# EXP-02, adjacency


def test_a_subject_in_two_files_is_one_node_in_the_lowest_tier_that_types_it():
    described = ("more.ttl", "hosp:Room rdfs:comment 'seen again' . hosp:Room hosp:note 'n' .")
    doc = scene(data=[described])
    rooms = [n for n in doc["nodes"] if n["id"] == "hosp:Room"]
    assert len(rooms) == 1
    assert (rooms[0]["tier"], rooms[0]["graphId"]) == (3, "tier3-test")
    assert rooms[0]["description"] == "seen again"


def test_a_subject_typed_in_two_tiers_belongs_to_the_lower_one():
    retyped = ("more.ttl", "hosp:Room a owl:Class .")
    doc = scene(data=[retyped])
    (room,) = [n for n in doc["nodes"] if n["id"] == "hosp:Room"]
    assert room["tier"] == 3


def test_a_triple_stated_twice_is_one_edge():
    both = "data:A a hosp:Room . data:B a hosp:Room . data:A hosp:p data:B ."
    twice = [("one.ttl", both), ("two.ttl", "data:A hosp:p data:B .")]
    doc = scene(data=twice)
    assert [e["id"] for e in doc["edges"]].count("A|hosp:p|B") == 1
    assert len(doc["edges"]) == len({e["id"] for e in doc["edges"]})


def test_two_iris_with_one_id_are_refused():
    clash = ("clash.ttl", "<https://example.org/o4t/data#hosp:Room> a hosp:Room .")
    with pytest.raises(ValueError, match="hosp:Room"):
        scene(data=[clash])


def test_two_namespaces_under_one_prefix_do_not_merge():
    first = ("a.ttl", "@prefix x: <urn:one#> . x:Thing a hosp:Room .")
    second = ("b.ttl", "@prefix x: <urn:two#> . x:Thing a hosp:Room .")
    doc = scene(data=[first, second])
    ids = [n["id"] for n in doc["nodes"] if n["uri"].endswith("#Thing")]
    assert len(ids) == 2 and len(set(ids)) == 2


def test_two_files_with_one_graph_id_are_refused():
    twin = ("sub/chain.ttl", "data:Z a hosp:Room .")
    with pytest.raises(ValueError, match="chain"):
        scene(data=[CHAIN, twin])


# EXP-02, empty


def test_a_file_that_defines_no_node_adds_no_graph():
    empty = ("empty.ttl", "# nothing here\n")
    header = ("header.ttl", "<https://example.org/o4t/x> a owl:Ontology .")
    doc = scene(data=[CHAIN, empty, header])
    assert {g["id"] for g in doc["graphs"]} == {"tier3-test", "chain", "shapes"}


def test_a_data_directory_without_ttl_files_exits_2(tmp_path, capsys):
    data = tmp_path / "data"
    data.mkdir()
    (data / "notes.txt").write_text("not turtle")
    out = tmp_path / "out.json"
    assert main(["export", "--out", str(out), "--data", str(data)]) == 2
    assert ".ttl" in capsys.readouterr().err
    assert not out.exists()


def test_a_missing_data_directory_exits_2(tmp_path):
    out = tmp_path / "out.json"
    assert main(["export", "--out", str(out), "--data", str(tmp_path / "absent")]) == 2
    assert not out.exists()


def test_the_real_data_directory_still_exports(tmp_path):
    out = tmp_path / "scene.json"
    assert main(["export", "--out", str(out), "--data", str(ROOT / "data")]) == 0
    assert out.stat().st_size > 0


# EXP-02, ordering


def test_order_does_not_depend_on_input_order():
    many = ("many.ttl", "data:A hosp:note 'b', 'c', 'a' . data:A a hosp:Room .")
    flipped = ("many.ttl", "data:A hosp:note 'a', 'c', 'b' . data:A a hosp:Room .")
    other = ("other.ttl", "data:Z hosp:p data:A . data:Z a hosp:Room . data:M a hosp:Room .")
    forward = scene(data=[many, other])
    backward = scene(data=[other, flipped])
    assert dumps(forward) == dumps(backward)
    assert by_id(forward["nodes"])["A"]["properties"]["note"] == ["a", "b", "c"]
    keys = [(g["tier"], g["id"]) for g in forward["graphs"]]
    assert keys == sorted(keys)
    assert [n["id"] for n in forward["nodes"]] == sorted(n["id"] for n in forward["nodes"])
    assert [e["id"] for e in forward["edges"]] == sorted(e["id"] for e in forward["edges"])


def test_graphs_are_ordered_by_tier_then_id():
    names = [("zz.ttl", "data:Z a hosp:Room ."), ("aa.ttl", "data:Y a hosp:Room .")]
    upper = ("tier2-b.ttl", "hosp:Up a owl:Class .")
    doc = to_scene(
        [part(*SCHEMA), part(*upper)],
        [part(*n) for n in names],
    )
    assert [(g["tier"], g["id"]) for g in doc["graphs"]] == [
        (2, "tier2-b"),
        (3, "shapes"),
        (3, "tier3-test"),
        (4, "aa"),
        (4, "zz"),
    ]
