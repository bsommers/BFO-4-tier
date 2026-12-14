# Ontology model

[← Documentation](README.md)

![Following one door lock up the tiers](diagrams/tiers.svg)

## Files

| Tier | File | Holds |
|---|---|---|
| 1 | `ontology/tier1-bfo.ttl` | a subset of BFO 2020 (ISO/IEC 21838-2), with its real IRIs |
| 2 | `ontology/tier2-middle.ttl` | local middle tier, modelled on CCO but not importing it |
| 3 | `ontology/tier3-hospitality.ttl` | hotel operations |
| 3 | `ontology/tier3-iot-security.ttl` | devices, mobile keys, network segments |
| 3 | `ontology/tier3-vocabulary.ttl` | tags for filtering (SKOS) |
| 4 | `data/*.ttl` | instances |

A file imports only its own tier or a lower-numbered one. The IoT file imports the hospitality file,
its sibling in tier 3. Namespaces are under `https://example.org/o4t/` (`mid`, `hosp`, `iot`, `voc`, `data`).

## Classes

| Tier 2 | Tier 1 parent | Tier 3 children |
|---|---|---|
| Person, Organization | material entity | |
| Facility | material entity | `hosp:Room` |
| Artifact → IoTDevice | material entity | `iot:SmartLock`, `iot:HVACController`, `iot:LightingSystem` |
| Artifact → NetworkNode | material entity | |
| InformationContentEntity | generically dependent continuant | `hosp:Reservation`, `hosp:TemporaryPaymentToken`, `hosp:IDVerificationScan`, `iot:VLAN` → `GuestVLAN`, `RestrictedVLAN` |
| AuthenticationToken | (information content entity) | `iot:MobileKey` |
| CategoryScheme, CategoryTag | (information content entity) | instances in the vocabulary file |
| AuditLog, AccessControlPolicy, DataRetentionRule | (information content entity) | |

Three classes attach directly to tier 1: `hosp:GuestRole` (role), and `hosp:CheckInEvent` and
`hosp:CheckOutEvent` (process).

Tier 1 declares continuant and occurrent disjoint.

## Modelling choices

- A guest is a `Person` bearing a `GuestRole`, not a subclass of `Person`.
- A VLAN is configuration, so it is information, not hardware.
- A mobile key names its reservation (`iot:forReservation`), so a rule can test the stay.

## Relationships the rules and query use

| Property | From → to |
|---|---|
| `hosp:forGuest` | reservation → person |
| `hosp:reservesRoom` | reservation → room |
| `hosp:executesReservation` | check-in → reservation |
| `hosp:settlesReservation` | check-out → reservation |
| `hosp:holdsDataFor` | temporary data → reservation |
| `iot:unlocksDevice` | mobile key → smart lock |
| `iot:issuedTo` | mobile key → person |
| `iot:forReservation` | mobile key → reservation |
| `iot:installedOnRoom` | smart lock → room |
| `iot:isolatedFrom`, `iot:routesTo` | VLAN → VLAN |

`rdfs:domain` and `rdfs:range` describe meaning; they do not reject data. Checks are in
[Rules](rules.md).

## Tags

`ontology/tier3-vocabulary.ttl` holds one SKOS concept scheme, data sensitivity:

| Tag | Broader | Other spellings | Tagged in the sample |
|---|---|---|---|
| sensitive data | | | |
| payment data | sensitive data | card data, PCI | `PaymentToken_8841`, `POS_VLAN` |
| identity data | sensitive data | ID document, KYC | `IDScan_8841` |

`mid:taggedWith` attaches a tag. A tag is a `skos:Concept`, not a class, so adding one changes no
class hierarchy. Inference is off, so [`queries/tagged.rq`](../queries/tagged.rq) follows
`skos:broader*` itself: asking for sensitive data also finds payment and identity data.

Rules never read tags, because a missing tag would then pass a check. If a rule needs a
distinction, model it as a class or property. `skos:altLabel` normalises spellings of a tag; it is
not used to merge people.

## Extending

1. Decide the tier: universal category (1), shared by domains (2), one domain's kind (3), one
   particular thing (4).
2. Declare every new class and property: the loader rejects undescribed terms.
3. Give every class a path to a BFO class; a test enforces it.
4. Run `scripts/verify.sh`. The tier tests list their files by name in
   `tests/unit/test_tiers.py`, so add a new file there.

`o4t check` picks up new files in `ontology/` automatically.
