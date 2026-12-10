
import mysql.connector
import redis
from datetime import date, datetime, time, timedelta
from decimal import Decimal

# ====== KONFIGURASI ======
MYSQL_CFG = dict(
    host="localhost",
    port=3306,
    user="root",
    password="",
    database="sdg_rkpl_basdat_db",
)
REDIS_CFG = dict(host="localhost", port=6379, db=0, decode_responses=True)

TABEL = ["cuaca", "lahan", "notifikasi", "pengguna",
         "peringatan_cuaca", "rekomendasi", "tanaman", "wilayah"]


def ke_string(nilai):
    """Redis Hash hanya menyimpan string, jadi semua tipe diubah dulu."""
    if nilai is None:
        return ""                       # NULL disimpan sebagai string kosong
    if isinstance(nilai, (datetime, date, time)):
        return nilai.isoformat()
    if isinstance(nilai, timedelta):
        return str(nilai)
    if isinstance(nilai, Decimal):
        return str(nilai)
    if isinstance(nilai, bytes):
        return nilai.decode("utf-8", errors="ignore")
    return str(nilai)


def ambil_primary_key(cur, tabel):
    cur.execute(
        """
        SELECT COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
          AND CONSTRAINT_NAME = 'PRIMARY'
        ORDER BY ORDINAL_POSITION
        """,
        (MYSQL_CFG["database"], tabel),
    )
    return [row[0] for row in cur.fetchall()]


def main():
    db = mysql.connector.connect(**MYSQL_CFG)
    r = redis.Redis(**REDIS_CFG)
    r.ping()
    print("Koneksi MySQL dan Redis berhasil.\n")

    total = 0
    for tabel in TABEL:
        cur = db.cursor()
        pk_cols = ambil_primary_key(cur, tabel)
        cur.close()

        cur = db.cursor(dictionary=True)
        cur.execute(f"SELECT * FROM `{tabel}`")
        rows = cur.fetchall()
        cur.close()

        # bersihkan hasil migrasi lama agar tidak dobel
        r.delete(f"idx:{tabel}")

        pipe = r.pipeline(transaction=False)
        for i, row in enumerate(rows, start=1):
            if pk_cols:
                id_baris = ":".join(ke_string(row[c]) for c in pk_cols)
            else:
                id_baris = str(i)       # tabel tanpa PK: pakai nomor urut
            key = f"{tabel}:{id_baris}"
            data = {k: ke_string(v) for k, v in row.items()}
            pipe.delete(key)
            pipe.hset(key, mapping=data)
            pipe.sadd(f"idx:{tabel}", id_baris)
        pipe.execute()

        print(f"[OK] {tabel:<18} -> {len(rows)} baris dimigrasi")
        total += len(rows)

    print(f"\nSelesai. Total {total} baris masuk ke Redis.")
    db.close()


if __name__ == "__main__":
    main()
