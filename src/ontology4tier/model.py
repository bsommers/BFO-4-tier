"""Which model files a command loads: the seed data, a state file from an earlier run, or an overlay."""

from pathlib import Path

from rdflib import Graph

from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]


def _turtle_files(directory: Path) -> dict[str, Path]:
    return {p.name: p for p in sorted(directory.glob("*.ttl")) if p.is_file()}


def model_files(data: Path, overlay: Path | None = None) -> tuple[list[Path], list[Path]]:
    """The ontology files (tiers 1-3) and the instance files in `data`.

    An overlay directory holds `ontology/` and `data/`. A file there replaces the main file of
    the same name, and a new name is added.
    """
    schema = _turtle_files(ROOT / "ontology")
    instances = _turtle_files(data)
    if overlay is not None:
        if not overlay.is_dir():
            raise ValueError(f"overlay is not a directory: {overlay}")
        if _turtle_files(overlay):
            raise ValueError(f"{overlay} holds .ttl files at its top level; use ontology/ or data/")
        extra_schema = _turtle_files(overlay / "ontology")
        extra_instances = _turtle_files(overlay / "data")
        if not (extra_schema or extra_instances):
            raise ValueError(f"no .ttl files in {overlay}/ontology or {overlay}/data")
        schema |= extra_schema
        instances |= extra_instances
    if not instances:
        raise ValueError(f"no .ttl files in {data}")
    return [schema[n] for n in sorted(schema)], [instances[n] for n in sorted(instances)]


def load_model(data: Path = ROOT / "data", overlay: Path | None = None) -> tuple[Graph, Graph]:
    """The four tiers as one graph, and the ontology (tiers 1-3) alone."""
    schema, instances = model_files(data, overlay)
    return load(schema + instances), load(schema)


def resolve_data(
    data: Path | None, fresh: bool, overlay: Path | None, state_dir: Path
) -> tuple[Path, Path | None]:
    """The instance directory to load, and the state file it is, if any.

    An explicit directory wins. Then the seed data when asked to start fresh or to overlay.
    Then the state of an earlier `apply`, and last the seed data.
    """
    if data is not None:
        return data, None
    if fresh or overlay is not None:
        return ROOT / "data", None
    state = state_dir / "state.ttl"
    if state.is_file():
        return state_dir, state
    return ROOT / "data", None
