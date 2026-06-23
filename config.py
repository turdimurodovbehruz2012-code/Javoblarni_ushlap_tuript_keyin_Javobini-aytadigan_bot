import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin1212")
EXCEL_FILE: str = os.getenv("EXCEL_FILE", "natijalar.xlsx")
DB_FILE: str = os.getenv("DB_FILE", "database.db")

# .env da ADMIN_IDS=123456,789012 formatida
_raw_ids = os.getenv("ADMIN_IDS", "")
ADMIN_IDS: list[int] = [int(x.strip()) for x in _raw_ids.split(",") if x.strip().isdigit()]
