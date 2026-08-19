"""Pure financial calculations for the Fried Chicken Manager.

This module is intentionally standard-library-only so operators can calculate a
store baseline or sensitivity table without starting Tk or importing matplotlib.
"""
from __future__ import annotations

from typing import Any

CITY_PRESETS: dict[str, dict[str, float | int]] = {
    "一线城市": {"rent": 30000, "staff": 40000, "utility": 8000, "cost_rate": 0.45, "avg_price": 35, "avg_orders": 150},
    "二线城市": {"rent": 15000, "staff": 24000, "utility": 4500, "cost_rate": 0.40, "avg_price": 25, "avg_orders": 100},
    "三线城市": {"rent": 8000, "staff": 15000, "utility": 2000, "cost_rate": 0.35, "avg_price": 18, "avg_orders": 80},
}


def default_values(city: str = "二线城市") -> dict[str, Any]:
    if city not in CITY_PRESETS:
        raise ValueError(f"unknown city preset: {city}")
    preset = CITY_PRESETS[city]
    return {
        "city": city,
        "price": float(preset["avg_price"]),
        "orders": int(preset["avg_orders"]),
        "days": 30,
        "rent": float(preset["rent"]),
        "staff": float(preset["staff"]),
        "utility": float(preset["utility"]),
        "cost_rate": float(preset["cost_rate"]),
        "var_cost": 3.0,
    }


def calculate(values: dict[str, Any]) -> dict[str, float]:
    price = float(values["price"])
    orders = int(values["orders"])
    days = int(values["days"])
    rent = float(values["rent"])
    staff = float(values["staff"])
    utility = float(values["utility"])
    cost_rate = float(values["cost_rate"])
    var_cost = float(values["var_cost"])

    if price < 0 or orders < 0 or days <= 0 or min(rent, staff, utility, cost_rate, var_cost) < 0:
        raise ValueError("price, costs and orders must be non-negative; days must be positive")
    if cost_rate > 1:
        raise ValueError("cost_rate must be a fraction between 0 and 1")

    sales = price * orders * days
    direct_cost = sales * cost_rate
    fixed_cost = rent + staff + utility
    total_var_cost = var_cost * orders * days
    gross_profit = sales - direct_cost
    net_profit = gross_profit - fixed_cost - total_var_cost
    contribution_margin = price * (1 - cost_rate) - var_cost
    breakeven_orders = fixed_cost / contribution_margin if contribution_margin > 0 else 0.0

    return {
        "sales": sales,
        "direct_cost": direct_cost,
        "fixed_cost": fixed_cost,
        "variable_cost": total_var_cost,
        "total_cost": direct_cost + fixed_cost + total_var_cost,
        "gross_profit": gross_profit,
        "net_profit": net_profit,
        "gross_margin_pct": (gross_profit / sales * 100) if sales else 0.0,
        "net_margin_pct": (net_profit / sales * 100) if sales else 0.0,
        "breakeven_monthly_orders": breakeven_orders,
        "breakeven_daily_orders": breakeven_orders / days if contribution_margin > 0 else 0.0,
    }


def sensitivity(values: dict[str, Any], changes: tuple[float, ...] = (-0.2, -0.1, 0.0, 0.1, 0.2)) -> list[dict[str, float]]:
    result = []
    for price_change in changes:
        for orders_change in changes:
            candidate = dict(values)
            candidate["price"] = float(values["price"]) * (1 + price_change)
            candidate["orders"] = int(int(values["orders"]) * (1 + orders_change))
            metrics = calculate(candidate)
            result.append({
                "price_change": price_change,
                "orders_change": orders_change,
                "price": candidate["price"],
                "orders": candidate["orders"],
                "net_profit": metrics["net_profit"],
                "net_margin_pct": metrics["net_margin_pct"],
            })
    return result
