-- =====================================================================
-- File    : mysql/query/query-before.sql
-- Tujuan  : Query awal (SEBELUM optimisasi) + EXPLAIN
-- Proyek  : Sistem informasi cuaca & perubahan iklim bagi petani
-- Database: sdg_rkpl_basdat_db   | Tabel uji: cuaca_uji (salinan cuaca)
-- PENTING : Sesuaikan nama kolom (wilayah_id, tanggal, suhu, curah_hujan,
--           nama_wilayah) dengan struktur tabel proyek kelompok.
-- =====================================================================

USE sdg_rkpl_basdat_db;

-- ---------------------------------------------------------------------
-- Kebutuhan query:
-- Menampilkan data cuaca satu wilayah beserta nama wilayahnya (WHERE+JOIN),
-- dan rekap rata-rata suhu per wilayah pada periode tertentu (agregasi).
-- ---------------------------------------------------------------------

-- QUERY 1 (WHERE + JOIN, memakai SELECT *)
SELECT *
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.wilayah_id = 1;

-- EXPLAIN Query 1
EXPLAIN
SELECT *
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.wilayah_id = 1;

-- QUERY 2 (WHERE + JOIN + agregasi)
SELECT
    w.nama_wilayah,
    COUNT(*)       AS total_data,
    AVG(c.suhu)    AS rata_suhu
FROM cuaca_uji c
JOIN wilayah w
    ON c.wilayah_id = w.wilayah_id
WHERE c.tanggal >= '2025-01-01'
GROUP BY w.nama_wilayah;

-- EXPLAIN Query 2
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

-- (Opsional) Waktu aktual, jika versi MySQL mendukung EXPLAIN ANALYZE
-- EXPLAIN ANALYZE
-- SELECT * FROM cuaca_uji c JOIN wilayah w ON c.wilayah_id = w.wilayah_id
-- WHERE c.wilayah_id = 1;

-- Catat dari hasil EXPLAIN: type, possible_keys, key, rows, Extra
-- Yang diharapkan sebelum indeks: type = ALL (full table scan), key = NULL
