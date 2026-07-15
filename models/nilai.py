class Nilai:
    def __init__(self, peserta_id, juri_id, kriteria_id, skor):
        self.peserta_id = peserta_id
        self.juri_id = juri_id
        self.kriteria_id = kriteria_id
        self.skor = float(skor)
        
    def to_dict(self):
        return {
            "peserta_id": self.peserta_id,
            "juri_id": self.juri_id,
            "kriteria_id": self.kriteria_id,
            "skor": self.skor
        }
        
    @classmethod
    def from_dict(cls, data):
        return cls(
            peserta_id=data.get("peserta_id"),
            juri_id=data.get("juri_id"),
            kriteria_id=data.get("kriteria_id"),
            skor=data.get("skor", 0.0)
        )
