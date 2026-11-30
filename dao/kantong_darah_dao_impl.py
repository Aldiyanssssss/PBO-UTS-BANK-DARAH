from contextlib import closing
from dao.kantong_darah_dao import KantongDarahDAO
from model.kantong_darah import KantongDarah
from util.database_connection import DatabaseConnection

class KantongDarahDAOImpl(KantongDarahDAO):
    def insert(self, k):
        sql = """INSERT INTO kantong_darah
        (kode_kantong,id_donor,gol_darah,rhesus,tanggal_ambil,tanggal_kadaluarsa,status)
        VALUES (%s,%s,%s,%s,%s,%s,%s)"""
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute(sql,(k.kode_kantong,k.id_donor,k.gol_darah,k.rhesus,
                        k.tanggal_ambil,k.tanggal_kadaluarsa,k.status))
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def update_status(self, kode_kantong, status):
        allowed = {"TERSEDIA","DIPESAN","TERPAKAI","KADALUARSA","KARANTINA"}
        if status not in allowed: raise ValueError("Status kantong tidak valid")
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("UPDATE kantong_darah SET status=%s WHERE kode_kantong=%s",
                                (status,kode_kantong))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def delete(self, kode_kantong):
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("DELETE FROM kantong_darah WHERE kode_kantong=%s",(kode_kantong,))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def find_all(self):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM kantong_darah ORDER BY tanggal_kadaluarsa")
            return [self._to_entity(r) for r in cur.fetchall()]

    def find_available(self, gol_darah, rhesus, jumlah):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("""SELECT * FROM kantong_darah
                WHERE gol_darah=%s AND rhesus=%s AND status='TERSEDIA'
                AND tanggal_kadaluarsa >= CURDATE()
                ORDER BY tanggal_kadaluarsa ASC LIMIT %s""",
                (gol_darah,rhesus,jumlah))
            return [self._to_entity(r) for r in cur.fetchall()]

    def hitung_stok_by_goldar(self):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("""SELECT gol_darah,rhesus,COUNT(*) AS jumlah
                FROM kantong_darah WHERE status='TERSEDIA'
                AND tanggal_kadaluarsa >= CURDATE()
                GROUP BY gol_darah,rhesus ORDER BY gol_darah,rhesus""")
            return cur.fetchall()

    @staticmethod
    def _to_entity(r):
        return KantongDarah(r["kode_kantong"],r["id_donor"],r["gol_darah"],r["rhesus"],
            r["tanggal_ambil"],r["tanggal_kadaluarsa"],r["status"])
