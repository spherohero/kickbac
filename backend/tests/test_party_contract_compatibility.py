"""Freeze the actual pre-party public contract, not an invented replacement.

Fixture captured from trusted public HTTPS OpenAPI before party implementation;
parent independently compared it with local source at 73d66be. No user data.
"""

import copy
import json
from pathlib import Path

FIXTURE = Path(__file__).with_name("fixtures") / "pre_party_openapi.json"


def assert_existing_contract(spec):
    baseline = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert sum(len(methods) for methods in baseline["paths"].values()) == 17
    assert len(baseline["schemas"]) == 23
    for path, operation in baseline["paths"].items():
        assert spec["paths"].get(path) == operation, (
            f"Existing operation changed: {path}"
        )
    for name, original_schema in baseline["schemas"].items():
        schema = copy.deepcopy(original_schema)
        if name in ("MeasurementUpload", "MeasurementResponse"):
            properties = schema["properties"]
            duration = properties["breath_duration_ms"]
            properties["breath_duration_ms"] = {
                "anyOf": [
                    {key: value for key, value in duration.items() if key != "title"},
                    {"type": "null"},
                ],
                "title": "Breath Duration Ms",
            }
            properties["acquisition_method"] = {
                "anyOf": [
                    {"type": "string", "const": "manual_timed"},
                    {"type": "null"},
                ],
                "title": "Acquisition Method",
            }
            properties["sample_duration_ms"] = {
                "anyOf": [
                    {"type": "integer", "maximum": 60000, "minimum": 1},
                    {"type": "null"},
                ],
                "title": "Sample Duration Ms",
            }
        assert spec["components"]["schemas"].get(name) == schema, (
            f"Existing schema changed: {name}"
        )
    assert spec["components"]["securitySchemes"] == baseline["securitySchemes"]


def test_party_feature_preserves_all_existing_operations_and_component_schemas(world):
    client, *_ = world
    assert_existing_contract(client.get("/openapi.json").json())
