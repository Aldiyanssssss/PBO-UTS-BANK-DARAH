from contextlib import closing
from util.database_connection import DatabaseConnection

class AuthDAO:
    def find_by_username(self, username):
        with closing(DatabaseConnection.get_connection()) as conn:
            with closing(conn.cursor(dictionary=True)) as cur:
                cur.execute("""SELECT id_pengguna, username, password_hash, nama,
                    role, wajib_ganti_password, status_aktif
                    FROM pengguna WHERE username=%s LIMIT 1""", (username,))
                return cur.fetchone()

    def change_password(self, id_pengguna, password_hash):
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("""UPDATE pengguna SET password_hash=%s,
                        wajib_ganti_password=0 WHERE id_pengguna=%s""",
                        (password_hash, id_pengguna))
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def register_pendonor(self, username, password_hash, nik, nama,
                          tanggal_lahir, jenis_kelamin, gol_darah, rhesus,
                          alamat, no_telepon):
        conn = DatabaseConnection.get_connection()
        try:
            with closing(conn.cursor()) as cur:
                cur.execute("""INSERT INTO pengguna
                    (username,password_hash,nama,role,wajib_ganti_password,status_aktif)
                    VALUES (%s,%s,%s,'PENDONOR',0,1)""",
                    (username,password_hash,nama))
                id_pengguna = cur.lastrowid
                cur.execute("""INSERT INTO pendonor
                    (id_pengguna,nik,nama,tanggal_lahir,jenis_kelamin,
                     gol_darah,rhesus,alamat,no_telepon)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (id_pengguna,nik,nama,tanggal_lahir,jenis_kelamin,
                     gol_darah,rhesus,alamat,no_telepon))
                id_pendonor = cur.lastrowid
            conn.commit()
            return id_pendonor
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def create_petugas(self, username, password_hash, nama, jabatan):
        conn = DatabaseConnection.get_connection()
        try:
            with closing(conn.cursor()) as cur:
                cur.execute("""INSERT INTO pengguna
                    (username,password_hash,nama,role,wajib_ganti_password,status_aktif)
                    VALUES (%s,%s,%s,'PETUGAS_MEDIS',1,1)""",
                    (username,password_hash,nama))
                id_pengguna = cur.lastrowid
                cur.execute("""INSERT INTO petugas (id_pengguna,nama,jabatan)
                    VALUES (%s,%s,%s)""", (id_pengguna,nama,jabatan))
                id_petugas = cur.lastrowid
            conn.commit()
            return id_petugas
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def find_petugas_id(self, id_pengguna):
        with closing(DatabaseConnection.get_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("SELECT id_petugas FROM petugas WHERE id_pengguna=%s",
                            (id_pengguna,))
                row = cur.fetchone()
                return row[0] if row else None

    def find_pendonor_id(self, id_pengguna):
        with closing(DatabaseConnection.get_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("SELECT id_pendonor FROM pendonor WHERE id_pengguna=%s",
                            (id_pengguna,))
                row = cur.fetchone()
                return row[0] if row else None

    def list_users(self):
        with closing(DatabaseConnection.get_connection()) as conn:
            with closing(conn.cursor(dictionary=True)) as cur:
                cur.execute("""SELECT id_pengguna,username,nama,role,status_aktif,
                    wajib_ganti_password FROM pengguna ORDER BY role,nama""")
                return cur.fetchall()

    def reset_password(self, id_pengguna, password_hash):
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("""UPDATE pengguna SET password_hash=%s,
                        wajib_ganti_password=1 WHERE id_pengguna=%s
                        AND role <> 'ADMIN_PMI'""", (password_hash, id_pengguna))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise

    def set_user_status(self, id_pengguna, aktif):
        with closing(DatabaseConnection.get_connection()) as conn:
            try:
                with closing(conn.cursor()) as cur:
                    cur.execute("""UPDATE pengguna SET status_aktif=%s
                        WHERE id_pengguna=%s AND role <> 'ADMIN_PMI'""",
                        (1 if aktif else 0, id_pengguna))
                    changed = cur.rowcount
                conn.commit()
                return changed > 0
            except Exception:
                conn.rollback()
                raise
