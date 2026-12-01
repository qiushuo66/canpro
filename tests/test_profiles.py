"""Meaningful configuration boundaries; these are not CAN hardware tests."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from tools.check_repository import validate_profile


CONFIGS = Path(__file__).resolve().parents[1] / "configs"


class ProfileValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.classic = json.loads((CONFIGS / "classic_can.example.json").read_text(encoding="utf-8"))
        self.fd = json.loads((CONFIGS / "can_fd.example.json").read_text(encoding="utf-8"))

    def assert_invalid(self, profile: object, reason: str) -> None:
        issues = validate_profile(profile)
        self.assertTrue(any(reason in issue for issue in issues), issues)

    def test_checked_in_profiles_are_valid(self) -> None:
        for profile in (self.classic, self.fd):
            with self.subTest(profile=profile["name"]):
                self.assertEqual(validate_profile(profile), [])

    def test_standard_identifier_boundaries(self) -> None:
        self.classic["routes"][0]["match_id"] = "0x000"
        self.classic["routes"][0]["rewrite_id"] = "0x7FF"
        self.assertEqual(validate_profile(self.classic), [])
        self.classic["routes"][0]["rewrite_id"] = "0x800"
        self.assert_invalid(self.classic, "IDs must be hexadecimal")

    def test_identifier_requires_unambiguous_hexadecimal(self) -> None:
        for invalid in (256, True, "256", "0x100 garbage", "-0x1"):
            with self.subTest(value=invalid):
                profile = deepcopy(self.classic)
                profile["routes"][0]["match_id"] = invalid
                self.assert_invalid(profile, "IDs must be hexadecimal")

    def test_classic_payload_cannot_silently_expand(self) -> None:
        self.classic["routes"][0]["payload_length"] = 64
        self.assert_invalid(self.classic, "payload_length")

    def test_fd_non_linear_payload_lengths(self) -> None:
        for length in (0, 8, 12, 16, 20, 24, 32, 48, 64):
            with self.subTest(length=length):
                self.fd["routes"][-1]["payload_length"] = length
                self.assertEqual(validate_profile(self.fd), [])
        for length in (9, 10, 11, 31, 63, 65, True):
            with self.subTest(length=length):
                self.fd["routes"][-1]["payload_length"] = length
                self.assert_invalid(self.fd, "payload_length")

    def test_unknown_and_duplicate_channels_are_rejected(self) -> None:
        self.classic["routes"][0]["target"] = "missing_bus"
        self.assert_invalid(self.classic, "unknown channel")
        self.classic["channels"][1]["name"] = "can_a"
        self.assert_invalid(self.classic, "duplicates can_a")

    def test_same_bus_route_is_rejected(self) -> None:
        self.classic["routes"][0]["target"] = "can_a"
        self.assert_invalid(self.classic, "source and target must differ")

    def test_duplicate_match_rule_is_rejected(self) -> None:
        duplicate = deepcopy(self.classic["routes"][0])
        duplicate["name"] = "ambiguous_mapping"
        duplicate["rewrite_id"] = "0x201"
        self.classic["routes"].append(duplicate)
        self.assert_invalid(self.classic, "duplicates a source channel and match_id")

    def test_cross_bus_chain_without_repeated_id_is_not_a_cycle(self) -> None:
        route = deepcopy(self.classic["routes"][0])
        route.update(name="forward_next_id", source="can_b", target="can_a", match_id="0x200", rewrite_id="0x300")
        self.classic["routes"].append(route)
        self.assertEqual(validate_profile(self.classic), [])

    def test_rewritten_id_loop_is_rejected(self) -> None:
        route = deepcopy(self.classic["routes"][0])
        route.update(name="reflect_status", source="can_b", target="can_a", match_id="0x200", rewrite_id="0x100")
        self.classic["routes"].append(route)
        self.assert_invalid(self.classic, "forwarding cycle")

    def test_fd_requires_explicit_timing_and_boolean_brs(self) -> None:
        self.fd["channels"][0].pop("data_bitrate")
        self.assert_invalid(self.fd, "data_bitrate")
        self.fd["channels"][0]["bitrate_switch"] = "false"
        self.assert_invalid(self.fd, "bitrate_switch must be a boolean")

    def test_fd_brs_can_be_disabled_without_changing_frame_capacity(self) -> None:
        for channel in self.fd["channels"]:
            channel["bitrate_switch"] = False
        self.assertEqual(validate_profile(self.fd), [])

    def test_fd_timing_is_not_a_classic_can_setting(self) -> None:
        self.classic["channels"][0]["data_bitrate"] = 2_000_000
        self.assert_invalid(self.classic, "must not configure FD timing")

    def test_wrong_json_shapes_and_boolean_numbers_are_rejected(self) -> None:
        self.assert_invalid([], "JSON object")
        self.classic["channels"][0]["nominal_bitrate"] = True
        self.assert_invalid(self.classic, "nominal_bitrate")
        self.classic["routes"] = [None]
        self.assert_invalid(self.classic, "must be an object")


if __name__ == "__main__":
    unittest.main()
