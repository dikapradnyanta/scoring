import uuid

class Juri:
    def __init__(self, id=None, nama=""):
        self.id = id if id else str(uuid.uuid4())
        self.nama = nama
        
    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama
        }
        
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            nama=data.get("nama", "")
        )
