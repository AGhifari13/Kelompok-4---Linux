-- Q2
mysql> SELECT 'tanaman' AS tabel, COUNT(*) AS jumlah FROM tanaman UNION ALL SELECT 'cuaca', COUNT(*) FROM cuaca UNION ALL SELECT 'peringatan_cuaca', COUNT(*) FROM peringatan_cuaca UNION ALL SELECT 'notifikasi', COUNT(*) FROM notifikasi UNION ALL SELECT 'wilayah', COUNT(*) FROM wilayah;
+------------------+--------+
| tabel            | jumlah |
+------------------+--------+
| tanaman          |      6 |
| cuaca            |     10 |
| peringatan_cuaca |      5 |
| notifikasi       |      6 |
| wilayah          |     10 |
+------------------+--------+
5 rows in set

-- Q3
mysql> SELECT id_tanaman, nama_tanaman, masa_tanam_hari, curah_hujan_min, curah_hujan_maks, suhu_min, suhu_maks FROM tanaman;
+------------+--------------+-----------------+-----------------+------------------+----------+-----------+
| id_tanaman | nama_tanaman | masa_tanam_hari | curah_hujan_min | curah_hujan_maks | suhu_min | suhu_maks |
+------------+--------------+-----------------+-----------------+------------------+----------+-----------+
|          1 | Padi         |             120 |          100.00 |           300.00 |    20.00 |     35.00 |
|          2 | Jagung       |             100 |           50.00 |           200.00 |    18.00 |     32.00 |
|          3 | Kedelai      |              85 |           60.00 |           200.00 |    20.00 |     33.00 |
|          4 | Cabai Rawit  |             110 |           60.00 |           160.00 |    18.00 |     32.00 |
|          5 | Bawang Merah |              65 |           30.00 |           120.00 |    20.00 |     32.00 |
|          6 | Tebu         |             360 |          100.00 |           250.00 |    22.00 |     34.00 |
+------------+--------------+-----------------+-----------------+------------------+----------+-----------+
6 rows in set

-- Q5
mysql> SELECT c.id_cuaca, w.kecamatan, c.waktu, c.jenis_data, c.suhu, c.curah_hujan, c.kondisi FROM cuaca c JOIN wilayah w ON w.id_wilayah = c.id_wilayah WHERE c.id_wilayah = 1 ORDER BY c.waktu;
+----------+-----------+---------------------+------------+-------+-------------+---------------+
| id_cuaca | kecamatan | waktu               | jenis_data | suhu  | curah_hujan | kondisi       |
+----------+-----------+---------------------+------------+-------+-------------+---------------+
|        1 | Dolopo    | 2026-11-08 07:00:00 | observasi  | 26.00 |        2.00 | berawan       |
|        2 | Dolopo    | 2026-11-08 14:00:00 | observasi  | 31.50 |        0.00 | cerah berawan |
|        7 | Dolopo    | 2026-11-09 15:00:00 | prakiraan  | 25.00 |       40.00 | hujan lebat   |
+----------+-----------+---------------------+------------+-------+-------------+---------------+
3 rows in set

-- Q6
mysql> SELECT p.id_peringatan, w.kecamatan, p.jenis_peringatan, p.tingkat, p.waktu_mulai, p.waktu_berakhir FROM peringatan_cuaca p JOIN wilayah w ON w.id_wilayah = p.id_wilayah WHERE p.id_wilayah = 5;
+---------------+-----------+------------------+---------+---------------------+---------------------+
| id_peringatan | kecamatan | jenis_peringatan | tingkat | waktu_mulai         | waktu_berakhir      |
+---------------+-----------+------------------+---------+---------------------+---------------------+
|             3 | Saradan   | Banjir           | Awas    | 2026-11-12 06:00:00 | 2026-11-13 18:00:00 |
+---------------+-----------+------------------+---------+---------------------+---------------------+
1 row in set

-- Q7
mysql> SELECT id_pengguna, COUNT(*) AS belum_dibaca FROM notifikasi WHERE status_baca = 0 GROUP BY id_pengguna ORDER BY id_pengguna;
+-------------+--------------+
| id_pengguna | belum_dibaca |
+-------------+--------------+
|           1 |            1 |
|           2 |            1 |
|           6 |            1 |
|           9 |            1 |
+-------------+--------------+
4 rows in set

-- semua tabel
mysql> SELECT name AS Tables_in_sdg_rkpl_basdat_db FROM sqlite_master WHERE type='table' ORDER BY name;
+------------------------------+
| Tables_in_sdg_rkpl_basdat_db |
+------------------------------+
| cuaca                        |
| lahan                        |
| notifikasi                   |
| pengguna                     |
| peringatan_cuaca             |
| rekomendasi                  |
| tanaman                      |
| wilayah                      |
+------------------------------+
8 rows in set
