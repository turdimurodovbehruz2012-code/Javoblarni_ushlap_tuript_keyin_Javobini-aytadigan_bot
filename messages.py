"""
Barcha xabar shablonlari shu yerda.
"""


def result_message(data: dict, passing_score: float) -> str:
    """
    O'tgan yoki o'tmagan holatga qarab shablon xabar qaytaradi.

    data = {exam_id, maktab, sinf, b1, b2, b3, jami}
    """
    exam_id = data.get("exam_id", "—")
    maktab  = data.get("maktab", "—")
    sinf    = data.get("sinf", "—")
    b1      = data.get("b1")
    b2      = data.get("b2")
    b3      = data.get("b3")
    jami    = data.get("jami")

    b1_str   = f"{b1} ball"   if b1   is not None else "—"
    b2_str   = f"{b2} ball"   if b2   is not None else "—"
    b3_str   = f"{b3} ball"   if b3   is not None else "—"
    jami_str = f"{jami} ball" if jami is not None else "—"

    otdi = (jami is not None) and (jami >= passing_score)

    header = (
        "🏫 Ijod maktablarga 2024-2025-o'quv yili kirish imtihoni natijalari\n"
        "________\n"
        f"🆔: {exam_id}\n"
        "________\n"
        f"Ijod maktabi nomi: 🏫{maktab}\n"
        "________\n"
        f"Sinf: {sinf}\n"
        "________\n"
        f"1-bosqich: {b1_str}\n"
        f"2-bosqich: {b2_str}\n"
        f"3-bosqich: {b3_str}\n"
        f"Jami: {jami_str}\n"
        "________\n"
    )

    if otdi:
        footer = f"Tavsiya etildi ✅ {maktab}"
    else:
        footer = "Tavsiya etilmadi❌"

    return header + footer


WELCOME = (
    "👋 Xush kelibsiz!\n\n"
    "Natijangizni bilish uchun <b>imtihon ID raqamingizni</b> kiriting:"
)

WAIT_MSG = (
    "⏳ ID qabul qilindi!\n\n"
    "Natijangiz tez orada yuboriladi. Iltimos, kuting..."
)

ADMIN_HELP = (
    "✅ <b>Admin paneliga xush kelibsiz!</b>\n\n"
    "📋 <b>Buyruqlar:</b>\n"
    "/yubor — natijalarni userlarga yuborish\n"
    "/statistika — yuborish statistikasi\n\n"
    "📊 O'tish balini o'rnatish uchun:\n"
    "<code>/ball 90</code> yoki faqat <code>/ball</code>"
)

NO_EXCEL = (
    "❌ <b>natijalar.xlsx</b> fayli topilmadi!\n\n"
    "Iltimos, Excel faylni bot papkasiga qo'ying:\n"
    "<code>natijalar.xlsx</code>"
)

NO_PASSING_SCORE = (
    "❌ O'tish bali belgilanmagan!\n\n"
    "Avval o'tish balini kiriting:\n"
    "<code>/ball 90</code>"
)
