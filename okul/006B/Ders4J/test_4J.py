import json, unittest
from pathlib import Path
import Dibekgoz_006B_Ders4J_T4 as d

class Pilot(unittest.TestCase):
    def test_ayri(self):
        p=d.plan_kur()
        self.assertEqual(d.DERS,"Ders4J")
        self.assertEqual(p["KOLLAR"],list("NPYHK")+["HK"])
        self.assertEqual(p["NOKTALAR"],[8,16,32,64])
        self.assertNotIn(d.kimlik_kur(d.AYAR,p,d.KAYNAK,d.DERS4H)[0],["7391fc71a7e8","aef8701f6707"])
        self.assertRaises(d.DersHatasi,d.plan_kur,"dogrulama")
        jobs=d.isler_sirasi(p)
        self.assertEqual(len(set(jobs)),len(jobs))
        self.assertEqual(d.KOL_TANIM["HK"]["eski"], d.KOL_TANIM["K"]["eski"])
        self.assertEqual(d.KOL_TANIM["HK"]["sinyal"], d.KOL_TANIM["H"]["sinyal"])
    def test_yon(self):
        t={o:{k:{m:dict(akis=[1.,1.],ortalama=1.) for m in ("uzunluk","odul","toparlanma")} for k in ("HK−H","K−P","HK−F")} for o in "AB"}
        self.assertTrue(all(d.pilot_yonu(t,64)["kosullar"].values()))
        t["A"]["HK−H"]["uzunluk"]["akis"][1]=0
        self.assertFalse(all(d.pilot_yonu(t,64)["kosullar"].values()))
        t["B"]["HK−H"]["toparlanma"]["ortalama"]=-.04
        self.assertEqual(sum(d.pilot_yonu(t,64)["kosullar"].values()),4)
    def test_notebook(self):
        p=Path(d.__file__)
        cell=json.loads(p.with_suffix(".ipynb").read_text())["cells"][0]
        self.assertEqual("".join(cell["source"]),p.read_text())
        self.assertEqual(cell["outputs"],[])
    def test_kayit(self):
        self.assertTrue(d.kayit_sor(lambda _: "E"))
        self.assertFalse(d.kayit_sor(lambda _: "H"))
if __name__=="__main__":
    unittest.main()
