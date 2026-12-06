from contextlib import closing
from dao.donor_dao import DonorDAO
from model.donor import Donor
from util.database_connection import DatabaseConnection

class DonorDAOImpl(DonorDAO):
    def insert(self, d):
        sql = """INSERT INTO donor
        (id_pendonor,id_petugas,tanggal_donor,berat_badan,hb,tekanan_darah,
         status_verifikasi,catatan)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute(sql,(d.id_pendonor,d.id_petugas,d.tanggal_donor,
                        d.berat_badan,d.hb,d.tekanan_darah,d.status_verifikasi,d.catatan))
                    new_id = cur.lastrowid
                conn.commit()
                return new_id
            except Exception:
                conn.rollback()
                raise

    def update_verifikasi(self, id_donor, status, catatan=""):
        if status not in {"DITERIMA","DITOLAK"}:
            raise ValueError("Status verifikasi tidak valid.")
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("""UPDATE donor SET status_verifikasi=%s,catatan=%s
                        WHERE id_donor=%s""",(status,catatan,id_donor))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def find_all(self):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM donor ORDER BY tanggal_donor DESC")
            return [self._to_entity(r) for r in cur.fetchall()]

    def find_by_pendonor(self, id_pendonor):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM donor WHERE id_pendonor=%s ORDER BY tanggal_donor DESC",
                        (id_pendonor,))
            return [self._to_entity(r) for r in cur.fetchall()]

    def find_by_id(self, id_donor):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM donor WHERE id_donor=%s",(id_donor,))
            r = cur.fetchone()
            return self._to_entity(r) if r else None

    @staticmethod
    def _to_entity(r):
        return Donor(r["id_donor"],r["id_pendonor"],r["id_petugas"],r["tanggal_donor"],
            float(r["berat_badan"]),float(r["hb"]),r["tekanan_darah"],
            r["status_verifikasi"],r["catatan"] or "")
