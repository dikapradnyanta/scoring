import customtkinter as ctk
from tkinter import messagebox
from services.export_excel import ExportExcel
from services.export_csv import ExportCSV

class RekapView(ctk.CTkFrame):
    def __init__(self, master, session_manager, kalkulasi, **kwargs):
        super().__init__(master, **kwargs)
        self.session = session_manager
        self.kalkulasi = kalkulasi
        
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Top Frame - Controls
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.refresh_btn = ctk.CTkButton(self.top_frame, text="Muat Ulang Data", command=self.refresh_data)
        self.refresh_btn.pack(side="left", padx=10, pady=10)

        self.sort_var = ctk.StringVar(value="Berdasarkan Nilai")
        self.sort_combo = ctk.CTkComboBox(self.top_frame, variable=self.sort_var, values=["Berdasarkan Nilai", "Berdasarkan No Urut"], command=self.on_sort_change)
        self.sort_combo.pack(side="left", padx=10, pady=10)

        self.export_csv_btn = ctk.CTkButton(self.top_frame, text="Export CSV", fg_color="#D2691E", hover_color="#A0522D", command=self.export_csv)
        self.export_csv_btn.pack(side="right", padx=5, pady=10)

        self.export_excel_btn = ctk.CTkButton(self.top_frame, text="Export Excel", fg_color="#217346", hover_color="#1e5c3a", command=self.export_excel)
        self.export_excel_btn.pack(side="right", padx=5, pady=10)

        self.progress_label = ctk.CTkLabel(self.top_frame, text="Progress Penilaian: 0%", font=("Arial", 12, "bold"))
        self.progress_label.pack(side="right", padx=20, pady=10)

        # Middle Frame - Table
        self.table_frame = ctk.CTkScrollableFrame(self)
        self.table_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")

    def on_sort_change(self, *args):
        self.refresh_data()

    def refresh_data(self):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        # Update Progress
        prog = self.kalkulasi.get_progress_penilaian()
        self.progress_label.configure(text=f"Progress Penilaian: {prog:.1f}%")
        if prog < 100:
            self.progress_label.configure(text_color="orange")
        else:
            self.progress_label.configure(text_color="green")

        ranking = self.kalkulasi.get_ranking_peserta()
        
        sort_method = getattr(self, 'sort_var', ctk.StringVar(value="Berdasarkan Nilai")).get()
        if sort_method == "Berdasarkan No Urut":
            ranking.sort(key=lambda x: x[0].nomor_urut)
        juri_list = self.session.juri_list

        # Header
        headers = ["Peringkat", "Peserta", "Judul Video"]
        for j in juri_list:
            headers.append(f"Juri: {j.nama}")
        headers.append("Nilai Akhir")

        for col, h in enumerate(headers):
            lbl = ctk.CTkLabel(self.table_frame, text=h, font=("Arial", 12, "bold"), fg_color="gray25", corner_radius=6)
            lbl.grid(row=0, column=col, padx=2, pady=5, sticky="nsew")
            self.table_frame.grid_columnconfigure(col, weight=1 if col in [1, 2] else 0)

        # Rows
        for row, (p, nilai_akhir) in enumerate(ranking, start=1):
            lbl_rank = ctk.CTkLabel(self.table_frame, text=str(row))
            lbl_rank.grid(row=row, column=0, padx=5, pady=2)

            lbl_nama = ctk.CTkLabel(self.table_frame, text=p.nama)
            lbl_nama.grid(row=row, column=1, padx=5, pady=2)

            lbl_judul = ctk.CTkLabel(self.table_frame, text=p.judul_video)
            lbl_judul.grid(row=row, column=2, padx=5, pady=2)

            nilai_per_juri = self.kalkulasi.kalkulasi_semua_juri_per_peserta(p.id)
            
            col_offset = 3
            for j in juri_list:
                skor_juri = nilai_per_juri.get(j.id, 0.0)
                pengurangan = self.session.get_nilai(p.id, j.id, "PENGURANGAN")
                
                if pengurangan > 0:
                    lbl_juri = ctk.CTkLabel(self.table_frame, text=f"{skor_juri:.2f}", text_color="#FF4444")
                else:
                    lbl_juri = ctk.CTkLabel(self.table_frame, text=f"{skor_juri:.2f}")
                    
                lbl_juri.grid(row=row, column=col_offset, padx=5, pady=2)
                col_offset += 1

            # Highlight top rank
            color = "#1f538d" if row == 1 and nilai_akhir > 0 else "transparent"
            lbl_final = ctk.CTkLabel(self.table_frame, text=f"{nilai_akhir:.2f}", font=("Arial", 12, "bold"), fg_color=color, corner_radius=4)
            lbl_final.grid(row=row, column=col_offset, padx=5, pady=2)

    def export_excel(self):
        try:
            exporter = ExportExcel(self.session, self.kalkulasi)
            sort_method = getattr(self, 'sort_var', ctk.StringVar(value="Berdasarkan Nilai")).get()
            filepath = exporter.export(sort_method=sort_method)
            messagebox.showinfo("Sukses", f"Data berhasil diekspor ke:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengekspor Excel: {e}")

    def export_csv(self):
        try:
            exporter = ExportCSV(self.session, self.kalkulasi)
            sort_method = getattr(self, 'sort_var', ctk.StringVar(value="Berdasarkan Nilai")).get()
            filepath = exporter.export(sort_method=sort_method)
            messagebox.showinfo("Sukses", f"Data berhasil diekspor ke:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mengekspor CSV: {e}")
