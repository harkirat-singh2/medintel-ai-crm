import sys
import asyncio

# Configure event loop policy for Windows Selector compatibility
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def create_db():
    # Connect to the default 'postgres' database
    engine = create_async_engine(
        "postgresql+psycopg://postgres:password@localhost:5432/postgres",
        isolation_level="AUTOCOMMIT"
    )
    
    async with engine.connect() as conn:
        try:
            await conn.execute(text("CREATE DATABASE medintel_ai_crm"))
            print("Successfully created database 'medintel_ai_crm'!")
        except Exception as e:
            if "already exists" in str(e):
                print("Database 'medintel_ai_crm' already exists.")
            else:
                print(f"Error creating database: {e}")
                
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(create_db())
