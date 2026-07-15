import customtkinter as ctk
from tkinter import messagebox
import config

class InputNilaiView(ctk.CTkFrame):
    def __init__(self, master, session_manager, kalkulasi, **kwargs):
        super().__init__(master, **kwargs)
        self.session = session_manager
        self.kalkulasi = kalkulasi
        self.score_entries = {} # dict of kriteria_id -> entry widget
        self.score_vars = {} # dict of kriteria_id -> StringVar
        
        self.setup_ui()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Top Frame - Selection
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.peserta_var = ctk.StringVar(value="-- Pilih Peserta --")
        self.juri_var = ctk.StringVar(value="-- Pilih Juri --")
        
        self.prev_btn = ctk.CTkButton(self.top_frame, text="< Prev", width=60, command=self.prev_peserta)
        self.prev_btn.pack(side="left", padx=(10, 5), pady=10)

        self.peserta_combo = ctk.CTkComboBox(self.top_frame, variable=self.peserta_var, state="readonly", command=self.on_selection_change)
        self.peserta_combo.pack(side="left", padx=5, pady=10, expand=True, fill="x")

        self.next_btn = ctk.CTkButton(self.top_frame, text="Next >", width=60, command=self.next_peserta)
        self.next_btn.pack(side="left", padx=(5, 10), pady=10)

        self.juri_combo = ctk.CTkComboBox(self.top_frame, variable=self.juri_var, state="readonly", command=self.on_selection_change)
        self.juri_combo.pack(side="left", padx=10, pady=10, expand=True, fill="x")

        # Main Form Frame (Scrollable)
        self.form_frame = ctk.CTkScrollableFrame(self, label_text="Form Penilaian")
        self.form_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.form_frame.grid_columnconfigure(1, weight=1)

        # Bottom Frame - Total & Save
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")

        self.total_label = ctk.CTkLabel(self.bottom_frame, text="Total Nilai (Tertimbang): 0.00", font=("Arial", 16, "bold"))
        self.total_label.pack(side="left", padx=10, pady=10)

        self.simpan_btn = ctk.CTkButton(self.bottom_frame, text="Simpan Nilai", command=self.simpan_nilai, fg_color="green", hover_color="#006400")
        self.simpan_btn.pack(side="right", padx=10, pady=10)

    def refresh_data(self):
        # Update comboboxes
        peserta_names = [f"[{p.nomor_urut}] {p.nama}" for p in sorted(self.session.peserta_list, key=lambda x: x.nomor_urut)]
        juri_names = [j.nama for j in self.session.juri_list]

        if not peserta_names:
            peserta_names = ["-- Tidak Ada Peserta --"]
            self.peserta_var.set(peserta_names[0])
        elif self.peserta_var.get() not in peserta_names and self.peserta_var.get() != "-- Pilih Peserta --":
            self.peserta_var.set("-- Pilih Peserta --")

        if not juri_names:
            juri_names = ["-- Tidak Ada Juri --"]
            self.juri_var.set(juri_names[0])
        elif self.juri_var.get() not in juri_names and self.juri_var.get() != "-- Pilih Juri --":
            self.juri_var.set("-- Pilih Juri --")

        self.peserta_combo.configure(values=peserta_names)
        self.juri_combo.configure(values=juri_names)
        
        self.on_selection_change()

    def get_selected_peserta_id(self):
        val = self.peserta_var.get()
        if not val or val.startswith("--"):
            return None
        # Extract from "[no] nama" format
        for p in self.session.peserta_list:
            if f"[{p.nomor_urut}] {p.nama}" == val:
                return p.id
        return None

    def get_selected_juri_id(self):
        val = self.juri_var.get()
        if not val or val.startswith("--"):
            return None
        for j in self.session.juri_list:
            if j.nama == val:
                return j.id
        return None

    def prev_peserta(self):
        values = self.peserta_combo.cget("values")
        current = self.peserta_var.get()
        if values and current in values:
            idx = values.index(current)
            if idx > 0:
                self.peserta_var.set(values[idx - 1])
                self.on_selection_change()

    def next_peserta(self):
        values = self.peserta_combo.cget("values")
        current = self.peserta_var.get()
        if values and current in values:
            idx = values.index(current)
            if idx < len(values) - 1:
                self.peserta_var.set(values[idx + 1])
                self.on_selection_change()

    def on_selection_change(self, *args):
        # Clear form
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        self.score_entries.clear()
        self.score_vars.clear()

        peserta_id = self.get_selected_peserta_id()
        juri_id = self.get_selected_juri_id()

        if not peserta_id or not juri_id:
            self.total_label.configure(text="Pilih Peserta dan Juri terlebih dahulu.")
            self.simpan_btn.configure(state="disabled")
            return

        if not self.session.rubrik.is_valid():
            self.total_label.configure(text="Rubrik belum valid (total harus 100%)!")
            self.simpan_btn.configure(state="disabled")
            return

        self.simpan_btn.configure(state="normal")
        
        row_idx = 0
        for i, k in enumerate(self.session.rubrik.kriteria_list):
            lbl = ctk.CTkLabel(self.form_frame, text=f"{k.nama} ({k.bobot_persen}%)", anchor="w")
            lbl.grid(row=i, column=0, padx=10, pady=5, sticky="w")

            var = ctk.StringVar()
            existing_score = self.session.get_nilai(peserta_id, juri_id, k.id)
            if existing_score > 0:
                var.set(str(existing_score))

            var.trace_add("write", self.update_total_realtime)
            self.score_vars[k.id] = var

            entry = ctk.CTkEntry(self.form_frame, textvariable=var, width=100)
            entry.grid(row=i, column=1, padx=10, pady=5, sticky="e")
            self.score_entries[k.id] = entry
            row_idx = i + 1

        # Pengurangan Field
        lbl_pengurangan = ctk.CTkLabel(self.form_frame, text="Pengurangan Nilai (poin)", anchor="w", text_color="red")
        lbl_pengurangan.grid(row=row_idx, column=0, padx=10, pady=(20, 5), sticky="w")

        p_var = ctk.StringVar()
        existing_pengurangan = self.session.get_nilai(peserta_id, juri_id, "PENGURANGAN")
        if existing_pengurangan > 0:
            p_var.set(str(existing_pengurangan))

        p_var.trace_add("write", self.update_total_realtime)
        self.pengurangan_var = p_var

        p_entry = ctk.CTkEntry(self.form_frame, textvariable=p_var, width=100)
        p_entry.grid(row=row_idx, column=1, padx=10, pady=(20, 5), sticky="e")

        self.update_total_realtime()

    def update_total_realtime(self, *args):
        total = 0.0
        for k in self.session.rubrik.kriteria_list:
            var = self.score_vars.get(k.id)
            if var:
                try:
                    skor = float(var.get())
                    if 0 <= skor <= config.MAX_SCORE:
                        total += self.kalkulasi.hitung_nilai_tertimbang(skor, k.bobot_persen)
                except ValueError:
                    pass
                    
        if hasattr(self, 'pengurangan_var'):
            try:
                pengurangan = float(self.pengurangan_var.get())
                total -= pengurangan
            except ValueError:
                pass
                
        self.total_label.configure(text=f"Total Nilai (Tertimbang): {total:.2f}")

    def simpan_nilai(self):
        peserta_id = self.get_selected_peserta_id()
        juri_id = self.get_selected_juri_id()

        if not peserta_id or not juri_id:
            return

        for k in self.session.rubrik.kriteria_list:
            var = self.score_vars.get(k.id)
            if var:
                val = var.get().strip()
                if not val:
                    messagebox.showwarning("Peringatan", f"Nilai untuk kriteria '{k.nama}' belum diisi!")
                    return
                try:
                    skor = float(val)
                    if skor < config.MIN_SCORE or skor > config.MAX_SCORE:
                        messagebox.showwarning("Peringatan", f"Skor harus antara {config.MIN_SCORE} dan {config.MAX_SCORE}!")
                        return
                    
                    self.session.set_nilai(peserta_id, juri_id, k.id, skor)
                except ValueError:
                    messagebox.showwarning("Peringatan", "Semua nilai harus berupa angka!")
                    return

        if hasattr(self, 'pengurangan_var'):
            val = self.pengurangan_var.get().strip()
            if val:
                try:
                    pengurangan = float(val)
                    if pengurangan < 0:
                        messagebox.showwarning("Peringatan", "Pengurangan harus angka positif (misal: 5 untuk -5 poin).")
                        return
                    self.session.set_nilai(peserta_id, juri_id, "PENGURANGAN", pengurangan)
                except ValueError:
                    messagebox.showwarning("Peringatan", "Pengurangan harus berupa angka!")
                    return
            else:
                self.session.set_nilai(peserta_id, juri_id, "PENGURANGAN", 0.0)

        self.session.save_session()
        messagebox.showinfo("Sukses", "Nilai berhasil disimpan!")
        self.update_total_realtime()
