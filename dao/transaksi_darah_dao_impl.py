from contextlib import closing
from dao.transaksi_darah_dao import TransaksiDarahDAO
from model.transaksi_darah import TransaksiDarah
from util.database_connection import DatabaseConnection

class TransaksiDarahDAOImpl(TransaksiDarahDAO):
    def proses_pengeluaran(self, id_petugas, id_permintaan):
        conn = DatabaseConnection.get_connection()
        try:
            conn.start_transaction()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM permintaan_darah WHERE id_permintaan=%s FOR UPDATE",
                        (id_permintaan,))
            req = cur.fetchone()
            if not req: raise ValueError("Permintaan tidak ditemukan")
            if req["status"] not in ("MENUNGGU","DIPROSES"):
                raise ValueError("Permintaan sudah diproses atau ditutup")

            cur.execute("""SELECT * FROM kantong_darah
                WHERE gol_darah=%s AND rhesus=%s AND status='TERSEDIA'
                AND tanggal_kadaluarsa >= CURDATE()
                ORDER BY tanggal_kadaluarsa ASC
                LIMIT %s FOR UPDATE""",
                (req["gol_darah"],req["rhesus"],req["jumlah_kantong"]))
            bags = cur.fetchall()
            if len(bags) < req["jumlah_kantong"]:
                cur.execute("UPDATE permintaan_darah SET status='TIDAK_TERPENUHI' WHERE id_permintaan=%s",
                            (id_permintaan,))
                conn.commit()
                raise ValueError("Stok tidak mencukupi. Status permintaan menjadi TIDAK_TERPENUHI.")

            cur.execute("""INSERT INTO transaksi_darah
                (id_petugas,id_permintaan,jenis,keterangan)
                VALUES (%s,%s,'KELUAR',%s)""",
                (id_petugas,id_permintaan,"Pengeluaran untuk "+req["nama_rumah_sakit"]))
            id_transaksi = cur.lastrowid

            for bag in bags:
                cur.execute("""UPDATE kantong_darah SET status='TERPAKAI'
                    WHERE kode_kantong=%s AND status='TERSEDIA'""",(bag["kode_kantong"],))
                if cur.rowcount != 1:
                    raise RuntimeError("Status kantong berubah saat transaksi berlangsung")
                cur.execute("INSERT INTO detail_transaksi (id_transaksi,kode_kantong) VALUES (%s,%s)",
                            (id_transaksi,bag["kode_kantong"]))

            cur.execute("UPDATE permintaan_darah SET status='TERPENUHI' WHERE id_permintaan=%s",
                        (id_permintaan,))
            conn.commit()
            return id_transaksi
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    def find_all(self):
        conn = DatabaseConnection.get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""SELECT t.id_transaksi,t.id_petugas,t.id_permintaan,t.jenis,
                t.tanggal_transaksi,t.keterangan,COUNT(d.id_detail) AS jumlah_kantong
                FROM transaksi_darah t LEFT JOIN detail_transaksi d
                ON t.id_transaksi=d.id_transaksi
                GROUP BY t.id_transaksi ORDER BY t.tanggal_transaksi DESC""")
            return [TransaksiDarah(r["id_transaksi"],r["id_petugas"],r["id_permintaan"],
                r["jenis"],r["tanggal_transaksi"],r["keterangan"] or "",r["jumlah_kantong"])
                for r in cur.fetchall()]
        finally:
            cur.close()
            conn.close()
