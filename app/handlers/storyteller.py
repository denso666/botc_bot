"""
Handlers for Storyteller commands.

Every handler receives:
  - phone:   the Storyteller's WhatsApp number
  - args:    list of words after the command keyword
  - db:      async DB session

And returns a reply string that will be sent back to the Storyteller.
"""

from sqlmodel.ext.asyncio.session import AsyncSession

from app.services import session_service as svc
from app.services.distribution import format_distribution
from app.services.whatsapp import send_message, send_messages


# ── /newgame ──────────────────────────────────────────────────────────────────

async def handle_newgame(phone: str, args: list[str], db: AsyncSession) -> str:
    existing = await svc.get_active_session_by_storyteller(db, phone)
    if existing:
        return (
            f"⚠️ You already have an active session (code: *{existing.code}*).\n"
            f"Use /endgame to close it before starting a new one."
        )

    session = await svc.create_session(db, phone)
    return (
        f"🕰️ *Session created!*\n\n"
        f"Session code: *{session.code}*\n\n"
        f"Players can join by sending:\n"
        f"`/join {session.code} [their name]`"
    )


# ── /endgame ──────────────────────────────────────────────────────────────────

async def handle_endgame(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session to end."

    phones = await svc.get_all_player_phones(db, session.id)
    await svc.end_session(db, session)

    if phones:
        await send_messages(phones, "🕰️ The Storyteller has ended the game. Thanks for playing!")

    return f"✅ Session *{session.code}* has been ended. All players were notified."


# ── /players ──────────────────────────────────────────────────────────────────

async def handle_players(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    players = await svc.list_players(db, session.id)
    if not players:
        return f"👥 No players have joined session *{session.code}* yet."

    lines = [f"👥 *Players in session {session.code}* ({len(players)} total):"]
    for i, p in enumerate(players, 1):
        lines.append(f"  {i}. {p.name}")
    return "\n".join(lines)


# ── /distribution ─────────────────────────────────────────────────────────────

async def handle_distribution(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    players = await svc.list_players(db, session.id)
    return format_distribution(len(players))


# ── /assign ───────────────────────────────────────────────────────────────────

async def handle_assign(phone: str, args: list[str], db: AsyncSession) -> str:
    # Usage: /assign <player_name> <role_name>
    if len(args) < 2:
        return "Usage: `/assign [player name] [role name]`\nExample: `/assign Felipe Librarian`"

    player_name = args[0]
    role_name = " ".join(args[1:])  # support multi-word roles e.g. "Fortune Teller"

    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    player = await svc.get_player_by_name(db, player_name, session.id)
    if not player:
        return f"⚠️ Player *{player_name}* not found in this session."

    role = await svc.get_role_by_name(db, role_name)
    if not role:
        return f"⚠️ Role *{role_name}* not found. Check the spelling and try again."

    await svc.assign_role(db, player, role, session.id)

    # Notify the player privately
    player_msg = (
        f"🕰️ *Your role has been assigned!*\n\n"
        f"You are the *{role.name}* ({role.type} — {role.team})\n\n"
        f"_{role.description}_"
    )
    await send_message(player.phone, player_msg)

    await svc.log_message(
        db, session.id,
        sender_phone=phone,
        recipient_phone=player.phone,
        msg_type="role_reveal",
        content=player_msg,
    )

    return f"✅ *{player.name}* has been assigned the *{role.name}* role and notified privately."


# ── /unassign ─────────────────────────────────────────────────────────────────

async def handle_unassign(phone: str, args: list[str], db: AsyncSession) -> str:
    if not args:
        return "Usage: `/unassign [player name]`"

    player_name = args[0]
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    player = await svc.get_player_by_name(db, player_name, session.id)
    if not player:
        return f"⚠️ Player *{player_name}* not found in this session."

    removed = await svc.unassign_role(db, player, session.id)
    if not removed:
        return f"⚠️ *{player.name}* has no role assigned yet."

    return f"✅ Role removed from *{player.name}*."


# ── /roles ────────────────────────────────────────────────────────────────────

async def handle_roles(phone: str, args: list[str], db: AsyncSession) -> str:
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    assignments = await svc.list_assignments(db, session.id)
    if not assignments:
        return "📋 No roles have been assigned yet."

    lines = [f"📋 *Role assignments for session {session.code}:*"]
    for player, role in assignments:
        lines.append(f"  • {player.name} → *{role.name}* ({role.type})")
    return "\n".join(lines)


# ── /tell ─────────────────────────────────────────────────────────────────────

async def handle_tell(phone: str, args: list[str], db: AsyncSession) -> str:
    # Usage: /tell <player_name> <message...>
    if len(args) < 2:
        return "Usage: `/tell [player name] [message]`\nExample: `/tell John There are 2 pairs of evil players`"

    player_name = args[0]
    message = " ".join(args[1:])

    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    player = await svc.get_player_by_name(db, player_name, session.id)
    if not player:
        return f"⚠️ Player *{player_name}* not found in this session."

    full_msg = f"📩 *Message from the Storyteller:*\n\n{message}"
    await send_message(player.phone, full_msg)

    await svc.log_message(
        db, session.id,
        sender_phone=phone,
        recipient_phone=player.phone,
        msg_type="tell",
        content=full_msg,
    )

    return f"✅ Message sent privately to *{player.name}*."


# ── /broadcast ────────────────────────────────────────────────────────────────

async def handle_broadcast(phone: str, args: list[str], db: AsyncSession) -> str:
    if not args:
        return "Usage: `/broadcast [message]`\nExample: `/broadcast The night phase has begun. Close your eyes.`"

    message = " ".join(args)
    session = await svc.get_active_session_by_storyteller(db, phone)
    if not session:
        return "⚠️ You have no active session."

    phones = await svc.get_all_player_phones(db, session.id)
    if not phones:
        return "⚠️ No players are in the session yet."

    full_msg = f"📢 *Storyteller:*\n\n{message}"
    results = await send_messages(phones, full_msg)

    sent = sum(1 for ok in results.values() if ok)

    for p_phone in phones:
        await svc.log_message(
            db, session.id,
            sender_phone=phone,
            recipient_phone=p_phone,
            msg_type="broadcast",
            content=full_msg,
        )

    return f"✅ Broadcast sent to {sent}/{len(phones)} players."
