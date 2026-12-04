# Praktikum Basis Data — Pertemuan 14

**Optimisasi Query, Transaksi, dan Evaluasi Jenis Basis Data**
Mata Kuliah: Praktik Basis Data (RPL24108)

## Identitas Kelompok

| Komponen | Keterangan |
| --- | --- |
| Nama kelompok | Linux |
| Anggota |  1. Cornelia Nasywa Puji Agustin (264311065)
2. Muhammad Ahnaf Ghifari (264311075) 
3. Neisya Grazia Aulia Firdianty (264311079)|
| Nama proyek | Sistem Informasi Cuaca dan Perubahan Iklim bagi Petani |
| DBMS utama | MySQL/MariaDB (`sdg_rkpl_basdat_db`) |
| DBMS tambahan | Redis (Docker) |
| Bagian proyek yang diuji | Tabel `cuaca` dan `wilayah` (query WHERE, JOIN, agregasi) |

## Struktur Repository

```
praktikum-basis-data/
├── mysql/
│   ├── query/
│   │   ├── seed-test-data.sql      # data uji (tabel salinan cuaca_uji)
│   │   ├── query-before.sql        # query awal + EXPLAIN
│   │   └── query-after.sql         # query optimisasi + EXPLAIN
│   ├── index/
│   │   └── index-optimization.sql  # pembuatan indeks
│   └── transaction/
│       └── transaction-test.sql    # COMMIT, ROLLBACK, multi-operasi, error
├── evidence/
│   ├── explain-before/             # screenshot EXPLAIN sebelum
│   ├── explain-after/              # screenshot EXPLAIN sesudah
│   └── transaction/                # screenshot pengujian transaksi
├── analysis/
│   └── performance-and-tradeoff.md # tabel perbandingan + trade-off DBMS
└── README.md
```

## Urutan Menjalankan

1. `mysql/query/seed-test-data.sql` — membuat `cuaca_uji` (± 160.000 baris).
2. `mysql/query/query-before.sql` — jalankan query + EXPLAIN, **screenshot** ke `evidence/explain-before/`.
3. `mysql/index/index-optimization.sql` — buat indeks.
4. `mysql/query/query-after.sql` — jalankan query + EXPLAIN, **screenshot** ke `evidence/explain-after/`.
5. `mysql/transaction/transaction-test.sql` — jalankan per skenario, **screenshot** ke `evidence/transaction/`.
6. Lengkapi `analysis/performance-and-tradeoff.md`.

## Catatan

- Tabel asli proyek tidak diubah; pengujian memakai tabel salinan `cuaca_uji` dan `cuaca_trx`.
- Semua tabel uji memakai engine InnoDB agar mendukung transaksi.
- Nama kolom pada script (`wilayah_id`, `tanggal`, `suhu`, dst.) disesuaikan dengan struktur tabel proyek.
- Hasil EXPLAIN bersifat estimasi dan dipengaruhi ukuran data, statistik tabel, serta cache.
