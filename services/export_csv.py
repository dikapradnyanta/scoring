import csv
import datetime
import os

class ExportCSV:
    def __init__(self, session_manager, kalkulasi):
        self.session = session_manager
        self.kalkulasi = kalkulasi

    def export(self, output_dir=".", sort_method="Berdasarkan Nilai"):
        date_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"hasil_penilaian_{date_str}.csv"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Header
            first_col = "No" if sort_method == "Berdasarkan No Urut" else "Peringkat"
            header = [first_col, "No Urut", "Nama Peserta", "Judul Video", "Nilai Akhir"]
            juri_names = [j.nama for j in self.session.juri_list]
            header.extend([f"Nilai Juri {name}" for name in juri_names])
            writer.writerow(header)

            # Data
            ranking = self.kalkulasi.get_ranking_peserta()
            if sort_method == "Berdasarkan No Urut":
                ranking.sort(key=lambda x: x[0].nomor_urut)
                
            for row_idx, (peserta, nilai_akhir) in enumerate(ranking, start=1):
                row = [
                    row_idx,
                    peserta.nomor_urut,
                    peserta.nama,
                    peserta.judul_video,
                    f"{nilai_akhir:.2f}"
                ]
                
                # Add per-jury scores
                nilai_per_juri = self.kalkulasi.kalkulasi_semua_juri_per_peserta(peserta.id)
                for j in self.session.juri_list:
                    skor = nilai_per_juri.get(j.id, 0.0)
                    row.append(f"{skor:.2f}")
                    
                writer.writerow(row)
                
        return filepath
