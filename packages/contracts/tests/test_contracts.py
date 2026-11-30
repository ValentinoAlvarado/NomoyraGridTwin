import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "nomoyra-contracts.schema.json"
EXAMPLES_PATH = ROOT / "examples" / "contracts.examples.json"
SCHEMA_ID = "https://schemas.nomoyra.local/v1/nomoyra-contracts.schema.json"


class CanonicalContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.examples = json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.registry = Registry().with_resource(
            SCHEMA_ID, Resource.from_contents(cls.schema)
        )

    def validator(self, definition):
        wrapper = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$ref": f"{SCHEMA_ID}#/$defs/{definition}",
        }
        return Draft202012Validator(
            wrapper, registry=self.registry, format_checker=FormatChecker()
        )

    def test_all_nine_examples_validate(self):
        self.assertEqual(len(self.examples), 9)
        for name, example in self.examples.items():
            with self.subTest(contract=name):
                self.validator({
                    "site": "Site",
                    "asset": "Asset",
                    "device": "Device",
                    "signal": "Signal",
                    "measurement-event": "MeasurementEvent",
                    "model-manifest": "ModelManifest",
                    "command-intent": "CommandIntent",
                    "authorized-command-envelope": "AuthorizedCommandEnvelope",
                    "command-result": "CommandResult",
                }[name]).validate(example)

    def test_measurement_requires_quality_and_provenance(self):
        event = copy.deepcopy(self.examples["measurement-event"])
        event.pop("quality")
        event.pop("provenance")
        errors = list(self.validator("MeasurementEvent").iter_errors(event))
        self.assertGreaterEqual(len(errors), 2)

    def test_retired_instrumentation_cannot_be_registered_as_asset_type(self):
        asset = copy.deepcopy(self.examples["asset"])
        asset["asset_type"] = "NMY-PA-001"
        self.assertTrue(list(self.validator("Asset").iter_errors(asset)))

    def test_command_envelope_requires_approval_and_integrity(self):
        envelope = copy.deepcopy(self.examples["authorized-command-envelope"])
        envelope.pop("approval")
        envelope.pop("integrity")
        errors = list(self.validator("AuthorizedCommandEnvelope").iter_errors(envelope))
        self.assertGreaterEqual(len(errors), 2)

    def test_unknown_fields_are_rejected_for_telemetry_events(self):
        event = copy.deepcopy(self.examples["measurement-event"])
        event["unreviewed_flag"] = True
        self.assertTrue(list(self.validator("MeasurementEvent").iter_errors(event)))


if __name__ == "__main__":
    unittest.main()
