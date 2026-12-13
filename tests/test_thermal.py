"""Compile the production-independent C function, then exercise it as a sequence."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ThermalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = Path(tmp.name) / ("probe.exe" if os.name == "nt" else "probe")
        subprocess.run([
            os.environ.get("CC", "gcc"), "-std=c99", "-Wall", "-Wextra", "-Werror",
            "-pedantic", "-O2", "-Ifirmware", "firmware/thermal.c",
            "tests/thermal_probe.c", "-o", str(cls.exe)
        ], check=True, cwd=ROOT)

    def run_steps(self, x16):
        result = subprocess.run([str(self.exe), *map(str, x16)],
                                capture_output=True, text=True, check=True)
        return result.stdout.splitlines()

    def test_a01_reference_trace(self):
        profile = json.loads((ROOT / "configs/thermal.example.json").read_text("utf-8"))
        self.assertEqual(profile["temperatures_c"], [37, 39, 40, 39, 38])
        self.assertEqual(profile["expected_requests"], ["OFF", "OFF", "ON", "ON", "OFF"])
        actual = self.run_steps([int(c * 16) for c in profile["temperatures_c"]])
        self.assertEqual(actual, profile["expected_requests"])
        print("TC-A01 (simulated temperatures, C requests only):", " ".join(actual))

    def test_immediately_below_and_at_start(self):
        self.assertEqual(self.run_steps([37*16, 40*16-1, 40*16]), ["OFF", "OFF", "ON"])

    def test_immediately_above_and_at_stop(self):
        self.assertEqual(self.run_steps([41*16, 38*16+1, 38*16]), ["ON", "ON", "OFF"])

    def test_hold_state_across_all_interior_values(self):
        inside = list(range(38*16+1, 40*16))
        self.assertEqual(self.run_steps([38*16] + inside), ["OFF"] * (1 + len(inside)))
        self.assertEqual(self.run_steps([40*16] + inside[::-1]), ["ON"] * (1 + len(inside)))

    def test_initial_dead_band_has_no_implicit_gpio_choice(self):
        self.assertEqual(self.run_steps([39*16, 39*16, 40*16]), ["UNDECIDED", "UNDECIDED", "ON"])
        self.assertEqual(self.run_steps([39*16, 38*16]), ["UNDECIDED", "OFF"])

    def test_repeated_extremes_and_negative_reading(self):
        self.assertEqual(self.run_steps([-16, 40*16, 40*16, 38*16, 38*16]),
                         ["OFF", "ON", "ON", "OFF", "OFF"])
