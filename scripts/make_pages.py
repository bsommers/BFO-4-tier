"""Write docs/index.html, the GitHub Pages landing page. Run: python3 scripts/make_pages.py"""

import tomllib
from html import escape
from pathlib import Path

ROOT = Path(__file__).parents[1]
REPO = "bsommers/BFO-4-tier"
SITE = "https://bsommers.github.io/BFO-4-tier/"

QUICKSTART = [
    ("Install", "uv sync"),
    ("Check during the stay", "uv run o4t check --at 2026-11-25T12:00:00Z"),
    ("Check after it", "uv run o4t check --at 2026-11-28T00:00:00Z"),
    ("Try a refused check-in", "uv run o4t apply events/check-in-206.json"),
    ("Verify the repository", "scripts/verify.sh"),
]
# (category, name, description, document)
CATALOG = [
    ("tier", "Tier 1: upper", "BFO subset: continuant, occurrent, role, process", "ontology-model.md"),
    ("tier", "Tier 2: middle", "person, facility, artifact, information content", "ontology-model.md"),
    ("tier", "Tier 3: domain", "room, reservation, smart lock, mobile key, VLAN", "ontology-model.md"),
    ("tier", "Tier 4: instance", "Room 204, reservation 8841, mobile key 441", "usermanual/03-the-sample-stay.md"),
    ("tier", "Tier 3: tags", "SKOS data-sensitivity tags, read by no rule", "ontology-model.md"),
    ("rule", "R1 room status", "a room has exactly one of four statuses", "rules.md"),
    ("rule", "R2 mobile keys", "an active key needs a current, checked-in stay", "rules.md"),
    ("rule", "R3 isolation", "guest VLANs cannot reach restricted ones", "rules.md"),
    ("rule", "R4 purge", "no payment token or ID scan after check-out", "rules.md"),
    ("command", "o4t check --at TIME", "check rules R1-R4 at a time", "running.md"),
    ("command", "o4t check --data DIR", "check another directory of instances", "running.md"),
    ("command", "o4t apply EVENT.json", "check a guest in or out, or refuse", "running.md"),
    ("command", "o4t export", "write the scene file for the visualizer", "running.md"),
    ("command", "o4t who-can-open ROOM", "who may open a room at a time", "identity-and-access.md"),
    ("command", "scripts/verify.sh", "lint and tests", "running.md"),
    ("python", "who_can_open", "who may open a room at a time", "identity-and-access.md"),
    ("python", "merge_guests", "join guest records on loyalty number", "identity-and-access.md"),
]
VISUALIZER = "https://github.com/bsommers/ontology-graph-visualizer"
# (image, title, caption); captured with scripts/capture-visualizer.mjs
SHOTS = [
    (
        "assets/screenshots/software.webp",
        "Software delivery, four tiers in 3D",
        "The cloud, CI/CD, security and operations stack from the software delivery articles.",
    ),
    (
        "assets/screenshots/inspect.webp",
        "Follow one mobile key up the tiers",
        "Selecting Mobile Key #441 lights its lineage from the instance up to the upper ontology.",
    ),
    (
        "assets/screenshots/hotel.webp",
        "The hotel stack",
        "Hospitality, building devices and network security stacked from BFO down to instances.",
    ),
]
GALLERY = [
    ("diagrams/tiers.svg", "One door lock, followed up the four tiers"),
    ("diagrams/software-tiers.svg", "Software delivery: an image and a build, up the tiers"),
    ("diagrams/release-trace.svg", "Software delivery: from repository to running service"),
    ("diagrams/components.svg", "Components and data flow"),
    ("diagrams/access-path.svg", "The facts behind who can open Room 204"),
    ("diagrams/check-sequence.svg", "What o4t check does"),
    ("diagrams/key-entitlement-state.svg", "When a mobile key may stay active"),
    ("assets/examples/clean.svg", "A clean check"),
    ("assets/examples/stale-key.svg", "R2: a key left active after the stay"),
    ("assets/examples/two-statuses.svg", "R1: a room with two statuses"),
    ("assets/examples/check-out.svg", "R2 and R4 after check-out"),
    ("assets/examples/isolation.svg", "R3: a lost isolation claim"),
    ("assets/examples/bad-input.svg", "Bad input exits 2"),
    ("assets/examples/refused-check-in.svg", "A refused event changes nothing"),
]
ARTICLES = [
    ("what-is-a-4-tier-ontology.md", "What is a 4-tier ontology?"),
    ("why-you-need-4-tier-ontology.md", "Why you need a 4-tier ontology"),
    ("a-4-tier-ontology-for-software-delivery.md", "A 4-tier ontology for software delivery"),
    ("tracing-a-release-through-a-knowledge-graph.md", "Tracing a release through a knowledge graph"),
    ("why-four-tiers-in-a-hotel.md", "Why four tiers in a hotel"),
]
HUB = [
    ("usermanual/README.md", "User manual"),
    ("purpose.md", "Purpose and threat model"),
    ("architecture.md", "Architecture"),
    ("running.md", "Running"),
    ("how-to.md", "How-to"),
    ("ontology-model.md", "Ontology model"),
    ("rules.md", "Rules"),
    ("identity-and-access.md", "Identity and access"),
    ("diagrams/README.md", "Diagrams"),
    ("plans/001-four-tier-demo.md", "Plan 001"),
]


def article_copies():
    """The articles as the site serves them: docs/articles/, with links into docs/ rewritten."""
    return {
        source.name: source.read_text(encoding="utf-8").replace("](../docs/", "](../")
        for source in sorted((ROOT / "articles").glob("*.md"))
    }


def version():
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return manifest["project"]["version"]


def page():
    def count(category):
        return sum(1 for item in CATALOG if item[0] == category)

    quick = "".join(
        f'<div class="cmd"><span>{escape(label)}</span><code>{escape(cmd)}</code>'
        f'<button type="button" data-copy="{escape(cmd)}">Copy</button></div>'
        for label, cmd in QUICKSTART
    )
    pills = "".join(
        f'<button type="button" class="pill" data-filter="{f}" aria-pressed="{str(f == "all").lower()}">{f}</button>'
        for f in ["all", *dict.fromkeys(c for c, *_ in CATALOG)]
    )
    catalog = "".join(
        f'<button type="button" class="card item" data-category="{c}" data-md="{doc}">'
        f"<small>{c}</small><strong>{escape(name)}</strong><span>{escape(text)}</span></button>"
        for c, name, text, doc in CATALOG
    )
    gallery = "".join(
        f'<figure><button type="button" class="zoom"><img src="{src}" alt="{escape(cap)}" loading="lazy">'
        f"</button><figcaption>{escape(cap)}</figcaption></figure>"
        for src, cap in GALLERY
    )
    hub = "".join(
        f'<div class="card"><button type="button" data-md="{doc}">{escape(name)}</button>'
        f'<a href="{doc}" download>raw</a></div>'
        for doc, name in HUB
    )
    articles = "".join(
        f'<div class="card"><button type="button" data-md="articles/{doc}">{escape(name)}</button>'
        f'<a href="articles/{doc}" download>raw</a></div>'
        for doc, name in ARTICLES
    )
    shots = "".join(
        f'<figure><button type="button" class="zoom"><img src="{src}" alt="{escape(cap)}" '
        f'width="1920" height="1200"></button>'
        f"<figcaption><strong>{escape(name)}</strong> {escape(cap)}</figcaption></figure>"
        for src, name, cap in SHOTS
    )
    title = "4-tier ontology demo"
    pitch = (
        "One hotel stay modelled in four tiers, from a BFO upper ontology to live records, "
        "and checked against four safety rules."
    )
    return f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{pitch}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{pitch}">
<meta property="og:image" content="{SITE}assets/logo.png">
<link rel="icon" type="image/svg+xml" href="assets/icon.svg">
<link rel="stylesheet" href="assets/css/github-markdown-dark.css">
<link rel="stylesheet" href="assets/css/hljs.css">
<link rel="stylesheet" href="assets/css/katex.min.css">
<link rel="stylesheet" href="assets/css/site.css">
</head>
<body>
<main>
<header class="hero">
<img src="assets/logo.svg" alt="{title}" width="1200" height="360">
<p>{pitch}</p>
<ul class="stats">
<li><b>v{version()}</b>version</li>
<li><b>{count("tier")}</b>tiers</li>
<li><b>{count("rule")}</b>rules</li>
<li><b>{len(GALLERY)}</b>graphics</li>
</ul>
<nav><a href="https://github.com/{REPO}">GitHub repository</a>
<button type="button" data-md="usermanual/README.md">User manual</button>
<a href="#visualizer">3D views</a>
<a href="#articles">Articles</a>
<a href="#docs">Documentation</a></nav>
</header>

<section id="visualizer"><h2>See it in 3D</h2>
<p>Views from the companion <a href="{VISUALIZER}">Ontology Graph Visualizer</a>, which draws the tiers
as stacked plates. It carries its own sample data, so its counts differ from this repository's. Select a view to enlarge it.</p>
<div class="shots">{shots}</div></section>

<section><h2>Quickstart</h2><p>Needs Python 3.12+, uv and a checkout of the repository.</p>{quick}</section>

<section id="explorer"><h2>Explore</h2>
<input id="search" type="search" placeholder="Search tiers, rules, commands" aria-label="Search">
<div class="pills">{pills}</div>
<div class="grid">{catalog}</div>
<p id="none" hidden>Nothing matches.</p></section>

<section><h2>Diagrams and examples</h2><p>Select one to enlarge it.</p><div class="gallery">{gallery}</div></section>

<section id="articles"><h2>Articles</h2><div class="grid hub">{articles}</div></section>

<section id="docs"><h2>Documentation</h2><div class="grid hub">{hub}</div></section>

<section id="md-viewer" hidden data-repo="{REPO}" data-branch="main" data-docs-root="docs/">
<header class="md-toolbar"><span id="md-title"></span>
<a id="md-raw" target="_blank" rel="noopener">View raw</a>
<a id="md-download" download>Download .md</a>
<a id="md-github" target="_blank" rel="noopener">View on GitHub</a>
<button id="md-copy" type="button">Copy Markdown</button></header>
<nav id="md-toc" aria-label="On this page"></nav>
<article id="md-body" class="markdown-body"></article>
</section>
</main>
<dialog id="lightbox"><form method="dialog"><button>Close</button></form><img alt=""></dialog>
<script src="assets/site.js" defer></script>
<script type="module" src="assets/js/md-viewer.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    (ROOT / "docs" / "index.html").write_text(page(), encoding="utf-8")
    copies = ROOT / "docs" / "articles"
    copies.mkdir(exist_ok=True)
    for old in copies.glob("*.md"):
        old.unlink()
    for name, text in article_copies().items():
        (copies / name).write_text(text, encoding="utf-8")
