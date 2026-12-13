# What Is a 4-Tier Ontology, and How Is It Structured?

Ask a hotel a simple question, such as *"Who can open Room 204 right now?"*, and watch how many systems get involved. The property management system knows who booked the room. The smart lock platform knows which mobile keys exist. The network team knows which segment the guest's phone is on. Each one holds a piece of the answer, and each one describes the world in its own words.

An **ontology** is a formal, machine-readable description of the kinds of things that exist in some area and how they relate to each other. It says that a smart lock is a kind of device, that a mobile key unlocks a lock, and that a check-in is something that happens rather than something you can put on a shelf. Put real records into that structure and you have a knowledge graph.

A **4-tier ontology** splits that description into four layers, ordered from the most abstract to the most specific. The top layer barely changes from one decade to the next. The bottom layer can change every second.

## The Shape of It

```text
Tier 1  Upper      What kinds of things can exist at all?     entity, process, role
          ▲
Tier 2  Middle     What do all our departments share?         person, facility, device, policy
          ▲
Tier 3  Domain     What does this particular team deal in?    room, reservation, smart lock
          ▲
Tier 4  Instance   What is actually there, right now?         Room 204, reservation 8841
```

Each arrow points the same way: a lower tier is defined in terms of the tier above it, and never the reverse. A smart lock is defined as a kind of device, but the definition of a device knows nothing about smart locks. That one-way dependency is the most important structural rule, because it lets you add detail at the bottom without disturbing anything above.

The examples below come from a small hotel model: one guest, one stay, and the devices in one room.

## Tier 1: The Upper Ontology

Tier 1 holds the categories that apply to any subject at all, whether that is hotels, hospitals, or software factories. A common choice is Basic Formal Ontology (BFO), published as ISO/IEC 21838-2.

Its most useful distinction is between **continuants**, which persist through time (a room, a person, a key), and **occurrents**, which happen over time (a check-in, a check-out). The two are declared disjoint, so nothing can be both. If someone models "check-in" as a kind of record, a reasoner can flag the contradiction instead of letting it spread.

Tier 1 also separates a **role** from the thing that bears it. A guest is not a kind of person. A person *has* a guest role for the length of a stay, and loses it at check-out without ceasing to be a person.

Keep this tier small. You need a handful of classes from it, not the whole philosophy.

## Tier 2: The Middle Ontology

Tier 2 defines the ordinary nouns that more than one department relies on: person, organization, facility, device, authentication token, access control policy, audit log. Each is placed under a Tier 1 category. A facility is a material thing. A policy is information, which can be copied from one server to another and still be the same policy.

This is where integration happens. Operations and security do not have to agree on every detail, only that they mean the same thing by "person" and "device". The Common Core Ontologies (CCO) are a well-known BFO-based option for this layer. You can import them, or write a small local version modelled on them.

## Tier 3: The Domain Ontologies

Tier 3 is where each field gets its own vocabulary. Hotel operations defines `Room`, `Reservation`, and `CheckInEvent`. The smart building and security side defines `SmartLock`, `MobileKey`, and `GuestVLAN`.

Unlike the tiers above, Tier 3 is usually several modules side by side, one per domain. Each extends the shared layers: a `Room` is a kind of `Facility`, and a `MobileKey` is a kind of `AuthenticationToken`. A module can also build on a sibling, as when the security module says a mobile key is issued for a particular reservation. These cross-domain relationships are the reason to build the graph in the first place.

Where an established industry vocabulary exists, use it here instead of inventing your own.

## Tier 4: The Instances

Tier 4 holds the individual things: Room 204, the lock on its door, mobile key 441, reservation 8841, the guest's check-in at 15:15. It defines no new kinds of things. Every record is simply an instance of a class from above.

Because of that, one record inherits meaning from the whole stack. Follow the door lock upward:

```text
Door_Lock_204      (Tier 4)  is an instance of
  SmartLock        (Tier 3)  which is a kind of
  IoTDevice        (Tier 2)  which is a kind of
  Artifact         (Tier 2)  which is a kind of
  material entity  (Tier 1)
```

A query for "every device in this building" finds the lock, the thermostat, and the lighting system without naming any of them, including device types that did not exist when the query was written.

## What Holds the Tiers Together

Three things sit alongside the class hierarchy and make it useful.

**Relationships** connect things across branches: a key `unlocksDevice` a lock, a lock is `installedOnRoom` a room, a reservation `reservesRoom` that same room. Answering "who can open Room 204?" means walking that chain and then checking the reservation dates.

**Identity** decides when two records describe one thing. A booking site's "J. Doe" and a spa app's "Jane D." can be matched on a shared loyalty number, while a different guest who is also named Jane Doe stays separate. The structure gives you the place to make that decision, but you still have to write the matching rule.

**Constraints** check the data. An ontology written in OWL describes what things mean and supports inference, but it does not reject bad records the way a database schema does. For that you add validation rules, for example in SHACL: every room has one recognized status, and no mobile key stays active without a current reservation.

## Where to Put a New Concept

When something new shows up, work down the list and stop at the first yes:

1. Is it a category that would make sense in any subject whatsoever? It belongs in Tier 1, and it is almost certainly already there.
2. Do two or more domains need it? Tier 2.
3. Is it a kind of thing that only one domain cares about? Tier 3.
4. Is it one particular thing, with its own identifier and history? Tier 4.

So "vehicle charger" is a new Tier 3 class, and the charger bolted to the wall in parking bay 12 is a Tier 4 instance of it. Neither change touches Tiers 1 or 2.

That is the whole idea: four layers, dependencies that point one way, and a stable top that lets the busy bottom grow. For the case for adopting one across IT, development, and security, see the companion article, [Why Your Enterprise Knowledge Graph Needs a 4-Tier Ontology](why-you-need-4-tier-ontology.md).
