import uuid

class Peserta:
    def __init__(self, id=None, nama="", judul_video="", nomor_urut=0):
        self.id = id if id else str(uuid.uuid4())
        self.nama = nama
        self.judul_video = judul_video
        self.nomor_urut = int(nomor_urut)
        
    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama,
            "judul_video": self.judul_video,
            "nomor_urut": self.nomor_urut
        }
        
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            nama=data.get("nama", ""),
            judul_video=data.get("judul_video", ""),
            nomor_urut=data.get("nomor_urut", 0)
        )
