from market_simulator import simulate_review_variation, simulate_price_variation
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import statistics

from market_simulator import simulate_review_variation, simulate_price_variation

from services.analytics import (
    analyze_review_texts,
    extract_complaint_stats,
)

from data_loader import load_product_reviews, load_competitor_prices
from sentiment_engine import analyze_reviews as analyze_reviews_batch
from complaint_detector import detect_complaints
from price_analyzer import analyze_competitor_prices
from signal_correlation_engine import correlate_signals
from strategy_engine import generate_business_strategy


app = FastAPI(title="MarketMind AI Backend", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------
# Models
# ---------------------------

class ReviewAnalysisRequest(BaseModel):
    product_name: str
    reviews: List[str]


class ReviewSentiment(BaseModel):
    review: str
    polarity: float
    label: str


class ReviewAnalysisResponse(BaseModel):
    product_name: str
    sentiment_counts: Dict[str, int]
    average_polarity: float
    reviews: List[ReviewSentiment]
    top_complaints: List[str]
    complaint_frequencies: Dict[str, int] = {}
    trending_complaints: List[str] = []


class PriceAnalysisRequest(BaseModel):
    competitor_prices: List[float]


class PriceAnalysisResponse(BaseModel):
    lowest_price: float
    highest_price: float
    average_price: float
    recommended_price: float


class StrategyRequest(BaseModel):
    product_name: str
    sentiment_summary: Dict[str, Any]
    top_complaints: List[str]
    price_analysis: PriceAnalysisResponse


class StrategyResponse(BaseModel):
    strategy_text: str
    used_gemini: bool


class MarketAnalysisResponse(BaseModel):
    sentiment_summary: Dict[str, Any]
    top_complaints: List[str]
    competitor_price_comparison: Dict[str, Any]
    product_health_score: float
    market_alerts: List[str]
    strategy_recommendations: str
    used_gemini: bool = False


# ---------------------------
# Review Analysis Endpoint
# ---------------------------

@app.post("/analyze-reviews", response_model=ReviewAnalysisResponse)
def analyze_reviews(payload: ReviewAnalysisRequest):

    raw_reviews = payload.reviews or []
    polarities, labels, counts = analyze_review_texts(raw_reviews)

    sentiments: List[ReviewSentiment] = []

    for text, label, polarity in zip(raw_reviews, labels, polarities):
        sentiments.append(
            ReviewSentiment(
                review=text,
                polarity=polarity,
                label=label
            )
        )

    if not sentiments:
        return ReviewAnalysisResponse(
            product_name=payload.product_name or "Product",
            sentiment_counts=counts,
            average_polarity=0.0,
            reviews=[],
            top_complaints=[],
        )

    avg_polarity = statistics.mean(polarities)

    negative_reviews = [s.review for s in sentiments if s.label == "negative"]

    complaint_frequencies, trending = extract_complaint_stats(negative_reviews)

    return ReviewAnalysisResponse(
        product_name=payload.product_name,
        sentiment_counts=counts,
        average_polarity=avg_polarity,
        reviews=sentiments,
        top_complaints=trending[:5],
        complaint_frequencies=complaint_frequencies,
        trending_complaints=trending,
    )


# ---------------------------
# Price Analysis Endpoint
# ---------------------------

@app.post("/analyze-prices", response_model=PriceAnalysisResponse)
def analyze_prices(payload: PriceAnalysisRequest):

    raw = payload.competitor_prices or []

    prices = [float(p) for p in raw if isinstance(p, (int, float))]

    if not prices:
        return PriceAnalysisResponse(
            lowest_price=0,
            highest_price=0,
            average_price=0,
            recommended_price=0,
        )

    lowest = min(prices)
    highest = max(prices)
    avg = statistics.mean(prices)

    spread = highest - lowest

    recommended = round(avg - 0.1 * spread, 2)

    return PriceAnalysisResponse(
        lowest_price=round(lowest, 2),
        highest_price=round(highest, 2),
        average_price=round(avg, 2),
        recommended_price=recommended,
    )


# ---------------------------
# Market Intelligence Endpoint
# ---------------------------

@app.get("/market-analysis", response_model=MarketAnalysisResponse)
def market_analysis():

    review_rows = load_product_reviews()

    if not review_rows:
        raise HTTPException(
            status_code=400,
            detail="Add product_reviews.csv to backend folder"
        )

    review_texts = [
        row.get("review_text") or ""
        for row in review_rows
        if (row.get("review_text") or "").strip()
    ]

    # Sentiment analysis
    sentiment_summary = analyze_reviews_batch(review_texts)

    # Simulate market sentiment change
    sentiment_summary = simulate_review_variation(sentiment_summary)

    negative_reviews = [
        r["review"]
        for r in sentiment_summary["reviews"]
        if r["label"] == "negative"
    ]

    complaints = detect_complaints(negative_reviews)

    competitor_rows = load_competitor_prices()

    if not competitor_rows:
        raise HTTPException(
            status_code=400,
            detail="Add competitor_prices.csv to backend folder"
        )

    # Price analysis
    price_summary = analyze_competitor_prices(competitor_rows)

    # Simulate price market change
    price_summary = simulate_price_variation(price_summary)

    sentiment_score = float(sentiment_summary.get("sentiment_score", 0))
    complaint_score = float(complaints.get("complaint_score", 100))
    price_score = float(price_summary.get("price_score", 50))

    health_score = 0.4 * sentiment_score + 0.3 * price_score + 0.3 * complaint_score

    correlation = correlate_signals(
        sentiment_summary=sentiment_summary,
        complaints=complaints,
        price_summary=price_summary
    )

    market_alerts = correlation.get("market_alerts", [])

    our_product = price_summary.get("our_product") or {}
    product_name = str(our_product.get("platform") or "OurProduct")

    strategy_obj, used_gemini = generate_business_strategy(
        product_name=product_name,
        sentiment_summary=sentiment_summary,
        complaints=complaints,
        price_summary=price_summary,
        health_score=health_score,
        market_alerts=market_alerts,
    )

    strategy_text = (
        "Pricing Strategy:\n"
        f"{strategy_obj.get('pricing_strategy','')}\n\n"
        "Product Improvements:\n"
        f"{strategy_obj.get('product_improvements','')}\n\n"
        "Marketing Strategy:\n"
        f"{strategy_obj.get('marketing_strategy','')}\n\n"
        "Risk Alerts:\n"
        f"{strategy_obj.get('risk_alerts','')}"
    )

    return MarketAnalysisResponse(
        sentiment_summary=sentiment_summary,
        top_complaints=complaints.get("top_complaints", []),
        competitor_price_comparison=price_summary,
        product_health_score=round(health_score, 2),
        market_alerts=market_alerts,
        strategy_recommendations=strategy_text,
        used_gemini=used_gemini,
    )


@app.get("/")
def root():
    return {"message": "MarketMind AI backend running"}