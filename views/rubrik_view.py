import customtkinter as ctk
from tkinter import messagebox

class RubrikView(ctk.CTkFrame):
    def __init__(self, master, session_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.session = session_manager
        
        # UI Elements setup
        self.setup_ui()
        self.refresh_list()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Top Frame - Input
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.top_frame.grid_columnconfigure(0, weight=2)
        self.top_frame.grid_columnconfigure(1, weight=1)

        self.kriteria_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Nama Kriteria (misal: Kreativitas)")
        self.kriteria_entry.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.bobot_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Bobot % (misal: 25)")
        self.bobot_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.tambah_btn = ctk.CTkButton(self.top_frame, text="Tambah Kriteria", command=self.tambah_kriteria)
        self.tambah_btn.grid(row=0, column=2, padx=5, pady=5)

        # Middle Frame - List
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=1, column=0, padx=10, pady=(0,10), sticky="nsew")

        import tkinter.ttk as ttk
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#2b2b2b",
                        foreground="white",
                        rowheight=25,
                        fieldbackground="#2b2b2b",
                        bordercolor="#343638",
                        borderwidth=0)
        style.map('Treeview', background=[('selected', '#22559b')])
        style.configure("Treeview.Heading",
                        background="#565b5e",
                        foreground="white",
                        relief="flat")
        style.map("Treeview.Heading", background=[('active', '#3484F0')])

        self.tree = ttk.Treeview(self.list_frame, columns=("No", "Nama", "Bobot", "ID"), show="headings", height=10)
        self.tree.heading("No", text="No.")
        self.tree.heading("Nama", text="Nama Kriteria")
        self.tree.heading("Bobot", text="Bobot (%)")
        
        self.tree.column("No", width=50, anchor="center")
        self.tree.column("Nama", width=500)
        self.tree.column("Bobot", width=100, anchor="center")
        self.tree.column("ID", width=0, stretch=False)
        self.tree["displaycolumns"] = ("No", "Nama", "Bobot")
        
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Bind Ctrl+V to paste
        self.tree.bind("<Control-v>", self.paste_table)
        
        scrollbar = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.action_frame = ctk.CTkFrame(self)
        self.action_frame.grid(row=2, column=0, padx=10, pady=(0,10), sticky="ew")

        self.copy_btn = ctk.CTkButton(self.action_frame, text="Copy Tabel", width=100, command=self.copy_table)
        self.copy_btn.pack(side="left", padx=5, pady=5)

        self.paste_btn = ctk.CTkButton(self.action_frame, text="Paste", width=100, fg_color="#D2691E", hover_color="#A0522D", command=self.paste_table)
        self.paste_btn.pack(side="left", padx=5, pady=5)

        self.hapus_btn = ctk.CTkButton(self.action_frame, text="Hapus Terpilih", width=120, fg_color="red", hover_color="#8B0000", command=self.hapus_terpilih)
        self.hapus_btn.pack(side="right", padx=5, pady=5)

        # Bottom Frame - Status & Validation
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.grid(row=3, column=0, padx=10, pady=(0,10), sticky="ew")

        self.total_label = ctk.CTkLabel(self.bottom_frame, text="Total Bobot: 0%", font=("Arial", 16, "bold"))
        self.total_label.pack(side="left", padx=10, pady=10)

        self.status_label = ctk.CTkLabel(self.bottom_frame, text="", font=("Arial", 14))
        self.status_label.pack(side="right", padx=10, pady=10)

    def paste_table(self, event=None):
        try:
            clipboard_text = self.clipboard_get()
        except:
            return "break"
            
        if not clipboard_text: return "break"
        
        lines = clipboard_text.strip().split('\n')
        count = 0
        for line in lines:
            parts = line.split('\t')
            nama, bobot_str = "", ""
            if len(parts) >= 3:
                nama, bobot_str = parts[1], parts[2]
            elif len(parts) == 2:
                nama, bobot_str = parts[0], parts[1]
                
            if nama and bobot_str:
                try:
                    bobot = float(bobot_str.replace('%', '').strip())
                    if bobot > 0:
                        self.session.rubrik.tambah_kriteria(nama.strip(), bobot)
                        count += 1
                except ValueError:
                    pass
                    
        if count > 0:
            self.session.save_session()
            self.refresh_list()
            messagebox.showinfo("Sukses", f"Berhasil menambahkan {count} kriteria dari clipboard!")
        else:
            messagebox.showwarning("Peringatan", "Tidak ada data kriteria valid. Pastikan Anda mencopy kolom Nama Kriteria dan Bobot.")
            
        return "break"

    def tambah_kriteria(self):
        nama = self.kriteria_entry.get().strip()
        bobot_str = self.bobot_entry.get().strip()

        if not nama or not bobot_str:
            messagebox.showwarning("Peringatan", "Nama dan bobot harus diisi!")
            return

        try:
            bobot = float(bobot_str)
            if bobot <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Peringatan", "Bobot harus berupa angka positif!")
            return

        # Check total
        current_total = self.session.rubrik.get_total_bobot()
        if current_total + bobot > 100:
            messagebox.showwarning("Peringatan", f"Total bobot akan melebihi 100%! Sisa bobot yang bisa ditambahkan: {100 - current_total}%")
            return

        self.session.rubrik.tambah_kriteria(nama, bobot)
        self.session.save_session()
        
        self.kriteria_entry.delete(0, 'end')
        self.bobot_entry.delete(0, 'end')
        self.refresh_list()

    def hapus_terpilih(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih kriteria yang ingin dihapus terlebih dahulu!")
            return
            
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin menghapus kriteria terpilih?"):
            for item in selected:
                k_id = self.tree.item(item, 'values')[3]
                self.session.rubrik.hapus_kriteria(k_id)
            self.session.save_session()
            self.refresh_list()

    def copy_table(self):
        text = "No.\tNama Kriteria\tBobot (%)\n"
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            text += f"{values[0]}\t{values[1]}\t{values[2]}\n"
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        messagebox.showinfo("Sukses", "Tabel berhasil disalin ke clipboard!")

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, k in enumerate(self.session.rubrik.kriteria_list):
            self.tree.insert("", "end", values=(i+1, k.nama, k.bobot_persen, k.id))

        total = self.session.rubrik.get_total_bobot()
        self.total_label.configure(text=f"Total Bobot: {total}%")
        
        if abs(total - 100.0) < 0.001:
            self.status_label.configure(text="✅ Rubrik Valid (100%)", text_color="green")
        else:
            self.status_label.configure(text=f"⚠️ Rubrik Belum Valid (Sisa: {100-total}%)", text_color="orange")
