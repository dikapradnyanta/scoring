import uuid

class Kriteria:
    def __init__(self, id=None, nama="", bobot_persen=0.0):
        self.id = id if id else str(uuid.uuid4())
        self.nama = nama
        self.bobot_persen = float(bobot_persen)
        
    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama,
            "bobot_persen": self.bobot_persen
        }
        
    @classmethod
    def from_dict(cls, data):
        return cls(id=data.get("id"), nama=data.get("nama", ""), bobot_persen=data.get("bobot_persen", 0.0))

class Rubrik:
    def __init__(self):
        self.kriteria_list = []
        
    def tambah_kriteria(self, nama, bobot_persen):
        kriteria = Kriteria(nama=nama, bobot_persen=bobot_persen)
        self.kriteria_list.append(kriteria)
        return kriteria
        
    def hapus_kriteria(self, kriteria_id):
        self.kriteria_list = [k for k in self.kriteria_list if k.id != kriteria_id]
        
    def get_total_bobot(self):
        return sum(k.bobot_persen for k in self.kriteria_list)
        
    def is_valid(self):
        return len(self.kriteria_list) > 0 and abs(self.get_total_bobot() - 100.0) < 0.001
        
    def to_list(self):
        return [k.to_dict() for k in self.kriteria_list]
        
    def load_from_list(self, data_list):
        self.kriteria_list = [Kriteria.from_dict(d) for d in data_list]
