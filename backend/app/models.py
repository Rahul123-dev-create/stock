from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from .database import Base

class StockData(Base):
    __tablename__ = "stock_data"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True, nullable=False)
    date = Column(String, index=True, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    
    # Calculated metrics
    daily_return = Column(Float, nullable=False)
    ma_7 = Column(Float, nullable=False)
    high_52w = Column(Float, nullable=False)
    low_52w = Column(Float, nullable=False)
    volatility_score = Column(Float, nullable=False)

    # Ensure we don't accidentally insert duplicate rows for the same stock on the same day
    __table_args__ = (UniqueConstraint('symbol', 'date', name='_symbol_date_uc'),)