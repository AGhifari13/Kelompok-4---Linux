# Analisis Performa Query dan Trade-Off DBMS

**Mata Kuliah:** Praktik Basis Data (RPL24108) — Pertemuan 14
**Proyek:** Sistem Informasi Cuaca dan Perubahan Iklim bagi Petani
**DBMS utama:** MySQL/MariaDB (database `sdg_rkpl_basdat_db`)
**DBMS tambahan:** Redis (Key-Value Store, dijalankan melalui Docker)

> Isi bagian bertanda `[ISI]` dengan hasil EXPLAIN dan pengujian kelompok.

---

## 1. Analisis Query

| Komponen | Keterangan |
| --- | --- |
| Kebutuhan query | Menampilkan data cuaca per wilayah dan rekap rata-rata suhu per wilayah pada periode tertentu |
| Tabel yang diuji | `cuaca_uji` (salinan `cuaca`, ± 160.000 baris) JOIN `wilayah` |
| Query awal | Lihat `mysql/query/query-before.sql` |
| Hasil EXPLAIN | [ISI: ringkas type, key, rows, Extra] |
| Permasalahan yang ditemukan | Tanpa indeks, tabel dibaca penuh (full table scan); `SELECT *` mengambil seluruh kolom |
| Strategi optimisasi | Memilih kolom yang diperlukan; indeks `wilayah_id` dan indeks komposit `(tanggal, wilayah_id)` |

## 2. Perbandingan Optimisasi (Query 1: WHERE + JOIN)

| Indikator | Sebelum | Sesudah |
| --- | --- | --- |
| Query | `SELECT *` + JOIN, `WHERE wilayah_id = 1` | Kolom dipilih eksplisit + JOIN, `WHERE wilayah_id = 1` |
| Access type | [ISI, mis. ALL] | [ISI, mis. ref] |
| Indeks digunakan | [ISI, mis. NULL] | [ISI, mis. idx_cuaca_uji_wilayah] |
| Estimasi rows | [ISI] | [ISI] |
| Extra | [ISI] | [ISI] |
| Waktu aktual (jika diuji) | [ISI atau "tidak diuji"] | [ISI atau "tidak diuji"] |
| Kesimpulan | [ISI] | |

## 3. Perbandingan Optimisasi (Query 2: Agregasi)

| Indikator | Sebelum | Sesudah |
| --- | --- | --- |
| Access type | [ISI] | [ISI] |
| Indeks digunakan | [ISI] | [ISI, mis. idx_cuaca_uji_tanggal_wilayah] |
| Estimasi rows | [ISI] | [ISI] |
| Extra | [ISI] | [ISI] |
| Kesimpulan | [ISI] | |

**Catatan interpretasi.** `EXPLAIN` menampilkan rencana dan estimasi, bukan waktu aktual. Nilai `rows` adalah perkiraan. Hasil dipengaruhi ukuran data, statistik tabel, cache, dan kondisi perangkat. Karena itu kesimpulan tidak ditarik hanya dari selisih `rows`.

**Biaya indeks.** Indeks memakai ruang penyimpanan tambahan (lihat query ukuran di `index-optimization.sql`: data [ISI] MB, indeks [ISI] MB) dan menambah pekerjaan saat INSERT, UPDATE, dan DELETE. Pada data cuaca yang terus bertambah, hal ini perlu dipertimbangkan.

## 4. Pengujian Transaksi

| Skenario | Operasi | Kondisi Akhir | Bukti |
| --- | --- | --- | --- |
| Transaksi berhasil | UPDATE + COMMIT | Perubahan tersimpan | `evidence/transaction/` |
| Transaksi dibatalkan | UPDATE + ROLLBACK | Data kembali ke kondisi awal | `evidence/transaction/` |
| Beberapa operasi | 3 UPDATE + COMMIT | Seluruh perubahan tersimpan | `evidence/transaction/` |
| Transaksi dengan kesalahan | UPDATE berhasil, UPDATE kedua gagal, ROLLBACK | Seluruh perubahan dibatalkan | `evidence/transaction/` |

Transaksi memakai tabel InnoDB `cuaca_trx` agar `COMMIT` dan `ROLLBACK` berperilaku sesuai prinsip ACID. Prinsip yang ditunjukkan: **Atomicity** (semua atau tidak sama sekali) dan **Durability** (perubahan yang di-commit tetap tersimpan).

---

## 5. Evaluasi DBMS Tambahan (Redis)

| Aspek | Hasil Analisis |
| --- | --- |
| Workload yang ditangani | Data yang sering dibaca dan cepat berubah: `cuaca` (kondisi terkini), `peringatan_cuaca`, dan `notifikasi`, disimpan sebagai Hash dengan key `<tabel>:<id>` |
| Keunggulan DBMS | Akses berdasarkan key sangat cepat (in-memory); cocok untuk cache dan data yang dibaca berulang oleh aplikasi; mendukung TTL untuk data sementara |
| Keterbatasan DBMS | Tidak mendukung JOIN dan query kompleks seperti SQL; tidak ada skema relasional dan constraint foreign key; data berukuran besar membebani memori; pencarian selain berdasarkan key perlu struktur tambahan |
| Data yang tetap di MySQL | `pengguna`, `wilayah`, `lahan`, `tanaman`, `rekomendasi`, serta data historis `cuaca` sebagai sumber utama |
| Alasan pembagian data | Data master dan relasional memerlukan integritas, JOIN, dan transaksi ACID sehingga tetap di MySQL. Data akses cepat dan sering dibaca dipindahkan ke Redis agar beban baca pada MySQL berkurang |

### Jawaban pertanyaan aktivitas analisis

1. **Workload yang paling sesuai:** pembacaan cepat berdasarkan key untuk kondisi cuaca terkini, peringatan, dan notifikasi bagi petani.
2. **Kelebihan dibanding MySQL:** latensi baca lebih rendah untuk akses berdasarkan key, dan TTL bawaan untuk data yang cepat kedaluwarsa.
3. **Keterbatasan:** tidak ada JOIN/agregasi relasional, tidak ada constraint relasi, dan kapasitas dibatasi memori.
4. **Mengapa sebagian data tetap di MySQL:** data master (pengguna, wilayah, lahan, tanaman) saling berelasi dan harus konsisten, sehingga memerlukan foreign key, JOIN, dan transaksi ACID.
5. **Pembagian tanggung jawab:** MySQL sebagai *system of record* (penyimpanan utama dan transaksi); Redis sebagai lapisan akses cepat untuk data tertentu hasil migrasi.

> Sesuaikan butir di atas dengan hasil migrasi Pertemuan 13 kelompok (mis. jumlah key, struktur Hash, hasil validasi).

---

## 6. Kesimpulan

[ISI: 3–5 kalimat. Contoh poin: indeks mengubah akses dari full table scan menjadi pencarian berindeks; transaksi menjaga konsistensi lewat COMMIT/ROLLBACK; pembagian MySQL–Redis didasarkan pada karakteristik workload.]
