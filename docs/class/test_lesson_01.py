"""Lesson 1: sort hotel terms into the four tiers. `answers.json` gives a tier per term."""

import json
from pathlib import Path

from ontology4tier.export import to_scene
from ontology4tier.loader import load_parts
from ontology4tier.model import ROOT, model_files

TERMS = [
    "bfo:MaterialEntity",
    "bfo:Role",
    "bfo:Process",
    "mid:Person",
    "mid:InformationContentEntity",
    "hosp:Reservation",
    "hosp:GuestRole",
    "iot:MobileKey",
    "iot:VLAN",
    "Room_204",
    "MobileKey_441",
]
MAX_BYTES = 64 * 1024


def no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    keys = [key for key, _ in pairs]
    repeated = sorted({key for key in keys if keys.count(key) > 1})
    if repeated:
        raise ValueError(f"key given twice: {repeated[0]}")
    return dict(pairs)


def read_answers(path: Path) -> dict:
    assert path.is_file(), f"answers.json is missing: {path.name}"
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    assert len(raw) <= MAX_BYTES, f"answers.json is larger than {MAX_BYTES} bytes"
    try:
        answers = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys)
    except (ValueError, UnicodeDecodeError) as problem:
        raise AssertionError(f"answers.json is not valid JSON: {problem}") from None
    assert isinstance(answers, dict), "answers.json must be one JSON object, term -> tier"
    return answers


def scene_tiers() -> dict[str, int]:
    """The tier the export gives each term in the main model."""
    schema, instances = model_files(ROOT / "data")
    parts, _ = load_parts(schema + instances)
    scene = to_scene(parts[: len(schema)], parts[len(schema) :])
    return {node["id"]: node["tier"] for node in scene["nodes"]}


def test_exercise(work: Path) -> None:
    answers = read_answers(work / "answers.json")
    wrong_keys = sorted(set(answers) ^ set(TERMS))
    assert not wrong_keys, f"answers.json needs exactly the listed terms; check: {wrong_keys}"
    unanswered = [t for t in TERMS if not _is_tier(answers[t])]
    assert not unanswered, f"give each of these a tier from 1 to 4: {unanswered}"
    tiers = scene_tiers()
    wrong = [term for term in TERMS if answers[term] != tiers[term]]
    assert not wrong, f"these terms are in a different tier: {wrong}"


def _is_tier(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 4
