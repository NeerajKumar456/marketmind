## MarketMind AI – Seller Competitive Intelligence Assistant

MarketMind AI is a hackathon-ready SaaS-style dashboard that helps ecommerce sellers turn raw customer reviews and competitor prices into an AI-powered business strategy.

The project includes:

- **Modern frontend**: React, Tailwind CSS, Framer Motion, Recharts
- **FastAPI backend**: sentiment + complaint analysis, price analytics, Gemini strategy endpoint
- **LLM integration**: Google Gemini (via `google-generativeai`)
- **Sample data**: CSV with example product reviews

---

### Project Structure

```text
marketmind-ai/
  backend/
    main.py
  frontend/
    package.json
    postcss.config.js
    tailwind.config.js
    src/
      index.js
      index.css
      App.js
  data/
    reviews_sample.csv
  requirements.txt
  README.md
```

---

### Backend – FastAPI

**Location**: `backend/main.py`

The backend provides three REST endpoints:

- **`POST /analyze-reviews`**
  - **Input**: JSON
    - `product_name` (string)
    - `reviews` (array of strings)
  - **Behavior**:
    - Performs sentiment analysis with TextBlob
    - Classifies each review as positive / neutral / negative
    - Computes average polarity
    - Detects top recurring complaints from negative reviews
  - **Output**: JSON
    - `product_name`
    - `sentiment_counts` (positive / neutral / negative)
    - `average_polarity`
    - `reviews` (per-review polarity and label)
    - `top_complaints` (array of phrases/keywords)

- **`POST /analyze-prices`**
  - **Input**: JSON
    - `competitor_prices` (array of numbers)
  - **Behavior**:
    - Calculates lowest, highest, and average competitor prices
    - Computes a **recommended selling price** slightly below the mid-market
  - **Output**: JSON
    - `lowest_price`
    - `highest_price`
    - `average_price`
    - `recommended_price`

- **`POST /generate-strategy`**
  - **Input**: JSON
    - `product_name` (string)
    - `sentiment_summary` (object, including sentiment counts and `average_polarity`)
    - `top_complaints` (array of strings)
    - `price_analysis` (object matching the `/analyze-prices` response)
  - **Behavior**:
    - Builds a structured business prompt combining:
      - sentiment distribution
      - recurring complaints
      - competitor price landscape + recommended price
    - Calls Gemini (if configured) to generate a multi-part business strategy
    - Falls back to a static strategy template if Gemini is not available
  - **Output**: JSON
    - `strategy_text` (string)
    - `used_gemini` (boolean)

There is also a simple health endpoint:

- **`GET /`** → `{ "message": "MarketMind AI backend is running" }`

#### Backend Error Handling

- Missing reviews or prices return clear `400` errors with messages:
  - `"No reviews provided."`
  - `"All reviews are empty."`
  - `"No competitor prices provided."`
- Gemini errors are swallowed gracefully and the endpoint falls back to a human-readable template.

---

### Frontend – React + Tailwind + Framer Motion + Recharts

**Location**: `frontend/`

The UI is a **dark, gradient SaaS dashboard** with glassmorphism cards and subtle motion.

Key sections (all in `App.js`):

- **Product Overview**
  - Product name field
  - Live average sentiment snapshot

- **Review Analysis**
  - Text area for raw reviews (one per line or pasted block)
  - **Button**: “Run Review Analysis”
  - **Pie Chart** (Recharts):
    - Sentiment distribution (positive / neutral / negative)
  - **Top Complaints chips**:
    - Visual glass chips highlighting recurring negative themes

- **Competitor Price Comparison**
  - Text area for competitor prices (comma or line separated)
  - **Button**: “Run Price Analysis”
  - **Bar Chart** (Recharts):
    - Lowest / Average / Highest / Recommended price
  - Key stats (glass chips) for quick readout

- **AI Strategy Generator**
  - **Button**: “Generate Strategy”
  - Scrollable strategy panel:
    - Uses Gemini when `GEMINI_API_KEY` is configured
    - Shows a fallback template when Gemini is unavailable

- **Demo Flow Helper**
  - Small side card explaining exactly how to run the hackathon demo live.

The layout uses:

- Gradient background and radial glows
- Glassmorphism cards (`glass-panel`, `glass-chip`)
- Framer Motion entrance animations for sections and header
- Compact typography that feels like a production SaaS dashboard

The frontend calls the backend at:

- `http://127.0.0.1:8000/analyze-reviews`
- `http://127.0.0.1:8000/analyze-prices`
- `http://127.0.0.1:8000/generate-strategy`

---

### Sample CSV Dataset

**Location**: `data/reviews_sample.csv`

Contains example reviews for **Wireless Earbuds** with a mix of:

- Positive feedback (sound quality, comfort)
- Negative feedback (battery life, microphone, charging, connectivity)

You can paste these reviews directly into the Review Analysis textarea to drive the demo.

---

### Installing & Running the Backend

#### 1. Create and activate a virtual environment (recommended)

```bash
cd marketmind-ai
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
```

#### 2. Install backend dependencies

```bash
pip install -r requirements.txt
```

#### 3. Run the FastAPI server

```bash
cd backend
uvicorn main:app --reload
```

The backend will start at `http://127.0.0.1:8000`.

- API docs: `http://127.0.0.1:8000/docs`
- Health check: `GET /`

---

### Installing & Running the Frontend

#### 1. Install Node dependencies

```bash
cd marketmind-ai/frontend
npm install
```

#### 2. Start the React dev server

```bash
npm start
```

This will start the frontend at `http://localhost:3000` and automatically open it in your browser.

Ensure the backend (`uvicorn`) is also running so that API calls succeed.

---

### Gemini API Integration

The Gemini integration lives in the backend and is used by the `/generate-strategy` endpoint.

**Core usage pattern (simplified example):**

```python
import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-pro")

prompt = "Analyze these customer complaints and competitor prices and generate a business strategy for an ecommerce seller."
response = model.generate_content(prompt)

print(response.text)
```

In `backend/main.py`, the helper `call_gemini` follows this pattern:

- Reads `GEMINI_API_KEY` from the environment
- Configures the Gemini client
- Calls `GenerativeModel("gemini-pro").generate_content(prompt)`
- Returns the text, or `None` if anything fails

The `/generate-strategy` endpoint:

- Builds a **rich prompt** from:
  - sentiment counts and average polarity
  - list of top complaints
  - price analytics (lowest, highest, average, recommended)
- Passes the prompt to Gemini and returns the text to the frontend
- Falls back to a static human-readable template when Gemini is not configured

#### Where to Put the Gemini API Key

On Windows PowerShell, you can set the environment variable like this before running the backend:

```powershell
$env:GEMINI_API_KEY = "YOUR_REAL_KEY_HERE"
uvicorn main:app --reload
```

Alternatively, you can use a `.env` file and a loader (e.g. `python-dotenv`), but this project keeps it simple by using the standard environment variable pattern.

---

### Hackathon Demo Script (Suggested)

1. **Story intro (15–30 seconds)**  
   “MarketMind AI is a seller intelligence co-pilot. Sellers paste their real reviews and competitor prices, and in seconds they get sentiment analytics, top complaints, and a Gemini-powered go-to-market strategy.”

2. **Show the dashboard**
   - Highlight the gradient + glassmorphism layout, charts, and sections.

3. **Run Review Analysis**
   - Paste contents from `data/reviews_sample.csv` (the `review_text` column) into the review textarea.
   - Click **Run Review Analysis**.
   - Point to:
     - Sentiment pie chart
     - Top Complaints chips

4. **Run Price Analysis**
   - Enter a few competitor prices (e.g. `39.99, 42, 44.5, 40`).
   - Click **Run Price Analysis**.
   - Describe the bar chart and recommended price.

5. **Generate Strategy**
   - Click **Generate Strategy** to call Gemini.
   - Read out a couple of key bullet points (pricing, product, marketing).

6. **Close**
   - Emphasize that it’s a **plug-and-play intelligence layer** for any ecommerce catalog, powered by reviews and prices they already have.

---

### Summary

- **Backend**: FastAPI with sentiment, complaint extraction, and price analytics, plus Gemini-powered strategy generation.
- **Frontend**: Modern SaaS-style React dashboard with Tailwind, Framer Motion, and Recharts.
- **Data**: Example CSV for wireless earbuds reviews.
- **LLM**: Google Gemini API via `google-generativeai`, keyed by `GEMINI_API_KEY`.

You can extend this project by wiring it to live marketplace APIs, adding authentication, or storing historical analyses in a database for longitudinal insights.

