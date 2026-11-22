from collections.abc import AsyncIterator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.shared.database.engine import SessionLocal


async def get_db_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            if session.in_transaction():
                await session.rollback()


async def set_user_context(session: AsyncSession, user_id: str) -> None:
    await session.execute(text("SELECT set_config('app.current_user_id', :user_id, true)"), {"user_id": user_id})


async def clear_user_context(session: AsyncSession) -> None:
    await session.execute(text("SELECT set_config('app.current_user_id', '', true)"))


async def transaction_for_user(session: AsyncSession, user_id: str) -> AsyncIterator[None]:
    await set_user_context(session, user_id)
    try:
        yield None
    finally:
        await clear_user_context(session)
