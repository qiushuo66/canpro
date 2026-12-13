"""Contract of the offline acceptance vector; no CAN adapter required."""

from pathlib import Path
import json
import unittest

from tools.check_repository import validate_profile


ROOT = Path(__file__).resolve().parents[1]


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.profile = json.loads((ROOT / "configs/thermal.example.json").read_text("utf-8"))

    def test_reference_vector(self):
        self.assertEqual(validate_profile(self.profile), [])

    def test_case_identifier(self):
        for invalid in (None, "", True, "other"):
            with self.subTest(value=invalid):
                self.assertTrue(validate_profile(dict(self.profile, case_id=invalid)))

    def test_empty_or_different_lengths(self):
        for invalid in (None, [], ["OFF"]):
            with self.subTest(value=invalid):
                self.assertTrue(validate_profile(dict(self.profile, expected_requests=invalid)))

    def test_wrong_request_type(self):
        self.profile["expected_requests"][2] = True
        self.assertTrue(validate_profile(self.profile))

    def test_bad_temperature(self):
        for invalid in (None, True, "40", 39.1, float("nan"), 9999):
            with self.subTest(value=invalid):
                self.profile["temperatures_c"][1] = invalid
                self.assertTrue(validate_profile(self.profile))

    def test_unsupported_fields(self):
        self.assertTrue(validate_profile(dict(self.profile, routes=[])))

    def test_bad_structure(self):
        for malformed in (None, [], {}, False):
            self.assertTrue(validate_profile(malformed))
