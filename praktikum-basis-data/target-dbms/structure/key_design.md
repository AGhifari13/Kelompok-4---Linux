# Rancangan Key Redis (Key-Value Store)

Konvensi: `entitas:id` atau `entitas:indeks:nilai`, dipisah titik dua. Semua nilai disimpan sebagai string
(angka DECIMAL disimpan apa adanya, mis. `"26.00"`, supaya tidak berubah jadi `26.0`).

| Key | Tipe | Isi | Dipakai untuk |
| --- | --- | --- | --- |
| `tanaman:{id}` | HASH | nama_tanaman, masa_tanam_hari, curah_hujan_min/maks, suhu_min/maks, syarat_tambahan (teks JSON, hanya jika tidak NULL) | Konfigurasi/referensi tanaman, dibaca sering |
| `tanaman:ids` | SET | himpunan id tanaman | Daftar semua tanaman tanpa scan |
| `tanaman:nama:{nama_kecil}` | STRING | id tanaman | Cari id dari nama (index buatan) |
| `cuaca:{id}` | HASH | id_wilayah, waktu, jenis_data, suhu, kelembapan, curah_hujan, kecepatan_angin, kondisi, **kecamatan, kabupaten** (denormalisasi dari `wilayah`) | Satu catatan cuaca |
| `cuaca:wilayah:{id_wilayah}` | ZSET | member = id_cuaca, score = waktu (epoch detik, UTC) | Cuaca per wilayah, rentang waktu, data terbaru |
| `peringatan:{id}` | HASH | id_wilayah, jenis_peringatan, tingkat, deskripsi, waktu_mulai, waktu_berakhir, **kecamatan, kabupaten** | Satu peringatan |
| `peringatan:wilayah:{id_wilayah}` | SET | id_peringatan | Peringatan milik satu wilayah |
| `notifikasi:{id}` | HASH | id_pengguna, id_peringatan, isi_pesan, waktu_kirim, status_baca | Satu notifikasi |
| `notifikasi:pengguna:{id_pengguna}` | ZSET | member = id_notifikasi, score = waktu_kirim (epoch) | Inbox pengguna, terbaru dulu |
| `notifikasi:unread:{id_pengguna}` | STRING | angka (counter) | Badge "belum dibaca", naik/turun atomik (INCR/DECR) |

Hitungan setelah migrasi data awal: **27 hash** (6 tanaman + 10 cuaca + 5 peringatan + 6 notifikasi)
+ **28 key pendukung** (1 + 6 indeks tanaman, 6 ZSET cuaca, 5 SET peringatan, 5 ZSET notifikasi, 5 counter) = **55 key**.

Aturan khusus:
- Kolom `NULL` tidak disimpan sebagai field (Redis tidak punya NULL). Dalam data ini: `tanaman.syarat_tambahan` pada id 3, 5, 6.
- `waktu` MySQL bertipe DATETIME tanpa zona; skor ZSET menganggapnya UTC (sesuai `SET time_zone = "+00:00"` pada dump).
- Tidak memakai `EXPIREAT` untuk peringatan: seluruh jendela waktunya (9-14 Nov 2026) sudah lewat, data akan langsung terhapus.
  Pada sistem nyata, peringatan baru ditulis dengan `EXPIREAT waktu_berakhir`.
