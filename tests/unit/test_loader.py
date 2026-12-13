import pytest

from ontology4tier.loader import MAX_BYTES, LoadError, load

PREFIXES = (
    "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
    "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
    "@prefix hosp: <https://example.org/o4t/hosp#> .\n"
)


@pytest.mark.parametrize(
    "text",
    [
        "hosp:Room a owl:Class",  # truncated: no full stop
        PREFIXES + "hosp:Room a owl:Class ; rdfs:subClassOf hosp:Missing .",
        PREFIXES + "hosp:Room a owl:Class ; hosp:undeclared 1 .",
        "#" * (MAX_BYTES + 1),
    ],
    ids=["syntax", "unknown-object", "unknown-predicate", "too-large"],
)
def test_bad_file_is_rejected_by_name(tmp_path, text):
    path = tmp_path / "bad.ttl"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(LoadError) as error:
        load([path])
    assert "bad.ttl" in str(error.value)


def test_missing_file(tmp_path):
    with pytest.raises(LoadError):
        load([tmp_path / "absent.ttl"])


@pytest.mark.parametrize("value", ["2026-11-24T15:00:00", "yesterday"], ids=["naive", "malformed"])
def test_time_without_timezone_is_rejected(tmp_path, value):
    path = tmp_path / "bad.ttl"
    path.write_text(
        f'<urn:x:a> <urn:x:at> "{value}"^^<http://www.w3.org/2001/XMLSchema#dateTime> .',
        encoding="utf-8",
    )
    with pytest.raises(LoadError) as error:
        load([path])
    assert "bad.ttl" in str(error.value)


@pytest.mark.parametrize(
    "literal",
    ['"yes"^^xsd:boolean', '"ten"^^xsd:integer', '"2026-13-99T00:00:00Z"^^xsd:dateTime'],
    ids=["boolean", "integer", "date"],
)
def test_malformed_literal_is_rejected(tmp_path, literal):
    path = tmp_path / "bad.ttl"
    path.write_text(
        f"@prefix xsd: <http://www.w3.org/2001/XMLSchema#> . <urn:x:a> <urn:x:p> {literal} .",
        encoding="utf-8",
    )
    with pytest.raises(LoadError) as error:
        load([path])
    assert "bad.ttl" in str(error.value)
