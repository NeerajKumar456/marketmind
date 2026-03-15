from collections import Counter
from typing import List, Dict, Tuple
import re

from textblob import TextBlob

STOPWORDS = {
    "the",
    "and",
    "for",
    "that",
    "this",
    "with",
    "have",
    "had",
    "was",
    "were",
    "but",
    "are",
    "you",
    "your",
    "they",
    "them",
    "not",
    "just",
    "too",
    "very",
    "really",
    "from",
    "about",
    "after",
    "before",
    "been",
    "when",
    "while",
    "their",
    "its",
    "it's",
    "because",
    "also",
    "more",
    "less",
    "than",
    "can",
    "could",
    "would",
    "should",
}


def classify_polarity(p: float) -> str:
    if p > 0.1:
        return "positive"
    if p < -0.1:
        return "negative"
    return "neutral"


def analyze_review_texts(texts: List[str]) -> Tuple[List[float], List[str], Dict[str, int]]:
    """Return list of polarities, list of labels, and sentiment counts."""
    polarities: List[float] = []
    labels: List[str] = []
    counts = {"positive": 0, "neutral": 0, "negative": 0}

    for text in texts or []:
        if not (text and str(text).strip()):
            continue
        blob = TextBlob(str(text))
        polarity = float(blob.sentiment.polarity)
        label = classify_polarity(polarity)
        polarities.append(polarity)
        labels.append(label)
        counts[label] += 1

    return polarities, labels, counts


def extract_complaint_stats(reviews: List[str], limit: int = 8) -> Tuple[Dict[str, int], List[str]]:
    """Return complaint frequency map and a list of trending complaints."""
    negative_text = " ".join(r for r in reviews if r and r.strip())
    if not negative_text:
        return {}, []

    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", negative_text.lower())
    tokens = [t for t in cleaned.split() if t and t not in STOPWORDS]
    if not tokens:
        return {}, []

    unigrams = Counter(tokens)
    bigrams = Counter(zip(tokens, tokens[1:]))

    frequencies: Dict[str, int] = {}
    for word, count in unigrams.items():
        frequencies[word] = frequencies.get(word, 0) + count
    for (w1, w2), count in bigrams.items():
        phrase = f"{w1} {w2}"
        frequencies[phrase] = frequencies.get(phrase, 0) + count

    sorted_items = sorted(frequencies.items(), key=lambda kv: kv[1], reverse=True)
    trending = [w for w, _ in sorted_items[:limit]]

    return frequencies, trending

