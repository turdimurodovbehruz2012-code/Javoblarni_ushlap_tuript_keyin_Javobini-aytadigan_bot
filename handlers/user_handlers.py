"""
Foydalanuvchi handlerlari: /start va ID kiritish.
"""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

import database as db
import messages

# Conversation state
WAITING_ID = 1


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """User /start bosganida — DB ga saqlash va ID so'rash."""
    telegram_id = update.effective_user.id
    db.save_user(telegram_id)

    await update.message.reply_text(messages.WELCOME, parse_mode="HTML")
    return WAITING_ID


async def receive_exam_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """User ID kiritganida — DB ga saqlash va kutish xabari."""
    telegram_id = update.effective_user.id
    exam_id = update.message.text.strip()

    db.save_exam_id(telegram_id, exam_id)

    await update.message.reply_text(messages.WAIT_MSG, parse_mode="HTML")
    return ConversationHandler.END
