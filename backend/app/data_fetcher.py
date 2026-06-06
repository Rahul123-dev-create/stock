import yfinance as yf
import pandas as pd

def fetch_and_clean_stock_data(ticker: str) -> pd.DataFrame:
    """
    Fetches 2 years of historical stock data from Yahoo Finance,
    cleans missing values, and calculates required financial metrics.
    """
    print(f"Fetching data for {ticker}...")
    
    # 1. Fetch data (2 years ensures we have enough data to compute 52-week metrics)
    # yfinance returns a MultiIndex DataFrame; we download and clean it up
    data = yf.download(ticker, period="2y")
    
    if data.empty:
        print(f"No data found for ticker: {ticker}")
        return pd.DataFrame()
    
    # Flatten multi-index columns if they exist
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
        
    data = data.reset_index()
    
    # 2. Standardize Column Names to Uppercase
    data.columns = [str(col).upper() for col in data.columns]
    
    # Ensure DATE column is properly formatted [cite: 43]
    data['DATE'] = pd.to_datetime(data['DATE']).dt.strftime('%Y-%m-%d')
    
    # 3. Handle Missing Values [cite: 42]
    data = data.ffill().bfill()
    
    # 4. Calculate Required Metrics
    # Daily Return = (CLOSE - OPEN) / OPEN [cite: 46]
    data['DAILY_RETURN'] = (data['CLOSE'] - data['OPEN']) / data['OPEN']
    
    # 7-day Moving Average [cite: 47]
    data['MA_7'] = data['CLOSE'].rolling(window=7).mean()
    
    # 52-week High / Low (approx. 252 trading days in a year) [cite: 49]
    data['HIGH_52W'] = data['CLOSE'].rolling(window=252).max()
    data['LOW_52W'] = data['CLOSE'].rolling(window=252).min()
    
    # 5. Creativity Feature: 14-day Rolling Volatility Score [cite: 51, 53]
    # Captures standard deviation of returns to highlight stock riskiness
    data['VOLATILITY_SCORE'] = data['DAILY_RETURN'].rolling(window=14).std()
    
    # Drop rows where rolling metrics are NaN (first few rows of the 2-year window)
    data = data.dropna()
    
    # Insert the stock symbol column for database referencing
    data.insert(0, 'SYMBOL', ticker)
    
    return data

if __name__ == "__main__":
    # Fixed tickers with Yahoo Finance NSE suffix (.NS)
    test_tickers = ["INFY", "TCS.NS", "RELIANCE.NS"]
    for ticker in test_tickers:
        df = fetch_and_clean_stock_data(ticker)
        
        # Safety check: only try to print if the dataframe is not empty
        if not df.empty:
            print(f"\n--- {ticker} Cleaned Data Sample (Latest 3 rows) ---")
            print(df[['DATE', 'SYMBOL', 'CLOSE', 'DAILY_RETURN', 'MA_7', 'VOLATILITY_SCORE']].tail(3))
        else:
            print(f"Skipping printing for {ticker} due to missing data.\n")