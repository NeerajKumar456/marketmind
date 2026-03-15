from __future__ import annotations

from typing import Any, Dict, Tuple
import os
import json

from dotenv import load_dotenv

try:
    import google.generativeai as genai
except ImportError:  # optional dependency
    genai = None


# Load environment variables from .env (if present)
load_dotenv()


def _build_market_analysis_prompt(
    product_name: str,
    sentiment_summary: Dict[str, Any],
    complaints: Dict[str, Any],
    price_summary: Dict[str, Any],
    health_score: float,
    market_alerts: list[str],
) -> str:
    sentiment_counts = sentiment_summary.get("sentiment_counts", {})
    top_complaints = complaints.get("top_complaints") or ["(no major complaints detected)"]
    price_score = price_summary.get("price_score")
    avg_price = price_summary.get("average_competitor_price")
    min_price = price_summary.get("min_competitor_price")
    max_price = price_summary.get("max_competitor_price")
    our_product = price_summary.get("our_product") or {}

    lines = [
        "You are an ecommerce business strategist helping an online seller.",
        f"Product name: {product_name}",
        "",
        "Sentiment summary from customer reviews:",
        f"- Total reviews: {sentiment_summary.get('total_reviews', 0)}",
        f"- Positive: {sentiment_counts.get('positive', 0)} "
        f"({sentiment_summary.get('positive_percentage', 0)}%)",
        f"- Neutral: {sentiment_counts.get('neutral', 0)} "
        f"({sentiment_summary.get('neutral_percentage', 0)}%)",
        f"- Negative: {sentiment_counts.get('negative', 0)} "
        f"({sentiment_summary.get('negative_percentage', 0)}%)",
        f"- Average sentiment polarity: {sentiment_summary.get('average_polarity', 0.0)}",
        f"- Sentiment score (0-100): {sentiment_summary.get('sentiment_score', 0.0)}",
        "",
        "Top recurring complaints from customers:",
    ]
    lines.extend(f"- {c}" for c in top_complaints)

    lines.extend(
        [
            "",
            "Competitor price summary (same currency):",
            f"- Our product price: {our_product.get('price')}",
            f"- Average competitor price: {avg_price}",
            f"- Lowest competitor price: {min_price}",
            f"- Highest competitor price: {max_price}",
            f"- Price competitiveness score (0-100): {price_score}",
            "",
            f"Overall product health score (0-100): {round(health_score, 2)}",
            "",
            "Detected market alerts and correlations:",
        ]
    )
    if market_alerts:
        lines.extend(f"- {a}" for a in market_alerts)
    else:
        lines.append("- No major risk alerts; continue monitoring trends.")

    lines.extend(
        [
            "",
            "Task:",
            "Using this data, generate a concise, actionable business strategy for this ecommerce seller.",
            "Provide:",
            "1) Pricing strategy recommendations (specific ranges or percentages where helpful)",
            "2) Product improvement ideas (especially around the most common complaints)",
            "3) Marketing and positioning strategy (channels, messages, differentiation)",
            "4) Operational or customer-experience improvements (support, logistics, reviews flywheel)",
            "",
            "Make the strategy specific, prioritized, and written in clear bullet points suitable for a leadership deck.",
        ]
    )

    return "\n".join(lines)


def _call_gemini(prompt: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or genai is None:
        return None

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text
    except Exception:
        # Swallow Gemini errors and fall back to rule-based strategy.
        return None


def _fallback_strategy(
    sentiment_summary: Dict[str, Any],
    complaints: Dict[str, Any],
    price_summary: Dict[str, Any],
    market_alerts: list[str],
) -> Dict[str, str]:
    """
    Simple rule-based strategy generator used when Gemini is not available.
    This uses concrete thresholds so output changes with the analysis input.
    """
    negative_pct = float(sentiment_summary.get("negative_percentage", 0.0) or 0.0)
    positive_pct = float(sentiment_summary.get("positive_percentage", 0.0) or 0.0)
    sentiment_score = float(sentiment_summary.get("sentiment_score", 0.0) or 0.0)

    top_complaints = complaints.get("top_complaints") or []

    our_product = price_summary.get("our_product") or {}
    our_price = our_product.get("price")
    avg_price = price_summary.get("average_competitor_price")

    pricing_points = []
    if our_price is not None and avg_price is not None:
        if our_price > avg_price:
            pricing_points.append(
                "Your price is above the market average; test a 5–10% price reduction or "
                "limited-time promotions to close the gap."
            )
        elif our_price < avg_price and sentiment_score >= 70:
            pricing_points.append(
                "You are priced below the market while sentiment is strong; you can experiment "
                "with small price increases or premium bundles."
            )
        else:
            pricing_points.append(
                "Keep your list price close to the market average while using targeted discounts "
                "around key shopping periods."
            )
    else:
        pricing_points.append(
            "Benchmark your current price explicitly against key competitors to understand "
            "whether you are positioned as value, parity, or premium."
        )

    product_points = []
    if negative_pct > 30.0 or sentiment_score < 60.0:
        product_points.append(
            "Overall sentiment is weak; prioritize fixing core quality and reliability issues "
            "before adding new features."
        )
    if top_complaints:
        complaints_preview = ", ".join(top_complaints[:3])
        product_points.append(
            f"Address the most common complaint themes: {complaints_preview}. Ship focused fixes "
            "and communicate them clearly to existing customers."
        )
    if not product_points:
        product_points.append(
            "Maintain current product direction while running small experiments on features that "
            "can differentiate you from similarly priced competitors."
        )

    marketing_points = []
    if positive_pct >= 60.0 and sentiment_score >= 70.0:
        marketing_points.append(
            "Leverage strong sentiment with social proof: showcase review snippets, ratings, and "
            "before/after stories across ads and product pages."
        )
    else:
        marketing_points.append(
            "Focus marketing on concrete value messages (price fairness, reliability, support) "
            "instead of generic feature lists."
        )
    if top_complaints:
        marketing_points.append(
            "Address known objections proactively in your messaging (e.g., explain improvements "
            "or set accurate expectations where complaints cluster)."
        )

    risk_points = []
    if market_alerts:
        risk_points.extend(market_alerts)
    if negative_pct > 35.0:
        risk_points.append(
            "High share of negative reviews indicates elevated churn risk; implement faster "
            "issue resolution and close-the-loop programs."
        )
    if our_price is not None and avg_price is not None and our_price > avg_price:
        risk_points.append(
            "Being consistently more expensive than the market without a clear perceived "
            "benefit may drive customers to cheaper alternatives."
        )
    if not risk_points:
        risk_points.append(
            "No critical risks detected, but continue monitoring sentiment, pricing, and "
            "complaint trends monthly."
        )

    return {
        "pricing_strategy": " ".join(pricing_points),
        "product_improvements": " ".join(product_points),
        "marketing_strategy": " ".join(marketing_points),
        "risk_alerts": " ".join(risk_points),
    }


def generate_business_strategy(
    product_name: str,
    sentiment_summary: Dict[str, Any],
    complaints: Dict[str, Any],
    price_summary: Dict[str, Any],
    health_score: float,
    market_alerts: list[str],
) -> Tuple[Dict[str, str], bool]:
    """
    Generate a structured strategy object and a flag indicating whether Gemini was used.

    The returned strategy object has the shape:
      {
        "pricing_strategy": "...",
        "product_improvements": "...",
        "marketing_strategy": "...",
        "risk_alerts": "..."
      }
    """
    # First try Gemini with a JSON-structured response.
    prompt = _build_market_analysis_prompt(
        product_name=product_name,
        sentiment_summary=sentiment_summary,
        complaints=complaints,
        price_summary=price_summary,
        health_score=health_score,
        market_alerts=market_alerts,
    )

    # Instruct Gemini to respond in JSON for easier parsing.
    json_instruction = (
        "\n\nRespond ONLY with a valid JSON object using this exact shape (no extra text):\n"
        '{\n'
        '  "pricing_strategy": "string",\n'
        '  "product_improvements": "string",\n'
        '  "marketing_strategy": "string",\n'
        '  "risk_alerts": "string"\n'
        "}\n"
    )

    raw_response = _call_gemini(prompt + json_instruction)
    strategy_obj: Dict[str, str] | None = None
    used_gemini = False

    if raw_response:
        try:
            parsed = json.loads(raw_response)
            # Ensure all expected keys exist and are strings.
            strategy_obj = {
                "pricing_strategy": str(parsed.get("pricing_strategy", "")).strip(),
                "product_improvements": str(parsed.get("product_improvements", "")).strip(),
                "marketing_strategy": str(parsed.get("marketing_strategy", "")).strip(),
                "risk_alerts": str(parsed.get("risk_alerts", "")).strip(),
            }
            used_gemini = True
        except Exception:
            # Fall back to rule-based strategy if parsing fails.
            strategy_obj = None

    if strategy_obj is None:
        strategy_obj = _fallback_strategy(
            sentiment_summary=sentiment_summary,
            complaints=complaints,
            price_summary=price_summary,
            market_alerts=market_alerts,
        )
        used_gemini = False

    return strategy_obj, used_gemini

