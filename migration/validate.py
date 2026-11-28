"""TAHAP 5 - VALIDASI: bandingkan MySQL (sumber) dengan Redis (tujuan).

Jalankan:  python validate.py
Butuh:     pip install pymysql redis
Pemeriksaan:
  1. Jumlah baris MySQL  vs  jumlah key hash di Redis
  2. Setiap kolom setiap baris (non-NULL) sama persis dengan field hash di Redis
  3. Kolom NULL memang tidak ada di Redis
  4. Counter notifikasi:unread sesuai COUNT(status_baca = 0) di MySQL
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pymysql
import pymysql.cursors
import redis

import config
from common import norm_row

# tabel MySQL -> (awalan key Redis, primary key)
PEMETAAN = {
    "tanaman": ("tanaman", "id_tanaman"),
    "cuaca": ("cuaca", "id_cuaca"),
    "peringatan_cuaca": ("peringatan", "id_peringatan"),
    "notifikasi": ("notifikasi", "id_notifikasi"),
}
# field tambahan hasil denormalisasi, tidak ada di tabel sumber
FIELD_TAMBAHAN = {"cuaca": {"kecamatan", "kabupaten"}, "peringatan_cuaca": {"kecamatan", "kabupaten"}}


def main():
    my = pymysql.connect(cursorclass=pymysql.cursors.DictCursor, **config.MYSQL)
    rd = redis.Redis(**config.REDIS)
    gagal = 0

    print(f"{'Tabel MySQL':<18}{'Baris':>6}{'Key Redis':>11}{'Atribut dicek':>15}{'Beda':>6}  Status")
    print("-" * 66)
    with my.cursor() as cur:
        for tabel, (awalan, pk) in PEMETAAN.items():
            cur.execute(f"SELECT * FROM {tabel} ORDER BY {pk}")
            rows = [norm_row(r) for r in cur.fetchall()]

            # key hash bentuk <awalan>:<angka>  (key indeks seperti tanaman:ids / tanaman:nama:x dikecualikan)
            keys = [k for k in rd.scan_iter(match=f"{awalan}:*")
                    if k.split(":", 1)[1].isdigit()]

            dicek = beda = 0
            for row in rows:
                h = rd.hgetall(f"{awalan}:{row[pk]}")
                for kolom, nilai in row.items():
                    if kolom == pk:
                        continue
                    dicek += 1
                    if nilai is None:
                        if kolom in h:
                            beda += 1
                            print(f"  BEDA {awalan}:{row[pk]}.{kolom}: NULL di MySQL, ada di Redis")
                    elif h.get(kolom) != nilai:
                        beda += 1
                        print(f"  BEDA {awalan}:{row[pk]}.{kolom}: MySQL={nilai!r} Redis={h.get(kolom)!r}")
            ok = (len(rows) == len(keys)) and beda == 0
            gagal += 0 if ok else 1
            print(f"{tabel:<18}{len(rows):>6}{len(keys):>11}{dicek:>15}{beda:>6}  {'OK' if ok else 'GAGAL'}")

        # counter belum dibaca
        cur.execute("SELECT id_pengguna, COUNT(*) AS jml FROM notifikasi "
                    "WHERE status_baca = 0 GROUP BY id_pengguna")
        mysql_unread = {str(r["id_pengguna"]): r["jml"] for r in cur.fetchall()}
        cur.execute("SELECT DISTINCT id_pengguna FROM notifikasi ORDER BY id_pengguna")
        print("\nCounter notifikasi belum dibaca")
        print(f"{'id_pengguna':<13}{'MySQL':>6}{'Redis':>7}  Status")
        for r in cur.fetchall():
            uid = str(r["id_pengguna"])
            m = mysql_unread.get(uid, 0)
            v = int(rd.get(f"notifikasi:unread:{uid}") or -1)
            ok = m == v
            gagal += 0 if ok else 1
            print(f"{uid:<13}{m:>6}{v:>7}  {'OK' if ok else 'GAGAL'}")

    my.close()
    print("\nHASIL VALIDASI:", "SEMUA SESUAI" if gagal == 0 else f"{gagal} pemeriksaan GAGAL")
    sys.exit(0 if gagal == 0 else 1)


if __name__ == "__main__":
    main()
