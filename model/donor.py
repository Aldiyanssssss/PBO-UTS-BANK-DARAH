from dataclasses import dataclass
from datetime import date

@dataclass
class Donor:
    id_donor: int
    id_pendonor: int
    id_petugas: int
    tanggal_donor: date
    berat_badan: float
    hb: float
    tekanan_darah: str
    status_verifikasi: str = "MENUNGGU"
    catatan: str = ""

    def verifikasi(self, status, catatan=""):
        if status not in {"DITERIMA", "DITOLAK"}:
            raise ValueError("Status verifikasi harus DITERIMA atau DITOLAK.")
        self.status_verifikasi = status
        self.catatan = catatan