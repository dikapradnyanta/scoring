import customtkinter as ctk
from tkinter import messagebox

class PesertaView(ctk.CTkFrame):
    def __init__(self, master, session_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.session = session_manager
        
        self.setup_ui()
        self.refresh_list()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Top Frame - Input
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        self.urut_entry = ctk.CTkEntry(self.top_frame, placeholder_text="No Urut", width=80)
        self.urut_entry.pack(side="left", padx=5, pady=5)

        self.nama_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Nama Peserta")
        self.nama_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.judul_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Judul Video")
        self.judul_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.tambah_btn = ctk.CTkButton(self.top_frame, text="Tambah Peserta", command=self.tambah_peserta)
        self.tambah_btn.pack(side="left", padx=5, pady=5)

        self.import_btn = ctk.CTkButton(self.top_frame, text="Import File", fg_color="#D2691E", hover_color="#A0522D", command=self.import_file)
        self.import_btn.pack(side="left", padx=5, pady=5)

        # Search Frame
        self.search_frame = ctk.CTkFrame(self)
        self.search_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.refresh_list())
        self.search_entry = ctk.CTkEntry(self.search_frame, textvariable=self.search_var, placeholder_text="Cari berdasarkan Nama, Judul Video, atau No Urut...")
        self.search_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        # Middle Frame - List
        self.list_frame = ctk.CTkFrame(self)
        self.list_frame.grid(row=2, column=0, padx=10, pady=(0,10), sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(1, weight=0)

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

        self.tree = ttk.Treeview(self.list_frame, columns=("Urut", "Nama", "Judul", "ID"), show="headings", height=15)
        self.tree.heading("Urut", text="No Urut")
        self.tree.heading("Nama", text="Nama Peserta")
        self.tree.heading("Judul", text="Judul Video")
        
        self.tree.column("Urut", width=80, anchor="center")
        self.tree.column("Nama", width=300)
        self.tree.column("Judul", width=400)
        self.tree.column("ID", width=0, stretch=False) # Hidden ID column
        self.tree["displaycolumns"] = ("Urut", "Nama", "Judul")
        
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Bind Ctrl+V to paste
        self.tree.bind("<Control-v>", self.paste_table)
        
        scrollbar = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.action_frame = ctk.CTkFrame(self)
        self.action_frame.grid(row=3, column=0, padx=10, pady=(0,10), sticky="ew")
        
        self.copy_btn = ctk.CTkButton(self.action_frame, text="Copy Tabel", width=100, command=self.copy_table)
        self.copy_btn.pack(side="left", padx=5, pady=5)

        self.paste_btn = ctk.CTkButton(self.action_frame, text="Paste (Ctrl+V)", width=100, fg_color="#D2691E", hover_color="#A0522D", command=self.paste_table)
        self.paste_btn.pack(side="left", padx=5, pady=5)

        self.hapus_btn = ctk.CTkButton(self.action_frame, text="Hapus Terpilih", width=120, fg_color="red", hover_color="#8B0000", command=self.hapus_terpilih)
        self.hapus_btn.pack(side="right", padx=5, pady=5)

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
            if len(parts) >= 3:
                urut_str, nama, judul = parts[0], parts[1], parts[2]
                try:
                    urut = int(urut_str.strip())
                    nama = nama.strip()
                    judul = judul.strip()
                    if nama and judul:
                        self.session.tambah_peserta(nama, judul, urut)
                        count += 1
                except ValueError:
                    pass 
        
        if count > 0:
            self.refresh_list()
            messagebox.showinfo("Sukses", f"Berhasil menambahkan {count} peserta dari clipboard!")
        else:
            messagebox.showwarning("Peringatan", "Tidak ada data valid. Pastikan Anda mencopy 3 kolom dari Excel: No Urut, Nama, Judul.")
            
        return "break"

    def import_file(self):
        messagebox.showinfo("Info Format Import", 
            "Format file (Excel/CSV) harus memiliki baris pertama sebagai Header (judul kolom).\n\n"
            "Pastikan terdapat kolom dengan nama berikut:\n"
            "- 'No Urut'\n"
            "- 'Nama Peserta'\n"
            "- 'Judul Video'")
            
        filepath = ctk.filedialog.askopenfilename(
            title="Pilih File (CSV/Excel)",
            filetypes=(("Excel/CSV Files", "*.csv *.xlsx"), ("All Files", "*.*"))
        )
        if filepath:
            count, error = self.session.import_peserta_file(filepath)
            if error:
                messagebox.showerror("Error", f"Gagal mengimport file:\n{error}")
            else:
                messagebox.showinfo("Sukses", f"Berhasil mengimport {count} peserta dari file.")
                self.refresh_list()

    def copy_table(self):
        text = "No Urut\tNama Peserta\tJudul Video\n"
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            text += f"{values[0]}\t{values[1]}\t{values[2]}\n"
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        messagebox.showinfo("Sukses", "Tabel berhasil disalin ke clipboard!")
        
    def hapus_terpilih(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih baris yang ingin dihapus terlebih dahulu!")
            return
            
        if messagebox.askyesno("Konfirmasi", f"Menghapus {len(selected)} peserta juga akan menghapus nilai mereka. Lanjutkan?"):
            for item in selected:
                p_id = self.tree.item(item, 'values')[3] # ID is the 4th column
                self.session.hapus_peserta(p_id)
            self.refresh_list()

    def tambah_peserta(self):
        urut_str = self.urut_entry.get().strip()
        nama = self.nama_entry.get().strip()
        judul = self.judul_entry.get().strip()

        if not urut_str or not nama or not judul:
            messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
            return

        try:
            urut = int(urut_str)
        except ValueError:
            messagebox.showwarning("Peringatan", "Nomor urut harus berupa angka bulat!")
            return

        self.session.tambah_peserta(nama, judul, urut)
        
        self.urut_entry.delete(0, 'end')
        self.nama_entry.delete(0, 'end')
        self.judul_entry.delete(0, 'end')
        self.refresh_list()

    def hapus_peserta(self, p_id):
        if messagebox.askyesno("Konfirmasi", "Menghapus peserta juga akan menghapus nilai mereka. Lanjutkan?"):
            self.session.hapus_peserta(p_id)
            self.refresh_list()

    def refresh_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = getattr(self, 'search_var', ctk.StringVar()).get().lower()

        # Sort by nomor urut
        peserta_sorted = sorted(self.session.peserta_list, key=lambda x: x.nomor_urut)

        for p in peserta_sorted:
            if query and query not in p.nama.lower() and query not in p.judul_video.lower() and query != str(p.nomor_urut):
                continue
                
            self.tree.insert("", "end", values=(p.nomor_urut, p.nama, p.judul_video, p.id))
