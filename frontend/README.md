# Stock Data Intelligence Dashboard

A mini financial data platform built with a Python backend and an interactive frontend dashboard. The platform collects historical market records, cleans incoming data, computes rolling analytics, and visualizes trends.

## Tech Stack Preferred
* **Backend Framework:** FastAPI (With built-in interactive Swagger UI docs)
* **Database Layer:** SQLite relational storage engine orchestrated via SQLAlchemy ORM
* **Data Ingestion Engine:** Pandas & Yahoo Finance (`yfinance`) API wrapper
* **Frontend UI Layout:** Vanilla HTML5, CSS3 Theme Variables, and Chart.js Graphing Core

---

## Feature Highlights & Analytical Edge
* **Daily Return Calculation:** Dynamically tracks daily percentage change using standard market logic.
* **7-Day Simple Moving Average:** Computes real-time rolling average metrics to smooth out short-term price variations.
* **52-Week High & Low Boundaries:** Calculates boundaries over a rolling 252-trading-day window.
* **Creativity Feature (Volatility Risk Metric):** Captures standard deviation spikes across 14-day trailing return horizons to visually map the risk profiles of individual tickers.

---

## Local Development Setup & Execution Steps

Follow these steps to spin up the full software system locally:

### 1. Initialize Python Environment & Packages
Navigate into your backend folder, activate your isolated development virtual workspace, and pull your project dependencies:
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt