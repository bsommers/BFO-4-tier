import tomllib
from pathlib import Path

import ontology4tier


def test_version_matches_manifest():
    manifest = Path(__file__).parents[2] / "pyproject.toml"
    project = tomllib.loads(manifest.read_text(encoding="utf-8"))["project"]
    assert ontology4tier.__version__ == project["version"]
