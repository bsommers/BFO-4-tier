# Lesson 2: BFO kinds and roles

[← Course index](README.md) · [Lesson 1](01-why-four-tiers.md) · [Project README](../../README.md)

You can take this lesson without lesson 1. It has its own start folder and work folder. If the
words tier, triple or prefix are new, read the first section of lesson 1. Everything in the hotel
is invented.

## Concept

### More Turtle

Lesson 1 showed `a`, `;` and `.`. Three more things appear in this lesson.

- `,` lists several objects for one predicate: `data:x hosp:p data:a, data:b .`
- A **literal** is a plain value in quotes: `"Jane Doe"`, or a typed one such as
  `"2026-11-24T15:00:00Z"^^xsd:dateTime`. A literal is a leaf; nothing points out of it.
- A line starting with `#` is a comment.

### Classes, instances and subclass

A **class** is a kind of thing. An **instance** is one thing of that kind. `data:Room_204 a
hosp:Room` says Room 204 is an instance of the class room. `rdfs:subClassOf` relates two classes:
`hosp:Room rdfs:subClassOf mid:Facility` says every room is a facility. An instance of a subclass
is an instance of every class above it.

### Continuants, occurrents and roles

BFO splits what exists in two (lesson 1): **continuants** persist through time, and **occurrents**
happen. A person is a continuant. A stay is an occurrent.

A **role** is a continuant too, but a special one: something a thing has only in some situation,
which it can lose without becoming a different thing. A person who stays at a hotel bears the role
"guest" for the length of the stay. Before and after, the same person exists and is not a guest.

So there are two ways to say that Jane Doe is a guest:

| Model | Says | Problem |
|---|---|---|
| `hosp:Guest rdfs:subClassOf mid:Person` and `data:jane a hosp:Guest` | A guest is a kind of person, the way a person is a kind of animal | When she checks out, Jane would stop being a guest and so stop being a person in your model. The same person on a second stay would need a second record. |
| `data:jane a mid:Person ; mid:bearerOf data:GuestRole_8841` and `data:GuestRole_8841 a hosp:GuestRole` | Jane is a person, and bears one role during one stay | None: the role can be dropped when the stay ends and the person stays. |

The first is a mistake the visualizer's built-in sample makes. The corrected model uses the
second. The rule of thumb: if a thing can stop being X without ceasing to exist, X is a role, not
a kind.

## Worked example

The files in `docs/class/exercises/02/start` hold the mistaken model: a class `hosp:Guest` that is a
subclass of `mid:Person`, and five records typed `hosp:Guest`. Copy it and run the rules on it.

```bash
cp -r docs/class/exercises/02/start output/lesson-02
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-02
```

It prints:

```text
no findings
```

The model is wrong and the rules say nothing. The rules (lesson 5) check facts such as "a key
works only during the stay"; they do not judge how the model is built. Do not take "no findings"
as "correct". That is why this lesson has its own check.

Run it to see it fail:

```bash
uv run pytest docs/class/test_lesson_02.py
```

It fails with the first thing wrong: a class is still a kind of person.

### A message you may meet

If you delete `hosp:Guest` from the ontology file but leave a record typed with it, the commands
refuse to load the model:

```text
error: hotel-ops.ttl: unknown term https://example.org/o4t/hosp#Guest
```

The loader accepts only terms that some file describes. Fix a record that still uses a term you
removed; do not put the term back unless you need it.

## Exercise

Work in the copy you made, `output/lesson-02`. If you have not made it yet:
`cp -r docs/class/exercises/02/start output/lesson-02`.

Change the two files in `output/lesson-02` so that a guest is a role:

1. In `ontology/tier3-hospitality.ttl`, remove the class `hosp:Guest`. The class `hosp:GuestRole`
   is already there.
2. In `data/hotel-ops.ttl`, type all five person records `mid:Person` again.
3. Give Jane Doe (`data:guest_jane_doe`) the role of her stay: a role instance of type
   `hosp:GuestRole`, and a `mid:bearerOf` line from her to it. Name it `data:GuestRole_8841`, for
   reservation 8841.

Run the check until it passes:

```bash
uv run pytest docs/class/test_lesson_02.py
```

To use your files in the commands, add `--overlay output/lesson-02`. Do not delete records
to make the check pass: it fails if any of the five records or the role is gone, because a fix that
removes the facts is not a fix. To start again, run `rm -rf output/lesson-02` and copy again.

## Hint

<details>
<summary>Show the hint</summary>

Jane's record needs one more line, and the role needs a statement of its own. The line points
from her to the role: `mid:bearerOf data:GuestRole_8841 ;`. The statement says what the role is:
`data:GuestRole_8841 a hosp:GuestRole .`. Mind the punctuation: `;` continues a record and `.`
ends it.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/02/solution`, holds the same two files as the main
model. In the ontology file the class `hosp:Guest` is gone and `hosp:GuestRole` stays:

```turtle
hosp:GuestRole a owl:Class ;
    rdfs:label "guest role" ;
    rdfs:subClassOf obo:BFO_0000023 ;
    rdfs:comment "A person bears this role for a stay. A guest is not a kind of person." .
```

`obo:BFO_0000023` is BFO's role, so the role climbs to tier 1. In the data file all five records
are `mid:Person`, and Jane's record has the role:

```turtle
data:guest_jane_doe a mid:Person ;
    rdfs:label "Jane Doe" ;
    hosp:loyaltyNumber "LN-1001" ;
    mid:bearerOf data:GuestRole_8841 ;
    iot:assignedToVLAN data:Guest_VLAN_204 .
data:GuestRole_8841 a hosp:GuestRole .
```

The check asks for each of these on purpose. No class may be a kind of person. The five records
are still persons, so they were retyped and not deleted. Jane bears a `hosp:GuestRole`, so the
fact that she is a guest still exists, now as a role. `hosp:GuestRole` still reaches BFO role. And
the rules still find nothing at 2026-11-25T12:00:00Z.

Only Jane has a role in the sample: the other records belong to the same person (lesson 4) or to
people who have not checked in.

</details>
