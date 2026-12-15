"""Keeps a leftover state file from an earlier run out of every test."""

import pytest


@pytest.fixture(autouse=True)
def _isolated_state_dir(tmp_path_factory, monkeypatch):
    monkeypatch.setattr("ontology4tier.cli.STATE_DIR", tmp_path_factory.mktemp("state") / "state")
