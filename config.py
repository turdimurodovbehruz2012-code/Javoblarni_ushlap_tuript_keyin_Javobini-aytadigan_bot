import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin1212")
EXCEL_FILE: str = os.getenv("EXCEL_FILE", "natijalar.xlsx")
DB_FILE: str = os.getenv("DB_FILE", "database.db")

# Faqat shu ID /admin buyrug'ini ishlatishi mumkin
SUPER_ADMIN_ID: int = int(os.getenv("SUPER_ADMIN_ID", "8230778150"))