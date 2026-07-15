import customtkinter as ctk
import tkinter.messagebox as messagebox
import config
import os
from services.session import SessionManager
from services.kalkulasi import Kalkulasi
from views.rubrik_view import RubrikView
from views.peserta_view import PesertaView
from views.juri_view import JuriView
from views.input_nilai_view import InputNilaiView
from views.rekap_view import RekapView

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title(f"{config.APP_TITLE} v{config.APP_VERSION}")
        self.geometry("1000x700")
        self.minsize(800, 600)
        
        ctk.set_appearance_mode(config.DEFAULT_THEME)
        ctk.set_default_color_theme(config.DEFAULT_COLOR)

        # Initialize Services
        self.session_manager = SessionManager()
        
        self.withdraw()
        self.session_selected = False
        self.show_session_selector()
        
        if not self.session_selected:
            self.destroy()
            return

        self.session_manager.load_session()
        self.kalkulasi = Kalkulasi(self.session_manager)

        # UI Setup
        self.setup_ui()
        self.deiconify()

    def setup_ui(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        session_name = os.path.basename(self.session_manager.session_file)
        self.title_label = ctk.CTkLabel(self.header_frame, text=f"🎬 Video Jury Scoring App - Sesi: {session_name}", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(side="left")

        # Session Controls
        self.btn_ganti_sesi = ctk.CTkButton(self.header_frame, text="Ganti Sesi", width=80, command=self.change_session)
        self.btn_ganti_sesi.pack(side="right", padx=5)

        self.btn_simpan = ctk.CTkButton(self.header_frame, text="Simpan Sesi", width=80, fg_color="green", hover_color="darkgreen", command=self.save_session)
        self.btn_simpan.pack(side="right", padx=5)
        
        self.btn_import_sesi = ctk.CTkButton(self.header_frame, text="Import Sesi", width=80, command=self.import_session)
        self.btn_import_sesi.pack(side="right", padx=5)

        self.btn_export_sesi = ctk.CTkButton(self.header_frame, text="Export Sesi", width=80, command=self.export_session)
        self.btn_export_sesi.pack(side="right", padx=5)

        # Tabview
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Tabs
        self.tab_rubrik = self.tabview.add("Rubrik Penilaian")
        self.tab_peserta = self.tabview.add("Peserta")
        self.tab_juri = self.tabview.add("Juri")
        self.tab_nilai = self.tabview.add("Input Nilai")
        self.tab_rekap = self.tabview.add("Rekap & Peringkat")
        
        # Configure tab switching event
        self.tabview.configure(command=self.on_tab_change)

        # Initialize Views
        self.rubrik_view = RubrikView(self.tab_rubrik, self.session_manager)
        self.rubrik_view.pack(fill="both", expand=True)

        self.peserta_view = PesertaView(self.tab_peserta, self.session_manager)
        self.peserta_view.pack(fill="both", expand=True)

        self.juri_view = JuriView(self.tab_juri, self.session_manager)
        self.juri_view.pack(fill="both", expand=True)

        self.input_nilai_view = InputNilaiView(self.tab_nilai, self.session_manager, self.kalkulasi)
        self.input_nilai_view.pack(fill="both", expand=True)

        self.rekap_view = RekapView(self.tab_rekap, self.session_manager, self.kalkulasi)
        self.rekap_view.pack(fill="both", expand=True)

    def change_session(self):
        self.show_session_selector()
        if self.session_selected:
            self.session_manager.load_session()
            self.rubrik_view.refresh_list()
            self.peserta_view.refresh_list()
            self.juri_view.refresh_list()
            self.input_nilai_view.refresh_data()
            self.rekap_view.refresh_data()
            session_name = os.path.basename(self.session_manager.session_file)
            self.title_label.configure(text=f"🎬 Video Jury Scoring App - Sesi: {session_name}")

    def save_session(self):
        self.session_manager.save_session()
        messagebox.showinfo("Sukses", "Sesi berhasil disimpan!")

    def export_session(self):
        filepath = ctk.filedialog.asksaveasfilename(
            title="Export Sesi",
            defaultextension=".json",
            filetypes=(("JSON Files", "*.json"),)
        )
        if filepath:
            success, err = self.session_manager.export_session(filepath)
            if success:
                messagebox.showinfo("Sukses", "Sesi berhasil diexport!")
            else:
                messagebox.showerror("Error", f"Gagal export sesi:\n{err}")

    def import_session(self):
        filepath = ctk.filedialog.askopenfilename(
            title="Import Sesi",
            filetypes=(("JSON Files", "*.json"),)
        )
        if filepath:
            dialog = ctk.CTkInputDialog(text="Simpan sesi ini sebagai (nama tanpa .json):", title="Import Sesi")
            nama = dialog.get_input()
            if nama:
                success, err = self.session_manager.import_session(filepath, nama)
                if success:
                    messagebox.showinfo("Sukses", "Sesi berhasil diimport! Anda bisa mengganti ke sesi tersebut.")
                else:
                    messagebox.showerror("Error", f"Gagal import sesi:\n{err}")

    def show_session_selector(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Pilih Sesi")
        dialog.geometry("400x250")
        dialog.attributes("-topmost", True)
        dialog.grab_set()
        
        self.session_selected = False
        
        lbl = ctk.CTkLabel(dialog, text="Pilih Sesi Aktif", font=ctk.CTkFont(size=18, weight="bold"))
        lbl.pack(pady=(20,10))
        
        sessions = self.session_manager.get_available_sessions()
        session_var = ctk.StringVar(value=sessions[0] if sessions else "")
        
        combo = ctk.CTkComboBox(dialog, values=sessions if sessions else ["Belum ada sesi"], variable=session_var)
        combo.pack(pady=10, padx=20, fill="x")
        
        def on_pilih():
            if session_var.get() and session_var.get() != "Belum ada sesi":
                self.session_manager.set_session_file(session_var.get())
                self.session_selected = True
                dialog.destroy()
                
        btn_pilih = ctk.CTkButton(dialog, text="Gunakan Sesi Ini", command=on_pilih)
        btn_pilih.pack(pady=5)
        
        def on_baru():
            dialog.grab_release()
            dialog2 = ctk.CTkInputDialog(text="Masukkan Nama Sesi Baru:", title="Sesi Baru")
            nama = dialog2.get_input()
            if nama:
                self.session_manager.set_session_file(nama)
                self.session_manager.rubrik.kriteria_list = []
                self.session_manager.peserta_list = []
                self.session_manager.juri_list = []
                self.session_manager.nilai_list = []
                self.session_manager.save_session()
                self.session_selected = True
                dialog.destroy()
            else:
                dialog.grab_set()
                
        btn_baru = ctk.CTkButton(dialog, text="Buat Sesi Baru", command=on_baru)
        btn_baru.pack(pady=5)

        def on_close():
            dialog.destroy()
            
        dialog.protocol("WM_DELETE_WINDOW", on_close)
        self.wait_window(dialog)

    def on_tab_change(self):
        current_tab = self.tabview.get()
        if current_tab == "Rubrik Penilaian":
            self.rubrik_view.refresh_list()
        elif current_tab == "Peserta":
            self.peserta_view.refresh_list()
        elif current_tab == "Juri":
            self.juri_view.refresh_list()
        elif current_tab == "Input Nilai":
            self.input_nilai_view.refresh_data()
        elif current_tab == "Rekap & Peringkat":
            self.rekap_view.refresh_data()
