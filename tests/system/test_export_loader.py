"""T13: the visualizer's own loader accepts the export, and its checkout is not changed."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from ontology4tier.cli import main

SCRIPT = Path(__file__).with_name("load_scene.mjs")


def checkout_status(ogv):
    command = ["git", "-C", ogv, "status", "--porcelain"]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def test_visualizer_loader_accepts_the_export(tmp_path):
    ogv = os.environ.get("OGV_DIR")
    if not ogv:
        pytest.skip("OGV_DIR not set")
    node = shutil.which("node")
    assert node, "node is not on PATH"
    before = checkout_status(ogv)
    scene = tmp_path / "scene.json"
    assert main(["export", "--out", str(scene)]) == 0

    def load(path):
        command = [node, str(SCRIPT), ogv, str(path), str(tmp_path / "vite-cache")]
        return subprocess.run(command, capture_output=True, text=True, check=False, timeout=120)

    done = load(scene)
    assert (done.returncode, done.stdout) == (0, "ok\n"), done.stdout + done.stderr

    # A document the loader must refuse, so that a pass above means something.
    wrong = tmp_path / "wrong.json"
    document = json.loads(scene.read_text(encoding="utf-8"))
    wrong.write_text(json.dumps({**document, "schemaVersion": "2.0.0"}), encoding="utf-8")
    assert load(wrong).returncode != 0

    assert checkout_status(ogv) == before
