from __future__ import annotations

from pathlib import Path
from typing import Dict, List
import csv


BASE_DIR = Path(__file__).resolve().parent

# Default locations for datasets. Adjust if you want different paths.
PRODUCT_REVIEWS_CSV = BASE_DIR / "product_reviews.csv"
COMPETITOR_PRICES_CSV = BASE_DIR / "competitor_prices.csv"


def _read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []

    rows: List[Dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Normalize keys to lowercase to avoid casing issues
            normalized = {
                str(k).strip().lower(): (v.strip() if isinstance(v, str) else v)
                for k, v in row.items()
            }
            rows.append(normalized)
    return rows


def load_product_reviews() -> List[Dict[str, str]]:
    """
    Load product reviews from CSV.

    Expected columns (case-insensitive):
      - review_text
      - rating
      - date
    """
    return _read_csv(PRODUCT_REVIEWS_CSV)


def load_competitor_prices() -> List[Dict[str, str]]:
    """
    Load competitor prices from CSV.

    Expected columns (case-insensitive):
      - platform
      - price
      - rating
    """
    return _read_csv(COMPETITOR_PRICES_CSV)

