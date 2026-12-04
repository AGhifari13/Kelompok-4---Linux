# Bukti: pengujian transaksi

Simpan screenshot dari `mysql/transaction/transaction-test.sql` di folder ini.

| Nama file | Isi |
| --- | --- |
| `engine-innodb.png` | Bukti tabel `cuaca_trx` memakai InnoDB |
| `skenario1-commit.png` | Data sebelum, saat transaksi, dan sesudah COMMIT |
| `skenario2-rollback.png` | Data sebelum, saat transaksi, dan sesudah ROLLBACK |
| `skenario3-multi-operasi.png` | Beberapa UPDATE lalu COMMIT |
| `skenario4-error-rollback.png` | Pesan error (Unknown column) lalu ROLLBACK dan data kembali seperti awal |
