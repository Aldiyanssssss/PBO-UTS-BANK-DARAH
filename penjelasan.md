# PENJELASAN PROYEK SISTEM BANK DARAH

Dokumen ini menjelaskan file-file sumber yang terdapat pada proyek **Bank Darah** berdasarkan isi folder yang dikirim. Penjelasan dibuat dengan bahasa mahasiswa agar bisa dipakai untuk belajar dan menjawab pertanyaan dosen saat presentasi atau pengujian program.

> Catatan: file `.git/` tidak dibahas karena isinya merupakan metadata riwayat Git, bukan kode aplikasi. File `__init__.py` tetap dijelaskan karena berfungsi dalam struktur package Python.

## 1. Gambaran umum sistem

Sistem Bank Darah merupakan aplikasi berbasis terminal menggunakan Python dan database MySQL/MariaDB. Aplikasi membantu pengelolaan data pendonor, pemeriksaan donor, stok kantong darah, permintaan darah dari rumah sakit, transaksi pengeluaran darah, akun pengguna, serta laporan PDF.

### Alur utama aplikasi

1. Pengguna membuka aplikasi melalui `main.py`.
2. Pengguna dapat login atau melakukan registrasi sebagai pendonor.
3. Sistem memeriksa username, status akun, dan password.
4. Setelah login, menu ditentukan berdasarkan role: `ADMIN_PMI`, `PETUGAS_MEDIS`, atau `PENDONOR`.
5. Petugas mencatat pemeriksaan dan hasil verifikasi donor.
6. Jika donor diterima, petugas dapat mencatat kantong darah.
7. Rumah sakit dapat dicatat sebagai pihak yang mengajukan permintaan darah.
8. Petugas memproses permintaan. Sistem mencari kantong yang sesuai dan masih tersedia.
9. Jika stok mencukupi, sistem mencatat transaksi, mengubah status kantong menjadi `TERPAKAI`, dan mengubah status permintaan menjadi `TERPENUHI`.
10. Admin/petugas dapat membuat laporan PDF sesuai menu yang tersedia.

### Arsitektur folder

| Folder | Tanggung jawab |
|---|---|
| `dao/` | Menghubungkan operasi data aplikasi dengan database (SQL). |
| `model/` | Menampung bentuk/representasi objek data. |
| `service/` | Menangani aturan layanan, autentikasi, dan hak akses. |
| `util/` | Menyediakan koneksi database dan fungsi pendukung. |
| `report/` | Membuat laporan PDF. |
| `database/` | Menyimpan skrip pembuatan database dan perubahan struktur. |
| `main.py` | Titik awal program, menu terminal, input, dan alur penggunaan. |

## 2. Penjelasan setiap file

# A. File utama

## `main.py`

**Fungsi:** menjadi titik awal dan pengendali alur aplikasi. File ini menghubungkan menu terminal dengan objek model, DAO, service, dan generator laporan.

### Import penting
- `date` dari `datetime`: menangani tanggal, misalnya tanggal donor.
- `Path` dari `pathlib`: membentuk lokasi penyimpanan file PDF.
- `getpass`: menerima input password tanpa menampilkan karakter password di terminal.
- Berbagai `DAO` implementation: menjalankan operasi database.
- Class dari `model`: membentuk objek data.
- `LaporanBankDarahPDF`: membuat laporan.
- `AuthService`: menjalankan proses autentikasi.
- Konstanta role dan menu dari `authorization`: mengatur akses menu.

### Fungsi-fungsi utama
- `input_tanggal(teks)`: meminta tanggal dari pengguna dan mengubah input menjadi objek tanggal. Jika format tidak sesuai, input perlu diperbaiki.
- `input_int(teks, minimum=None)`: meminta angka bulat dan dapat memeriksa batas minimal.
- `input_password(teks="Password: ")`: meminta password secara tersembunyi menggunakan `getpass`.
- `registrasi_pendonor()`: menerima data akun dan biodata pendonor, lalu meneruskannya ke service autentikasi untuk disimpan.
- `login()`: meminta username dan password, lalu memeriksa kredensial melalui `AuthService`. Akun yang tidak aktif atau password salah tidak dapat masuk.
- `tampilkan_pendonor()`: mengambil dan menampilkan daftar pendonor.
- `catat_pemeriksaan(id_petugas)`: mencatat hasil pemeriksaan donor seperti berat badan, Hb, dan tekanan darah. Pemeriksaan dihubungkan dengan petugas yang sedang login.
- `tampilkan_riwayat(id_pendonor=None)`: menampilkan riwayat semua donor atau hanya riwayat milik pendonor tertentu.
- `tambah_kantong()`: mencatat kantong darah. Program memeriksa bahwa donor sudah berstatus `DITERIMA` dan tanggal kedaluwarsa sesudah tanggal pengambilan.
- `tampilkan_stok()`: menampilkan data kantong darah.
- `buat_permintaan()`: mencatat permintaan darah dari rumah sakit, termasuk golongan darah, rhesus, dan jumlah kantong.
- `tampilkan_permintaan()`: menampilkan permintaan rumah sakit.
- `proses_permintaan(id_petugas)`: meneruskan permintaan ke DAO transaksi untuk memproses pengeluaran darah.
- `tampilkan_transaksi()`: menampilkan riwayat transaksi.
- `cetak_laporan(jenis)`: memilih data stok atau transaksi, kemudian mengirimkannya ke generator PDF.
- `manajemen_pengguna()`: menu admin untuk membuat akun petugas medis, mengaktifkan/nonaktifkan akun, dan reset password.
- `menu_pendonor(user)`: menu khusus pendonor, yaitu melihat profil dan riwayat donor sendiri.
- `menu_operasional(user)`: menu operasional petugas/admin. Hak akses tetap harus mengikuti role.
- `main()`: menjalankan menu utama aplikasi dan mengarahkan pengguna ke registrasi, login, atau keluar.

**Hal yang perlu dipahami:** `main.py` bukan tempat seluruh query SQL ditulis. File ini lebih berperan sebagai pengatur alur. Query database ditempatkan pada kelas DAO agar tanggung jawab kode terpisah.

# B. Folder `model/`

Model menggambarkan data sebagai objek Python. Model tidak bertugas mengatur tampilan menu atau menjalankan query SQL.

## `model/donor.py`

**Class:** `Donor` menggunakan `@dataclass`.

Atribut:
- `id_donor`: identitas pemeriksaan/riwayat donor.
- `id_pendonor`: pendonor yang diperiksa.
- `id_petugas`: petugas yang mencatat pemeriksaan.
- `tanggal_donor`: tanggal donor.
- `berat_badan`, `hb`, `tekanan_darah`: hasil pemeriksaan.
- `status_verifikasi`: status awal `MENUNGGU`.
- `catatan`: catatan pemeriksaan/verifikasi.

Method `verifikasi(status, catatan="")` hanya menerima status `DITERIMA` atau `DITOLAK`. Jika status lain diberikan, method mengeluarkan `ValueError`. Jika valid, status dan catatan objek diperbarui.

## `model/kantong_darah.py`

**Class:** `KantongDarah`, juga memakai `@dataclass`.

Atributnya mencakup kode kantong, ID donor, golongan darah, rhesus, tanggal pengambilan, tanggal kedaluwarsa, dan status. Status awal adalah `TERSEDIA`.

Method:
- `is_expired(hari_ini=None)`: memeriksa apakah tanggal kedaluwarsa sudah lebih awal dari tanggal acuan. Jika tanggal acuan tidak diberikan, digunakan tanggal hari ini.
- `is_available(hari_ini=None)`: menghasilkan `True` hanya jika status kantong `TERSEDIA` dan belum kedaluwarsa.

## `model/pengguna.py`

File ini paling berkaitan dengan konsep OOP.

### `Pengguna`
- Merupakan abstract base class (kelas abstrak) yang menjadi induk.
- Atribut `__id_pengguna`, `__username`, dan `__nama` dibuat dengan double underscore sebagai bentuk name mangling/enkapsulasi.
- `@property` menyediakan akses baca terhadap atribut tersebut.
- `get_role()` diberi `@abstractmethod`, sehingga subclass wajib menyediakan implementasinya.

### `Pendonor`
- Mewarisi `Pengguna`.
- Memiliki data khusus pendonor seperti NIK, tanggal lahir, jenis kelamin, golongan darah, rhesus, alamat, dan nomor telepon.
- `get_role()` mengembalikan `PENDONOR`.

### `Petugas`
- Mewarisi `Pengguna`.
- Menambahkan ID petugas dan jabatan.
- `get_role()` mengembalikan `PETUGAS_MEDIS`.

### `AdminPMI`
- Mewarisi `Pengguna`.
- `get_role()` mengembalikan `ADMIN_PMI`.

Contoh konsep OOP:
- **Inheritance:** `Pendonor`, `Petugas`, dan `AdminPMI` mewarisi `Pengguna`.
- **Encapsulation:** atribut dengan awalan `__` dan akses melalui property.
- **Abstraction:** `Pengguna` tidak menetapkan isi `get_role()` secara umum; subclass harus mengisinya.
- **Polymorphism:** objek turunan dapat memiliki implementasi `get_role()` yang berbeda.

## `model/permintaan_darah.py`

**Class:** `PermintaanDarah` menggunakan `@dataclass`.

Menyimpan ID permintaan, nama rumah sakit, kontak, golongan darah, rhesus, jumlah kantong, tanggal permintaan, status, dan catatan. Class ini berfungsi sebagai wadah data permintaan.

## `model/transaksi_darah.py`

**Class:** `TransaksiDarah` menggunakan `@dataclass`.

Menyimpan ID transaksi, ID petugas, ID permintaan, jenis transaksi, tanggal transaksi, keterangan, dan jumlah kantong. Objek ini digunakan ketika data transaksi dibaca dari database dan ditampilkan atau dibuat laporan.

## `model/__init__.py`

File kosong penanda package `model`. Dengan struktur package, modul model dapat diimpor menggunakan bentuk seperti `from model.donor import Donor`.

# C. Folder `dao/`

DAO adalah singkatan dari **Data Access Object**. Tugasnya memisahkan proses akses database dari logika menu dan model. File yang berakhiran `_dao.py` umumnya berisi kontrak/abstract class, sedangkan `_dao_impl.py` berisi implementasi query sebenarnya.

## `dao/auth_dao.py`

**Class:** `AuthDAO`.

Mengelola data akun dan relasi akun dengan profil:
- `find_by_username(username)`: mencari akun berdasarkan username untuk proses login.
- `change_password(id_pengguna, password_hash)`: menyimpan password hash baru.
- `register_pendonor(...)`: membuat akun pengguna sekaligus data pendonor yang terkait.
- `create_petugas(...)`: membuat akun petugas dan profil petugas.
- `find_petugas_id(id_pengguna)`: mencari ID petugas dari ID akun pengguna.
- `find_pendonor_id(id_pengguna)`: mencari ID pendonor dari ID akun pengguna.
- `list_users()`: mengambil daftar akun untuk ditampilkan admin.
- `reset_password(...)`: mengganti password akun non-admin dan mewajibkan penggantian saat login berikutnya.
- `set_user_status(...)`: mengaktifkan atau menonaktifkan akun non-admin.

Operasi yang mengubah beberapa tabel menggunakan transaksi database (`commit` jika berhasil dan `rollback` jika gagal), supaya perubahan tidak tersimpan setengah jalan.

## `dao/base_dao.py`

**Class:** `BaseDAO`, kelas abstrak yang mendefinisikan kontrak operasi umum seperti memasukkan data dan mengambil semua data.

**Catatan pemeriksaan kode:** nama method pada file ini tertulis `inser`, bukan `insert`. Selain itu, class DAO lain pada proyek menggunakan abstract class masing-masing dan tidak terlihat mewarisi `BaseDAO`. Jadi file ini merupakan dasar/konsep DAO umum, tetapi tidak menjadi induk langsung seluruh DAO pada implementasi sekarang. Jika dosen bertanya, jelaskan apa adanya dan jangan mengklaim semua DAO mewarisinya.

## `dao/donor_dao.py`

**Class:** `DonorDAO`, kontrak operasi data pemeriksaan donor:
- `insert(donor)`: menyimpan pemeriksaan.
- `update_verifikasi(id_donor, status, catatan)`: memperbarui hasil verifikasi.
- `find_all()`: mengambil seluruh riwayat.
- `find_by_id(id_donor)`: mengambil satu data donor berdasarkan ID.

Method ditandai `@abstractmethod`, sehingga class implementasi wajib menyediakan method tersebut.

## `dao/donor_dao_impl.py`

**Class:** `DonorDAOImpl`, implementasi `DonorDAO`.

- `insert(d)`: menjalankan `INSERT` ke tabel `donor`, lalu mengembalikan ID baru.
- `update_verifikasi(...)`: memvalidasi status, menjalankan `UPDATE`, dan mengembalikan apakah ada baris yang berubah.
- `find_all()`: mengambil seluruh data donor, urut tanggal terbaru.
- `find_by_pendonor(...)`: mengambil riwayat milik satu pendonor.
- `find_by_id(...)`: mencari satu pemeriksaan.
- `_to_entity(r)`: mengubah baris hasil query menjadi objek `Donor`.

## `dao/kantong_darah_dao.py`

**Class:** `KantongDarahDAO`, kontrak operasi kantong darah:
- `insert`: menambahkan kantong.
- `update_status`: mengubah status.
- `delete`: menghapus kantong.
- `find_all`: mengambil semua kantong.
- `find_available`: mencari kantong sesuai golongan darah, rhesus, jumlah, status tersedia, dan belum kedaluwarsa.
- `hitung_stok_by_goldar`: menghitung stok berdasarkan golongan darah dan rhesus.

## `dao/kantong_darah_dao_impl.py`

**Class:** `KantongDarahDAOImpl`, implementasi query kantong darah.

Method `insert`, `update_status`, dan `delete` mengubah database dan menggunakan `commit`/`rollback`. `update_status` membatasi status pada `TERSEDIA`, `DIPESAN`, `TERPAKAI`, `KADALUARSA`, atau `KARANTINA`.

`find_available` hanya mengambil kantong dengan golongan darah dan rhesus yang cocok, status `TERSEDIA`, serta tanggal kedaluwarsa tidak lebih awal dari hari ini. Pengurutan berdasarkan tanggal kedaluwarsa paling awal membantu menggunakan stok yang lebih dekat kedaluwarsa terlebih dahulu.

`hitung_stok_by_goldar` memakai `COUNT(*)` dan `GROUP BY` untuk menghitung stok per golongan darah/rhesus. `_to_entity` mengubah baris database menjadi objek `KantongDarah`.

## `dao/pendonor_dao.py`

**Class:** `PendonorDAO`, kontrak operasi CRUD data pendonor:
- `insert`: tambah pendonor.
- `update`: ubah biodata.
- `delete`: hapus pendonor.
- `find_by_id`: cari pendonor berdasarkan ID.
- `find_all`: ambil seluruh pendonor.

CRUD berarti Create, Read, Update, Delete.

## `dao/pendonor_dao_impl.py`

**Class:** `PendonorDAOImpl`, implementasi operasi pendonor.

Setiap method menjalankan query SQL yang sesuai. `find_by_id` mengambil satu baris, sedangkan `find_all` mengambil semua data dan mengurutkannya berdasarkan nama. `_to_entity` mengubah hasil query menjadi objek `Pendonor`.

## `dao/permintaan_darah_dao.py`

**Class:** `PermintaanDarahDAO`, kontrak operasi permintaan rumah sakit:
- `insert`: menyimpan permintaan.
- `update_status`: mengubah status dan catatan.
- `find_all`: mengambil seluruh permintaan.

## `dao/permintaan_darah_dao_impl.py`

**Class:** `PermintaanDarahDAOImpl`.

`insert` menyimpan permintaan rumah sakit. `update_status` memeriksa status yang diizinkan, yaitu `MENUNGGU`, `DIPROSES`, `TERPENUHI`, `DITOLAK`, dan `TIDAK_TERPENUHI`. `find_all` mengambil permintaan terbaru dan mengubah setiap baris menjadi objek `PermintaanDarah`.

## `dao/transaksi_darah_dao.py`

**Class:** `TransaksiDarahDAO`, kontrak untuk:
- `proses_pengeluaran(id_petugas, id_permintaan)`: memproses pengeluaran darah.
- `find_all()`: mengambil riwayat transaksi.

## `dao/transaksi_darah_dao_impl.py`

**Class:** `TransaksiDarahDAOImpl`. Ini bagian penting dalam konsistensi stok.

### `proses_pengeluaran(...)`
1. Membuka koneksi dan memulai transaksi database.
2. Mengambil permintaan dengan `SELECT ... FOR UPDATE` agar baris permintaan dikunci selama proses.
3. Memastikan permintaan ditemukan dan statusnya masih `MENUNGGU` atau `DIPROSES`.
4. Mencari kantong dengan golongan darah dan rhesus yang cocok, status `TERSEDIA`, belum kedaluwarsa, serta jumlah sesuai permintaan. Baris kantong juga dikunci.
5. Jika jumlah stok kurang, status permintaan diubah menjadi `TIDAK_TERPENUHI`, kemudian perubahan disimpan dan proses memberi pesan kesalahan.
6. Jika stok cukup, sistem membuat catatan transaksi dengan jenis `KELUAR`.
7. Setiap kantong yang dipilih diubah menjadi `TERPAKAI` dan dicatat pada tabel `detail_transaksi`.
8. Status permintaan diubah menjadi `TERPENUHI`.
9. `commit()` menyimpan seluruh perubahan. Jika terjadi kesalahan, `rollback()` membatalkan perubahan transaksi.

`FOR UPDATE` penting untuk mengurangi risiko dua proses mengambil kantong yang sama secara bersamaan.

### `find_all()`
Menggabungkan tabel transaksi dengan detail transaksi menggunakan `LEFT JOIN`, lalu `COUNT` untuk menghitung jumlah kantong pada setiap transaksi. Hasil query diubah menjadi objek `TransaksiDarah`.

# D. Folder `service/`

## `service/auth_service.py`

**Class:** `AuthService`. Menjadi lapisan layanan autentikasi antara `main.py`, DAO, dan utilitas password.

- `__init__`: membuat objek `AuthDAO`.
- `login`: mencari akun, memeriksa status aktif, lalu mencocokkan password dengan hash yang tersimpan.
- `change_password`: melakukan hash terhadap password baru sebelum meminta DAO menyimpannya.
- `register_pendonor`: melakukan hash password lalu meneruskan data akun dan pendonor ke DAO.
- `create_petugas`: melakukan hash password petugas sebelum disimpan.
- `reset_password`: melakukan hash password sementara sebelum DAO memperbarui akun.

Keuntungan pemisahan ini: `main.py` tidak perlu mengetahui detail algoritma hash atau query akun.

## `service/authorization.py`

Berisi konstanta role dan aturan akses menu:
- `ROLE_ADMIN = "ADMIN_PMI"`
- `ROLE_PETUGAS = "PETUGAS_MEDIS"`
- `ROLE_PENDONOR = "PENDONOR"`

`MENU_BY_ROLE` memetakan role ke nomor menu yang boleh digunakan. `require_role(user, *roles)` memeriksa apakah role pengguna termasuk role yang diizinkan. Jika tidak, fungsi mengeluarkan `PermissionError`.

Penting: pembatasan menu di sisi aplikasi membantu mengatur penggunaan, tetapi sistem yang aman juga perlu memastikan setiap operasi penting diperiksa hak aksesnya sebelum dijalankan.

## `service/__init__.py`

File penanda package `service`. Tidak berisi proses bisnis.

# E. Folder `util/`

## `util/database_connection.py`

**Class:** `DatabaseConnection`.

Mengatur koneksi ke database menggunakan `mysql.connector` dan connection pooling.

- `_pool = None`: tempat menyimpan pool koneksi yang dibuat.
- `get_connection()`: jika pool belum tersedia, program membuat `MySQLConnectionPool` dengan ukuran maksimal 5 koneksi. Setelah itu, method mengambil satu koneksi dari pool.

Konfigurasi dapat dibaca dari environment variable:
- `DB_HOST` (default `localhost`)
- `DB_PORT` (default `3306`)
- `DB_USER` (default `root`)
- `DB_PASSWORD` (default kosong)
- `DB_NAME` (default `bank_darah`)

Tujuan connection pooling adalah menggunakan kembali kumpulan koneksi, bukan membuat koneksi baru dari awal untuk setiap operasi.

## `util/password_utils.py`

Menyediakan dua fungsi keamanan:
- `hash_password(password)`: membuat salt acak, memproses password menggunakan PBKDF2-HMAC-SHA256, lalu menyimpan format gabungan algoritma, jumlah iterasi, salt, dan hasil hash.
- `verify_password(password, stored)`: membaca format hash tersimpan, menghitung ulang hash dari password yang dimasukkan menggunakan salt dan iterasi yang sama, lalu membandingkannya secara aman.

Password asli tidak disimpan di database. Yang disimpan adalah hasil derivasi/hash beserta parameter yang diperlukan untuk verifikasi.

Detail `hashlib`, `hmac`, `secrets`, dan `base64` dibahas lebih lanjut di dokumen kedua: `materi_tambahan_keamanan.md`.

## `util/__init__.py`

File penanda package `util`. Tidak memiliki fungsi aplikasi tersendiri.

# F. Folder `report/`

## `report/laporan_generator.py`

**Class:** `LaporanGenerator`, kelas abstrak untuk generator laporan.

Method `generate(data, path)` ditetapkan sebagai kontrak. Class turunan harus mengimplementasikannya. Ini contoh abstraction: kelas induk menetapkan apa yang harus tersedia tanpa menentukan detail pembuatan PDF.

## `report/laporan_bank_darah_pdf.py`

**Class:** `LaporanBankDarahPDF`, implementasi `LaporanGenerator` menggunakan ReportLab.

Alur method `generate(data, path)`:
1. Membuat folder tujuan jika belum tersedia.
2. Menyiapkan style dan dokumen PDF ukuran A4 landscape.
3. Menambahkan judul, keterangan, dan jarak.
4. Memeriksa jenis objek data berdasarkan atribut yang dimiliki.
5. Membentuk header dan baris tabel untuk data kantong darah, transaksi, atau permintaan.
6. Jika data kosong, menampilkan pesan bahwa tidak ada data.
7. Mengatur tampilan tabel: warna header, garis, ukuran font, warna baris, dan perataan.
8. Memanggil `doc.build(story)` untuk membentuk file PDF.

Library ReportLab menyediakan komponen seperti `SimpleDocTemplate`, `Paragraph`, `Table`, dan `TableStyle`.

## `report/__init__.py`

File penanda package `report`.

# G. Folder `database/`

## `database/database.sql`

Skrip SQL utama untuk menyiapkan database dan tabel sistem. File ini perlu dijalankan pada MySQL/MariaDB sebelum aplikasi digunakan. Isinya menjadi sumber struktur tabel, relasi, constraint, dan data awal jika tersedia.

Tabel yang digunakan oleh kode aplikasi antara lain:
- `pengguna`
- `pendonor`
- `petugas`
- `donor`
- `kantong_darah`
- `permintaan_darah`
- `transaksi_darah`
- `detail_transaksi`

Relasi antar tabel menghubungkan akun dengan profil pendonor/petugas, pemeriksaan dengan pendonor/petugas, kantong dengan donor, serta transaksi dengan permintaan dan detail kantong.

## `database/migrations/001_auth_roles.sql`

Migration adalah skrip perubahan struktur database setelah struktur awal dibuat. File ini berkaitan dengan penambahan/penyesuaian fitur autentikasi dan role. Jalankan sesuai urutan proyek, bukan secara sembarang berulang kali, karena perintah migration dapat menambah kolom atau constraint yang sudah ada.

# H. File dokumentasi dan package

## `README.md`

Dokumentasi proyek yang biasanya berisi gambaran aplikasi, kebutuhan instalasi, cara menyiapkan database, memasang dependency, dan menjalankan program. README membantu orang lain menjalankan proyek tanpa harus bertanya kepada pembuatnya.

## File `__init__.py`

File ini terdapat pada folder `dao`, `model`, `report`, `service`, dan `util`. Fungsinya menandai folder sebagai package Python (terutama untuk kompatibilitas struktur import). File kosong bukan berarti tidak berguna.

## 3. Konsep PBO yang tampak dalam proyek

| Konsep | Contoh pada proyek | Penjelasan singkat |
|---|---|---|
| Class dan object | `Donor`, `KantongDarah`, `AuthService` | Class adalah cetak biru; object adalah hasil instansiasinya. |
| Encapsulation | atribut `__nama`, `__nik` pada `Pengguna`/`Pendonor` | Data dibungkus di dalam class dan diakses melalui property. |
| Inheritance | `Pendonor(Pengguna)`, `Petugas(Pengguna)` | Class turunan mewarisi atribut/perilaku class induk. |
| Abstraction | `Pengguna`, `DonorDAO`, `LaporanGenerator` | Menetapkan kontrak tanpa mengharuskan pemakai mengetahui detail implementasi. |
| Polymorphism | `get_role()` pada class pengguna turunan | Method sama, hasil sesuai jenis objek. |
| Composition/pemisahan tanggung jawab | `AuthService` menggunakan `AuthDAO` | Satu objek memanfaatkan objek lain untuk menyelesaikan tugas. |
| Exception handling | `try/except`, `raise ValueError`, `PermissionError` | Menangani kondisi gagal agar alur tidak berjalan dengan data tidak valid. |

## 4. Istilah database dan Python yang perlu dipahami

- **DAO:** pola untuk memisahkan akses database dari logika aplikasi.
- **CRUD:** Create, Read, Update, Delete.
- **SQL parameter `%s`:** placeholder nilai query yang diisi melalui parameter terpisah, bukan menggabungkan input mentah ke string SQL.
- **`commit()`:** menyimpan perubahan transaksi database.
- **`rollback()`:** membatalkan perubahan yang belum di-commit.
- **`lastrowid`:** mengambil ID otomatis dari baris yang baru dimasukkan.
- **`rowcount`:** jumlah baris yang terpengaruh query.
- **Foreign key:** menjaga hubungan antar tabel.
- **JOIN:** menggabungkan data dari tabel yang berhubungan.
- **Connection pool:** kumpulan koneksi database yang dapat digunakan kembali.
- **Entity:** objek Python yang merepresentasikan satu data.
- **Migration:** skrip perubahan struktur database.
- **Role-based access:** pembatasan fitur berdasarkan peran akun.

## 5. Kemungkinan pertanyaan dosen dan contoh jawaban

Jawaban di bawah adalah contoh jawaban singkat. Pahami maksudnya dan sesuaikan dengan kondisi program ketika diuji.

### A. Pertanyaan umum proyek

1. **Apa tujuan aplikasi ini?**  
   Untuk membantu pengelolaan pendonor, pemeriksaan donor, stok kantong darah, permintaan rumah sakit, transaksi pengeluaran, akun, dan laporan.

2. **Mengapa memilih tema bank darah?**  
   Karena prosesnya memiliki alur data yang jelas dan saling berhubungan, sehingga cocok diterapkan untuk latihan PBO dan database.

3. **Aplikasi ini berjalan di mana?**  
   Aplikasi berjalan melalui terminal/command line dengan Python dan menggunakan database MySQL/MariaDB.

4. **Apa saja aktor sistem?**  
   Pendonor, petugas medis, dan Admin PMI.

5. **Apa perbedaan ketiga role?**  
   Pendonor melihat profil dan riwayatnya sendiri. Petugas menjalankan kegiatan operasional. Admin memiliki kewenangan pengelolaan pengguna dan fungsi administrasi yang lebih tinggi.

6. **Apa alur dari registrasi sampai darah keluar?**  
   Pendonor registrasi, petugas mencatat pemeriksaan, hasil diverifikasi, kantong dicatat jika donor diterima, rumah sakit mengajukan permintaan, lalu petugas memproses pengeluaran.

7. **Mengapa menggunakan terminal, bukan web?**  
   Karena ruang lingkup proyek difokuskan pada penerapan konsep PBO, DAO, database, autentikasi, dan laporan tanpa menambah kompleksitas framework web.

8. **Apa fungsi `main.py`?**  
   Sebagai titik awal program dan pengatur alur menu.

9. **Apa kelebihan pemisahan folder?**  
   Kode lebih terstruktur, tanggung jawab tiap bagian jelas, dan perubahan satu bagian tidak harus mengubah seluruh aplikasi.

10. **Apa kekurangan aplikasi saat ini?**  
    Antarmuka masih terminal dan beberapa fitur masih dapat dikembangkan, misalnya pengujian otomatis, validasi yang lebih menyeluruh, dan penguatan pemeriksaan hak akses.

### B. Pertanyaan OOP/PBO

11. **Apa itu class?**  
    Cetak biru untuk membuat objek.

12. **Apa itu object?**  
    Hasil instansiasi class yang memiliki atribut dan method.

13. **Tunjukkan contoh class pada proyek.**  
    `Donor`, `KantongDarah`, `Pengguna`, dan `AuthService`.

14. **Apa itu encapsulation?**  
    Membungkus data dan perilaku dalam class serta mengatur akses terhadap data tersebut.

15. **Di mana encapsulation diterapkan?**  
    Pada atribut seperti `__id_pengguna`, `__username`, dan `__nama` di class `Pengguna`.

16. **Mengapa memakai dua garis bawah pada atribut?**  
    Untuk name mangling agar atribut tidak diakses langsung dengan nama yang sama dari luar class. Ini bukan keamanan mutlak, tetapi membantu membatasi akses.

17. **Apa fungsi `@property`?**  
    Memberikan akses seperti atribut tetapi nilainya diambil melalui method.

18. **Apa itu inheritance?**  
    Pewarisan atribut dan method dari class induk ke class turunan.

19. **Contoh inheritance di proyek?**  
    `Pendonor`, `Petugas`, dan `AdminPMI` mewarisi `Pengguna`.

20. **Apa itu abstraction?**  
    Menyembunyikan detail implementasi dan menetapkan hal yang wajib disediakan oleh class turunan.

21. **Contoh abstraction?**  
    `Pengguna` memiliki method abstrak `get_role()`, sedangkan `LaporanGenerator` memiliki method abstrak `generate()`.

22. **Apa itu abstract class?**  
    Class yang digunakan sebagai dasar dan memiliki satu atau lebih method abstrak; class tersebut tidak dimaksudkan untuk dibuat objek secara langsung jika method abstraknya belum diimplementasikan.

23. **Apa itu polymorphism?**  
    Satu antarmuka/method dapat memiliki perilaku berbeda tergantung objeknya.

24. **Contoh polymorphism?**  
    Method `get_role()` sama-sama ada pada `Pendonor`, `Petugas`, dan `AdminPMI`, tetapi mengembalikan role berbeda.

25. **Apa fungsi `@dataclass`?**  
    Membantu membuat class penampung data dan menghasilkan method umum seperti constructor secara otomatis.

26. **Apa perbedaan atribut dan method?**  
    Atribut menyimpan data, sedangkan method adalah fungsi yang dimiliki class.

27. **Apa fungsi `self`?**  
    Menunjuk objek yang sedang menjalankan method.

28. **Apa fungsi `super()`?**  
    Memanggil implementasi dari class induk, misalnya constructor `Pengguna` dari constructor `Pendonor`.

29. **Mengapa `Pengguna` menggunakan `ABC`?**  
    Agar class induk dapat mendefinisikan kontrak dan tidak menyediakan role generik yang tidak jelas.

30. **Apa perbedaan class abstrak dan class biasa?**  
    Class abstrak dapat memiliki method abstrak yang wajib diimplementasikan turunan, sedangkan class biasa tidak memiliki kewajiban tersebut.

### C. Pertanyaan DAO dan database

31. **Apa kepanjangan DAO?**  
    Data Access Object.

32. **Mengapa menggunakan DAO?**  
    Agar query database terpisah dari menu dan logika aplikasi.

33. **Apa perbedaan `donor_dao.py` dan `donor_dao_impl.py`?**  
    File pertama menetapkan kontrak method, file kedua mengisi kontrak dengan query SQL.

34. **Apa itu CRUD?**  
    Create, Read, Update, Delete.

35. **Sebutkan contoh operasi Create.**  
    `insert()` pada DAO pendonor, donor, atau kantong darah.

36. **Sebutkan contoh operasi Read.**  
    `find_all()` dan `find_by_id()`.

37. **Sebutkan contoh operasi Update.**  
    `update_verifikasi()` atau `update_status()`.

38. **Sebutkan contoh operasi Delete.**  
    `delete()` pada `PendonorDAOImpl` atau `KantongDarahDAOImpl`.

39. **Mengapa query menggunakan `%s`?**  
    Sebagai placeholder parameter agar nilai dikirim terpisah dari teks query dan lebih aman daripada menyusun query dari input mentah.

40. **Apa fungsi `commit()`?**  
    Menyimpan perubahan transaksi ke database.

41. **Apa fungsi `rollback()`?**  
    Membatalkan perubahan transaksi jika proses gagal sebelum commit.

42. **Apa itu `lastrowid`?**  
    ID otomatis dari baris yang baru dimasukkan.

43. **Apa itu `rowcount`?**  
    Jumlah baris yang terpengaruh oleh query.

44. **Mengapa menggunakan `cursor(dictionary=True)`?**  
    Agar hasil query dapat diakses menggunakan nama kolom, misalnya `row["nama"]`.

45. **Apa fungsi `_to_entity()`?**  
    Mengubah hasil query database menjadi objek model.

46. **Apa itu foreign key?**  
    Kolom yang merujuk ke primary key tabel lain untuk menjaga hubungan data.

47. **Mengapa tabel `detail_transaksi` diperlukan?**  
    Untuk mencatat kantong-kantong yang termasuk dalam satu transaksi pengeluaran.

48. **Mengapa transaksi darah memiliki detail?**  
    Satu transaksi dapat mengeluarkan beberapa kantong, sehingga setiap kantong perlu dicatat secara terpisah.

49. **Apa fungsi JOIN pada `find_all()` transaksi?**  
    Menggabungkan data transaksi dengan detailnya agar jumlah kantong dapat dihitung.

50. **Apa fungsi `GROUP BY`?**  
    Mengelompokkan baris berdasarkan kolom tertentu, misalnya untuk menghitung jumlah stok per golongan darah dan rhesus.

### D. Pertanyaan alur dan aturan sistem

51. **Mengapa kantong hanya dapat dibuat dari donor yang diterima?**  
    Agar stok kantong hanya berasal dari pemeriksaan donor yang telah lolos verifikasi sistem.

52. **Mengapa tanggal kedaluwarsa harus setelah tanggal pengambilan?**  
    Karena tanggal kedaluwarsa tidak logis jika sama dengan atau lebih awal daripada tanggal pengambilan.

53. **Bagaimana sistem memilih kantong darah?**  
    Berdasarkan kecocokan golongan darah, rhesus, status tersedia, dan belum kedaluwarsa.

54. **Mengapa kantong diurutkan berdasarkan tanggal kedaluwarsa?**  
    Agar kantong dengan masa kedaluwarsa paling dekat diprioritaskan.

55. **Apa yang terjadi jika stok kurang?**  
    Permintaan diberi status `TIDAK_TERPENUHI` dan proses pengeluaran tidak dilanjutkan.

56. **Apa yang terjadi jika stok cukup?**  
    Sistem membuat transaksi, mengubah kantong menjadi `TERPAKAI`, mencatat detail transaksi, dan mengubah permintaan menjadi `TERPENUHI`.

57. **Mengapa satu kantong tidak boleh keluar dua kali?**  
    Karena setelah dipakai statusnya berubah dari `TERSEDIA` menjadi `TERPAKAI`, sehingga tidak lagi memenuhi syarat pencarian stok.

58. **Apa fungsi `FOR UPDATE`?**  
    Mengunci baris yang dipilih selama transaksi agar proses lain tidak mengubah/mengambil baris yang sama secara bersamaan.

59. **Mengapa transaksi database diperlukan saat pengeluaran?**  
    Karena ada beberapa perubahan yang harus berhasil bersama-sama. Jika salah satu gagal, perubahan dapat dibatalkan dengan rollback.

60. **Mengapa akun nonaktif tidak bisa login?**  
    Karena service login memeriksa `status_aktif` sebelum memverifikasi password.

61. **Mengapa admin tidak boleh dinonaktifkan melalui menu?**  
    Untuk mencegah sistem kehilangan akun administrator utama melalui fitur tersebut.

62. **Mengapa password sementara mewajibkan penggantian?**  
    Agar password yang dibuat admin tidak terus dipakai oleh pemilik akun.

### E. Pertanyaan keamanan dan validasi

63. **Apakah password disimpan dalam bentuk teks biasa?**  
    Tidak. Program menyimpan hasil hash password beserta salt dan parameter derivasi.

64. **Apa itu salt?**  
    Nilai acak yang ditambahkan dalam proses derivasi password agar password sama tidak otomatis menghasilkan hash tersimpan yang sama.

65. **Apa itu hash password?**  
    Hasil fungsi satu arah untuk memverifikasi password tanpa menyimpan password asli.

66. **Mengapa password tidak dienkripsi lalu didekripsi?**  
    Karena sistem hanya perlu memverifikasi kecocokan password, bukan mengembalikan password asli. Hash password lebih sesuai untuk tujuan itu.

67. **Apa fungsi validasi input?**  
    Mencegah data kosong, format salah, atau nilai yang tidak sesuai aturan masuk ke proses berikutnya.

68. **Apa fungsi `try/except`?**  
    Menangani error agar aplikasi dapat memberi pesan atau melakukan rollback ketika proses gagal.

69. **Apa perbedaan `raise` dan `return`?**  
    `return` mengembalikan nilai dari fungsi, sedangkan `raise` memunculkan exception.

70. **Apa itu SQL injection?**  
    Serangan dengan menyisipkan SQL melalui input. Parameter query `%s` membantu mencegah input diperlakukan sebagai bagian dari perintah SQL.

71. **Apakah penggunaan role pada menu sudah cukup untuk keamanan?**  
    Menu role membantu, tetapi pemeriksaan izin juga harus dilakukan pada operasi/fungsi yang sensitif. Pembatasan tampilan menu saja bukan pengamanan menyeluruh.

### F. Pertanyaan laporan dan struktur program

72. **Library apa yang digunakan untuk PDF?**  
    ReportLab.

73. **Apa fungsi `SimpleDocTemplate`?**  
    Menyusun dokumen PDF berdasarkan ukuran halaman dan margin.

74. **Apa fungsi `Table` dan `TableStyle`?**  
    `Table` membuat tabel, sedangkan `TableStyle` mengatur tampilan tabel.

75. **Mengapa ukuran PDF landscape?**  
    Karena kolom laporan cukup banyak sehingga orientasi mendatar lebih sesuai.

76. **Apa fungsi folder `report`?**  
    Memisahkan proses pembuatan laporan dari alur menu utama.

77. **Mengapa `LaporanGenerator` dibuat abstrak?**  
    Agar semua generator laporan mengikuti kontrak `generate()`, sementara detail format dapat berbeda pada class turunannya.

78. **Apa fungsi `Path`?**  
    Mempermudah pengelolaan path/lokasi file secara lintas sistem operasi.

79. **Apa fungsi `__init__.py`?**  
    Menandai folder sebagai package Python agar modul di dalamnya dapat diorganisasi dan diimpor.

80. **Apa fungsi README?**  
    Memberi petunjuk dan informasi proyek kepada pengguna/developer lain.

### G. Pertanyaan studi kasus/pengujian langsung

81. **Jika username tidak ditemukan, apa hasil login?**  
    Login gagal dan service mengembalikan `None`.

82. **Jika akun ditemukan tetapi nonaktif?**  
    Login juga gagal karena status aktif diperiksa lebih dahulu.

83. **Jika password salah?**  
    Fungsi verifikasi mengembalikan `False`, sehingga login gagal.

84. **Jika status verifikasi diisi `LULUS`, apa yang terjadi?**  
    Validasi menolak karena status yang diperbolehkan hanya `DITERIMA` atau `DITOLAK`.

85. **Jika tanggal kedaluwarsa sama dengan tanggal pengambilan?**  
    Validasi pada proses tambah kantong menolak karena tanggal kedaluwarsa harus lebih besar.

86. **Jika rumah sakit meminta 5 kantong tetapi hanya tersedia 3?**  
    Pengeluaran tidak dilakukan dan permintaan ditandai `TIDAK_TERPENUHI`.

87. **Jika dua petugas memproses permintaan yang sama bersamaan?**  
    Penguncian baris dan transaksi database membantu mencegah pemrosesan ganda pada baris yang sama.

88. **Jika proses gagal setelah transaksi dibuat tetapi sebelum semua kantong diperbarui?**  
    Exception memicu rollback sehingga perubahan dalam transaksi dibatalkan.

89. **Jika laporan tidak memiliki data?**  
    Generator PDF membuat tabel informasi bahwa tidak ada data untuk ditampilkan.

90. **Jika folder output belum ada?**  
    Generator membuat folder induk menggunakan `mkdir(parents=True, exist_ok=True)`.

91. **Bagaimana membuktikan DAO bekerja?**  
    Jalankan fitur yang memanggil DAO, lalu periksa hasilnya di aplikasi dan database.

92. **Bagaimana membuktikan pembatasan role?**  
    Login menggunakan akun dengan role berbeda dan bandingkan menu/fitur yang tersedia.

93. **Bagaimana menguji transaksi stok?**  
    Siapkan permintaan dan stok uji, proses pengeluaran, lalu periksa status kantong, transaksi, detail transaksi, dan status permintaan.

94. **Apa yang harus diperiksa jika koneksi gagal?**  
    Pastikan server database aktif, database tersedia, port benar, kredensial benar, dan dependency `mysql-connector-python` terpasang.

95. **Apa pengembangan berikutnya?**  
    Menambah unit test, validasi bisnis yang lebih lengkap, audit log, backup database, antarmuka GUI/web, serta pengujian keamanan dan hak akses.

## 6. Catatan penting sebelum menghadapi dosen

- Jangan hanya menghafal nama file. Kuasai alur registrasi → login → pemeriksaan → verifikasi → kantong → permintaan → transaksi → laporan.
- Siapkan contoh data untuk tiga role agar dosen dapat mencoba hak akses.
- Pahami perbedaan interface/abstract DAO dan implementasinya.
- Pahami bagaimana `commit`, `rollback`, dan `FOR UPDATE` menjaga konsistensi stok.
- Pastikan database aktif dan file konfigurasi koneksi sesuai komputer yang digunakan.
- Siapkan contoh PDF yang sudah berhasil dibuat.
- Jika dosen menemukan bagian yang belum sempurna, jelaskan kondisi sebenarnya dan rencana perbaikannya.

## 7. Temuan teknis dari source code

1. `dao/base_dao.py` memiliki nama method `inser`, bukan `insert`. Perlu dipertimbangkan untuk diperbaiki jika class ini akan dipakai sebagai kontrak umum.
2. DAO lain memiliki abstract class masing-masing dan implementasinya tidak tampak mewarisi `BaseDAO`. Jadi jangan menyebut `BaseDAO` sebagai induk semua DAO saat ini.
3. Pada `service/authorization.py` tersedia `require_role()`, sedangkan pemeriksaan hak akses harus dipastikan benar-benar dipanggil pada setiap operasi sensitif. Keberadaan fungsi saja belum membuktikan seluruh operasi terlindungi.
4. Pada `main.py`, menu yang ditampilkan dan aturan akses perlu diuji menggunakan akun masing-masing role.
5. Skrip `database.sql` dan migration perlu dijalankan sesuai urutan. Jangan menjalankan migration berulang tanpa memeriksa apakah perubahan sudah diterapkan.

Dokumen ini menjelaskan struktur dan perilaku yang tampak pada source code yang dikirim. Jika perilaku runtime berbeda, jadikan hasil pengujian aktual sebagai acuan.
