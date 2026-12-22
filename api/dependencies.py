"""FastAPI dependencies for Grant Intelligence Agent.

Provides database sessions, LLM clients, and other shared resources.
"""

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from openai import AsyncOpenAI
import os


# ============================================================
# Database
# ============================================================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://grant_user:grant_pass@localhost:5432/grant_intel",
)

engine = create_async_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database session."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ============================================================
# LLM Client
# ============================================================

_llm_client: Optional[AsyncOpenAI] = None


def get_llm_client() -> AsyncOpenAI:
    """Get or create AsyncOpenAI client."""
    global _llm_client
    if _llm_client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set")
        _llm_client = AsyncOpenAI(api_key=api_key)
    return _llm_client


# ============================================================
# Cleanup
# ============================================================

async def close_db():
    """Close database engine."""
    await engine.dispose()


async def close_llm_client():
    """Close LLM client."""
    global _llm_client
    if _llm_client:
        await _llm_client.close()
        _llm_client = None