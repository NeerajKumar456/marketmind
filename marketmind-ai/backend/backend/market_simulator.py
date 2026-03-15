import random

def simulate_review_variation(sentiment_summary):
    # randomly shift sentiment score slightly
    shift = random.uniform(-5, 5)
    sentiment_summary["sentiment_score"] = max(
        0, min(100, sentiment_summary["sentiment_score"] + shift)
    )
    return sentiment_summary


def simulate_price_variation(price_summary):
    competitors = price_summary.get("competitors", [])

    for c in competitors:
        change = random.randint(-50, 50)
        c["price"] = max(50, c["price"] + change)

    return price_summary