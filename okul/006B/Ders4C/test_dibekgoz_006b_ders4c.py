"""Dibekgoz 006B · Ders 4C otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4c.py ogrenci.npz [ders_0003.npz ders4b_kodu.py]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya (3. dersin özel tam kaydı ve T4'te çalışan 4B 1.1 kodu) verilirse çekirdek onlarla karşılaştırılır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4c", KOK / "Dibekgoz_006B_Ders4C_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
TAM, DERS4B = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=4)
PLAN = dict(D.PLAN, ORTAK=3, SON=2, ORNEK=8, MB=8, KALICI=1, PARTI=2, GEC_PARTI=1, PANEL_ADIM=4, PANEL_DUNYA=2, BOOT=1000)
D.ESKI_PANEL, D.ESKI_EGITIM = {904101: 1, 9042011: 1}, (9042014,)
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
        for d in ("Ders4A", "Ders4B"): (self.kok / d / "eski").mkdir(parents=True); (self.kok / d / "eski" / "TAMAM.json").write_bytes(d.encode())
        self.ana = self.anlik(); self._iz = M.blok_iz; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt, ders arşivi, 4A veya 4B klasörü değişti!")
        M.blok_iz = self._iz; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {str(p.relative_to(self.kok)): p.read_bytes() for p in self.kok.rglob("*") if p.is_file() and "Ders4C" not in p.parts}
    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            if ad == kes: raise Kop(ad)
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("plan", PLAN), bek or BEK, **k)
    @property
    def yol(self): return self.kok / "Ders4C" / D.kimlik_kur(A, PLAN, BEK)[0]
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
        n = json.loads((KOK / "Dibekgoz_006B_Ders4C_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4C_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertEqual(n["metadata"]["colab"]["gpuType"], "T4")
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo", "drive.google.com", "permissions"): self.assertNotIn(yasak, k[0])

    def test_kayitli_ayarlar_talimattaki_gibi(self):
        p = D.PLAN
        self.assertEqual({k: p[k] for k in ("ORTAK", "SON", "ORNEK", "BETA", "KIRP_Z", "RMS_ALT", "MB", "YGECIS", "YLR", "YGRAD", "KALICI", "PARTI", "GEC_PARTI", "BOOT")},
                         dict(ORTAK=32, SON=4, ORNEK=512, BETA=.5, KIRP_Z=2., RMS_ALT=1e-8, MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5, KALICI=16, PARTI=8, GEC_PARTI=4, BOOT=20000))
        self.assertEqual(D.KIYAS, (("C", "A"), ("C", "B"), ("C", "D"))); self.assertEqual(D.KESIF, (("C", "E"), ("E", "B"))); self.assertEqual(D.KOLLAR, tuple("ABCDE"))
        self.assertEqual((D.AYAR["N"], D.AYAR["T"], D.AYAR["MINI"], D.AYAR["GECIS"], D.AYAR["UFUK"], D.AYAR["YUVA"], D.AYAR["GAMMA"], D.AYAR["LAM"]), (64, 128, 4, 2, 8, 64, .99, .95))

    def test_anahtarlar_ayrik(self):
        eski = [904001, 904101, 904102, 904103, 904201, 904301, 904401, 904402, 904403, 904501, 904901, 9042011, 9042012, 9042013, 9042014, 9042021, 9042022, 9042023, 9042024, 9042025, 9042029, 905003, 77003, 31003, 6006, 601]
        v = list(D.ANAHTAR.values()) + list(D.OLCUM_SETLERI.values()) + eski; self.assertEqual(len(v), len(set(v)))

    def test_kimlik_her_karari_kapsar(self):
        k = D.kimlik_kur(A, PLAN, BEK)[0]
        for ad in ("BETA", "KIRP_Z", "GEC_PARTI", "KALICI"): self.assertNotEqual(k, D.kimlik_kur(A, dict(PLAN, **{ad: 9}), BEK)[0])
        self.assertNotEqual(k, D.kimlik_kur(A, PLAN, dict(BEK, npz="x"))[0]); self.assertNotEqual(k, D.kimlik_kur(dict(A, LR=1e-3), PLAN, BEK)[0])
        for ad in ("KOD_OZETI", "HEDEF_KURALI", "ANAHTAR", "HIPOTEZLER", "KOL_ADI", "KIYAS", "KESIF", "LP_TOL"):
            asil = getattr(D, ad)
            try: setattr(D, ad, "x" if isinstance(asil, str) else asil * 2 if isinstance(asil, float) else dict(asil, yeni=1) if isinstance(asil, dict) else asil[:-1]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, BEK)[0], ad)
            finally: setattr(D, ad, asil)


class Cekirdek(unittest.TestCase):
    @unittest.skipUnless(TAM, "3. dersin tam kaydı ve 4B kodu verilmedi")
    def test_gercek_4B_cekirdegi_ve_tam_kayitla_ayni(self):
        """Gerçek tam kayıt (ağırlık, Adam, 64 yuva, dünya) ve T4'te çalışan 4B 1.1 kodu: politika, değer, risk, sayaçlar ve bir PPO güncellemesi."""
        E = modul("d4b_11", DERS4B); self.assertEqual(E.KOD_SURUMU, "006B-Ders4B-1.1"); self.assertEqual(E.AYAR, D.AYAR); self.assertEqual(E.KAYNAK, D.KAYNAK)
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
            else: self.assertTrue(set(iz) < {"obs", "gecici", "a", *D.SECIM_ALANLARI}); izler = iz
            if m is D:
                for q in izler: np.testing.assert_allclose(np.asarray(iz[q]).astype(float), np.asarray(izler[q]).astype(float), atol=TOL, err_msg=q)        # gözlem, eylem, olay ve risk akışı
            r, bas = e.olc(S["par"], S["bellek"], jnp.ones(3, jnp.float32), jax.random.PRNGKey(5)); W.append({k: np.asarray(v) for k, v in r.items()})
        for x, y in zip(*L): np.testing.assert_allclose(x, y, atol=TOL)
        for q in C[1:]:
            tam, en = D.agac_farki(D.numpyye(M, C[0]), D.numpyye(M, q)); self.assertTrue(tam); self.assertLessEqual(en, TOL)
        self.assertEqual(set(O[0]), set(O[1]))
        for k in O[0]: np.testing.assert_allclose(O[0][k], O[1][k], atol=TOL * 100, err_msg=k)
        for k in W[0]: np.testing.assert_allclose(W[0][k].astype(float), W[1][k].astype(float), atol=TOL * 100, err_msg=k)       # yeni uyku sayaçları ölçümü değiştirmez
        print(f"\n  4B 1.1 çekirdeği ve gerçek tam kayıt: tam sayılar aynı, en büyük fark {en:.1e}; ek alan açık/kapalı aynı; 4B ölçüm alanlarının {len(W[0])}'i aynı")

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

    def test_uyuyan_adimlar_dislanir_ama_uykuya_gecis_kalir(self):
        R = akis(T=20, N=2); u = np.zeros((20, 2), bool); u[3:9, 0] = True                    # 2. adımda uyku eylemi seçildi: eylem öncesi hâlâ uyanık
        sec, aday, _ = D.ornek_sec(R, u, 0, dict(D.PLAN, ORNEK=20), 8)
        self.assertEqual(sorted(aday.tolist()), [t * 2 + n for t in range(13) for n in range(2) if not u[t, n]]); self.assertIn(4, aday); self.assertNotIn(6, aday); self.assertEqual(sorted(sec), sorted(aday)); self.assertEqual(len(set(sec)), 20)

    def test_secim_tarafsiz_geri_koymadan_ve_yalniz_anahtara_bagli(self):
        R, u = akis(T=20, N=4), np.zeros((20, 4), bool); p = dict(D.PLAN, ORNEK=13); say = np.zeros(80)
        for i in range(4000):
            s, aday, _ = D.ornek_sec(R, u, i, p, 8); self.assertEqual(len(set(s)), 13); say[s] += 1
        b = 4000 * 13 / 52; self.assertEqual(len(aday), 52); self.assertLess(np.abs(say[aday] - b).max(), 4.5 * np.sqrt(b * .75)); self.assertEqual(say[52:].sum(), 0)
        x = D.ornek_sec(R, u, 7, p, 8)[0]; np.testing.assert_array_equal(x, D.ornek_sec(R, u, 7, p, 8)[0]); self.assertFalse(np.array_equal(x, D.ornek_sec(R, u, 7, p, 8, anahtar=5)[0]))
        R2 = dict(R, odul=np.ones((20, 4)), risk=np.ones((20, 4, 2)), av=np.arange(80.).reshape(20, 4)); np.testing.assert_array_equal(x, D.ornek_sec(R2, u, 7, p, 8)[0])       # ödüle, riske ve avantaja bakmaz

    def test_yetersiz_aday_durdurur(self):
        with self.assertRaisesRegex(D.DersHatasi, "tekrarlanmadı"): D.ornek_sec(akis(T=12, N=64), np.zeros((12, 64), bool), 0, D.PLAN, 8)
        with self.assertRaisesRegex(D.DersHatasi, "uyanık"): D.ornek_sec(akis(T=128, N=64), np.ones((128, 64), bool), 0, D.PLAN, 8)


class Avantaj(unittest.TestCase):
    """PPO'nun kendi gae() işlevi, elle hesaplanmış dizilerle."""
    def gae(self, odul, v, bitti, v_son, uc):
        k = lambda x: jnp.asarray(np.asarray(x, np.float32)[:, None])
        R = dict(odul=k(odul), v=k(v), v_son=k(v_son), bitti=jnp.asarray(np.asarray(bitti, bool)[:, None]))
        a = np.asarray(M.gae(R, jnp.asarray([uc], jnp.float32)))[:, 0]; b = D.gae_bagimsiz({q: np.asarray(x) for q, x in R.items()}, [uc], .99, .95)[:, 0]
        np.testing.assert_allclose(a, b, atol=1e-6); return a

    def test_normal_adim_ve_yasayan_blok_sonu(self):
        a = self.gae([1, 0], [.5, .2], [0, 0], [0, 0], 2.); d1 = .99 * 2 - .2; d0 = 1 + .99 * .2 - .5
        np.testing.assert_allclose(a, [d0 + .99 * .95 * d1, d1], atol=1e-6)

    def test_olumde_gelecek_sifir_ve_reset_sinirindan_sizma_yok(self):
        a = self.gae([0, -.9, 5], [.5, 1., .3], [0, 1, 0], [0, 0, 0], 7.); d1 = -.9 - 1.; np.testing.assert_allclose(a[1], d1, atol=1e-6); np.testing.assert_allclose(a[0], .99 * 1. - .5 + .99 * .95 * d1, atol=1e-6)
        b = self.gae([0, -.9, 500], [.5, 1., .3], [0, 1, 0], [0, 0, 0], -70.); np.testing.assert_allclose(a[:2], b[:2], atol=1e-6)       # sonraki bölüm değişse de önceki bölümün avantajı aynı

    def test_sure_sinirinda_son_gercek_gozlemin_degeri(self):
        a = self.gae([0, .1, 0], [.5, 1., .3], [0, 1, 0], [0, 4., 0], 0.); np.testing.assert_allclose(a[1], .1 + .99 * 4 - 1., atol=1e-6)
        o = self.gae([0, .1, 0], [.5, 1., .3], [0, 1, 0], [0, 0., 0], 0.); self.assertGreater(a[1], o[1]); np.testing.assert_allclose(a[2], o[2])

    def test_gercek_akistaki_ham_avantaj_bagimsiz_hesapla_ayni(self):
        S2, _, R = M.blok_iz(S0); uc = np.asarray(M.ag(S0["par"], S0["bellek"], X.acik, S2["obs"], S2["gecici"])[1])
        np.testing.assert_allclose(np.asarray(R["av"]), D.gae_bagimsiz({k: np.asarray(R[k]) for k in ("odul", "v", "bitti", "v_son")}, uc, .99, .95), atol=max(TOL, 1e-5)); self.assertGreater(np.abs(np.asarray(R["av"])).max(), 0)
        self.assertGreater(abs(float(np.asarray(R["av"]).mean())) + abs(float(np.asarray(R["av"]).std()) - 1), 1e-3)       # normalleştirilmiş minibatch avantajı değil

    def test_rms_kirpma_isaret_ve_merkezleme_yok(self):
        av = np.array([1., 1, 1, 1, 9, -9, 100]); z, s, o = D.sinyal(av, np.arange(6), D.PLAN); self.assertAlmostEqual(s, np.sqrt((4 + 162) / 6)); np.testing.assert_allclose(z[:6], np.clip(av[:6] / s, -2, 2)); self.assertEqual(z[6], 2.); self.assertTrue((z[:4] > 0).all())
        z, s, _ = D.sinyal(np.full(9, 3.), np.arange(9), D.PLAN); np.testing.assert_allclose(z, 1.)                       # sabit avantaj: merkezlenmediği için z = +1
        z, _, _ = D.sinyal(np.full(9, -3.), np.arange(9), D.PLAN); np.testing.assert_allclose(z, -1.)
        z, _, _ = D.sinyal(np.r_[np.zeros(99), 1e6], np.arange(100), D.PLAN); self.assertEqual(z[-1], 2.)
        for a in (np.zeros(5), np.full(5, 1e-9)): z, s, _ = D.sinyal(a, np.arange(5), D.PLAN); self.assertFalse(z.any()); self.assertLessEqual(s, 1e-8)
        z, s, _ = D.sinyal(np.array([1e-7, -1e-7]), np.arange(2), D.PLAN); np.testing.assert_allclose(z, [1, -1])
        for k in (np.nan, np.inf):
            with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): D.sinyal(np.array([0., k]), np.arange(2), D.PLAN)


class Hedef(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(0); self.L = jax.nn.log_softmax(jnp.asarray(r.normal(0, 3, (40, 17)).astype(np.float32))); self.a = jnp.asarray(r.integers(17, size=40).astype(np.int32)); self.z = np.linspace(-2, 2, 40).astype(np.float32)
    def h(self, L, a, z, beta=.5): return np.asarray(X.duzelt(L, a, jnp.asarray(z), jnp.float32(beta)))

    def test_elle(self):
        L = jnp.asarray(np.log(np.array([[.5, .3, .2]], np.float32))); q = np.exp(self.h(L, jnp.asarray([1], jnp.int32), np.float32([2.]))[0]); t = np.array([.5, .3 * np.e, .2]); np.testing.assert_allclose(q, t / t.sum(), rtol=1e-6)

    def test_yon_oran_toplam_ve_sinir(self):
        L, h, a, i = np.asarray(self.L, float), self.h(self.L, self.a, self.z).astype(float), np.asarray(self.a), np.arange(40)
        np.testing.assert_allclose(np.exp(h).sum(-1), 1, atol=1e-6); d = np.exp(h)[i, a] - np.exp(L)[i, a]; self.assertTrue((np.sign(d) == np.sign(self.z)).all())
        f = h - L; f[i, a] -= .5 * self.z; self.assertLess((f.max(-1) - f.min(-1)).max(), 1e-5)                             # diğer eylemlerin birbirine oranı aynı, seçilen tam β·z kaydı
        self.assertLessEqual(np.abs(.5 * self.z).max(), 1.)

    def test_z_sifir_ve_beta_sifir(self):
        np.testing.assert_allclose(self.h(self.L, self.a, 0 * self.z), np.asarray(self.L), atol=1e-6); np.testing.assert_array_equal(self.h(self.L, self.a, self.z, 0.), self.h(self.L, self.a, 0 * self.z))

    def test_uc_logitlerde_kararli(self):
        L = jax.nn.log_softmax(jnp.asarray(np.array([[80., 0, -80], [0, 0, 0], [-300., 0, 300.]], np.float32))); h = self.h(L, jnp.asarray([2, 1, 0], jnp.int32), np.float32([2, -2, 2])); self.assertTrue(np.isfinite(h).all()); np.testing.assert_allclose(np.exp(h.astype(float)).sum(-1), 1, atol=1e-6)

    def test_karistirma_sabit_noktasiz(self):
        for n in (2, 3, 8, 512):
            for i in range(20): e = D.karistir(n, i); self.assertEqual(sorted(e), list(range(n))); self.assertFalse((e == np.arange(n)).any())
        np.testing.assert_array_equal(D.karistir(512, 28), D.karistir(512, 28)); self.assertFalse(np.array_equal(D.karistir(512, 28), D.karistir(512, 29))); self.assertFalse(np.array_equal(D.karistir(512, 28), D.karistir(512, 28, 5)))
        with self.assertRaises(D.DersHatasi): D.karistir(1, 0)
        z = np.r_[np.full(500, .3), np.arange(12)]; q = z[D.karistir(512, 1)]; np.testing.assert_array_equal(np.sort(z), np.sort(q)); self.assertGreater((z == q).mean(), .9)      # eşit sayılar kendiliğinden eşit kalabilir

    def test_hedef_sinamalari_bozugu_yakalar(self):
        Z = jnp.asarray(self.z); zD = jnp.asarray(self.z[D.karistir(40, 0)]); K = jax.nn.log_softmax(self.L * .5); d = lambda L, z: X.duzelt(L, self.a, z, jnp.float32(.5))
        t = dict(a=self.a, z=Z, z_D=zD, L_kapali=K, B=self.L, C=d(self.L, Z), D=d(self.L, zD), E=d(K, Z)); s = D.hedef_sinamalari(M, X, t); self.assertTrue(s["hedef_yonu_dogru"]); self.assertLess(s["C_oran_farki"], 1e-4)
        for k, v in (("C", d(self.L, -Z)), ("C", d(self.L, 2 * Z)), ("D", d(self.L, Z)), ("E", d(self.L, Z)), ("C", t["C"] + .01)):
            with self.assertRaises(D.DersHatasi, msg=k): D.hedef_sinamalari(M, X, dict(t, **{k: v}))


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4C").exists())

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

    def test_eski_ders_klasoru_degisirse_durur(self):
        def kanca(ad):
            if ad == "ana/A/silinmis/0": (self.kok / "Ders4B" / "eski" / "TAMAM.json").write_bytes(b"baska")
        with self.assertRaisesRegex(D.Cakisma, "4A/4B"): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_dunya_cakismasi_durdurur(self):
        with unittest.mock.patch.dict(D.ANAHTAR, gecikmeli=D.ANAHTAR["ana"]):
            with self.assertRaisesRegex(D.DersHatasi, "çakışması"): D.dunyalari_denetle(M, S0, PLAN)
        g = D.dunyalari_denetle(M, S0, PLAN); self.assertEqual((len(g["kimlikler"]["ana"]), len(g["kimlikler"]["gecikmeli"])), (8, 4)); self.assertEqual((g["ozet"]["eski_panel_904101"]["n"], g["ozet"]["eski_panel_9042011"]["n"], g["ozet"]["eski_egitim_9042014"]["n"]), (4, 4, 4))


class Akis(Ortam):
    NOKTALAR = ("ortak_ara", "ortak_son", "yardimci/D/2", "mekanizma", "silme", "ana/E/silinmis/1", "ana/B/bellekli/0", "kalici/C", "gecikmeli/D/silinmis/0", "rapor", "son_arsiv", "rapor/Ders4C.json", "tamam")

    def test_kesintiler_ile_kesintisiz_kosu_esit(self):
        C, c = self.yurut(); a = self.durum(); self.assertIn("✔ TAMAMLANDI", c); self.assertEqual(c.count("Ön kontrol GEÇTİ"), 1); self.assertIn("Kaynak tahmini", c)
        agir = {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")}; self.assertEqual(len(agir), 10)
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
            for k in ("ana", "gecikmeli", "karar", "davranis", "beceri", "uyku", "teknik", "mekanizma"): self.assertEqual(C[k], C2[k], k)
            self.assertEqual(agir, {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")})
        print(f"\n  {len(self.NOKTALAR)} kesinti ve sürdürme: {len(a['isler'])} işin bilimsel içeriği {'bire bir aynı' if TOL == 0 else 'karşılaştırıldı'}")

    def test_kol_sirasi_sonucu_degistirmez(self):
        self.yurut(); a = self.durum(); self.tearDown(); self.setUp()
        self.yurut(kol_sirasi=("E", "D", "C", "B", "A")); b = self.durum(); self.es(a["isler"], b["isler"])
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
        (self.yol / "Ders4C.md").unlink(); (self.yol / "Ders4C.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4C.md", "Ders4C.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"])
        (self.yol / "kol_E_temiz.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "kol_E_temiz.npz").read_bytes(), b"x")

    def test_son_arsivde_bozulma_tamamlandi_yazdirmaz(self):
        with self.assertRaises(Kop): self.yurut(kes="rapor")
        for ad in ("ortak.npz", "kol_E_son.npz", "kol_D_gecikmeli_temiz.npz", "kol_B_temiz.npz"):
            h = (self.yol / ad).read_bytes(); (self.yol / ad).write_bytes(h[:-7])
            with self.assertRaises(D.DersHatasi, msg=ad): self.yurut()
            self.assertEqual((self.yol / ad).read_bytes(), h[:-7]); self.assertFalse((self.yol / "TAMAM.json").exists()); self.assertFalse((self.yol / "Ders4C.md").exists()); (self.yol / ad).write_bytes(h)
        self.yurut(); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        gorulen = []; asil = D.Klasor.yaz
        def izle(k, ad, ham): gorulen.append((ad, bytes(ham))); return asil(k, ad, ham)
        D.Klasor.yaz = izle
        try: self.yurut()
        finally: D.Klasor.yaz = asil
        self.assertEqual(sorted(p.name for p in self.kok.iterdir() if p.is_dir()), ["Ders4A", "Ders4B", "Ders4C"]); self.assertEqual([p.name for p in (self.kok / "Ders4C").iterdir()], [self.yol.name])
        t = []; oz = []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz); b = D.tampon_birlestir(M, t)
        iz = [np.asarray(b[q]).astype(np.float32)[i].tobytes()[:64] for q in "BCDE" for i in range(4)]; self.assertTrue(np.asarray(b["z"]).any())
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
                            if k in ("secilen", "lp", "z", "z_D", "av", "a", "L_kapali"): self.assertIsInstance(v, str)      # yalnız kural metni; sayı dizisi olamaz
                            gez(v, yol + "/" + k)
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
        self.assertFalse((self.kok / "Ders4C").exists())

    def test_cekirdek_sapmasi_yakalanir_tek_seferlik_eylem_farki_durdurmaz(self):
        asil = M.blok_iz; boz = lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:]
        M.blok_iz = lambda S: boz(asil(S))
        with self.assertRaises(D.DersHatasi): self.yurut(yalniz_prova=True)
        say = [0]
        def bir(S): say[0] += 1; return boz(asil(S)) if say[0] == 1 else asil(S)
        M.blok_iz = bir; r, c = self.yurut(yalniz_prova=True); self.assertIn("bir kez daha", c); self.assertIn("GEÇTİ", c); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4C").exists())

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

    def test_olcum_sirasinda_agirlik_degisirse_durur(self):
        asil = D.parti_olc
        def boz(M_, par, *a):
            r = asil(M_, par, *a)
            if a[2] == D.ANAHTAR["ana"]: par["orta_b"] = par["orta_b"] + 1e-3
            return r
        D.parti_olc = boz
        try:
            with self.assertRaisesRegex(D.DersHatasi, "Ölçüm sırasında ağırlık"): self.yurut()
        finally: D.parti_olc = asil
        self.assertFalse([k for k in self.durum()["isler"] if k.startswith("ana/")]); self.assertFalse((self.yol / "TAMAM.json").exists())

    def test_yarim_yazma_eski_dosyayi_bozmaz(self):
        k = D.Klasor(self.kok, "deneme"); k.oturum_ac(); k.yaz("a.json", b"saglam"); asil = D.os.replace
        def kes(a, b):
            if str(b).endswith("a.json"): raise OSError("bağlantı koptu")
            return asil(a, b)
        D.os.replace = kes
        try:
            with self.assertRaises(OSError): k.yaz("a.json", b"yarim kalan")
        finally: D.os.replace = asil
        self.assertEqual((k.yol / "a.json").read_bytes(), b"saglam"); self.assertFalse(list(k.yol.glob(".*gecici")))

    def test_yazma_kapisi(self):
        k = D.Klasor(self.kok, "deneme")
        with self.assertRaises(D.DersHatasi): k.yaz("a.json", b"x")
        k.oturum_ac()
        for ad in ("../../son.npz", "/tmp/x", "alt/x", "..", "../../Ders4A/eski/TAMAM.json", "../../Ders4B/eski/TAMAM.json"):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Aktarim(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t, c.oz = [], []; c.S, _ = D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], c.t, c.oz); c.b = D.tampon_birlestir(M, c.t)
        c.kol = {"A": c.S["par"], **{k: D.aktar(M, X, c.S["par"], k, D.kol_verisi(c.b, k))[0] for k in "BCDE"}}

    def test_hedefler_o_andaki_ogretmenden_ve_ortak_orneklerden(self):
        S = S0
        for _ in range(PLAN["ORTAK"] - PLAN["SON"]): S = M.blok_iz(S)[0]
        for i, q in zip(range(PLAN["ORTAK"] - PLAN["SON"], PLAN["ORTAK"]), self.t):
            S2, _, R = M.blok_iz(S); r = {k: np.asarray(R[k]) for k in D.SECIM_ALANLARI}; ob = np.asarray(R["obs"]).reshape(-1, 1345); sec, aday, P = D.ornek_sec(r, ob[:, 1344].reshape(r["bitti"].shape) > .5, i, PLAN, A["UFUK"])
            np.testing.assert_array_equal(ob[sec], np.asarray(q["obs"])); np.testing.assert_array_equal(np.asarray(R["a"]).ravel()[sec], np.asarray(q["a"])); z = D.sinyal(r["av"], aday, PLAN)[0][sec].astype(np.float32); np.testing.assert_array_equal(z, np.asarray(q["z"])); np.testing.assert_array_equal(z[D.karistir(len(sec), i)], np.asarray(q["z_D"]))
            np.testing.assert_allclose(np.asarray(q["B"])[np.arange(len(sec)), np.asarray(q["a"])], r["lp"].ravel()[sec], atol=max(TOL, 1e-5) * 10)       # öğretmen, eylemi üreten politika
            for k, m, zz in (("B", X.acik, 0 * z), ("C", X.acik, z), ("D", X.acik, z[D.karistir(len(sec), i)]), ("E", X.kapali, z)):
                L = X.cikar(S["par"], S["bellek"], m, q["obs"], q["gecici"])["lp"]; np.testing.assert_allclose(np.asarray(X.duzelt(L, q["a"], jnp.asarray(zz), jnp.float32(.5))), np.asarray(q[k]), atol=max(TOL, 1e-5))
            self.assertGreater(np.abs(np.asarray(X.cikar(S2["par"], S2["bellek"], X.acik, q["obs"], q["gecici"])["lp"]) - np.asarray(q["B"])).max(), 1e-5)     # son ağırlıkla yeniden etiketleme yok
            S = S2
        self.assertGreater(np.abs(np.asarray(self.b["C"]) - np.asarray(self.b["E"])).max(), 1e-4); self.assertEqual(len(self.b["obs"]), PLAN["SON"] * PLAN["ORNEK"])

    def test_gelecek_odul_yalniz_hedefi_degistirir(self):
        """Aynı eylem öncesi girdi ve öğretmen; daha iyi sonuç hedefi yukarı, daha kötü sonuç aşağı iter. Öğrenci girdisinde sonuç yoktur."""
        _, _, R = M.blok_iz(S0); f = lambda k: D.kol_hedefleri(M, X, S0["par"], S0["bellek"], dict(R, av=R["av"] + k), 0)[0]; a, iyi, kotu = f(0.), f(50.), f(-50.)
        for k in ("obs", "gecici", "a", "B", "L_kapali"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(iyi[k])); np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(kotu[k]))
        p = {k: D.secilen(v["C"], v["a"]) for k, v in dict(a=a, iyi=iyi, kotu=kotu).items()}; t = D.secilen(a["B"], a["a"]); self.assertTrue((p["iyi"] >= t).all()); self.assertTrue((p["kotu"] <= t).all()); self.assertGreater((p["iyi"] - p["kotu"]).max(), 1e-3)
        self.assertEqual(set(D.kol_verisi(a, "C")), {"obs", "gecici", "hedef"})

    def test_beta_sifirsa_C_B_ve_D_ayni_egitim(self):
        try:
            M.PLAN = dict(PLAN, BETA=0.); t, oz = [], []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz); b = D.tampon_birlestir(M, t)
        finally: M.PLAN = PLAN
        for k in "CD": np.testing.assert_array_equal(np.asarray(b[k]), np.asarray(b["B"]))
        p = {k: D.agirlik_id(D.aktar(M, X, self.S["par"], k, D.kol_verisi(b, k))[0]) for k in "BCD"}; self.assertEqual(len(set(p.values())), 1); self.assertEqual(p["B"], D.agirlik_id(self.kol["B"])); h = D.hedef_ozeti(b); self.assertTrue(h["CD_ayni"] and h["CB_ayni"])

    def test_sinyal_yoksa_raporlanir(self):
        _, _, R = M.blok_iz(S0); t, oz = D.kol_hedefleri(M, X, S0["par"], S0["bellek"], dict(R, av=R["av"] * 0), 0); self.assertTrue(oz["sinyal_yok"]); h = D.hedef_ozeti(t); self.assertTrue(h["z_hepsi_sifir"]); self.assertTrue(h["CD_ayni"]); self.assertIsNone(h["D_korelasyon"]); json.dumps(h, allow_nan=False)
        np.testing.assert_array_equal(np.asarray(t["C"]), np.asarray(t["B"]))

    def test_akis_disindan_etiketleme_ve_sonsuz_deger_durdurur(self):
        S2, _, R = M.blok_iz(S0)
        with self.assertRaisesRegex(D.DersHatasi, "log olasılığı"): D.kol_hedefleri(M, X, dict(S0["par"], eylem_w=S0["par"]["eylem_w"] * 1.5), S0["bellek"], R, 0)
        for k in ("av", "lp", "v"):
            with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): D.kol_hedefleri(M, X, S0["par"], S0["bellek"], dict(R, **{k: R[k] * np.float32(np.nan)}), 0)

    def test_mekanizma_ozeti(self):
        g = D.mekanizma(M, X, self.kol, self.b); json.dumps(g, allow_nan=False); self.assertEqual(set(g["kol"]), set(D.KOLLAR)); self.assertEqual(g["kol"]["A"]["degisim"], {k: (None if v is None else 0.) for k, v in g["kol"]["A"]["degisim"].items()})
        try: M.PLAN = dict(PLAN, YGECIS=60); uzun = {k: (v if k == "A" else D.aktar(M, X, self.S["par"], k, D.kol_verisi(self.b, k), lr=5e-4)[0]) for k, v in self.kol.items()}       # yeterince öğrenince her kol kendi hedefine en yakın
        finally: M.PLAN = PLAN
        q = D.mekanizma(M, X, uzun, self.b)
        self.assertTrue(q["C_hedefe_yaklasti"]); self.assertTrue(q["C_yonu_izledi"]); self.assertLess(q["kol"]["C"]["hedefe_kl"]["C"], q["kol"]["B"]["hedefe_kl"]["C"]); self.assertLess(q["kol"]["D"]["hedefe_kl"]["D"], q["kol"]["C"]["hedefe_kl"]["D"])

    def test_yalniz_izinli_agirliklar_degisir_ve_ana_adam_ayri(self):
        once = D.agac_ozeti(self.S)
        for k in "BCDE":
            D.donuk_denetimi(X, self.S["par"], self.kol[k])
            for ad in D.EGITILEN: self.assertGreater(np.abs(np.asarray(self.kol[k][ad]) - np.asarray(self.S["par"][ad])).max(), 0, (k, ad))
            np.testing.assert_array_equal(np.asarray(self.kol[k]["orta_w"])[-21:], np.asarray(self.S["par"]["orta_w"])[-21:])
        D.aktar(M, X, self.S["par"], "C", D.kol_verisi(self.b, "C")); self.assertEqual(D.agac_ozeti(self.S), once); self.assertEqual(set(X.yard_adam(self.S["par"])["m"]), set(D.EGITILEN)); self.assertEqual(int(np.asarray(X.yard_adam(self.S["par"])["t"])), 0)
        self.assertEqual(int(np.asarray(self.S["adam"]["t"])), int(np.asarray(S0["adam"]["t"])) + PLAN["ORTAK"] * A["MINI"] * A["GECIS"]); self.assertEqual(len({D.agirlik_id(v) for v in self.kol.values()}), 5)
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["E"], deger_b=self.kol["E"]["deger_b"] + 1))
        w = np.array(self.kol["E"]["orta_w"]); w[-1, 0] += 1
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], dict(self.kol["E"], orta_w=w))

    def test_sifir_hiz_butce_ve_kl(self):
        p, q = D.aktar(M, X, self.S["par"], "C", D.kol_verisi(self.b, "C"), lr=0.); self.assertEqual(D.agirlik_id(p), D.agirlik_id(self.S["par"])); self.assertEqual(q["guncelleme"], 4)
        self.assertEqual(D.PLAN["SON"] * D.PLAN["ORNEK"] // D.PLAN["MB"] * D.PLAN["YGECIS"], 32)
        x = D.kol_verisi(self.b, "C"); kl = lambda p: D.dagilim_farki(x["hedef"], X.cikar(p, D.bos_bellek(M), X.kapali, x["obs"], x["gecici"])["lp"])["kl"]; self.assertLess(kl(D.aktar(M, X, self.S["par"], "C", x, lr=1e-3)[0]), kl(self.S["par"]))

    def test_turev_sayisal_farkla_uyusur(self):
        x = D.kol_verisi(self.b, "C"); bos = D.bos_bellek(M); p = self.S["par"]
        kl = lambda p: float(np.asarray(X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.))[2]["kl"]))
        ad = X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.)); olcek = min(1., PLAN["YGRAD"] / (float(np.asarray(ad[2]["gradyan"])) + 1e-8))
        for k in D.EGITILEN:
            g = np.asarray(ad[1]["m"][k]) / .1 / olcek; boy = np.sqrt((g ** 2).sum()); e = 2e-2 / max(boy, 1)
            say = (kl(dict(p, **{k: p[k] + jnp.asarray(e * g / boy, jnp.float32)})) - kl(dict(p, **{k: p[k] - jnp.asarray(e * g / boy, jnp.float32)}))) / (2 * e); self.assertLess(abs(say - boy), .05 * boy + 1e-4, (k, say, boy))

    def test_silme_sinamalari_gecer_ve_her_kolda_sizintiyi_yakalar(self):
        o, g = self.b["obs"], self.b["gecici"]; s = D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], self.kol, o, g)
        self.assertEqual(s["bos_bellekte_okuma_agirligi"], 0); self.assertEqual(s["geri_alininca_A_farki"], {k: 0. for k in "BCDE"}); self.assertTrue(s["geri_alininca_agirlik_A_ile_ayni"])
        for k in "BCDE":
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
        o, g = self.b["obs"][:8], self.b["gecici"][:8]; bek = {k: X.cikar(p, D.bos_bellek(M), X.kapali, o, g)["lp"] for k, p in self.kol.items()}
        with tempfile.TemporaryDirectory() as d:
            f = TEMIZ_SUREC(A, {k: D.temiz_paket(p, TOHUM, dict(kol=k)) for k, p in self.kol.items()}, o, g, bek, d); self.assertEqual(os.listdir(d), []); self.assertEqual(set(f), set(D.KOLLAR)); self.assertLess(max(f.values()), D.TEMIZ_TOL)
            self.assertGreater(TEMIZ_SUREC(A, {"E": D.temiz_paket(self.S["par"], TOHUM, {})}, o, g, {"E": bek["E"]}, d)["E"], f["E"])


class Karar(unittest.TestCase):
    """Yapay dünya ölçümlerinden bütün istatistik ve rapor hattı. Gerçek sonuç değildir."""
    @classmethod
    def setUpClass(c):
        c.yapi = json.loads(json.dumps(D.kimlik_kur(D.AYAR, dict(D.PLAN, BOOT=4000), D.KAYNAK)[1]))

    def v(self, gec=None, ana=None, acik=0., yasam=(0, 0), beceri={}, gec_beceri={}, ayni=False, sifir=False, izledi=True, gurultu=2., yakin=False):
        """gec/ana: kol → ödül kayması. beceri: (kol, sıra) → başarım olasılığı."""
        I, P = {}, D.PLAN; ana = gec if ana is None else ana
        def panel(q, kay, yas, bec, k, d):
            t = np.random.default_rng([q, d]); n = 64; g = np.random.default_rng([q, d, "ABCDE".index(k)])
            h = {s: np.zeros(n, int).tolist() for s in D.OLCUM_SAYILARI}; b = np.zeros((n, 22), int); b[:, :5] = 1
            for (kk, i), p in bec.items():
                if kk == k: b[:, i] = np.arange(n) < round(p * n)
            uy = b[:, 15]; h.update(uzunluk=(500 + t.integers(-99, 99, n) + yas).tolist(), odul=np.round(17 + t.normal(0, 2, n) + kay + g.normal(0, gurultu / 2, n), 1).tolist(), uyku_firsati=np.ones(n, int).tolist(), uykuya_giris=uy.tolist(), uyanma_dinc=uy.tolist())
            h.update({s: np.zeros(n, int).tolist() for s in ("sure", "bitmedi", "lav", "uykuda_kesilen", "ilk_yeme", "ilk_icme")}, olum=np.ones(n, int).tolist(), basarim=b.sum(1).tolist(), basarim_bit=(b << np.arange(22)).sum(1).tolist(), dunya_no=[q * n + i for i in range(n)]); return h
        for k in D.KOLLAR:
            for q in range(P["PARTI"]): I[f"ana/{k}/silinmis/{q}"] = panel(q, (ana or {}).get(k, 0), yasam[0] * (k == "C"), beceri, k, 0); I[f"ana/{k}/bellekli/{q}"] = panel(q, (ana or {}).get(k, 0) + acik, 0, beceri, k, 0)
            for q in range(P["GEC_PARTI"]): I[f"gecikmeli/{k}/silinmis/{q}"] = panel(q, (gec or {}).get(k, 0), yasam[1] * (k == "C"), gec_beceri, k, 1)
            I[f"aktarim/{k}"] = dict(guncelleme=0, atil_kopya_sure_sn=1.) if k == "A" else dict(guncelleme=32, sure_sn=1., ilk_kl=.1, son_kl=.05); I[f"kalici/{k}"] = dict(guncelleme=16, baslangic="x", sure_sn=1., gecis=131072)
        for k in D.OLCUM_SETLERI: I[f"tekrar/{k}"] = panel(0, 0, 0, {}, "A", 5)
        f = dict(kl=.05, en_olasi_eylem_uyusmasi=.9); r = np.random.default_rng(0); n = 2048; L = jax.nn.log_softmax(jnp.asarray(r.normal(0, 2, (n, 17)).astype(np.float32))); K = jax.nn.log_softmax(L * .8); a = jnp.asarray(r.integers(17, size=n).astype(np.int32)); z = np.clip(r.normal(size=n), -2, 2).astype(np.float32) * (not sifir)
        e = np.concatenate([D.karistir(512, i) + 512 * i for i in range(4)]); zD = z if ayni else z[e]; d = lambda L, z: X.duzelt(L, a, jnp.asarray(z), jnp.float32(.5)); t = dict(a=a, z=z, z_D=zD, L_kapali=K, B=d(L, 0 * z), C=d(L, z), D=d(L, zD), E=d(K, z))
        kol = {k: dict(hedefe_kl={h: .05 if k == "A" else .02 for h in "BCDE"}, secilen_olasilik=dict(pozitif=.5, negatif=.5), degisim=dict(pozitif=.01, negatif=-.01), kendi_z_degisim=dict(pozitif=.01, negatif=-.01), B_ye_gore=dict(pozitif=.01, negatif=-.01), kendi_z_B_ye_gore=dict(pozitif=.01, negatif=-.01), yon_uyumu=.7, B_ye_gore_yon_uyumu=.7) for k in D.KOLLAR}
        I.update(mekanizma=dict(n=n, kol=kol, C_hedefe_yaklasti=izledi, C_B_den_yakin=izledi, C_yonu_izledi=izledi),
                 sinama=dict(maske_ile_fiziksel_silme_farki=0., silinmisken_icerik_degisince_fark=0., bos_bellekte_okuma_agirligi=0., geri_alininca_A_farki={k: 0. for k in "BCDE"}, geri_alininca_agirlik_A_ile_ayni=True, temiz_surec_farki={k: 0. for k in D.KOLLAR}),
                 gecikmeli_kontrol={k: 0. for k in D.KOLLAR}, dunyalar=dict(cakisma=0, ozet=dict(ana=dict(n=512)), kimlikler=dict(ana=[f"a{i}" for i in range(512)], gecikmeli=[f"g{i}" for i in range(256)], kalici_egitim=[])),
                 davranis=dict(gozlem=2048, uyanik_gozlem=1700, kol={k: dict(tam_ogretmene=f, uyanik_tam_ogretmene=f, deger_sapmasi=0., risk_sapmasi=0., deger_sapmasi_ogretmenden=0., risk_sapmasi_ogretmenden=0.) for k in D.KOLLAR}, kollar_arasi={f"{x}−{y}": dict(f, kl=5e-5 if yakin and (x, y) == ("C", "B") else .05) for x, y in D.KIYAS + D.KESIF}))
        s = dict(adim=8192, gecerli_pencere=7744, uyku_dislanan=1400, aday=6344, ornek=512, rms=0. if sifir else .8, sinyal_yok=sifir, av_ort=.01, av_en_buyuk=5., aday_isaret=dict(n=6344, pozitif=3000, negatif=3344, sifir=0), ornek_isaret=D.isaret_say(z[:512]), aday_kirpilan=100, ornek_kirpilan=9, aday_eylem=[1] * 17, ornek_eylem=[30] * 17, dunya=64, tehlike=60, olum=7, kazanc=80, sabit_nokta=0, lp_fark=1e-6)
        tek = dict(odul=17.5, ders3_odul=17.5); pr = dict(ders3_ppo_ile_fark=dict(en_buyuk=0.), risk_eylem_oncesi_fark=0., avantaj_bagimsiz_hesap_farki=0.)
        return json.loads(json.dumps(dict(deney="yapay", deneme=1, ortam=dict(aygit="yapay", jax="0", craftax="0"), prova=pr, tekrar=dict(eski=tek, yeni=tek), isler=I, sure={}, vram="0", oturum_sayisi=1, kaynak_dosyalari={},
                    ortak=dict(sinyal=[dict(s, no=28 + i) for i in range(4)], hedef=D.hedef_ozeti(t), ornek=2048, sure_sn=1., say=dict(gecis=262144, yazma=1)))))

    def k(self, **q):
        C, dos = D.rapor_uret(self.v(**q), self.yapi); self.assertIn(C["karar"]["hukum"], dos["Ders4C.md"].decode()); json.loads(dos["Ders4C.json"]); return C["karar"], dos["Ders4C.md"].decode()

    def test_olumlu_belirsiz_olumsuz(self):
        k, m = self.k(gec=dict(C=1.)); self.assertEqual((k["hukum"], k["zarar_uyarisi"]), ("OLUMLU PİLOT", False)); self.assertIn("otomatik geçiş sağlamaz", k["terfi"]); self.assertIn("bağımsız eğitim akışlarında tekrarla", k["ders4d"]); self.assertIn("eğitim rastlantısını", m)
        k, _ = self.k(); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("önerilmez", k["terfi"]); self.assertTrue(any("eşdeğerliği göstermez" in y for y in k["yorum"])); self.assertIn("kredi atamasının", k["ders4d"])
        k, _ = self.k(gec=dict(C=-1.)); self.assertEqual(k["hukum"], "OLUMSUZ İŞARET"); self.assertTrue(any("C−A, C−B, C−D" in y for y in k["yorum"]))
        k, _ = self.k(gec=dict(C=1., D=2.)); self.assertEqual((k["hukum"], k["isaret_gecikmeli"]["C−D"]), ("OLUMSUZ İŞARET", "−"))
        k, _ = self.k(gec=dict(C=1., D=1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("doğru eşleşmesinin önemi gösterilmedi" in y for y in k["yorum"]))

    def test_birincil_olan_gecikmeli_panel(self):
        k, _ = self.k(gec={}, ana=dict(C=1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertEqual(set(k["isaret_ana"].values()), {"+"})
        k, _ = self.k(gec=dict(C=1.), ana=dict(C=-1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("aynı yönü desteklemedi" in y for y in k["yorum"]))

    def test_ayrismayan_mudahale_olumlu_olamaz(self):
        for q, yazi in ((dict(ayni=True), "tamamen aynı"), (dict(sifir=True), "sinyali sıfır")):
            k, m = self.k(gec=dict(C=1.), **q); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(k["mudahale_ayrismadi"]); self.assertIn("MÜDAHALE AYRIŞMADI", m); self.assertIn(yazi, m)

    def test_kesifsel_E_ve_mekanizma_yorumu(self):
        k, m = self.k(gec=dict(C=1., E=1.)); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(any("bellekli dağılıma özgü" in y for y in k["yorum"])); self.assertFalse(any("C−E belirgin" in y for y in self.k(gec=dict(C=1.))[0]["yorum"]))
        k, _ = self.k(gec=dict(E=2.)); self.assertNotEqual(k["hukum"], "OLUMLU PİLOT")
        k, _ = self.k(izledi=False); self.assertIn("neden izlemediğini", k["ders4d"]); k, _ = self.k(); self.assertTrue(any("tek başına başarı değildir" in y for y in k["yorum"]))

    def test_neredeyse_ayni_politikalar_acikca_uyarilir(self):
        k, m = self.k(gec=dict(C=1.), yakin=True); self.assertEqual((k["hukum"], k["politikasi_neredeyse_ayni"]), ("OLUMLU PİLOT", ["C−B"])); self.assertIn("tek başına düzeltmeye bağlanamaz", m); self.assertEqual(self.k()[0]["politikasi_neredeyse_ayni"], [])

    def test_zarar_uyarisi_olumlu_hukumu_gizlemez(self):
        k, m = self.k(gec=dict(C=1.), beceri={(q, 18): 1. for q in D.KOLLAR}, gec_beceri={**{(q, 18): 1. for q in D.KOLLAR}, ("C", 18): .875}); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(k["zarar_uyarisi"]); self.assertEqual(k["dusen_beceri"], dict(ana=[], gecikmeli=["demir toplama"]))
        self.assertIn("önerilmez", k["terfi"]); self.assertIn("ZARAR UYARISI", m); self.assertIn("hangi bağlantılara", k["ders4d"])
        for y in ((-3, 5), (5, -3)): self.assertTrue(self.k(gec=dict(C=1.), yasam=y)[0]["zarar_uyarisi"])

    def test_yuvarlama_esigi(self):
        a = lambda alt: dict(ortalama=.2, ar95=[.1, .3], ar9833=[alt, .4]); ad = ("C−F", "C−A", "C−B", "C−D", "C−E", "E−B")
        def C(alt, g=.1): return dict(gecikmeli={k: dict(odul=a(alt), uzunluk=dict(ortalama=1.)) for k in ad}, ana={k: dict(odul=dict(a(.1), ortalama=g), uzunluk=dict(ortalama=1.)) for k in ad},
            teknik=dict(x=True), beceri=dict(ana=[], gecikmeli=[]), mekanizma=dict(C_hedefe_yaklasti=True, C_yonu_izledi=True), bellek_yarari=dict(A=dict(odul=a(.1))), ortak=dict(hedef=dict(z_hepsi_sifir=False, CD_ayni=False)), davranis=dict(kollar_arasi={"C−B": dict(kl=.1), "C−D": dict(kl=.1)}))
        h = lambda *q: D.karar_ver(C(*q))["hukum"]
        self.assertEqual(h(1e-9), "OLUMLU PİLOT"); self.assertEqual(h(0.), "BELİRSİZ"); self.assertEqual(h(-1e-9), "BELİRSİZ"); self.assertEqual(h(.1, 1e-9), "OLUMLU PİLOT"); self.assertEqual(h(.1, 0.), "BELİRSİZ")
        q = C(.1); q["teknik"]["x"] = False; self.assertEqual(D.karar_ver(q)["hukum"], "GEÇERSİZ")
        q = C(.1); q["gecikmeli"]["C−B"]["odul"]["ar9833"][0] = float("nan")
        with self.assertRaises(D.BozukKayit): D.karar_ver(q)
        b = lambda x, y, n: D.dusen_beceriler([dict(beceri="b", n=n, x_sayi=x, y_sayi=y)]); self.assertEqual(b(76, 80, 100), []); self.assertEqual(b(75, 80, 100), ["b"]); self.assertEqual(b(70, 79, 100), []); self.assertEqual(b(231, 244, 256), ["b"]); self.assertEqual(b(232, 244, 256), [])

    def test_aralik_yuvarlanmaz_ve_tam_sayidir(self):
        r = D.aralik(np.r_[np.ones(64), -np.ones(64)], 20000); self.assertEqual(r["ortalama"], 0); self.assertAlmostEqual(r["ar95"][1], 1.96 / 128 ** .5, delta=.02); self.assertAlmostEqual(r["ar9833"][1], 2.394 / 128 ** .5, delta=.02)
        self.assertEqual(D.aralik([2.] * 9, 500)["ar95"], [2., 2.]); f = np.array([.1, .2, -.3] * 20); self.assertEqual(D.aralik(f, 500, 1000)["ortalama"], 0.)
        for kotu in ([], [np.nan], [np.inf], [.5]):
            with self.assertRaises(D.BozukKayit): D.aralik(kotu, 10)
        x = np.random.default_rng(0).normal(size=(3, 256)).round(1); s = [D.aralik(x[i] - x[2], 500, 1000) for i in (0, 1)]; t = D.aralik((x[0] - x[2]) - (x[1] - x[2]), 500, 1000); self.assertAlmostEqual(s[0]["ortalama"] - s[1]["ortalama"], t["ortalama"])

    def test_eksik_fazla_yinelenen_veya_hatali_panelde_hukum_yok(self):
        asil = self.v(gec=dict(C=1.))
        def dene(f):
            v = json.loads(json.dumps(asil)); f(v["isler"])
            with self.assertRaises(D.BozukKayit): D.rapor_uret(v, self.yapi)
        dene(lambda I: I.pop("gecikmeli/E/silinmis/3")); dene(lambda I: I.update({"gecikmeli/E/silinmis/4": I["gecikmeli/E/silinmis/3"]})); dene(lambda I: I.update({"gecikmeli/C/silinmis/1": I["gecikmeli/C/silinmis/0"]}))
        dene(lambda I: I.update({"ana/C/silinmis/0": I["ana/C/silinmis/1"], "ana/C/silinmis/1": I["ana/C/silinmis/0"]})); dene(lambda I: I["ana/C/silinmis/0"]["odul"].pop()); dene(lambda I: I["ana/B/silinmis/2"]["odul"].__setitem__(5, float("nan")))
        dene(lambda I: I["ana/A/bellekli/7"].pop("uzunluk")); dene(lambda I: I["ana/C/silinmis/1"]["basarim"].__setitem__(0, 21)); dene(lambda I: I["ana/D/silinmis/1"]["uykuya_giris"].__setitem__(0, 3)); dene(lambda I: I["ana/D/silinmis/1"]["olum"].__setitem__(0, 0))
        for f in (lambda I: I["aktarim/C"].update(guncelleme=31), lambda I: I["dunyalar"]["kimlikler"]["gecikmeli"].__setitem__(0, "a0")):
            v = json.loads(json.dumps(asil)); f(v["isler"]); self.assertEqual(D.rapor_uret(v, self.yapi)[0]["karar"]["hukum"], "GEÇERSİZ")


import unittest.mock
if __name__ == "__main__":
    unittest.main(verbosity=2)
