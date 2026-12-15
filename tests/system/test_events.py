"""T07: check-in then check-out through the command line; replaying either changes nothing."""

import json
import shutil
from pathlib import Path

import pytest
from rdflib import RDF, Literal, Namespace

from ontology4tier import cli
from ontology4tier.cli import main
from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
EVENTS = ROOT / "events"
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
MID = Namespace("https://example.org/o4t/mid#")


def graph_of(directory):
    return load(sorted((ROOT / "ontology").glob("*.ttl")) + sorted(directory.glob("*.ttl")))


def apply(name, data, out):
    return main(["apply", str(EVENTS / name), "--data", str(data), "--out", str(out)])


def test_a_whole_stay(tmp_path):
    out = tmp_path / "state"
    assert apply("check-in-8850.json", ROOT / "data", out) == 0
    inside = graph_of(out)
    assert inside.value(DATA.Room_205, HOSP.status) == Literal("Occupied")
    assert inside.value(DATA.MobileKey_8850, IOT.isActive).toPython() is True
    assert inside.value(DATA.MobileKey_8850, IOT.unlocksDevice) == DATA.Door_Lock_205
    assert inside.value(DATA.Thermostat_205, IOT.mode) == Literal("Comfort")
    assert inside.value(DATA.Thermostat_205, IOT.targetTempCelsius).toPython() == 21
    assert inside.value(DATA.Lighting_205, IOT.activeScene) == Literal("Welcome")
    assert inside.value(DATA.guest_sam_rivera, IOT.assignedToVLAN) == DATA.Guest_VLAN_205
    assert (DATA.AuditLog_CheckIn_8850, MID.records, DATA.CheckIn_8850) in inside
    assert main(["check", "--at", "2026-11-25T15:30:00Z", "--data", str(out)]) == 0

    assert apply("check-in-8850.json", out, out) == 0
    assert set(graph_of(out)) == set(inside)


def test_check_out_revokes_and_purges(tmp_path):
    out = tmp_path / "state"
    assert apply("check-out-8841.json", ROOT / "data", out) == 0
    after = graph_of(out)
    assert after.value(DATA.MobileKey_441, IOT.isActive).toPython() is False
    for item in (DATA.PaymentToken_8841, DATA.IDScan_8841):
        assert (item, None, None) not in after and (None, None, item) not in after
    assert after.value(DATA.Room_204, HOSP.status) == Literal("Dirty")
    assert after.value(DATA.Thermostat_204, IOT.mode) == Literal("Eco")
    assert after.value(DATA.Lighting_204, IOT.activeScene) == Literal("Off")
    assert after.value(DATA.guest_jane_doe, IOT.assignedToVLAN) is None
    assert (DATA.AuditLog_99204, RDF.type, MID.AuditLog) in after  # earlier entries are kept
    assert (DATA.AuditLog_CheckOut_8841, MID.records, DATA.CheckOut_8841) in after
    assert main(["check", "--at", "2026-11-28T00:00:00Z", "--data", str(out)]) == 0

    assert apply("check-out-8841.json", out, out) == 0
    assert set(graph_of(out)) == set(after)
    # The earlier check-in replayed after check-out must not reopen the room.
    assert apply("check-in-8841.json", out, out) == 0
    assert set(graph_of(out)) == set(after)


def test_a_refused_event_exits_1_and_writes_nothing(tmp_path, capsys):
    out = tmp_path / "state"
    assert apply("check-in-206.json", ROOT / "data", out) == 1
    assert capsys.readouterr().out.startswith("R1 data:Room_206: ")
    assert not out.exists()


def test_apply_will_not_write_beside_other_data(tmp_path):
    data = Path(shutil.copytree(ROOT / "data", tmp_path / "data"))
    before = {p.name: p.read_bytes() for p in data.iterdir()}
    assert apply("check-out-8841.json", data, data) == 2
    assert {p.name: p.read_bytes() for p in data.iterdir()} == before


@pytest.mark.parametrize(
    "change",
    [{"reservation": "res_9999"}, {"at": "2026-11-25T15:30:00"}, {"room": "999"}, {"room": "204"}],
    ids=["unknown-reservation", "naive", "unknown-room", "not-the-reserved-room"],
)
def test_bad_events_exit_2(tmp_path, change):
    event = json.loads((EVENTS / "check-in-8850.json").read_text(encoding="utf-8"))
    path = tmp_path / "event.json"
    path.write_text(json.dumps(event | change), encoding="utf-8")
    out = tmp_path / "state"
    assert main(["apply", str(path), "--out", str(out)]) == 2
    assert not out.exists()


# D-06: later commands continue from the state file; --fresh goes back to the seed data.
STAY_OVER = "2026-11-27T12:00:00Z"
AFTER_CHECK_OUT = "2026-11-26T12:00:00Z"


def state_dir():
    return Path(cli.STATE_DIR)


def chain():
    assert main(["apply", str(EVENTS / "check-in-8850.json")]) == 0
    assert main(["apply", str(EVENTS / "check-out-8841.json")]) == 0


def test_apply_chains_and_check_reads_the_state(capsys):
    chain()
    capsys.readouterr()
    assert (state_dir() / "state.ttl").is_file()
    assert main(["check", "--at", STAY_OVER]) == 0
    captured = capsys.readouterr()
    assert captured.out == "no findings\n"
    assert "using state file" in captured.err and "--fresh" in captured.err
    assert main(["check", "--at", STAY_OVER, "--fresh"]) == 1
    assert "using state file" not in capsys.readouterr().err


def test_who_can_open_reads_the_state(capsys):
    chain()
    capsys.readouterr()
    assert main(["who-can-open", "Room_204", "--at", AFTER_CHECK_OUT]) == 0
    captured = capsys.readouterr()
    assert captured.out == "no one\n" and "using state file" in captured.err
    assert main(["who-can-open", "Room_204", "--at", AFTER_CHECK_OUT, "--fresh"]) == 0
    assert capsys.readouterr().out == "data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204\n"


def test_the_state_line_is_on_stderr_only(capsys):
    chain()
    capsys.readouterr()
    main(["check", "--at", STAY_OVER])
    assert "state file" not in capsys.readouterr().out


def test_fresh_leaves_the_state_alone_and_apply_fresh_overwrites_it():
    chain()
    path = state_dir() / "state.ttl"
    first = path.read_bytes()
    assert main(["check", "--at", STAY_OVER, "--fresh"]) == 1
    assert path.read_bytes() == first
    assert main(["apply", str(EVENTS / "check-in-8850.json"), "--fresh"]) == 0
    assert path.read_bytes() != first
    inside = graph_of(state_dir())
    assert inside.value(DATA.MobileKey_441, IOT.isActive).toPython() is True


def test_explicit_data_wins_over_the_state(capsys):
    chain()
    capsys.readouterr()
    assert main(["check", "--at", STAY_OVER, "--data", str(ROOT / "data")]) == 1
    assert "using state file" not in capsys.readouterr().err


def test_data_with_fresh_exits_2(capsys):
    assert main(["check", "--at", STAY_OVER, "--data", str(ROOT / "data"), "--fresh"]) == 2
    assert capsys.readouterr().out == ""
    assert main(["apply", str(EVENTS / "check-in-8850.json"), "--data", "x", "--fresh"]) == 2


@pytest.mark.parametrize(
    "args",
    [["check", "--at", STAY_OVER], ["who-can-open", "Room_204", "--at", STAY_OVER]],
    ids=["check", "who-can-open"],
)
def test_a_corrupt_state_exits_2_and_never_uses_the_seed(capsys, args):
    state_dir().mkdir(parents=True)
    (state_dir() / "state.ttl").write_text("data:x a .\n", encoding="utf-8")
    assert main(args) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and "state.ttl" in captured.err


def test_a_corrupt_state_stops_apply_too(capsys):
    state_dir().mkdir(parents=True)
    (state_dir() / "state.ttl").write_text("data:x a .\n", encoding="utf-8")
    assert main(["apply", str(EVENTS / "check-in-8850.json")]) == 2
    assert "state.ttl" in capsys.readouterr().err
