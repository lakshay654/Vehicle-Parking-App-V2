from datetime import datetime
from zoneinfo import ZoneInfo
from flask_caching import Cache

def get_current_time():
    return datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)


cache = Cache()