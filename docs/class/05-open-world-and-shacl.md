# Lesson 5: Open world and SHACL

[← Course index](README.md) · [Lesson 4](04-identity-and-sparql.md) · [Project README](../../README.md)

You can take this lesson without lessons 1 to 4. It has its own start folder and work folder. If
the words triple, IRI or prefix are new, read the first section of lesson 1. SPARQL is used here
only in passing; lesson 4 teaches it. Everything in the hotel is invented.

## Concept

### The open world assumption

OWL is the language that ontology files such as `ontology/tier3-iot-security.ttl` are written in.
It assumes an **open world**: a fact that is not stated is not false, only unknown. If the data
does not say that a lock is installed in Room 204, OWL does not conclude the lock is elsewhere. It
concludes nothing, since someone may add that fact tomorrow.

That is the right default for sharing knowledge: nobody holds all the facts. It is the wrong
default for a check. A check must be able to say "this is missing, and that is a problem". An OWL
reasoner, which works out what must follow from what is stated, will not report a missing fact as
an error. At most it will infer something new from it.

**This demo runs no OWL reasoner.** Nothing in it infers new facts from the ontology. The ontology
files give names and a class hierarchy, and the rules read the facts as written.

### A stated claim is not a checked fact

The data states that `data:Guest_VLAN_204` is `iot:isolatedFrom` the point-of-sale VLAN. That is a
claim, and nothing makes it true. Another fact, `iot:routesTo`, can say traffic does travel from
that VLAN to another. Both can be in the graph at once, and an open-world reading has no
complaint: one fact does not cancel the other. A person looking at the graph has to notice. A
claim of isolation is only a promise until something checks that no route crosses it.

### SHACL, from zero

**SHACL** (Shapes Constraint Language) is a way to write down what a graph must satisfy, and to
check a graph against it. It reads the graph as stated, with no inference, and reports each place
it does not fit. That is the closed-world check that OWL does not do. The rules of this demo,
R1 to R4, are SHACL shapes in `shapes/hotel.shacl.ttl`, run by `o4t check`.

A shape is a Turtle description of a constraint:

- A **node shape** (`sh:NodeShape`) is about things in the graph. Its **target** says which:
  `sh:targetClass iot:GuestVLAN` means "every instance of the guest VLAN class". Others are
  `sh:targetSubjectsOf` (everything that has a given predicate) and `sh:targetObjectsOf`.
- A **property constraint** says something about one predicate of the targets. It is a
  `sh:PropertyShape` with a `sh:path` and limits such as `sh:minCount 1` and `sh:in (...)`. This
  one, from rule R1, says a room has exactly one of four statuses:

  ```turtle
  rules:R1-room-status a sh:PropertyShape ;
      sh:path hosp:status ;
      sh:minCount 1 ; sh:maxCount 1 ;
      sh:in ( "Available" "Occupied" "Dirty" "OutOfOrder" ) ;
      sh:message "a room needs exactly one status: Available, Occupied, Dirty or OutOfOrder" .
  ```

- A **SPARQL constraint** (`sh:sparql`) is for what a property constraint cannot express. It holds
  a SPARQL query that returns the places where the rule is *broken*. Each row is a finding. The
  query refers to the thing being checked as `$this`.
- `sh:message` is the text a finding carries. A `{?other}` in it is replaced by that variable's
  value in the row.

## Worked example

Rule R3 says every guest VLAN is declared isolated from every restricted VLAN and has no route to
one. This is the shape for it, trimmed to the two constraints that matter here:

```turtle
rules:R3-guest a sh:NodeShape ;
    sh:targetClass iot:GuestVLAN ;
    sh:sparql rules:R3-guest-isolated, rules:R3-guest-route .
rules:R3-guest-isolated sh:prefixes rules:prefixes ;
    sh:message "not declared isolated from {?other}" ;
    sh:select """
        SELECT $this ?other WHERE {
            ?other a/rdfs:subClassOf* iot:RestrictedVLAN .
            FILTER NOT EXISTS { $this iot:isolatedFrom ?other }
        }""" .
rules:R3-guest-route sh:prefixes rules:prefixes ;
    sh:message "has a route to {?other}" ;
    sh:select """
        SELECT $this ?other WHERE {
            $this iot:routesTo+ ?other .
            ?other a/rdfs:subClassOf* iot:RestrictedVLAN .
        }""" .
```

Read it as two sentences. The target is every guest VLAN. The first query finds each restricted
VLAN that is not declared isolated: the check fails once per missing declaration. The second
finds each restricted VLAN reachable through any number of `iot:routesTo` steps (that is what the
`+` means: one or more) and fails once per route.

The main data has no findings:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z
```

```text
no findings
```

Now the files in `docs/class/exercises/05/start`. One file differs from the main data,
`data/security-network.ttl`. It adds a lobby Wi-Fi VLAN, `data:Lobby_VLAN`, with ID 30. The lobby
VLAN is declared isolated from both restricted VLANs, and yet it has a route to the point-of-sale
VLAN. And the guest VLAN of Room 204 has a route to the lobby VLAN. Copy the folder and run the
check on it:

```bash
cp -r docs/class/exercises/05/start output/lesson-05
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-05
```

```text
R3 data:Guest_VLAN_204: has a route to https://example.org/o4t/data#POS_VLAN
R3 data:Lobby_VLAN: has a route to https://example.org/o4t/data#POS_VLAN
```

The command exits with code 1 because there are findings. Both findings name the same route end
point. The lobby VLAN has the direct route. Guest VLAN 204 reaches the point-of-sale VLAN through
the lobby: two steps, a route nobody declared. Both VLANs still claim isolation, and both claims are false
by the model's own facts. The claims are stated, not checked, until the rule reads them.

Run the lesson's check to see it fail as well:

```bash
uv run pytest docs/class/test_lesson_05.py
```

It fails with the rules' findings, one line for each VLAN.

This tool reports on the facts recorded in the files. It does not look at a real network, and it
enforces no isolation. A "no findings" result means the recorded claims do not contradict each
other. It does not mean any traffic is blocked.

## Exercise

Work in the copy you made, `output/lesson-05`. If you have not made it yet:
`cp -r docs/class/exercises/05/start output/lesson-05`.

Change `output/lesson-05/data/security-network.ttl` so the rule has nothing to report. The route
from a guest VLAN to a restricted VLAN has to go, because it is a real fact about the network
that breaks the claim. Leave the claims alone: the claim that each guest VLAN is isolated from each
restricted VLAN is what the network is supposed to be.

Run the check until it passes:

```bash
uv run pytest docs/class/test_lesson_05.py
```

To use your file in the commands, add `--overlay output/lesson-05`. The check fails if you delete a
VLAN, change a VLAN's type, or remove a claim of isolation: making the rule pass by removing the
facts it tests is not a fix. To start again, run `rm -rf output/lesson-05` and copy again.

## Hint

<details>
<summary>Show the hint</summary>

Look at the findings: both end at the point-of-sale VLAN. Find the line in
`data:Lobby_VLAN` that says `iot:routesTo data:POS_VLAN`. That is the only route to a restricted
VLAN anywhere in the file. The line before it needs its `;` changed to `.` once the route line is
removed, because the isolation line becomes the last of the record.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/05/solution`, holds a `security-network.ttl` with the
lobby VLAN and no route from it to the point-of-sale VLAN:

```turtle
data:Lobby_VLAN a iot:GuestVLAN ;
    rdfs:label "lobby Wi-Fi VLAN" ;
    iot:vlanID 30 ;
    iot:isolatedFrom data:POS_VLAN, data:BackOffice_VLAN .
```

The guest VLAN of Room 204 still routes to the lobby VLAN. That is fine: the lobby is itself a
guest VLAN, and nothing from it leads to a restricted one. The route `Guest_VLAN_204 -> Lobby_VLAN`
is allowed, and the route to the point-of-sale VLAN was the problem. The main data has no lobby VLAN at all.

The command now prints `no findings` and exits 0.

The check asks for each of these on purpose. The two guest VLANs are still typed as guest VLANs
and the two restricted ones as restricted, so none was retyped to get out of the rule. Each guest
VLAN is still declared isolated from both restricted ones, so no claim was dropped. And the rules
report nothing at 2026-11-25T12:00:00Z. Removing the claims, or the VLANs, or the type, would also
silence R3, and the check refuses all of those.

</details>
