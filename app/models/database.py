import json
import os
from pathlib import Path

from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from config.settings import settings
from app.models.db import Role

engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    """Create all tables and seed roles from the JSON catalogue."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    await _seed_roles()


async def _seed_roles():
    """Load botc_roles_seed.json and insert any missing roles."""
    seed_path = Path(__file__).parent.parent.parent / "botc_roles_seed.json"
    if not seed_path.exists():
        print(f"⚠️  Seed file not found at {seed_path}. Skipping role seeding.")
        return

    with open(seed_path) as f:
        data = json.load(f)

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        for entry in data["roles"]:
            result = await session.exec(
                select(Role).where(Role.role_id == entry["id"])
            )
            existing = result.first()
            if not existing:
                role = Role(
                    role_id=entry["id"],
                    name=entry["name"],
                    edition=entry["edition"],
                    type=entry["type"],
                    team=entry["team"],
                    description=entry["description"],
                    night_info=entry["night_info"],
                )
                session.add(role)
        await session.commit()
    print("✅ Roles seeded successfully.")
