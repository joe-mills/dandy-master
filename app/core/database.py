"""Database connections for Neo4j and PostgreSQL."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from neo4j import AsyncGraphDatabase, AsyncDriver, AsyncSession
from sqlalchemy.ext.asyncio import AsyncSession as SQLAlchemyAsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings

settings = get_settings()

# PostgreSQL async engine
pg_engine = create_async_engine(
    settings.postgres_uri,
    echo=settings.debug,
    pool_pre_ping=True,
)

# PostgreSQL session factory
pg_session_factory = async_sessionmaker(
    pg_engine,
    class_=SQLAlchemyAsyncSession,
    expire_on_commit=False,
)

# Neo4j driver (singleton)
_neo4j_driver: AsyncDriver | None = None


async def get_neo4j_driver() -> AsyncDriver:
    """Get or create Neo4j async driver."""
    global _neo4j_driver
    if _neo4j_driver is None:
        _neo4j_driver = AsyncGraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
        )
    return _neo4j_driver


async def close_neo4j_driver() -> None:
    """Close Neo4j driver connection."""
    global _neo4j_driver
    if _neo4j_driver is not None:
        await _neo4j_driver.close()
        _neo4j_driver = None


@asynccontextmanager
async def get_neo4j_session() -> AsyncGenerator[AsyncSession, None]:
    """Get Neo4j session context manager."""
    driver = await get_neo4j_driver()
    async with driver.session() as session:
        yield session


async def get_pg_session() -> AsyncGenerator[SQLAlchemyAsyncSession, None]:
    """Get PostgreSQL session dependency."""
    async with pg_session_factory() as session:
        yield session


async def init_neo4j_schema() -> None:
    """Initialize Neo4j schema with constraints and indexes."""
    async with get_neo4j_session() as session:
        # Create constraints for unique identifiers
        await session.run("""
            CREATE CONSTRAINT location_id IF NOT EXISTS
            FOR (l:Location) REQUIRE l.id IS UNIQUE
        """)
        await session.run("""
            CREATE CONSTRAINT module_id IF NOT EXISTS
            FOR (m:Module) REQUIRE m.id IS UNIQUE
        """)
        await session.run("""
            CREATE CONSTRAINT campaign_id IF NOT EXISTS
            FOR (c:Campaign) REQUIRE c.id IS UNIQUE
        """)

        # Create indexes for common queries
        await session.run("""
            CREATE INDEX location_name IF NOT EXISTS
            FOR (l:Location) ON (l.name)
        """)
        await session.run("""
            CREATE INDEX location_module IF NOT EXISTS
            FOR (l:Location) ON (l.module_id)
        """)
