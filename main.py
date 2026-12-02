from datetime import date
from pathlib import Path

from dao.pendonor_dao_impl import PendonorDAOImpl
from dao.donor_dao_impl import DonorDAOImpl
from dao.kantong_darah_dao_impl import KantongDarahDAOImpl
from dao.permintaan_darah_dao_impl import PermintaanDarahDAOImpl
from dao.transaksi_darah_dao_impl import TransaksiDarahDAOImpl
from model.pengguna import Pendonor
from model.donor import Donor
from model.kantong_darah import KantongDarah
from model.permintaan_darah import PermintaanDarah
from report.laporan_bank_darah_pdf import LaporanBankDarahPDF

OUT = Path("output")
OUT.mkdir(exist_ok=True)

def input_tanggal(teks):
    return date.fromisoformat(input(teks + " (YYYY-MM-DD): ").strip())

def menu():
    pendonor_dao = PendonorDAOImpl()
    donor_dao = DonorDAOImpl()
    kantong_dao = KantongDarahDAOImpl()
    permintaan_dao = PermintaanDarahDAOImpl()
    transaksi_dao = TransaksiDarahDAOImpl()
    reporter = LaporanBankDarahPDF()

    while True:
        print("\\n=== SISTEM BANK DARAH ===")
        print("1. Tambah pendonor")
        print("2. Tampilkan pendonor")
        print("3. Catat pemeriksaan/verifikasi donor")
        print("4. Tampilkan riwayat donor")
        print("5. Tambah kantong darah dari donor diterima")
        print("6. Tampilkan stok kantong darah")
        print("7. Buat permintaan rumah sakit")
        print("8. Tampilkan permintaan")
        print("9. Proses pengeluaran permintaan")
        print("10. Tampilkan transaksi")
        print("11. Cetak laporan stok PDF")
        print("12. Cetak laporan transaksi PDF")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        try:
            if pilih == "1":
                p = Pendonor(None, input("NIK: ").strip(), input("Nama: ").strip(),
                    input_tanggal("Tanggal lahir"), input("Jenis kelamin (L/P): ").upper(),
                    input("Golongan darah (A/B/AB/O): ").upper(),
                    input("Rhesus (+/-): "), input("Alamat: "), input("No. telepon: "))
                print("Pendonor tersimpan dengan ID:", pendonor_dao.insert(p))

            elif pilih == "2":
                for p in pendonor_dao.find_all():
                    print(p.id_pendonor, p.nik, p.nama, p.gol_darah + p.rhesus)

            elif pilih == "3":
                id_pendonor = int(input("ID pendonor: "))
                if not pendonor_dao.find_by_id(id_pendonor):
                    raise ValueError("Pendonor tidak ditemukan.")
                id_petugas = int(input("ID petugas (harus ada di tabel petugas): "))
                d = Donor(None,id_pendonor,id_petugas,input_tanggal("Tanggal donor"),
                    float(input("Berat badan kg (hasil pemeriksaan): ")),
                    float(input("Hb (hasil pemeriksaan): ")),
                    input("Tekanan darah (contoh 120/80): "),
                    "MENUNGGU",input("Catatan: "))
                print("Pemeriksaan donor tercatat dengan ID:", donor_dao.insert(d))
                print("Status awal MENUNGGU. Petugas harus memverifikasi sesuai SOP medis.")
                id_donor = int(input("ID donor untuk verifikasi sekarang (0 untuk nanti): "))
                if id_donor:
                    status = input("Hasil verifikasi (DITERIMA/DITOLAK): ").upper()
                    catatan = input("Catatan verifikasi: ")
                    donor_dao.update_verifikasi(id_donor,status,catatan)
                    print("Status verifikasi diperbarui.")

            elif pilih == "4":
                for d in donor_dao.find_all():
                    print(d.id_donor,d.id_pendonor,d.tanggal_donor,
                          d.status_verifikasi,d.catatan)

            elif pilih == "5":
                id_donor = int(input("ID donor yang statusnya DITERIMA: "))
                d = donor_dao.find_by_id(id_donor)
                if not d or d.status_verifikasi != "DITERIMA":
                    raise ValueError("Kantong hanya dapat dicatat dari donor berstatus DITERIMA.")
                p = pendonor_dao.find_by_id(d.id_pendonor)
                k = KantongDarah(input("Kode kantong: ").strip(),id_donor,
                    p.gol_darah,p.rhesus,input_tanggal("Tanggal ambil"),
                    input_tanggal("Tanggal kedaluwarsa"))
                if k.tanggal_kadaluarsa <= k.tanggal_ambil:
                    raise ValueError("Tanggal kedaluwarsa harus setelah tanggal ambil.")
                kantong_dao.insert(k)
                print("Kantong darah berhasil ditambahkan.")

            elif pilih == "6":
                for k in kantong_dao.find_all():
                    print(k.kode_kantong,k.gol_darah+k.rhesus,
                          k.tanggal_kadaluarsa,k.status)

            elif pilih == "7":
                p = PermintaanDarah(None,input("Nama rumah sakit: ").strip(),
                    input("Kontak: ").strip(),input("Golongan darah: ").upper(),
                    input("Rhesus (+/-): "),int(input("Jumlah kantong: ")),
                    None,"MENUNGGU",input("Catatan: "))
                if p.jumlah_kantong <= 0:
                    raise ValueError("Jumlah kantong harus lebih dari nol.")
                print("Permintaan dibuat dengan ID:",permintaan_dao.insert(p))

            elif pilih == "8":
                for p in permintaan_dao.find_all():
                    print(p.id_permintaan,p.nama_rumah_sakit,
                          p.gol_darah+p.rhesus,p.jumlah_kantong,p.status)

            elif pilih == "9":
                id_petugas = int(input("ID petugas: "))
                id_permintaan = int(input("ID permintaan: "))
                print("Pengeluaran berhasil. ID transaksi:",
                      transaksi_dao.proses_pengeluaran(id_petugas,id_permintaan))

            elif pilih == "10":
                for t in transaksi_dao.find_all():
                    print(t.id_transaksi,t.jenis,t.tanggal_transaksi,t.jumlah_kantong)

            elif pilih == "11":
                path = OUT / "laporan_stok_darah.pdf"
                reporter.generate(kantong_dao.find_all(),path)
                print("PDF dibuat:",path.resolve())

            elif pilih == "12":
                path = OUT / "laporan_transaksi.pdf"
                reporter.generate(transaksi_dao.find_all(),path)
                print("PDF dibuat:",path.resolve())

            elif pilih == "0":
                print("Program selesai.")
                break
            else:
                print("Pilihan tidak dikenal.")
        except Exception as exc:
            print("Terjadi kesalahan:",exc)

if __name__ == "__main__":
    menu()
