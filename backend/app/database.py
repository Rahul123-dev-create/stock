from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Put the database file in your root 'data' folder
DATABASE_URL = "sqlite:///../data/stocks.db"

# Create the SQLite engine
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Setup a session factory for API requests
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that our data models will inherit from
Base = declarative_base()

# Helper dependency to handle database session openings/closings automatically
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()