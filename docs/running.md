# Running

[← Documentation](README.md)

## Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)
- git, and a checkout of this repository
- Bash, for `scripts/verify.sh`

## Install

```bash
uv sync
uv run o4t --help
```

`uv sync` creates `.venv/` in the checkout, with the runtime and development dependencies from
`uv.lock`. There is no global or prefix install, no configuration file and no authentication.

## Commands

```text
uv run o4t check --at TIME [--data DIR]
```

| Flag | Required | Default | Meaning |
|---|---|---|---|
| `--at TIME` | yes | none | ISO 8601 time with `Z` or an offset |
| `--data DIR` | no | the repository's `data/` | directory of `*.ttl` instance files; not recursive |
| `-h`, `--help` | no | | usage; exits `0` |

The ontology and the rules always come from the repository. `--data` replaces only tier 4.

## Output and exit codes

Findings go to standard output, one per line, as `RULE focus: message`. Errors go to standard error
as `error: ...`.

| Code | Meaning | Examples |
|---|---|---|
| `0` | checked, clean | prints `no findings` |
| `1` | checked, violations | any R1-R4 finding |
| `2` | not checked | missing `--at`, no timezone, bad file, unknown term, no rooms, empty directory |

## Environment variables

The command reads none. `scripts/verify.sh` honours `PYTHON` only when choosing a host interpreter;
its stages run through `uv`.

## Verification

```bash
scripts/verify.sh --quick    # lint, smoke, unit
scripts/verify.sh            # every stage
scripts/verify.sh --list     # stage names and tiers
scripts/verify.sh --failed   # re-run what failed last time
scripts/verify.sh --report   # markdown report of the last run
```

It prints one `PASS` or `FAIL` line. Details are in `target/verify/`; start with
`target/verify/<stage>/fail.txt`, where `:` in a stage name becomes `_`. It exits `0` when all
stages pass, `1` on a failure and `2` on a usage error.
