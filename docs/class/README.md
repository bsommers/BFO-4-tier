# Class: the four-tier ontology, hands on

[← Project README](../../README.md) · [Manual](../usermanual/README.md)

Seven lessons on a small hotel model: smart locks, mobile keys and guest networks. You can take
the course alone, in order or one lesson at a time. You need basic Python and git; you do not
need to know RDF, and the lessons introduce it before they use it. Everything in the model is
invented.

## Before you start

This is preparation, not a lesson.

1. In this repository, install the Python side:

   ```bash
   uv sync
   ```

2. Install the visualizer, which draws the model in 3D. You need Node 22 or newer and
   [pnpm](https://pnpm.io/). Run these commands in a directory outside this repository:

   ```bash
   git clone https://github.com/bsommers/ontology-graph-visualizer.git
   cd ontology-graph-visualizer
   git checkout 76f39d7
   pnpm install --frozen-lockfile
   pnpm dev
   ```

3. Open the address `pnpm dev` prints, normally http://localhost:5173/, and leave it running. If
   that port is taken, it prints another one; use that. Load a model file with the file button
   ("Load (.json / .ttl)") in the visualizer's header. Lesson 1 shows how to make the file.

The commit `76f39d7` is the version the course was written against; the lessons name buttons and
panels as they are there.

## How a lesson works

Each lesson has a page, a pair of exercise folders and a check. The start folder holds only the
files you change. You work on a copy, so the main model and your git branches are never touched,
and a lesson does not need the one before it.

1. Copy the start folder: `cp -r docs/class/exercises/NN/start output/lesson-NN`
2. Edit the files in `output/lesson-NN`. Use `--overlay output/lesson-NN` with `o4t` commands to
   run the model with your files in place of the main ones.
3. Run the lesson's check, for example `uv run pytest docs/class/test_lesson_01.py`. It fails
   until you have fixed the exercise.
4. To try again, remove the folder first (`rm -rf output/lesson-NN`) and copy again.

If the work folder is missing or incomplete, the check fails and prints the copy command. It never
falls back to the main model. The solution is in `docs/class/exercises/NN/solution`; look at it
last. The folder `output/` is ignored by git.

## The lessons

| # | Lesson | Exercise | Check |
|---|---|---|---|
| 1 | [Why four tiers](01-why-four-tiers.md) | Sort hotel terms into tiers in the visualizer | `uv run pytest docs/class/test_lesson_01.py` |
| 2 | [BFO: kinds and roles](02-bfo-kinds-and-roles.md) | Fix `Guest` as a subclass of `Person` | `uv run pytest docs/class/test_lesson_02.py` |
| 3 | [Middle and domain tiers](03-middle-and-domain-tiers.md) | Fix the VLAN and namespace mistakes | `uv run pytest docs/class/test_lesson_03.py` |
| 4 | [Identity and SPARQL](04-identity-and-sparql.md) | Merge the guest records; who can open Room 204? | `uv run pytest docs/class/test_lesson_04.py` |
| 5 | [Open world and SHACL](05-open-world-and-shacl.md) | Find the route that breaks VLAN isolation | `uv run pytest docs/class/test_lesson_05.py` |
| 6 | [Events and time](06-events-and-time.md) | A key still works after check-out: find out why | `uv run pytest docs/class/test_lesson_06.py` |
| 7 | [Add a domain](07-add-a-domain.md) | Export, view, and add a spa domain without editing tiers 1 and 2 | `uv run pytest docs/class/test_lesson_07.py` |

Every lesson page has the same five parts: Concept, Worked example, Exercise, Hint and Answer
explained.

## What the demo does not do

It does not enforce access, control real locks, networks or property systems, reason with OWL,
use LinkML or read live telemetry. It checks facts in a small invented model and shows what it
finds.
