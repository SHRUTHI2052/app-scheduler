import requests
import os
import json
from dotenv import load_dotenv
load_dotenv()


# Load required credentials
META_TOKEN = os.getenv("META_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")

GRAPH_URL = f"https://graph.facebook.com/v20.0/{PHONE_NUMBER_ID}/messages"


# ---------------------------------------------
# SEND TEXT MESSAGE
# ---------------------------------------------
def send_text_message(phone, message):
    """
    Sends WhatsApp text message using WhatsApp Cloud API.
    Returns True if successful, False if error.
    """

    headers = {
        "Authorization": f"Bearer {META_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": message}
    }

    try:
        response = requests.post(GRAPH_URL, headers=headers, data=json.dumps(payload))

        if response.status_code in (200, 201):
            print(f"[WHATSAPP] Sent → {phone}")
            return True
        else:
            print("[WHATSAPP ERROR]", response.status_code, response.text)
            return False

    except Exception as e:
        print("[WHATSAPP EXCEPTION]", e)
        return False
