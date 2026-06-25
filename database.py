import sqlite3
from config import DB_FILE, SUPER_ADMIN_ID


def get_conn() -> sqlite3.Connection:
    return sqlite3.connect(DB_FILE)


def init_db() -> None:
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id   INTEGER UNIQUE NOT NULL,
            exam_id       TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS admin_sessions (
            telegram_id   INTEGER PRIMARY KEY,
            authenticated INTEGER DEFAULT 0
        )
    """)

    # Ruxsat etilgan adminlar ro'yxati (faqat shu IDlar /admin ishlatishi mumkin)
    c.execute("""
        CREATE TABLE IF NOT EXISTS allowed_admins (
            telegram_id INTEGER PRIMARY KEY,
            added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS send_results (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER,
            exam_id     TEXT,
            status      TEXT,
            message_txt TEXT,
            sent_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Super admin har doim allowed_admins da bo'lsin
    c.execute("""
        INSERT OR IGNORE INTO allowed_admins (telegram_id) VALUES (?)
    """, (SUPER_ADMIN_ID,))

    conn.commit()
    conn.close()


# ── Allowed admins ─────────────────────────────────────────────────────────

def is_allowed_admin(telegram_id: int) -> bool:
    """Bu ID /admin buyrug'ini ishlatishga ruxsati bormi?"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT telegram_id FROM allowed_admins WHERE telegram_id = ?", (telegram_id,))
    row = c.fetchone()
    conn.close()
    return row is not None


def add_allowed_admin(telegram_id: int) -> None:
    """Yangi admin ID qo'shish."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO allowed_admins (telegram_id) VALUES (?)", (telegram_id,))
    conn.commit()
    conn.close()


def get_allowed_admins() -> list[int]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT telegram_id FROM allowed_admins ORDER BY added_at")
    rows = c.fetchall()
    conn.close()
    return [r[0] for r in rows]


# ── Admin sessions ─────────────────────────────────────────────────────────

def set_admin(telegram_id: int) -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO admin_sessions (telegram_id, authenticated)
        VALUES (?, 1)
        ON CONFLICT(telegram_id) DO UPDATE SET authenticated = 1
    """, (telegram_id,))
    conn.commit()
    conn.close()


def is_admin(telegram_id: int) -> bool:
    """Parol kiritib kirganmi?"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT authenticated FROM admin_sessions WHERE telegram_id = ?", (telegram_id,))
    row = c.fetchone()
    conn.close()
    return bool(row and row[0] == 1)


# ── Users ──────────────────────────────────────────────────────────────────

def save_user(telegram_id: int) -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO users (telegram_id)
        VALUES (?)
        ON CONFLICT(telegram_id) DO NOTHING
    """, (telegram_id,))
    conn.commit()
    conn.close()


def save_exam_id(telegram_id: int, exam_id: str) -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE users SET exam_id = ? WHERE telegram_id = ?", (exam_id, telegram_id))
    conn.commit()
    conn.close()


def get_all_users() -> list[tuple]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT telegram_id, exam_id FROM users WHERE exam_id IS NOT NULL")
    rows = c.fetchall()
    conn.close()
    return rows


def get_total_users() -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    n = c.fetchone()[0]
    conn.close()
    return n


# ── Send results ───────────────────────────────────────────────────────────

def clear_send_results() -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM send_results")
    conn.commit()
    conn.close()


def save_send_result(telegram_id: int, exam_id: str, status: str, msg: str) -> None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO send_results (telegram_id, exam_id, status, message_txt)
        VALUES (?, ?, ?, ?)
    """, (telegram_id, exam_id, status, msg))
    conn.commit()
    conn.close()


def get_send_stats() -> dict:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM send_results WHERE status = 'sent'")
    sent = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM send_results WHERE status = 'not_found'")
    not_found = c.fetchone()[0]
    c.execute("SELECT telegram_id, exam_id, message_txt FROM send_results WHERE status = 'sent' ORDER BY sent_at DESC")
    sent_rows = c.fetchall()
    c.execute("SELECT telegram_id, exam_id, message_txt FROM send_results WHERE status = 'not_found' ORDER BY sent_at DESC")
    not_rows = c.fetchall()
    conn.close()
    return {
        "sent": sent,
        "not_found": not_found,
        "sent_rows": sent_rows,
        "not_rows": not_rows,
    }