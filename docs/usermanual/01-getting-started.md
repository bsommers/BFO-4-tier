# Getting started

[← Manual](README.md) · [Project README](../../README.md)

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and a checkout of this repository.

```bash
uv sync                                       # install
scripts/verify.sh --quick                     # verify: one PASS line
uv run o4t check --at 2026-11-25T12:00:00Z    # first run: "no findings"
```

![Terminal: a clean check](../assets/examples/clean.svg)

`no findings` with exit code `0` means the sample data satisfies all four rules at that time.

Next: [The four tiers](02-the-four-tiers.md)
