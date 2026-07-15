import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
import datetime
import os

class ExportExcel:
    def __init__(self, session_manager, kalkulasi):
        self.session = session_manager
        self.kalkulasi = kalkulasi

    def _setup_sheet(self, sheet, title):
        sheet.title = title
        # Header style
        self.header_font = Font(bold=True, color="FFFFFF")
        self.header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
        self.header_align = Alignment(horizontal="center", vertical="center")

    def _apply_header_style(self, sheet, row):
        for cell in sheet[row]:
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.header_align

    def export(self, output_dir=".", sort_method="Berdasarkan Nilai"):
        date_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"hasil_penilaian_{date_str}.xlsx"
        filepath = os.path.join(output_dir, filename)

        wb = openpyxl.Workbook()
        
        # Sheet 1: Rubrik & Bobot
        ws1 = wb.active
        self._setup_sheet(ws1, "Rubrik dan Bobot")
        ws1.append(["No", "Nama Kriteria", "Bobot (%)"])
        self._apply_header_style(ws1, 1)
        for i, k in enumerate(self.session.rubrik.kriteria_list, start=1):
            ws1.append([i, k.nama, k.bobot_persen])
        ws1.append(["", "TOTAL", self.session.rubrik.get_total_bobot()])
        
        # Sheet 2: Nilai Per Juri (Detail)
        ws2 = wb.create_sheet("Detail Nilai Per Juri")
        # Header for detail
        headers2 = ["Nama Peserta", "Judul Video", "Nama Juri"]
        for k in self.session.rubrik.kriteria_list:
            headers2.append(f"{k.nama} (skor)")
            headers2.append(f"{k.nama} (tertimbang)")
        headers2.append("Total Nilai Juri")
        ws2.append(headers2)
        self._apply_header_style(ws2, 1)
        
        for p in self.session.peserta_list:
            for j in self.session.juri_list:
                if self.session.is_peserta_dinilai_oleh_juri(p.id, j.id):
                    row_data = [p.nama, p.judul_video, j.nama]
                    total_juri = 0.0
                    for k in self.session.rubrik.kriteria_list:
                        skor = self.session.get_nilai(p.id, j.id, k.id)
                        tertimbang = self.kalkulasi.hitung_nilai_tertimbang(skor, k.bobot_persen)
                        total_juri += tertimbang
                        row_data.extend([skor, f"{tertimbang:.2f}"])
                    row_data.append(f"{total_juri:.2f}")
                    ws2.append(row_data)

        # Sheet 3: Rekap Final Per Peserta
        ws3 = wb.create_sheet("Rekap Final")
        headers3 = ["No Urut", "Nama Peserta", "Judul Video"]
        for j in self.session.juri_list:
            headers3.append(f"Nilai Juri: {j.nama}")
        headers3.append("Rata-rata Final")
        ws3.append(headers3)
        self._apply_header_style(ws3, 1)

        # We sort by nomor urut for recap
        peserta_sorted = sorted(self.session.peserta_list, key=lambda x: x.nomor_urut)
        for p in peserta_sorted:
            row_data = [p.nomor_urut, p.nama, p.judul_video]
            nilai_per_juri = self.kalkulasi.kalkulasi_semua_juri_per_peserta(p.id)
            for j in self.session.juri_list:
                skor = nilai_per_juri.get(j.id, 0.0)
                row_data.append(f"{skor:.2f}")
            nilai_akhir = self.kalkulasi.nilai_akhir_peserta(p.id)
            row_data.append(f"{nilai_akhir:.2f}")
            ws3.append(row_data)

        # Sheet 4: Peringkat / Hasil Akhir
        sheet_name = "Hasil Penilaian" if sort_method == "Berdasarkan No Urut" else "Peringkat Akhir"
        ws4 = wb.create_sheet(sheet_name)
        first_col = "No" if sort_method == "Berdasarkan No Urut" else "Peringkat"
        headers4 = [first_col, "No Urut", "Nama Peserta", "Judul Video", "Nilai Akhir"]
        ws4.append(headers4)
        self._apply_header_style(ws4, 1)

        ranking = self.kalkulasi.get_ranking_peserta()
        if sort_method == "Berdasarkan No Urut":
            ranking.sort(key=lambda x: x[0].nomor_urut)
            
        for row_idx, (p, nilai_akhir) in enumerate(ranking, start=1):
            ws4.append([row_idx, p.nomor_urut, p.nama, p.judul_video, f"{nilai_akhir:.2f}"])

        # Auto adjust column widths
        for sheet in wb.worksheets:
            for column in sheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                sheet.column_dimensions[column_letter].width = adjusted_width

        wb.save(filepath)
        return filepath
