"""
Ijod Maktab natijalar boti — asosiy fayl.
Ishga tushirish: python bot.py
"""

import logging

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters,
)

from config import BOT_TOKEN
import database as db

from handlers.user_handlers import (
    cmd_start,
    receive_exam_id,
    WAITING_ID,
)
from handlers.admin_handlers import (
    cmd_admin,
    check_password,
    cmd_ball,
    receive_ball,
    cmd_yubor,
    cmd_statistika,
    WAITING_PASSWORD,
    WAITING_BALL,
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main() -> None:
    db.init_db()
    logger.info("✅ Database tayyor")

    app = Application.builder().token(BOT_TOKEN).build()

    user_conv = ConversationHandler(
        entry_points=[CommandHandler("start", cmd_start)],
        states={
            WAITING_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_exam_id)],
        },
        fallbacks=[],
        name="user_conv",
    )

    admin_conv = ConversationHandler(
        entry_points=[CommandHandler("admin", cmd_admin)],
        states={
            WAITING_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_password)],
        },
        fallbacks=[],
        name="admin_conv",
    )

    ball_conv = ConversationHandler(
        entry_points=[CommandHandler("ball", cmd_ball)],
        states={
            WAITING_BALL: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_ball)],
        },
        fallbacks=[],
        name="ball_conv",
    )

    app.add_handler(user_conv)
    app.add_handler(admin_conv)
    app.add_handler(ball_conv)
    app.add_handler(CommandHandler("yubor", cmd_yubor))
    app.add_handler(CommandHandler("statistika", cmd_statistika))

    logger.info("🤖 Bot ishga tushdi!")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()