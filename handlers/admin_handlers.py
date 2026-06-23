"""
Admin handlerlari: /admin, /yubor, /statistika, /ball
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

import database as db
import messages
from excel_loader import load_excel, excel_exists
from config import ADMIN_PASSWORD

logger = logging.getLogger(__name__)

# Conversation states
WAITING_PASSWORD = 10
WAITING_BALL     = 11


# ── /admin ────────────────────────────────────────────────────────────────────

async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "🔐 <b>Admin paneli</b>\n\nParolni kiriting:",
        parse_mode="HTML"
    )
    return WAITING_PASSWORD


async def check_password(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id
    pwd = update.message.text.strip()

    if pwd == ADMIN_PASSWORD:
        db.set_admin(telegram_id)
        await update.message.reply_text(messages.ADMIN_HELP, parse_mode="HTML")
        return ConversationHandler.END
    else:
        await update.message.reply_text("❌ Noto'g'ri parol! Qayta kiriting:")
        return WAITING_PASSWORD


# ── /ball ─────────────────────────────────────────────────────────────────────

async def cmd_ball(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id
    if not db.is_admin(telegram_id):
        await update.message.reply_text("⛔ Faqat admin uchun!")
        return ConversationHandler.END

    # /ball 90 — argumentli ishlatish
    args = context.args
    if args:
        try:
            score = float(args[0].replace(",", "."))
            context.bot_data["passing_score"] = score
            await update.message.reply_text(
                f"✅ O'tish bali <b>{score}</b> qilib belgilandi!",
                parse_mode="HTML"
            )
            return ConversationHandler.END
        except ValueError:
            pass

    await update.message.reply_text("📊 O'tish balini kiriting (masalan: 90):")
    return WAITING_BALL


async def receive_ball(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    try:
        score = float(update.message.text.strip().replace(",", "."))
        context.bot_data["passing_score"] = score
        await update.message.reply_text(
            f"✅ O'tish bali <b>{score}</b> qilib belgilandi!\n\n"
            f"Endi /yubor buyrug'ini bering.",
            parse_mode="HTML"
        )
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ Raqam kiriting (masalan: 90):")
        return WAITING_BALL


# ── /yubor ────────────────────────────────────────────────────────────────────

async def cmd_yubor(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    if not db.is_admin(telegram_id):
        await update.message.reply_text("⛔ Faqat admin uchun!")
        return

    # Excel mavjudligini tekshirish
    if not excel_exists():
        await update.message.reply_text(messages.NO_EXCEL, parse_mode="HTML")
        return

    # O'tish bali borligini tekshirish
    passing_score = context.bot_data.get("passing_score")
    if passing_score is None:
        await update.message.reply_text(messages.NO_PASSING_SCORE, parse_mode="HTML")
        return

    await update.message.reply_text("⏳ Natijalar tayyorlanmoqda...")

    # Excel yuklash
    excel_data = load_excel()
    if not excel_data:
        await update.message.reply_text("❌ Excel faylda ma'lumot topilmadi!")
        return

    all_users = db.get_all_users()
    db.clear_send_results()

    sent_count     = 0
    not_found_list = []
    sent_list      = []

    for (user_tg_id, user_exam_id) in all_users:
        row = excel_data.get(str(user_exam_id).strip())

        if row:
            msg = messages.result_message(row, passing_score)
            try:
                await context.bot.send_message(
                    chat_id=user_tg_id,
                    text=msg
                )
                sent_count += 1
                sent_list.append((user_tg_id, user_exam_id, row.get("maktab", ""), row.get("jami")))
                db.save_send_result(user_tg_id, user_exam_id, "sent", msg)
            except Exception as e:
                logger.error(f"Xabar yuborishda xato {user_tg_id}: {e}")
                not_found_list.append((user_tg_id, user_exam_id, "Xabar yuborilmadi"))
                db.save_send_result(user_tg_id, user_exam_id, "not_found", "Texnik xato")
        else:
            not_found_list.append((user_tg_id, user_exam_id, "ID topilmadi"))
            db.save_send_result(user_tg_id, user_exam_id, "not_found", "Excel da ID topilmadi")

    # Admin hisoboti
    report = (
        f"📊 <b>Yuborish yakunlandi!</b>\n\n"
        f"✅ Yuborildi: <b>{sent_count}</b> ta\n"
        f"❌ Topilmadi/Yuborilmadi: <b>{len(not_found_list)}</b> ta\n"
    )

    if sent_list:
        report += "\n✅ <b>Yuborilganlar (so'nggi 20):</b>\n"
        for (tg_id, ex_id, maktab, jami) in sent_list[:20]:
            jami_str = f"{jami} ball" if jami else "—"
            report += f"  • ID: {ex_id} | {jami_str}\n"
        if len(sent_list) > 20:
            report += f"  ... va yana {len(sent_list) - 20} ta\n"

    if not_found_list:
        report += "\n❌ <b>Topilmaganlar:</b>\n"
        for (tg_id, ex_id, reason) in not_found_list[:20]:
            report += f"  • TG: {tg_id} | ID: {ex_id} — {reason}\n"
        if len(not_found_list) > 20:
            report += f"  ... va yana {len(not_found_list) - 20} ta\n"

    await update.message.reply_text(report, parse_mode="HTML")


# ── /statistika ───────────────────────────────────────────────────────────────

async def cmd_statistika(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    telegram_id = update.effective_user.id
    if not db.is_admin(telegram_id):
        await update.message.reply_text("⛔ Faqat admin uchun!")
        return

    total_users   = db.get_total_users()
    passing_score = context.bot_data.get("passing_score", "Belgilanmagan")
    ex_status     = "✅ Mavjud" if excel_exists() else "❌ Yo'q"
    stats         = db.get_send_stats()

    text = (
        f"📊 <b>STATISTIKA</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{total_users}</b>\n"
        f"📎 natijalar.xlsx: {ex_status}\n"
        f"🎯 O'tish bali: <b>{passing_score}</b>\n\n"
        f"✅ Yuborildi: <b>{stats['sent']}</b> ta\n"
        f"❌ Yuborilmadi: <b>{stats['not_found']}</b> ta\n"
    )

    if stats["sent_rows"]:
        text += "\n✅ <b>Yuborilganlar:</b>\n"
        for (tg_id, ex_id, msg) in stats["sent_rows"][:25]:
            text += f"  • TG: {tg_id} | ID: {ex_id}\n"

    if stats["not_rows"]:
        text += "\n❌ <b>Topilmaganlar:</b>\n"
        for (tg_id, ex_id, reason) in stats["not_rows"][:25]:
            text += f"  • TG: {tg_id} | ID: {ex_id} — {reason}\n"

    await update.message.reply_text(text, parse_mode="HTML")
