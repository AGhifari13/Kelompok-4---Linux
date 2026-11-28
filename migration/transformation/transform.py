"""TAHAP 2 - TRANSFORM: ubah baris relasional (JSON hasil extract) menjadi perintah Redis.

Jalankan:  python transform.py
Masukan:   extraction/output/*.json
Keluaran:  transformation/output/commands.json   (dibaca load_redis.py)
           transformation/output/commands.txt    (bisa dibaca manusia / dijalankan redis-cli)

Rancangan key (lihat target-dbms/structure/key_design.md):
  tanaman:{id}                    HASH
  tanaman:ids                     SET
  tanaman:nama:{nama_huruf_kecil} STRING -> id
  cuaca:{id}                      HASH
  cuaca:wilayah:{id_wilayah}      ZSET   (score = waktu dalam epoch)
  peringatan:{id}                 HASH
  peringatan:wilayah:{id_wilayah} SET
  notifikasi:{id}                 HASH
  notifikasi:pengguna:{id}        ZSET   (score = waktu_kirim dalam epoch)
  notifikasi:unread:{id}          STRING (counter)
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import config
from common import epoch


def baca(tabel):
    with open(os.path.join(config.OUT_EXTRACT, f"{tabel}.json"), encoding="utf-8") as f:
        return json.load(f)


def hset(key, data):
    """HSET key f1 v1 f2 v2 ... ; kolom NULL tidak disimpan (Redis tidak punya NULL)."""
    args = ["HSET", key]
    for field, val in data.items():
        if val is not None:
            args += [field, val]
    return args


def slug(nama):
    return nama.strip().lower().replace(" ", "_")


def bangun_perintah():
    cmds = []
    wilayah = {w["id_wilayah"]: w for w in baca("wilayah")}

    # ---- tanaman: referensi/konfigurasi, dibaca terus-menerus, jarang berubah
    ids = []
    for t in baca("tanaman"):
        key = f"tanaman:{t['id_tanaman']}"
        data = {k: v for k, v in t.items() if k != "id_tanaman"}
        cmds.append(hset(key, data))
        cmds.append(["SET", f"tanaman:nama:{slug(t['nama_tanaman'])}", t["id_tanaman"]])
        ids.append(t["id_tanaman"])
    cmds.append(["SADD", "tanaman:ids", *ids])

    # ---- cuaca: denormalisasi wilayah ke dalam hash + indeks waktu per wilayah
    for c in baca("cuaca"):
        w = wilayah[c["id_wilayah"]]
        key = f"cuaca:{c['id_cuaca']}"
        data = {k: v for k, v in c.items() if k != "id_cuaca"}
        data.update(kecamatan=w["kecamatan"], kabupaten=w["kabupaten"])
        cmds.append(hset(key, data))
        cmds.append(["ZADD", f"cuaca:wilayah:{c['id_wilayah']}",
                     epoch(c["waktu"]), c["id_cuaca"]])

    # ---- peringatan cuaca: hash + himpunan id per wilayah
    for p in baca("peringatan_cuaca"):
        w = wilayah[p["id_wilayah"]]
        key = f"peringatan:{p['id_peringatan']}"
        data = {k: v for k, v in p.items() if k != "id_peringatan"}
        data.update(kecamatan=w["kecamatan"], kabupaten=w["kabupaten"])
        cmds.append(hset(key, data))
        cmds.append(["SADD", f"peringatan:wilayah:{p['id_wilayah']}", p["id_peringatan"]])

    # ---- notifikasi: hash + ZSET per pengguna + counter belum dibaca
    belum_dibaca = defaultdict(int)
    for n in baca("notifikasi"):
        key = f"notifikasi:{n['id_notifikasi']}"
        data = {k: v for k, v in n.items() if k != "id_notifikasi"}
        cmds.append(hset(key, data))
        cmds.append(["ZADD", f"notifikasi:pengguna:{n['id_pengguna']}",
                     epoch(n["waktu_kirim"]), n["id_notifikasi"]])
        belum_dibaca[n["id_pengguna"]] += 1 if n["status_baca"] == "0" else 0
    for uid, jml in sorted(belum_dibaca.items(), key=lambda x: int(x[0])):
        cmds.append(["SET", f"notifikasi:unread:{uid}", str(jml)])

    return [[str(a) for a in c] for c in cmds]


def kutip(arg):
    """Kutip argumen agar valid dipakai redis-cli (escape \\ dan \")."""
    s = arg.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{s}"'


def main():
    os.makedirs(config.OUT_TRANSFORM, exist_ok=True)
    cmds = bangun_perintah()
    with open(os.path.join(config.OUT_TRANSFORM, "commands.json"), "w", encoding="utf-8") as f:
        json.dump(cmds, f, ensure_ascii=False, indent=1)
    with open(os.path.join(config.OUT_TRANSFORM, "commands.txt"), "w", encoding="utf-8") as f:
        for c in cmds:
            f.write(c[0] + " " + " ".join(kutip(a) for a in c[1:]) + "\n")
    per_cmd = defaultdict(int)
    for c in cmds:
        per_cmd[c[0]] += 1
    print(f"Transformasi selesai: {len(cmds)} perintah Redis dibuat")
    for k, v in sorted(per_cmd.items()):
        print(f"  {k:<5} x {v}")
    print("Keluaran: transformation/output/commands.json dan commands.txt")


if __name__ == "__main__":
    main()
