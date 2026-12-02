from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from report.laporan_generator import LaporanGenerator

class LaporanBankDarahPDF(LaporanGenerator):
    def generate(self, data, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(str(path), pagesize=landscape(A4),
            rightMargin=1.2*cm,leftMargin=1.2*cm,topMargin=1.2*cm,bottomMargin=1.2*cm)
        story = [Paragraph("LAPORAN BANK DARAH", styles["Title"]),
                 Paragraph("Data diambil melalui DAO dan dipetakan menjadi ObjectEntity.", styles["Normal"]),
                 Spacer(1, 0.4*cm)]
        if not data:
            rows = [["Informasi"], ["Tidak ada data untuk ditampilkan."]]
        elif hasattr(data[0], "kode_kantong"):
            rows = [["Kode Kantong","ID Donor","Gol. Darah","Rhesus","Tanggal Ambil","Kedaluwarsa","Status"]]
            for x in data:
                rows.append([x.kode_kantong,str(x.id_donor),x.gol_darah,x.rhesus,
                    str(x.tanggal_ambil),str(x.tanggal_kadaluarsa),x.status])
        elif hasattr(data[0], "id_transaksi"):
            rows = [["ID","Petugas","Permintaan","Jenis","Tanggal","Jumlah Kantong","Keterangan"]]
            for x in data:
                rows.append([str(x.id_transaksi),str(x.id_petugas),str(x.id_permintaan or "-"),
                    x.jenis,str(x.tanggal_transaksi),str(x.jumlah_kantong),x.keterangan])
        elif hasattr(data[0], "id_permintaan"):
            rows = [["ID","Rumah Sakit","Gol.","Rh","Jumlah","Tanggal","Status"]]
            for x in data:
                rows.append([str(x.id_permintaan),x.nama_rumah_sakit,x.gol_darah,x.rhesus,
                    str(x.jumlah_kantong),str(x.tanggal_permintaan),x.status])
        else:
            rows = [["Data"],["Jenis entity belum didukung oleh template PDF."]]
        table = Table(rows, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#24476B")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("GRID",(0,0),(-1,-1),0.4,colors.grey),
            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
            ("FONTSIZE",(0,0),(-1,-1),8),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#EAF0F5")]),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("TOPPADDING",(0,0),(-1,-1),6),
            ("BOTTOMPADDING",(0,0),(-1,-1),6),
        ]))
        story.append(table)
        doc.build(story)
