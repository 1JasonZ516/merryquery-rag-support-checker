"""Smoke tests for the three public synthetic checker inputs."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.checker import run_checker


ROOT = Path(__file__).resolve().parent
TIMESTAMP = "2026-08-06T08:56:44Z"


class PublicPrototypeSmokeTests(unittest.TestCase):
    def run_case(self, filename: str) -> dict[str, object]:
        payload = json.loads((ROOT / "data" / filename).read_text(encoding="utf-8"))
        return run_checker(payload, run_id=f"PUBLIC:{filename}", run_timestamp=TIMESTAMP)

    def test_sufficient_consistent_case(self) -> None:
        output = self.run_case("case-sufficient.json")
        self.assertEqual(output["support"], "Sufficient")
        self.assertEqual(output["consistency"], "Consistent")
        self.assertIsNone(output["warning"])

    def test_partial_consistent_case(self) -> None:
        output = self.run_case("case-partial.json")
        self.assertEqual(output["support"], "Partial")
        self.assertEqual(output["consistency"], "Consistent")
        self.assertIsNotNone(output["warning"])

    def test_partial_conflicting_case(self) -> None:
        output = self.run_case("case-conflicting.json")
        self.assertEqual(output["support"], "Partial")
        self.assertEqual(output["consistency"], "Conflicting")
        self.assertIsNotNone(output["warning"])


if __name__ == "__main__":
    unittest.main()
