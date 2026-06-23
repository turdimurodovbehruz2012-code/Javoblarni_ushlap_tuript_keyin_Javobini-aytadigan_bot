"""
Excel fayldan ma'lumot o'qish moduli.

Kutilayotgan ustunlar (nomi muhim emas, quyidagi kalit so'zlar orqali aniqlanadi):
  ID        — id, raqam, kod, №, student, talaba
  Maktab    — maktab, school, ijod
  Sinf      — sinf, class
  1-bosqich — 1-bosqich, bosqich1, stage1
  2-bosqich — 2-bosqich, bosqich2, stage2
  3-bosqich — 3-bosqich, bosqich3, stage3
  Jami      — jami, total, yig'indi, summa
  O'tish bali — o'tish, passing, minimal
"""

import os
import openpyxl
from config import EXCEL_FILE


def _find_col(headers: list[str], keywords: list[str]) -> int | None:
    """Sarlavhalar ichidan kalit so'z bilan mos ustunni topadi."""
    for i, h in enumerate(headers):
        hl = h.lower().replace(" ", "").replace("_", "").replace("-", "").replace("'", "").replace("ʼ", "")
        for kw in keywords:
            kw_clean = kw.lower().replace(" ", "").replace("_", "").replace("-", "")
            if kw_clean in hl:
                return i
    return None


def load_excel(filepath: str = None) -> dict[str, dict]:
    """
    Excel faylni o'qib, {exam_id: {...ma'lumotlar...}} lug'atini qaytaradi.
    Fayl mavjud bo'lmasa bo'sh lug'at qaytaradi.
    """
    path = filepath or EXCEL_FILE
    if not os.path.exists(path):
        return {}

    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        return {}

    headers = [str(h).strip() if h is not None else "" for h in rows[0]]

    # Ustun indekslarini topish
    col_id     = _find_col(headers, ["id", "raqam", "kod", "№", "no", "student", "talaba"])
    col_maktab = _find_col(headers, ["maktab", "school", "ijod", "nomi"])
    col_sinf   = _find_col(headers, ["sinf", "class"])
    col_b1     = _find_col(headers, ["1bosqich", "bosqich1", "stage1", "1chi", "birinchi"])
    col_b2     = _find_col(headers, ["2bosqich", "bosqich2", "stage2", "2chi", "ikkinchi"])
    col_b3     = _find_col(headers, ["3bosqich", "bosqich3", "stage3", "3chi", "uchinchi"])
    col_jami   = _find_col(headers, ["jami", "total", "yigindi", "summa", "umumiy"])

    # Agar ID ustuni topilmasa — birinchi ustun
    if col_id is None:
        col_id = 0

    def cell(row, col):
        if col is None or col >= len(row):
            return None
        v = row[col]
        return str(v).strip() if v is not None else None

    def to_float(val):
        if val is None:
            return None
        try:
            return float(str(val).replace(",", "."))
        except Exception:
            return None

    data: dict[str, dict] = {}
    for row in rows[1:]:
        if not row or all(v is None for v in row):
            continue
        exam_id = cell(row, col_id)
        if not exam_id or exam_id.lower() == "none":
            continue

        b1 = to_float(cell(row, col_b1))
        b2 = to_float(cell(row, col_b2))
        b3 = to_float(cell(row, col_b3))
        jami = to_float(cell(row, col_jami))

        # Jami avtomatik hisoblash (agar ustun yo'q bo'lsa)
        if jami is None and any(x is not None for x in [b1, b2, b3]):
            jami = sum(x for x in [b1, b2, b3] if x is not None)

        data[exam_id] = {
            "exam_id": exam_id,
            "maktab":  cell(row, col_maktab) or "Noma'lum maktab",
            "sinf":    cell(row, col_sinf)   or "—",
            "b1":      b1,
            "b2":      b2,
            "b3":      b3,
            "jami":    jami,
        }

    return data


def excel_exists() -> bool:
    return os.path.exists(EXCEL_FILE)
