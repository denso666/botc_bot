import random
import string
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.db import Assignment, MessageLog, Player, Role, Session


# ── Helpers ───────────────────────────────────────────────────────────────────

def _generate_code(length: int = 6) -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))


# ── Session management ────────────────────────────────────────────────────────

async def create_session(db: AsyncSession, storyteller_phone: str) -> Session:
    """Create a new waiting session with a unique code."""
    while True:
        code = _generate_code()
        existing = await db.exec(select(Session).where(Session.code == code))
        if not existing.first():
            break

    session = Session(code=code, storyteller_phone=storyteller_phone)
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def get_active_session_by_storyteller(
    db: AsyncSession, storyteller_phone: str
) -> Optional[Session]:
    """Return the storyteller's current active/waiting session, if any."""
    result = await db.exec(
        select(Session)
        .where(Session.storyteller_phone == storyteller_phone)
        .where(Session.status.in_(["waiting", "active"]))
        .order_by(Session.created_at.desc())
    )
    return result.first()


async def get_session_by_code(db: AsyncSession, code: str) -> Optional[Session]:
    result = await db.exec(select(Session).where(Session.code == code.upper()))
    return result.first()


async def get_player_session(db: AsyncSession, phone: str) -> Optional[Session]:
    """Return the active session a player is currently in."""
    result = await db.exec(
        select(Session)
        .join(Player, Player.session_id == Session.id)
        .where(Player.phone == phone)
        .where(Session.status.in_(["waiting", "active"]))
    )
    return result.first()


async def end_session(db: AsyncSession, session: Session) -> None:
    session.status = "ended"
    session.ended_at = datetime.utcnow()
    db.add(session)
    await db.commit()


# ── Player management ─────────────────────────────────────────────────────────

async def get_player_by_phone(
    db: AsyncSession, phone: str, session_id: int
) -> Optional[Player]:
    result = await db.exec(
        select(Player)
        .where(Player.phone == phone)
        .where(Player.session_id == session_id)
    )
    return result.first()


async def get_player_by_name(
    db: AsyncSession, name: str, session_id: int
) -> Optional[Player]:
    result = await db.exec(
        select(Player)
        .where(Player.name.ilike(name))
        .where(Player.session_id == session_id)
    )
    return result.first()


async def join_session(
    db: AsyncSession, phone: str, name: str, session: Session
) -> Player:
    player = Player(phone=phone, name=name, session_id=session.id)
    db.add(player)
    await db.commit()
    await db.refresh(player)
    return player


async def leave_session(db: AsyncSession, player: Player) -> None:
    await db.delete(player)
    await db.commit()


async def list_players(db: AsyncSession, session_id: int) -> list[Player]:
    result = await db.exec(
        select(Player).where(Player.session_id == session_id)
    )
    return result.all()


async def get_all_player_phones(db: AsyncSession, session_id: int) -> list[str]:
    players = await list_players(db, session_id)
    return [p.phone for p in players]


# ── Role assignment ───────────────────────────────────────────────────────────

async def get_role_by_name(db: AsyncSession, role_name: str) -> Optional[Role]:
    result = await db.exec(
        select(Role).where(Role.name.ilike(role_name))
    )
    return result.first()


async def get_assignment(
    db: AsyncSession, player_id: int, session_id: int
) -> Optional[Assignment]:
    result = await db.exec(
        select(Assignment)
        .where(Assignment.player_id == player_id)
        .where(Assignment.session_id == session_id)
    )
    return result.first()


async def assign_role(
    db: AsyncSession, player: Player, role: Role, session_id: int
) -> Assignment:
    # Remove any existing assignment for this player in this session
    existing = await get_assignment(db, player.id, session_id)
    if existing:
        await db.delete(existing)

    assignment = Assignment(
        session_id=session_id,
        player_id=player.id,
        role_id=role.id,
    )
    db.add(assignment)
    await db.commit()
    await db.refresh(assignment)
    return assignment


async def unassign_role(db: AsyncSession, player: Player, session_id: int) -> bool:
    existing = await get_assignment(db, player.id, session_id)
    if not existing:
        return False
    await db.delete(existing)
    await db.commit()
    return True


async def get_player_role(
    db: AsyncSession, player_id: int, session_id: int
) -> Optional[Role]:
    assignment = await get_assignment(db, player_id, session_id)
    if not assignment:
        return None
    result = await db.exec(select(Role).where(Role.id == assignment.role_id))
    return result.first()


async def list_assignments(db: AsyncSession, session_id: int) -> list[tuple[Player, Role]]:
    result = await db.exec(
        select(Player, Role)
        .join(Assignment, Assignment.player_id == Player.id)
        .join(Role, Role.id == Assignment.role_id)
        .where(Assignment.session_id == session_id)
    )
    return result.all()


# ── Message logging ───────────────────────────────────────────────────────────

async def log_message(
    db: AsyncSession,
    session_id: Optional[int],
    sender_phone: str,
    recipient_phone: str,
    msg_type: str,
    content: str,
) -> None:
    log = MessageLog(
        session_id=session_id,
        sender_phone=sender_phone,
        recipient_phone=recipient_phone,
        type=msg_type,
        content=content,
    )
    db.add(log)
    await db.commit()
