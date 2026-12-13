# Diagrams

[← Documentation](../README.md)

| Diagram | Source | Rendered |
|---|---|---|
| One lock up the tiers | [tiers.mmd](tiers.mmd) | [SVG](tiers.svg) |
| Components and data flow | [components.mmd](components.mmd) | [SVG](components.svg) |
| `o4t check` sequence | [check-sequence.mmd](check-sequence.mmd) | [SVG](check-sequence.svg) |
| Mobile key entitlement | [key-entitlement-state.mmd](key-entitlement-state.mmd) | [SVG](key-entitlement-state.svg) |
| Who can open a room | [access-path.mmd](access-path.mmd) | [SVG](access-path.svg) |
| Text schematics | [ascii_architecture.txt](ascii_architecture.txt) | |
| Editable architecture | [architecture.drawio](architecture.drawio) | open in diagrams.net |

The draw.io file is maintained by hand, separately from the Mermaid sources.

Each SVG has a PNG beside it. Terminal captures of the how-to recipes are in
[assets/examples](../assets/examples/). To re-render everything, with Inkscape and
[Mermaid CLI](https://github.com/mermaid-js/mermaid-cli):

```bash
uv run python scripts/render-graphics.py
```
