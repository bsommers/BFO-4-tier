---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
# Technology Stack

**Analysis Date:** 2026-12-13

## Languages

**Primary:**
- Python >=3.12 - Core library and CLI (`src/ontology4tier/`), tests (`tests/`), build/render scripts (`scripts/*.py`)
- TypeScript 5.9.3 - In-page Markdown viewer and site tooling (`site-src/md-viewer.ts`, `site-src/tsconfig.json`)
- JavaScript (ES modules, Node) - Build and smoke scripts (`site-src/build.mjs`, `site-src/smoke.mjs`, `scripts/capture-visualizer.mjs`)

**Secondary:**
- Turtle (RDF) - Ontology tiers, data and shapes (`ontology/*.ttl`, `data/*.ttl`, `shapes/hotel.shacl.ttl`)
- SPARQL - Query files (`queries/tagged.rq`, `queries/who_can_open.rq`)
- JSON - Check-in/check-out event payloads (`events/*.json`)
- Bash - Verification runner (`scripts/verify.sh`)
- Markdown/HTML/SVG - Documentation, articles (`docs/`, `articles/`, `README.md`), generated graphics (`assets/`)

## Runtime

**Environment:**
- CPython 3.12+ (`pyproject.toml` `requires-python = ">=3.12"`)
- Node.js (version not pinned; no `.nvmrc` present) - required only for `site-src/` tooling

**Package Manager:**
- Python: `uv` (lockfile `uv.lock` present, managed with `uv`); build backend `hatchling` (`pyproject.toml` `[build-system]`)
- Node: npm (`site-src/package-lock.json` present)
- Lockfiles: Python present (`uv.lock`), Node present (`site-src/package-lock.json`)

## Frameworks

**Core:**
- `rdflib` >=7 - RDF graph model, parsing and serialization; used across `src/ontology4tier/` (`loader.py`, `events.py`, `access.py`, `identity.py`, `cli.py`)
- `pyshacl` >=0.40.2 - SHACL validation against `shapes/hotel.shacl.ttl`
- `owlrl` (transitive via pyshacl) - OWL RL reasoning
- argparse (stdlib) - CLI, entry point `o4t = ontology4tier.cli:main`

**Testing:**
- `pytest` >=8 (dev group) - Test runner; `addopts = "--import-mode=importlib"`, `testpaths = ["tests"]` (`pyproject.toml`)
- Playwright Core 1.66.0 (`site-src` devDependency) - Browser smoke tests (`site-src/smoke.mjs`)

**Build/Dev:**
- `ruff` >=0.6 (dev group) - Lint/format; `line-length = 100`, excludes `output`, `articles`, `spec` (`pyproject.toml` `[tool.ruff]`)
- `hatchling` - Python packaging backend
- `esbuild` 0.28.2 - Bundles `site-src/md-viewer.ts` into `docs/assets/js/` (`site-src/build.mjs`)
- TypeScript 5.9.3 - Typecheck via `npm run typecheck` (`tsc --noEmit -p .`)
- `scripts/verify.sh` - Tiered verification runner (lint, smoke, unit, integration, system, perf, stress, torture, security); writes results to `target/verify/`

## Key Dependencies

**Critical (Python, from `uv.lock`):**
- `rdflib` - Graph model underpinning the whole ontology pipeline
- `pyshacl` - SHACL conformance checks
- `owlrl`, `html5rdf` - RDF/OWL support pulled in by `pyshacl`/`rdflib`
- `pytest`, `ruff` - Dev tooling
- `prettytable`, `colorama`, `pygments`, `wcwidth`, `packaging`, `pyparsing`, `iniconfig`, `pluggy` - Transitive support packages

**Critical (Node, from `site-src/package.json`):**
- `marked` 15.0.12 with `marked-alert`, `marked-footnote`, `marked-gfm-heading-id`, `marked-highlight`, `marked-katex-extension` - Markdown rendering
- `mermaid` 11.17.2 - Diagram rendering in the site viewer
- `katex` 0.16.47 - Math rendering
- `highlight.js` 11.12.0 - Code highlighting
- `dompurify` 3.5.1 - HTML sanitization of rendered Markdown
- `github-markdown-css` 5.9.0 - Stylesheet copied into `docs/assets/css/`

**Infrastructure / external tools (not package-managed):**
- `inkscape` (CLI) - SVG to PNG export; invoked by `scripts/render-graphics.py` and `scripts/make_brand.py` (located via `shutil.which`)

## Configuration

**Environment:**
- No environment-variable reads detected in project Python or TypeScript source
- No `.env` requirement detected; no runtime secrets required
- Output directory `output/` is git-ignored except `output/README.md` (`.gitignore`)

**Build:**
- `pyproject.toml` - project metadata, dependencies, script entry point, pytest and ruff config
- `uv.lock` - pinned Python dependency graph
- `site-src/package.json`, `site-src/package-lock.json`, `site-src/tsconfig.json` - Node/TypeScript config
- `site-src/build.mjs` - esbuild bundling into `docs/assets/` (output dir `docs/assets/js/` with `chunks/` and `css/`)
- `scripts/verify.sh` - verification pipeline config (stages auto-discovered from `tests/<tier>/`)
- `.gitignore` - ignores `.venv/`, `target/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `site-src/node_modules/`, `output/*`

## Platform Requirements

**Development:**
- Python 3.12+ with `uv`
- Node.js and npm for `site-src/` work (typecheck, build, smoke)
- Inkscape on PATH for graphic rendering scripts
- Chromium-compatible browser for Playwright-based smoke/capture scripts

**Production:**
- Static site: GitHub Pages, published from `docs/` (site base URL defined in `scripts/make_pages.py`)
- Python package is a local demo library/CLI; no deployed runtime service detected

---

*Stack analysis: 2026-12-13*
