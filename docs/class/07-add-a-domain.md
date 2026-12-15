# Lesson 7: Add a domain

[← Course index](README.md) · [Lesson 6](06-events-and-time.md) · [Project README](../../README.md)

You can take this lesson without lessons 1 to 6. It has its own start folder and work folder, and
it needs the visualizer from "Before you start" in the [course index](README.md). If the words
triple, IRI or prefix are new, read the first section of lesson 1. Everything in the hotel is
invented, and so is everything you add to it.

## Concept

### Why the tiers earn their keep

Lesson 1 sorted terms into four tiers: Tier 1 is BFO, the upper ontology; Tier 2 is the middle
tier, general terms such as person, facility and information content entity; Tier 3 is a
**domain** (hospitality, or IoT and security); Tier 4 is the instance data. The reason for the
layers shows up when the business grows. A hotel opens a spa. The spa needs treatment rooms,
appointments and sessions. Nothing about what a facility or a person is has changed, so nothing in
Tiers 1 and 2 should change. The new domain only **adds** a Tier 3 file on top, and a Tier 4 file
of facts.

### What a new domain is made of

**A Tier 3 file** declares the domain's terms. It starts with a header, an `owl:Ontology` that
names the file and says what it builds on with `owl:imports`. Then it declares:

- **classes** (`a owl:Class`), each with a label and an `rdfs:subClassOf` that links it upward,
  to a Tier 2 class or to a BFO class. That link is how a new term joins the tiers. A class with
  no way up is stranded: it belongs to nothing.
- **properties** (`a owl:ObjectProperty`), each with a label, an `rdfs:domain` (the kind of thing
  the property starts at) and an `rdfs:range` (the kind it points to).

**A Tier 4 file** holds the facts: instances of the new classes, joined by the new properties. To
be part of the hotel and not a second model next to it, at least one of those facts has to point
at something already there, such as a guest or a reservation.

### How the exporter tells the tiers apart

You do not tell the exporter what tier a file is. It reads the file name. A file in `ontology/`
whose name starts `tier3-` is Tier 3, and every file in `data/` is Tier 4. The graph is named
after the file without `.ttl`, so a file called `tier3-spa.ttl` becomes the graph `tier3-spa`. The
visualizer draws each graph in its own colour group and tier.

### What may not change

A file in the overlay folder **replaces** the main file of the same name, and a new name is
added. That is how a lesson changes things without touching your repository. So a file called
`tier2-middle.ttl` in your folder would silently replace Tier 2 for your run. The check refuses
that, and it refuses any file that describes a `mid:` or BFO term: those are the terms of the
tiers below you. If you ever feel the wish to edit one, look first for a subclass of your own.

## Worked example

Export the main model as a scene file for the visualizer:

```bash
uv run o4t export --out output/hotel-4tier.json
```

```text
exported: 81 nodes, 117 edges -> output/hotel-4tier.json
```

Load `output/hotel-4tier.json` with the file button ("Load (.json / .ttl)") in the visualizer's
header. You will see nine graphs. In Tier 3 find `hosp:Room`. Follow its `rdfs:subClassOf` edge
to `mid:Facility` in Tier 2, and from there to a BFO term in Tier 1. In Tier 4, find the room
`Room_204`: its `rdf:type` edge goes up to `hosp:Room`. That is the path every term you add has
to have.

Look at how an existing domain declares itself. The top of `ontology/tier3-hospitality.ttl`:

```turtle
<https://example.org/o4t/tier3-hospitality> a owl:Ontology ;
    owl:imports <https://example.org/o4t/tier2-middle> .

hosp:Room a owl:Class ;
    rdfs:label "room" ;
    rdfs:subClassOf mid:Facility .
```

and one of its properties:

```turtle
hosp:forGuest a owl:ObjectProperty ;
    rdfs:label "forGuest" ;
    rdfs:domain hosp:Reservation ;
    rdfs:range mid:Person .
```

Now the folder for this lesson. Copy it:

```bash
cp -r docs/class/exercises/07/start output/lesson-07
```

It holds two files, `ontology/tier3-spa.ttl` and `data/spa-ops.ttl`, and both are only comments.
They give the namespace for the spa's terms, `https://example.org/o4t/spa#`, the header to start
each file with and the rules about what not to touch. Check the model with them in place, and
export it:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-07
uv run o4t export --overlay output/lesson-07 --out output/hotel-spa.json
```

```text
no findings
exported: 81 nodes, 117 edges -> output/hotel-spa.json
```

Nothing has been added, so the export is the same size as before. Run the lesson's check to see
what it says about that:

```bash
uv run pytest docs/class/test_lesson_07.py
```

```text
E       AssertionError: the export has no new Tier 3 graph: declare your classes in an ontology/ file
```

That is where the exercise starts. When the file does have terms, a term you use but never
declared stops the loader. If you write `spa:fulfills` in the data and declared `spa:fulfils` in
the ontology, the command stops with:

```text
error: spa-ops.ttl: unknown term https://example.org/o4t/spa#fulfills
```

The loader checks every term in this model's own namespaces against the files loaded, because a
misspelt name in Turtle is not an error to the parser: it is simply a new, undescribed thing. The
message names the file and the exact IRI, so look for a spelling difference, a missing
declaration, or a wrong prefix.

## Exercise

Work in the copy you made, `output/lesson-07`. If you have not made it yet:
`cp -r docs/class/exercises/07/start output/lesson-07`.

Add a small spa to the hotel, using names of your own choosing, in the two files:

1. In `ontology/tier3-spa.ttl`, write the header and declare at least one class and one property.
   Every class needs an `rdfs:subClassOf` that leads up to Tier 2 or BFO.
2. In `data/spa-ops.ttl`, write the header and add at least one instance of one of your classes.
   At least one fact must connect it to the hotel data that already exists: the guest
   `data:guest_spa_jane`, the reservation `data:res_8841`, or any room.
3. Do not edit anything in Tier 1 or Tier 2.

Invent every name. A real person, booking or business has no place in the model. Then run:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-07
uv run o4t export --overlay output/lesson-07 --out output/hotel-spa.json
uv run pytest docs/class/test_lesson_07.py
```

The check does not need the names in this lesson's solution. It needs a new Tier 3 graph with at
least one class, every class of which reaches Tier 1; a new Tier 4 graph with an instance of one of
those classes; at least one connection between that graph and the hotel's data; no `mid:` or BFO
term described by your files and no file named `tier1-` or `tier2-`; and no findings from the
rules at 2026-11-25T12:00:00Z. To start again, run `rm -rf output/lesson-07` and copy again.

Last, load `output/hotel-spa.json` in the visualizer, the way you did with the main model. Your
classes should appear in Tier 3, your instances in Tier 4, joined to the hotel's guest or
reservation, and the page should show no error message.

## Hint

<details>
<summary>Show the hint</summary>

Start the ontology file like this, and add one class at a time:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix mid: <https://example.org/o4t/mid#> .
@prefix hosp: <https://example.org/o4t/hosp#> .
@prefix spa: <https://example.org/o4t/spa#> .

<https://example.org/o4t/tier3-spa> a owl:Ontology ;
    owl:imports <https://example.org/o4t/tier2-middle> ;
    owl:imports <https://example.org/o4t/tier3-hospitality> .

spa:TreatmentRoom a owl:Class ;
    rdfs:label "treatment room" ;
    rdfs:subClassOf mid:Facility .
```

The room is a kind of facility, as `hosp:Room` is. A booking is information, so it can sit under
`mid:InformationContentEntity`, as `hosp:Reservation` does. Something that happens over a stretch
of time, such as a treatment, is a BFO process: `obo:BFO_0000015`, which needs
`@prefix obo: <http://purl.obolibrary.org/obo/> .`

In the data file, start from the header in the comments of that file, and give each instance a
`rdfs:label`. Join your instance to the hotel with one of your own properties, for example one
whose range is `hosp:Reservation`.

If the loader says `unknown term`, compare the name in the message with your declarations,
character by character.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/07/solution`, holds a spa with three classes and four
properties. In `ontology/tier3-spa.ttl`:

```turtle
spa:TreatmentRoom a owl:Class ;
    rdfs:label "treatment room" ;
    rdfs:subClassOf mid:Facility .
spa:Appointment a owl:Class ;
    rdfs:label "appointment" ;
    rdfs:subClassOf mid:InformationContentEntity .
spa:TreatmentSession a owl:Class ;
    rdfs:label "treatment session" ;
    rdfs:subClassOf obo:BFO_0000015 .

spa:chargedTo a owl:ObjectProperty ;
    rdfs:label "chargedTo" ;
    rdfs:domain spa:Appointment ;
    rdfs:range hosp:Reservation .
```

The other properties are `spa:bookedBy`, `spa:inTreatmentRoom` and `spa:fulfils`. Each class has a
way up: a room is a facility, an appointment is information, and a session is a process, so it
reaches Tier 1. Nothing in Tiers 1 and 2 was edited.

In `data/spa-ops.ttl`, an appointment is booked by `data:guest_spa_jane`, charged to the
reservation `data:res_8841`, held in `data:TreatmentRoom_1`, and fulfilled by a session. The two
links to the hotel are what make the spa part of the model: without them the export would show an
island. The session's time, `2026-11-26T10:00:00+01:00`, falls inside the stay and has a time zone,
as every time in this model must.

The solution deliberately uses none of the properties that the rules read (`hosp:status`,
`hosp:reservesRoom` and the `iot:` terms). So the existing rules have nothing new to say about it:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay docs/class/exercises/07/solution
uv run o4t export --overlay docs/class/exercises/07/solution --out output/hotel-spa.json
```

```text
no findings
exported: 87 nodes, 127 edges -> output/hotel-spa.json
```

That is six more nodes and ten more edges than the main model's 81 and 117, and the 81 nodes of the
hotel are unchanged. Two graphs are new, `tier3-spa` in Tier 3 and `spa-ops` in Tier 4. That is
the end of the course: the same four tiers carried a new domain, and you did not have to open
anything below it.

</details>
