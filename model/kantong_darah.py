from dataclasses import dataclass
from datetime import date

@dataclass
class KantongDarah:
    kode_kantong: str
    id_donor: int
    gol_darah: str
    rhesus: str
    tanggal_ambil: date
    tanggal_kadaluarsa: date
    status: str = "TERSEDIA"

    def is_expired(self, hari_ini=None):
        hari_ini = hari_ini or date.today()
        return self.tanggal_kadaluarsa < hari_ini

    def is_available(self, hari_ini=None):
        return self.status == "TERSEDIA" and not self.is_expired(hari_ini)
