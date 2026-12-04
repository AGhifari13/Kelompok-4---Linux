-- =====================================================================
-- File    : mysql/query/query-after.sql
-- Tujuan  : Query SETELAH optimisasi (kolom dipilih + indeks sudah dibuat)
-- Syarat  : Jalankan dulu mysql/index/index-optimization.sql
-- PENTING : Sesuaikan nama kolom dengan struktur tabel proyek.
-- =====================================================================

USE sdg_rkpl_basdat_db;

-- QUERY 1 (perbaikan: tanpa SELECT *, hanya kolom yang diperlukan)
SELECT
    c.cuaca_id,
    c.wilayah_id,
    c.tanggal,
    c.suhu,
    w.nama_wilayah
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.wilayah_id = 1;

-- EXPLAIN Query 1 (setelah)
EXPLAIN
SELECT
    c.cuaca_id,
    c.wilayah_id,
    c.tanggal,
    c.suhu,
    w.nama_wilayah
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.wilayah_id = 1;

-- QUERY 2 (agregasi; memanfaatkan indeks idx_cuaca_uji_tanggal_wilayah)
SELECT
    w.nama_wilayah,
    COUNT(*)       AS total_data,
    AVG(c.suhu)    AS rata_suhu
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.tanggal >= '2025-01-01'
GROUP BY w.nama_wilayah;

-- EXPLAIN Query 2 (setelah)
EXPLAIN
SELECT
    w.nama_wilayah,
    COUNT(*)       AS total_data,
    AVG(c.suhu)    AS rata_suhu
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.tanggal >= '2025-01-01'
GROUP BY w.nama_wilayah;

-- (Opsional) Waktu aktual
-- EXPLAIN ANALYZE
-- SELECT c.cuaca_id, c.wilayah_id, c.tanggal, c.suhu, w.nama_wilayah
-- FROM cuaca_uji c JOIN wilayah w ON c.wilayah_id = w.wilayah_id
-- WHERE c.wilayah_id = 1;

-- Bandingkan dengan query-before.sql: type, key, rows, Extra.
-- Jangan menyimpulkan "lebih cepat" hanya dari rows; sertakan konteks
-- (ukuran data, statistik tabel, cache).
