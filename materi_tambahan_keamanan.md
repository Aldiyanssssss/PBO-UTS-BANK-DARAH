# MATERI TAMBAHAN: MODUL DAN KONSEP KEAMANAN PYTHON

Dokumen ini membahas beberapa modul dan konsep yang muncul di proyek Sistem Bank Darah, tetapi biasanya tidak dibahas secara mendalam pada materi dasar PBO. Fokusnya adalah memahami `hashlib`, `secrets`, `hmac`, `base64`, connection pooling, transaksi database, dan beberapa modul Python lain.

Tujuan dokumen ini bukan sekadar menghafal import, tetapi memahami alasan modul tersebut digunakan dan bagaimana menjelaskannya ketika dosen bertanya.

## 1. `hashlib`

### Apa itu hashlib?
`hashlib` adalah modul bawaan Python yang menyediakan fungsi hash dan fungsi derivasi password. Pada proyek ini, `hashlib.pbkdf2_hmac()` digunakan untuk memproses password.

Potongan kode proyek:

```python
digest = hashlib.pbkdf2_hmac(
    "sha256",
    password.encode("utf-8"),
    salt.encode("utf-8"),
    _ITERATIONS
)
```

### Penjelasan parameter
| Parameter | Arti |
|---|---|
| `"sha256"` | Algoritma hash dasar yang dipakai PBKDF2. |
| `password.encode("utf-8")` | Mengubah string password menjadi bytes. |
| `salt.encode("utf-8")` | Mengubah salt menjadi bytes. |
| `_ITERATIONS` | Jumlah pengulangan proses derivasi, pada kode bernilai 310.000. |

### Apa itu SHA-256?
SHA-256 adalah algoritma hash yang menghasilkan nilai digest berukuran 256 bit. Dalam kode ini SHA-256 dipakai sebagai fungsi hash dasar di dalam PBKDF2-HMAC.

### Apa itu PBKDF2?
PBKDF2 adalah singkatan dari Password-Based Key Derivation Function 2. Fungsinya menghasilkan nilai turunan dari password dengan salt dan jumlah iterasi. Pengulangan membuat proses verifikasi lebih mahal secara komputasi sehingga percobaan password berulang menjadi lebih lambat.

**Poin penting:** kode tidak sekadar melakukan `sha256(password)`. Kode menggunakan PBKDF2-HMAC-SHA256 dengan salt dan iterasi.

## 2. `secrets`

### Apa itu secrets?
`secrets` adalah modul Python untuk menghasilkan nilai acak yang cocok untuk kebutuhan keamanan, misalnya token dan salt.

Kode proyek:

```python
salt = secrets.token_urlsafe(16)
```

`token_urlsafe(16)` menghasilkan token acak yang aman digunakan dalam konteks keamanan dan dapat direpresentasikan sebagai teks yang aman untuk URL.

### Apa itu salt?
Salt adalah nilai acak yang digabungkan ke proses derivasi password. Tujuannya:
- Password yang sama dapat menghasilkan hash tersimpan yang berbeda karena salt berbeda.
- Membuat penggunaan tabel hash yang telah dihitung sebelumnya menjadi lebih sulit.
- Salt tidak harus dirahasiakan; salt disimpan bersama hash agar dapat digunakan saat verifikasi.

**Contoh konsep:** dua pengguna memilih password `rahasia123`. Karena salt masing-masing acak dan berbeda, hasil hash tersimpannya juga berbeda.

## 3. `hmac`

### Apa itu HMAC?
HMAC adalah singkatan dari Hash-based Message Authentication Code. Modul `hmac` pada proyek digunakan untuk membandingkan dua nilai hash dengan cara yang dirancang agar tidak mudah membocorkan informasi melalui perbedaan waktu perbandingan.

Kode proyek:

```python
hmac.compare_digest(actual, expected)
```

- `actual`: hasil derivasi dari password yang baru dimasukkan.
- `expected`: hasil hash yang tersimpan di database.
- Hasil `True`: kedua nilai cocok.
- Hasil `False`: keduanya berbeda.

### Mengapa tidak menggunakan `actual == expected`?
Untuk perbandingan nilai rahasia, `compare_digest()` lebih tepat karena dirancang untuk mengurangi risiko timing attack dibandingkan perbandingan string biasa.

## 4. `base64`

### Apa itu Base64?
Base64 adalah cara mengubah data biner menjadi representasi teks. Base64 bukan enkripsi dan bukan hash.

Kode proyek:

```python
encoded = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
```

Penjelasan:
1. `urlsafe_b64encode(digest)`: mengubah bytes hasil derivasi menjadi teks Base64 yang aman untuk URL.
2. `.decode("ascii")`: mengubah bytes Base64 menjadi string.
3. `.rstrip("=")`: menghapus karakter padding `=` di bagian akhir.

Mengapa dipakai? Agar hasil digest bytes lebih mudah disimpan dalam kolom teks database.

## 5. Mengapa format hash disimpan dengan tanda `$`?

Kode:

```python
return f"pbkdf2_sha256${_ITERATIONS}${salt}${encoded}"
```

Format tersebut menyimpan empat informasi:
1. Nama algoritma/format: `pbkdf2_sha256`.
2. Jumlah iterasi.
3. Salt.
4. Hasil derivasi password yang sudah di-encode.

Ketika login, `verify_password()` memecah string tersebut:

```python
algorithm, iterations, salt, expected = stored.split("$", 3)
```

Dengan demikian, program mengetahui parameter yang harus digunakan untuk menghitung ulang password.

## 6. Bagaimana proses registrasi dan login bekerja?

### Registrasi
1. Pengguna memasukkan password.
2. `AuthService` memanggil `hash_password()`.
3. Fungsi membuat salt acak dengan `secrets`.
4. Password diproses dengan PBKDF2-HMAC-SHA256 melalui `hashlib`.
5. Hasil digest diubah menjadi teks dengan `base64`.
6. String hasilnya dikirim ke DAO.
7. DAO menyimpan string hash ke database, bukan password asli.

### Login
1. Pengguna memasukkan username dan password.
2. `AuthService` mencari akun melalui `AuthDAO`.
3. Sistem memeriksa apakah akun ditemukan dan aktif.
4. `verify_password()` membaca algoritma, iterasi, salt, dan hash tersimpan.
5. Password input diproses kembali dengan parameter yang sama.
6. `hmac.compare_digest()` membandingkan hasil aktual dan hasil tersimpan.
7. Jika cocok, login berhasil.

## 7. Perbedaan istilah keamanan

| Istilah | Pengertian | Digunakan untuk |
|---|---|---|
| Hashing | Menghasilkan representasi satu arah dari data. | Verifikasi password. |
| Encryption | Mengubah data dengan kunci agar dapat dikembalikan melalui dekripsi. | Data yang perlu dibaca kembali oleh pihak berizin. |
| Encoding | Mengubah bentuk representasi data. | Mengubah bytes menjadi teks, misalnya Base64. |
| Salt | Nilai acak yang digunakan dalam derivasi password. | Membuat hasil hash password tidak identik untuk password yang sama. |
| Token | Nilai yang mewakili suatu akses/identitas atau nilai acak. | Autentikasi atau verifikasi, tergantung desain. |
| HMAC | Kode autentikasi berbasis hash dan kunci. | Integritas/autentikasi pesan; pada proyek dipakai `compare_digest` untuk membandingkan digest. |

**Kesalahan yang sering terjadi:** mengatakan Base64 adalah enkripsi, mengatakan hash dapat di-decrypt, atau mengatakan salt harus dirahasiakan. Ketiganya tidak tepat.

## 8. `getpass`

Pada `main.py` terdapat:

```python
import getpass
```

`getpass.getpass()` meminta input password tanpa menampilkan karakter yang diketik ke terminal. Ini mengurangi risiko password terlihat oleh orang yang melihat layar.

`getpass` tidak melakukan hashing atau enkripsi. Tugasnya hanya menyembunyikan tampilan input password.

## 9. `os.getenv`

Pada `database_connection.py`:

```python
host = os.getenv("DB_HOST", "localhost")
```

`os.getenv()` membaca environment variable dari sistem operasi. Jika variabel tidak tersedia, nilai default setelah koma digunakan.

Contoh variabel:
- `DB_HOST`: alamat server database.
- `DB_PORT`: port database.
- `DB_USER`: username database.
- `DB_PASSWORD`: password database.
- `DB_NAME`: nama database.

Keuntungan: konfigurasi tidak harus ditulis permanen di source code. Untuk penggunaan nyata, password database sebaiknya tidak disimpan di repository publik.

## 10. Connection pooling

Kode proyek menggunakan:

```python
from mysql.connector import pooling
```

Connection pooling adalah teknik menyediakan kumpulan koneksi database yang dapat dipakai bergantian.

Pada proyek:
- Nama pool: `bank_darah_pool`.
- Ukuran pool: `5`.
- `get_connection()` mengambil koneksi dari pool.

Manfaat:
- Mengurangi proses membuat koneksi baru berulang kali.
- Mengelola pemakaian koneksi lebih teratur.
- Dapat membantu performa ketika aplikasi melakukan banyak operasi database.

Pool bukan berarti semua query berjalan bersamaan. Jumlah koneksi yang dapat dipinjam dibatasi oleh ukuran pool.

## 11. `contextlib.closing`

Beberapa DAO mengimpor:

```python
from contextlib import closing
```

`closing(obj)` memastikan method `close()` dipanggil ketika blok `with` selesai, termasuk ketika terjadi exception.

Contoh:

```python
with closing(conn.cursor()) as cur:
    cur.execute("SELECT ...")
```

Tujuannya agar cursor atau koneksi tidak dibiarkan terbuka setelah selesai digunakan.

Catatan: `closing` berbeda dari context manager transaksi. Ia mengurus pemanggilan `close()`, bukan otomatis melakukan `commit()`.

## 12. Transaksi database: `commit`, `rollback`, dan ACID

### `commit()`
Menyimpan perubahan transaksi ke database.

### `rollback()`
Membatalkan perubahan transaksi yang belum disimpan dengan commit.

### Mengapa penting pada pengeluaran darah?
Satu proses pengeluaran dapat:
- Membuat transaksi baru.
- Mengubah status beberapa kantong.
- Membuat beberapa detail transaksi.
- Mengubah status permintaan.

Jika proses berhenti di tengah, data bisa tidak konsisten. Karena itu operasi tersebut dikelompokkan dalam satu transaksi database.

### ACID
| Sifat | Makna sederhana |
|---|---|
| Atomicity | Semua langkah transaksi berhasil bersama-sama atau dibatalkan. |
| Consistency | Transaksi menjaga aturan/konsistensi data. |
| Isolation | Transaksi yang berjalan bersamaan tidak saling merusak hasil. |
| Durability | Setelah commit berhasil, perubahan tersimpan secara permanen sesuai kemampuan database. |

## 13. `SELECT ... FOR UPDATE`

Dalam `transaksi_darah_dao_impl.py` digunakan query:

```sql
SELECT *
FROM kantong_darah
WHERE ...
FOR UPDATE
```

`FOR UPDATE` meminta database mengunci baris yang dipilih selama transaksi berlangsung (dengan syarat engine dan isolation level mendukungnya).

Tujuan dalam sistem:
- Mengurangi kemungkinan dua petugas mengambil kantong yang sama secara bersamaan.
- Menjaga agar status stok tidak berubah secara tidak terkontrol selama transaksi.

Penguncian harus dipakai dalam transaksi yang benar dan didukung storage engine yang sesuai, misalnya InnoDB.

## 14. `Path` dari `pathlib`

Pada file laporan:

```python
from pathlib import Path
```

`Path` digunakan untuk membentuk dan mengelola lokasi file dengan cara yang lebih nyaman daripada menggabungkan string path secara manual.

Contoh di proyek:
- `Path(path).parent`: mengambil folder induk file.
- `mkdir(parents=True, exist_ok=True)`: membuat folder yang belum ada.
- `resolve()`: memperoleh path absolut.

## 15. `ABC` dan `abstractmethod`

Beberapa file menggunakan:

```python
from abc import ABC, abstractmethod
```

- `ABC`: class dasar untuk membuat abstract base class.
- `@abstractmethod`: menandai method yang harus diimplementasikan oleh class turunan.

Contoh pada proyek:
- `Pengguna.get_role()`
- `DonorDAO.insert()`
- `LaporanGenerator.generate()`

Konsep ini termasuk materi PBO, tetapi implementasinya menggunakan modul `abc` dari Python.

## 16. `dataclasses`

Pada model digunakan:

```python
from dataclasses import dataclass
```

`@dataclass` membantu membuat class penampung data. Python otomatis menyediakan beberapa method umum, terutama `__init__`, berdasarkan atribut yang dideklarasikan.

Contoh:

```python
@dataclass
class Donor:
    id_donor: int
    id_pendonor: int
    status_verifikasi: str = "MENUNGGU"
```

Atribut yang memiliki nilai default harus diletakkan setelah atribut wajib yang tidak memiliki default.

## 17. `ReportLab`

ReportLab adalah library Python untuk membuat dokumen PDF.

Komponen yang dipakai proyek:
- `SimpleDocTemplate`: kerangka dokumen.
- `A4`, `landscape`: ukuran dan orientasi halaman.
- `Paragraph`: teks/paragraf.
- `Spacer`: jarak antar elemen.
- `Table`: tabel.
- `TableStyle`: pengaturan tampilan tabel.
- `colors`: warna.

`doc.build(story)` menyusun elemen-elemen yang sudah dimasukkan ke dalam `story` menjadi PDF.

## 18. Pertanyaan dosen tentang materi tambahan

1. **Apa fungsi hashlib?**  
   Modul untuk fungsi hash dan derivasi password. Di proyek dipakai untuk PBKDF2-HMAC-SHA256.

2. **Apakah kode memakai SHA-256 biasa?**  
   Tidak. Kode menggunakan PBKDF2-HMAC dengan SHA-256 sebagai algoritma dasarnya.

3. **Apa kepanjangan PBKDF2?**  
   Password-Based Key Derivation Function 2.

4. **Mengapa password perlu salt?**  
   Agar password sama tidak menghasilkan nilai tersimpan yang sama dan agar serangan berbasis tabel hash lebih sulit.

5. **Apakah salt harus disembunyikan?**  
   Tidak. Salt boleh disimpan bersama hash; yang penting salt dibuat acak dan unik.

6. **Apa fungsi secrets?**  
   Menghasilkan nilai acak yang sesuai untuk kebutuhan keamanan.

7. **Mengapa tidak memakai random biasa untuk salt?**  
   `secrets` dirancang untuk menghasilkan nilai acak yang aman secara kriptografis, sedangkan `random` ditujukan untuk kebutuhan acak umum/simulasi.

8. **Apa fungsi hmac pada program?**  
   Memakai `compare_digest()` untuk membandingkan nilai hash secara lebih aman dari sisi timing.

9. **Apa itu timing attack?**  
   Serangan yang mencoba menyimpulkan informasi rahasia dari perbedaan waktu proses suatu operasi.

10. **Apa fungsi base64?**  
    Mengubah bytes menjadi representasi teks, bukan mengenkripsi data.

11. **Apakah Base64 bisa di-decode?**  
    Bisa, karena Base64 adalah encoding, bukan enkripsi.

12. **Apakah hash bisa dikembalikan menjadi password asli?**  
    Tidak secara normal. Hash password dirancang sebagai proses satu arah.

13. **Mengapa iterasi PBKDF2 dibuat banyak?**  
    Untuk meningkatkan biaya komputasi setiap percobaan password.

14. **Apa risiko jika iterasi terlalu rendah?**  
    Percobaan password dapat dilakukan lebih cepat oleh penyerang.

15. **Apa risiko jika iterasi terlalu tinggi?**  
    Proses login dan registrasi dapat menjadi lambat dan membebani server.

16. **Mengapa format hash menyimpan nama algoritma dan iterasi?**  
    Agar program mengetahui cara memverifikasi password dan parameter yang dipakai saat hash dibuat.

17. **Apa fungsi encode UTF-8?**  
    Mengubah teks menjadi bytes agar dapat diproses oleh fungsi kriptografi.

18. **Apa fungsi decode ASCII?**  
    Mengubah bytes hasil Base64 menjadi string teks.

19. **Apa fungsi `rstrip("=")`?**  
    Menghapus padding `=` di akhir hasil Base64.

20. **Apa fungsi getpass?**  
    Meminta password tanpa menampilkan karakter yang diketik di terminal.

21. **Apakah getpass mengamankan password di database?**  
    Tidak. Getpass hanya menyembunyikan tampilan input. Pengamanan penyimpanan dilakukan oleh proses hash password.

22. **Apa fungsi os.getenv?**  
    Membaca konfigurasi dari environment variable.

23. **Mengapa konfigurasi database tidak ditulis langsung semua di kode?**  
    Agar konfigurasi dapat disesuaikan per komputer/lingkungan tanpa mengubah source code.

24. **Apa itu connection pooling?**  
    Pengelolaan kumpulan koneksi database yang dapat digunakan kembali.

25. **Mengapa pool berukuran 5?**  
    Pada source code proyek ukuran pool dikonfigurasi 5. Nilai ini merupakan keputusan konfigurasi, bukan angka wajib untuk semua aplikasi.

26. **Apa yang terjadi jika semua koneksi pool sedang dipakai?**  
    Permintaan koneksi tambahan dapat menunggu atau gagal sesuai perilaku dan konfigurasi connector.

27. **Apa fungsi contextlib.closing?**  
    Memastikan objek yang memiliki method `close()` ditutup saat blok selesai.

28. **Apakah closing otomatis commit?**  
    Tidak. Commit tetap harus dipanggil secara eksplisit.

29. **Apa perbedaan commit dan rollback?**  
    Commit menyimpan perubahan; rollback membatalkan perubahan yang belum di-commit.

30. **Apa itu ACID?**  
    Atomicity, Consistency, Isolation, Durability.

31. **Mengapa transaksi dibutuhkan ketika mengeluarkan darah?**  
    Karena perubahan transaksi, kantong, detail, dan permintaan harus konsisten sebagai satu proses.

32. **Apa fungsi FOR UPDATE?**  
    Mengunci baris yang dipilih selama transaksi agar tidak diproses bersamaan secara tidak aman.

33. **Apakah FOR UPDATE bekerja tanpa transaksi?**  
    Pengaruh pengunciannya bergantung pada konteks transaksi dan engine database. Karena itu kode memulai transaksi sebelum query tersebut.

34. **Apa fungsi Path?**  
    Mengelola lokasi file dan folder secara lebih terstruktur.

35. **Apa fungsi mkdir(parents=True, exist_ok=True)?**  
    Membuat folder induk yang belum ada dan tidak error jika folder tujuan sudah tersedia.

36. **Apa fungsi ABC?**  
    Menjadi dasar pembuatan abstract base class.

37. **Apa fungsi abstractmethod?**  
    Menandai method yang wajib diimplementasikan class turunan.

38. **Apa fungsi dataclass?**  
    Mengurangi penulisan kode boilerplate untuk class penampung data.

39. **Apa fungsi ReportLab?**  
    Membuat dokumen PDF dari program Python.

40. **Apa perbedaan encoding, hashing, dan encryption?**  
    Encoding mengubah representasi data, hashing menghasilkan nilai satu arah, encryption mengubah data menggunakan kunci agar dapat didekripsi kembali.

## 19. Jawaban singkat jika dosen meminta menjelaskan `password_utils.py`

"File `password_utils.py` digunakan untuk mengamankan password. Saat registrasi, sistem membuat salt acak menggunakan `secrets`, lalu memproses password menggunakan PBKDF2-HMAC-SHA256 dari `hashlib` dengan jumlah iterasi 310.000. Hasilnya diubah menjadi teks menggunakan Base64 dan disimpan ke database. Saat login, password yang dimasukkan diproses ulang dengan salt dan iterasi yang sama, kemudian dibandingkan menggunakan `hmac.compare_digest()`. Jadi database tidak menyimpan password asli."

## 20. Catatan keamanan tambahan

- Jangan mengunggah password database atau file konfigurasi rahasia ke repository publik.
- Jangan menyimpan password pengguna dalam bentuk teks biasa.
- Jangan menganggap Base64 sebagai enkripsi.
- Jangan membuat salt sendiri dari waktu atau username; gunakan sumber acak yang tepat.
- Jangan mengurangi jumlah iterasi tanpa alasan dan pengujian.
- Batasi hak akses database sesuai kebutuhan aplikasi.
- Gunakan backup database dan uji pemulihannya.
- Pastikan setiap fitur sensitif memeriksa role di sisi logika aplikasi, bukan hanya menyembunyikan nomor menu.
