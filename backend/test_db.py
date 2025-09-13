import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
print(f"Testing connection to: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("✅ Connected successfully!")
        print(f"PostgreSQL version: {result.scalar()}")
        
        # Test if we can create the table
        from sqlalchemy.ext.declarative import declarative_base
        Base = declarative_base()
        Base.metadata.create_all(engine)
        print("✅ Tables created successfully!")
        
except Exception as e:
    print(f"❌ Connection failed: {e}")