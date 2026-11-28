"""TAHAP 3 - LOAD: kirim perintah hasil transform ke Redis.

Jalankan:  python load_redis.py            (tambah data, aman diulang)
           python load_redis.py --flush    (kosongkan DB Redis terpilih dulu)
Butuh:     pip install redis
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import redis

import config


def main():
    flush = "--flush" in sys.argv
    with open(os.path.join(config.OUT_TRANSFORM, "commands.json"), encoding="utf-8") as f:
        cmds = json.load(f)

    r = redis.Redis(**config.REDIS)
    r.ping()
    print(f"Terhubung ke Redis {config.REDIS['host']}:{config.REDIS['port']} db={config.REDIS['db']}")

    if flush:
        r.flushdb()
        print("FLUSHDB dijalankan (DB Redis dikosongkan).")
    print(f"Key sebelum load : {r.dbsize()}")

    pipe = r.pipeline(transaction=False)          # kirim semua perintah sekaligus (cepat)
    for c in cmds:
        pipe.execute_command(*c)
    hasil = pipe.execute()

    print(f"Perintah dikirim : {len(cmds)}")
    print(f"Balasan diterima : {len(hasil)}")
    print(f"Key sesudah load : {r.dbsize()}")


if __name__ == "__main__":
    main()
