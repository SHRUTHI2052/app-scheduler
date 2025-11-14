import os
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"
LOG_DIR = ROOT_DIR / "logs"
DATA_DIR = ROOT_DIR / "data"
LOG_FILE = LOG_DIR / "app.log"
CSV_PATH = DATA_DIR / "schedule.csv"
SENT_KEYS_PATH = DATA_DIR / "sent_keys.json"

# simple .env loader
def read_env():
    data = {}
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding='utf-8').splitlines():
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k,v = line.split('=',1)
            data[k.strip()] = v.strip()
    # fallback to os env
    data.setdefault('META_TOKEN', os.environ.get('META_TOKEN',''))
    data.setdefault('PHONE_NUMBER_ID', os.environ.get('PHONE_NUMBER_ID',''))
    data.setdefault('DEFAULT_TZ', os.environ.get('DEFAULT_TZ','Asia/Kolkata'))
    return data

ENV = read_env()
META_TOKEN = ENV.get('META_TOKEN') or ''
PHONE_NUMBER_ID = ENV.get('PHONE_NUMBER_ID') or ''
DEFAULT_TZ = ENV.get('DEFAULT_TZ') or 'Asia/Kolkata'

# ensure directories
LOG_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
