import customtkinter as ctk
from tkinter import messagebox

class JuriView(ctk.CTkFrame):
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
        
        self.nama_entry = ctk.CTkEntry(self.top_frame, placeholder_text="Nama Juri")
        self.nama_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.tambah_btn = ctk.CTkButton(self.top_frame, text="Tambah Juri", command=self.tambah_juri)
        self.tambah_btn.pack(side="left", padx=5, pady=5)

        # Middle Frame - List
        self.list_frame = ctk.CTkScrollableFrame(self, label_text="Daftar Juri")
        self.list_frame.grid(row=1, column=0, padx=10, pady=(0,10), sticky="nsew")

    def tambah_juri(self):
        nama = self.nama_entry.get().strip()

        if not nama:
            messagebox.showwarning("Peringatan", "Nama juri harus diisi!")
            return

        self.session.tambah_juri(nama)
        self.nama_entry.delete(0, 'end')
        self.refresh_list()

    def hapus_juri(self, j_id):
        if messagebox.askyesno("Konfirmasi", "Menghapus juri juga akan menghapus nilai yang telah mereka berikan. Lanjutkan?"):
            self.session.hapus_juri(j_id)
            self.refresh_list()

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        for i, j in enumerate(self.session.juri_list, start=1):
            item_frame = ctk.CTkFrame(self.list_frame)
            item_frame.pack(fill="x", padx=5, pady=2)
            
            lbl_info = ctk.CTkLabel(item_frame, text=f"{i}. {j.nama}", anchor="w")
            lbl_info.pack(side="left", padx=10, pady=5, expand=True, fill="x")

            btn_hapus = ctk.CTkButton(item_frame, text="Hapus", fg_color="red", hover_color="#8B0000", width=60, 
                                      command=lambda j_id=j.id: self.hapus_juri(j_id))
            btn_hapus.pack(side="right", padx=10, pady=5)
