# Bukti: EXPLAIN sebelum optimisasi

Simpan screenshot hasil `EXPLAIN` dari `mysql/query/query-before.sql` di folder ini.

| Nama file | Isi |
| --- | --- |
| `explain-before-q1.png` | Hasil EXPLAIN Query 1 (WHERE + JOIN) |
| `explain-before-q2.png` | Hasil EXPLAIN Query 2 (agregasi) |
| `show-index-before.png` | `SHOW INDEX FROM cuaca_uji` (belum ada indeks) |

Pastikan kolom `type`, `possible_keys`, `key`, `rows`, dan `Extra` terlihat jelas.
