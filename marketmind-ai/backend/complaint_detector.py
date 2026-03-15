from __future__ import annotations

from typing import Any, Dict, List

from services.analytics import extract_complaint_stats


def detect_complaints(negative_reviews: List[str], max_items: int = 5) -> Dict[str, Any]:
    """
    Extract the most frequent complaint phrases from negative reviews and
    compute a simple complaint severity score (0-100, higher is better).
    """
    complaint_frequencies, trending = extract_complaint_stats(negative_reviews, limit=max_items * 2)
    top_complaints = trending[:max_items]

    if not negative_reviews or not complaint_frequencies:
        return {
            "top_complaints": [],
            "complaint_frequencies": {},
            "trending_complaints": [],
            "complaint_score": 100.0,
        }

    total_mentions = float(sum(complaint_frequencies.values()))
    # Heuristic: the more complaint mentions per negative review, the worse.
    severity_ratio = total_mentions / max(len(negative_reviews) * 10.0, 1.0)
    severity_ratio = max(0.0, min(1.0, severity_ratio))
    complaint_score = (1.0 - severity_ratio) * 100.0

    return {
        "top_complaints": top_complaints,
        "complaint_frequencies": complaint_frequencies,
        "trending_complaints": trending,
        "complaint_score": round(complaint_score, 2),
    }

