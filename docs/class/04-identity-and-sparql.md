# Lesson 4: Identity and SPARQL

[← Course index](README.md) · [Lesson 3](03-middle-and-domain-tiers.md) · [Project README](../../README.md)

You can take this lesson without lessons 1 to 3. It has its own start folder and work folder. If
the words triple, IRI or prefix are new, read the first section of lesson 1. Everything in the
hotel is invented, and so is every person in it.

## Concept

### One guest, three records

Real systems record the same person more than once. The booking site, the front desk and the spa
app each made a record for Jane Doe. In the data there are three IRIs for her: `data:guest_jane_doe`
(the property system), `data:guest_booking_j_doe` (booking site, "J. Doe") and `data:guest_spa_jane`
(spa app, "Jane D."). To the computer, three IRIs are three things until the data says otherwise.

That matters when something refers to one record and a question needs another. Here the mobile key
was issued to the spa record, and the reservation was made for the property record. Asked "does
this key belong to the reservation's guest?", the answer is no, though a person at the desk sees
the same woman.

### Identity: when two records are one thing

You could decide by name. Do not: there is a second record labelled "Jane Doe", `data:guest_namesake`,
and she is a different person. Names collide, change and are spelled many ways. What makes records
the same is an identifier meant to identify, here the loyalty number `hosp:loyaltyNumber`. Records
with the same number are one guest. The project's code, `src/ontology4tier/identity.py`, applies
that rule and never compares names.

The merge does not rewrite your files. The code reads the graph as written and treats records
that share a number as one, using the lowest IRI of the group as its name. So the fix, if the
data is wrong, is in the data: a record that lacks the number that would join it to the others
needs that number. It is not a fix to point the key or the reservation at a different record. That
leaves the same person recorded three ways and rewrites a true fact (who was issued the key,
which stay was made for whom) to suit the question.

### SPARQL from zero

**SPARQL** is the query language for a graph. A query describes a pattern of triples and the
engine returns every place in the graph where it fits. If you know SQL, the shape is similar.

```sparql
PREFIX mid: <https://example.org/o4t/mid#>

SELECT ?person
WHERE {
    ?person a mid:Person .
}
```

- `PREFIX` is the same shortcut as in Turtle.
- A word starting with `?` is a **variable**: a blank the engine fills in. `?person` is one.
- The part in `WHERE { ... }` is a list of **triple patterns**, written like Turtle triples, with
  the same `a`, `;` and `.`. This one means "any `?person` that is a `mid:Person`".
- `SELECT` names which variables to return, one row per match.
- `OPTIONAL { ... }` adds a pattern that may or may not fit. A row without it still returns, with
  that variable empty.
- `FILTER (condition)` drops rows that fail a test, such as `?a <= ?b`.
- `FILTER EXISTS { ... }` keeps a row only if the inner pattern fits. `FILTER NOT EXISTS { ... }`
  keeps it only if the pattern does not fit.
- `DISTINCT` removes repeated rows and `ORDER BY` sorts them.

## Worked example

The files in `docs/class/exercises/04/start` hold the problem. Two files differ from the main
data: in `smart-building.ttl` the key `data:MobileKey_441` is issued to `data:guest_spa_jane`,
and in `hotel-ops.ttl` that spa record has no loyalty number. Copy them and ask who may open
Room 204 at a time during the stay, 2026-11-25T12:00:00Z:

```bash
cp -r docs/class/exercises/04/start output/lesson-04
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z --overlay output/lesson-04
```

```text
no one
```

The rules (lesson 5) see the same thing:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-04
```

```text
R2 data:MobileKey_441: active, but issued to someone other than the reservation's guest
```

### Your first query

This Python loads the model with your folder laid over it, then runs a query that selects each
person with the label and the loyalty number if there is one:

```bash
uv run python - <<'EOF'
from pathlib import Path
from ontology4tier.model import load_model

graph, _ = load_model(overlay=Path("output/lesson-04"))
query = """
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX mid: <https://example.org/o4t/mid#>
PREFIX hosp: <https://example.org/o4t/hosp#>

SELECT ?person ?label ?loyalty
WHERE {
    ?person a mid:Person ;
        rdfs:label ?label .
    OPTIONAL { ?person hosp:loyaltyNumber ?loyalty }
}
ORDER BY ?person
"""
for row in graph.query(query):
    print(row.person.n3(graph.namespace_manager), row.label, row.loyalty)
EOF
```

```text
data:guest_booking_j_doe J. Doe LN-1001
data:guest_jane_doe Jane Doe LN-1001
data:guest_namesake Jane Doe LN-2002
data:guest_sam_rivera Sam Rivera LN-3003
data:guest_spa_jane Jane D. None
```

Read it. Two records are called "Jane Doe" and carry different numbers, so they are different
people. Three records are one person, Jane, but only two of them carry her number `LN-1001`: the
spa record's `None` is the missing fact.

### Who may open a room, clause by clause

`queries/who_can_open.rq` answers the question the command asks. It uses only the pieces above.
Two things are added by the caller and not written in the query: `?room` and `?at` arrive
already filled in. And the stay is a half-open interval: the start counts and the end does not.

```sparql
SELECT DISTINCT ?guest ?key ?lock
WHERE {
    ?lock a iot:SmartLock ;
        iot:installedOnRoom ?room .
    ?key a iot:MobileKey ;
        iot:isActive true ;
        iot:unlocksDevice ?lock ;
        iot:issuedTo ?guest ;
        iot:forReservation ?reservation .
```

Find a lock in this room, and a key that is marked active, unlocks that lock, was issued to a
guest and is for a reservation.

```sparql
    ?reservation a hosp:Reservation ;
        hosp:forGuest ?guest ;
        hosp:reservesRoom ?room ;
        hosp:startsAt ?startsAt ;
        hosp:endsAt ?endsAt .
    FILTER (?startsAt <= ?at && ?at < ?endsAt)
```

The reservation is for the same `?guest` the key was issued to, and for this room. The variable
`?guest` appearing in both places is how the query says "the same". The filter says the time falls
in the stay.

```sparql
    FILTER EXISTS {
        ?checkIn a hosp:CheckInEvent ;
            hosp:executesReservation ?reservation ;
            mid:occurredAt ?checkedIn .
        FILTER (?checkedIn <= ?at)
    }
```

A check-in for that reservation has happened by now.

```sparql
    FILTER NOT EXISTS {
        ?checkOut a hosp:CheckOutEvent ;
            hosp:settlesReservation ?reservation .
        OPTIONAL { ?checkOut mid:occurredAt ?checkedOut }
        FILTER (!BOUND(?checkedOut) || ?checkedOut <= ?at)
    }
}
ORDER BY ?guest ?key ?lock
```

And no check-out has happened. A check-out with no time counts as having happened, so a gap in
the data denies access instead of granting it.

The query matches `?guest` between the key and the reservation. On the start data the key's
guest is `guest_spa_jane` and the reservation's is `guest_jane_doe`, which differ, so nothing
matches. The code runs the query on a graph where records sharing a loyalty number have been
replaced by the lowest of their IRIs. If the spa record had the number, the two would be one
and the query would match.

This tool reports who is **entitled** on the recorded facts. It opens no door and talks to no
lock. The recorded facts could be wrong or old, and nothing here checks them against a real
building.

## Exercise

Work in the copy you made, `output/lesson-04`. If you have not made it yet:
`cp -r docs/class/exercises/04/start output/lesson-04`.

Make the key work by merging the guest's records, in `output/lesson-04/data/hotel-ops.ttl`. Change
nothing else. Then ask who may open Room 204 again:

```bash
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z --overlay output/lesson-04
```

Run the check until it passes:

```bash
uv run pytest docs/class/test_lesson_04.py
```

The check fails if you change who the key was issued to, or who the reservation is for: those are
true facts. It fails if you merge a record that is a different person, and if you remove a
record. A shortcut that makes the output look right is not a fix. To start again, run
`rm -rf output/lesson-04` and copy again.

## Hint

<details>
<summary>Show the hint</summary>

The first query listed what each record carries. The spa record `data:guest_spa_jane` is the only
one with no `hosp:loyaltyNumber`. Give it the number of the person it records, the way the two
other records of Jane have it. Take care with the punctuation: the label line now ends the
record with `.`, so it needs `;` before you add a line. Do not give it the namesake's number.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/04/solution`, holds the same `hotel-ops.ttl` as the main
model. The spa record carries the loyalty number:

```turtle
data:guest_spa_jane a mid:Person ;
    rdfs:label "Jane D." ;
    hosp:loyaltyNumber "LN-1001" .
```

The solution's `smart-building.ttl` still issues the key to `data:guest_spa_jane`, as in the
start folder. That is not the main model's file, which issues it to `data:guest_jane_doe`: it
differs in that one place so the lesson has something to merge. Now the three records share a
number, so they are one guest, and the command prints:

```text
data:guest_spa_jane data:MobileKey_441 data:Door_Lock_204
```

The grant names the record the key was issued to, the spa one. The person is the same.

The check asks for each of these on purpose. The key is still issued to the spa record and the
reservation is still for the property record, so you merged the records and did not rewrite the
facts. All five records are still people. The spa record and the booking record now reduce to the
same record as Jane Doe, and the namesake and Sam Rivera do not, so no other person was swept in.
`who_can_open` gives exactly one grant, for that key and lock. And the rules still find nothing
at 2026-11-25T12:00:00Z, which they did not on the start state.

</details>
