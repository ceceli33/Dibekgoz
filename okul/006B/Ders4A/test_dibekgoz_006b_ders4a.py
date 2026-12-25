"""Dibekgoz 006B · Ders 4A otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4a.py ogrenci.npz [son.npz Dibekgoz_006B_Ders3_T4.py]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya verilirse yayımlanmış gerçek ağırlıklar ve özgün 3. ders koduyla da karşılaştırır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4a", KOK / "Dibekgoz_006B_Ders4A_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
GERCEK, DERS3 = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=4)
A4 = dict(D.A4, ORTAK=4, SON=2, ORNEK=16, MB=8, KALICI=2, PARTI=2, EK_PARTI=1, PANEL_ADIM=4, PANEL_DUNYA=2, BOOT=1000)
M = D.motor_kur(A, TA); M.A4 = A4
jax, jnp = M.jax, M.jnp
X = D.arac_kur(M)
GPU = jax.default_backend() == "gpu"
TOL = 1e-4 if GPU else 0.


def sessiz(f, *a, **k):
    c = io.StringIO()
    with contextlib.redirect_stdout(c):
        r = f(*a, **k)
    return r, c.getvalue()


def kaynak_uret():
    """Küçük ayarlı yapay '3. ders sonu' kaydı. Alanları gerçek kayıtla aynıdır; bellek bilerek doludur."""
    S, top = M.ilk(), dict(guncelleme=0, vektor_adimi=0)
    for _ in range(2):
        S, o, _iz = M.blok_iz(S); D.ekle(top, jax.device_get(o)); top["guncelleme"] += 1; top["vektor_adimi"] += A["T"]
    r = np.random.default_rng(4); y = A["YUVA"]
    ob = np.asarray(M.dogur(jax.random.PRNGKey(8), 4)[0])
    S = dict(S, bellek=dict(obs=jnp.asarray(ob[np.arange(y) % 4] * np.float32(1) + r.normal(size=(y, 1345)).astype(np.float32) * .05), sonuc=jnp.asarray(r.random((y, 4), np.float32)),
             eylem=jnp.asarray(r.integers(17, size=y).astype(np.int32)), oncelik=jnp.ones(y, jnp.float32), sayi=jnp.ones(y, jnp.int32), dolu=jnp.ones(y, bool)),
             par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * 60., kapi_yeni=jnp.float32(2.), bos=jnp.float32(3.)))
    k = D.agirlik_id(S["par"])
    son = {}
    for kume, no in D.OLCUM_SETLERI.items(): son[kume] = D.parti_olc(M, S["par"], S["bellek"], D.TUM_ACIK, no, None)[0]
    m = dict(sema=D.SEMA, ogrenci=D.OGRENCI, ayar=A, toplam=top, son_agirlik=k, ders=dict(no=3, durum="bitti", son_agirlik=k, olcumler=dict(son=son)))
    h = D.paketle(D.numpyye(M, S), m, TOHUM)
    return S, m, h, dict(npz=hashlib.sha256(h).hexdigest(), agirlik=k, guncelleme=2, gecis=2 * A["N"] * A["T"], adam=2 * A["MINI"] * A["GECIS"], ders=3, parametre=int(sum(np.size(x) for x in jax.tree_util.tree_leaves(S["par"]))))


S0, META, HAM, BEK = kaynak_uret()
TEMIZ_SUREC = D.temiz_surecte_sina
hizli = lambda A_, p, o, g, b, k: {q: 0. for q in p}


class Kop(Exception): pass


class Ortam(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.kok = Path(self._t.name) / "006B"; self.kok.mkdir()
        for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(HAM)
        for ad in ("onceki.npz", "ders_0001.npz", "ders_0002.npz", "ders_0001.json"): (self.kok / ad).write_bytes(ad.encode())
        self.ana = self.anlik(); self._iz = M.blok_iz; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt veya arşiv değişti!")
        M.blok_iz = self._iz; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {p.name: p.read_bytes() for p in self.kok.iterdir() if p.is_file()}
    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            if ad == kes: raise Kop(ad)
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("a4", A4), bek or BEK, **k)
    @property
    def yol(self): return self.kok / "Ders4A" / D.kimlik_kur(A, A4, BEK)[0]
    def durum(self): return json.loads((self.yol / "durum.json").read_text("utf-8"))["veri"]

    def es(self, a, b):
        """Süreler dışında bilimsel içerik aynı mı?"""
        def temizle(x):
            if isinstance(x, dict): return {k: temizle(v) for k, v in x.items() if not k.endswith("sure_sn") and k not in ("dosya_sha256", "son_sha256")}
            return [temizle(v) for v in x] if isinstance(x, list) else x
        a, b = temizle(a), temizle(b)
        if TOL == 0: self.assertEqual(a, b)
        else: self.assertEqual({k: v for k, v in a.items() if k.split("/")[0] in ("tekrar", "dunyalar")}, {k: v for k, v in b.items() if k.split("/")[0] in ("tekrar", "dunyalar")})


class Defter(unittest.TestCase):
    def test_tek_hucre(self):
        n = json.loads((KOK / "Dibekgoz_006B_Ders4A_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0].strip(), (KOK / "Dibekgoz_006B_Ders4A_T4.py").read_text("utf-8").strip()); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertEqual(n["metadata"]["colab"]["gpuType"], "T4")
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo"): self.assertNotIn(yasak, k[0])

    def test_anahtarlar_ayrik(self):
        v = list(D.ANAHTAR4.values()) + list(D.OLCUM_SETLERI.values()) + [905003, 77003, 31003, 6006, 601]
        self.assertEqual(len(v), len(set(v)))

    @unittest.skipUnless(GERCEK, "gerçek ağırlık ve 3. ders kodu verilmedi")
    def test_ozgun_ders3_ile_ayni_cekirdek(self):
        """Yayımlanmış gerçek ağırlıklarla özgün 3. ders kodu ve 4A: aynı politika, risk ve bir PPO güncellemesi."""
        D3 = modul("d3", DERS3); self.assertEqual(D3.AYAR, D.AYAR)
        self.assertEqual(D.blob_kimligi(GERCEK.read_bytes()), "ccff4f296387f05a31311dc03db077272e328512")
        f = np.load(GERCEK, allow_pickle=False); C, L = [], []
        a = dict(D.AYAR, N=8, T=16)
        for m in (D3, D):
            e = m.motor_kur(a, m.tohum_oku(f["tohum_npz"].tobytes())[0])
            p = {k[4:]: jnp.asarray(f[k]) for k in f.files if k.startswith("par/")}; self.assertEqual(m.agirlik_id(p), D.KAYNAK["agirlik"])
            S = dict(e.ilk(), par=p, bellek={k[7:]: jnp.asarray(f[k]) for k in f.files if k.startswith("bellek/")})
            L.append([np.asarray(q) for q in e.ag(S["par"], S["bellek"], jnp.ones(3, jnp.float32), S["obs"], S["gecici"])])
            C.append((e.blok if m is D3 else e.blok_iz)(S)[0])
        for x, y in zip(*L): np.testing.assert_allclose(x, y, atol=TOL)
        tam, en = D.agac_farki(D.numpyye(M, C[0]), D.numpyye(M, C[1])); print(f"\n  özgün 3. ders ile bir PPO güncellemesi: tam sayılar aynı {tam}, en büyük fark {en:.1e}")
        self.assertTrue(tam); self.assertLessEqual(en, TOL)


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4A").exists())

    def test_eksik_bozuk_celisen(self):
        (self.kok / "son.npz").write_bytes(HAM[:-9]); self.reddet(D.Cakisma)
        (self.kok / "son.npz").unlink(); self.reddet(D.Cakisma)
        (self.kok / "ders_0003.npz").write_bytes(HAM[:-9]); self.reddet(D.BozukKayit)
        (self.kok / "ders_0003.npz").unlink(); self.reddet(D.BozukKayit)

    def test_yanlis_kimlik_sayac_ayar(self):
        def koy(S=S0, **k):
            h = D.paketle(D.numpyye(M, S), dict(META, **k), TOHUM)
            for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(h)
            return dict(BEK, npz=hashlib.sha256(h).hexdigest())
        self.reddet(bek=koy(S=dict(S0, par=dict(S0["par"], bos=S0["par"]["bos"] + 1))))
        self.reddet(bek=koy(toplam=dict(META["toplam"], guncelleme=3))); self.reddet(bek=koy(ayar=dict(A, LR=1e-3)))
        self.reddet(bek=koy(ders=dict(META["ders"], no=2))); self.reddet(bek=koy(ders=dict(META["ders"], durum="suruyor"))); self.reddet(bek=koy(ogrenci="baska"))

    def test_gpu_yoksa_baslamaz(self):
        if GPU: self.skipTest("GPU var")
        self.reddet(gpu_sart=True)

    def test_deney_sirasinda_ana_kayit_degisirse_durur(self):
        def kanca(ad):
            if ad == "ana/A/silinmis/0": (self.kok / "son.npz").write_bytes(b"yeni ogrenci")
        with self.assertRaises(D.Cakisma): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()


class Akis(Ortam):
    def test_yedi_kesinti_ile_kesintisiz_kosu_esit(self):
        (C, c) = self.yurut(); a = self.durum(); self.assertIn("✔ TAMAMLANDI", c); self.assertEqual(c.count("Ön kontrol GEÇTİ"), 1)
        temiz = {p.name: p.read_bytes() for p in self.yol.glob("kol_*temiz.npz")}
        self.tearDown(); self.setUp()
        noktalar = ("ortak_ara", "ortak_son", "yardimci/C/2", "ana/C/silinmis/1", "kalici/B", "gecikmeli/A/silinmis/1", "rapor")
        for n in noktalar:
            with self.assertRaises(Kop, msg=n): self.yurut(kes=n)
            self.assertFalse((self.yol / "TAMAM.json").exists())
        C2, _ = self.yurut(); b = self.durum()
        self.assertEqual(b["oturum_sayisi"], len(noktalar) + 1)
        if not GPU: self.assertEqual(b["deneme"], 1)
        self.es(a["isler"], b["isler"])
        for k in ("ana", "gecikmeli", "ek", "karar", "davranis", "beceri_ana"):
            if TOL == 0: self.assertEqual(C[k], C2[k], k)
        if TOL == 0: self.assertEqual({k: D.temiz_ac(v)[1]["agirlik"] for k, v in temiz.items()}, {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")})
        print(f"\n  {len(noktalar)} kesinti ve sürdürme: {len(a['isler'])} işin bilimsel içeriği {'bire bir aynı' if TOL == 0 else 'karşılaştırıldı'}")

    def test_kol_sirasi_sonucu_degistirmez(self):
        self.yurut(); a = self.durum()["isler"]; self.tearDown(); self.setUp()
        self.yurut(kol_sirasi=("D", "C", "B", "A")); self.es(a, self.durum()["isler"])

    def test_tampon_yeniden_uretilemezse_butun_kollar_yeniden_kurulur(self):
        with self.assertRaises(Kop): self.yurut(kes="yardimci/C/2")
        self.assertEqual(sorted(k for k in self.durum()["isler"] if k.startswith("aktarim")), ["aktarim/A", "aktarim/B"])
        eski = (self.yol / "kol_B_temiz.npz").read_bytes(); asil, say = M.blok_iz, [0]
        def sapan(S):
            r = asil(S); say[0] += 1
            return (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + 1e-6)),) + r[1:] if say[0] > 3 else r        # ön kontrolden sonra GPU sapması
        M.blok_iz = sapan; _, c = self.yurut(); M.blok_iz = asil
        v = self.durum(); self.assertIn("bire bir yeniden üretilemedi", c); self.assertEqual(v["deneme"], 2)
        self.assertNotEqual(eski, (self.yol / "kol_B_temiz.npz").read_bytes())
        for k in D.KOLLAR: self.assertEqual(D.temiz_ac((self.yol / f"kol_{k}_temiz.npz").read_bytes())[1]["deneme"], 2)
        self.assertTrue((self.yol / "durum_deneme1.json").is_file())

    def test_bitmis_deney_tekrarlanmaz_ve_rapor_onarilir(self):
        self.yurut(); once = {p.name: p.read_bytes() for p in self.yol.iterdir()}
        M.blok_iz = None                                    # Eğitim denenirse hata verir.
        _, c = self.yurut(); self.assertIn("eğitim tekrarlanmadı", c); self.assertEqual(once, {p.name: p.read_bytes() for p in self.yol.iterdir()})
        (self.yol / "Ders4A.md").unlink(); (self.yol / "Ders4A.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4A.md", "Ders4A.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"])
        (self.yol / "kol_C_temiz.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "kol_C_temiz.npz").read_bytes(), b"x")

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        self.yurut(); self.assertEqual([p.name for p in self.kok.iterdir() if p.is_dir()], ["Ders4A"]); self.assertEqual([p.name for p in (self.kok / "Ders4A").iterdir()], [self.yol.name])
        izinli = {"tohum_npz", "meta"}
        for p in self.yol.glob("*.npz"):
            with np.load(p, allow_pickle=False) as f:
                self.assertTrue(all(k in izinli or k.startswith("par/" if "temiz" in p.name else "S/") for k in f.files), p.name)
                if "temiz" not in p.name: self.assertEqual({k.split("/")[1] for k in f.files if k.startswith("S/")}, set(S0))
            if "_son" in p.name: self.assertFalse(D.arsiv_ac(p.read_bytes())[0]["bellek/dolu"].any())
            with self.assertRaises(D.BozukKayit): D.ac(p.read_bytes())       # Araştırma kopyası ana kayıt sanılamaz.
        self.assertFalse(list(self.yol.glob(".*gecici")))

    def test_on_kontrol_basarisizsa_pilot_baslamaz(self):
        def hata(*a): raise D.DersHatasi("temiz süreç")
        D.temiz_surecte_sina = hata
        with self.assertRaises(D.DersHatasi): self.yurut()
        self.assertFalse((self.kok / "Ders4A").exists())

    def test_cekirdek_sapmasi_yakalanir_tek_seferlik_eylem_farki_durdurmaz(self):
        asil = M.blok_iz; boz = lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:]
        M.blok_iz = lambda S: boz(asil(S))
        with self.assertRaises(D.DersHatasi): self.yurut(yalniz_prova=True)
        say = [0]
        def bir(S): say[0] += 1; return boz(asil(S)) if say[0] == 1 else asil(S)
        M.blok_iz = bir; _, c = self.yurut(yalniz_prova=True); self.assertIn("bir kez daha", c); self.assertIn("GEÇTİ", c)

    def test_yalniz_prova(self):
        r, c = self.yurut(yalniz_prova=True); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4A").exists())

    def test_sonlu_olmayan_guncelleme_durdurur(self):
        asil, say = M.blok_iz, [0]
        def f(S):
            say[0] += 1; r = asil(S)
            return (r[0], dict(r[1], sonlu=jnp.zeros((), bool)), r[2]) if say[0] > 4 else r
        M.blok_iz = f
        with self.assertRaises(D.DersHatasi): self.yurut()
        self.assertFalse((self.yol / "TAMAM.json").exists())

    def test_farkli_ortam_karistirilmaz(self):
        with self.assertRaises(Kop): self.yurut(kes="kalici/B")
        v = self.durum(); v["ortam"]["jax"] = "0.0"; m = json.dumps(v, ensure_ascii=False, sort_keys=True)
        (self.yol / "durum.json").write_text(json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=v)), "utf-8")
        _, c = self.yurut(); self.assertIn("farklı bir ortamda", c); self.assertEqual(self.durum()["deneme"], 2)

    def test_bozuk_durum_onceki_kopyadan_surer(self):
        with self.assertRaises(Kop): self.yurut(kes="kalici/B")
        (self.yol / "durum.json").write_bytes(b"{yarim"); _, c = self.yurut()
        self.assertIn("bozuk bulundu", c); self.assertEqual([p.read_bytes() for p in self.yol.glob("durum_bozuk_*")], [b"{yarim"]); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_ikinci_oturum(self):
        with self.assertRaises(Kop): self.yurut(kes="kalici/B")
        o = json.loads((self.yol / "oturum.json").read_text()); o.update(makine="baska", acik=True, zaman=time.time()); (self.yol / "oturum.json").write_text(json.dumps(o))
        with self.assertRaises(D.Cakisma): self.yurut()
        def devral(ad):
            if ad == "kalici/C": (self.yol / "oturum.json").write_text(json.dumps(dict(o, kimlik="yeni")))
        with self.assertRaises(D.Cakisma): self.yurut(zorla=True, kanca=devral)
        self.assertNotIn("kalici/C", self.durum()["isler"])

    def test_yazma_kapisi(self):
        k = D.Klasor(self.kok, "deneme")
        with self.assertRaises(D.DersHatasi): k.yaz("a.json", b"x")
        k.oturum_ac()
        for ad in ("../../son.npz", "/tmp/x", "alt/x", ".."):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Konsolidasyon(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t = []; c.S, _, c.kar = D.ortak_ilerlet(M, X, S0, 0, A4["ORTAK"], c.t); c.b = D.tampon_birlestir(M, c.t)
        c.kol = {"A": c.S["par"], **{k: D.aktar(M, X, c.S["par"], k, c.b)[0] for k in "BCD"}}

    def test_hedef_eylem_oncesi_ayni_parametrelerle(self):
        """Tampondaki hedefler, o güncellemenin BAŞINDAKİ ağırlık ve bellekle yeniden hesaplanınca aynı çıkar."""
        S = S0
        for _ in range(A4["ORTAK"] - A4["SON"]): S = M.blok_iz(S)[0]
        for q in self.t:
            for kol, B, m in (("C", S["bellek"], X.acik), ("B", S["bellek"], X.kapali), ("D", D.karistir(M, S["bellek"])[0], X.acik)):
                np.testing.assert_allclose(np.asarray(X.cikar(S["par"], B, m, q["obs"], q["gecici"])["lp"]), np.asarray(q[kol]), atol=max(TOL, 1e-6))
            S = M.blok_iz(S)[0]
        self.assertGreater(np.abs(np.asarray(self.b["C"]) - np.asarray(self.b["B"])).max(), 1e-4); self.assertGreater(np.abs(np.asarray(self.b["C"]) - np.asarray(self.b["D"])).max(), 1e-4)

    def test_gecici_baglam_gercek_gecmisle_eslesir(self):
        _, _, z = M.blok_iz(S0); g, a, o = [np.asarray(z[k]) for k in ("gecici", "a", "obs")]; n = 0
        for t in range(1, A["T"]):
            for i in range(A["N"]):
                if g[t, i].any():
                    self.assertEqual(int(g[t, i, :17].argmax()), int(a[t - 1, i])); n += 1
                    np.testing.assert_allclose(g[t, i, 17:], np.round((o[t, i, D.IHTIYAC] - o[t - 1, i, D.IHTIYAC]) * 10) / 10, atol=1e-5)
        self.assertGreater(n, 0)

    def test_yalniz_izinli_agirliklar_degisir(self):
        for k in "BCD":
            D.donuk_denetimi(X, self.S["par"], self.kol[k])
            for ad in D.EGITILEN: self.assertGreater(np.abs(np.asarray(self.kol[k][ad]) - np.asarray(self.S["par"][ad])).max(), 0, (k, ad))
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["C"], deger_b=self.kol["C"]["deger_b"] + 1))
        w = np.array(self.kol["C"]["orta_w"]); w[-1, 0] += 1
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["C"], orta_w=w))

    def test_aktarim_ogretmene_yaklastirir_ve_kollar_ayrisir(self):
        kl = lambda p, k: D.dagilim_farki(self.b[k], X.cikar(p, D.bos_bellek(M), X.kapali, self.b["obs"], self.b["gecici"])["lp"])["kl"]
        p = D.aktar(M, X, self.S["par"], "C", self.b, lr=1e-3)[0]; self.assertLess(kl(p, "C"), kl(self.S["par"], "C"))
        self.assertEqual(len({D.agirlik_id(v) for v in self.kol.values()}), 4)

    def test_sifir_hizda_kazanc_yok(self):
        self.assertEqual(D.agirlik_id(D.aktar(M, X, self.S["par"], "C", self.b, lr=0.)[0]), D.agirlik_id(self.S["par"]))

    def test_turev_sayisal_farkla_uyusur(self):
        x = dict(obs=self.b["obs"], gecici=self.b["gecici"], hedef=self.b["C"]); bos = D.bos_bellek(M); p = self.S["par"]
        def kl(p): return float(np.asarray(X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.))[2]["kl"]))
        ad = X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.)); olcek = min(1., A4["YGRAD"] / (float(np.asarray(ad[2]["gradyan"])) + 1e-8))
        for k in D.EGITILEN:
            g = np.asarray(ad[1]["m"][k]) / .1 / olcek; boy = np.sqrt((g ** 2).sum()); e = 2e-2 / max(boy, 1) if boy > 1 else 2e-2
            say = (kl(dict(p, **{k: p[k] + jnp.asarray(e * g / boy, jnp.float32)})) - kl(dict(p, **{k: p[k] - jnp.asarray(e * g / boy, jnp.float32)}))) / (2 * e)
            self.assertLess(abs(say - boy), .05 * boy + 1e-4, (k, say, boy))

    def test_silme_sinamalari_gecer_ve_sizintiyi_yakalar(self):
        o, g = self.b["obs"], self.b["gecici"]; s = D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], self.kol, o, g)
        self.assertEqual(s["bos_bellekte_okuma_agirligi"], 0); self.assertEqual(s["C_geri_alininca_A_farki"], 0)
        with self.assertRaises(D.DersHatasi): D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, C=dict(self.kol["C"], govde_b=self.kol["C"]["govde_b"] + .01)), o, g)

    def test_karistirma(self):
        d = np.array([1, 1, 1, 0, 1, 0, 0, 0], bool); s, tek = D.karistirma_sirasi(d)
        self.assertEqual(tek, ["kazanç"]); self.assertEqual(sorted(s[:3]), [0, 1, 2]); self.assertTrue((s[:3] != np.arange(3)).all()); self.assertEqual(s[3:].tolist(), [3, 4, 5, 6, 7])
        s, tek = D.karistirma_sirasi(np.ones(64, bool)); self.assertEqual(tek, []); self.assertTrue((s != np.arange(64)).all()); self.assertTrue((s[:32] < 32).all()); self.assertEqual(sorted(s), list(range(64)))

    def test_bos_bellek_turleri(self):
        for k, v in D.bos_bellek(M).items(): self.assertEqual((v.shape, np.dtype(v.dtype)), (S0["bellek"][k].shape, np.dtype(S0["bellek"][k].dtype))); self.assertFalse(np.asarray(v).any())

    def test_kalicilik_ortak_baslar_ve_bellek_geri_gelmez(self):
        r = {k: D.kalici_egit(M, self.S, self.kol[k], D.bos_bellek(M)) for k in ("A", "C")}
        self.assertEqual(r["A"][1]["baslangic"], r["C"][1]["baslangic"]); self.assertFalse(np.asarray(r["C"][0]["bellek"]["dolu"]).any())
        self.assertEqual(r["C"][1]["adam_t"], int(np.asarray(self.S["adam"]["t"])) + A4["KALICI"] * A["MINI"] * A["GECIS"])

    def test_temiz_paket_ve_ayri_surec(self):
        h = D.temiz_paket(self.kol["C"], TOHUM, dict(kol="C")); par, m, t = D.temiz_ac(h); self.assertEqual((m["agirlik"], t), (D.agirlik_id(self.kol["C"]), TOHUM))
        b = bytearray(h); b[len(b) // 2] ^= 255
        for kotu in (bytes(b), h[:-20], HAM):
            with self.assertRaises(D.BozukKayit): D.temiz_ac(kotu)
        o, g = self.b["obs"][:8], self.b["gecici"][:8]; bek = {k: X.cikar(self.kol[k], D.bos_bellek(M), X.kapali, o, g)["lp"] for k in "AC"}
        with tempfile.TemporaryDirectory() as d:
            f = TEMIZ_SUREC(A, {k: D.temiz_paket(self.kol[k], TOHUM, dict(kol=k)) for k in "AC"}, o, g, bek, d); self.assertEqual(os.listdir(d), [])
            self.assertLess(max(f.values()), D.TEMIZ_TOL); self.assertGreater(TEMIZ_SUREC(A, {"C": D.temiz_paket(self.S["par"], TOHUM, {})}, o, g, {"C": bek["C"]}, d)["C"], f["C"])


class Karar(unittest.TestCase):
    def C(self, ana=(1, 1, 1), gec=(1, 1, 1), yasam=5, ek=0, dusme=0.):
        def a(x, w=.5): return dict(ortalama=x, ar95=[x - w, x + w], ar9833=[x - w * 1.2, x + w * 1.2])
        ad = [f"{x}−{y}" for x, y in D.KIYAS]
        return dict(ana={k: dict(odul=a(v), uzunluk=a(yasam)) for k, v in zip(ad, ana)}, gecikmeli={k: dict(odul=a(v)) for k, v in zip(ad, gec)}, beceri_ana=[dict(beceri="su içme", y=.9, x=.9 - dusme)],
                    davranis=dict(kol={k: dict(tam_ogretmene=dict(kl=v)) for k, v in dict(A=.2, B=.2, C=.1, D=.15).items()}), bellek_yarari=dict(ana=dict(odul=a(ek)), ek=dict(odul=a(ek))), ortak=dict(bellek_okuma=dict(bos=0., etkin_yuva=19.)))

    def test_kurallar(self):
        k = lambda **q: D.karar_ver(self.C(**q))
        self.assertEqual(k()["hukum"], "OLUMLU PİLOT"); self.assertIn("otomatik geçiş yok", k()["terfi"])
        for q in (dict(ana=(1, 1, .3)), dict(ana=(.55, 1, 1)), dict(gec=(1, 1, -.1)), dict(ana=(0, 0, 0))): self.assertEqual(k(**q)["hukum"], "BELİRSİZ", q); self.assertEqual(k(**q)["terfi"], "Ana öğrenciye geçiş önerilmez.")
        self.assertEqual(k(ana=(-1, 0, 0))["hukum"], "OLUMSUZ İŞARET"); self.assertEqual(k(yasam=-3)["terfi"], "Ana öğrenciye geçiş önerilmez."); self.assertEqual(k(dusme=.06)["terfi"], "Ana öğrenciye geçiş önerilmez.")
        self.assertTrue(any("yalnız D" in y for y in k(ana=(0, 0, 1))["yorum"])); self.assertTrue(any("fazladan optimizasyon" in y for y in k(ana=(1, 0, 0))["yorum"]))
        self.assertTrue(any("bağımlılık" in y for y in k(ana=(0, 0, 0), ek=1)["yorum"])); self.assertIn("seçici okuma", k(ana=(0, 0, 0))["ders4b"])

    def test_aralik(self):
        r = D.aralik4(np.r_[np.ones(64), -np.ones(64)], 10000); self.assertEqual(r["ortalama"], 0); self.assertAlmostEqual(r["ar95"][1], 1.96 / 128 ** .5, delta=.02); self.assertAlmostEqual(r["ar9833"][1], 2.394 / 128 ** .5, delta=.02)
        self.assertEqual(D.aralik4([2.] * 9, 500)["ar95"], [2., 2.])


if __name__ == "__main__":
    unittest.main(verbosity=2)
