"""The Pages site is current and its local links resolve."""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
DOCS = ROOT / "docs"


def pages():
    spec = importlib.util.spec_from_file_location("pages", ROOT / "scripts/make_pages.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_index_is_current():
    module = pages()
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


def test_articles_are_published_and_listed():
    module = pages()
    copies = {p.name: p.read_text(encoding="utf-8") for p in (DOCS / "articles").glob("*.md")}
    assert copies == module.article_copies(), "run python3 scripts/make_pages.py"
    assert sorted(copies) == sorted(name for name, _ in module.ARTICLES)
    for name, text in copies.items():
        links = re.findall(r"\]\(([^)#:]+)\)", text)
        missing = [t for t in links if not (DOCS / "articles" / t).is_file()]
        assert not missing, name


def test_screenshots_are_on_the_site_and_in_the_readme():
    module = pages()
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    shots = [src for src, *_ in module.SHOTS]
    assert sorted(shots) == sorted(f"assets/screenshots/{p.name}" for p in (DOCS / "assets/screenshots").glob("*.webp"))
    for src in shots:
        assert f'src="{src}"' in html, src
        assert f"docs/{src}" in readme, src
