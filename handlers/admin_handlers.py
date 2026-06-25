"""
Admin handlerlari: /admin, /yubor, /statistika, /ball, /admin_qoshish
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

import database as db
import messages
from excel_loader import load_excel, excel_exists
from config import ADMIN_PASSWORD, SUPER_ADMIN_ID

logger = logging.getLogger(__name__)

# Conversation states
WAITING_PASSWORD    = 10
WAITING_BALL        = 11
WAITING_NEW_ADMIN   = 12


# ── /admin ────────────────────────────────────────────────────────────────────

async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id

    # Ruxsati yo'q
    if not db.is_allowed_admin(telegram_id):
        await update.message.reply_text("❌ Noto'g'ri buyruq.")
        return ConversationHandler.END

    # Allaqachon admin — parol so'ramasdan kirsin
    if db.is_admin(telegram_id):
        await update.message.reply_text(messages.ADMIN_HELP, parse_mode="HTML")
        return ConversationHandler.END

    await update.message.reply_text(
        "🔐 <b>Admin paneli</b>\n\nParolni kiriting:",
        parse_mode="HTML"
    )
    return WAITING_PASSWORD


async def check_password(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id
    pwd = update.message.text.strip()

    if not db.is_allowed_admin(telegram_id):
        await update.message.reply_text("❌ Xato parol!")
        return ConversationHandler.END

    if pwd == ADMIN_PASSWORD:
        db.set_admin(telegram_id)
        await update.message.reply_text(messages.ADMIN_HELP, parse_mode="HTML")
        return ConversationHandler.END
    else:
        await update.message.reply_text("❌ Noto'g'ri parol! Qayta kiriting:")
        return WAITING_PASSWORD


# ── /admin_qoshish ────────────────────────────────────────────────────────────

async def cmd_admin_qoshish(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id

    if telegram_id != SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Bu buyruq faqat bosh admin uchun!")
        return ConversationHandler.END

    current = db.get_allowed_admins()
    current_str = "\n".join(f"  • {tid}" for tid in current)

    await update.message.reply_text(
        f"➕ <b>Yangi admin qo'shish</b>\n\n"
        f"Hozirgi adminlar:\n{current_str}\n\n"
        f"Yangi admin Telegram ID sini kiriting:",
        parse_mode="HTML"
    )
    return WAITING_NEW_ADMIN


async def receive_new_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id

    if telegram_id != SUPER_ADMIN_ID:
        return ConversationHandler.END

    text = update.message.text.strip()
    try:
        new_id = int(text)
    except ValueError:
        await update.message.reply_text("❌ Faqat raqam kiriting (Telegram ID):")
        return WAITING_NEW_ADMIN

    # Qo'shish va avtomatik admin qilish (parolsiz)
    db.add_allowed_admin(new_id)
    db.set_admin(new_id)

    current = db.get_allowed_admins()
    current_str = "\n".join(f"  • {tid}" for tid in current)

    await update.message.reply_text(
        f"✅ <b>{new_id}</b> admin sifatida qo'shildi!\n"
        f"Endi u /admin buyrug'ini parolsiz ishlatadi.\n\n"
        f"Hozirgi adminlar:\n{current_str}",
        parse_mode="HTML"
    )
    return ConversationHandler.END


# ── /ball ─────────────────────────────────────────────────────────────────────

async def cmd_ball(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    telegram_id = update.effective_user.id
    if not db.is_admin(telegram_id):
        await update.message.reply_text("⛔ Faqat admin uchun!")
        return ConversationHandler.END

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
            f"✅ O'tish bali <b>{score}</b> qilib belgilandi!\n\nEndi /yubor buyrug'ini bering.",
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

    if not excel_exists():
        await update.message.reply_text(messages.NO_EXCEL, parse_mode="HTML")
        return

    passing_score = context.bot_data.get("passing_score")
    if passing_score is None:
        await update.message.reply_text(messages.NO_PASSING_SCORE, parse_mode="HTML")
        return

    await update.message.reply_text("⏳ Natijalar tayyorlanmoqda...")

    excel_data = load_excel()
    if not excel_data:
        await update.message.reply_text("❌ Excel faylda ma'lumot topilmadi!")
        return

    all_users = db.get_all_users()
    db.clear_send_results()

    sent_list      = []
    not_found_list = []

    for (user_tg_id, user_exam_id) in all_users:
        row = excel_data.get(str(user_exam_id).strip())

        if row:
            msg = messages.result_message(row, passing_score)
            try:
                await context.bot.send_message(chat_id=user_tg_id, text=msg)
                sent_list.append((user_tg_id, user_exam_id, row.get("jami")))
                db.save_send_result(user_tg_id, user_exam_id, "sent", msg)
            except Exception as e:
                logger.error(f"Yuborishda xato {user_tg_id}: {e}")
                not_found_list.append((user_tg_id, user_exam_id, "Xabar yuborilmadi"))
                db.save_send_result(user_tg_id, user_exam_id, "not_found", "Texnik xato")
        else:
            not_found_list.append((user_tg_id, user_exam_id, "ID topilmadi"))
            db.save_send_result(user_tg_id, user_exam_id, "not_found", "Excel da ID topilmadi")

    report = (
        f"📊 <b>Yuborish yakunlandi!</b>\n\n"
        f"✅ Yuborildi: <b>{len(sent_list)}</b> ta\n"
        f"❌ Topilmadi: <b>{len(not_found_list)}</b> ta\n"
    )
    if sent_list:
        report += "\n✅ <b>Yuborilganlar (so'nggi 20):</b>\n"
        for (tg_id, ex_id, jami) in sent_list[:20]:
            report += f"  • ID: {ex_id} | {jami} ball\n"
        if len(sent_list) > 20:
            report += f"  ... va yana {len(sent_list)-20} ta\n"
    if not_found_list:
        report += "\n❌ <b>Topilmaganlar:</b>\n"
        for (tg_id, ex_id, reason) in not_found_list[:20]:
            report += f"  • TG: {tg_id} | ID: {ex_id} — {reason}\n"
        if len(not_found_list) > 20:
            report += f"  ... va yana {len(not_found_list)-20} ta\n"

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
    allowed       = db.get_allowed_admins()

    text = (
        f"📊 <b>STATISTIKA</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{total_users}</b>\n"
        f"📎 natijalar.xlsx: {ex_status}\n"
        f"🎯 O'tish bali: <b>{passing_score}</b>\n"
        f"👮 Adminlar: {', '.join(str(a) for a in allowed)}\n\n"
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