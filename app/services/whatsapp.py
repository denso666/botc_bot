import httpx
from config.settings import settings


WHATSAPP_API_URL = (
    f"https://graph.facebook.com/v19.0"
    f"/{settings.whatsapp_phone_number_id}/messages"
)

HEADERS = {
    "Authorization": f"Bearer {settings.whatsapp_token}",
    "Content-Type": "application/json",
}


async def send_message(to: str, text: str) -> bool:
    """
    Send a plain text WhatsApp message.

    Args:
        to:   Recipient phone number in E.164 format (e.g. "521234567890")
        text: Message body

    Returns:
        True if the API accepted the message, False otherwise.
    """
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(WHATSAPP_API_URL, headers=HEADERS, json=payload)

    if response.status_code == 200:
        return True

    print(f"❌ WhatsApp API error [{response.status_code}]: {response.text}")
    return False


async def send_messages(recipients: list[str], text: str) -> dict[str, bool]:
    """
    Send the same message to multiple recipients.

    Returns a dict mapping each phone number to its send success status.
    """
    results = {}
    for phone in recipients:
        results[phone] = await send_message(phone, text)
    return results
