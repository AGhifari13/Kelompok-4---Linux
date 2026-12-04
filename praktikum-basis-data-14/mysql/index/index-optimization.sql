-- =====================================================================
-- File    : mysql/index/index-optimization.sql
-- Tujuan  : Membuat indeks untuk optimisasi query pada cuaca_uji
-- Urutan  : Jalankan SETELAH query-before.sql (hasil EXPLAIN awal sudah
--           di-screenshot), lalu jalankan query-after.sql.
-- =====================================================================

USE sdg_rkpl_basdat_db;

-- 1. Indeks untuk filter wilayah (Query 1) dan JOIN ke tabel wilayah
CREATE INDEX idx_cuaca_uji_wilayah
    ON cuaca_uji (wilayah_id);

-- 2. Indeks untuk filter rentang tanggal + kolom penghubung (Query 2)
CREATE INDEX idx_cuaca_uji_tanggal_wilayah
    ON cuaca_uji (tanggal, wilayah_id);

-- 3. Perbarui statistik tabel agar optimizer memakai estimasi terbaru
ANALYZE TABLE cuaca_uji;

-- 4. Verifikasi indeks yang terbentuk
SHOW INDEX FROM cuaca_uji;

-- 5. Cek ukuran data dan indeks (bukti bahwa indeks memakai ruang tambahan)
SELECT
    table_name,
    ROUND(data_length  / 1024 / 1024, 2) AS data_mb,
    ROUND(index_length / 1024 / 1024, 2) AS index_mb
FROM information_schema.tables
WHERE table_schema = 'sdg_rkpl_basdat_db'
  AND table_name   = 'cuaca_uji';

-- ---------------------------------------------------------------------
-- (Opsional) Kembalikan ke kondisi awal untuk mengulang pengujian:
-- DROP INDEX idx_cuaca_uji_wilayah         ON cuaca_uji;
-- DROP INDEX idx_cuaca_uji_tanggal_wilayah ON cuaca_uji;
-- ---------------------------------------------------------------------
