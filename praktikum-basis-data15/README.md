# Praktikum Basis Data - Modul 15: Proyek Perancangan Basis Data

Sistem informasi perubahan iklim dan cuaca bagi petani.
Migrasi sebagian data dari **MySQL** ke **Redis** dan pembuktian operasi CRUD pada Redis.

## Identitas Kelompok
**Kelompok 4** - Program Studi Teknologi Rekayasa Perangkat Lunak, Jurusan Teknik, Politeknik Negeri Madiun (2026)

| NIM | Nama |
| --- | --- |
| 264311065 | Cornelia Nasywa Puji Agustin |
| 264311075 | Muhammad Ahnaf Ghifari |
| 264311079 | Neisya Grazia Aulia Firdianty |

Repositori: https://github.com/AGhifari13/Kelompok-4---Linux/tree/main/praktikum-basis-data-15

## Proses Bisnis
1. Data cuaca (observasi dan prakiraan) dicatat per wilayah.
2. Bila kondisi cuaca membahayakan, diterbitkan peringatan cuaca.
3. Notifikasi dikirim kepada petani yang lahannya berada di wilayah terkait.
4. Berdasarkan data cuaca, lahan, dan tanaman, sistem menyusun rekomendasi tanam.

Proses yang menuntut JOIN, agregasi, dan transaksi tetap dikelola MySQL. Data yang sering dibaca berdasarkan key dipindahkan ke Redis.

## Lingkungan
| Komponen | Keterangan |
| --- | --- |
| DBMS sumber | MySQL 8.4.3 (Laragon), dikelola dengan DBeaver dan terminal mysql |
| DBMS tujuan migrasi | Redis 8.12.0 di Docker Desktop (port 6379), diakses lewat Redis Insight (http://localhost:5540) |
| Model data di Redis | Key-Value Store, hash per baris dengan format key `tabel:id` (contoh `cuaca:10`) |
| Data yang dimigrasikan | Tabel `cuaca`, `peringatan_cuaca`, dan `notifikasi` (Modul 13) |

## Rancangan
Rancangan lengkap ada di `design/rancangan_basis_data.png`.

| No. | Proses Bisnis | Tabel MySQL | Struktur di Redis |
| --- | --- | --- | --- |
| 1 | Pemantauan data cuaca per wilayah | `cuaca`, `wilayah` | Hash `cuaca:<id_cuaca>` (id_cuaca, id_wilayah, waktu, jenis_data, suhu, kelembapan, curah_hujan, kecepatan_angin, kondisi) |
| 2 | Penerbitan peringatan cuaca | `peringatan_cuaca` | Hash `peringatan_cuaca:<id>` dengan masa berlaku (TTL) |
| 3 | Pengiriman notifikasi kepada petani | `notifikasi` (tabel pengguna tetap di MySQL) | Hash `notifikasi:<id_notifikasi>` dan key `notifikasi:unread` untuk notifikasi belum dibaca |
| 4 | Pengelolaan lahan dan rekomendasi tanam | `lahan`, `tanaman`, `rekomendasi` | Tidak dimigrasikan, tetap di MySQL karena membutuhkan JOIN dan constraint |

Catatan desain:
- Di MySQL, relasi dijaga oleh `PRIMARY KEY` dan `FOREIGN KEY` (contoh: `cuaca.id_wilayah` merujuk ke `wilayah.id_wilayah`).
- Redis tidak memiliki foreign key dan JOIN, sehingga keterhubungan dipertahankan lewat field `id_wilayah` di dalam hash. Nama kecamatan dan kabupaten dicari di tabel `wilayah` pada MySQL bila diperlukan.
- Setiap hash memiliki satu key unik `tabel:id` yang berasal dari PRIMARY KEY baris MySQL.
- Seluruh nilai di Redis disimpan sebagai string.
- MySQL adalah sumber kebenaran. Perubahan data oleh aplikasi diterapkan ke Redis setelah `COMMIT` di MySQL berhasil.

## Struktur Repositori
```
praktikum-basis-data-15/
├── README.md
├── design/
│   └── rancangan_basis_data.png
├── mysql/
│   ├── 01_ddl.sql
│   └── 02_data_uji.sql
├── target-db/
│   ├── 01_migrasi_redis.(redis | sh | py)
│   └── 02_crud_redis.redis
├── evidence/
│   ├── gambar1_docker_redis.png
│   ├── gambar3_select.png
│   ├── gambar4_insert.png
│   ├── gambar5_update.png
│   └── gambar6_delete_verifikasi.png
└── docs/
    ├── lembar_kerja_modul_15.md
    └── Laporan_Modul_15_revisi.docx
```

## Cara Menjalankan
1. **MySQL**: jalankan skrip struktur dan data uji.
   ```
   mysql -u root -p < mysql/01_ddl.sql
   mysql -u root -p < mysql/02_data_uji.sql
   ```
2. **Redis**: pastikan container Redis aktif di Docker Desktop (port 6379), lalu buka Redis Insight di http://localhost:5540.
3. **Migrasi**: jalankan skrip di `target-db/01_migrasi_redis.*` untuk memindahkan tabel `cuaca`, `peringatan_cuaca`, dan `notifikasi` menjadi hash Redis.
4. **CRUD**: jalankan perintah pada `target-db/02_crud_redis.redis` lewat Redis Insight (Workbench) atau `redis-cli`.

## Unjuk Kerja CRUD pada Redis
Pengujian memakai key uji `cuaca:9001` agar data hasil migrasi (`cuaca:1` sampai `cuaca:10`, `peringatan_cuaca:*`, `notifikasi:*`) tidak berubah. Setelah pengujian, key uji dihapus.

| Operasi | Perintah Redis | Hasil | Bukti |
| --- | --- | --- | --- |
| SELECT | `HGETALL cuaca:10`, `HMGET cuaca:10 suhu kelembapan kondisi id_wilayah`, `SCAN 0 MATCH cuaca:* COUNT 100` | Seluruh field `cuaca:10` tampil, `HMGET` menampilkan 4 field, `SCAN` menampilkan key `cuaca:*` hasil migrasi | `evidence/gambar3_select.png` |
| INSERT | `HSET cuaca:9001 id_cuaca 9001 id_wilayah 9 waktu 2026-12-10T10:00:00 jenis_data observasi suhu 27.50 kelembapan 85.00 curah_hujan 12.00 kecepatan_angin 8.00 kondisi "hujan ringan"` lalu `HGETALL cuaca:9001` | `HSET` mengembalikan 9 (sembilan field baru) | `evidence/gambar4_insert.png` |
| UPDATE | `HSET cuaca:9001 suhu 29.00 kondisi "cerah berawan"` lalu `HMGET cuaca:9001 suhu kondisi` | `HSET` mengembalikan 0 (field sudah ada, hanya diperbarui) | `evidence/gambar5_update.png` |
| DELETE | `DEL cuaca:9001`, `EXISTS cuaca:9001`, `HGETALL cuaca:9001`, `EXISTS cuaca:10` | `DEL` = 1, `EXISTS cuaca:9001` = 0, `HGETALL` kosong, `EXISTS cuaca:10` = 1 (data migrasi aman) | `evidence/gambar6_delete_verifikasi.png` |

Padanan SQL dan Redis:

| SQL (MySQL) | Redis |
| --- | --- |
| `SELECT ... WHERE` | `HGETALL`, `HMGET`, `SCAN` |
| `INSERT INTO ... VALUES` | `HSET` pada key baru |
| `UPDATE ... SET ... WHERE` | `HSET` pada field yang sudah ada |
| `DELETE FROM ... WHERE` | `DEL` |

Bukti lingkungan: `evidence/gambar1_docker_redis.png` (container Redis dan Redis Insight berjalan di Docker).

## Kesimpulan Singkat
Pemantauan cuaca, peringatan, dan notifikasi diwujudkan sebagai tabel di MySQL dan hash `tabel:id` di Redis. Lahan, tanaman, dan rekomendasi tetap di MySQL karena membutuhkan JOIN dan constraint. Redis cocok untuk akses cepat berdasarkan key, sedangkan MySQL tetap menjadi sumber kebenaran untuk data relasional, query kompleks, dan transaksi.
