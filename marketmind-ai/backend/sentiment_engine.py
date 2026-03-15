from __future__ import annotations

from typing import Any, Dict, List

from textblob import TextBlob


def _classify_polarity(p: float) -> str:
    if p > 0.1:
        return "positive"
    if p < -0.1:
        return "negative"
    return "neutral"


def analyze_reviews(reviews: List[str]) -> Dict[str, Any]:
    """
    Analyze a batch of review texts using TextBlob.

    Returns a dictionary containing:
      - total_reviews
      - sentiment_counts
      - positive_percentage / neutral_percentage / negative_percentage
      - average_polarity
      - sentiment_score (0-100, derived from average polarity)
      - reviews: list of {review, polarity, label}
    """
    sentiments: List[Dict[str, Any]] = []
    counts = {"positive": 0, "neutral": 0, "negative": 0}
    polarities: List[float] = []

    for text in reviews or []:
        if not (text and str(text).strip()):
            continue
        blob = TextBlob(str(text))
        polarity = float(blob.sentiment.polarity)
        label = _classify_polarity(polarity)
        sentiments.append(
            {
                "review": text,
                "polarity": polarity,
                "label": label,
            }
        )
        polarities.append(polarity)
        counts[label] += 1

    total = sum(counts.values())
    if total == 0:
        return {
            "total_reviews": 0,
            "sentiment_counts": counts,
            "positive_percentage": 0.0,
            "neutral_percentage": 0.0,
            "negative_percentage": 0.0,
            "average_polarity": 0.0,
            "sentiment_score": 50.0,
            "reviews": [],
        }

    positive_pct = (counts["positive"] / total) * 100.0
    neutral_pct = (counts["neutral"] / total) * 100.0
    negative_pct = (counts["negative"] / total) * 100.0
    avg_polarity = sum(polarities) / len(polarities) if polarities else 0.0

    # Map average polarity in [-1, 1] to a 0-100 score.
    sentiment_score = ((avg_polarity + 1.0) / 2.0) * 100.0

    return {
        "total_reviews": total,
        "sentiment_counts": counts,
        "positive_percentage": round(positive_pct, 2),
        "neutral_percentage": round(neutral_pct, 2),
        "negative_percentage": round(negative_pct, 2),
        "average_polarity": round(avg_polarity, 4),
        "sentiment_score": round(sentiment_score, 2),
        "reviews": sentiments,
    }

