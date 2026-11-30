from contextlib import closing
from dao.permintaan_darah_dao import PermintaanDarahDAO
from model.permintaan_darah import PermintaanDarah
from util.database_connection import DatabaseConnection

class PermintaanDarahDAOImpl(PermintaanDarahDAO):
    def insert(self, p):
        sql = """INSERT INTO permintaan_darah
        (nama_rumah_sakit,kontak,gol_darah,rhesus,jumlah_kantong,catatan)
        VALUES (%s,%s,%s,%s,%s,%s)"""
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute(sql,(p.nama_rumah_sakit,p.kontak,p.gol_darah,
                        p.rhesus,p.jumlah_kantong,p.catatan))
                    new_id = cur.lastrowid
                conn.commit()
                return new_id
            except Exception:
                conn.rollback()
                raise

    def update_status(self, id_permintaan, status, catatan=None):
        allowed = {"MENUNGGU","DIPROSES","TERPENUHI","DITOLAK","TIDAK_TERPENUHI"}
        if status not in allowed: raise ValueError("Status permintaan tidak valid")
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("UPDATE permintaan_darah SET status=%s,catatan=%s WHERE id_permintaan=%s",
                                (status,catatan,id_permintaan))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def find_all(self):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM permintaan_darah ORDER BY tanggal_permintaan DESC")
            return [PermintaanDarah(r["id_permintaan"],r["nama_rumah_sakit"],r["kontak"],
                r["gol_darah"],r["rhesus"],r["jumlah_kantong"],r["tanggal_permintaan"],
                r["status"],r["catatan"] or "") for r in cur.fetchall()]
