import random

def simulate_review_variation(sentiment_summary):

    reviews = sentiment_summary.get("reviews", [])

    # randomly flip some review labels
    for review in reviews:
        if random.random() < 0.15:   # 15% chance
            review["label"] = "negative"

    sentiment_score = sentiment_summary.get("sentiment_score", 50)

    change = random.uniform(-8, 8)

    new_score = max(0, min(100, sentiment_score + change))

    sentiment_summary["sentiment_score"] = round(new_score, 2)

    return sentiment_summary


def simulate_price_variation(price_summary):

    competitors = price_summary.get("competitors", [])

    for comp in competitors:

        price = comp.get("price", 0)

        change = random.randint(-100, 100)

        new_price = max(100, price + change)

        comp["price"] = round(new_price, 2)

    # recompute average price
    if competitors:
        prices = [c["price"] for c in competitors]
        price_summary["average_competitor_price"] = sum(prices) / len(prices)

    return price_summary