import json
import os
from models.rubrik import Rubrik
from models.peserta import Peserta
from models.juri import Juri
from models.nilai import Nilai
import config

class SessionManager:
    def __init__(self):
        self.rubrik = Rubrik()
        self.peserta_list = []
        self.juri_list = []
        self.nilai_list = [] # list of Nilai objects
        self.session_file = config.SESSION_FILE
        self.template_dir = config.TEMPLATE_DIR
        self.sessions_dir = os.path.join(os.path.dirname(self.session_file), 'sessions')
        
        # Ensure directories exist
        os.makedirs(os.path.dirname(self.session_file), exist_ok=True)
        os.makedirs(self.template_dir, exist_ok=True)
        os.makedirs(self.sessions_dir, exist_ok=True)
        
        # Migrate old sesi_aktif.json to sessions dir if it exists and not yet migrated
        old_session = self.session_file
        new_default = os.path.join(self.sessions_dir, "sesi_aktif.json")
        if os.path.exists(old_session) and not os.path.exists(new_default):
            import shutil
            shutil.copy2(old_session, new_default)
            
    def set_session_file(self, filename):
        if not filename.endswith('.json'):
            filename += '.json'
        self.session_file = os.path.join(self.sessions_dir, filename)
        
    def get_available_sessions(self):
        if not os.path.exists(self.sessions_dir):
            return []
        return [f for f in os.listdir(self.sessions_dir) if f.endswith('.json')]
        
    def export_session(self, dest_filepath):
        import shutil
        try:
            self.save_session()
            shutil.copy2(self.session_file, dest_filepath)
            return True, None
        except Exception as e:
            return False, str(e)
            
    def import_session(self, src_filepath, new_filename):
        import shutil
        try:
            if not new_filename.endswith('.json'):
                new_filename += '.json'
            dest_filepath = os.path.join(self.sessions_dir, new_filename)
            shutil.copy2(src_filepath, dest_filepath)
            return True, None
        except Exception as e:
            return False, str(e)

        
    def load_session(self):
        if not os.path.exists(self.session_file):
            return
            
        try:
            with open(self.session_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            self.rubrik.load_from_list(data.get('rubrik', []))
            self.peserta_list = [Peserta.from_dict(d) for d in data.get('peserta', [])]
            self.juri_list = [Juri.from_dict(d) for d in data.get('juri', [])]
            self.nilai_list = [Nilai.from_dict(d) for d in data.get('nilai', [])]
        except Exception as e:
            print(f"Error loading session: {e}")
            
    def save_session(self):
        data = {
            'rubrik': self.rubrik.to_list(),
            'peserta': [p.to_dict() for p in self.peserta_list],
            'juri': [j.to_dict() for j in self.juri_list],
            'nilai': [n.to_dict() for n in self.nilai_list]
        }
        
        try:
            with open(self.session_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving session: {e}")

    # Rubrik operations
    def save_template_rubrik(self, nama_template):
        filepath = os.path.join(self.template_dir, f"{nama_template}.json")
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.rubrik.to_list(), f, indent=4, ensure_ascii=False)
            return True
        except:
            return False

    def load_template_rubrik(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.rubrik.load_from_list(data)
                self.save_session()
            return True
        except:
            return False

    def list_templates(self):
        if not os.path.exists(self.template_dir):
            return []
        return [f for f in os.listdir(self.template_dir) if f.endswith('.json')]

    def import_peserta_file(self, filepath):
        if filepath.endswith('.csv'):
            return self.import_peserta_csv(filepath)
        elif filepath.endswith('.xlsx'):
            return self.import_peserta_excel(filepath)
        else:
            return 0, "Format tidak didukung. Gunakan .csv atau .xlsx"

    def import_peserta_excel(self, filepath):
        import openpyxl
        count = 0
        try:
            wb = openpyxl.load_workbook(filepath, data_only=True)
            sheet = wb.active
            
            headers = [str(cell.value).strip().lower() if cell.value else "" for cell in sheet[1]]
            
            urut_idx, nama_idx, judul_idx = 0, 1, 2
            
            if "no urut" in headers or "nama peserta" in headers:
                if "no urut" in headers: urut_idx = headers.index("no urut")
                if "nama peserta" in headers: nama_idx = headers.index("nama peserta")
                if "judul video" in headers: judul_idx = headers.index("judul video")
            
            from models.peserta import Peserta
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if len(row) > max(urut_idx, nama_idx, judul_idx):
                    try:
                        urut = int(row[urut_idx]) if row[urut_idx] is not None else 0
                        nama = str(row[nama_idx]).strip() if row[nama_idx] is not None else ""
                        judul = str(row[judul_idx]).strip() if row[judul_idx] is not None else ""
                        
                        if nama and judul and urut > 0:
                            p = Peserta(nama=nama, judul_video=judul, nomor_urut=urut)
                            self.peserta_list.append(p)
                            count += 1
                    except (ValueError, TypeError):
                        pass
                        
            if count > 0:
                self.save_session()
            return count, None
        except Exception as e:
            return 0, str(e)

    def import_peserta_csv(self, filepath):
        import csv
        count = 0
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                header = next(reader, None)
                
                if not header:
                    return 0, "File CSV kosong"
                    
                header_lower = [h.strip().lower() for h in header]
                urut_idx, nama_idx, judul_idx = 0, 1, 2
                
                if "no urut" in header_lower or "nama peserta" in header_lower:
                    if "no urut" in header_lower: urut_idx = header_lower.index("no urut")
                    if "nama peserta" in header_lower: nama_idx = header_lower.index("nama peserta")
                    if "judul video" in header_lower: judul_idx = header_lower.index("judul video")
                else:
                    # If it doesn't look like a header row, we might want to process it
                    # But assuming the first row is always header or we skip it.
                    pass

                for row in reader:
                    if len(row) > max(urut_idx, nama_idx, judul_idx):
                        try:
                            urut = int(row[urut_idx].strip())
                            nama = row[nama_idx].strip()
                            judul = row[judul_idx].strip()
                            if nama and judul:
                                from models.peserta import Peserta
                                p = Peserta(nama=nama, judul_video=judul, nomor_urut=urut)
                                self.peserta_list.append(p)
                                count += 1
                        except (ValueError, IndexError):
                            pass 
            if count > 0:
                self.save_session()
            return count, None
        except Exception as e:
            return 0, str(e)

    def tambah_peserta(self, nama, judul_video, nomor_urut):
        p = Peserta(nama=nama, judul_video=judul_video, nomor_urut=nomor_urut)
        self.peserta_list.append(p)
        self.save_session()
        return p

    def hapus_peserta(self, peserta_id):
        self.peserta_list = [p for p in self.peserta_list if p.id != peserta_id]
        # Also remove associated scores
        self.nilai_list = [n for n in self.nilai_list if n.peserta_id != peserta_id]
        self.save_session()

    def get_peserta(self, peserta_id):
        for p in self.peserta_list:
            if p.id == peserta_id:
                return p
        return None

    # Juri operations
    def tambah_juri(self, nama):
        j = Juri(nama=nama)
        self.juri_list.append(j)
        self.save_session()
        return j

    def hapus_juri(self, juri_id):
        self.juri_list = [j for j in self.juri_list if j.id != juri_id]
        self.nilai_list = [n for n in self.nilai_list if n.juri_id != juri_id]
        self.save_session()
        
    def get_juri(self, juri_id):
        for j in self.juri_list:
            if j.id == juri_id:
                return j
        return None

    # Nilai operations
    def get_nilai(self, peserta_id, juri_id, kriteria_id):
        for n in self.nilai_list:
            if n.peserta_id == peserta_id and n.juri_id == juri_id and n.kriteria_id == kriteria_id:
                return n.skor
        return 0.0

    def set_nilai(self, peserta_id, juri_id, kriteria_id, skor):
        # Update if exists
        for n in self.nilai_list:
            if n.peserta_id == peserta_id and n.juri_id == juri_id and n.kriteria_id == kriteria_id:
                n.skor = float(skor)
                self.save_session()
                return
        # Otherwise add new
        self.nilai_list.append(Nilai(peserta_id, juri_id, kriteria_id, skor))
        self.save_session()

    def is_peserta_dinilai_oleh_juri(self, peserta_id, juri_id):
        # A participant is considered assessed by a juri if there's at least one score
        for n in self.nilai_list:
            if n.peserta_id == peserta_id and n.juri_id == juri_id:
                return True
        return False
