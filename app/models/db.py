from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


# ── Session ──────────────────────────────────────────────────────────────────

class Session(SQLModel, table=True):
    """A single game session, owned by one Storyteller."""

    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(unique=True, index=True)          # e.g. "ABC123"
    storyteller_phone: str                               # WhatsApp number
    status: str = Field(default="waiting")               # waiting | active | ended
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = None


# ── Player ────────────────────────────────────────────────────────────────────

class Player(SQLModel, table=True):
    """A player that joined a session."""

    id: Optional[int] = Field(default=None, primary_key=True)
    phone: str = Field(index=True)                       # WhatsApp number
    name: str                                            # Chosen display name
    session_id: int = Field(foreign_key="session.id")
    joined_at: datetime = Field(default_factory=datetime.utcnow)


# ── Role ─────────────────────────────────────────────────────────────────────

class Role(SQLModel, table=True):
    """Static catalogue of all BOTC roles — seeded once at startup."""

    id: Optional[int] = Field(default=None, primary_key=True)
    role_id: str = Field(unique=True, index=True)        # e.g. "chef"
    name: str                                            # e.g. "Chef"
    edition: str                                         # e.g. "Trouble Brewing"
    type: str                                            # Townsfolk | Outsider | Minion | Demon
    team: str                                            # Good | Evil
    description: str                                     # Short ability text
    night_info: str                                      # Message template sent to player


# ── Assignment ───────────────────────────────────────────────────────────────

class Assignment(SQLModel, table=True):
    """Links a player to a role inside a session."""

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="session.id")
    player_id: int = Field(foreign_key="player.id")
    role_id: int = Field(foreign_key="role.id")
    assigned_at: datetime = Field(default_factory=datetime.utcnow)


# ── MessageLog ───────────────────────────────────────────────────────────────

class MessageLog(SQLModel, table=True):
    """Keeps a record of every message sent by the bot."""

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: Optional[int] = Field(default=None, foreign_key="session.id")
    sender_phone: str
    recipient_phone: str
    type: str                                            # role_reveal | tell | broadcast | info
    content: str
    sent_at: datetime = Field(default_factory=datetime.utcnow)
