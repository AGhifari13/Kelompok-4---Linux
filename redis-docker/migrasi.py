import os
import pymysql
import redis

mysql = pymysql.connect(
    host=os.environ["MYSQL_HOST"],
    port=int(os.environ.get("MYSQL_PORT", 3306)),
    user=os.environ["MYSQL_USER"],
    password=os.environ["MYSQL_PASSWORD"],
    database=os.environ["MYSQL_DB"],
    cursorclass=pymysql.cursors.DictCursor,
)
r = redis.Redis(host=os.environ["REDIS_HOST"], port=6379, decode_responses=True)

TABEL = ["cuaca", "lahan", "notifikasi", "pengguna",
         "peringatan_cuaca", "rekomendasi", "tanaman", "wilayah"]

with mysql.cursor() as cur:
    for tabel in TABEL:
        cur.execute(f"SHOW KEYS FROM {tabel} WHERE Key_name = 'PRIMARY'")
        pk = cur.fetchone()["Column_name"]

        cur.execute(f"SELECT * FROM {tabel}")
        rows = cur.fetchall()

        for row in rows:
            data = {k: ("" if v is None else str(v)) for k, v in row.items()}
            r.hset(f"{tabel}:{row[pk]}", mapping=data)
            r.sadd(f"{tabel}:ids", row[pk])

        print(f"{tabel}: {len(rows)} baris dipindahkan")

print("Selesai. Total key di Redis:", r.dbsize())
mysql.close()