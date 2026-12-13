"""T10: bad input exits 2; 0 means checked and clean, 1 means violations."""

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
        (["check", "--at", DURING], 0),
        (["check", "--at", "2026-11-28T00:00:00Z"], 1),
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
