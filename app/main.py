"""
Blood on the Clocktower WhatsApp Bot
FastAPI application entry point.
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from sqlmodel.ext.asyncio.session import AsyncSession

from app.handlers.router import route
from app.models.database import get_session, init_db
from app.services.whatsapp import send_message
from config.settings import settings


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup tasks (DB init + role seeding) before the app accepts traffic."""
    print("🕰️  Starting Blood on the Clocktower Bot...")
    await init_db()
    print("🚀 Ready.")
    yield
    print("👋 Shutting down.")


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="BOTC WhatsApp Bot",
    description="Blood on the Clocktower night-info bot via WhatsApp Cloud API",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Webhook verification (GET) ────────────────────────────────────────────────

@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """
    Meta calls this endpoint when you register the webhook URL.
    It sends a challenge string that you must echo back to confirm ownership.
    """
    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        print(f"✅ Webhook verified.")
        return int(hub_challenge)

    raise HTTPException(status_code=403, detail="Webhook verification failed.")


# ── Webhook receiver (POST) ───────────────────────────────────────────────────

@app.post("/webhook")
async def receive_webhook(
    request: Request,
    db: AsyncSession = Depends(get_session),
):
    """
    Meta posts every incoming WhatsApp message here.
    We extract the sender and message text, route the command, and reply.
    """
    body = await request.json()

    try:
        # Navigate the Meta payload structure
        entry = body["entry"][0]
        change = entry["changes"][0]
        value = change["value"]

        # Ignore status updates (delivered, read receipts, etc.)
        if "messages" not in value:
            return {"status": "ignored"}

        message = value["messages"][0]

        # Only handle text messages for now
        if message.get("type") != "text":
            return {"status": "ignored_non_text"}

        sender_phone = message["from"]
        text = message["text"]["body"]

        print(f"📨 [{sender_phone}]: {text}")

        # Route the command and get the reply
        reply = await route(sender_phone, text, db)

        if reply:
            await send_message(sender_phone, reply)
            print(f"📤 Reply sent to {sender_phone}")

    except (KeyError, IndexError) as e:
        # Malformed payload — log and return 200 so Meta doesn't retry
        print(f"⚠️  Unexpected payload structure: {e}")

    return {"status": "ok"}


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "bot": "BOTC WhatsApp Bot"}
