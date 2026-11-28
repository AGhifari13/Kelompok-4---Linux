# Modul 13 — Migrasi Sebagian Data MySQL ke Redis (Key-Value Store)

Proyek: **SDG RKPL + Basdat** (cuaca, peringatan, notifikasi, rekomendasi tanam di wilayah Madiun dan sekitarnya)
DBMS sumber: **MySQL 8.4** | DBMS tujuan: **Redis** (Key-Value Store)

> **Status pengujian (baca dulu, supaya laporanmu jujur).**
> Redis 7.0.15 sudah dijalankan sungguhan dan seluruh output Redis di dokumen ini adalah hasil eksekusi nyata
> terhadap data dumpmu: 60 perintah dimuat, 55 key terbentuk, 182 atribut dibandingkan, 0 beda.
> Server MySQL tidak ada di lingkungan pengujian ini dan `pymysql`/`redis-py` tidak bisa dipasang,
> jadi script diuji dengan pengganti kecil kedua library itu yang membaca dumpmu. Artinya:
> (1) hasil query MySQL di `evidence/hasil_diharapkan_mysql.txt` dihitung dari isi dump, bukan dari server MySQL,
> (2) kode yang memanggil `pymysql` dan `redis-py` asli belum pernah dijalankan di sini.
> **Screenshot di laporan harus dari komputermu sendiri**, jadi tinggal samakan dengan angka di sini.
> Jika ada selisih, lihat bagian Troubleshooting.

---

## Daftar isi
1. Gambaran: apa yang dimigrasikan dan kenapa
2. Persiapan alat
3. Langkah A: MySQL dulu (import dan verifikasi)
4. Aktivitas 1: keputusan migrasi
5. Aktivitas 2: pemetaan model data
6. Aktivitas 3: migrasi (extract, transform, load)
7. Aktivitas 4: CRUD dan pengujian workload
8. Aktivitas 5: validasi dan Git
9. Daftar lengkap screenshot untuk laporan
10. Troubleshooting

Lembar kerja A–F dan jawaban post-test yang sudah terisi ada di **`LAPORAN_LEMBAR_KERJA_TERISI.md`**.

---

## 1. Gambaran: apa yang dimigrasikan dan kenapa

Redis adalah Key-Value Store yang berjalan di RAM. Kekuatannya: ambil data lewat key dengan sangat cepat.
Kelemahannya: tidak ada JOIN dan tidak ada `WHERE` atas atribut. Jadi hanya data dengan pola
**"diambil berdasarkan key/id, sering dibaca, jarang berubah atau butuh counter"** yang layak dipindah.

| Tabel MySQL | Keputusan | Alasan |
| --- | --- | --- |
| `tanaman` (6 baris) | **Pindah** | Data referensi/konfigurasi, dibaca terus oleh logika rekomendasi, diambil per id atau per nama |
| `cuaca` (10) | **Pindah** | Dibaca berdasarkan wilayah + rentang waktu, "data terbaru wilayah X" |
| `peringatan_cuaca` (5) | **Pindah** | Dibaca per wilayah saat notifikasi dikirim, harus cepat |
| `notifikasi` (6) | **Pindah** | Inbox per pengguna + counter "belum dibaca" yang naik-turun |
| `wilayah` (10) | Tetap di MySQL (hanya dibaca saat transform) | Data master; nama kecamatan/kabupaten disalin ke hash Redis |
| `pengguna` | **Tetap di MySQL** | Ada `kata_sandi`, email UNIQUE, butuh constraint |
| `lahan`, `rekomendasi` | **Tetap di MySQL** | Relasional (FK ke pengguna/wilayah/tanaman), butuh JOIN dan integritas |

MySQL tetap menjadi sumber kebenaran. Redis berperan sebagai lapisan baca cepat (Polyglot Persistence).

---

## 2. Persiapan alat

| Alat | Versi yang diuji | Cek |
| --- | --- | --- |
| MySQL | 8.4 (dumpmu dibuat di 8.4.3) | `mysql --version` |
| Redis | 7.0.15 | `redis-server --version` |
| Python | 3.9 ke atas | `python --version` |
| Git | bebas | `git --version` |

**Memasang Redis**
- Linux/WSL2 (Ubuntu): `sudo apt update && sudo apt install redis-server -y && sudo service redis-server start`
- Windows tanpa WSL: Docker Desktop, lalu `docker run -d --name redis-praktikum -p 6379:6379 redis:7`
  (`redis-cli` ada di dalam kontainer: `docker exec -it redis-praktikum redis-cli`)
- macOS: `brew install redis && brew services start redis`

**Memasang library Python** (di folder repo):
```
pip install -r requirements.txt
```

**Cek Redis hidup:**
```
redis-cli ping
```
Harus menjawab `PONG`.

> **Screenshot S01-S03** (lihat bagian 9): versi MySQL, versi Redis + `PONG`, versi Python + `pip list`.

---

## 3. Langkah A: MySQL dulu (import dan verifikasi)

### 3.1 Buat database dan import dump

Nama database di komentar dumpmu tertulis `sdg_rkpl+basdat_db` (ada tanda `+`), sedangkan nama file memakai garis bawah.
Dump **tidak berisi** `CREATE DATABASE`, jadi database dibuat dulu. Dokumen ini memakai nama **`sdg_rkpl_basdat_db`**
(tanpa `+`, supaya tidak perlu backtick di mana-mana). Kalau databasemu sudah bernama lain, ubah `MYSQL_DB` di `migration/config.py`
atau set environment variable `MYSQL_DB`.

**Cara 1: command line (CMD/Terminal)**
```
mysql -u root -p -e "CREATE DATABASE sdg_rkpl_basdat_db CHARACTER SET utf8mb4;"
mysql -u root -p sdg_rkpl_basdat_db < mysql/source-schema-and-data/sdg_rkpl_basdat_db.sql
```
(PowerShell tidak mendukung `<`. Pakai CMD, atau di dalam klien `mysql`: `USE sdg_rkpl_basdat_db; SOURCE mysql/source-schema-and-data/sdg_rkpl_basdat_db.sql;`)

**Cara 2: phpMyAdmin** — buat database `sdg_rkpl_basdat_db` (collation `utf8mb4_0900_ai_ci`), pilih database itu,
tab **Import**, pilih file `.sql`, klik **Import**. Harus muncul pesan hijau *Import has been successfully finished*.

Jika error `Unknown collation: 'utf8mb4_0900_ai_ci'`, servermu MariaDB (mis. bawaan XAMPP). Pakai MySQL 8, atau ganti
semua `utf8mb4_0900_ai_ci` di file dump menjadi `utf8mb4_general_ci` lalu import ulang.

> **Screenshot S04**: hasil import berhasil.

### 3.2 Verifikasi data sumber

Buka klien MySQL, lalu jalankan isi `mysql/queries/01_verifikasi_sumber.sql` satu per satu
(`mysql -u root -p sdg_rkpl_basdat_db`).

Hasil yang harus kamu dapat (angka dihitung dari dumpmu; tampilan lengkap ada di `evidence/hasil_diharapkan_mysql.txt`):

**Q1 `SHOW TABLES;`** → 8 tabel: `cuaca, lahan, notifikasi, pengguna, peringatan_cuaca, rekomendasi, tanaman, wilayah`

**Q2 jumlah baris tabel yang akan dimigrasikan**
```
+------------------+--------+
| tabel            | jumlah |
+------------------+--------+
| tanaman          |      6 |
| cuaca            |     10 |
| peringatan_cuaca |      5 |
| notifikasi       |      6 |
| wilayah          |     10 |
+------------------+--------+
```
**Q3 tanaman**: 6 baris (Padi, Jagung, Kedelai, Cabai Rawit, Bawang Merah, Tebu).

**Q4 kolom JSON**: Cabai Rawit punya `syarat_tambahan` bersarang (`kebutuhan_pupuk`, `rentan_hama`). Ini contoh data semi-terstruktur
yang di Redis disimpan sebagai satu string JSON. (MySQL boleh menampilkan urutan kunci JSON yang berbeda dari dump; itu normal.)

**Q5 cuaca Dolopo** → 3 baris (id 1, 2, 7). Di MySQL butuh `JOIN wilayah`, di Redis nanti cukup satu key.

**Q6 peringatan Saradan** → 1 baris (id 3, Banjir, Awas).

**Q7 belum dibaca** → pengguna 1, 2, 6, 9 masing-masing 1 (pengguna 7 = 0).

> **Screenshot S05-S09**: Q1, Q2, Q3, Q4, Q5.

---

## 4. Aktivitas 1: keputusan migrasi (±25 menit)

Isi **Lembar keputusan migrasi** (versi terisi ada di `LAPORAN_LEMBAR_KERJA_TERISI.md`, bagian 4):

| Pertanyaan | Jawaban |
| --- | --- |
| Masalah yang diselesaikan | Pengecekan cuaca, peringatan, notifikasi, dan syarat tanaman dibaca berulang oleh banyak pengguna; di MySQL tiap baca butuh query + JOIN, padahal polanya selalu "ambil berdasarkan id/wilayah/pengguna" |
| Data yang dimigrasikan | `tanaman`, `cuaca`, `peringatan_cuaca`, `notifikasi` (27 baris) |
| Mengapa dipilih | Pola akses berbasis key, sering dibaca, jarang diubah (tanaman, cuaca, peringatan), dan counter yang naik-turun (notifikasi belum dibaca) |
| Keunggulan Redis | Akses O(1) lewat key di RAM, struktur bawaan (HASH, SET, ZSET), TTL otomatis, INCR/DECR atomik |
| Trade-off | Tidak ada JOIN dan WHERE atribut, data di RAM (perlu persistensi), perlu menjaga sinkron dengan MySQL, index dibuat manual |
| Tetap di MySQL | `pengguna`, `lahan`, `rekomendasi`, `wilayah`, serta salinan induk keempat tabel yang dimigrasikan |

---

## 5. Aktivitas 2: pemetaan model data (±25 menit)

Rancangan lengkap ada di `target-dbms/structure/key_design.md`. Ringkasnya:

| MySQL | Redis | Transformasi |
| --- | --- | --- |
| baris `tanaman` | `HASH tanaman:{id}` | kolom → field, `id_tanaman` pindah jadi bagian nama key, JSON → string |
| baris `tanaman` | `SET tanaman:ids`, `STRING tanaman:nama:{nama}` | index buatan untuk daftar dan cari-lewat-nama |
| baris `cuaca` | `HASH cuaca:{id}` | + `kecamatan`, `kabupaten` dari `wilayah` (menggantikan JOIN) |
| `cuaca.waktu` + `id_wilayah` | `ZSET cuaca:wilayah:{id_wilayah}` | score = epoch UTC, member = id_cuaca → query rentang waktu |
| baris `peringatan_cuaca` | `HASH peringatan:{id}` + `SET peringatan:wilayah:{id_wilayah}` | + `kecamatan`, `kabupaten`; FK `id_wilayah` jadi nama key set |
| baris `notifikasi` | `HASH notifikasi:{id}` + `ZSET notifikasi:pengguna:{id}` | FK `id_pengguna` jadi nama key ZSET |
| `COUNT(status_baca=0)` | `STRING notifikasi:unread:{id}` | nilai turunan disimpan sebagai counter |
| Primary key | bagian dari nama key | `id_cuaca = 7` → `cuaca:7` |
| Foreign key | tidak ada constraint | direpresentasikan lewat set/zset; integritas dijaga aplikasi |
| Kolom NULL | field tidak dibuat | `syarat_tambahan` NULL pada tanaman 3, 5, 6 |
| DECIMAL / DATETIME / DATE | string | `26.00` tetap `"26.00"`, `2026-11-08 07:00:00` tetap teks |

Tidak dimigrasikan: `pengguna` (termasuk `kata_sandi`), `lahan`, `rekomendasi`, dan baris uji (`id_pengguna` 20/21, `id_lahan` 200/201, `id_rekomendasi` 2000).

---

## 6. Aktivitas 3: migrasi data awal (±30 menit)

Alur: **MySQL → (extract) JSON → (transform) perintah Redis → (load) Redis**.
Semua dijalankan dari folder `migration/`. Koneksi diatur di `migration/config.py`
(default: MySQL `root` tanpa password di `127.0.0.1:3306`, Redis `127.0.0.1:6379`). Kalau MySQL-mu pakai password:
```
set MYSQL_PASSWORD=passwordmu          (Windows CMD)
export MYSQL_PASSWORD=passwordmu       (Linux/macOS)
```

### 6.1 Extract

```
cd migration/extraction
python extract_mysql.py
```
Hasil yang diharapkan (baris pertama menyesuaikan konfigurasimu):
```
  tanaman              6 baris -> extraction/output/tanaman.json
  cuaca               10 baris -> extraction/output/cuaca.json
  peringatan_cuaca     5 baris -> extraction/output/peringatan_cuaca.json
  notifikasi           6 baris -> extraction/output/notifikasi.json
  wilayah             10 baris -> extraction/output/wilayah.json
SELESAI: 37 baris diekspor ke JSON.
```
(37 = 27 baris yang dimigrasikan + 10 baris `wilayah` untuk rujukan.)
Buka `extraction/output/tanaman.json`: Padi harus berisi `"curah_hujan_min": "100.00"` dan `syarat_tambahan` berupa teks JSON.

> **Screenshot S10-S12**: struktur folder, output extract, isi `tanaman.json`.

### 6.2 Transform

```
cd ../transformation
python transform.py
```
Hasil:
```
Transformasi selesai: 60 perintah Redis dibuat
  HSET  x 27
  SADD  x 6
  SET   x 11
  ZADD  x 16
```
Buka `transformation/output/commands.txt`; baris pertama:
`HSET "tanaman:1" "nama_tanaman" "Padi" "masa_tanam_hari" "120" ...`

> **Screenshot S13-S14**: output transform, cuplikan `commands.txt`.

### 6.3 Load

```
cd ../loading
python load_redis.py --flush
```
Hasil:
```
Terhubung ke Redis 127.0.0.1:6379 db=0
FLUSHDB dijalankan (DB Redis dikosongkan).
Key sebelum load : 0
Perintah dikirim : 60
Balasan diterima : 60
Key sesudah load : 55
```
`--flush` mengosongkan DB Redis nomor 0. Jangan pakai kalau Redis-mu berisi data lain.
Cara alternatif tanpa Python (hasilnya sama, 55 key): `redis-cli < migration/transformation/output/commands.txt`.

Lihat struktur yang terbentuk (`redis-cli`, lalu ketik satu per satu; file: `target-dbms/structure/inspect_structure.redis`):
```
127.0.0.1:6379> DBSIZE
(integer) 55
127.0.0.1:6379> TYPE tanaman:1
hash
127.0.0.1:6379> TYPE tanaman:ids
set
127.0.0.1:6379> TYPE cuaca:wilayah:1
zset
127.0.0.1:6379> TYPE notifikasi:unread:1
string
127.0.0.1:6379> HLEN tanaman:1
(integer) 7
127.0.0.1:6379> SCARD tanaman:ids
(integer) 6
127.0.0.1:6379> ZCARD cuaca:wilayah:1
(integer) 3
```
Perhatikan: urutan hasil `SCAN` dan urutan field `HGETALL` bisa berbeda dari contoh di sini. Redis tidak menjamin urutan itu, jadi bukan kesalahan.

> **Screenshot S15-S16**: output load, `DBSIZE` + `TYPE`.

---

## 7. Aktivitas 4: CRUD dan pengujian workload (±40 menit)

Buka `redis-cli` dan ketik perintah satu per satu agar prompt `127.0.0.1:6379>` ikut terlihat di screenshot.
Transkrip lengkap hasil eksekusi nyata: `evidence/transkrip_workload.txt` dan `evidence/transkrip_crud.txt`.

### 7.1 Pengujian workload (alasan migrasi: akses berdasarkan key)

**W1. Ambil konfigurasi satu tanaman lewat key** (S17)
```
HGETALL tanaman:1
HGET tanaman:1 curah_hujan_maks
```
→ `"300.00"`, dan `nama_tanaman` = `"Padi"`, `masa_tanam_hari` = `"120"`.

**W2. Cari id lewat nama, lalu ambil data** (S18)
```
GET tanaman:nama:cabai_rawit
HGETALL tanaman:4
```
→ `"4"`, lalu hash Cabai Rawit lengkap dengan `syarat_tambahan` (JSON).

**W3. Cuaca wilayah 1 (Dolopo)** (S19)
```
ZRANGE cuaca:wilayah:1 0 -1 WITHSCORES
ZRANGEBYSCORE cuaca:wilayah:1 1794096000 1794182399
ZREVRANGE cuaca:wilayah:1 0 0
HGETALL cuaca:7
```
→ ketiga id (`1`, `2`, `7`) dengan skor `1794121200`, `1794146400`, `1794236400`.
Rentang `1794096000`–`1794182399` adalah seluruh 8 Nov 2026 (UTC) → hanya id `1` dan `2`.
`ZREVRANGE ... 0 0` → data terbaru = id `7` (prakiraan 9 Nov 15:00, hujan lebat, 40 mm), dan `HGETALL cuaca:7` sudah memuat `kecamatan = Dolopo` tanpa JOIN.
Ini workload yang di MySQL butuh `JOIN wilayah` + `ORDER BY waktu`.

**W4. Peringatan wilayah 5 (Saradan)** (S20)
```
SMEMBERS peringatan:wilayah:5
HGETALL peringatan:3
```
→ `"3"`, lalu Banjir, tingkat Awas, 12 Nov 06:00 sampai 13 Nov 18:00.

**W5. Notifikasi pengguna 1** (S21)
```
ZREVRANGE notifikasi:pengguna:1 0 -1 WITHSCORES
GET notifikasi:unread:1
HGETALL notifikasi:6
```
→ id `6` (18:30) lebih baru dari id `1` (18:00), counter `"1"`.

**W6. Daftar semua tanaman** (S22)
```
SMEMBERS tanaman:ids
```
→ `1` sampai `6`.

### 7.2 CRUD

**Create** (S23)
```
HSET tanaman:7 nama_tanaman "Kacang Tanah" masa_tanam_hari 95 curah_hujan_min 50.00 curah_hujan_maks 150.00 suhu_min 20.00 suhu_maks 33.00
SADD tanaman:ids 7
SET tanaman:nama:kacang_tanah 7
SET session:user_1 "token_abc123_aktif" EX 1800
TTL session:user_1
```
→ `(integer) 6`, `(integer) 1`, `OK`, `OK`, `(integer) 1800`.
(`session:user_1` adalah data baru untuk memperlihatkan kekuatan Key-Value: masa berlaku otomatis. Datanya tidak berasal dari MySQL.)

**Read** (S24)
```
HGETALL tanaman:7
GET tanaman:nama:kacang_tanah
SISMEMBER tanaman:ids 7
GET session:user_1
```

**Update** (S25)
```
HSET tanaman:7 curah_hujan_maks 180.00
HGET tanaman:7 curah_hujan_maks
GET notifikasi:unread:1
MULTI
HSET notifikasi:1 status_baca 1
DECR notifikasi:unread:1
EXEC
GET notifikasi:unread:1
```
→ `HSET` mengembalikan `(integer) 0` (field sudah ada, jadi **diperbarui**, bukan ditambah), `"180.00"`, counter `"1"`
lalu setelah `EXEC` menjadi `"0"`. `MULTI/EXEC` membuat dua perubahan terjadi bersama (transaksi sederhana Redis).

**Delete** (S26)
```
DEL tanaman:7
SREM tanaman:ids 7
DEL tanaman:nama:kacang_tanah
EXISTS tanaman:7
```
→ `(integer) 1`, `(integer) 1`, `(integer) 1`, `(integer) 0`.

**Kedaluwarsa otomatis** (S27)
```
SET session:demo "sementara" EX 3
TTL session:demo
```
Tunggu 4 detik, lalu:
```
GET session:demo
TTL session:demo
```
→ `(nil)` dan `(integer) -2` (key sudah hilang sendiri).

**Pulihkan keadaan awal** supaya validasi tetap cocok dengan MySQL:
```
DEL session:user_1
HSET notifikasi:1 status_baca 0
INCR notifikasi:unread:1
DBSIZE
```
→ `(integer) 55`.

Seluruh urutan CRUD juga ada di `target-dbms/crud/crud_demo.redis`.

### 7.3 Keterbatasan yang harus dijelaskan di laporan

Redis tidak bisa menjawab "tanaman mana yang `suhu_min` di bawah 20?" dengan satu perintah. Tidak ada `WHERE` atas atribut dan tidak ada JOIN. Pertanyaan
seperti itu harus tetap ke MySQL, atau dibuatkan index manual (ZSET/SET) yang harus kamu rawat sendiri. Itulah alasan `pengguna`, `lahan`, dan `rekomendasi` tidak dipindah.
`UPDATE` pada Redis juga bukan perintah terpisah: `HSET` (menimpa field), `INCR/DECR`, atau `SET`.

---

## 8. Aktivitas 5: validasi dan dokumentasi (±30 menit)

```
cd migration
python validate.py
```
Hasil nyata pada data ini:
```
Tabel MySQL        Baris  Key Redis  Atribut dicek  Beda  Status
------------------------------------------------------------------
tanaman                6          6             42     0  OK
cuaca                 10         10             80     0  OK
peringatan_cuaca       5          5             30     0  OK
notifikasi             6          6             30     0  OK

Counter notifikasi belum dibaca
id_pengguna   MySQL  Redis  Status
1                 1      1  OK
2                 1      1  OK
6                 1      1  OK
7                 0      0  OK
9                 1      1  OK

HASIL VALIDASI: SEMUA SESUAI
```
Script ini membaca langsung dari MySQL dan Redis, lalu membandingkan setiap kolom (182 atribut) dan 5 counter.
Jalankan sekali setelah load (S28) dan sekali lagi setelah CRUD dipulihkan (S29).

**Git** (S30):
```
git init
git add .
git commit -m "Modul 13: migrasi MySQL ke Redis"
git remote add origin <url-repo-kelompok>
git push -u origin main
```

---

## 9. Daftar lengkap screenshot untuk laporan

Simpan di `evidence/screenshots/` dengan nama `S01_....png` dst. Setiap screenshot harus memperlihatkan **perintah dan hasilnya**
(jangan hanya hasilnya), dan sebaiknya ada nama/NIM atau waktu sistem terlihat bila dosen memintanya.

| No | Yang di-screenshot | Perintah / layar | Yang harus terlihat | Masuk bagian laporan |
| --- | --- | --- | --- | --- |
| S01 | Versi MySQL | `mysql --version` atau `SELECT VERSION();` | Versi 8.x | A. Identitas (versi DBMS sumber) |
| S02 | Versi Redis dan hidup | `redis-server --version` dan `redis-cli ping` | Versi, `PONG` | A. Identitas (versi DBMS tujuan) |
| S03 | Versi Python dan library | `python --version`, `pip list` (pymysql, redis) | Ketiganya terpasang | A. Identitas |
| S04 | Import dump berhasil | phpMyAdmin / `mysql < file.sql` tanpa error | Pesan sukses | Langkah A |
| S05 | Daftar tabel | `SHOW TABLES;` | 8 tabel | Langkah A / D |
| S06 | Jumlah baris sumber | Query Q2 | 6 / 10 / 5 / 6 / 10 | D. Hasil Migrasi (jumlah data sumber) |
| S07 | Isi tabel tanaman | Query Q3 | 6 baris | C. Pemetaan (struktur sumber) |
| S08 | Kolom JSON | Query Q4 | `syarat_tambahan` Cabai Rawit | C. Pemetaan (atribut yang diubah) |
| S09 | Query JOIN di MySQL | Query Q5 | 3 baris cuaca Dolopo | B. Analisis (alasan: JOIN diganti denormalisasi) |
| S10 | Struktur repository | `tree` atau Explorer | Folder `mysql, migration, target-dbms, evidence` + README | Dokumentasi |
| S11 | Output extract | `python extract_mysql.py` | 5 tabel dan "37 baris" | D. Hasil Migrasi |
| S12 | Isi file hasil extract | Buka `tanaman.json` | Padi, nilai `"100.00"`, JSON | C. Pemetaan |
| S13 | Output transform | `python transform.py` | "60 perintah", HSET 27 / SADD 6 / SET 11 / ZADD 16 | C. Pemetaan (transformasi) |
| S14 | Cuplikan perintah Redis | Buka `commands.txt` | Beberapa baris HSET/ZADD | C. Pemetaan |
| S15 | Output load | `python load_redis.py --flush` | Key sebelum 0, sesudah 55 | D. Hasil Migrasi (jumlah berhasil) |
| S16 | Struktur Redis | `DBSIZE`, `TYPE ...`, `HLEN`, `SCARD`, `ZCARD` | 55, hash/set/zset/string | C. Pemetaan (struktur tujuan) |
| S17 | Workload W1 | `HGETALL tanaman:1`, `HGET ...` | Data Padi | E. Pengujian (Read, workload) |
| S18 | Workload W2 | `GET tanaman:nama:cabai_rawit`, `HGETALL tanaman:4` | id 4 dan hash | E. Pengujian |
| S19 | Workload W3 (rentang waktu) | `ZRANGE`, `ZRANGEBYSCORE`, `ZREVRANGE`, `HGETALL cuaca:7` | Skor, id 1 dan 2, id 7 | E. Pengujian (query sesuai workload) |
| S20 | Workload W4 | `SMEMBERS peringatan:wilayah:5`, `HGETALL peringatan:3` | Banjir / Awas | E. Pengujian |
| S21 | Workload W5 | `ZREVRANGE notifikasi:pengguna:1 ...`, `GET notifikasi:unread:1` | id 6 lalu 1, counter 1 | E. Pengujian |
| S22 | Workload W6 | `SMEMBERS tanaman:ids` | 1 sampai 6 | E. Pengujian |
| S23 | CREATE | `HSET tanaman:7 ...`, `SADD`, `SET`, `SET ... EX`, `TTL` | Balasan 6, 1, OK, OK, 1800 | E. Pengujian (Create) |
| S24 | READ | `HGETALL tanaman:7`, `GET`, `SISMEMBER`, `GET session:user_1` | Data Kacang Tanah | E. Pengujian (Read) |
| S25 | UPDATE | `HSET ... 180.00`, `HGET`, `MULTI/EXEC` + `GET notifikasi:unread:1` | 180.00; counter 1 → 0 | E. Pengujian (Update) |
| S26 | DELETE | `DEL`, `SREM`, `EXISTS tanaman:7` | `(integer) 0` | E. Pengujian (Delete) |
| S27 | TTL kedaluwarsa | `SET ... EX 3`, `TTL`, tunggu, `GET` | `(nil)`, `-2` | E. Pengujian / F. Trade-off |
| S28 | Validasi lengkap | `python validate.py` | Semua OK, "SEMUA SESUAI" | D. Hasil Migrasi (status), Aktivitas 5 |
| S29 | Validasi ulang setelah CRUD | `python validate.py` | Tetap "SEMUA SESUAI" | Aktivitas 5 (uji ulang) |
| S30 | Repository Git | halaman repo atau `git log --oneline` | Script + README ter-commit | Aktivitas 5 (langkah 6) |
| S31 | (Opsional, nilai tambah) | `redis-benchmark -t get,hset -n 10000 -q` | Angka requests/detik | F. Trade-off (keunggulan kecepatan) |

Catatan: angka benchmark di S31 bergantung mesinmu, jangan disalin dari mana pun, ambil dari layarmu sendiri.

---

## 10. Troubleshooting

| Gejala | Penyebab | Solusi |
| --- | --- | --- |
| `Unknown collation: 'utf8mb4_0900_ai_ci'` saat import | Server MariaDB | Pakai MySQL 8, atau ganti collation menjadi `utf8mb4_general_ci` di file dump |
| `'cryptography' package is required for sha256_password or caching_sha2_password` | MySQL 8 + pymysql | `pip install cryptography` |
| `Access denied for user 'root'` | Password salah/ada | Set `MYSQL_PASSWORD` (lihat bagian 6) |
| `Unknown database 'sdg_rkpl_basdat_db'` | Database belum dibuat atau namanya beda | Buat database (bagian 3.1) atau set `MYSQL_DB` |
| `ConnectionRefusedError` ke port 6379 | Redis belum jalan | Jalankan Redis (bagian 2), cek `redis-cli ping` |
| Jumlah key bukan 55 | DB Redis berisi data lain / lupa `--flush` | `python load_redis.py --flush` (hanya jika DB Redis memang boleh dikosongkan) |
| `validate.py` menampilkan `GAGAL` setelah CRUD | Data demo belum dipulihkan | Jalankan blok "Pulihkan keadaan awal" (bagian 7.2), atau load ulang dengan `--flush` |
| Urutan `HGETALL`/`SCAN` beda dengan contoh | Redis tidak menjamin urutan | Normal, bukan kesalahan |
| `redis-cli: command not found` di Windows | Tidak ada `redis-cli` di PATH | Pakai Docker (`docker exec -it redis-praktikum redis-cli`) atau WSL2 |
