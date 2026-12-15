"""T10: bad input exits 2; 0 means checked and clean, 1 means violations."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from ontology4tier.cli import main

ROOT = Path(__file__).parents[2]
DURING = "2026-11-25T12:00:00Z"


@pytest.fixture
def data(tmp_path):
    return Path(shutil.copytree(ROOT / "data", tmp_path / "data"))


def run(data, at=DURING):
    return main(["check", "--at", at, "--data", str(data)])


def edit(data, name, old, new):
    path = data / name
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_clean_data_exits_0(data, capsys):
    assert run(data) == 0
    assert capsys.readouterr().out == "no findings\n"


def test_violation_exits_1(data, capsys):
    edit(data, "hotel-ops.ttl", '"Available"', '"Available", "Occupied"')
    assert run(data) == 1
    assert capsys.readouterr().out.startswith("R1 data:Room_205: ")


@pytest.mark.parametrize(
    "name, old, new",
    [
        ("smart-building.ttl", "iot:isActive true .", "iot:isActive true"),
        ("smart-building.ttl", "data:res_8841 ;", "data:res_9999 ;"),
        ("hotel-ops.ttl", "data:Room_204 ;", "data:Room_999 ;"),
        ("hotel-ops.ttl", "2026-11-24T15:00:00Z", "2026-11-24T15:00:00"),
        ("hotel-ops.ttl", "2026-11-24T15:00:00Z", "2026-13-99T15:00:00Z"),
        ("smart-building.ttl", "iot:isActive true", 'iot:isActive "yes"^^xsd:boolean'),
    ],
    ids=["truncated", "unknown-reservation", "unknown-room", "naive", "no-such-date", "bad-bool"],
)
def test_bad_input_exits_2(data, capsys, name, old, new):
    edit(data, name, old, new)
    assert run(data) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and name in captured.err


@pytest.mark.parametrize("at", ["2026-11-25T12:00:00", "2026-11-25", "noon", ""])
def test_bad_time_exits_2(data, capsys, at):
    assert run(data, at) == 2
    assert capsys.readouterr().out == ""


def test_no_data_exits_2(tmp_path):
    assert run(tmp_path) == 2
    assert run(tmp_path / "absent") == 2


def test_header_only_data_exits_2(tmp_path):
    (tmp_path / "empty.ttl").write_text("# nothing\n", encoding="utf-8")
    assert run(tmp_path) == 2


def test_unexpected_failure_exits_2(data, monkeypatch):
    def boom(*_):
        raise RuntimeError("boom")

    monkeypatch.setattr("ontology4tier.cli.check", boom)
    assert run(data) == 2


@pytest.mark.parametrize(
    "args, code",
    [
        (["check", "--at", DURING, "--fresh"], 0),
        (["check", "--at", "2026-11-28T00:00:00Z", "--fresh"], 1),
        (["check"], 2),
        ([], 2),
    ],
    ids=["clean", "violation", "no-time", "no-command"],
)
def test_installed_command(tmp_path, args, code):
    command = shutil.which("o4t")
    assert command, "o4t is not installed"
    done = subprocess.run([command, *args], cwd=tmp_path, capture_output=True, check=False)
    assert done.returncode == code


# who-can-open (CLI-01, D-05)
def who(*args):
    return main(["who-can-open", *args])


def test_who_can_open_prints_the_grant(capsys):
    assert who("Room_204", "--at", DURING, "--fresh") == 0
    assert capsys.readouterr().out == "data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204\n"


def test_who_can_open_says_no_one(capsys):
    assert who("Room_205", "--at", DURING, "--fresh") == 0
    assert capsys.readouterr().out == "no one\n"


@pytest.mark.parametrize(
    "room, at",
    [
        ("Room_999", DURING),
        ("Room 204", DURING),
        ("Room_204> } #", DURING),
        ("", DURING),
        ("Room_204", "2026-11-25T12:00:00"),
        ("Room_204", "noon"),
    ],
    ids=["unknown", "space", "punctuation", "empty", "no-zone", "bad-time"],
)
def test_who_can_open_bad_input_exits_2(capsys, room, at):
    assert who(room, "--at", at, "--fresh") == 2
    assert capsys.readouterr().out == ""


def test_who_can_open_needs_a_time(capsys):
    assert who("Room_204") == 2
    assert capsys.readouterr().out == ""


def test_data_comment_marks_the_stay_in_progress():
    lines = (ROOT / "data" / "hotel-ops.ttl").read_text(encoding="utf-8").splitlines()
    assert any("stay in progress" in line and line.startswith("#") for line in lines)


# --overlay (D-06): replace same-named files, add new ones, ignore the state file.
EXTRA = """@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix data: <https://example.org/o4t/data#> .
@prefix mid: <https://example.org/o4t/mid#> .
data:guest_extra a mid:Person ; rdfs:label "Extra" .
"""


@pytest.fixture
def overlay(tmp_path):
    root = tmp_path / "overlay"
    (root / "data").mkdir(parents=True)
    (root / "ontology").mkdir()
    return root


def test_overlay_adds_a_new_file(overlay, capsys):
    (overlay / "data" / "extra.ttl").write_text(EXTRA, encoding="utf-8")
    assert main(["check", "--at", DURING, "--overlay", str(overlay)]) == 0
    assert capsys.readouterr().out == "no findings\n"
    assert main(["who-can-open", "Room_204", "--at", DURING, "--overlay", str(overlay)]) == 0


def test_overlay_replaces_a_same_named_file(overlay, capsys):
    text = (ROOT / "data" / "hotel-ops.ttl").read_text(encoding="utf-8")
    (overlay / "data" / "hotel-ops.ttl").write_text(
        text.replace('"Available"', '"Available", "Occupied"', 1), encoding="utf-8"
    )
    assert main(["check", "--at", DURING, "--overlay", str(overlay)]) == 1
    assert capsys.readouterr().out.startswith("R1 data:Room_205: ")


def test_overlay_ignores_the_state_file(overlay, capsys):
    from ontology4tier import cli

    state = Path(cli.STATE_DIR)
    assert main(["apply", str(ROOT / "events" / "check-out-8841.json")]) == 0
    assert (state / "state.ttl").is_file()
    (overlay / "data" / "extra.ttl").write_text(EXTRA, encoding="utf-8")
    capsys.readouterr()
    args = ["who-can-open", "Room_204", "--at", "2026-11-26T12:00:00Z", "--overlay", str(overlay)]
    assert main(args) == 0
    captured = capsys.readouterr()
    assert captured.out.startswith("data:guest_jane_doe") and "state file" not in captured.err


def test_overlay_can_replace_an_ontology_file(overlay, capsys):
    name = "tier3-hospitality.ttl"
    text = (ROOT / "ontology" / name).read_text(encoding="utf-8")
    (overlay / "ontology" / name).write_text(text + "\n# changed\n", encoding="utf-8")
    assert main(["check", "--at", DURING, "--overlay", str(overlay)]) == 0


def test_overlay_applies_to_export(overlay, tmp_path):
    (overlay / "data" / "extra.ttl").write_text(EXTRA, encoding="utf-8")
    plain, extended = tmp_path / "a.json", tmp_path / "b.json"
    assert main(["export", "--out", str(plain)]) == 0
    assert main(["export", "--out", str(extended), "--overlay", str(overlay)]) == 0
    assert "guest_extra" in extended.read_text(encoding="utf-8")
    assert "guest_extra" not in plain.read_text(encoding="utf-8")


def test_export_reads_the_seed_not_the_state(tmp_path):
    assert main(["apply", str(ROOT / "events" / "check-out-8841.json")]) == 0
    out = tmp_path / "scene.json"
    assert main(["export", "--out", str(out)]) == 0
    # The state has Room_204 "Dirty" after the check-out; the seed has it "Occupied".
    nodes = json.loads(out.read_text(encoding="utf-8"))["nodes"]
    room = next(n for n in nodes if n["id"] == "Room_204")
    assert room["properties"]["status"] == "Occupied"


@pytest.mark.parametrize("command", ["check", "who-can-open", "export"])
def test_bad_overlay_exits_2(tmp_path, capsys, command):
    top = tmp_path / "top"
    top.mkdir()
    (top / "x.ttl").write_text(EXTRA, encoding="utf-8")
    empty = tmp_path / "empty"
    (empty / "data").mkdir(parents=True)
    (empty / "data" / "notes.txt").write_text("no", encoding="utf-8")
    for bad in (tmp_path / "absent", top, empty):
        args = {
            "check": ["check", "--at", DURING],
            "who-can-open": ["who-can-open", "Room_204", "--at", DURING],
            "export": ["export", "--out", str(tmp_path / "o.json")],
        }[command]
        assert main([*args, "--overlay", str(bad)]) == 2
        assert capsys.readouterr().out == ""


def test_help_lists_the_options(capsys):
    assert main(["check", "--help"]) == 0
    out = capsys.readouterr().out
    assert "--data" in out and "--fresh" in out and "--overlay" in out
