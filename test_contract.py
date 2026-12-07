import json
from pathlib import Path
import unittest

class PublishedReport(unittest.TestCase):
    def test_machine_readable_evidence(self):
        report=json.loads(Path("docs/results.json").read_text())
        self.assertIn("data_sha256",report)
        for digest in report["data_sha256"].values():
            self.assertRegex(digest,r"^[a-f0-9]{64}$")
        self.assertIn("decision",report)
        self.assertIn("validation",report)
    def test_offline_features_and_invalid_inputs(self):
        from main import FEATURES
        from eta import eta
        self.assertNotIn("observed_miles",FEATURES)
        with self.assertRaises(ValueError): eta({},1,2,24,2)
