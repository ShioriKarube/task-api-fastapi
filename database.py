from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from config import settings
from models import Base

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
)

async_session = async_sessionmaker(
    engine,
    expire_on_commit=False
)

async def init_db():
    """
    Create all database tables on application startup.

    Reads model definitions from Base.metadata and creates any tables
    that do not already exist in the database.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    """Yield an async database session for dependency injection."""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
