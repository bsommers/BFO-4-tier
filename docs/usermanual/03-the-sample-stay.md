# The sample stay

[← Manual](README.md) · [Project README](../../README.md)

Reservation 8841 is for Room 204, from 2026-11-24 15:00 to 2026-11-27 11:00 UTC. The guest checks
in at 15:15 on the 24th.

| File | Records |
|---|---|
| `data/hotel-ops.ttl` | guest records, rooms 204-206, the reservation, check-in, payment token, ID scan |
| `data/smart-building.ttl` | lock, thermostat and lighting of Room 204, mobile key 441 |
| `data/security-network.ttl` | guest, point-of-sale and back-office VLANs, one audit log |

Two more reservations feed the events. 8850 is for Room 205, which has its own lock, thermostat
and lighting, and has not checked in. 8860 is for Room 206, which is out of order.

The payment token, the ID scan and the point-of-sale VLAN carry [sensitivity tags](../ontology-model.md#tags).

## Run the events

```bash
uv run o4t apply events/check-in-206.json    # refused: R1, the room is OutOfOrder
uv run o4t apply events/check-in-8850.json
uv run o4t apply events/check-out-8841.json --data output/state
```

[Running](../running.md#events) lists what each event changes.

Everything is invented.

Next: [Checking the rules](04-checking-the-rules.md)
