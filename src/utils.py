import pandas as pd
import pytz
from datetime import datetime
import json
from pathlib import Path
from .config import CSV_PATH, SENT_KEYS_PATH, DEFAULT_TZ
import logging

logging.basicConfig(filename=str(Path(__file__).resolve().parent.parent / 'logs' / 'app.log'),
                    level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('scheduler')

def now_local():
    tz = pytz.timezone(DEFAULT_TZ)
    return datetime.now(tz).replace(microsecond=0)

def parse_local(dt_str: str):
    # Accepts ISO-like or "YYYY-MM-DD HH:MM[:SS]"
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
        try:
            naive = datetime.strptime(dt_str.strip(), fmt)
            return pytz.timezone(DEFAULT_TZ).localize(naive)
        except Exception:
            continue
    # try dateutil fallback
    from dateutil import parser
    return pytz.timezone(DEFAULT_TZ).localize(parser.parse(dt_str))

def load_schedule_df():
    p = Path(CSV_PATH)
    if not p.exists():
        return pd.DataFrame(columns=['id','name','phone','message','datetime','enabled'])
    try:
        df = pd.read_csv(p, dtype=str).fillna('')
        if 'enabled' not in df.columns:
            df['enabled'] = 'True'
        return df
    except Exception as e:
        logger.error('Failed to load CSV: %s', e)
        return pd.DataFrame(columns=['id','name','phone','message','datetime','enabled'])

def save_schedule_df(df):
    p = Path(CSV_PATH)
    df.to_csv(p, index=False)

def load_sent_keys():
    p = Path(SENT_KEYS_PATH)
    if not p.exists():
        return set()
    try:
        data = json.loads(p.read_text(encoding='utf-8') or '[]')
        return set(data)
    except Exception as e:
        logger.error('Failed to read sent keys: %s', e)
        return set()

def save_sent_keys(s):
    p = Path(SENT_KEYS_PATH)
    try:
        p.write_text(json.dumps(list(s)), encoding='utf-8')
    except Exception as e:
        logger.error('Failed to save sent keys: %s', e)
