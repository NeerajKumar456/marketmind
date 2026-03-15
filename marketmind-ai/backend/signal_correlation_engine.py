from __future__ import annotations

from typing import Any, Dict, List


def correlate_signals(
    sentiment_summary: Dict[str, Any],
    complaints: Dict[str, Any],
    price_summary: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Connect sentiment, complaints, and pricing into human-readable market alerts.
    The goal is not perfect ML, but clear, explainable rules.
    """
    alerts: List[str] = []

    sentiment_score = float(sentiment_summary.get("sentiment_score", 0.0))
    counts = sentiment_summary.get("sentiment_counts", {}) or {}
    total_reviews = float(sentiment_summary.get("total_reviews", 0) or 0)
    neg_count = float(counts.get("negative", 0) or 0)
    neg_pct = (neg_count / total_reviews * 100.0) if total_reviews > 0 else 0.0

    price_score = float(price_summary.get("price_score", 50.0) or 50.0)
    avg_price = price_summary.get("average_competitor_price")
    our_product = price_summary.get("our_product") or {}
    our_price = our_product.get("price")

    top_complaints = complaints.get("top_complaints") or []

    # 1) Product risk alerts from sentiment
    if neg_pct >= 35 and sentiment_score < 55:
        alerts.append(
            "Customer sentiment is weak (high share of negative reviews). "
            "Product reputation risk is elevated — prioritize quality and support fixes."
        )
    elif neg_pct >= 20 and sentiment_score < 65:
        alerts.append(
            "Meaningful portion of reviews are negative. Monitor closely and close the loop "
            "on top complaints before they erode brand perception."
        )

    # 2) Complaint-based alerts
    if top_complaints:
        # Highlight the first few complaints explicitly
        complaints_preview = ", ".join(top_complaints[:3])
        alerts.append(
            f"Recurring customer pain points detected around: {complaints_preview}. "
            "These should be fed directly into product and CX roadmaps."
        )

        battery_terms = [c for c in top_complaints if "battery" in c.lower()]
        if battery_terms:
            alerts.append(
                "Battery-related complaints are prominent. Competitive products may be "
                "perceived as more reliable on battery life."
            )

    # 3) Pricing vs sentiment
    if our_price is not None and avg_price is not None:
        if our_price > avg_price and sentiment_score < 70:
            alerts.append(
                "Price is above the market average while sentiment is not strongly positive. "
                "This is a weak value-for-money position — consider tightening pricing or "
                "improving perceived value."
            )
        elif our_price < avg_price and sentiment_score >= 70:
            alerts.append(
                "You are priced below market while enjoying strong sentiment. You could test "
                "small price increases or premium bundles without severely impacting demand."
            )

    # 4) Price competitiveness score alone
    if price_score < 45:
        alerts.append(
            "Overall price competitiveness is weak. Competitors may be winning on price in key "
            "channels; revisit discounting, bundles, or positioning."
        )
    elif price_score > 80:
        alerts.append(
            "You are highly competitive on price. Consider shifting some focus from discounts "
            "towards building brand and perceived value."
        )

    return {"market_alerts": alerts}

