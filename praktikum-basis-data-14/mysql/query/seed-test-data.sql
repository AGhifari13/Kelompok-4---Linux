-- =====================================================================
-- File    : mysql/query/seed-test-data.sql  (FILE TAMBAHAN - jalankan PERTAMA)
-- Tujuan  : Membuat data uji agar perbedaan EXPLAIN terlihat jelas.
-- Catatan : Tabel asli proyek TIDAK diubah. Data uji dibuat di tabel salinan
--           cuaca_uji (tanpa indeks) dengan cara menggandakan isi tabel cuaca.
--           Cara ini tidak bergantung pada nama kolom, jadi aman dipakai.
-- =====================================================================

USE sdg_rkpl_basdat_db;

-- 1. Salinan tabel cuaca (CREATE TABLE ... AS SELECT tidak menyalin indeks)
DROP TABLE IF EXISTS cuaca_uji;
CREATE TABLE cuaca_uji ENGINE = InnoDB AS
SELECT * FROM cuaca;

-- 2. Gandakan data 14 kali (setiap putaran = jumlah baris x 2)
--    Contoh: 10 baris awal -> sekitar 160.000 baris.
--    Di DBeaver jalankan seluruh script dengan Alt+X (Execute script).
DROP PROCEDURE IF EXISTS gandakan_cuaca_uji;
DELIMITER $$
CREATE PROCEDURE gandakan_cuaca_uji()
BEGIN
    DECLARE i INT DEFAULT 0;
    WHILE i < 14 DO
        INSERT INTO cuaca_uji SELECT * FROM cuaca_uji;
        SET i = i + 1;
    END WHILE;
END$$
DELIMITER ;

CALL gandakan_cuaca_uji();
DROP PROCEDURE gandakan_cuaca_uji;

-- 3. Verifikasi jumlah baris
SELECT COUNT(*) AS total_baris_uji FROM cuaca_uji;

-- 4. Perbarui statistik tabel agar optimizer punya estimasi yang akurat
ANALYZE TABLE cuaca_uji;

-- 5. Pastikan belum ada indeks selain (mungkin) tidak ada sama sekali
SHOW INDEX FROM cuaca_uji;
