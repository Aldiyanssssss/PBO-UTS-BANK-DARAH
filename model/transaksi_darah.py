from dataclasses import dataclass
from datetime import datetime

@dataclass
class TransaksiDarah:
    id_transaksi: int
    id_petugas: int
    id_permintaan: int
    jenis: str
    tanggal_transaksi: datetime
    keterangan: str = ""
    jumlah_kantong: int = 0