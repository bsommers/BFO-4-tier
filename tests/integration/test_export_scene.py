"""T12: the export matches its schema, includes the rule shapes and is byte-identical."""

import json
import os
import random
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

from ontology4tier.cli import ROOT, model_files
from ontology4tier.export import dumps, to_scene
from ontology4tier.loader import load_parts

SCHEMA = json.loads((ROOT / "schemas" / "scene-1.0.0.schema.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def parts():
    schema, instances = model_files(ROOT / "data")
    loaded, _ = load_parts(schema + instances)
    return loaded[: len(schema)], loaded[len(schema) :]


@pytest.fixture(scope="module")
def doc(parts):
    return to_scene(*parts)


def by_id(items):
    return {item["id"]: item for item in items}


def test_schema_is_a_valid_schema_and_the_export_matches_it(doc):
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    jsonschema.validate(doc, SCHEMA, cls=jsonschema.Draft202012Validator)


def test_schema_rejects_extra_fields_and_other_versions(doc):
    validator = jsonschema.Draft202012Validator(SCHEMA)
    assert not validator.is_valid({**doc, "extra": 1})
    assert not validator.is_valid({**doc, "schemaVersion": "2.0.0"})
    node = {**doc["nodes"][0], "surprise": True}
    assert not validator.is_valid({**doc, "nodes": [node]})
    edge = {**doc["edges"][0], "surprise": True}
    assert not validator.is_valid({**doc, "edges": [edge]})
    graph = {**doc["graphs"][0], "surprise": True}
    assert not validator.is_valid({**doc, "graphs": [graph]})


def test_rules_the_schema_cannot_express(doc):
    graphs = by_id(doc["graphs"])
    nodes = by_id(doc["nodes"])
    assert len(graphs) == len(doc["graphs"])
    assert len(nodes) == len(doc["nodes"])
    assert len(by_id(doc["edges"])) == len(doc["edges"])
    for node in doc["nodes"]:
        assert node["graphId"] in graphs
        assert node["tier"] == graphs[node["graphId"]]["tier"]
    for edge in doc["edges"]:
        assert edge["source"] in nodes
        assert edge["target"] in nodes


def test_two_runs_with_different_hash_seeds_are_byte_identical(tmp_path):
    outputs = []
    for seed in ("1", "2"):
        target = tmp_path / f"scene{seed}.json"
        env = {**os.environ, "PYTHONHASHSEED": seed}
        command = [sys.executable, "-m", "ontology4tier.cli", "export", "--out", str(target)]
        done = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
        assert done.returncode == 0, done.stderr
        outputs.append(target.read_bytes())
    assert outputs[0] == outputs[1]


def test_load_order_does_not_change_the_bytes(parts, doc):
    schema, data = parts
    expected = dumps(doc)
    assert dumps(to_scene(schema[::-1], data[::-1])) == expected
    shuffler = random.Random(7)
    for _ in range(3):
        a, b = list(schema), list(data)
        shuffler.shuffle(a)
        shuffler.shuffle(b)
        assert dumps(to_scene(a, b)) == expected


def test_anchors(doc):
    nodes = by_id(doc["nodes"])
    graphs = by_id(doc["graphs"])
    assert (nodes["MobileKey_441"]["tier"], nodes["MobileKey_441"]["graphId"]) == (
        4,
        "smart-building-iot",
    )
    assert (nodes["hosp:Room"]["tier"], nodes["hosp:Room"]["graphId"]) == (3, "hosp-domain")
    assert nodes["mid:InformationContentEntity"]["tier"] == 2
    assert nodes["bfo:MaterialEntity"]["tier"] == 1
    assert nodes["CheckIn_8841"]["kind"] == "event"
    shape = nodes["rules:R2-active"]
    assert shape["kind"] == "shape"
    assert shape["constraints"]
    assert graphs["shapes"]["tier"] == 3
    edges = by_id(doc["edges"])
    assert "Room_204|rdf:type|hosp:Room" in edges


def test_key_lineage_reaches_bfo_entity(doc):
    out = {}
    for edge in doc["edges"]:
        out.setdefault(edge["source"], []).append(edge)
    (first,) = [e for e in out["MobileKey_441"] if e["predicate"] == "rdf:type"]
    seen = {first["target"]}
    todo = [first["target"]]
    while todo:
        for edge in out.get(todo.pop(), []):
            if edge["predicate"] == "rdfs:subClassOf" and edge["target"] not in seen:
                seen.add(edge["target"])
                todo.append(edge["target"])
    assert "bfo:Entity" in seen


def test_shape_nodes_point_at_their_target_classes(doc):
    nodes = by_id(doc["nodes"])
    shapes = [n for n in doc["nodes"] if n["kind"] == "shape"]
    assert shapes
    for shape in shapes:
        assert shape["graphId"] == "shapes"
        assert shape["sourceRef"] == "hotel.shacl.ttl"
    targets = [e for e in doc["edges"] if e["predicate"] == "sh:targetClass"]
    assert targets
    assert all(nodes[e["source"]]["kind"] == "shape" for e in targets)
    assert "rules:R2-active|sh:targetClass|iot:MobileKey" in by_id(doc["edges"])


def test_no_value_contains_the_repository_path(doc):
    text = dumps(doc)
    assert str(ROOT) not in text
    assert str(Path.home()) not in text
