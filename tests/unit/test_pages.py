"""The Pages site is current and its local links resolve."""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
DOCS = ROOT / "docs"


def test_index_is_current():
    spec = importlib.util.spec_from_file_location("pages", ROOT / "scripts/make_pages.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    committed = (DOCS / "index.html").read_text(encoding="utf-8")
    assert committed == module.page(), "run python3 scripts/make_pages.py"


def test_local_links_resolve():
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    targets = re.findall(r'(?:src|href|data-md)="([^"#]+)"', html)
    local = [t for t in targets if not t.startswith(("https://", "http://"))]
    assert "assets/js/md-viewer.js" in local
    missing = [t for t in local if not (DOCS / t).is_file()]
    assert not missing
    assert (DOCS / ".nojekyll").is_file()
