"""Dibekgoz 006B · Ders 4B otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4b.py ogrenci.npz [ders_0003.npz ders4a_kodu.py]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya (3. dersin özel tam kaydı ve T4'te çalışan 4A 1.1 kodu) verilirse çekirdek onlarla karşılaştırılır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4b", KOK / "Dibekgoz_006B_Ders4B_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
TAM, DERS4A = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=4)
PLAN = dict(D.PLAN, ORTAK=3, SON=2, ORNEK=8, MB=8, KALICI=1, PARTI=2, GEC_PARTI=1, PANEL_ADIM=4, PANEL_DUNYA=2, BOOT=1000)
D.ESKI_4A = {904101: 1}
M = D.motor_kur(A, TA); M.PLAN = PLAN
jax, jnp = M.jax, M.jnp
X = D.arac_kur(M)
M._arac, M._arac_ayar = X, dict(PLAN)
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
             par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * 60., risk_w=S["par"]["risk_w"] * 60., kapi_yeni=jnp.float32(2.), bos=jnp.float32(3.)))
    k = D.agirlik_id(S["par"])
    son = {kume: D.parti_olc(M, S["par"], S["bellek"], D.TUM_ACIK, no, None)[0] for kume, no in D.OLCUM_SETLERI.items()}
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
        (self.kok / "Ders4A" / "eski").mkdir(parents=True); (self.kok / "Ders4A" / "eski" / "TAMAM.json").write_bytes(b"4A")
        self.ana = self.anlik(); self._iz = M.blok_iz; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt, ders arşivi veya 4A klasörü değişti!")
        M.blok_iz = self._iz; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {str(p.relative_to(self.kok)): p.read_bytes() for p in self.kok.rglob("*") if p.is_file() and "Ders4B" not in p.parts}
    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            if ad == kes: raise Kop(ad)
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("plan", PLAN), bek or BEK, **k)
    @property
    def yol(self): return self.kok / "Ders4B" / D.kimlik_kur(A, PLAN, BEK)[0]
    def durum(self): return json.loads((self.yol / "durum.json").read_text("utf-8"))["veri"]

    def temizle(self, x):
        """Süreler ve zaman damgalı arşiv özetleri dışındaki bilimsel içerik."""
        if isinstance(x, dict): return {k: self.temizle(v) for k, v in x.items() if not k.endswith("sure_sn") and k not in ("dosya_sha256", "son_sha256")}
        return [self.temizle(v) for v in x] if isinstance(x, list) else x

    def es(self, a, b):
        a, b = self.temizle(a), self.temizle(b)
        if TOL: a, b = [{k: v for k, v in q.items() if k.split("/")[0] in ("tekrar", "dunyalar")} for q in (a, b)]
        self.assertEqual(a, b)


class Defter(unittest.TestCase):
    def test_tek_hucre(self):
        n = json.loads((KOK / "Dibekgoz_006B_Ders4B_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4B_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertEqual(n["metadata"]["colab"]["gpuType"], "T4")
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo", "drive.google.com", "permissions"): self.assertNotIn(yasak, k[0])

    def test_kayitli_ayarlar_talimattaki_gibi(self):
        p = D.PLAN
        self.assertEqual({k: p[k] for k in ("ORTAK", "SON", "ORNEK", "TABAN", "MB", "YGECIS", "YLR", "YGRAD", "KALICI", "PARTI", "GEC_PARTI")},
                         dict(ORTAK=32, SON=4, ORNEK=512, TABAN=.1, MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5, KALICI=16, PARTI=8, GEC_PARTI=4))
        self.assertGreaterEqual(p["BOOT"], 10000); self.assertEqual(D.KIYAS, (("E", "F"), ("E", "A"), ("E", "B"))); self.assertEqual(D.KESIF, (("E", "C"), ("E", "D"), ("C", "F"), ("D", "F")))
        self.assertEqual([D.ANAHTAR[k] for k in ("ana", "gecikmeli", "gozlem", "kalici_egitim")], [9042011, 9042012, 9042013, 9042014])
        self.assertEqual((D.AYAR["N"], D.AYAR["T"], D.AYAR["MINI"], D.AYAR["GECIS"], D.AYAR["UFUK"], D.AYAR["YUVA"]), (64, 128, 4, 2, 8, 64))

    def test_anahtarlar_ayrik(self):
        eski = [904001, 904101, 904102, 904103, 904201, 904301, 904401, 904402, 904403, 904501, 904901, 905003, 77003, 31003, 6006, 601]
        v = list(D.ANAHTAR.values()) + list(D.OLCUM_SETLERI.values()) + eski; self.assertEqual(len(v), len(set(v)))

    def test_kimlik_her_karari_kapsar(self):
        k = D.kimlik_kur(A, PLAN, BEK)[0]
        self.assertNotEqual(k, D.kimlik_kur(A, dict(PLAN, GEC_PARTI=2), BEK)[0]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, dict(BEK, npz="x"))[0]); self.assertNotEqual(k, D.kimlik_kur(dict(A, LR=1e-3), PLAN, BEK)[0])
        for ad in ("KOD_OZETI", "SECIM_KURALI", "ANAHTAR", "HIPOTEZLER", "KOL_ADI", "KIYAS", "KESIF"):
            asil = getattr(D, ad)
            try: setattr(D, ad, "x" if isinstance(asil, str) else dict(asil, yeni=1) if isinstance(asil, dict) else asil[:-1]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, BEK)[0], ad)
            finally: setattr(D, ad, asil)


class Cekirdek(unittest.TestCase):
    @unittest.skipUnless(TAM, "3. dersin tam kaydı ve 4A kodu verilmedi")
    def test_gercek_4A_cekirdegi_ve_tam_kayitla_ayni(self):
        """Gerçek tam kayıt (ağırlık, Adam, 64 yuva, dünya) ve T4'te çalışan 4A 1.1 kodu: politika, değer, risk, sayaçlar ve bir PPO güncellemesi."""
        E = modul("d4a", DERS4A); self.assertEqual(E.KOD_SURUMU, "006B-Ders4A-1.1"); self.assertEqual(E.AYAR, D.AYAR); self.assertEqual(E.KAYNAK, D.KAYNAK)
        h = TAM.read_bytes(); self.assertEqual(hashlib.sha256(h).hexdigest(), D.KAYNAK["npz"])
        a, L, C, O, W = dict(D.AYAR, N=8, T=16, OLC_N=4, OLC_T=24), [], [], [], []
        for m in (E, D):
            duz, _, t = m.ac(h); B = m.motor_kur(m.AYAR, m.tohum_oku(t)[0]); S = m.durumu_yukle(B, duz); e = m.motor_kur(a, m.tohum_oku(t)[0])
            al = lambda x: jax.tree_util.tree_map(lambda q: q[:8], x)
            S = dict(S, dunya=al(S["dunya"]), obs=S["obs"][:8], gecici=S["gecici"][:8], bol=al(S["bol"]))
            self.assertEqual(m.agirlik_id(S["par"]), D.KAYNAK["agirlik"]); self.assertEqual(int(np.asarray(S["adam"]["t"])), 279952)
            L.append([np.asarray(q) for q in e.ag(S["par"], S["bellek"], jnp.ones(3, jnp.float32), S["obs"], S["gecici"])])
            y, o, iz = e.blok_iz(S); C.append(y); O.append(m.duzle(jax.device_get(o)))
            if m is D: C.append(e.blok(S)[0]); self.assertEqual(set(iz), {"obs", "gecici", "a", *D.SECIM_ALANLARI})
            else: self.assertEqual(set(iz), {"obs", "gecici", "a"})
            r, bas = e.olc(S["par"], S["bellek"], jnp.ones(3, jnp.float32), jax.random.PRNGKey(5)); W.append({k: np.asarray(v) for k, v in r.items()})
        for x, y in zip(*L): np.testing.assert_allclose(x, y, atol=TOL)
        for q in C[1:]:
            tam, en = D.agac_farki(D.numpyye(M, C[0]), D.numpyye(M, q)); self.assertTrue(tam); self.assertLessEqual(en, TOL)
        self.assertEqual(set(O[0]), set(O[1]))
        for k in O[0]: np.testing.assert_allclose(O[0][k], O[1][k], atol=TOL * 100, err_msg=k)
        for k in W[0]: np.testing.assert_allclose(W[0][k].astype(float), W[1][k].astype(float), atol=TOL * 100, err_msg=k)       # yeni uyku sayaçları ölçümü değiştirmez
        print(f"\n  4A 1.1 çekirdeği ve gerçek tam kayıt: tam sayılar aynı, en büyük fark {en:.1e}; ek alan açık/kapalı aynı; 4A ölçüm alanlarının {len(W[0])}'i aynı")

    def test_ek_alanlar_acik_kapali(self):
        a, b = M.blok(S0), M.blok_iz(S0); tam, en = D.agac_farki(D.numpyye(M, a[0]), D.numpyye(M, b[0])); self.assertTrue(tam); self.assertLessEqual(en, TOL)

    def test_tahmin_eylemden_once_ve_olaylar_hizali(self):
        """Akıştaki risk, o adımın eylem öncesi gözleminden ve güncellemenin BAŞINDAKİ ağırlıklardan gelir. Hasar/yeme/içme bir sonraki gözlemdeki ihtiyaç değişimiyle eşleşir."""
        S2, _, R = M.blok_iz(S0); n = R["a"].size; ob, gc = R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21)
        np.testing.assert_allclose(np.asarray(X.cikar(S0["par"], S0["bellek"], X.acik, ob, gc)["risk"]).reshape(R["risk"].shape), np.asarray(R["risk"]), atol=max(TOL, 1e-5) * 10)
        self.assertGreater(np.abs(np.asarray(X.cikar(S2["par"], S2["bellek"], X.acik, ob, gc)["risk"]).reshape(R["risk"].shape) - np.asarray(R["risk"])).max(), 1e-4)
        o, g, bit = [np.asarray(R[k]) for k in ("obs", "gecici", "bitti")]; say = 0
        for t in range(A["T"] - 1):
            for i in range(A["N"]):
                if bit[t, i]: self.assertFalse(g[t + 1, i].any()); continue
                f = np.round((o[t + 1, i, D.IHTIYAC] - o[t, i, D.IHTIYAC]) * 10); say += 1
                self.assertEqual(int(g[t + 1, i, :17].argmax()), int(np.asarray(R["a"])[t, i]))
                self.assertEqual((max(-f[0], 0), f[1] > 0, f[2] > 0), (float(np.asarray(R["hasar"])[t, i]), bool(np.asarray(R["yeme"])[t, i]), bool(np.asarray(R["icme"])[t, i])))
        self.assertGreater(say, 0)


def akis(T=12, N=2, **olay):
    R = {k: np.zeros((T, N), bool) for k in ("olum", "yeme", "icme", "bitti", "sure")}; R["hasar"] = np.zeros((T, N), np.float32); R["odul"] = np.zeros((T, N), np.float32); R["risk"] = np.zeros((T, N, 2), np.float32)
    for k, L in olay.items():
        for t, n, *v in L:
            R[k][t, n] = v[0] if v else True
            if k in ("olum", "sure"): R["bitti"][t, n] = True
    return R


class Secim(unittest.TestCase):
    def test_sekiz_adim_siniri(self):
        P = D.pencere(akis(T=20, hasar=[(9, 0, 3.)], icme=[(12, 1)]), 8)
        self.assertEqual(np.flatnonzero(P["hasar"][:, 0]).tolist(), list(range(2, 10))); self.assertEqual(np.flatnonzero(P["kazanc"][:, 1]).tolist(), list(range(5, 13)))
        self.assertFalse(P["hasar"][:, 1].any()); self.assertFalse(P["kazanc"][:, 0].any())           # çevreler arası sızıntı yok
        self.assertTrue(P["gecerli"][:13].all()); self.assertFalse(P["gecerli"][13:].any())           # son eksik pencere

    def test_olum_pencereyi_tamamlar_ve_sonraki_bolum_sizmaz(self):
        P = D.pencere(akis(T=12, hasar=[(9, 0, 2.), (10, 0, 5.)], olum=[(9, 0)], yeme=[(11, 0)]), 8)
        self.assertTrue(P["gecerli"][:10, 0].all()); self.assertFalse(P["gecerli"][10:, 0].any()); self.assertFalse(P["gecerli"][5:, 1].any())
        self.assertEqual(P["hasar"][:, 0].tolist(), [0, 0] + [2] * 8 + [5, 0]); self.assertEqual(np.flatnonzero(P["olum"][:, 0]).tolist(), list(range(2, 10))); self.assertEqual(np.flatnonzero(P["kazanc"][:, 0]).tolist(), [10, 11])

    def test_sure_siniri_eksik_sayilir_ama_tam_sekiz_adim_gecerlidir(self):
        P = D.pencere(akis(T=20, sure=[(9, 0)], hasar=[(8, 0, 1.), (10, 0, 4.)]), 8)
        self.assertTrue(P["gecerli"][:3, 0].all())                      # t=2: 2..9 arası sekiz adımın hepsi görüldü
        self.assertFalse(P["gecerli"][3:10, 0].any()); self.assertTrue(P["gecerli"][10:13, 0].all()); self.assertEqual(int(P["hasar"][2, 0]), 1); self.assertEqual(int(P["hasar"][3, 0]), 1)
        self.assertTrue(P["gecerli"][:13, 1].all())

    def test_bilinen_etiketlerle_ayni(self):
        """Gerçek motorun sonuclar() etiketleri: sıra [hasar, yeme/içme]. Süre sınırı yokken geçerlilik de aynıdır."""
        a = dict(A, UFUK=8, T=24, N=6); e = D.motor_kur(a, TA); r = np.random.default_rng(0)
        for _ in range(4):
            R = akis(T=24, N=6); R["hasar"] = (r.random((24, 6)) < .1) * r.integers(1, 8, (24, 6)).astype(np.float32); R["yeme"], R["icme"], R["olum"] = [r.random((24, 6)) < p for p in (.05, .08, .06)]; R["bitti"] = R["olum"].copy()
            top, y, _, bilinen = [np.asarray(q) for q in e.sonuclar({k: jnp.asarray(v) for k, v in R.items()})]; P = D.pencere(R, 8)
            np.testing.assert_array_equal(P["gecerli"], bilinen); np.testing.assert_array_equal(P["hasar"] > 0, y[..., 0]); np.testing.assert_array_equal(P["kazanc"], y[..., 1]); np.testing.assert_array_equal(P["olum"], top[..., 1] > 0)
            np.testing.assert_allclose(np.minimum(P["hasar"] / 9, 1), top[..., 0], atol=1e-6)

    def test_onem_ve_hata_elle(self):
        R = akis(T=16, N=3, hasar=[(4, 0, 3.), (5, 0, 6.), (4, 1, 2.)], olum=[(5, 0)], icme=[(6, 1), (7, 1)]); R["risk"][0, :, 0] = np.log(3); R["risk"][0, :, 1] = -np.log(3)      # p = 0,75 ve 0,25
        P = D.pencere(R, 8); S, H = D.onem_ve_hata(R, P)
        np.testing.assert_allclose(S[0], [.5, .5 * 2 / 9 + .5, 0]); np.testing.assert_allclose(H[0], [(.25 ** 2 + .25 ** 2) / 2, (.25 ** 2 + .75 ** 2) / 2, (.75 ** 2 + .25 ** 2) / 2])

    def test_yuzdelik(self):
        np.testing.assert_allclose(D.yuzdelik([5, 1, 1, 9]), [2 / 3, 1 / 6, 1 / 6, 1]); np.testing.assert_allclose(D.yuzdelik([7.] * 5), [.5] * 5)
        x = np.random.default_rng(0).integers(5, size=99); p = D.yuzdelik(x); self.assertAlmostEqual(p.mean(), .5); self.assertTrue(all(np.ptp(p[x == k]) == 0 for k in range(5)))

    def test_sabit_puanda_tarafsiz_ve_geri_koymadan(self):
        n, k, say = 40, 10, np.zeros(40); r = np.random.default_rng(1)
        for _ in range(6000):
            s = D.agirlikli_sec(np.full(n, .5), 1 - r.random(n), k, .1); self.assertEqual(len(set(s)), k); say[s] += 1
        b, sd = 6000 * k / n, np.sqrt(6000 * k / n * (1 - k / n)); self.assertLess(np.abs(say - b).max(), 4.5 * sd); self.assertLess(abs(say[:20].sum() - 30000), 4.5 * sd * np.sqrt(20))
        say = np.zeros(4)
        for _ in range(20000): say[D.agirlikli_sec(np.array([0, .3, .9, .9]), 1 - r.random(4), 1, .1)] += 1
        np.testing.assert_allclose(say / 20000, np.array([.1, .4, 1, 1]) / 2.5, atol=.015)                 # ilk çekiliş olasılığı ağırlıkla orantılı

    def olayli(self, T=128, N=64, tohum=0):
        r = np.random.default_rng(tohum); R = akis(T=T, N=N); R["hasar"] = (r.random((T, N)) < .01) * 2.; R["icme"] = r.random((T, N)) < .02; R["olum"] = r.random((T, N)) < .002; R["bitti"] = R["olum"].copy()
        R["risk"] = r.normal(-2, 1, (T, N, 2)).astype(np.float32); return R

    def test_ayni_anahtar_ayni_farkli_anahtar_farkli_havuz_esit(self):
        R, p = self.olayli(), D.PLAN; a, Q = D.ornek_sec(R, 31, p, 8); b, _ = D.ornek_sec(R, 31, p, 8); c, _ = D.ornek_sec(R, 30, p, 8); d, _ = D.ornek_sec(R, 31, p, 8, anahtar=5)
        g = np.flatnonzero(D.pencere(R, 8)["gecerli"].ravel()); np.testing.assert_array_equal(g, Q["aday"])
        for k in "CDEF":
            np.testing.assert_array_equal(a[k], b[k]); self.assertEqual(len(set(a[k])), 512); self.assertTrue(np.isin(a[k], g).all())
            for q in (c, d): self.assertLess(len(np.intersect1d(a[k], q[k])), 300)
        self.assertNotIn("B", a)

    def test_ortak_rastgele_sayilar(self):
        """Puanlar eşitken dört kol aynı örneği seçer: kollar arası fark yalnız puandan gelir."""
        R = akis(T=128, N=64); s, _ = D.ornek_sec(R, 31, D.PLAN, 8)
        for k in "CDE": np.testing.assert_array_equal(s[k], s["F"])

    def test_puan_etkisi_ve_karistirilmis_tani(self):
        R = self.olayli(); s, Q = D.ornek_sec(R, 31, D.PLAN, 8); S, H = Q["S"].ravel(), Q["H"].ravel(); ort = S[Q["aday"]].mean()
        self.assertGreater(S[s["C"]].mean(), 1.4 * ort); self.assertGreater(H[s["D"]].mean(), 1.4 * H[Q["aday"]].mean()); self.assertGreater(S[s["E"]].mean(), 1.2 * ort)
        t = [np.mean([S[D.ornek_sec(self.olayli(), i, D.PLAN, 8)[0][k]].mean() for i in range(12)]) for k in ("tani", "F")]
        for q in t: self.assertLess(abs(q / ort - 1), .12)

    def test_yetersiz_aday_durdurur(self):
        with self.assertRaisesRegex(D.DersHatasi, "tekrarlanmadı"): D.ornek_sec(akis(T=12, N=64), 0, D.PLAN, 8)

    def test_secim_ozeti_elle(self):
        R = akis(T=16, N=2, hasar=[(4, 0, 2.)], icme=[(6, 1)]); P = D.pencere(R, 8); S, H = D.onem_ve_hata(R, P); Q = dict(P=P, S=S, H=H, aday=np.flatnonzero(P["gecerli"].ravel()))
        s = dict(C=np.array([0 * 2, 1 * 2, 2 * 2, 5 * 2 + 1]), F=np.array([2 * 2, 8 * 2, 7 * 2 + 1])); o = D.secim_ozeti(R, s, Q, np.zeros((16, 2), bool), 2, 8); c = o["kol"]["C"]
        self.assertEqual({k: c[k] for k in ("ornek", "tehlike", "kazanc", "olaysiz", "dunya", "benzersiz_tehlike", "benzersiz_kazanc", "kapsama", "en_cok_kapsama", "tekrarli_olay", "ardisik")},
                         dict(ornek=4, tehlike=3, kazanc=1, olaysiz=0, dunya=2, benzersiz_tehlike=1, benzersiz_kazanc=1, kapsama=4, en_cok_kapsama=3, tekrarli_olay=1, ardisik=2))
        self.assertEqual((o["ortusme"], o["kol"]["F"]["olaysiz"]), ({"CF": 1}, 2)); t = D.secim_topla([o, o]); self.assertEqual((t["kol"]["C"]["benzersiz_tehlike"], t["kol"]["C"]["olay_basina_ornek"], t["ortusme"]["CF"]), (2, 2., 2)); json.dumps(t, allow_nan=False)


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4B").exists())

    def test_eksik_bozuk_celisen(self):
        (self.kok / "son.npz").write_bytes(HAM[:-9]); self.reddet(D.Cakisma)
        (self.kok / "son.npz").unlink(); self.reddet(D.Cakisma)
        (self.kok / "ders_0003.npz").write_bytes(HAM[:-9]); self.reddet(D.BozukKayit)
        (self.kok / "ders_0003.npz").unlink(); self.reddet(D.BozukKayit)

    def test_yanlis_kimlik_sayac_ayar_nan(self):
        def koy(S=S0, **k):
            h = D.paketle(D.numpyye(M, S), dict(META, **k), TOHUM)
            for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(h)
            return dict(BEK, npz=hashlib.sha256(h).hexdigest())
        self.reddet(bek=koy(S=dict(S0, par=dict(S0["par"], bos=S0["par"]["bos"] + 1))))
        self.reddet(bek=koy(toplam=dict(META["toplam"], guncelleme=3))); self.reddet(bek=koy(ayar=dict(A, LR=1e-3)))
        self.reddet(bek=koy(ders=dict(META["ders"], no=2))); self.reddet(bek=koy(ders=dict(META["ders"], durum="suruyor"))); self.reddet(bek=koy(ogrenci="baska"))
        for kotu in (np.nan, np.inf):
            try: b = koy(S=dict(S0, adam=dict(S0["adam"], m=dict(S0["adam"]["m"], bos=jnp.float32(kotu)))))
            except D.DersHatasi: continue
            self.reddet(bek=b)

    def test_gpu_yoksa_baslamaz(self):
        if GPU: self.skipTest("GPU var")
        self.reddet(gpu_sart=True)

    def test_deney_sirasinda_ana_kayit_degisirse_durur(self):
        def kanca(ad):
            if ad == "ana/A/silinmis/0": (self.kok / "son.npz").write_bytes(b"yeni ogrenci")
        with self.assertRaises(D.Cakisma): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_dunya_cakismasi_durdurur(self):
        with unittest.mock.patch.dict(D.ANAHTAR, gecikmeli=D.ANAHTAR["ana"]):
            with self.assertRaisesRegex(D.DersHatasi, "çakışması"): D.dunyalari_denetle(M, S0, PLAN)
        g = D.dunyalari_denetle(M, S0, PLAN); self.assertEqual((len(g["kimlikler"]["ana"]), len(g["kimlikler"]["gecikmeli"])), (8, 4)); self.assertEqual(g["ozet"]["ders4a_904101"]["n"], 4)


class Akis(Ortam):
    NOKTALAR = ("ortak_ara", "ortak_son", "yardimci/D/2", "ana/E/silinmis/1", "ana/B/bellekli/0", "kalici/C", "gecikmeli/F/silinmis/0", "rapor", "son_arsiv", "rapor/Ders4B.json", "tamam")

    def test_kesintiler_ile_kesintisiz_kosu_esit(self):
        C, c = self.yurut(); a = self.durum(); self.assertIn("✔ TAMAMLANDI", c); self.assertEqual(c.count("Ön kontrol GEÇTİ"), 1); self.assertIn("Kaynak tahmini", c)
        agir = {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")}; self.assertEqual(len(agir), 12)
        self.tearDown(); self.setUp(); cik = []
        for n in self.NOKTALAR:
            def kanca(ad, n=n):
                if ad == n: raise Kop(ad)
            k = io.StringIO()
            with contextlib.redirect_stdout(k), self.assertRaises(Kop, msg=n): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca)
            cik.append(k.getvalue()); self.assertFalse((self.yol / "TAMAM.json").exists())
        C2, _ = self.yurut(); b = self.durum(); self.assertEqual(b["oturum_sayisi"], len(self.NOKTALAR) + 1); self.assertIn("D · 2 yardımcı güncelleme geri yüklendi", cik[3]); self.assertFalse((self.yol / "yardimci_ara.bin").exists())
        self.es(a["isler"], b["isler"])
        if not GPU:
            self.assertEqual(b["deneme"], 1); self.assertEqual(self.temizle(a["ortak"]), self.temizle(b["ortak"]))
            for k in ("ana", "gecikmeli", "karar", "davranis", "beceri", "uyku", "teknik"): self.assertEqual(C[k], C2[k], k)
            self.assertEqual(agir, {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")})
        print(f"\n  {len(self.NOKTALAR)} kesinti ve sürdürme: {len(a['isler'])} işin bilimsel içeriği {'bire bir aynı' if TOL == 0 else 'karşılaştırıldı'}")

    def test_kol_sirasi_sonucu_degistirmez(self):
        self.yurut(); a = self.durum(); self.tearDown(); self.setUp()
        self.yurut(kol_sirasi=("F", "E", "D", "C", "B", "A")); b = self.durum(); self.es(a["isler"], b["isler"])
        if not GPU: self.assertEqual(a["ortak"]["tampon"], b["ortak"]["tampon"])

    def test_ornekler_yeniden_uretilemezse_butun_kollar_yeniden_kurulur(self):
        with self.assertRaises(Kop): self.yurut(kes="yardimci/C/2")
        self.assertEqual(sorted(k for k in self.durum()["isler"] if k.startswith("aktarim")), ["aktarim/A", "aktarim/B"])
        asil, say = M.blok_iz, [0]
        def sapan(S):
            r = asil(S); say[0] += 1
            return (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + 1e-6)),) + r[1:] if say[0] > 2 else r        # ön kontrolden sonra GPU sapması
        M.blok_iz = sapan; _, c = self.yurut(); M.blok_iz = asil
        v = self.durum(); self.assertIn("bire bir yeniden üretilemedi", c); self.assertEqual(v["deneme"], 2); self.assertNotIn("geri yüklendi", c)
        for k in D.KOLLAR: self.assertEqual(D.temiz_ac((self.yol / f"kol_{k}_temiz.npz").read_bytes())[1]["deneme"], 2)
        self.assertTrue((self.yol / "durum_deneme1.json").is_file())

    def test_bozuk_yardimci_ara_kayit_durdurur(self):
        with self.assertRaises(Kop): self.yurut(kes="yardimci/C/2")
        p = self.yol / "yardimci_ara.bin"; h = bytearray(p.read_bytes()); h[len(h) // 2] ^= 255; p.write_bytes(bytes(h))
        with self.assertRaisesRegex(D.BozukKayit, "ara kayıt bozuk"): self.yurut()
        self.assertEqual(p.read_bytes(), bytes(h))

    def test_bitmis_deney_tekrarlanmaz_ve_rapor_onarilir(self):
        self.yurut(); once = {p.name: p.read_bytes() for p in self.yol.iterdir()}
        M.blok_iz = None                                    # Eğitim denenirse hata verir.
        _, c = self.yurut(); self.assertIn("eğitim tekrarlanmadı", c); self.assertEqual(once, {p.name: p.read_bytes() for p in self.yol.iterdir()})
        (self.yol / "Ders4B.md").unlink(); (self.yol / "Ders4B.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4B.md", "Ders4B.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"])
        (self.yol / "kol_E_temiz.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "kol_E_temiz.npz").read_bytes(), b"x")

    def test_son_arsivde_bozulma_tamamlandi_yazdirmaz(self):
        with self.assertRaises(Kop): self.yurut(kes="rapor")
        for ad in ("ortak.npz", "kol_F_son.npz", "kol_D_gecikmeli_temiz.npz", "kol_B_temiz.npz"):
            h = (self.yol / ad).read_bytes(); (self.yol / ad).write_bytes(h[:-7])
            with self.assertRaises(D.DersHatasi, msg=ad): self.yurut()
            self.assertEqual((self.yol / ad).read_bytes(), h[:-7]); self.assertFalse((self.yol / "TAMAM.json").exists()); self.assertFalse((self.yol / "Ders4B.md").exists()); (self.yol / ad).write_bytes(h)
        self.yurut(); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        gorulen = []; asil = D.Klasor.yaz
        def izle(k, ad, ham): gorulen.append((ad, bytes(ham))); return asil(k, ad, ham)
        D.Klasor.yaz = izle
        try: self.yurut()
        finally: D.Klasor.yaz = asil
        self.assertEqual(sorted(p.name for p in self.kok.iterdir() if p.is_dir()), ["Ders4A", "Ders4B"]); self.assertEqual([p.name for p in (self.kok / "Ders4B").iterdir()], [self.yol.name])
        t = []; oz = []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz); b = D.tampon_birlestir(M, t)
        iz = [np.asarray(v[q]).astype(np.float32)[i].tobytes()[:64] for v in b.values() for q in ("hedef",) for i in range(4)]
        for ad, ham in gorulen:
            if ad.endswith((".npz", ".bin")) and ham != b"kapandi":
                with np.load(io.BytesIO(ham if ad.endswith(".npz") else ham[32:]), allow_pickle=False) as f:
                    self.assertTrue(all(k in ("tohum_npz", "meta") or k.startswith("par/" if "temiz" in ad else "S/") for k in f.files), ad)
                    ust = {k.split("/")[1] for k in f.files if k.startswith("S/")}
                    if ad.endswith(".bin"): self.assertEqual(ust, {"par", "adam"}); self.assertEqual({k.split("/")[2] for k in f.files if k.startswith("S/par/")}, set(D.EGITILEN))
                    elif "temiz" not in ad: self.assertEqual(ust, set(S0))
                    duz = b"".join(f[k].tobytes() for k in f.files if f[k].dtype.kind == "f")
                    self.assertFalse(any(q in duz for q in iz), ad)
            elif ad.endswith(".json"):
                def gez(x, yol=""):
                    if isinstance(x, dict):
                        for k, v in x.items():
                            if k in ("obs", "gecici", "bellek", "tampon", "E", "F") and "durum" in yol + k: self.assertIsInstance(v, str)      # yalnız özet
                            self.assertNotIn(k, ("hedef", "secilen", "lp")); gez(v, yol + "/" + k)
                    elif isinstance(x, list): self.assertLessEqual(len(x), 256, yol)
                gez(json.loads(ham))
        for p in self.yol.glob("*.npz"):
            if "_son" in p.name: d = D.arsiv_ac(p.read_bytes())[0]; self.assertFalse(any(d[k].any() for k in d if k.startswith("bellek/")))
            with self.assertRaises(D.BozukKayit): D.ac(p.read_bytes())       # Araştırma kopyası ana kayıt sanılamaz.
        self.assertFalse(list(self.yol.glob(".*gecici")))

    def test_on_kontrol_basarisizsa_pilot_baslamaz(self):
        def hata(*a): raise D.DersHatasi("temiz süreç")
        D.temiz_surecte_sina = hata
        with self.assertRaises(D.DersHatasi): self.yurut()
        self.assertFalse((self.kok / "Ders4B").exists())

    def test_cekirdek_sapmasi_yakalanir_tek_seferlik_eylem_farki_durdurmaz(self):
        asil = M.blok_iz; boz = lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:]
        M.blok_iz = lambda S: boz(asil(S))
        with self.assertRaises(D.DersHatasi): self.yurut(yalniz_prova=True)
        say = [0]
        def bir(S): say[0] += 1; return boz(asil(S)) if say[0] == 1 else asil(S)
        M.blok_iz = bir; r, c = self.yurut(yalniz_prova=True); self.assertIn("bir kez daha", c); self.assertIn("GEÇTİ", c); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4B").exists())

    def test_sonlu_olmayan_guncelleme_veya_risk_durdurur(self):
        asil = M.blok_iz
        for tur in ("guncelleme", "risk"):
            say = [0]
            def f(S):
                say[0] += 1; r = asil(S)
                if say[0] <= 3: return r
                return (r[0], dict(r[1], sonlu=jnp.zeros((), bool)), r[2]) if tur == "guncelleme" else (r[0], r[1], dict(r[2], risk=r[2]["risk"] * np.float32(np.nan)))
            M.blok_iz = f
            with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): self.yurut()
            self.assertFalse((self.yol / "TAMAM.json").exists())

    def test_farkli_ortam_karistirilmaz_ve_bozuk_durum_onceki_kopyadan_surer(self):
        with self.assertRaises(Kop): self.yurut(kes="kalici/B")
        (self.yol / "durum.json").write_bytes(b"{yarim")
        with self.assertRaises(Kop): self.yurut(kes="kalici/C")
        self.assertEqual([p.read_bytes() for p in self.yol.glob("durum_bozuk_*")], [b"{yarim"])
        v = self.durum(); self.assertEqual(v["deneme"], 1); v["ortam"]["jax"] = "0.0"; m = json.dumps(v, ensure_ascii=False, sort_keys=True)
        (self.yol / "durum.json").write_text(json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=v)), "utf-8")
        _, c = self.yurut(); self.assertIn("farklı bir ortamda", c); self.assertEqual(self.durum()["deneme"], 2); self.assertTrue((self.yol / "TAMAM.json").exists())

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
        for ad in ("../../son.npz", "/tmp/x", "alt/x", "..", "../../Ders4A/eski/TAMAM.json"):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Aktarim(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t, c.oz = [], []; c.S, _ = D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], c.t, c.oz); c.b = D.tampon_birlestir(M, c.t)
        c.kol = {"A": c.S["par"], **{k: D.aktar(M, X, c.S["par"], k, c.b[k])[0] for k in "BCDEF"}}

    def test_ogretmen_o_andaki_agirlik_ve_bellekle_ve_secim_gercek_akistan(self):
        S = S0
        for _ in range(PLAN["ORTAK"] - PLAN["SON"]): S = M.blok_iz(S)[0]
        for i, q in zip(range(PLAN["ORTAK"] - PLAN["SON"], PLAN["ORTAK"]), self.t):
            S2, _, R = M.blok_iz(S); r = {k: np.asarray(R[k]) for k in D.SECIM_ALANLARI}; sec, Q = D.ornek_sec(r, i, PLAN, A["UFUK"])
            for k in "BCDEF":
                np.testing.assert_allclose(np.asarray(X.cikar(S["par"], S["bellek"], X.acik, q[k]["obs"], q[k]["gecici"])["lp"]), np.asarray(q[k]["hedef"]), atol=max(TOL, 1e-5))
                if k != "B": np.testing.assert_array_equal(np.asarray(R["obs"]).reshape(-1, 1345)[sec[k]], np.asarray(q[k]["obs"])); self.assertTrue(Q["P"]["gecerli"].ravel()[sec[k]].all())
            self.assertGreater(np.abs(np.asarray(X.cikar(S2["par"], S2["bellek"], X.acik, q["E"]["obs"], q["E"]["gecici"])["lp"]) - np.asarray(q["E"]["hedef"])).max(), 1e-5)   # sonraki bellekten öğretmen üretilmedi
            S = S2
        self.assertEqual({len(v["obs"]) for v in self.b.values()}, {PLAN["SON"] * PLAN["ORNEK"]})

    def test_B_4A_yontemi_butun_adimlardan(self):
        """B: 4A'daki jax.random.permutation yöntemi, ayrı anahtar. Son eksik pencereler de seçilebilir."""
        S2, _, R = M.blok_iz(S0); n = A["N"] * A["T"]; son = 0
        for i in range(6):
            s, *_ = D.kol_ornekleri(M, X, S0["par"], S0["bellek"], R, i); k = jax.random.fold_in(jax.random.PRNGKey(D.ANAHTAR["ornek_B"]), i)
            np.testing.assert_array_equal(s["np"]["B"], np.asarray(jax.random.permutation(k, n)[:PLAN["ORNEK"]])); son += (s["np"]["B"] >= n - A["N"]).sum()
        self.assertGreater(son, 0)

    def test_yalniz_izinli_agirliklar_degisir_ve_ana_adam_ayri(self):
        once = D.agac_ozeti(self.S)
        for k in "BCDEF":
            D.donuk_denetimi(X, self.S["par"], self.kol[k])
            for ad in D.EGITILEN: self.assertGreater(np.abs(np.asarray(self.kol[k][ad]) - np.asarray(self.S["par"][ad])).max(), 0, (k, ad))
            np.testing.assert_array_equal(np.asarray(self.kol[k]["orta_w"])[-21:], np.asarray(self.S["par"]["orta_w"])[-21:])
        D.aktar(M, X, self.S["par"], "E", self.b["E"]); self.assertEqual(D.agac_ozeti(self.S), once); self.assertEqual(set(X.yard_adam(self.S["par"])["m"]), set(D.EGITILEN)); self.assertEqual(int(np.asarray(X.yard_adam(self.S["par"])["t"])), 0)
        self.assertEqual(int(np.asarray(self.S["adam"]["t"])), int(np.asarray(S0["adam"]["t"])) + PLAN["ORTAK"] * A["MINI"] * A["GECIS"]); self.assertEqual(len({D.agirlik_id(v) for v in self.kol.values()}), 6)
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["E"], deger_b=self.kol["E"]["deger_b"] + 1))
        w = np.array(self.kol["E"]["orta_w"]); w[-1, 0] += 1
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["E"], orta_w=w))

    def test_sifir_hiz_butce_ve_kl(self):
        p, q = D.aktar(M, X, self.S["par"], "E", self.b["E"], lr=0.); self.assertEqual(D.agirlik_id(p), D.agirlik_id(self.S["par"])); self.assertEqual(q["guncelleme"], 4)
        self.assertEqual(D.PLAN["SON"] * D.PLAN["ORNEK"] // D.PLAN["MB"] * D.PLAN["YGECIS"], 32)
        x = self.b["E"]; kl = lambda p: D.dagilim_farki(x["hedef"], X.cikar(p, D.bos_bellek(M), X.kapali, x["obs"], x["gecici"])["lp"])["kl"]; self.assertLess(kl(D.aktar(M, X, self.S["par"], "E", x, lr=1e-3)[0]), kl(self.S["par"]))

    def test_turev_sayisal_farkla_uyusur(self):
        x = self.b["E"]; bos = D.bos_bellek(M); p = self.S["par"]
        kl = lambda p: float(np.asarray(X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.))[2]["kl"]))
        ad = X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.)); olcek = min(1., PLAN["YGRAD"] / (float(np.asarray(ad[2]["gradyan"])) + 1e-8))
        for k in D.EGITILEN:
            g = np.asarray(ad[1]["m"][k]) / .1 / olcek; boy = np.sqrt((g ** 2).sum()); e = 2e-2 / max(boy, 1)
            say = (kl(dict(p, **{k: p[k] + jnp.asarray(e * g / boy, jnp.float32)})) - kl(dict(p, **{k: p[k] - jnp.asarray(e * g / boy, jnp.float32)}))) / (2 * e); self.assertLess(abs(say - boy), .05 * boy + 1e-4, (k, say, boy))

    def test_silme_sinamalari_gecer_ve_her_kolda_sizintiyi_yakalar(self):
        o, g = self.b["F"]["obs"], self.b["F"]["gecici"]; s = D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], self.kol, o, g)
        self.assertEqual(s["bos_bellekte_okuma_agirligi"], 0); self.assertEqual(s["geri_alininca_A_farki"], {k: 0. for k in "BCDEF"}); self.assertTrue(s["geri_alininca_agirlik_A_ile_ayni"])
        for k in "BCDEF":
            with self.assertRaises(D.DersHatasi, msg=k): D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, **{k: dict(self.kol[k], govde_b=self.kol[k]["govde_b"] + .01)}), o, g)

    def test_kalicilik_ortak_baslar_ve_bellek_her_guncellemede_bosalir(self):
        bos, asil, gor = D.bos_bellek(M), M.blok_iz, []
        for k, v in bos.items(): self.assertEqual((v.shape, np.dtype(v.dtype)), (S0["bellek"][k].shape, np.dtype(S0["bellek"][k].dtype))); self.assertFalse(np.asarray(v).any())
        M.blok_iz = lambda S: (gor.append(any(np.asarray(v).any() for v in S["bellek"].values())), asil(S))[1]
        try:
            M.PLAN = dict(PLAN, KALICI=2); r = {k: D.kalici_egit(M, self.S, self.kol[k], bos) for k in ("A", "E")}
        finally: M.blok_iz, M.PLAN = asil, PLAN
        self.assertEqual(gor, [False] * 4); self.assertEqual(r["A"][1]["baslangic"], r["E"][1]["baslangic"]); self.assertFalse(any(np.asarray(v).any() for v in r["E"][0]["bellek"].values()))
        self.assertEqual(r["E"][1]["adam_t"], int(np.asarray(self.S["adam"]["t"])) + 2 * A["MINI"] * A["GECIS"])

    def test_olcum_ogrenmez_ve_uyku_sayaclari_tutarli(self):
        """Yorgun ve uyumaya zorlanan bir öğrenciyle gerçek ortamda uyku girişleri; kimlik: giriş = dinç + bölünme + ölüm + kesilme."""
        p = dict(self.S["par"], eylem_b=self.S["par"]["eylem_b"] + jnp.asarray(np.eye(17, dtype=np.float32)[6] * 50)); kim = D.agac_ozeti(dict(p=p, b=self.S["bellek"])); dg = M.dogur
        e = D.motor_kur(dict(A, OLC_T=100), TA)
        h, _ = D.parti_olc(e, p, self.S["bellek"], D.TUM_ACIK, 3, 0); self.assertEqual(D.agac_ozeti(dict(p=p, b=self.S["bellek"])), kim); D.panel_denetle(h, 4, "deneme"); u = D.uyku_ozeti(h)
        self.assertGreater(u["giren"], 0); self.assertGreater(u["toplam"]["uyanma_dinc"], 0); self.assertEqual(u["giren"] + u["hic_girmeyen"], 4); self.assertGreaterEqual(u["firsat_olan"], u["giren"]); print("\n  zorlanmış uyku:", u["toplam"])

    def test_temiz_paket_ve_ayri_cpu_sureci(self):
        h = D.temiz_paket(self.kol["E"], TOHUM, dict(kol="E")); par, m, t = D.temiz_ac(h); self.assertEqual((m["agirlik"], t), (D.agirlik_id(self.kol["E"]), TOHUM))
        with np.load(io.BytesIO(h), allow_pickle=False) as f: self.assertFalse([k for k in f.files if "adam" in k or "bellek" in k or "obs" in k])
        b = bytearray(h); b[len(b) // 2] ^= 255
        for kotu in (bytes(b), h[:-20], HAM):
            with self.assertRaises(D.BozukKayit): D.temiz_ac(kotu)
        with self.assertRaises(D.BozukKayit): D.temiz_paket(dict(self.kol["E"], bos=jnp.float32(np.nan)), TOHUM, {})
        o, g = self.b["E"]["obs"][:8], self.b["E"]["gecici"][:8]; bek = {k: X.cikar(p, D.bos_bellek(M), X.kapali, o, g)["lp"] for k, p in self.kol.items()}
        with tempfile.TemporaryDirectory() as d:
            f = TEMIZ_SUREC(A, {k: D.temiz_paket(p, TOHUM, dict(kol=k)) for k, p in self.kol.items()}, o, g, bek, d); self.assertEqual(os.listdir(d), []); self.assertEqual(set(f), set(D.KOLLAR)); self.assertLess(max(f.values()), D.TEMIZ_TOL)
            self.assertGreater(TEMIZ_SUREC(A, {"E": D.temiz_paket(self.S["par"], TOHUM, {})}, o, g, {"E": bek["E"]}, d)["E"], f["E"])


class Karar(unittest.TestCase):
    """Yapay dünya ölçümlerinden bütün istatistik ve rapor hattı. Gerçek sonuç değildir."""
    @classmethod
    def setUpClass(c):
        c.yapi = json.loads(json.dumps(D.kimlik_kur(D.AYAR, dict(D.PLAN, BOOT=4000), D.KAYNAK)[1]))

    def v(self, ana=None, gec=None, acik=0., yasam=(0, 0), beceri={}, gec_beceri={}, kl=None, gurultu=2., havuz=7800, ara=.02):
        """ana/gec: kol → ödül kayması. beceri: (kol, sıra) → başarım olasılığı."""
        r = np.random.default_rng(3); I = {}; P = D.PLAN
        def panel(q, kay, yas, bec, k, d):
            t = np.random.default_rng([q, d]); n = 64; g = np.random.default_rng([q, d, "ABCDEF".index(k)])
            h = {s: np.zeros(n, int).tolist() for s in D.OLCUM_SAYILARI}; b = np.zeros((n, 22), int); b[:, :5] = 1
            for (kk, i), p in bec.items():
                if kk == k: b[:, i] = np.arange(n) < round(p * n)
            uy = b[:, 15]; h.update(uzunluk=(500 + t.integers(-99, 99, n) + yas).tolist(), odul=np.round(17 + t.normal(0, 2, n) + kay + g.normal(0, gurultu / 2, n), 1).tolist(), uyku_firsati=np.ones(n, int).tolist(), uykuya_giris=uy.tolist(), uyanma_dinc=uy.tolist())
            h.update({s: np.zeros(n, int).tolist() for s in ("sure", "bitmedi", "lav", "uykuda_kesilen", "ilk_yeme", "ilk_icme")}, olum=np.ones(n, int).tolist(), basarim=b.sum(1).tolist(), basarim_bit=(b << np.arange(22)).sum(1).tolist()); return h
        for k in D.KOLLAR:
            for q in range(P["PARTI"]): I[f"ana/{k}/silinmis/{q}"] = panel(q, (ana or {}).get(k, 0), yasam[0] * (k == "E"), beceri, k, 0); I[f"ana/{k}/bellekli/{q}"] = panel(q, (ana or {}).get(k, 0) + acik, 0, beceri, k, 0)
            for q in range(P["GEC_PARTI"]): I[f"gecikmeli/{k}/silinmis/{q}"] = panel(q, (gec if gec is not None else ana or {}).get(k, 0), yasam[1] * (k == "E"), gec_beceri, k, 1)
            I[f"aktarim/{k}"] = dict(guncelleme=0, atil_kopya_sure_sn=1.) if k == "A" else dict(guncelleme=32, sure_sn=1., ilk_kl=.1, son_kl=.05); I[f"kalici/{k}"] = dict(guncelleme=16, baslangic="x", sure_sn=1., gecis=131072)
        f = dict(kl=.05, en_olasi_eylem_uyusmasi=.9); kl = kl or {}
        I.update(sinama=dict(maske_ile_fiziksel_silme_farki=0., silinmisken_icerik_degisince_fark=0., bos_bellekte_okuma_agirligi=0., geri_alininca_A_farki={k: 0. for k in "BCDEF"}, geri_alininca_agirlik_A_ile_ayni=True, temiz_surec_farki={k: 0. for k in D.KOLLAR}),
                 gecikmeli_kontrol={k: 0. for k in D.KOLLAR}, dunyalar=dict(cakisma=0, ozet=dict(ana=dict(n=512))),
                 davranis=dict(kol={k: dict(tam_ogretmene=dict(f, kl=kl.get(k, .05)), uyanik_tam_ogretmene=f, deger_sapmasi=0., risk_sapmasi=0., deger_sapmasi_ogretmenden=0., risk_sapmasi_ogretmenden=0.) for k in D.KOLLAR}, kollar_arasi={k: dict(kl=ara if k == "E−F" else .01) for k in ("E−F", "E−A", "E−B", "E−C", "E−D", "C−F", "D−F", "B−F")}))
        L = np.random.default_rng(0); R = Secim().olayli(); ss = []
        for i in range(4):
            s, Q = D.ornek_sec(R, i, D.PLAN, 8); s["B"] = L.permutation(8192)[:512]; ss.append(D.secim_ozeti(R, s, Q, np.zeros((128, 64), bool), 64, 8))
        sec = D.secim_topla(ss); sec["havuz_boyutlari"] = [havuz] * 4
        tek = dict(odul=17.5, ders3_odul=17.5); return json.loads(json.dumps(dict(deney="yapay", deneme=1, ortam=dict(aygit="yapay", jax="0", craftax="0"), prova=dict(ders3_ppo_ile_fark=dict(en_buyuk=0.), risk_eylem_oncesi_fark=0.), tekrar=dict(eski=tek, yeni=tek), isler=I, sure={}, vram="0", oturum_sayisi=1, kaynak_dosyalari={},
                    ortak=dict(secim=sec, ornek={k: 2048 for k in "BCDEF"}, sure_sn=1., say=dict(gecis=262144, yazma=1)))))

    def k(self, **q):
        C, dos = D.rapor_uret(self.v(**q), self.yapi); self.assertIn(C["karar"]["hukum"], dos["Ders4B.md"].decode()); json.loads(dos["Ders4B.json"]); return C["karar"], dos["Ders4B.md"].decode()

    def test_olumlu_belirsiz_olumsuz(self):
        k, m = self.k(ana=dict(E=1.)); self.assertEqual((k["hukum"], k["zarar_uyarisi"]), ("OLUMLU PİLOT", False)); self.assertIn("otomatik geçiş sağlamaz", k["terfi"]); self.assertIn("tekrar gerekir", " ".join(k["yorum"]))
        k, _ = self.k(); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("önerilmez", k["terfi"]); self.assertTrue(any("sıfırı kapsıyor" in y for y in k["yorum"]))
        k, _ = self.k(ana=dict(E=-1.)); self.assertEqual(k["hukum"], "OLUMSUZ İŞARET")
        k, _ = self.k(ana=dict(E=1., F=1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("seçimin faydası gösterilmedi" in y for y in k["yorum"]))
        k, _ = self.k(ana=dict(E=1., F=1., B=1.)); self.assertTrue(any("yalnız A" in y for y in k["yorum"]))
        k, _ = self.k(ana=dict(E=1.), gec=dict(E=-1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("Kısa dayanıklılık gösterilmedi" in y for y in k["yorum"]))

    def test_kesifsel_kollar_kazanan_olmaz(self):
        k, _ = self.k(ana=dict(C=2.)); self.assertNotEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(any("Keşifsel: C" in y for y in k["yorum"])); self.assertIn("ayrı bir doğrulama", k["ders4c"])
        k, _ = self.k(ana=dict(E=1., C=1.)); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(any("birleştirmenin üstün olduğu söylenemez" in y for y in k["yorum"]))
        k, _ = self.k(acik=1.); self.assertEqual(k["bellek_yarari"], "+"); self.assertIn("bağlama duyarlı", k["ders4c"])
        k, _ = self.k(havuz=8192); self.assertTrue(any("iki bağımsız rastgele" in y for y in k["yorum"]))

    def test_gecikmeli_beceri_kaybi_ve_yasam(self):
        k, m = self.k(ana=dict(E=1.), beceri={(q, 15): 1. for q in D.KOLLAR}, gec_beceri={**{(q, 15): 1. for q in D.KOLLAR}, ("E", 15): .875}); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(k["zarar_uyarisi"]); self.assertEqual(k["dusen_beceri"], dict(ana=[], gecikmeli=["uyanma"]))
        self.assertIn("önerilmez", k["terfi"]); self.assertIn("224/256", m); self.assertIn("ZARAR UYARISI", m)
        for y in ((-3, 5), (5, -3)): self.assertTrue(self.k(ana=dict(E=1.), yasam=y)[0]["zarar_uyarisi"])

    def test_zayif_mudahale_acikca_yazilir(self):
        k, m = self.k(ara=.001); self.assertTrue(k["mudahale_zayif"]); self.assertIn("seçimin önemsiz olduğunu göstermez", m); self.assertIn("daha güçlü bir kural", k["ders4c"]); self.assertFalse(self.k()[0]["mudahale_zayif"])

    def test_yalniz_kl_iyilesmesi_basari_degil(self):
        k, _ = self.k(kl=dict(E=.001)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertEqual(k["kl_en_kucuk"], "E"); self.assertTrue(any("tek başına başarı değildir" in y for y in k["yorum"]))

    def test_yuvarlama_esigi(self):
        a = lambda alt: dict(ortalama=.2, ar95=[.1, .3], ar9833=[alt, .4])
        def C(alt, g=.1): return dict(ana={k: dict(odul=a(alt), uzunluk=dict(ortalama=1.)) for k in ("E−F", "E−A", "E−B", "E−C", "E−D", "C−F", "D−F")}, gecikmeli={k: dict(odul=dict(a(alt), ortalama=g), uzunluk=dict(ortalama=1.)) for k in ("E−F", "E−A", "E−B")},
            teknik=dict(x=True), beceri=dict(ana=[], gecikmeli=[]), davranis=dict(kol={k: dict(tam_ogretmene=dict(kl=.1)) for k in D.KOLLAR}, kollar_arasi={"E−F": dict(kl=.2), "B−F": dict(kl=.1)}), bellek_yarari=dict(A=dict(odul=a(.1))), ortak=dict(ornek=dict(E=10), secim=dict(havuz_esit=False, ortusme=dict(EF=5))))
        h = lambda *q: D.karar_ver(C(*q))["hukum"]
        self.assertEqual(h(1e-9), "OLUMLU PİLOT"); self.assertEqual(h(0.), "BELİRSİZ"); self.assertEqual(h(-1e-9), "BELİRSİZ"); self.assertEqual(h(.1, 1e-9), "OLUMLU PİLOT"); self.assertEqual(h(.1, 0.), "BELİRSİZ")
        q = C(.1); q["teknik"]["x"] = False; self.assertEqual(D.karar_ver(q)["hukum"], "GEÇERSİZ")
        q = C(.1); q["ana"]["E−F"]["odul"]["ar9833"][0] = float("nan")
        with self.assertRaises(D.BozukKayit): D.karar_ver(q)
        b = lambda x, y, n: D.dusen_beceriler([dict(beceri="b", n=n, x_sayi=x, y_sayi=y)]); self.assertEqual(b(76, 80, 100), []); self.assertEqual(b(75, 80, 100), ["b"]); self.assertEqual(b(70, 79, 100), []); self.assertEqual(b(231, 244, 256), ["b"]); self.assertEqual(b(232, 244, 256), [])

    def test_aralik_yuvarlanmaz_ve_tam_sayidir(self):
        r = D.aralik(np.r_[np.ones(64), -np.ones(64)], 20000); self.assertEqual(r["ortalama"], 0); self.assertAlmostEqual(r["ar95"][1], 1.96 / 128 ** .5, delta=.02); self.assertAlmostEqual(r["ar9833"][1], 2.394 / 128 ** .5, delta=.02)
        self.assertEqual(D.aralik([2.] * 9, 500)["ar95"], [2., 2.]); f = np.array([.1, .2, -.3] * 20); self.assertEqual(D.aralik(f, 500, 1000)["ortalama"], 0.); self.assertEqual(D.aralik([1e-3] + [0.] * 299, 10, 1000)["ortalama"], 1 / 300000)
        for kotu in ([], [np.nan], [np.inf], [.5]):
            with self.assertRaises(D.BozukKayit): D.aralik(kotu, 10)

    def test_eksik_veya_hatali_panelde_hukum_yok(self):
        asil = self.v(ana=dict(E=1.))
        def dene(f):
            v = json.loads(json.dumps(asil)); f(v["isler"])
            with self.assertRaises(D.BozukKayit): D.rapor_uret(v, self.yapi)
        dene(lambda I: I.pop("gecikmeli/F/silinmis/3")); dene(lambda I: I["ana/E/silinmis/0"]["odul"].pop()); dene(lambda I: I["ana/B/silinmis/2"]["odul"].__setitem__(5, float("nan"))); dene(lambda I: I["ana/A/bellekli/7"].pop("uzunluk"))
        dene(lambda I: I["ana/C/silinmis/1"]["basarim"].__setitem__(0, 21)); dene(lambda I: I["ana/D/silinmis/1"]["uykuya_giris"].__setitem__(0, 3)); dene(lambda I: I["ana/D/silinmis/1"]["olum"].__setitem__(0, 0))
        v = json.loads(json.dumps(asil)); v["isler"]["aktarim/E"]["guncelleme"] = 31; self.assertEqual(D.rapor_uret(v, self.yapi)[0]["karar"]["hukum"], "GEÇERSİZ")


import unittest.mock
if __name__ == "__main__":
    unittest.main(verbosity=2)
