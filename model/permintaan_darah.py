from dataclasses import dataclass
from datetime import datetime

@dataclass
class PermintaanDarah:
    id_permintaan: int
    nama_rumah_sakit: str
    kontak: str
    gol_darah: str
    rhesus: str
    jumlah_kantong: int
    tanggal_permintaan: datetime
    status: str
    catatan: str = ""