from .database import engine, Base, SessionLocal
from .models import StockData
from .data_fetcher import fetch_and_clean_stock_data
from sqlalchemy.dialects.sqlite import insert

def seed_database():
    # 1. Create the database tables based on our models
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    
    # 2. Define the tickers you want to feature on your dashboard
    tickers = ["INFY", "TCS.NS", "RELIANCE.NS", "HDFCBANK.NS", "WIT.NS"]
    
    db = SessionLocal()
    try:
        for symbol in tickers:
            df = fetch_and_clean_stock_data(symbol)
            if df.empty:
                continue
                
            print(f"Saving {len(df)} records for {symbol} to the database...")
            
            # 3. Loop through rows and insert them efficiently
            for _, row in df.iterrows():
                # Prepare a dictionary matching our StockData model columns
                insert_stmt = insert(StockData).values(
                    symbol=row['SYMBOL'],
                    date=row['DATE'],
                    open=float(row['OPEN']),
                    high=float(row['HIGH']),
                    low=float(row['LOW']),
                    close=float(row['CLOSE']),
                    volume=float(row['VOLUME']),
                    daily_return=float(row['DAILY_RETURN']),
                    ma_7=float(row['MA_7']),
                    high_52w=float(row['HIGH_52W']),
                    low_52w=float(row['LOW_52W']),
                    volatility_score=float(row['VOLATILITY_SCORE'])
                )
                
                # 'On Conflict Do Nothing' ensures we don't crash if we re-run this script later
                do_nothing_stmt = insert_stmt.on_conflict_do_nothing(
                    index_elements=['symbol', 'date']
                )
                db.execute(do_nothing_stmt)
                
        db.commit()
        print("\nDatabase seeded successfully!")
        
    except Exception as e:
        print(f"An error occurred during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()