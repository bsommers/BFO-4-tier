# Lesson 1: Why four tiers

[← Course index](README.md) · [Project README](../../README.md)

You need basic Python and git. You do not need to know RDF; this page introduces what it uses.
Everything in the hotel is invented.

## Concept

### What an ontology is, in four words

An **ontology** is a written list of the kinds of things a system talks about and how they relate.
Here the kinds are things like room, reservation and mobile key. The facts about one actual room or
one actual key are **data** that follow the ontology.

A **triple** is one fact in three parts: subject, predicate, object. "Room 204 is a room" and
"Reservation 8841 reserves Room 204" are two triples. A set of triples is a **graph**: the things
are the dots and the predicates are the lines between them.

An **IRI** is a globally unique name for a thing, written like a web address
(`https://example.org/o4t/hosp#Room`). It does not need to load as a page; it is only a name. A
**prefix** shortens it: if `hosp:` stands for `https://example.org/o4t/hosp#`, then `hosp:Room` is
that IRI.

### Reading a Turtle file

**Turtle** is the text format the model files use. Here is a piece of one:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix mid: <https://example.org/o4t/mid#> .
@prefix hosp: <https://example.org/o4t/hosp#> .

hosp:Room a owl:Class ;
    rdfs:label "room" ;
    rdfs:subClassOf mid:Facility .
```

- `@prefix` lines say what each short prefix stands for.
- The first word on a line is the subject, here `hosp:Room`. The second is the predicate and the
  third is the object, so `rdfs:label "room"` says the room class has the label "room".
- `a` is short for "is an instance of". `hosp:Room a owl:Class` says `hosp:Room` is a class.
- `;` means "same subject, another fact follows" and `.` ends the subject.
- `rdfs:subClassOf` says every room is also a facility. Following it upward from a class leads
  to more general classes.

Lesson 2 adds more Turtle. This is enough to read the files in `ontology/` and `data/`.

### The four tiers

The model keeps four kinds of knowledge apart, because they change at different speeds.

| Tier | What lives there | Hotel example | Changes |
|---|---|---|---|
| 1 | The upper ontology: the most general kinds, from BFO | material entity, role, process | almost never |
| 2 | Middle: nouns shared by every domain | person, information content entity | rarely |
| 3 | Domain: terms of one field | reservation, guest role, mobile key, VLAN | per field |
| 4 | Instances: the actual records | Room 204, mobile key 441 | constantly |

**BFO** (Basic Formal Ontology) is a published upper ontology. Its first split is the one to
remember:

- A **continuant** is something that exists as a whole at every moment it exists and persists
  through time: a person, a room, a key, a role.
- An **occurrent** is something that happens and unfolds over time: a check-in, a stay.

In this demo `bfo:Process` is the occurrent, and `bfo:MaterialEntity` and `bfo:Role` are
continuants. A tier may use terms from the tiers before it (tier 3 uses tier 2 and tier 1) and never from the
tiers after it.

Read more in [Why Your Enterprise Knowledge Graph Needs a 4-Tier
Ontology](../../articles/why-you-need-4-tier-ontology.md). It is background: it also describes
things this demo does not do, such as LinkML schemas and live telemetry.

## Worked example

1. In the repository root, write the model as a scene file for the visualizer:

   ```bash
   uv run o4t export
   ```

   It prints `exported: 81 nodes, 117 edges -> output/hotel-4tier.json`.

2. Start the visualizer as described under "Before you start" in the [course index](README.md).
3. Load `output/hotel-4tier.json` with the file button in the visualizer header. Do not use the
   built-in sample: it puts information content entity in tier 1, and the corrected model puts it
   in tier 2.
4. Select `hosp:Room`. It is in tier 3. Follow the `rdfs:subClassOf` line upward: `hosp:Room` is a
   `mid:Facility` (tier 2), which is a `bfo:MaterialEntity` (tier 1). Select `Room_204` and
   follow `rdf:type` to find its class. The same trip, tier 4 to tier 1, works for any record.

## Exercise

Each of these 11 terms is in exactly one tier. Find each in the visualizer and note which. Terms
without a prefix are records.

| Term | Term | Term |
|---|---|---|
| `bfo:MaterialEntity` | `bfo:Role` | `bfo:Process` |
| `mid:Person` | `mid:InformationContentEntity` | `hosp:Reservation` |
| `hosp:GuestRole` | `iot:MobileKey` | `iot:VLAN` |
| `Room_204` | `MobileKey_441` | |

Work on a copy; the main model is not touched.

```bash
cp -r docs/class/exercises/01/start output/lesson-01
```

Open `output/lesson-01/answers.json` and replace each `null` with the tier number, 1 to 4. Then run
the check:

```bash
uv run pytest docs/class/test_lesson_01.py
```

It fails and names the terms that are unanswered or in a different tier. It does not say which
tier is right. To start again, remove the folder before you copy: `rm -rf output/lesson-01`.

## Hint

<details>
<summary>Show the hint</summary>

Ask two questions. Is it the name of a kind of thing (a class) or one actual thing? Actual things
are tier 4. For a class, does it exist in every field (tiers 1 and 2) or only in hotels and
building security (tier 3)? Tier 1 is only what BFO itself defines, and the visualizer shows the
tier on each node.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

| Term | Tier | Why |
|---|---|---|
| `bfo:MaterialEntity` | 1 | BFO's own term for physical things |
| `bfo:Role` | 1 | BFO's own term for something a thing is in only in some situation |
| `bfo:Process` | 1 | BFO's own term for what happens over time |
| `mid:Person` | 2 | every field talks about people |
| `mid:InformationContentEntity` | 2 | it comes from the information artifact ontology, not from BFO; the built-in sample wrongly puts it in tier 1 |
| `hosp:Reservation` | 3 | only hotels need it |
| `hosp:GuestRole` | 3 | a guest is a role a person has during a stay (lesson 2) |
| `iot:MobileKey` | 3 | a term of smart-building security |
| `iot:VLAN` | 3 | a term of network security; it is configuration, not hardware (lesson 3) |
| `Room_204` | 4 | one actual room |
| `MobileKey_441` | 4 | one actual key |

</details>
