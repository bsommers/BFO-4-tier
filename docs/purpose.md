# Purpose

[← Documentation](README.md)

## Problem

A question such as "who can open Room 204 right now?" needs facts from a property system, a door
lock platform and a network, each with its own vocabulary. Joined ad hoc, the answer is fragile,
and a gap in the data is easy to mistake for a clean result.

## What this repository is

Teaching material: one hotel stay modelled in four tiers, small enough to read in full, that a
student can query, break and fix. The argument for the structure is in the
[articles](../articles/). The course plan is in [Plan 001](plans/001-four-tier-demo.md).

It is not a property management system, an access controller or a network scanner. Nothing here
talks to a real device.

## Tenets

- Lower tiers build on higher ones, never the reverse.
- A missing fact is a finding or an error, never a silent pass.
- A constraint is not a kind of thing: rules are SHACL shapes, not classes.
- A stated claim is not a checked fact: `isolatedFrom` is checked against `routesTo`.
- Claims are limited to what the demo does.

## Threat model

The rules model failures the hotel would care about:

| Failure | Rule |
|---|---|
| A room in two states at once, or an unknown state | R1 |
| A key that works without a current, checked-in stay, for the wrong guest or the wrong room | R2 |
| A guest network that can reach the point-of-sale or back-office network | R3 |
| Payment tokens or ID scans kept after check-out | R4 |

## Security boundaries

- **Input files are untrusted data.** Each is limited to 10 MiB and parsed as Turtle. A bad file
  rejects the whole load. The number of files in a `--data` directory is not limited.
- **Event files are untrusted data.** At most 64 KiB, with exactly the expected fields; names are
  letters, digits and underscores, so they never become Turtle or SPARQL text.
- **No network or server.** The command reads local files, prints, and for `apply` writes one file. `owl:imports` is declarative:
  the loader reads the paths it is given and does not follow imports.
- **Shapes and queries are trusted code.** `shapes/` and `queries/` hold SPARQL that runs against
  the data. Review changes to them as you would code.
- **No authentication.** There is nothing to log in to.
- **A clean check says only that the loaded facts satisfy R1-R4** at the given time. It does not
  show that the facts are true or complete beyond what the rules require.
