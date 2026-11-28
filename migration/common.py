"""Fungsi bantu bersama untuk extract / transform / validate."""
import json
from datetime import date, datetime
from decimal import Decimal


def norm(v):
    """Ubah nilai dari MySQL menjadi string yang stabil (atau None jika NULL).

    Decimal  -> '26.00'            (angka desimal tidak berubah jadi 26.0)
    datetime -> '2026-11-08 07:00:00'
    date     -> '2026-11-15'
    dict/list (kolom JSON) -> teks JSON
    """
    if v is None:
        return None
    if isinstance(v, Decimal):
        return str(v)
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, (bytes, bytearray)):
        return bytes(v).decode("utf-8")
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def norm_row(row):
    return {k: norm(v) for k, v in row.items()}


def epoch(waktu_str):
    """'2026-11-08 07:00:00' -> detik sejak 1970 (dianggap UTC, sesuai dump: time_zone +00:00)."""
    from datetime import timezone
    dt = datetime.strptime(waktu_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())
