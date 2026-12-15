# Lesson 6: Events and time

[← Course index](README.md) · [Lesson 5](05-open-world-and-shacl.md) · [Project README](../../README.md)

You can take this lesson without lessons 1 to 5. It has its own start folder and work folder. If
the words triple, IRI or prefix are new, read the first section of lesson 1. Everything in the
hotel is invented.

## Concept

### An event is a record

Guest Jane Doe checked out of Room 204 on 27 November at 10:30 UTC. In this model that is not a
change to a field. It is a new thing in the data: a **check-out record**, typed
`hosp:CheckOutEvent`, that says which reservation it settles and when it happened.

```turtle
data:CheckOut_8841 a hosp:CheckOutEvent ;
    mid:occurredAt "2026-11-27T10:30:00Z"^^xsd:dateTime ;
    hosp:settlesReservation data:res_8841 .
```

Keeping the record has a reason. The record lets anyone ask later what happened and when, and
the rules can read it. But **a record states a fact; it does not make other facts follow**. Writing
down that the guest has left does not, by itself, switch off the key or delete the stored card
token. Something has to do that. In a real hotel it is software reacting to the event. Here it is
the command `o4t apply`, and you will do it by hand in the exercise.

### Time in the model

Every time in the data is an `xsd:dateTime` with a **time zone**: the `Z` at the end means UTC,
and `+02:00` means two hours ahead of it. The loader refuses a time with no zone, because
`10:30` alone does not say which 10:30. Two times written with different offsets are compared as
the instants they are: `12:30+02:00` and `10:30Z` are the same moment.

A stay is a **half-open interval**: it includes the start and excludes the end, written
`[start, end)`. Reservation 8841 runs from 2026-11-24T15:00:00Z up to, but not including,
2026-11-27T11:00:00Z. At exactly 11:00 the stay is over. Half-open intervals mean two stays in one
room, one ending at 11:00 and the next starting at 11:00, never overlap at any instant.

### The rules that read events and time

The checks use a time you give with `--at`. Two of the four rules are about what must be true
once a stay has ended:

- **R2**, key entitlement: a key that is marked active at the time checked must be backed by a
  reservation that covers that time and by a guest who has checked in and has not checked out.
  Otherwise the key is "active, but" something is wrong.
- **R4**, temporary data: after a reservation's check-out, no temporary payment token and no ID
  scan may remain for it. They exist only for the length of the stay.

## Worked example

The main data is a stay in progress. Checked during the stay, it is clean:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --fresh
```

```text
no findings
```

Checked on 28 November, after the stay, the key is a problem. Nobody recorded the check-out, so
the key is still marked active though no reservation covers that time:

```bash
uv run o4t check --at 2026-11-28T00:00:00Z --fresh
```

```text
R2 data:MobileKey_441: active, but no reservation covers this time
```

`--fresh` says to ignore the state of any earlier `apply`. The project ships an event file,
`events/check-out-8841.json`. Apply it into a scratch folder, which leaves the main data alone:

```bash
uv run o4t apply events/check-out-8841.json --out output/lesson-06-applied
```

```text
applied: check_out res_8841 -> output/lesson-06-applied/state.ttl
```

```bash
uv run o4t check --at 2026-11-28T00:00:00Z --data output/lesson-06-applied
```

```text
no findings
```

The event did several things at once, and each is a fact the rules read. It added the check-out
record. It set the key `iot:isActive false`. It deleted the payment token and the ID scan. It set
the room to `Dirty`, the thermostat to Eco and the lights to Off, ended the guest's network lease
and added an audit log entry. Only the first three matter to the rules at this time.

Now the hand-made version. Copy the start folder:

```bash
cp -r docs/class/exercises/06/start output/lesson-06
```

In `output/lesson-06/data/hotel-ops.ttl` somebody has typed the check-out record from above, and
nothing else. The key is still active and the token and scan are still there. Check it after the
stay:

```bash
uv run o4t check --at 2026-11-28T00:00:00Z --overlay output/lesson-06
```

```text
R2 data:MobileKey_441: active, but no reservation covers this time
R2 data:MobileKey_441: active, but the guest has checked out
R4 data:IDScan_8841: still held after check-out
R4 data:PaymentToken_8841: still held after check-out
```

The command exits with code 1. The record alone is not enough: now the rules can see the
check-out, so the key's finding is joined by a second one and R4 reports the two temporary items.

Time matters to the check. Asked a minute before the check-out, the same files are clean, because
at that moment the guest is still in the room:

```bash
uv run o4t check --at 2026-11-27T10:29:00Z --overlay output/lesson-06
```

```text
no findings
```

Here is the part worth noticing. Ask who may open the door a quarter of an hour after the
check-out:

```bash
uv run o4t who-can-open Room_204 --at 2026-11-27T10:45:00Z --overlay output/lesson-06
```

```text
no one
```

The question already says nobody, because the query reads the check-out record, though the key is
still marked active. Compare the main data, which has no check-out record:

```bash
uv run o4t who-can-open Room_204 --at 2026-11-27T10:45:00Z --fresh
```

```text
data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
```

So in the start folder two parts of the model disagree. The entitlement says no one may enter. The
key record still says it is active. In a real system the door lock might read the key record and
not the entitlement. That is what R2 exists to catch: **a record and an entitlement that
disagree**. Run the lesson's check to see it fail as well:

```bash
uv run pytest docs/class/test_lesson_06.py
```

It fails with the rules' findings.

This tool reports on the facts recorded in the files. It controls no lock and holds no card
number. A clean result means the recorded facts agree with each other.

## Exercise

Work in the copy you made, `output/lesson-06`. If you have not made it yet:
`cp -r docs/class/exercises/06/start output/lesson-06`.

Make the files say what a completed check-out says, so that nothing is reported after the stay:

1. Switch the key off in `data/smart-building.ttl`.
2. Remove the two temporary items from `data/hotel-ops.ttl`.

Leave the check-out record where it is. It is the history of what happened, and the rules need it:
they read it to know the stay has ended.

Run the check until it passes:

```bash
uv run pytest docs/class/test_lesson_06.py
```

To use your files in the commands, add `--overlay output/lesson-06`. The check passes only when
the check-out record is still there and still settles the reservation, the key is still there with
one `iot:isActive` value of `false`, nothing in the data mentions the token or the scan, and the
rules report nothing at 2026-11-28T00:00:00Z. Deleting the check-out record or the key would also
quiet some findings, and the check refuses both: making a rule pass by removing the facts it
tests is not a fix. To start again, run `rm -rf output/lesson-06` and copy again.

## Hint

<details>
<summary>Show the hint</summary>

Two files change. In `smart-building.ttl`, `data:MobileKey_441` has a line `iot:isActive true .`
Change the word, and keep the key. In `hotel-ops.ttl`, the block under "Held only for the length
of the stay" has two records, `data:PaymentToken_8841` and `data:IDScan_8841`. Remove both whole,
from `data:...` down to each final `.`. The R4 findings name them.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/06/solution`, holds both files. In
`smart-building.ttl` the key now ends:

```turtle
data:MobileKey_441 a iot:MobileKey ;
    iot:unlocksDevice data:Door_Lock_204 ;
    iot:forReservation data:res_8841 ;
    iot:issuedTo data:guest_jane_doe ;
    iot:isActive false .
```

`hotel-ops.ttl` keeps `data:CheckOut_8841` and no longer has the payment token or the ID scan.
`o4t check --at 2026-11-28T00:00:00Z --overlay docs/class/exercises/06/solution` prints
`no findings` and exits 0.

The key stays, switched off, because a key that is off is still a fact: it was issued, and it no
longer opens anything. That differs from the token and the scan, which the model says must not
outlive the stay. Their records go, in full, including any statement that mentions them.

The check asks for the check-out record to remain, and that is deliberate. R4 only fires when it
can see a check-out, so the surest way to silence R4 and R2 is to delete the record, and then
the data says the guest never left. That makes the rules pass by erasing the fact that
started the requirement. The check refuses it.

The real event, `o4t apply`, did this for you and more, and that is the lesson of the whole
course in one place: an event is a record, and what follows from it is a separate step that has to
be done, or checked, by something.

</details>
