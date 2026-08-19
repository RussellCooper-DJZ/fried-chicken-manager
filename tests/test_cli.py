import json
import subprocess
import sys
import unittest
from pathlib import Path

from analysis_core import calculate, default_values, sensitivity


ROOT = Path(__file__).parents[1]
CLI = ROOT / "chicken_cli.py"


class LowResourceAnalysisTests(unittest.TestCase):
    def test_default_calculation_is_profitable(self) -> None:
        metrics = calculate(default_values("二线城市"))
        self.assertGreater(metrics["sales"], 0)
        self.assertGreater(metrics["breakeven_daily_orders"], 0)

    def test_sensitivity_table_has_25_scenarios(self) -> None:
        rows = sensitivity(default_values())
        self.assertEqual(len(rows), 25)
        self.assertIn("net_profit", rows[0])

    def test_cli_runs_without_tk_or_matplotlib(self) -> None:
        result = subprocess.run(
            [sys.executable, str(CLI), "--city", "三线城市", "--format", "json", "--sensitivity"],
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["inputs"]["city"], "三线城市")
        self.assertEqual(len(payload["sensitivity"]), 25)

    def test_invalid_cost_rate_returns_error(self) -> None:
        result = subprocess.run(
            [sys.executable, str(CLI), "--cost-rate", "1.1"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("cost_rate", result.stderr)


if __name__ == "__main__":
    unittest.main()
