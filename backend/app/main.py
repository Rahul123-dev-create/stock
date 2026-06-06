from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict

from .database import get_db, engine, Base
from .models import StockData

# Initialize FastAPI application with clear title metadata for automatic Swagger Docs
app = FastAPI(
    title="Stock Data Intelligence API",
    description="Backend API platform serving clean financial metrics and customized stock indicators.",
    version="1.0.0"
)

# CRITICAL FOR FRONTEND: Enable Cross-Origin Resource Sharing (CORS)
# This allows your frontend HTML page to fetch data from your backend API securely.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all development origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows GET, POST, etc.
    allow_headers=["*"],
)

# 1. Endpoint: GET /companies
# Returns a list of all unique available stock tickers in the database
@app.get("/companies", response_model=List[str], summary="Get all available companies")
def get_companies(db: Session = Depends(get_db)):
    companies = db.query(StockData.symbol).distinct().all()
    # Flatten list of tuples: [("INFY",), ("TCS.NS",)] -> ["INFY", "TCS.NS"]
    return [company[0] for company in companies]


# 2. Endpoint: GET /data/{symbol}
# Returns the last 30 days of historical data for a specific stock ticker
@app.get("/data/{symbol}", summary="Get last 30 days of historical stock data")
def get_stock_data(symbol: str, db: Session = Depends(get_db)):
    # Query records matching symbol, ordered by date descending to get latest records
    records = db.query(StockData).filter(
        StockData.symbol == symbol.upper()
    ).order_by(StockData.date.desc()).limit(30).all()
    
    if not records:
        raise HTTPException(status_code=404, detail=f"No stock data found for ticker: {symbol}")
    
    # Return records in chronological order (oldest to newest) for proper graph plotting
    return records[::-1]


# 3. Endpoint: GET /summary/{symbol}
# Returns 52-week high, 52-week low, and cumulative average close price
@app.get("/summary/{symbol}", summary="Get 52-week key metrics summary")
def get_stock_summary(symbol: str, db: Session = Depends(get_db)):
    symbol_upper = symbol.upper()
    
    # Fetch the most recent row to get the trailing 52-week metrics
    latest_record = db.query(StockData).filter(
        StockData.symbol == symbol_upper
    ).order_by(StockData.date.desc()).first()
    
    if not latest_record:
        raise HTTPException(status_code=404, detail=f"No summary found for ticker: {symbol}")
        
    # Calculate the average closing price across all historical data
    avg_close = db.query(func.avg(StockData.close)).filter(StockData.symbol == symbol_upper).scalar()
    
    return {
        "symbol": latest_record.symbol,
        "latest_close": latest_record.close,
        "high_52w": latest_record.high_52w,
        "low_52w": latest_record.low_52w,
        "average_close": round(avg_close, 2),
        "volatility_score": round(latest_record.volatility_score, 4)  # Custom metric showoff
    }


# 4. BONUS Endpoint: GET /compare
# Compares the trailing 30-day performance of two distinct stock tickers
@app.get("/compare", summary="Compare performance metrics between two stocks")
def compare_stocks(symbol1: str, symbol2: str, db: Session = Depends(get_db)):
    def get_historical_closes(sym: str):
        data = db.query(StockData.date, StockData.close).filter(
            StockData.symbol == sym.upper()
        ).order_by(StockData.date.desc()).limit(30).all()
        return {date: close for date, close in data}
        
    history1 = get_historical_closes(symbol1)
    history2 = get_historical_closes(symbol2)
    
    if not history1 or not history2:
        raise HTTPException(status_code=404, detail="One or both symbols could not be found for comparison.")
        
    return {
        symbol1.upper(): history1,
        symbol2.upper(): history2
    }