class Kalkulasi:
    def __init__(self, session_manager):
        self.session = session_manager

    def hitung_nilai_tertimbang(self, skor, bobot_persen):
        return float(skor) * (float(bobot_persen) / 100.0)

    def kalkulasi_per_peserta_juri(self, peserta_id, juri_id):
        """
        Returns total weighted score for a specific participant and a specific jury.
        """
        total = 0.0
        for k in self.session.rubrik.kriteria_list:
            skor = self.session.get_nilai(peserta_id, juri_id, k.id)
            total += self.hitung_nilai_tertimbang(skor, k.bobot_persen)
            
        pengurangan = self.session.get_nilai(peserta_id, juri_id, "PENGURANGAN")
        if pengurangan > 0:
            total -= float(pengurangan)
            
        return total

    def kalkulasi_semua_juri_per_peserta(self, peserta_id):
        """
        Returns a dictionary mapping juri_id to their total score for the participant.
        """
        hasil = {}
        for j in self.session.juri_list:
            hasil[j.id] = self.kalkulasi_per_peserta_juri(peserta_id, j.id)
        return hasil

    def nilai_akhir_peserta(self, peserta_id):
        """
        Returns the final average score for a participant across all juries who have scored them.
        If no juries scored, returns 0.0
        """
        total_semua_juri = 0.0
        juri_menilai_count = 0

        for j in self.session.juri_list:
            if self.session.is_peserta_dinilai_oleh_juri(peserta_id, j.id):
                total_semua_juri += self.kalkulasi_per_peserta_juri(peserta_id, j.id)
                juri_menilai_count += 1

        if juri_menilai_count == 0:
            return 0.0
            
        # Calculate average
        return total_semua_juri / juri_menilai_count

    def get_ranking_peserta(self):
        """
        Returns a list of tuples: (Peserta, final_score), sorted by final_score descending.
        """
        hasil = []
        for p in self.session.peserta_list:
            nilai_akhir = self.nilai_akhir_peserta(p.id)
            hasil.append((p, nilai_akhir))
            
        hasil.sort(key=lambda x: x[1], reverse=True)
        return hasil

    def get_progress_penilaian(self):
        """
        Returns the percentage of completed evaluations.
        (Total expected evaluations = num_peserta * num_juri)
        """
        total_expected = len(self.session.peserta_list) * len(self.session.juri_list)
        if total_expected == 0:
            return 100.0
            
        completed = 0
        for p in self.session.peserta_list:
            for j in self.session.juri_list:
                if self.session.is_peserta_dinilai_oleh_juri(p.id, j.id):
                    completed += 1
                    
        return (completed / total_expected) * 100.0
