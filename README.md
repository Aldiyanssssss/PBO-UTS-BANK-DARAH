# PBO-UTS-BANK-DARAH

Proyek UAS PBO dengan arsitektur Model, Util, DAO, Report.

## Role pengguna
- `ADMIN_PMI`: akses tertinggi, mengelola akun, operasional, dan laporan.
- `PETUGAS_MEDIS`: mengelola pemeriksaan donor, stok, permintaan, dan melihat transaksi.
- `PENDONOR`: registrasi mandiri, melihat profil dan riwayat donor milik sendiri.

## Akun Admin PMI pertama
- Username: `admin_pmi`
- Password awal: `Admin@1234567890`

## Registrasi pendonor
Pendonor memilih menu **Registrasi Pendonor** dari halaman awal. Akun langsung aktif setelah akun dan profil pendonor berhasil tersimpan. Username dan NIK harus unik.

## Struktur
```text
Bank Darah/
├── dao/
├── model/
├── service/
├── util/
├── report/
├── database/
│   ├── database.sql
│   └── migrations/
├── output/
├── main.py
└── requirements.txt
```
