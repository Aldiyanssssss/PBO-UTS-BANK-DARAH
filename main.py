from datetime import date
from pathlib import Path
import getpass

from dao.auth_dao import AuthDAO
from dao.pendonor_dao_impl import PendonorDAOImpl
from dao.donor_dao_impl import DonorDAOImpl
from dao.kantong_darah_dao_impl import KantongDarahDAOImpl
from dao.permintaan_darah_dao_impl import PermintaanDarahDAOImpl
from dao.transaksi_darah_dao_impl import TransaksiDarahDAOImpl
from model.donor import Donor
from model.kantong_darah import KantongDarah
from model.permintaan_darah import PermintaanDarah
from report.laporan_bank_darah_pdf import LaporanBankDarahPDF
from service.auth_service import AuthService
from service.authorization import ROLE_ADMIN, ROLE_PETUGAS, ROLE_PENDONOR, MENU_BY_ROLE

OUT = Path("output")
OUT.mkdir(exist_ok=True)

auth = AuthService()
auth_dao = AuthDAO()
pendonor_dao = PendonorDAOImpl()
donor_dao = DonorDAOImpl()
kantong_dao = KantongDarahDAOImpl()
permintaan_dao = PermintaanDarahDAOImpl()
transaksi_dao = TransaksiDarahDAOImpl()
reporter = LaporanBankDarahPDF()


def input_tanggal(teks):
    while True:
        nilai = input(f"{teks} (YYYY-MM-DD): ").strip()
        try:
            return date.fromisoformat(nilai)
        except ValueError:
            print("Format tanggal salah. Contoh yang benar: 2007-11-30")


def input_int(teks, minimum=None):
    while True:
        try:
            nilai = int(input(teks).strip())
            if minimum is not None and nilai < minimum:
                print(f"Nilai minimal {minimum}.")
                continue
            return nilai
        except ValueError:
            print("Masukkan angka yang valid.")


def input_password(teks="Password: "):
    try:
        return getpass.getpass(teks)
    except Exception:
        return input(teks)


def registrasi_pendonor():
    print("\n=== REGISTRASI AKUN PENDONOR ===")
    data = {
        "username": input("Username: ").strip(),
        "password": input_password("Password (minimal 8 karakter): "),
    }
    konfirmasi = input_password("Ulangi password: ")
    if data["password"] != konfirmasi:
        raise ValueError("Konfirmasi password tidak sama.")
    data.update({
        "nik": input("NIK: ").strip(),
        "nama": input("Nama lengkap: ").strip(),
        "tanggal_lahir": input_tanggal("Tanggal lahir"),
        "jenis_kelamin": input("Jenis kelamin (L/P): ").strip().upper(),
        "gol_darah": input("Golongan darah (A/B/AB/O): ").strip().upper(),
        "rhesus": input("Rhesus (+/-): ").strip(),
        "alamat": input("Alamat: ").strip(),
        "no_telepon": input("No. telepon: ").strip(),
    })
    if not all([data["username"], data["nik"], data["nama"]]):
        raise ValueError("Username, NIK, dan nama wajib diisi.")
    if data["jenis_kelamin"] not in {"L", "P"}:
        raise ValueError("Jenis kelamin harus L atau P.")
    if data["gol_darah"] not in {"A", "B", "AB", "O"}:
        raise ValueError("Golongan darah tidak valid.")
    if data["rhesus"] not in {"+", "-"}:
        raise ValueError("Rhesus harus + atau -.")
    if data["tanggal_lahir"] >= date.today():
        raise ValueError("Tanggal lahir harus sebelum hari ini.")
    id_pendonor = auth.register_pendonor(data)
    print(f"Registrasi berhasil. ID pendonor: {id_pendonor}")
    print("Akun sudah aktif. Silakan login.")


def login():
    print("\n=== LOGIN SISTEM BANK DARAH ===")
    username = input("Username: ").strip()
    password = input_password()
    user = auth.login(username, password)
    if not user:
        print("Login gagal. Periksa username/password atau status akun.")
        return None

    print(f"\nSelamat datang, {user['nama']} ({user['role']}).")
    if user["wajib_ganti_password"]:
        print("Demi keamanan, password awal wajib diganti.")
        while True:
            baru = input_password("Password baru (minimal 8 karakter): ")
            konfirmasi = input_password("Ulangi password baru: ")
            if baru != konfirmasi:
                print("Konfirmasi password tidak sama.")
                continue
            if baru == password:
                print("Password baru harus berbeda dari password awal.")
                continue
            auth.change_password(user, baru)
            user["wajib_ganti_password"] = 0
            print("Password berhasil diperbarui.")
            break
    return user


def tampilkan_pendonor():
    data = pendonor_dao.find_all()
    if not data:
        print("Belum ada data pendonor.")
        return
    print("\nID | NIK | NAMA | GOLONGAN")
    for p in data:
        print(f"{p.id_pendonor} | {p.nik} | {p.nama} | {p.gol_darah}{p.rhesus}")


def catat_pemeriksaan(id_petugas):
    id_pendonor = input_int("ID pendonor: ", 1)
    if not pendonor_dao.find_by_id(id_pendonor):
        raise ValueError("Pendonor tidak ditemukan.")
    d = Donor(None, id_pendonor, id_petugas, input_tanggal("Tanggal donor"),
              float(input("Berat badan kg: ")), float(input("Hb: ")),
              input("Tekanan darah (contoh 120/80): ").strip(),
              "MENUNGGU", input("Catatan: ").strip())
    if d.berat_badan <= 0 or d.hb <= 0:
        raise ValueError("Berat badan dan Hb harus lebih dari nol.")
    id_donor = donor_dao.insert(d)
    print(f"Pemeriksaan tercatat dengan ID donor: {id_donor}")
    status = input("Hasil verifikasi sekarang (DITERIMA/DITOLAK/kosongkan): ").strip().upper()
    if status:
        donor_dao.update_verifikasi(id_donor, status, input("Catatan verifikasi: ").strip())
        print("Status verifikasi diperbarui.")


def tampilkan_riwayat(id_pendonor=None):
    data = donor_dao.find_by_pendonor(id_pendonor) if id_pendonor else donor_dao.find_all()
    if not data:
        print("Belum ada riwayat donor.")
        return
    for d in data:
        print(f"ID {d.id_donor} | Pendonor {d.id_pendonor} | {d.tanggal_donor} | "
              f"{d.status_verifikasi} | {d.catatan}")


def tambah_kantong():
    id_donor = input_int("ID donor berstatus DITERIMA: ", 1)
    d = donor_dao.find_by_id(id_donor)
    if not d or d.status_verifikasi != "DITERIMA":
        raise ValueError("Kantong hanya dapat dicatat dari donor berstatus DITERIMA.")
    p = pendonor_dao.find_by_id(d.id_pendonor)
    k = KantongDarah(input("Kode kantong: ").strip(), id_donor, p.gol_darah,
                     p.rhesus, input_tanggal("Tanggal ambil"),
                     input_tanggal("Tanggal kedaluwarsa"))
    if not k.kode_kantong:
        raise ValueError("Kode kantong wajib diisi.")
    if k.tanggal_kadaluarsa <= k.tanggal_ambil:
        raise ValueError("Tanggal kedaluwarsa harus setelah tanggal ambil.")
    kantong_dao.insert(k)
    print("Kantong darah berhasil ditambahkan.")


def tampilkan_stok():
    data = kantong_dao.find_all()
    if not data:
        print("Belum ada data kantong darah.")
        return
    for k in data:
        print(f"{k.kode_kantong} | {k.gol_darah}{k.rhesus} | "
              f"Kedaluwarsa {k.tanggal_kadaluarsa} | {k.status}")


def buat_permintaan():
    p = PermintaanDarah(None, input("Nama rumah sakit: ").strip(),
        input("Kontak: ").strip(), input("Golongan darah (A/B/AB/O): ").strip().upper(),
        input("Rhesus (+/-): ").strip(), input_int("Jumlah kantong: ", 1),
        None, "MENUNGGU", input("Catatan: ").strip())
    if not p.nama_rumah_sakit:
        raise ValueError("Nama rumah sakit wajib diisi.")
    if p.gol_darah not in {"A", "B", "AB", "O"} or p.rhesus not in {"+", "-"}:
        raise ValueError("Golongan darah atau rhesus tidak valid.")
    print("Permintaan dibuat dengan ID:", permintaan_dao.insert(p))


def tampilkan_permintaan():
    data = permintaan_dao.find_all()
    if not data:
        print("Belum ada permintaan rumah sakit.")
        return
    for p in data:
        print(f"{p.id_permintaan} | {p.nama_rumah_sakit} | "
              f"{p.gol_darah}{p.rhesus} | {p.jumlah_kantong} | {p.status}")


def proses_permintaan(id_petugas):
    if not id_petugas:
        raise ValueError("Akun ini belum terhubung dengan data petugas.")
    id_permintaan = input_int("ID permintaan: ", 1)
    print("Pengeluaran berhasil. ID transaksi:",
          transaksi_dao.proses_pengeluaran(id_petugas, id_permintaan))


def tampilkan_transaksi():
    data = transaksi_dao.find_all()
    if not data:
        print("Belum ada transaksi.")
        return
    for t in data:
        print(f"{t.id_transaksi} | {t.jenis} | {t.tanggal_transaksi} | "
              f"{t.jumlah_kantong} kantong")


def cetak_laporan(jenis):
    if jenis == "stok":
        path = OUT / "laporan_stok_darah.pdf"
        reporter.generate(kantong_dao.find_all(), path)
    else:
        path = OUT / "laporan_transaksi.pdf"
        reporter.generate(transaksi_dao.find_all(), path)
    print("PDF berhasil dibuat:", path.resolve())


def manajemen_pengguna():
    print("\n=== DAFTAR PENGGUNA ===")
    users = auth_dao.list_users()
    for u in users:
        status = "AKTIF" if u["status_aktif"] else "NONAKTIF"
        print(f"{u['id_pengguna']} | {u['username']} | {u['nama']} | "
              f"{u['role']} | {status}")
    print("\n1. Tambah Petugas Medis")
    print("2. Aktifkan/nonaktifkan akun")
    print("3. Reset password pengguna")
    print("0. Kembali")
    pilih = input("Pilih: ").strip()
    if pilih == "1":
        nama = input("Nama petugas: ").strip()
        username = input("Username: ").strip()
        password = input_password("Password awal (minimal 8 karakter): ")
        jabatan = input("Jabatan: ").strip() or "Petugas Medis"
        if not nama or not username:
            raise ValueError("Nama dan username wajib diisi.")
        id_petugas = auth.create_petugas(username, password, nama, jabatan)
        print(f"Akun Petugas Medis berhasil dibuat. ID petugas: {id_petugas}")
        print("Petugas wajib mengganti password saat login pertama.")
    elif pilih == "2":
        id_user = input_int("ID pengguna: ", 1)
        if id_user == int(user_saat_ini["id_pengguna"]):
            raise ValueError("Admin tidak dapat menonaktifkan akunnya sendiri.")
        aktif = input("Ketik AKTIF atau NONAKTIF: ").strip().upper()
        if aktif not in {"AKTIF", "NONAKTIF"}:
            raise ValueError("Pilihan status tidak valid.")
        if not auth_dao.set_user_status(id_user, aktif == "AKTIF"):
            print("Akun tidak ditemukan atau akun Admin PMI tidak dapat diubah.")
        else:
            print("Status akun berhasil diperbarui.")
    elif pilih == "3":
        id_user = input_int("ID pengguna yang akan di-reset: ", 1)
        password_baru = input_password("Password sementara baru (minimal 8 karakter): ")
        if auth.reset_password(id_user, password_baru):
            print("Password berhasil di-reset. Pengguna wajib menggantinya saat login.")
        else:
            print("Pengguna tidak ditemukan atau akun Admin PMI tidak dapat di-reset melalui menu ini.")


def menu_pendonor(user):
    id_pendonor = auth_dao.find_pendonor_id(user["id_pengguna"])
    while True:
        print("\n=== MENU PENDONOR ===")
        print("1. Lihat profil saya")
        print("2. Lihat riwayat donor saya")
        print("0. Logout")
        pilih = input("Pilih menu: ").strip()
        try:
            if pilih == "1":
                p = pendonor_dao.find_by_id(id_pendonor)
                print(f"ID: {p.id_pendonor} | NIK: {p.nik} | Nama: {p.nama}")
                print(f"Golongan darah: {p.gol_darah}{p.rhesus} | Telepon: {p.no_telepon}")
                print(f"Alamat: {p.alamat}")
            elif pilih == "2":
                tampilkan_riwayat(id_pendonor)
            elif pilih == "0":
                break
            else:
                print("Pilihan tidak tersedia.")
        except Exception as exc:
            print("Terjadi kesalahan:", exc)


def menu_operasional(user):
    global user_saat_ini
    user_saat_ini = user
    id_petugas = auth_dao.find_petugas_id(user["id_pengguna"])
    role = user["role"]

    if role == ROLE_ADMIN:
        judul = "ADMIN PMI"
    else:
        judul = "PETUGAS MEDIS"

    while True:
        print(f"\n=== MENU {judul} ===")
        if role == ROLE_ADMIN:
            print("1. Manajemen pengguna")
        print("2. Tampilkan pendonor")
        print("3. Catat pemeriksaan/verifikasi donor")
        print("4. Tampilkan riwayat donor")
        print("5. Tambah kantong darah dari donor diterima")
        print("6. Tampilkan stok kantong darah")
        print("7. Buat permintaan rumah sakit")
        print("8. Tampilkan permintaan")
        if role == ROLE_ADMIN:
            print("9. Proses pengeluaran permintaan")
        print("10. Tampilkan transaksi")
        if role == ROLE_ADMIN:
            print("11. Cetak laporan stok PDF")
            print("12. Cetak laporan transaksi PDF")
        print("0. Logout")
        pilih = input("Pilih menu: ").strip()

        if pilih not in MENU_BY_ROLE[role]:
            print("Akses ditolak atau pilihan tidak tersedia.")
            continue
        try:
            if pilih == "1" and role == ROLE_ADMIN:
                manajemen_pengguna()
            elif pilih == "2":
                tampilkan_pendonor()
            elif pilih == "3":
                if not id_petugas:
                    raise ValueError("Akun belum memiliki data petugas.")
                catat_pemeriksaan(id_petugas)
            elif pilih == "4":
                tampilkan_riwayat()
            elif pilih == "5":
                tambah_kantong()
            elif pilih == "6":
                tampilkan_stok()
            elif pilih == "7":
                buat_permintaan()
            elif pilih == "8":
                tampilkan_permintaan()
            elif pilih == "9" and role == ROLE_ADMIN:
                proses_permintaan(id_petugas)
            elif pilih == "10":
                tampilkan_transaksi()
            elif pilih == "11" and role == ROLE_ADMIN:
                cetak_laporan("stok")
            elif pilih == "12" and role == ROLE_ADMIN:
                cetak_laporan("transaksi")
            elif pilih == "0":
                break
        except Exception as exc:
            print("Terjadi kesalahan:", exc)


def main():
    while True:
        print("\n================================")
        print("       SISTEM BANK DARAH")
        print("================================")
        print("1. Login")
        print("2. Registrasi Pendonor")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()
        try:
            if pilih == "1":
                user = login()
                if user:
                    if user["role"] == ROLE_PENDONOR:
                        menu_pendonor(user)
                    elif user["role"] in {ROLE_ADMIN, ROLE_PETUGAS}:
                        menu_operasional(user)
                    else:
                        print("Role akun tidak dikenali.")
            elif pilih == "2":
                registrasi_pendonor()
            elif pilih == "0":
                print("Program selesai.")
                break
            else:
                print("Pilihan tidak dikenal.")
        except Exception as exc:
            print("Terjadi kesalahan:", exc)


if __name__ == "__main__":
    user_saat_ini = None
    main()
