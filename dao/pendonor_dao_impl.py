from contextlib import closing
from dao.pendonor_dao import PendonorDAO
from model.pengguna import Pendonor
from util.database_connection import DatabaseConnection

class PendonorDAOImpl(PendonorDAO):
    def insert(self, p):
        sql = """INSERT INTO pendonor
        (nik,nama,tanggal_lahir,jenis_kelamin,gol_darah,rhesus,alamat,no_telepon)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute(sql, (p.nik,p.nama,p.tanggal_lahir,p.jenis_kelamin,
                                      p.gol_darah,p.rhesus,p.alamat,p.no_telepon))
                    new_id = cur.lastrowid
                conn.commit()
                return new_id
            except Exception:
                conn.rollback()
                raise

    def update(self, p):
        sql = """UPDATE pendonor SET nik=%s,nama=%s,tanggal_lahir=%s,
        jenis_kelamin=%s,gol_darah=%s,rhesus=%s,alamat=%s,no_telepon=%s
        WHERE id_pendonor=%s"""
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute(sql, (p.nik,p.nama,p.tanggal_lahir,p.jenis_kelamin,
                        p.gol_darah,p.rhesus,p.alamat,p.no_telepon,p.id_pendonor))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def delete(self, id_pendonor):
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("DELETE FROM pendonor WHERE id_pendonor=%s", (id_pendonor,))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def find_by_id(self, id_pendonor):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM pendonor WHERE id_pendonor=%s", (id_pendonor,))
            row = cur.fetchone()
            return self._to_entity(row) if row else None

    def find_all(self):
        with closing(DatabaseConnection.get_connection()) as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT * FROM pendonor ORDER BY nama")
            return [self._to_entity(row) for row in cur.fetchall()]

    @staticmethod
    def _to_entity(r):
        return Pendonor(r["id_pendonor"],r["nik"],r["nama"],r["tanggal_lahir"],
            r["jenis_kelamin"],r["gol_darah"],r["rhesus"],r["alamat"],r["no_telepon"],
            r["id_pengguna"])
