#!/usr/bin/env python3
"""Low-resource CLI for Fried Chicken Manager financial calculations."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from typing import Any

from analysis_core import CITY_PRESETS, calculate, default_values, sensitivity


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Calculate store profitability without Tk or matplotlib.")
    p.add_argument("--city", choices=tuple(CITY_PRESETS), default="二线城市", help="Preset city tier")
    p.add_argument("--price", type=float, help="Average order price")
    p.add_argument("--orders", type=int, help="Average daily orders")
    p.add_argument("--days", type=int, help="Operating days per month")
    p.add_argument("--rent", type=float, help="Monthly rent")
    p.add_argument("--staff", type=float, help="Monthly staff cost")
    p.add_argument("--utility", type=float, help="Monthly utilities")
    p.add_argument("--cost-rate", type=float, help="Direct-cost fraction, e.g. 0.40")
    p.add_argument("--var-cost", type=float, help="Variable cost per order")
    p.add_argument("--sensitivity", action="store_true", help="Include a 5x5 price/order sensitivity table")
    p.add_argument("--format", choices=("text", "json"), default="text")
    return p


def build_values(args: argparse.Namespace) -> dict[str, Any]:
    values = default_values(args.city)
    for key in ("price", "orders", "days", "rent", "staff", "utility", "cost_rate", "var_cost"):
        value = getattr(args, key)
        if value is not None:
            values[key] = value
    return values


def text_report(values: dict[str, Any], metrics: dict[str, float]) -> str:
    return "\n".join([
        "Fried Chicken Manager — low-resource analysis",
        f"City preset: {values['city']}",
        f"Revenue: {metrics['sales']:,.2f}",
        f"Total cost: {metrics['total_cost']:,.2f}",
        f"Net profit: {metrics['net_profit']:,.2f}",
        f"Net margin: {metrics['net_margin_pct']:.2f}%",
        f"Break-even daily orders: {metrics['breakeven_daily_orders']:.1f}",
    ])


def main() -> int:
    args = parser().parse_args()
    try:
        values = build_values(args)
        metrics = calculate(values)
    except ValueError as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2

    payload: dict[str, Any] = {"inputs": values, "metrics": metrics}
    if args.sensitivity:
        payload["sensitivity"] = sensitivity(values)

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(text_report(values, metrics))
        if args.sensitivity:
            print(f"Sensitivity scenarios: {len(payload['sensitivity'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
