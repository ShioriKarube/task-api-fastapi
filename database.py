from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
)

async_session = async_sessionmaker(
    engine,
    expire_on_commit=False
)

async def get_db():
    """Yield an async database session for dependency injection."""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
