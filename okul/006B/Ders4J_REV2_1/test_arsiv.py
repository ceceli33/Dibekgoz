"""Çevrimdışı arşiv kontrolü. Python 3 ve NumPy gerekir."""
import csv
import json
from pathlib import Path
import unittest
import Dibekgoz_006B_Ders4J_REV2_1_T4 as d

D = Path(__file__).parent

class Arsiv(unittest.TestCase):
    def test_kod(self):
        p = Path(d.__file__)
        cell = json.loads(p.with_suffix(".ipynb").read_text(encoding="utf8"))["cells"][0]
        self.assertEqual("".join(cell["source"]), p.read_text(encoding="utf8"))
        self.assertEqual(cell["outputs"], [])
        self.assertEqual(d.kimlik_kur(d.AYAR, d.plan_kur("pilot", ()), d.KAYNAK)[0], "e389e30a7d4b")

    def test_akis(self):
        with (D/"akis_tablosu.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f, delimiter=";"))
        v = {(x["ortam"], x["kol"]): x for x in rows if x["olcu"]=="uzunluk"}
        for o in "AB":
            for k in ["akis1","akis2"]:
                for a,b in [("U","F"),("S","U"),("O","U"),("O","E")]:
                    self.assertGreater(float(v[o,a][k]),float(v[o,b][k]))
            self.assertLess(float(v[o,"O"]["ortalama"]),float(v[o,"S"]["ortalama"]))

    def test_karar(self):
        with (D/"karar_gunlugu.csv").open(encoding="utf8") as f:
            rows=list(csv.DictReader(f,delimiter=";"))
        self.assertEqual([(x["akis"],x["kanal"],x["sonuc"]) for x in rows if x["karar"]=="sınav"],
                         [("1","su","tut"),("1","çimen","geri al"),("2","su","uzat"),("2","su","tut")])

if __name__=="__main__":
    unittest.main()
