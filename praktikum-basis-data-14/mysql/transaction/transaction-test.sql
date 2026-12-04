-- =====================================================================
-- File    : mysql/transaction/transaction-test.sql
-- Tujuan  : Pengujian transaksi (COMMIT, ROLLBACK, multi-operasi, error)
-- Catatan : Memakai tabel salinan cuaca_trx (InnoDB) agar data proyek asli
--           tidak berubah. Sesuaikan kolom (cuaca_id, suhu, kelembaban).
-- Tips    : Di DBeaver, ubah mode ke "Manual commit" atau jalankan seluruh
--           blok transaksi dalam SATU sesi/script (Alt+X) agar
--           START TRANSACTION, COMMIT, dan ROLLBACK berada di koneksi yang sama.
-- =====================================================================

USE sdg_rkpl_basdat_db;

-- ---------------------------------------------------------------------
-- 0. Persiapan data uji
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS cuaca_trx;
CREATE TABLE cuaca_trx ENGINE = InnoDB AS
SELECT * FROM cuaca;

-- Pastikan engine InnoDB (mendukung transaksi)
SELECT table_name, engine
FROM information_schema.tables
WHERE table_schema = 'sdg_rkpl_basdat_db'
  AND table_name   = 'cuaca_trx';

-- Kondisi awal
SELECT cuaca_id, suhu, kelembaban FROM cuaca_trx WHERE cuaca_id IN (10, 11);

-- ---------------------------------------------------------------------
-- SKENARIO 1: Transaksi berhasil (UPDATE + COMMIT)
-- Harapan  : Perubahan tersimpan
-- ---------------------------------------------------------------------
START TRANSACTION;

UPDATE cuaca_trx
SET suhu = 35.0
WHERE cuaca_id = 10;

SELECT cuaca_id, suhu FROM cuaca_trx WHERE cuaca_id = 10;  -- cek sebelum keputusan

COMMIT;

SELECT cuaca_id, suhu FROM cuaca_trx WHERE cuaca_id = 10;  -- tetap 35.0

-- ---------------------------------------------------------------------
-- SKENARIO 2: Transaksi dibatalkan (UPDATE + ROLLBACK)
-- Harapan  : Data kembali ke kondisi sebelum transaksi
-- ---------------------------------------------------------------------
SELECT cuaca_id, suhu FROM cuaca_trx WHERE cuaca_id = 10;  -- nilai sebelum

START TRANSACTION;

UPDATE cuaca_trx
SET suhu = 99.9
WHERE cuaca_id = 10;

SELECT cuaca_id, suhu FROM cuaca_trx WHERE cuaca_id = 10;  -- terlihat 99.9 (belum commit)

ROLLBACK;

SELECT cuaca_id, suhu FROM cuaca_trx WHERE cuaca_id = 10;  -- kembali seperti nilai sebelum

-- ---------------------------------------------------------------------
-- SKENARIO 3: Beberapa operasi dalam satu transaksi (+ COMMIT)
-- Harapan  : Seluruh perubahan tersimpan bersama
-- ---------------------------------------------------------------------
START TRANSACTION;

UPDATE cuaca_trx SET suhu = 30.5       WHERE cuaca_id = 10;
UPDATE cuaca_trx SET kelembaban = 80   WHERE cuaca_id = 10;
UPDATE cuaca_trx SET suhu = 28.0       WHERE cuaca_id = 11;

SELECT cuaca_id, suhu, kelembaban
FROM cuaca_trx
WHERE cuaca_id IN (10, 11);

COMMIT;

SELECT cuaca_id, suhu, kelembaban
FROM cuaca_trx
WHERE cuaca_id IN (10, 11);

-- ---------------------------------------------------------------------
-- SKENARIO 4: Transaksi dengan kesalahan sebelum COMMIT
-- Harapan  : Kesalahan dikenali, lalu seluruh perubahan dibatalkan
-- ---------------------------------------------------------------------
SELECT cuaca_id, suhu, kelembaban FROM cuaca_trx WHERE cuaca_id IN (10, 11);  -- sebelum

START TRANSACTION;

UPDATE cuaca_trx SET suhu = 20.0 WHERE cuaca_id = 10;          -- berhasil

UPDATE cuaca_trx SET kolom_tidak_ada = 1 WHERE cuaca_id = 11;  -- GAGAL (Error 1054: Unknown column)

-- Operasi kedua gagal -> batalkan seluruh transaksi
ROLLBACK;

SELECT cuaca_id, suhu, kelembaban FROM cuaca_trx WHERE cuaca_id IN (10, 11);  -- sama seperti sebelum

-- ---------------------------------------------------------------------
-- Pembersihan (opsional)
-- ---------------------------------------------------------------------
-- DROP TABLE IF EXISTS cuaca_trx;
-- DROP TABLE IF EXISTS cuaca_uji;
