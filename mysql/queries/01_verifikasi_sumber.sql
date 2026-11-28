-- Jalankan setelah dump di-import. Setiap query = 1 screenshot bukti (lihat README).
USE sdg_rkpl_basdat_db;

-- Q1. Daftar tabel
SHOW TABLES;

-- Q2. Jumlah baris tiap tabel sumber
SELECT 'tanaman' AS tabel, COUNT(*) AS jumlah FROM tanaman
UNION ALL SELECT 'cuaca', COUNT(*) FROM cuaca
UNION ALL SELECT 'peringatan_cuaca', COUNT(*) FROM peringatan_cuaca
UNION ALL SELECT 'notifikasi', COUNT(*) FROM notifikasi
UNION ALL SELECT 'wilayah', COUNT(*) FROM wilayah;

-- Q3. Isi tabel tanaman (tanpa kolom JSON agar muat di layar)
SELECT id_tanaman, nama_tanaman, masa_tanam_hari, curah_hujan_min, curah_hujan_maks, suhu_min, suhu_maks
FROM tanaman;

-- Q4. Kolom JSON syarat_tambahan milik Cabai Rawit
SELECT nama_tanaman, syarat_tambahan FROM tanaman WHERE id_tanaman = 4;

-- Q5. Cuaca wilayah Dolopo (butuh JOIN di MySQL; di Redis cukup 1 key)
SELECT c.id_cuaca, w.kecamatan, c.waktu, c.jenis_data, c.suhu, c.curah_hujan, c.kondisi
FROM cuaca c JOIN wilayah w ON w.id_wilayah = c.id_wilayah
WHERE c.id_wilayah = 1 ORDER BY c.waktu;

-- Q6. Peringatan wilayah Saradan
SELECT p.id_peringatan, w.kecamatan, p.jenis_peringatan, p.tingkat, p.waktu_mulai, p.waktu_berakhir
FROM peringatan_cuaca p JOIN wilayah w ON w.id_wilayah = p.id_wilayah
WHERE p.id_wilayah = 5;

-- Q7. Notifikasi belum dibaca per pengguna
SELECT id_pengguna, COUNT(*) AS belum_dibaca
FROM notifikasi WHERE status_baca = 0 GROUP BY id_pengguna ORDER BY id_pengguna;
