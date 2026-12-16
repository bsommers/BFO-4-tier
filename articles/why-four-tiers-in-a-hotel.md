# Why Four Tiers in a Hotel

A hotel check-in looks like one action at the desk. Behind it, a room changes status, a key is issued, a thermostat warms up, a network is opened for the guest, and someone should be able to say later what happened. This article follows those facts through a small model in four tiers: an upper ontology (BFO), a middle tier of general terms, domain ontologies for the hotel and its devices, and instance records.

**Everything here is invented.** There is no real hotel, guest or booking. The model holds records and checks them. It does not control a lock, a thermostat or a network, and no property system is connected. It does no OWL reasoning and reads no live data.

Every command below runs from the root of [the repository](https://github.com/bsommers/BFO-4-tier), after `uv sync`.

![The hotel model loaded in the 3D visualizer, drawn as four stacked tiers](../docs/assets/article/hotel-tiers.webp)

The picture is this model's own export, loaded into the [ontology graph visualizer](https://github.com/bsommers/ontology-graph-visualizer). BFO is at the top, the records are at the bottom, and the panel on the left counts the nodes in each tier and graph.

```bash
uv run o4t export --out output/hotel-4tier.json
```

```text
exported: 81 nodes, 117 edges -> output/hotel-4tier.json
```

## One Event, Several Records

Sam Rivera has a reservation for Room 205. The check-in is a small JSON file that names the reservation, the guest, the room and the time.

```bash
uv run o4t apply events/check-in-8850.json --fresh --out output/article
```

```text
applied: check_in res_8850 -> output/article/state.ttl
```

The new file, `output/article/state.ttl`, differs from the starting data like this:

| Record | Before | After |
|---|---|---|
| Room 205 | `Available` | `Occupied` |
| Mobile key | none | `MobileKey_8850`, active, issued to Sam, for `Door_Lock_205` |
| Thermostat 205 | `Eco`, 18.0 °C | `Comfort`, 21.0 °C |
| Lighting 205 | scene `Off` | scene `Welcome` |
| Guest network | none | `Guest_VLAN_205`, isolated from the point-of-sale and back-office VLANs, with Sam assigned |
| Check-in and audit log | none | `CheckIn_8850` and `AuditLog_CheckIn_8850`, which references the key and the VLAN |

The event is accepted or refused as a whole. If the room is not available, or the event would leave a fault that the rules can see in what it changed, nothing is written.

## From One Key up to BFO

Jane Doe, the guest in Room 204, holds `MobileKey_441`. What kind of thing is it? The model answers by following one link at a time:

```bash
uv run python - <<'EOF'
from pathlib import Path
from rdflib import RDF, RDFS, Graph, URIRef

graph = Graph()
for path in [*Path("ontology").glob("*.ttl"), Path("data/smart-building.ttl")]:
    graph.parse(path)
key = URIRef("https://example.org/o4t/data#MobileKey_441")
kind = graph.value(key, RDF.type)
while kind:
    print(kind.n3(graph.namespace_manager))
    kind = graph.value(kind, RDFS.subClassOf)
EOF
```

```text
iot:MobileKey
mid:AuthenticationToken
mid:InformationContentEntity
obo:BFO_0000031
obo:BFO_0000002
obo:BFO_0000001
```

Read from the top of the output: a mobile key (Tier 3, the device domain) is an authentication token, which is an information content entity (both Tier 2), which is a BFO *generically dependent continuant*, a *continuant*, an *entity* (Tier 1). The key is information, not a piece of hardware: the phone that carries it could change and it would be the same key.

Each tier answers a different question. Tier 1 says what sort of thing exists at all. Tier 2 holds words any business needs, such as person, facility and token. Tier 3 holds the words of one field. Tier 4 holds the facts.

![MobileKey_441 selected in the visualizer, with its links and part of its lineage in the inspector](../docs/assets/article/mobile-key.webp)

The inspector on the right shows the key's links to Reservation 8841, Jane Doe and `Door_Lock_204`. Its lineage panel lists only "mobile key" and "authentication token". The rest of the climb to BFO is in the output above, not in this picture.

## A Modelling Mistake and Its Fix

It is tempting to write that a guest is a kind of person, and the visualizer's built-in sample does:

```turtle
hosp:Guest rdfs:subClassOf mid:Person .
data:guest_jane_doe a hosp:Guest .
```

Being a guest is not what Jane *is*. It is something that holds of her during a stay, and it can end while she stays the same person. BFO calls this a role:

```turtle
hosp:GuestRole rdfs:subClassOf obo:BFO_0000023 .   # BFO role
data:guest_jane_doe a mid:Person ;
    mid:bearerOf data:GuestRole_8841 .
data:GuestRole_8841 a hosp:GuestRole .
```

The safety rules do not notice the mistake. This run uses the mistaken files from lesson 2 of the class:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay docs/class/exercises/02/start
```

```text
no findings
```

Rules check the facts they were written to check. Whether the classes make sense is a separate question, and it takes a person, or a test written for that question, to ask it. The sample data records a role only for Jane's stay; the check-in and check-out events do not add or end roles.

## A Rule Catches a Stale Key

Jane's reservation ends at 11:00 UTC on 27 November 2026. The data records no check-out, and her key is still marked active. Ask for a check the following midnight:

```bash
uv run o4t check --fresh --at 2026-11-28T00:00:00Z
```

```text
R2 data:MobileKey_441: active, but no reservation covers this time
```

Rule R2 says that an active key needs a current, checked-in stay. It reports the fault. It does not switch the key off.

A second question is who may open the room. During the stay:

```bash
uv run o4t who-can-open Room_204 --fresh --at 2026-11-25T12:00:00Z
```

```text
data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
```

And afterwards:

```bash
uv run o4t who-can-open Room_204 --fresh --at 2026-11-28T00:00:00Z
```

```text
no one
```

The query answers from the reservation and the times, so it says no one, although the key record still says active. That difference is what R2 reports. A real lock would do whatever its own system told it to; this model only says what the records justify.

## Adding a Spa

Now the hotel opens a spa, with treatment rooms, appointments and sessions. In this structure that is two new files, one for Tier 3 and one for Tier 4:

```bash
find docs/class/exercises/07/solution -name '*.ttl' | sort
```

```text
docs/class/exercises/07/solution/data/spa-ops.ttl
docs/class/exercises/07/solution/ontology/tier3-spa.ttl
```

The first holds the records and the second the terms. Each new class hangs from something that already exists: a treatment room is a `mid:Facility`, an appointment is a `mid:InformationContentEntity`, and a treatment session is a BFO process. No Tier 1 or Tier 2 file is edited.

```bash
uv run o4t export --overlay docs/class/exercises/07/solution --out output/hotel-spa.json
```

```text
exported: 87 nodes, 127 edges -> output/hotel-spa.json
```

That is 6 more nodes and 10 more edges than the 81 and 117 before, in two new graphs, `tier3-spa` and `spa-ops`.

![The model with the spa added, with a spa appointment selected in the visualizer](../docs/assets/article/spa-domain.webp)

The selected node is the appointment. The inspector lists its real links: booked by Jane D. (the spa app's record of the guest), charged to Reservation 8841, held in treatment room 1, and fulfilled by a session. Those links are what make the spa part of the hotel's model and not a second model beside it. The highlighted lines in the 3D view also reach nodes that have nothing to do with the appointment, so read the inspector for what is connected.

Adding terms did not add checks. The spa uses none of the properties that the four rules read, so the rules have nothing to say about spa bookings until someone writes a rule for them.

## Try It

The [class](../docs/class/README.md) has seven lessons built on this model. They include sorting terms into tiers, fixing the guest role, merging the records of one guest, finding a broken network isolation and, last, adding a spa of your own. You need basic Python and git, and no knowledge of RDF.
