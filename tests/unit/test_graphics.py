"""Committed graphics are well formed and match what the commands print today."""

import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).parents[2]
EXAMPLES = ROOT / "docs" / "assets" / "examples"


def generator():
    spec = importlib.util.spec_from_file_location("graphics", ROOT / "scripts/render-graphics.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_examples_are_current():
    for name, svg in generator().render().items():
        committed = (EXAMPLES / f"{name}.svg").read_text(encoding="utf-8")
        assert committed == svg, f"{name}: run uv run python scripts/render-graphics.py"


def test_every_svg_parses_and_has_its_png():
    svgs = [p for folder in ("docs", "assets") for p in (ROOT / folder).rglob("*.svg")]
    assert svgs
    for svg in svgs:
        ET.parse(svg)
    for svg in [*EXAMPLES.glob("*.svg"), *(ROOT / "docs/diagrams").glob("*.svg")]:
        assert svg.with_suffix(".png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), svg.name
