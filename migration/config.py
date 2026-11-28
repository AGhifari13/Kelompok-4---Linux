"""Konfigurasi koneksi. Ubah nilai default di sini, atau set environment variable.

Contoh (Windows CMD):   set MYSQL_PASSWORD=rahasia
Contoh (Linux/macOS):   export MYSQL_PASSWORD=rahasia
"""
import os

MYSQL = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),          # XAMPP default: kosong
    "database": os.getenv("MYSQL_DB", "sdg_rkpl_basdat_db"),
    "charset": "utf8mb4",
}

REDIS = {
    "host": os.getenv("REDIS_HOST", "127.0.0.1"),
    "port": int(os.getenv("REDIS_PORT", "6379")),
    "db": int(os.getenv("REDIS_DB", "0")),
    "decode_responses": True,   # balasan Redis dibaca sebagai str, bukan bytes
}

# Tabel MySQL yang DIAMBIL untuk migrasi (kunci = nama tabel, nilai = primary key)
# 'wilayah' hanya dipakai sebagai tabel rujukan (denormalisasi), tidak dimigrasikan sebagai key sendiri.
TABEL_SUMBER = {
    "tanaman": "id_tanaman",
    "cuaca": "id_cuaca",
    "peringatan_cuaca": "id_peringatan",
    "notifikasi": "id_notifikasi",
    "wilayah": "id_wilayah",
}

# Folder keluaran (relatif terhadap file config.py)
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_EXTRACT = os.path.join(BASE, "extraction", "output")
OUT_TRANSFORM = os.path.join(BASE, "transformation", "output")
