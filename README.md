# 🕰️ Blood on the Clocktower — WhatsApp Bot

A WhatsApp bot that handles **night information** for Blood on the Clocktower games.
Built with **Python + FastAPI** and the **Meta WhatsApp Cloud API**.

---

## Project Structure

```
botc_bot/
├── app/
│   ├── handlers/
│   │   ├── router.py          # Parses messages, dispatches commands
│   │   ├── storyteller.py     # Storyteller command logic
│   │   └── player.py          # Player command logic
│   ├── models/
│   │   ├── db.py              # SQLModel table definitions
│   │   └── database.py        # DB engine, session factory, seeder
│   ├── services/
│   │   ├── whatsapp.py        # Meta API calls (send messages)
│   │   ├── session_service.py # All game business logic
│   │   └── distribution.py    # Role distribution algorithm
│   └── main.py                # FastAPI app + webhook endpoints
├── config/
│   └── settings.py            # Environment variable loader
├── botc_roles_seed.json        # Full role catalogue (62 roles)
├── requirements.txt
└── .env.example
```

---

## Setup

### 1. Clone and install dependencies

```bash
cd botc_bot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install pydantic-settings    # Required for settings loader
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```
WHATSAPP_TOKEN=your_system_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_VERIFY_TOKEN=any_secret_string_you_choose
```

### 3. Copy the role seed file

Place `botc_roles_seed.json` in the root of the project (same level as `requirements.txt`).

### 4. Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

On startup the bot will:
- Create all database tables automatically
- Seed all 62 BOTC roles from the JSON file

---

## Exposing Locally for Testing (ngrok)

Meta's webhook requires a **public HTTPS URL**. Use ngrok during development:

```bash
ngrok http 8000
```

You'll get a URL like `https://abcd-1234.ngrok.io`.

---

## Registering the Webhook on Meta

1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Open your app → WhatsApp → Configuration
3. Set **Callback URL** to: `https://your-ngrok-url.ngrok.io/webhook`
4. Set **Verify Token** to the same value as `WHATSAPP_VERIFY_TOKEN` in your `.env`
5. Subscribe to the **messages** field
6. Click **Verify and Save**

---

## Command Reference

### Storyteller

| Command | Description |
|---|---|
| `/newgame` | Create a new session |
| `/endgame` | End the current session |
| `/players` | List all players |
| `/distribution` | Show role distribution |
| `/assign [name] [role]` | Assign a role to a player |
| `/unassign [name]` | Remove a player's role |
| `/roles` | Show all role assignments |
| `/tell [name] [message]` | Send a private message |
| `/broadcast [message]` | Message all players |

### Player

| Command | Description |
|---|---|
| `/join [code] [name]` | Join a session |
| `/leave` | Leave current session |
| `/myrole` | See your role again |
| `/players` | Count players in session |
| `/distribution` | See role distribution |

---

## Next Steps

- [ ] Add Traveller and Fabled role support
- [ ] Add `/nightorder` command (show which roles wake tonight)
- [ ] Add dead player tracking (`/kill [name]`)
- [ ] Deploy to Railway or Render for a permanent public URL