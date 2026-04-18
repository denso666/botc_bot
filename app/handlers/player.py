"""
Handlers for Player commands.

Every handler receives:
  - phone:   the player's WhatsApp number
  - args:    list of words after the command keyword
  - db:      async DB session

And returns a reply string that will be sent back to the player.
"""

from sqlmodel.ext.asyncio.session import AsyncSession

from app.services import session_service as svc
from app.services.distribution import format_distribution


# ── /join ─────────────────────────────────────────────────────────────────────

async def handle_join(phone: str, args: list[str], db: AsyncSession) -> str:
    # Usage: /join <session_code> <name>
    if len(args) < 2:
        return "Usage: `/join [session code] [your name]`\nExample: `/join ABC123 Felipe`"

    code = args[0].upper()
    name = args[1]

    # Make sure the player is not already in a session
    existing_session = await svc.get_player_session(db, phone)
    if existing_session:
        return (
            f"⚠️ You are already in session *{existing_session.code}*.\n"
            f"Send `/leave` first to join a different game."
        )

    session = await svc.get_session_by_code(db, code)
    if not session:
        return f"⚠️ Session *{code}* not found. Double-check the code and try again."

    if session.status == "ended":
        return f"⚠️ Session *{code}* has already ended."

    # Prevent duplicate names in the same session
    name_taken = await svc.get_player_by_name(db, name, session.id)
    if name_taken:
        return f"⚠️ The name *{name}* is already taken in this session. Please choose another."

    player = await svc.join_session(db, phone, name, session)

    players = await svc.list_players(db, session.id)
    return (
        f"✅ Welcome, *{player.name}*!\n\n"
        f"You have joined session *{session.code}*.\n"
        f"There are now *{len(players)}* player(s) in the game.\n\n"
        f"Wait for the Storyteller to assign your role. 🕰️"
    )


# ── /leave ────────────────────────────────────────────────────────────────────

async def handle_leave(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_player_session(db, phone)
    if not session:
        return "⚠️ You are not in any active session."

    player = await svc.get_player_by_phone(db, phone, session.id)
    if not player:
        return "⚠️ Something went wrong. You are not found in the session."

    name = player.name
    await svc.leave_session(db, player)
    return f"👋 *{name}* has left session *{session.code}*. See you next time!"


# ── /myrole ───────────────────────────────────────────────────────────────────

async def handle_myrole(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_player_session(db, phone)
    if not session:
        return "⚠️ You are not in any active session."

    player = await svc.get_player_by_phone(db, phone, session.id)
    role = await svc.get_player_role(db, player.id, session.id)

    if not role:
        return "⏳ Your role has not been assigned yet. Wait for the Storyteller."

    return (
        f"🎭 *Your role:*\n\n"
        f"*{role.name}*\n"
        f"_{role.type} — {role.team}_\n\n"
        f"{role.description}"
    )


# ── /players ──────────────────────────────────────────────────────────────────

async def handle_players(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_player_session(db, phone)
    if not session:
        return "⚠️ You are not in any active session."

    players = await svc.list_players(db, session.id)
    return (
        f"👥 There are *{len(players)}* player(s) in this session.\n"
        f"(The Storyteller is not counted.)"
    )


# ── /distribution ─────────────────────────────────────────────────────────────

async def handle_distribution(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_player_session(db, phone)
    if not session:
        return "⚠️ You are not in any active session."

    players = await svc.list_players(db, session.id)
    return format_distribution(len(players))
