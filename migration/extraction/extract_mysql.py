"""TAHAP 1 - EXTRACT: ambil data terpilih dari MySQL, simpan sebagai JSON.

Jalankan:  python extract_mysql.py
Keluaran:  extraction/output/<tabel>.json  (satu file per tabel)
Butuh:     pip install pymysql
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pymysql
import pymysql.cursors

import config
from common import norm_row


def main():
    os.makedirs(config.OUT_EXTRACT, exist_ok=True)
    conn = pymysql.connect(cursorclass=pymysql.cursors.DictCursor, **config.MYSQL)
    print(f"Terhubung ke MySQL: {config.MYSQL['host']}:{config.MYSQL['port']} "
          f"db={config.MYSQL['database']}")
    total = 0
    try:
        with conn.cursor() as cur:
            for tabel, pk in config.TABEL_SUMBER.items():
                cur.execute(f"SELECT * FROM {tabel} ORDER BY {pk}")
                rows = [norm_row(r) for r in cur.fetchall()]
                path = os.path.join(config.OUT_EXTRACT, f"{tabel}.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(rows, f, ensure_ascii=False, indent=2)
                total += len(rows)
                print(f"  {tabel:<18} {len(rows):>3} baris -> {os.path.relpath(path, config.BASE)}")
    finally:
        conn.close()
    print(f"SELESAI: {total} baris diekspor ke JSON.")


if __name__ == "__main__":
    main()
