from __future__ import annotations

from statistics import mean
from typing import Any, Dict, List, Optional


def _parse_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def analyze_competitor_prices(rows: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Analyze competitor price dataset.

    Input rows should have keys:
      - platform
      - price
      - rating

    Returns:
      - our_product (dict or None)
      - competitors (list)
      - average_competitor_price / min_competitor_price / max_competitor_price
      - price_score (0-100, higher is better for our competitiveness)
    """
    parsed: List[Dict[str, Any]] = []
    for row in rows or []:
        platform = (row.get("platform") or "").strip()
        price = _parse_float(row.get("price"))
        rating = _parse_float(row.get("rating"))
        if not platform or price is None:
            continue
        parsed.append(
            {
                "platform": platform,
                "price": price,
                "rating": rating,
            }
        )

    our_product = None
    competitors: List[Dict[str, Any]] = []
    for r in parsed:
        if r["platform"].strip().lower() == "ourproduct":
            our_product = r
        else:
            competitors.append(r)

    competitor_prices = [r["price"] for r in competitors if r["price"] is not None]

    if not competitor_prices:
        return {
            "our_product": our_product,
            "competitors": competitors,
            "average_competitor_price": None,
            "min_competitor_price": None,
            "max_competitor_price": None,
            "price_score": 50.0,
        }

    avg_comp = mean(competitor_prices)
    min_comp = min(competitor_prices)
    max_comp = max(competitor_prices)

    our_price = our_product["price"] if our_product is not None else None

    if our_price is None:
        price_score = 50.0
    else:
        # Heuristic scoring:
        # - Start from 80 if we are at average
        # - Reward being cheaper, penalize being more expensive.
        base = 80.0
        denom = max(avg_comp, 1.0)
        if our_price <= avg_comp:
            diff_ratio = (avg_comp - our_price) / denom
            price_score = min(100.0, base + 20.0 * diff_ratio)
        else:
            diff_ratio = (our_price - avg_comp) / denom
            price_score = max(0.0, base - 40.0 * diff_ratio)

    return {
        "our_product": our_product,
        "competitors": competitors,
        "average_competitor_price": round(avg_comp, 2),
        "min_competitor_price": round(min_comp, 2),
        "max_competitor_price": round(max_comp, 2),
        "price_score": round(price_score, 2),
    }

