import unittest
from datetime import date

from cek_kesegaran import muat_catatan, periksa

HARI_INI = date(2026, 12, 27)


def catatan(nama="Jasa A", sumber="sumber-a", tanggal="2026-12-20"):
    return {"nama": nama, "harga": 200000, "sumber": sumber,
            "tanggal_cek": tanggal}


class TestPeriksa(unittest.TestCase):
    def test_segar_bersih(self):
        self.assertEqual(periksa([catatan()], HARI_INI, 30), [])

    def test_basi_terdeteksi(self):
        masalah = periksa([catatan(tanggal="2026-11-01")], HARI_INI, 30)
        self.assertEqual(len(masalah), 1)
        self.assertIn("basi", masalah[0])

    def test_tepat_di_batas_masih_segar(self):
        self.assertEqual(
            periksa([catatan(tanggal="2026-11-27")], HARI_INI, 30), [])

    def test_masa_depan_terdeteksi(self):
        masalah = periksa([catatan(tanggal="2027-01-01")], HARI_INI, 30)
        self.assertIn("masa depan", masalah[0])

    def test_tanggal_rusak_terdeteksi(self):
        masalah = periksa([catatan(tanggal="27/12/2026")], HARI_INI, 30)
        self.assertIn("bukan tanggal ISO", masalah[0])

    def test_duplikat_beda_huruf_terdeteksi(self):
        data = [catatan(), catatan(nama="jasa a", sumber="SUMBER-A")]
        masalah = periksa(data, HARI_INI, 30)
        self.assertEqual(len(masalah), 1)
        self.assertIn("duplikat", masalah[0])

    def test_csv_titik_koma_dan_bom(self):
        teks = ("\ufeffnama;harga;sumber;tanggal_cek\n"
                "Jasa A;200000;sumber-a;2026-12-20\n")
        hasil = muat_catatan(teks, ".csv")
        self.assertEqual(periksa(hasil, HARI_INI, 30), [])


if __name__ == "__main__":
    unittest.main()
