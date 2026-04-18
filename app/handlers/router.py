"""
Command router.

Receives a raw WhatsApp message, determines if the sender is a Storyteller
or Player, parses the command, and dispatches to the right handler.
"""

from sqlmodel.ext.asyncio.session import AsyncSession

from app.handlers import player as player_handlers
from app.handlers import storyteller as st_handlers
from app.services import session_service as svc

# ── Help text ─────────────────────────────────────────────────────────────────

STORYTELLER_HELP = """🕰️ *Storyteller commands:*

*/newgame* — Start a new session
*/endgame* — End the current session
*/players* — List all players in the session
*/distribution* — Show role distribution for current player count
*/assign [name] [role]* — Assign a role to a player
*/unassign [name]* — Remove a player's role
*/roles* — Show all role assignments (only you can see this)
*/tell [name] [message]* — Send a private message to a player
*/broadcast [message]* — Send a message to all players
*/help* — Show this menu"""

PLAYER_HELP = """🎭 *Player commands:*

*/join [code] [name]* — Join a session (e.g. /join ABC123 Felipe)
*/leave* — Leave your current session
*/myrole* — See your assigned role again
*/players* — See how many players are in the session
*/distribution* — See the role distribution for this game
*/help* — Show this menu"""

UNKNOWN_HELP = """👋 Welcome to *Blood on the Clocktower Bot*!

Are you the Storyteller or a Player?

*Storyteller:* Send `/newgame` to start a session.
*Player:* Send `/join [code] [name]` to join a session.
*Help:* Send `/help` to see all available commands."""

# ── Storyteller commands ──────────────────────────────────────────────────────

STORYTELLER_COMMANDS = {
    "/newgame":      st_handlers.handle_newgame,
    "/endgame":      st_handlers.handle_endgame,
    "/players":      st_handlers.handle_players,
    "/distribution": st_handlers.handle_distribution,
    "/assign":       st_handlers.handle_assign,
    "/unassign":     st_handlers.handle_unassign,
    "/roles":        st_handlers.handle_roles,
    "/tell":         st_handlers.handle_tell,
    "/broadcast":    st_handlers.handle_broadcast,
}

# ── Player commands ───────────────────────────────────────────────────────────

PLAYER_COMMANDS = {
    "/join":         player_handlers.handle_join,
    "/leave":        player_handlers.handle_leave,
    "/myrole":       player_handlers.handle_myrole,
    "/players":      player_handlers.handle_players,
    "/distribution": player_handlers.handle_distribution,
}

# ── Router ────────────────────────────────────────────────────────────────────

async def route(phone: str, raw_text: str, db: AsyncSession) -> str:
    """
    Parse a raw message and return the reply string.
    Returns None if no reply should be sent (e.g. unrecognised non-command message).
    """
    text = raw_text.strip()

    # Ignore empty messages
    if not text:
        return None

    parts = text.split()
    command = parts[0].lower()
    args = parts[1:]

    # /help — determine context
    if command == "/help":
        session_as_st = await svc.get_active_session_by_storyteller(db, phone)
        if session_as_st:
            return STORYTELLER_HELP
        session_as_player = await svc.get_player_session(db, phone)
        if session_as_player:
            return PLAYER_HELP
        return UNKNOWN_HELP

    # Storyteller commands
    if command in STORYTELLER_COMMANDS:
        # Verify sender is actually a storyteller with an active session
        # (except /newgame which creates one)
        if command != "/newgame":
            session = await svc.get_active_session_by_storyteller(db, phone)
            if not session:
                # Maybe they are a player who typed a storyteller command by mistake
                return (
                    f"⚠️ `{command}` is a Storyteller command.\n"
                    f"You don't have an active session as Storyteller.\n"
                    f"Send `/help` to see your available commands."
                )
        return await STORYTELLER_COMMANDS[command](phone, args, db)

    # Player commands
    if command in PLAYER_COMMANDS:
        return await PLAYER_COMMANDS[command](phone, args, db)

    # Unknown command — only reply if it looks like they intended a command
    if text.startswith("/"):
        return (
            f"❓ Unknown command: `{command}`\n"
            f"Send `/help` to see all available commands."
        )

    # Non-command free text — silently ignore (don't spam people)
    return None
