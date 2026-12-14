"""Draw each how-to recipe from the real command output, and rasterize the diagrams.

Run: uv run python scripts/render-graphics.py  (needs Inkscape and Mermaid CLI for the PNGs)
"""

import contextlib
import io
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from ontology4tier.cli import main as o4t

ROOT = Path(__file__).parents[1]
EXAMPLES = ROOT / "docs" / "assets" / "examples"
DIAGRAMS = ROOT / "docs" / "diagrams"
BG, BAR, CYAN, GREEN, AMBER, TEXT, DIM = (
    "#07090f", "#111b2b", "#00e5ff", "#00ff9d", "#ffc857", "#e6f6ff", "#7f97ad"
)
MONO = "ui-monospace, 'Cascadia Code', 'Fira Code', Menlo, Consolas, monospace"
DURING = "2026-11-25T12:00:00Z"
CHECK_OUT = """
data:CheckOut_8841 a hosp:CheckOutEvent ;
    mid:occurredAt "2026-11-25T09:30:00Z"^^xsd:dateTime ;
    hosp:settlesReservation data:res_8841 .
"""

# name: (title, what changed, check time, edit as (file, old, new) with old="" to append)
RECIPES = {
    "clean": ("During the stay", "sample data, unchanged", DURING, None),
    "stale-key": ("After the stay", "sample data, unchanged", "2026-11-28T00:00:00Z", None),
    "two-statuses": (
        "A room with two statuses",
        'Room 205 is both "Available" and "Occupied"',
        DURING,
        ("hotel-ops.ttl", 'hosp:status "Available" .', 'hosp:status "Available", "Occupied" .'),
    ),
    "check-out": (
        "Check out, forget to clean up",
        "a check-out event is appended",
        DURING,
        ("hotel-ops.ttl", "", CHECK_OUT),
    ),
    "isolation": (
        "A lost isolation claim",
        "the guest VLAN no longer says it is isolated from the POS VLAN",
        DURING,
        (
            "security-network.ttl",
            "data:POS_VLAN, data:BackOffice_VLAN .",
            "data:BackOffice_VLAN .",
        ),
    ),
    "bad-input": (
        "Bad input is never a pass",
        "the mobile key names a reservation that does not exist",
        DURING,
        ("smart-building.ttl", "data:res_8841 ;", "data:res_9999 ;"),
    ),
}


def run(at, edit):
    """(command, output lines, exit code) of a real check on a scratch copy of the data."""
    with tempfile.TemporaryDirectory() as scratch:
        data = Path(shutil.copytree(ROOT / "data", Path(scratch) / "data"))
        if edit:
            name, old, new = edit
            text = (data / name).read_text(encoding="utf-8")
            if old not in text:
                raise ValueError(f"{name} no longer contains {old!r}")
            text = text.replace(old, new, 1) if old else text + new
            (data / name).write_text(text, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = o4t(["check", "--at", at, "--data", str(data)])
    command = f"o4t check --at {at}" + (" --data output/scratch" if edit else "")
    return command, out.getvalue().splitlines(), code


def card(title, change, command, lines, code):
    """A terminal window: the change made, the command, its output and exit code."""
    verdict, colour = {0: ("clean", GREEN), 1: ("findings", AMBER), 2: ("not checked", AMBER)}[code]
    rows = [(f"# {change}", DIM), (f"$ uv run {command}", CYAN)]
    rows += [(line, TEXT) for line in lines]
    rows += [(f"exit {code}: {verdict}", colour)]
    width = max(720, 56 + 10 * max(len(text) for text, _ in rows))
    height = 76 + 26 * len(rows)
    body = [
        f'<rect width="{width}" height="{height}" rx="12" fill="{BG}"/>',
        f'<rect width="{width}" height="40" rx="12" fill="{BAR}"/>',
        *(f'<circle cx="{22 + 20 * i}" cy="20" r="6" fill="{c}"/>'
          for i, c in enumerate((AMBER, CYAN, GREEN))),
        (
            f'<text x="96" y="25" font-family="{MONO}" font-size="14" fill="{TEXT}">'
            f"{escape(title)}</text>"
        ),
        *(f'<text x="24" y="{72 + 26 * i}" font-family="{MONO}" font-size="14" fill="{fill}">'
          f"{escape(text)}</text>" for i, (text, fill) in enumerate(rows)),
    ]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def refusal():
    """(command, output lines, exit code) of a real check-in that the rules refuse."""
    with tempfile.TemporaryDirectory() as scratch:
        out = io.StringIO()
        event = ROOT / "events" / "check-in-206.json"
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = o4t(["apply", str(event), "--out", scratch])
    return "o4t apply events/check-in-206.json", out.getvalue().splitlines(), code


def render():
    cards = {
        name: card(title, change, *run(at, edit))
        for name, (title, change, at, edit) in RECIPES.items()
    }
    cards["refused-check-in"] = card(
        "A refused event changes nothing", "Room 206 is out of order", *refusal()
    )
    return cards


def tool(name):
    found = shutil.which(name)
    if not found:
        raise SystemExit(f"SVGs written; install {name} to render the PNGs")
    return found


def main():
    EXAMPLES.mkdir(parents=True, exist_ok=True)
    for name, svg in render().items():
        (EXAMPLES / f"{name}.svg").write_text(svg, encoding="utf-8")
    for svg in sorted(EXAMPLES.glob("*.svg")):
        png = svg.with_suffix(".png")
        command = [tool("inkscape"), str(svg), "--export-type=png", "--export-dpi=192"]
        subprocess.run([*command, f"--export-filename={png}"], check=True, capture_output=True)
    # Mermaid draws labels as HTML, which Inkscape cannot rasterize, so mmdc makes these.
    for source in sorted(DIAGRAMS.glob("*.mmd")):
        for suffix in (".svg", ".png"):
            command = [tool("mmdc"), "-i", str(source), "-o", str(source.with_suffix(suffix))]
            subprocess.run([*command, "-b", "white", "-s", "2"], check=True, capture_output=True)


if __name__ == "__main__":
    main()
