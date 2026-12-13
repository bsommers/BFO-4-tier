"""Write the logo and icon SVGs, then render PNGs with Inkscape. Run: python3 scripts/make_brand.py"""

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
BG, GRID, CYAN, SKY, GREEN, TEXT = "#07090f", "#14263a", "#00e5ff", "#38bdf8", "#00ff9d", "#e6f6ff"
TIER_COLOURS = (GREEN, CYAN, SKY, "#818cf8")  # tier 1 (top) to tier 4 (bottom)

# 5x7 pixel letters, one string per row, so the wordmark never depends on installed fonts.
FONT = {
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
}


def svg(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n{body}\n</svg>\n"
    )


def emblem(cx, cy, size, stroke):
    """Four isometric plates, narrowest (tier 1) on top, centred on (cx, cy)."""
    cy -= size * 0.12  # the wide bottom plate reaches further down than the top reaches up
    parts = []
    for tier in (3, 2, 1, 0):  # bottom first, so upper plates cover lower ones
        half = size * (0.20 + 0.10 * tier)
        y = cy + size * 0.17 * (tier - 1.5)
        h, depth = half / 2, size * 0.045
        colour = TIER_COLOURS[tier]
        top = f"{cx},{y - h} {cx + half},{y} {cx},{y + h} {cx - half},{y}"
        side = (
            f"{cx - half},{y} {cx},{y + h} {cx + half},{y} "
            f"{cx + half},{y + depth} {cx},{y + h + depth} {cx - half},{y + depth}"
        )
        for points, fill in ((side, colour), (top, BG)):
            parts.append(
                f'<polygon points="{points}" fill="{fill}" fill-opacity="{1 if fill == BG else 0.3}" '
                f'stroke="{colour}" stroke-width="{stroke}" stroke-linejoin="round"/>'
            )
        parts.append(f'<polygon points="{top}" fill="{colour}" fill-opacity="0.14"/>')
    apex = cy - size * 0.255
    parts.append(f'<circle cx="{cx}" cy="{apex}" r="{size * 0.04}" fill="{GREEN}"/>')
    return "\n".join(parts)


def pixels(text, x, y, cell, fill):
    rects, cursor = [], x
    for letter in text:
        if letter != " ":
            for row, bits in enumerate(FONT[letter].split()):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        rects.append(
                            f'<rect x="{cursor + col * cell}" y="{y + row * cell}" '
                            f'width="{cell - 1}" height="{cell - 1}" fill="{fill}"/>'
                        )
        cursor += (4 if letter == " " else 6) * cell
    return "\n".join(rects)


def banner():
    grid = "".join(f"M{x} 0V360" for x in range(0, 1201, 40))
    grid += "".join(f"M0 {y}H1200" for y in range(0, 361, 40))
    mono = 'font-family="ui-monospace, DejaVu Sans Mono, Menlo, Consolas, monospace"'
    body = "\n".join(
        [
            f'<rect width="1200" height="360" fill="{BG}"/>',
            f'<path d="{grid}" stroke="{GRID}" stroke-width="1" fill="none"/>',
            emblem(190, 180, 300, 3),
            pixels("4-TIER", 380, 62, 10, CYAN),
            pixels("ONTOLOGY", 380, 154, 10, TEXT),
            (
                f'<text x="380" y="266" {mono} font-size="22" fill="{SKY}" '
                'textLength="700">UPPER · MIDDLE · DOMAIN · INSTANCE</text>'
            ),
            (
                f'<text x="380" y="304" {mono} font-size="18" fill="{GREEN}" '
                'textLength="560">one hotel stay, checked against rules R1-R4</text>'
            ),
        ]
    )
    return svg(1200, 360, body, "4-tier ontology")


def square():
    body = f'<rect width="512" height="512" rx="96" fill="{BG}"/>\n' + emblem(256, 256, 440, 13)
    return svg(512, 512, body, "4-tier ontology")


def badge(title, inner):
    frame = (
        f'<rect x="2" y="2" width="60" height="60" rx="12" fill="{BG}" '
        f'stroke="{GRID}" stroke-width="2"/>\n'
    )
    return svg(64, 64, frame + inner, title)


def line(d, colour=CYAN):
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def tier_icon(tier):
    """Four bars widening downward; the named tier is lit."""
    bars = []
    for i in range(4):
        half = 9 + 5 * i
        lit = i == tier - 1
        bars.append(
            f'<rect x="{32 - half}" y="{11 + 11 * i}" width="{2 * half}" height="8" rx="2" '
            f'fill="{TIER_COLOURS[i]}" fill-opacity="{1 if lit else 0.2}" '
            f'stroke="{TIER_COLOURS[i]}" stroke-width="2"/>'
        )
    return badge(f"Tier {tier}", "\n".join(bars))


def icons():
    made = {f"tier{t}": tier_icon(t) for t in (1, 2, 3, 4)}
    made["rules"] = badge(
        "Rules", line("M32 11 50 18V32C50 43 42 50 32 54 22 50 14 43 14 32V18Z")
        + line("M23 32 30 39 42 25", GREEN)
    )
    made["identity"] = badge(
        "Identity", line("M15 18 32 32M15 46 32 32M32 32H48")
        + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{CYAN}"/>' for x, y in ((15, 18), (15, 46)))
        + f'<circle cx="48" cy="32" r="8" fill="{GREEN}"/>'
    )
    made["access"] = badge(
        "Access", line("M28 32H52M44 32V41M52 32V39")
        + f'<circle cx="20" cy="32" r="9" fill="none" stroke="{GREEN}" stroke-width="3"/>'
    )
    return made


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    assets = ROOT / "docs" / "assets"
    write(assets / "logo.svg", banner())
    write(assets / "icon.svg", square())
    write(ROOT / "assets" / "logo.svg", square())
    for name, text in icons().items():
        write(assets / "icons" / f"icon-{name}.svg", text)
    inkscape = shutil.which("inkscape")
    if not inkscape:
        raise SystemExit("SVGs written; install Inkscape to render the PNGs")
    for source in (assets / "logo.svg", ROOT / "assets" / "logo.svg"):
        subprocess.run(
            [inkscape, str(source), "--export-type=png", f"--export-filename={source.with_suffix('.png')}"],
            check=True,
            capture_output=True,
        )


if __name__ == "__main__":
    main()
