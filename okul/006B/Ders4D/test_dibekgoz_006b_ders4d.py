"""Dibekgoz 006B · Ders 4D otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4d.py ogrenci.npz [ders_0003.npz ders4c_kodu.py]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya (3. dersin özel tam kaydı ve T4'te çalışan 4C 1.0 kodu) verilirse çekirdek onlarla karşılaştırılır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4d", KOK / "Dibekgoz_006B_Ders4D_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
TAM, DERS4C = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=2)
PLAN = dict(D.PLAN, ORTAK=3, SON=2, ORNEK=8, DAL_UFUK=3, DAL_GRUP=4, MB=8, KALICI=1, PARTI=1, GEC_PARTI=1, PANEL_ADIM=4, PANEL_DUNYA=2, BOOT=500)
D.ESKI_PANEL, D.ESKI_EGITIM = {904101: 1, 9043011: 1}, (9043014,)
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
TEMIZ_SUREC, GERCEK_DAL, OZET0, D_SINIR = D.temiz_surecte_sina, D.dallari_uret, D.agac_ozeti(S0), int(M.P.max_timesteps)


def SINYALLI(M_, X_, p, B, an, L, a, kim, *q, **k):
    """Küçük testte üç adımda ödül oluşmaz. Dal getirisine yalnız örnek ve eyleme bağlı yapay bir sinyal eklenir; akışın geri kalanı gerçektir."""
    ad, d = GERCEK_DAL(M_, X_, p, B, an, L, a, kim, *q, **k); s = np.sin(ad * 1.7 + np.asarray(kim)[:, None] * .9)[:, :, None].astype(np.float32); return ad, dict(d, G=d["G"] + s, GV=d["GV"] + s)


D.dallari_uret = SINYALLI
hizli = lambda A_, p, o, g, b, k: {q: 0. for q in p}


class Kop(Exception): pass


class Ortam(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.kok = Path(self._t.name) / "006B"; self.kok.mkdir()
        for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(HAM)
        for ad in ("onceki.npz", "ders_0001.npz", "ders_0002.npz", "ders_0001.json"): (self.kok / ad).write_bytes(ad.encode())
        for d in ("Ders4A", "Ders4B", "Ders4C"): (self.kok / d / "eski").mkdir(parents=True); (self.kok / d / "eski" / "TAMAM.json").write_bytes(d.encode())
        self.ana = self.anlik(); self._iz = M.blok_iz; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt, ders arşivi, 4A, 4B veya 4C klasörü değişti!")
        M.blok_iz = self._iz; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {str(p.relative_to(self.kok)): p.read_bytes() for p in self.kok.rglob("*") if p.is_file() and "Ders4D" not in p.parts}
    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            if ad == kes: raise Kop(ad)
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("plan", PLAN), bek or BEK, **k)
    @property
    def yol(self): return self.kok / "Ders4D" / D.kimlik_kur(A, PLAN, BEK)[0]
    def durum(self): return json.loads((self.yol / "durum.json").read_text("utf-8"))["veri"]

    def temizle(self, x):
        """Süreler ve zaman damgalı arşiv özetleri dışındaki bilimsel içerik."""
        if isinstance(x, dict): return {k: self.temizle(v) for k, v in x.items() if not k.endswith("sure_sn") and k != "dal_sn" and k not in ("dosya_sha256", "son_sha256")}
        return [self.temizle(v) for v in x] if isinstance(x, list) else x

    def es(self, a, b):
        a, b = self.temizle(a), self.temizle(b)
        if TOL: a, b = [{k: v for k, v in q.items() if k.split("/")[0] in ("tekrar", "dunyalar")} for q in (a, b)]
        self.assertEqual(a, b)


class Defter(unittest.TestCase):
    def test_tek_hucre(self):
        n = json.loads((KOK / "Dibekgoz_006B_Ders4D_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4D_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertEqual(n["metadata"]["colab"]["gpuType"], "T4")
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo", "drive.google.com", "permissions"): self.assertNotIn(yasak, k[0])

    def test_kayitli_ayarlar_talimattaki_gibi(self):
        p = D.PLAN
        self.assertEqual({k: p[k] for k in p if k not in ("PANEL_ADIM", "PANEL_DUNYA", "BENZER", "KOMSU", "DAL_GRUP")}, dict(ORTAK=32, SON=4, ORNEK=512, ADAY=3, DAL_TEKRAR=2, DAL_UFUK=16, BETA=.5, KIRP_Z=2., RMS_ALT=1e-8, YOL=16, MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5, TEKRAR=3, KALICI=16, PARTI=8, GEC_PARTI=4, BOOT=20000))
        self.assertEqual(D.KIYAS, (("E", "A"), ("E", "C"), ("E", "D"), ("E", "F"))); self.assertEqual(D.KOLLAR, tuple("ABCDEFG")); self.assertEqual(D.GENIS, tuple("DEFG")); self.assertEqual((D.HEDEF_KOL["B"], D.HEDEF_KOL["C"]), (D.HEDEF_KOL["D"], D.HEDEF_KOL["E"])); self.assertEqual(p["SON"] * p["ORNEK"] * p["ADAY"] * p["DAL_TEKRAR"] * p["DAL_UFUK"], 196608)
        self.assertEqual((D.AYAR["N"], D.AYAR["T"], D.AYAR["GAMMA"], D.AYAR["YUVA"], D.AYAR["GIZLI"]), (64, 128, .99, 64, 128)); self.assertEqual(len(D.beklenen_olcumler(p)), 2 + 8 * 8 + 3 * 8 + 3 * 8 * 4)

    def test_anahtarlar_ayrik(self):
        eski = [904001, 904101, 904102, 904103, 904201, 904301, 904401, 904402, 904403, 904501, 904901, *range(9042011, 9042030), *range(9043011, 9043030), 905003, 77003, 31003, 6006, 601]
        v = list(D.ANAHTAR.values()) + list(D.OLCUM_SETLERI.values()) + eski; self.assertEqual(len(v), len(set(v))); self.assertNotIn(D.ANAHTAR["prova"] + 1, v)

    def test_kimlik_her_karari_kapsar(self):
        k = D.kimlik_kur(A, PLAN, BEK)[0]
        for ad in ("BETA", "DAL_UFUK", "TEKRAR", "YOL"): self.assertNotEqual(k, D.kimlik_kur(A, dict(PLAN, **{ad: 9}), BEK)[0])
        self.assertNotEqual(k, D.kimlik_kur(A, PLAN, dict(BEK, npz="x"))[0]); self.assertNotEqual(k, D.kimlik_kur(dict(A, LR=1e-3), PLAN, BEK)[0])
        for ad in ("KOD_OZETI", "KURAL", "ANAHTAR", "HIPOTEZLER", "KOL_ADI", "KIYAS", "KESIF", "LP_TOL", "YAKIN_KL", "UYUM_PAYI", "HEDEF_KOL", "GENIS"):
            asil = getattr(D, ad)
            try: setattr(D, ad, "x" if isinstance(asil, str) else asil * 2 if isinstance(asil, float) else dict(asil, yeni=1) if isinstance(asil, dict) else asil[:-1]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, BEK)[0], ad)
            finally: setattr(D, ad, asil)


class Cekirdek(unittest.TestCase):
    @unittest.skipUnless(TAM, "3. dersin tam kaydı ve 4C kodu verilmedi")
    def test_gercek_4C_cekirdegi_ve_tam_kayitla_ayni(self):
        """Gerçek tam kayıt (ağırlık, Adam, 64 yuva, dünya) ve T4'te çalışan 4C 1.0 kodu: politika, değer, risk, sayaçlar ve bir PPO güncellemesi."""
        E = modul("d4c_t4", DERS4C); self.assertEqual(E.KOD_SURUMU, "006B-Ders4C-1.0"); self.assertEqual(E.AYAR, D.AYAR); self.assertEqual(E.KAYNAK, D.KAYNAK)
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
            else: self.assertEqual(set(iz), {"obs", "gecici", "a", *D.SECIM_ALANLARI}); izler = iz
            if m is D:
                for q in izler: np.testing.assert_allclose(np.asarray(iz[q]).astype(float), np.asarray(izler[q]).astype(float), atol=TOL, err_msg=q)        # gözlem, eylem, olay ve risk akışı
            r, bas = e.olc(S["par"], S["bellek"], jnp.ones(3, jnp.float32), jax.random.PRNGKey(5)); W.append({k: np.asarray(v) for k, v in r.items()})
        for x, y in zip(*L): np.testing.assert_allclose(x, y, atol=TOL)
        g = D.genislet(M, S["par"]); self.assertEqual(D.mimari_adi(g), "genis-99954")                      # gerçek öğrenci + sıfır ek yol: aynı politika, değer ve risk
        for x, y in zip(L[1], e.ag(g, S["bellek"], jnp.ones(3, jnp.float32), S["obs"], S["gecici"])): np.testing.assert_allclose(x, np.asarray(y), atol=TOL)
        for q in C[1:]:
            tam, en = D.agac_farki(D.numpyye(M, C[0]), D.numpyye(M, q)); self.assertTrue(tam); self.assertLessEqual(en, TOL)
        self.assertEqual(set(O[0]), set(O[1]))
        for k in O[0]: np.testing.assert_allclose(O[0][k], O[1][k], atol=TOL * 100, err_msg=k)
        for k in W[0]: np.testing.assert_allclose(W[0][k].astype(float), W[1][k].astype(float), atol=TOL * 100, err_msg=k)       # yeni uyku sayaçları ölçümü değiştirmez
        print(f"\n  4C çekirdeği ve gerçek tam kayıt: tam sayılar aynı, en büyük fark {en:.1e}; ek alan açık/kapalı aynı; 4C ölçüm alanlarının {len(W[0])}'i aynı")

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


class Dal(unittest.TestCase):
    """Aynı ana dönüş ve karşılaştırmalı dallar."""
    @classmethod
    def setUpClass(c):
        c.S2, _, c.R = M.blok_iz(S0); c.sec = np.array([0, 5, 14, 19, 30, 11]); c.a = c.R["a"].reshape(-1)[jnp.asarray(c.sec)]
        c.an, c.r = D.ana_don(M, X, S0, c.S2, c.R, c.sec); c.L = X.cikar(S0["par"], S0["bellek"], X.acik, c.an["obs"], c.an["gecici"])["lp"]
        c.aday, c.d = D.dallari_uret(M, X, S0["par"], S0["bellek"], c.an, c.L, c.a, c.sec, 7)

    def oynat(self, M2, an, aday, kk): return jax.device_get(D.dal_kur(M2).dallan(S0["par"], S0["bellek"], an, jnp.asarray(np.asarray(aday, np.int32)), kk))

    def test_gercek_an_bire_bir_yeniden_kurulur(self):
        self.assertEqual((self.r["olay_ayrilan"], self.r["blok_sonu_tam_sayilar_ayni"], self.r["tek_dunya_tam_sayilar_ayni"]), (0, True, True)); self.assertLessEqual(self.r["eylem_ayrilan"], D.EYLEM_SAPMA)
        if not GPU: self.assertEqual((self.r["eylem_ayrilan"], self.r["blok_sonu_fark"], self.r["tek_dunya_fark"], self.r["akis_farki"]), (0, 0., 0., 0.))
        t = self.sec // A["N"]; np.testing.assert_allclose(np.asarray(self.an["dunya"].timestep), np.asarray(S0["dunya"].timestep)[self.sec % A["N"]] + t); self.assertEqual(D.agac_ozeti(S0), OZET0)       # eylem ÖNCESİ zaman; kaynak durum değişmedi

    def test_olumde_gercek_son_ile_yeni_dogum_ayrilir(self):
        d = S0["dunya"]; f = lambda x, v: jnp.full(x.shape, v, x.dtype); d = d.replace(player_health=f(d.player_health, 1), player_food=f(d.player_food, 0), player_drink=f(d.player_drink, 0), player_energy=f(d.player_energy, 0), player_recover=f(d.player_recover, -14.5))
        S = dict(S0, dunya=d, obs=M.jax.vmap(lambda q: M.env.get_obs(q))(d)); S2, _, R = M.blok_iz(S); ol = np.asarray(R["olum"]); self.assertTrue(ol.any()); t, n = [int(q[0]) for q in np.nonzero(ol)]; self.assertLess(t, A["T"] - 1)
        ts, ns = jnp.asarray(np.array([t, t + 1])), jnp.asarray(np.array([n, n])); kap, uc, _ = X.dal.geri_don(S, {k: R[k] for k in D.IZ_DONUS}, ts, ns); D.ana_don(M, X, S, S2, R, np.array([t * A["N"] + n, (t + 1) * A["N"] + n]))
        self.assertEqual(float(np.asarray(kap["sonra"]["obs"])[0, 1335]), 0.); self.assertGreater(float(np.asarray(kap["once"]["obs"])[1, 1335]), 0.); self.assertEqual(int(np.asarray(kap["once"]["dunya"].timestep)[1]), 0); self.assertFalse(np.asarray(kap["once"]["gecici"])[1].any())

    def test_sapma_yakalanir(self):
        for k, v in (("a", (self.R["a"] + 1) % 17), ("odul", self.R["odul"] + 1), ("bitti", ~self.R["bitti"]), ("obs", self.R["obs"] + .1)):
            with self.assertRaisesRegex(D.DersHatasi, "yeniden kurulamadı"): D.ana_don(M, X, S0, self.S2, dict(self.R, **{k: v}), self.sec)
        with self.assertRaises(D.DersHatasi): D.ana_don(M, X, dict(S0, anahtar=self.S2["anahtar"]), self.S2, self.R, self.sec)

    def test_grup_boyutu_ve_ornek_sirasi_sonucu_degistirmez(self):
        for g in (1, 2, 4, 64):
            ad, d = D.dallari_uret(M, X, S0["par"], S0["bellek"], self.an, self.L, self.a, self.sec, 7, grup=g); np.testing.assert_array_equal(ad, self.aday)
            for k in d: np.testing.assert_allclose(np.asarray(d[k], float), np.asarray(self.d[k], float), rtol=0, atol=max(TOL, 2e-6) if k == "GV" else TOL, err_msg=k)       # GV ağın değer çıktısını içerir: grup boyutu matris çarpımında yuvarlama farkı yapar. Eğitimde kullanılan G bire bir aynı olmalı.
        j = jnp.asarray(np.array([3, 0, 5])); ad, d = D.dallari_uret(M, X, S0["par"], S0["bellek"], jax.tree_util.tree_map(lambda x: x[j], self.an), self.L[j], self.a[j], self.sec[[3, 0, 5]], 7); np.testing.assert_array_equal(ad, self.aday[[3, 0, 5]]); np.testing.assert_allclose(d["G"], self.d["G"][[3, 0, 5]], atol=TOL); np.testing.assert_allclose(d["GV"], self.d["GV"][[3, 0, 5]], atol=max(TOL, 2e-6))
        self.assertFalse(np.array_equal(D.dallari_uret(M, X, S0["par"], S0["bellek"], self.an, self.L, self.a, self.sec, 8)[0], self.aday))

    def test_adaylar_farkli_ilki_gercek_ve_politikadan(self):
        self.assertTrue(all(len(set(x)) == 3 for x in self.aday)); np.testing.assert_array_equal(self.aday[:, 0], np.asarray(self.a))
        n = 4000; p = np.full(17, .02); p[[2, 5, 9]] = [.4, .2, .12]; L = jnp.asarray(np.tile(np.log(p / p.sum()), (n, 1)).astype(np.float32)); kk = X.dal.ornek_anahtari(3, 0, jnp.arange(n)); ad = np.asarray(X.dal.aday_cek(kk, L, jnp.full(n, 2, jnp.int32)))
        self.assertFalse((ad[:, 1:] == 2).any()); self.assertFalse((ad[:, 1] == ad[:, 2]).any()); say = np.bincount(ad[:, 1], minlength=17) / n; q = p.copy(); q[2] = 0; q /= q.sum(); self.assertLess(np.abs(say - q).max(), .035)

    def test_kaynak_degismez(self): self.assertEqual(D.agac_ozeti(S0), OZET0)

    def senaryo(self, bas=0):
        """Elle hesaplanabilir oyun: 1. adım ödülü 0,1 × eylem; sonra her adım 1. İlk eylem 2 ise 2. adımda −0,9 ile ölüm; 3 ise 2. adımda süre kesilir. Biten dalın sonrasında ödül sürer ama sayılmamalı."""
        M2 = type(M)(**vars(M)); M2.PLAN = dict(PLAN, DAL_UFUK=5); t0 = int(np.asarray(self.an["dunya"].timestep)[0])
        def oyna_k(k, d, o, a, n):
            o2, d2, e = M.oyna_k(k, d, o, a, n); s = d.timestep - t0; once = o[:, 0].astype(jnp.int32)       # senaryo için ilk eylem gözlemin ilk hücresinde taşınır
            ilk = jnp.where(s == 0, a, once); o2 = o2.at[:, 0].set(ilk.astype(jnp.float32)); ol, su = (s == 1) & (ilk == 2), (s == 1) & (ilk == 3)
            return o2, d2, dict(e, odul=jnp.where(s == 0, .1 * a.astype(jnp.float32), jnp.where(ol, -.9, 1.)), olum=ol, sure=su, bitti=ol | su)
        M2.oyna_k = oyna_k; M2.ag = lambda p, B, m, o, gc: (jnp.zeros((o.shape[0], 17), jnp.float32), jnp.full(o.shape[0], 10., jnp.float32), None, None); return M2

    def test_elle_ilk_adim_olum_sure_ve_sizinti(self):
        an = jax.tree_util.tree_map(lambda x: x[jnp.asarray(np.array([0]))], self.an); r = self.oynat(self.senaryo(), an, [[7, 2, 3]], X.dal.ornek_anahtari(1, 0, jnp.arange(1))); g = .99; f = lambda k: r[k][0, :, 0]
        np.testing.assert_allclose(f("G"), [.7 + sum(g ** k for k in range(1, 5)), .2 - .9 * g, .3 + g], rtol=1e-5); self.assertEqual(f("adim").tolist(), [5, 2, 2]); self.assertEqual(f("olum").tolist(), [False, True, False]); self.assertEqual(f("sure").tolist(), [False, False, True])
        np.testing.assert_allclose(f("GV"), [f("G")[0] + g ** 5 * 10, f("G")[1], f("G")[2] + g ** 2 * 10], rtol=1e-5)               # ölümde değer 0, süre kesilince son gerçek gözlemin değeri

    def test_kisa_ufuk_butun_dallarda_ayni(self):
        an = jax.tree_util.tree_map(lambda x: x[jnp.asarray(np.array([0, 1]))], self.an); d = an["dunya"]; an = dict(an, dunya=d.replace(timestep=jnp.asarray(np.array([D_SINIR - 2, 5], np.int32)))); r = self.oynat(M, an, [[7, 8, 9], [7, 8, 9]], X.dal.ornek_anahtari(1, 0, jnp.arange(2)))
        self.assertTrue((r["ufuk"][0] == 2).all()); self.assertTrue((r["adim"][0] <= 2).all()); self.assertTrue((r["ufuk"][1] == PLAN["DAL_UFUK"]).all())

    def test_uykuda_ve_etkisiz_eylemde_ayni_durum(self):
        i = jnp.asarray(np.array([0, 0])); an = jax.tree_util.tree_map(lambda x: x[i], self.an); d = an["dunya"]; an = dict(an, dunya=d.replace(is_sleeping=jnp.asarray(np.array([True, False])), player_energy=jnp.asarray(np.array([3, 9], d.player_energy.dtype))))
        r = self.oynat(M, an, [[1, 5, 11], [16, 13, 15]], X.dal.ornek_anahtari(1, 0, jnp.arange(2))); self.assertTrue(r["ayni_durum"].all()); self.assertTrue(r["ayni_obs"].all())        # uyurken eylem yok sayılır; malzemesizken üretim etkisizdir
        for k in range(2): self.assertTrue((r["G"][:, 0, k] == r["G"][:, 1, k]).all())

    def test_ortak_rastgele_sayilar_ve_ayri_tekrarlar(self):
        kk = X.dal.ornek_anahtari(1, 0, jnp.arange(1)); an = jax.tree_util.tree_map(lambda x: x[jnp.asarray(np.array([0]))], self.an); M2 = type(M)(**vars(M)); gor = []; asil = M.oyna_k
        def izle(k, d, o, a, n): gor.append(np.asarray(k.v if hasattr(k, "v") else jax.device_get(k)) if not GPU and hasattr(k, "v") else None); return asil(k, d, o, a, n)
        M2.oyna_k = izle; self.oynat(M2, an, [[1, 2, 3]], kk)
        if gor[0] is None: self.skipTest("anahtarlar yalnız taklitte doğrudan okunur")
        for k in gor: k = k.reshape(1, 3, 2, 2); self.assertTrue((k[:, 0] == k[:, 1]).all() and (k[:, 0] == k[:, 2]).all()); self.assertFalse((k[:, :, 0] == k[:, :, 1]).all())
        self.assertEqual(len({k.tobytes() for k in gor}), len(gor))


class Karsilastirma(unittest.TestCase):
    P = dict(D.PLAN)
    def test_delta_rms_kirpma_ve_esitlik(self):
        G = np.array([[[1, 3], [2, 2], [0, 1]], [[.1, .2], [.1, .2], [.1, .2]], [[5, 5], [5, 5], [2, 2]]], float); z, dl, s = D.karsilastir(G, self.P); m = G.mean(2); e = m - m.mean(1, keepdims=True)
        np.testing.assert_allclose(dl, e, atol=1e-12); self.assertAlmostEqual(s, np.sqrt((e ** 2).mean())); np.testing.assert_allclose(z, np.clip(e / s, -2, 2), rtol=1e-6); self.assertEqual(z[1].tolist(), [0, 0, 0]); self.assertEqual(z[2, 0], z[2, 1])
        z, _, s = D.karsilastir(np.full((4, 3, 2), .3), self.P); self.assertFalse(z.any()); self.assertLessEqual(s, 1e-8)
        G = np.zeros((200, 3, 2)); G[0, 1] = 1e5; z, _, _ = D.karsilastir(G, self.P); self.assertEqual(z[0].tolist()[1], 2.); self.assertFalse(z[1:].any())

    def test_dondurme(self):
        z = np.random.default_rng(0).normal(size=(500, 3)).astype(np.float32); y = D.dondur(z, 3); np.testing.assert_array_equal(np.sort(y, 1), np.sort(z, 1)); self.assertFalse((y == z).any()); np.testing.assert_array_equal(y, D.dondur(z, 3)); self.assertFalse(np.array_equal(y, D.dondur(z, 4)))
        self.assertGreater((y == np.roll(z, -1, 1)).all(1).mean(), .4); self.assertGreater((y == np.roll(z, 1, 1)).all(1).mean(), .4); e = np.full((5, 3), .5, np.float32); np.testing.assert_array_equal(D.dondur(e, 1), e)        # eşit değerler eşit kalır, hata değildir

    def test_hedef_elle_ve_diger_eylemler(self):
        L = jax.nn.log_softmax(jnp.asarray(np.random.default_rng(1).normal(0, 2, (6, 17)).astype(np.float32))); ad = np.array([[0, 5, 9]] * 6); z = np.tile(np.float32([2, -1, 0]), (6, 1)); q = D.z17_kur(ad, z); self.assertEqual(int((q != 0).sum()), 12)
        h = np.asarray(X.duzelt17(L, jnp.asarray(q), jnp.float32(.5)), float); f = h - np.asarray(L, float); np.testing.assert_allclose(f[:, 0] - f[:, 9], 1., atol=1e-5); np.testing.assert_allclose(f[:, 5] - f[:, 9], -.5, atol=1e-5); np.testing.assert_allclose(f[:, 1:5], np.repeat(f[:, 9:10], 4, 1), atol=1e-5); np.testing.assert_allclose(np.exp(h).sum(1), 1, atol=1e-6)
        np.testing.assert_allclose(np.asarray(X.duzelt17(L, jnp.asarray(q), jnp.float32(0.))), np.asarray(L), atol=1e-6)

    def test_en_iyi_bag_ve_capraz_dogrulama(self):
        G = np.array([[[1, 0], [3, 1], [2, 5]], [[1, 2], [4, 6], [4, 3]], [[0, 0], [0, 0], [0, 0]]], float); self.assertEqual(D.en_iyi(G[:, :, 0]).tolist(), [[False, True, False], [False, True, True], [True, True, True]])
        np.testing.assert_allclose(D.capraz(G), [((1 - 0) + (2 - 1)) / 2, ((4.5 - 2) + (4 - 1)) / 2, 0])
        r = np.random.default_rng(2); c = D.capraz(r.normal(size=(20000, 3, 2))); self.assertLess(abs(c.mean()), .03)            # bilgi yoksa çapraz kazanç sıfır; aynı çekilişin maksimumu ise yanıltıcı biçimde pozitif
        g = r.normal(size=(20000, 3, 1)) + .5 * r.normal(size=(20000, 3, 2)); self.assertGreater(D.capraz(g).mean(), .5)

    def test_bilgi_ozeti(self):
        r = np.random.default_rng(0); n = 300; G = np.round(r.normal(size=(n, 3, 1)) + r.normal(size=(n, 3, 2)), 1); G[:60] = 0; z, dl, _ = D.karsilastir(G, self.P); sifir = {k: np.zeros((n, 3, 2)) for k in ("hasar", "can", "besin", "su", "enerji", "basarim", "olum", "yeme", "icme")}; sifir["su"][:20, 1] = 1
        H = dict(sifir, G=G, GV=G + .01, adim=np.full((n, 3, 2), 16), ufuk=np.full((n, 3, 2), 16), delta=dl, z_gae=r.normal(size=n), ayni_obs=np.zeros((n, 3, 2), bool), ayni_durum=np.zeros((n, 3, 2), bool)); b = D.bilgi_degeri(H, self.P)
        json.dumps(b, allow_nan=False); self.assertAlmostEqual(b["uc_aday_esit"], 60 / n, delta=.01); self.assertAlmostEqual(b["odul_esit_ama_ihtiyac_can_farkli"], 20 / n, delta=1e-9); self.assertGreater(b["capraz_ar95"][0], 0); self.assertGreater(b["secilen_tekrarda_iyimser_kazanc"], b["capraz_kazanc"]); self.assertEqual(sum(b["gae_kar_isaret"].values()), n); self.assertAlmostEqual(b["tek_en_iyi_uyusma"] + b["tek_en_iyi_ters"], 1)


class Mimari(unittest.TestCase):
    def setUp(self): self.g = D.genislet(M, S0["par"]); self.o, self.c = S0["obs"], S0["gecici"]

    def test_parametre_sayisi_ve_baslangic_esitligi(self):
        self.assertEqual((D.mimari_adi(S0["par"]), D.mimari_adi(self.g)), ("mevcut-97618", "genis-99954")); u = np.asarray(self.g["yol_u"], float); np.testing.assert_allclose(u.T @ u, np.eye(16), atol=1e-5); self.assertFalse(np.asarray(self.g["yol_b"]).any() or np.asarray(self.g["yol_v"]).any())
        for m in (X.acik, X.kapali, X.yol_kapali):
            for k in ("lp", "deger", "risk"): np.testing.assert_array_equal(np.asarray(X.cikar(self.g, S0["bellek"], m, self.o, self.c)[k]), np.asarray(X.cikar(S0["par"], S0["bellek"], m[:3], self.o, self.c)[k]))
        np.testing.assert_array_equal(np.asarray(D.genislet(M, S0["par"])["yol_u"]), np.asarray(self.g["yol_u"]))

    def test_yol_tanh_sonrasi_temsilden_ve_kapatilabilir(self):
        p = dict(self.g, yol_v=self.g["yol_v"] + .3, yol_b=self.g["yol_b"] + .1); B = D.bos_bellek(M); x = np.asarray(X.temsil(p, B, X.kapali, self.o, self.c), float); l0 = x @ np.asarray(p["eylem_w"], float) + np.asarray(p["eylem_b"], float); l = l0 + np.tanh(x @ np.asarray(p["yol_u"], float) + .1) @ np.asarray(p["yol_v"], float)
        lp = l - np.log(np.exp(l).sum(1, keepdims=True)); np.testing.assert_allclose(np.asarray(X.cikar(p, B, X.kapali, self.o, self.c)["lp"]), lp, atol=1e-4); np.testing.assert_allclose(np.asarray(X.cikar(p, B, X.yol_kapali, self.o, self.c)["lp"]), np.asarray(X.cikar(D.daralt(p), B, X.kapali, self.o, self.c)["lp"]), atol=1e-6)
        for k in ("deger", "risk"): np.testing.assert_array_equal(np.asarray(X.cikar(p, B, X.kapali, self.o, self.c)[k]), np.asarray(X.cikar(D.daralt(p), B, X.kapali, self.o, self.c)[k]))

    def test_ppo_icinde_yol_ogrenir_eski_adam_korunur(self):
        ad = D.adam_genislet(M, S0["adam"], self.g)
        for k in ("m", "v"):
            for q in S0["par"]: np.testing.assert_array_equal(np.asarray(ad[k][q]), np.asarray(S0["adam"][k][q]))
            for q in D.YOL_PAR: self.assertFalse(np.asarray(ad[k][q]).any())
        self.assertEqual((int(ad["t"]), int(ad["t_yol"])), (int(S0["adam"]["t"]), 0)); n = A["MINI"] * A["GECIS"]; S = dict(S0, par=self.g, adam=ad); a, _, iz = M.blok_iz(S); b, _, iz0 = M.blok_iz(S0)
        self.assertEqual((int(a["adam"]["t"]), int(a["adam"]["t_yol"])), (int(S0["adam"]["t"]) + n, n)); self.assertGreater(np.abs(np.asarray(a["par"]["yol_v"])).max(), 0); np.testing.assert_array_equal(np.asarray(iz["a"]), np.asarray(iz0["a"]))      # başlangıçta aynı akış
        S = dict(S, par=dict(self.g, yol_v=self.g["yol_v"].at[:, 3].set(5.))); self.assertFalse(np.array_equal(np.asarray(M.blok_iz(S)[2]["lp"]), np.asarray(iz0["lp"])))                          # yol gerçek oyunda ve PPO kaybında kullanılır

    def test_adam_sayaci_elle(self):
        """Yeni parametrenin ilk adımı ±LR; eski sayaç uygulansaydı yaklaşık 3,2 kat büyük olurdu."""
        g = jax.tree_util.tree_map(lambda x: jnp.ones_like(x) * 1e-3, self.g); ad = D.adam_genislet(M, dict(S0["adam"], t=jnp.asarray(279952, jnp.int32)), self.g); p, y, _ = M.adam(self.g, ad, g); d = np.asarray(p["yol_v"]) - np.asarray(self.g["yol_v"]); k = 1e-3 * min(1, .5 / (1e-3 * np.sqrt(99954)))
        np.testing.assert_allclose(d, -A["LR"] * k / (k + 1e-5), rtol=1e-3); q, w, _ = M.adam(S0["par"], S0["adam"], jax.tree_util.tree_map(lambda x: x * 0, S0["par"])); q2, w2, _ = M.adam(self.g, D.adam_genislet(M, S0["adam"], self.g), jax.tree_util.tree_map(lambda x: x * 0, self.g))
        for k in q: np.testing.assert_array_equal(np.asarray(q[k]), np.asarray(q2[k]))

    def test_paket_mimariyi_tasir(self):
        h = D.temiz_paket(self.g, TOHUM, {}); par, m, _ = D.temiz_ac(h); self.assertEqual(m["mimari"], "genis-99954"); self.assertTrue(D.sablona_uyar(M, par)); self.assertTrue(D.sablona_uyar(M, D.daralt(par))); self.assertFalse(D.sablona_uyar(M, {k: v for k, v in par.items() if k != "yol_b"})); self.assertFalse(D.sablona_uyar(M, dict(par, yol_u=par["yol_u"][:, :8])))


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4D").exists())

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
            if ad == "ana/A/silinmis/0": (self.kok / "Ders4C" / "eski" / "TAMAM.json").write_bytes(b"baska")
        with self.assertRaisesRegex(D.Cakisma, "4A/4B/4C"): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_dunya_cakismasi_durdurur(self):
        with unittest.mock.patch.dict(D.ANAHTAR, gecikmeli_2=D.ANAHTAR["ana"]):
            with self.assertRaisesRegex(D.DersHatasi, "çakışması"): D.dunyalari_denetle(M, S0, PLAN)
        g = D.dunyalari_denetle(M, S0, PLAN); self.assertEqual({k: len(v) for k, v in g["kimlikler"].items()}, {k: 4 for k in ("ana", "gecikmeli_1", "gecikmeli_2", "gecikmeli_3", "kalici_1", "kalici_2", "kalici_3")}); self.assertEqual((g["ozet"]["eski_panel_904101"]["n"], g["ozet"]["eski_panel_9043011"]["n"], g["ozet"]["eski_egitim_9043014"]["n"]), (4, 4, 4))


class Akis(Ortam):
    NOKTALAR = ("ortak_ara", "dal/2", "ortak_son", "yardimci/E/2", "temiz/F", "mekanizma", "silme", "ana/F/silinmis/0", "ana/E/yolkapali/0", "ana/C/bellekli/0", "kalici/1/D", "gecikmeli/1/G/silinmis/0", "kalici/2/E", "gecikmeli/2/E/yolkapali/0", "gecikmeli/3/B/silinmis/0", "rapor", "son_arsiv", "rapor/Ders4D.json", "tamam")

    def test_kesintiler_ile_kesintisiz_kosu_esit(self):
        C, c = self.yurut(); a = self.durum(); self.assertIn("✔ TAMAMLANDI", c); self.assertEqual(c.count("Ön kontrol GEÇTİ"), 1); self.assertIn("Kaynak tahmini", c)
        agir = {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")}; self.assertEqual(len(agir), 28)
        self.tearDown(); self.setUp(); cik = []
        for n in self.NOKTALAR:
            def kanca(ad, n=n):
                if ad == n: raise Kop(ad)
            k = io.StringIO()
            with contextlib.redirect_stdout(k), self.assertRaises(Kop, msg=n): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca)
            cik.append(k.getvalue()); self.assertFalse((self.yol / "TAMAM.json").exists())
        C2, _ = self.yurut(); b = self.durum(); self.assertEqual(b["oturum_sayisi"], len(self.NOKTALAR) + 1); self.assertIn("E · 2 yardımcı güncelleme geri yüklendi", cik[4]); self.assertFalse((self.yol / "yardimci_ara.bin").exists())
        self.es(a["isler"], b["isler"])
        if not GPU:
            self.assertEqual(b["deneme"], 1); self.assertEqual(self.temizle(a["ortak"]), self.temizle(b["ortak"]))
            for k in ("ana", "gecikmeli", "karar", "davranis", "beceri", "uyku", "teknik", "mekanizma", "etkilesim", "yol_etkisi", "yol_gecikmeli"): self.assertEqual(C[k], C2[k], k)
            self.assertEqual(agir, {p.name: D.temiz_ac(p.read_bytes())[1]["agirlik"] for p in self.yol.glob("kol_*temiz.npz")})
        self.assertEqual({r["adam_t_yol"] for k, r in a["isler"].items() if k.startswith("kalici/")}, {None, A["MINI"] * A["GECIS"]}); self.assertEqual({r["adam_t"] for k, r in a["isler"].items() if k.startswith("kalici/")}, {a["ortak"]["adam_t"] + A["MINI"] * A["GECIS"]})
        print(f"\n  {len(self.NOKTALAR)} kesinti ve sürdürme: {len(a['isler'])} işin bilimsel içeriği {'bire bir aynı' if TOL == 0 else 'karşılaştırıldı'}")

    def test_kol_sirasi_sonucu_degistirmez(self):
        self.yurut(); a = self.durum(); self.tearDown(); self.setUp()
        self.yurut(kol_sirasi=("G", "F", "E", "D", "C", "B", "A")); b = self.durum(); self.es(a["isler"], b["isler"])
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
        (self.yol / "Ders4D.md").unlink(); (self.yol / "Ders4D.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4D.md", "Ders4D.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"])
        (self.yol / "kol_E_temiz.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "kol_E_temiz.npz").read_bytes(), b"x")

    def test_son_arsivde_bozulma_tamamlandi_yazdirmaz(self):
        with self.assertRaises(Kop): self.yurut(kes="rapor")
        for ad in ("ortak.npz", "kol_E_tekrar2_temiz.npz", "kol_B_temiz.npz"):
            h = (self.yol / ad).read_bytes(); (self.yol / ad).write_bytes(h[:-7])
            with self.assertRaises(D.DersHatasi, msg=ad): self.yurut()
            self.assertEqual((self.yol / ad).read_bytes(), h[:-7]); self.assertFalse((self.yol / "TAMAM.json").exists()); self.assertFalse((self.yol / "Ders4D.md").exists()); (self.yol / ad).write_bytes(h)
        self.yurut(); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        gorulen = []; asil = D.Klasor.yaz
        def izle(k, ad, ham): gorulen.append((ad, bytes(ham))); return asil(k, ad, ham)
        D.Klasor.yaz = izle
        try: self.yurut()
        finally: D.Klasor.yaz = asil
        self.assertEqual(sorted(p.name for p in self.kok.iterdir() if p.is_dir()), ["Ders4A", "Ders4B", "Ders4C", "Ders4D"]); self.assertEqual([p.name for p in (self.kok / "Ders4D").iterdir()], [self.yol.name])
        t = []; oz = []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz); b = D.tampon_birlestir(M, t)
        iz = [np.asarray(b[q]).astype(np.float32)[i].tobytes()[:64] for q in ("gae", "kar", "ters", "duz") for i in range(4)] + [np.asarray(b["obs"])[i].tobytes()[-200:] for i in range(4)]; self.assertTrue(np.asarray(b["z"]).any())
        for ad, ham in gorulen:
            if ad.endswith((".npz", ".bin")) and ham != b"kapandi":
                with np.load(io.BytesIO(ham if ad.endswith(".npz") else ham[32:]), allow_pickle=False) as f:
                    self.assertTrue(all(k in ("tohum_npz", "meta") or k.startswith("par/" if "temiz" in ad else "S/") for k in f.files), ad)
                    ust = {k.split("/")[1] for k in f.files if k.startswith("S/")}
                    if ad.endswith(".bin"): self.assertEqual(ust, {"par", "adam"}); self.assertIn({k.split("/")[2] for k in f.files if k.startswith("S/par/")}, (set(D.EGITILEN), set(D.EGITILEN + D.YOL_PAR)))
                    elif "temiz" not in ad: self.assertEqual(ust, set(S0))
                    duz = b"".join(f[k].tobytes() for k in f.files if f[k].dtype.kind == "f")
                    self.assertFalse(any(q in duz for q in iz), ad)
            elif ad.endswith(".json"):
                def gez(x, yol=""):
                    if isinstance(x, dict):
                        for k, v in x.items():
                            if k in ("secilen", "lp", "z", "z_ters", "z_gae", "av", "a", "L", "GV", "delta", "sec"): self.assertIsInstance(v, str)      # yalnız kural metni; sayı dizisi olamaz
                            if k == "G" and "A" not in x: self.assertNotIsInstance(v, list)                                          # G kolunun özeti olabilir, dal getirisi dizisi olamaz
                            gez(v, yol + "/" + k)
                    elif isinstance(x, list): self.assertLessEqual(len(x), 256, yol)
                gez(json.loads(ham))
        for p in self.yol.glob("*.npz"):
            self.assertNotIn("_son", p.name)
            with self.assertRaises(D.BozukKayit): D.ac(p.read_bytes())       # Araştırma kopyası ana kayıt sanılamaz.
        self.assertFalse(list(self.yol.glob(".*gecici")))

    def test_on_kontrol_basarisizsa_pilot_baslamaz(self):
        def hata(*a): raise D.DersHatasi("temiz süreç")
        D.temiz_surecte_sina = hata
        with self.assertRaises(D.DersHatasi): self.yurut()
        self.assertFalse((self.kok / "Ders4D").exists())

    def test_cekirdek_sapmasi_yakalanir_tek_seferlik_eylem_farki_durdurmaz(self):
        asil = M.blok_iz; boz = lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:]
        M.blok_iz = lambda S: boz(asil(S))
        with self.assertRaises(D.DersHatasi): self.yurut(yalniz_prova=True)
        say = [0]
        def bir(S): say[0] += 1; return boz(asil(S)) if say[0] == 1 else asil(S)
        M.blok_iz = bir; r, c = self.yurut(yalniz_prova=True); self.assertIn("bir kez daha", c); self.assertIn("GEÇTİ", c); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4D").exists())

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
        with self.assertRaises(Kop): self.yurut(kes="kalici/1/B")
        (self.yol / "durum.json").write_bytes(b"{yarim")
        with self.assertRaises(Kop): self.yurut(kes="kalici/1/C")
        self.assertEqual([p.read_bytes() for p in self.yol.glob("durum_bozuk_*")], [b"{yarim"])
        v = self.durum(); self.assertEqual(v["deneme"], 1); v["ortam"]["jax"] = "0.0"; m = json.dumps(v, ensure_ascii=False, sort_keys=True)
        (self.yol / "durum.json").write_text(json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=v)), "utf-8")
        _, c = self.yurut(); self.assertIn("farklı bir ortamda", c); self.assertEqual(self.durum()["deneme"], 2); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_ikinci_oturum(self):
        with self.assertRaises(Kop): self.yurut(kes="kalici/1/B")
        o = json.loads((self.yol / "oturum.json").read_text()); o.update(makine="baska", acik=True, zaman=time.time()); (self.yol / "oturum.json").write_text(json.dumps(o))
        with self.assertRaises(D.Cakisma): self.yurut()
        def devral(ad):
            if ad == "kalici/1/C": (self.yol / "oturum.json").write_text(json.dumps(dict(o, kimlik="yeni")))
        with self.assertRaises(D.Cakisma): self.yurut(zorla=True, kanca=devral)
        self.assertNotIn("kalici/1/C", self.durum()["isler"])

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
        for ad in ("../../son.npz", "/tmp/x", "alt/x", "..", "../../Ders4A/eski/TAMAM.json", "../../Ders4C/eski/TAMAM.json"):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Aktarim(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t, c.oz, c.h = [], [], []; c.S, _ = D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], c.t, c.oz, c.h); c.b = D.tampon_birlestir(M, c.t)
        c.kol = {"A": c.S["par"], **{k: D.aktar(M, X, D.genislet(M, c.S["par"]) if k in D.GENIS else c.S["par"], k, D.kol_verisi(c.b, k))[0] for k in "BCDEFG"}}

    def test_hedefler_ortak_orneklerden_ve_B_D_C_E_ayni(self):
        S = S0
        for _ in range(PLAN["ORTAK"] - PLAN["SON"]): S = M.blok_iz(S)[0]
        for i, q, h in zip(range(PLAN["ORTAK"] - PLAN["SON"], PLAN["ORTAK"]), self.t, self.h):
            S2, _, R = M.blok_iz(S); r = {k: np.asarray(R[k]) for k in D.SECIM_ALANLARI}; ob = np.asarray(R["obs"]).reshape(-1, 1345); sec, havuz, _ = D.ornek_sec(r, ob[:, 1344].reshape(r["bitti"].shape) > .5, i, PLAN, A["UFUK"])
            np.testing.assert_array_equal(sec, h["sec"]); np.testing.assert_array_equal(ob[sec], np.asarray(q["obs"])); np.testing.assert_array_equal(np.asarray(R["a"]).ravel()[sec], np.asarray(q["a"])); zg = D.sinyal(r["av"], havuz, PLAN)[0][sec].astype(np.float32); np.testing.assert_array_equal(zg, np.asarray(q["z_gae"]))
            L = X.cikar(S["par"], S["bellek"], X.acik, q["obs"], q["gecici"])["lp"]; np.testing.assert_allclose(np.asarray(X.duzelt(L, q["a"], jnp.asarray(zg), jnp.float32(.5))), np.asarray(q["gae"]), atol=max(TOL, 1e-5)); np.testing.assert_allclose(np.asarray(L)[np.arange(len(sec)), np.asarray(q["a"])], r["lp"].ravel()[sec], atol=max(TOL, 1e-5) * 10)
            z = D.karsilastir(h["G"], PLAN)[0]; np.testing.assert_array_equal(z, np.asarray(q["z"])); np.testing.assert_allclose(np.asarray(X.duzelt17(L, jnp.asarray(D.z17_kur(h["aday"], z)), jnp.float32(.5))), np.asarray(q["kar"]), atol=max(TOL, 1e-5)); S = S2
        o = D.tampon_ozetleri(self.b); self.assertEqual((o["B"], o["C"]), (o["D"], o["E"])); self.assertEqual(len({o[k] for k in "BCFG"}), 4); D.hedef_sinamalari(M, X, self.b)
        for k in "BCDEFG": self.assertEqual(set(D.kol_verisi(self.b, k)), {"obs", "gecici", "hedef"})

    def test_hedef_sinamalari_bozugu_yakalar(self):
        for k, v in (("kar", self.b["ters"]), ("ters", self.b["kar"]), ("gae", self.b["duz"]), ("z_ters", self.b["z_ters"] * .5), ("duz", self.b["gae"])):
            with self.assertRaises(D.DersHatasi, msg=k): D.hedef_sinamalari(M, X, dict(self.b, **{k: v}))
        with self.assertRaises(D.DersHatasi): D.tampon_birlestir(M, [dict(self.t[0], kar=self.t[0]["kar"] * np.float32(np.nan)), self.t[1]])

    def test_gelecek_yalniz_karsilastirmali_hedefi_degistirir(self):
        S2, _, R = M.blok_iz(S0); asil = D.dallari_uret; f = lambda e: self.uret(S2, R, e); a, b = f(0.), f(3.); D.dallari_uret = asil
        for k in ("obs", "gecici", "a", "aday", "gae", "duz", "L"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(b[k]))
        self.assertGreater(np.abs(np.asarray(a["kar"]) - np.asarray(b["kar"])).max(), 1e-3)

    def uret(self, S2, R, e):
        def d(*q, **k): ad, r = GERCEK_DAL(*q, **k); return ad, dict(r, G=r["G"] + e * (ad[:, :, None] % 3))
        D.dallari_uret = d
        try: return D.kol_hedefleri(M, X, S0, S2, R, 0)[0]
        finally: D.dallari_uret = SINYALLI

    def test_beta_sifirsa_ayni_mimaride_ayni_egitim(self):
        try:
            M.PLAN = dict(PLAN, BETA=0.); t = []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, []); b = D.tampon_birlestir(M, t)
        finally: M.PLAN = PLAN
        g = D.genislet(M, self.S["par"]); p = {k: D.agirlik_id(D.aktar(M, X, g if k in D.GENIS else self.S["par"], k, D.kol_verisi(b, k))[0]) for k in "BCDEFG"}; self.assertEqual(p["B"], p["C"]); self.assertEqual(len({p[k] for k in "DEFG"}), 1); self.assertEqual(p["G"], D.agirlik_id(self.kol["G"]))

    def test_sinyal_yoksa_raporlanir_ve_olumlu_olamaz(self):
        S2, _, R = M.blok_iz(S0); D.dallari_uret = lambda *q, **k: (lambda ad, r: (ad, dict(r, G=r["G"] * 0)))(*GERCEK_DAL(*q, **k))
        try: t, oz, h = D.kol_hedefleri(M, X, S0, S2, R, 0)
        finally: D.dallari_uret = SINYALLI
        self.assertTrue(oz["kar_sinyal_yok"]); o = D.hedef_ozeti(M, X, t); self.assertTrue(o["kar_hepsi_sifir"] and o["EF_ayni"]); json.dumps([o, D.bilgi_degeri(h, PLAN), D.gecmis_tanisi(M, X, S0, t, h)], allow_nan=False); np.testing.assert_array_equal(np.asarray(t["kar"]), np.asarray(t["duz"]))

    def test_yol_gradyani_ilk_V_sonra_U(self):
        r = D.yol_gradyan_sinamasi(M, X, self.S["par"], D.kol_verisi(self.b, "G")); self.assertEqual(r["ilk_U"], 0.); self.assertGreater(min(r["ilk_V"], r["ikinci_U"]), 0)

    def test_akis_disindan_etiketleme_ve_sonsuz_deger_durdurur(self):
        S2, _, R = M.blok_iz(S0)
        with self.assertRaisesRegex(D.DersHatasi, "log olasılığı"): D.kol_hedefleri(M, X, dict(S0, par=dict(S0["par"], eylem_w=S0["par"]["eylem_w"] * 1.5)), S2, R, 0)
        for k in ("av", "lp", "v"):
            with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): D.kol_hedefleri(M, X, S0, S2, dict(R, **{k: R[k] * np.float32(np.nan)}), 0)

    def test_mekanizma_ve_yol_ozeti(self):
        try: M.PLAN = dict(PLAN, YGECIS=60); uzun = {k: (v if k == "A" else D.aktar(M, X, D.genislet(M, self.S["par"]) if k in D.GENIS else self.S["par"], k, D.kol_verisi(self.b, k), lr=5e-4)[0]) for k, v in self.kol.items()}
        finally: M.PLAN = PLAN
        q = D.mekanizma(M, X, self.S["par"], uzun, self.b); json.dumps(q, allow_nan=False); self.assertTrue(q["E_hedefi_izledi"]); self.assertLess(q["kol"]["E"]["hedefe_kl"]["kar"], q["kol"]["F"]["hedefe_kl"]["kar"]); self.assertLess(q["kol"]["F"]["hedefe_kl"]["ters"], q["kol"]["E"]["hedefe_kl"]["ters"])
        self.assertEqual(set(q["yol"]), set(D.GENIS)); self.assertGreater(q["yol"]["E"]["logit_katki_ort"], 0); self.assertGreaterEqual(q["yol"]["E"]["etkin_boyut"], 1); self.assertGreater(q["yol"]["E"]["kapaninca"]["kl"], 0)

    def test_yalniz_izinli_agirliklar_degisir_ve_ana_adam_ayri(self):
        once = D.agac_ozeti(self.S)
        for k in "BCDEFG":
            g = D.genislet(M, self.S["par"]) if k in D.GENIS else self.S["par"]; D.donuk_denetimi(X, g, self.kol[k]); self.assertEqual(D.genis_mi(self.kol[k]), k in D.GENIS)
            for ad in D.egitilen(g): self.assertGreater(np.abs(np.asarray(self.kol[k][ad]) - np.asarray(g[ad])).max(), 0, (k, ad))
            np.testing.assert_array_equal(np.asarray(self.kol[k]["orta_w"])[-21:], np.asarray(self.S["par"]["orta_w"])[-21:])
        D.aktar(M, X, self.S["par"], "C", D.kol_verisi(self.b, "C")); self.assertEqual(D.agac_ozeti(self.S), once); self.assertEqual(set(X.yard_adam(self.S["par"])["m"]), set(D.EGITILEN)); self.assertEqual(set(X.yard_adam(self.kol["E"])["m"]), set(D.EGITILEN + D.YOL_PAR)); self.assertEqual(int(np.asarray(X.yard_adam(self.S["par"])["t"])), 0)
        self.assertEqual(int(np.asarray(self.S["adam"]["t"])), int(np.asarray(S0["adam"]["t"])) + PLAN["ORTAK"] * A["MINI"] * A["GECIS"]); self.assertEqual(len({D.agirlik_id(v) for v in self.kol.values()}), 7)
        g = D.genislet(M, self.S["par"])
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, g, dict(self.kol["E"], deger_b=self.kol["E"]["deger_b"] + 1))
        w = np.array(self.kol["E"]["orta_w"]); w[-1, 0] += 1
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, g, dict(self.kol["E"], orta_w=w))
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, self.S["par"], self.kol["E"])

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
        self.assertEqual(s["bos_bellekte_okuma_agirligi"], 0); self.assertEqual(s["geri_alininca_A_farki"], {k: 0. for k in "BCDEFG"}); self.assertLessEqual(s["yol_kapaliyken_yol_silinmis_gibi"], 1e-6); self.assertTrue(s["geri_alininca_agirlik_A_ile_ayni"])
        for k in "BCDE":
            with self.assertRaises(D.DersHatasi, msg=k): D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, **{k: dict(self.kol[k], govde_b=self.kol[k]["govde_b"] + .01)}), o, g)

    def test_kalicilik_ortak_baslar_ve_bellek_her_guncellemede_bosalir(self):
        bos, asil, gor = D.bos_bellek(M), M.blok_iz, []
        for k, v in bos.items(): self.assertEqual((v.shape, np.dtype(v.dtype)), (S0["bellek"][k].shape, np.dtype(S0["bellek"][k].dtype))); self.assertFalse(np.asarray(v).any())
        M.blok_iz = lambda S: (gor.append(any(np.asarray(v).any() for v in S["bellek"].values())), asil(S))[1]
        try:
            M.PLAN = dict(PLAN, KALICI=2); r = {k: D.kalici_egit(M, self.S, self.kol[k], bos, 1) for k in ("A", "E")}; r2 = D.kalici_egit(M, self.S, self.kol["A"], bos, 2)[1]
        finally: M.blok_iz, M.PLAN = asil, PLAN
        self.assertEqual(gor, [False] * 6); self.assertNotEqual(r2["baslangic"], r["A"][1]["baslangic"]); self.assertEqual((r["A"][1]["adam_t_yol"], r["E"][1]["adam_t_yol"]), (None, 2 * A["MINI"] * A["GECIS"])); self.assertEqual(r["A"][1]["baslangic"], r["E"][1]["baslangic"]); self.assertFalse(any(np.asarray(v).any() for v in r["E"][0]["bellek"].values()))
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
        c.yapi = json.loads(json.dumps(D.kimlik_kur(D.AYAR, dict(D.PLAN, BOOT=2000), D.KAYNAK)[1]))

    def v(self, kl={}, gec=None, ana=None, yolk=0., yasam=(0, 0), beceri={}, gec_beceri={}, ayni=False, sifir=False, izledi=True, uydu=False, zayif=False):
        """gec: kol → ödül kayması veya üç tekrarın listesi. yolk: yol kapanınca E'nin kayması."""
        I, P = {}, D.PLAN; gec, ana = gec or {}, (gec or {}) if ana is None else ana
        def panel(q, kay, yas, bec, k, d):
            t = np.random.default_rng([q, d]); n = 64; g = np.random.default_rng([q, d, "ABCDEFG".index(k)]); h = {s: np.zeros(n, int).tolist() for s in D.OLCUM_SAYILARI}; b = np.zeros((n, 22), int); b[:, :5] = 1
            for (kk, i), p in bec.items():
                if kk == k: b[:, i] = np.arange(n) < round(p * n)
            uy = b[:, 15]; h.update(uzunluk=(500 + t.integers(-99, 99, n) + yas).tolist(), odul=np.round(17 + t.normal(0, 2, n) + kay + g.normal(0, 1, n), 1).tolist(), uyku_firsati=np.ones(n, int).tolist(), uykuya_giris=uy.tolist(), uyanma_dinc=uy.tolist())
            h.update({s: np.zeros(n, int).tolist() for s in ("sure", "bitmedi", "lav", "uykuda_kesilen", "ilk_yeme", "ilk_icme")}, olum=np.ones(n, int).tolist(), basarim=b.sum(1).tolist(), basarim_bit=(b << np.arange(22)).sum(1).tolist(), dunya_no=[q * n + i for i in range(n)]); return h
        al = lambda s, k, r: (s.get(k, 0)[r] if isinstance(s.get(k, 0), (list, tuple)) else s.get(k, 0))
        for k in D.KOLLAR:
            for q in range(P["PARTI"]):
                x = al(ana, k, 0); I[f"ana/{k}/silinmis/{q}"] = panel(q, x, yasam[0] * (k == "E"), beceri, k, 0)
                if k in D.BELLEKLI_KOL: I[f"ana/{k}/bellekli/{q}"] = panel(q, x, 0, beceri, k, 0)
                if k == "E": I[f"ana/E/yolkapali/{q}"] = panel(q, x + yolk, 0, beceri, k, 0)
            geni = k in D.GENIS; I[f"aktarim/{k}"] = dict(guncelleme=0 if k == "A" else 32, sure_sn=1., ilk_kl=.1, son_kl=.05, mimari="genis-99954" if geni else "mevcut-97618", agirlik="w" + k)
            for r in (1, 2, 3):
                for q in range(P["GEC_PARTI"]):
                    x = al(gec, k, r - 1); I[f"gecikmeli/{r}/{k}/silinmis/{q}"] = panel(q, x, yasam[1] * (k == "E"), gec_beceri, k, r)
                    if k == "E": I[f"gecikmeli/{r}/E/yolkapali/{q}"] = panel(q, x + yolk, 0, gec_beceri, k, r)
                I[f"kalici/{r}/{k}"] = dict(guncelleme=16, baslangic=f"b{r}", sure_sn=1., gecis=131072, adam_t=280208 + 128, adam_t_yol=128 if geni else None, bellek_bos=True, kaynak_agirlik="w" + k)
        for k in D.OLCUM_SETLERI: I[f"tekrar/{k}"] = panel(0, 0, 0, {}, "A", 5)
        f = dict(kl=.05, en_olasi_eylem_uyusmasi=.9); yol = dict(logit_katki_ort=.01, logit_katki_en_buyuk=.1, eski_logit_yayilim=1., etkin_boyut=3., u_degisim=.1, b_norm=.1, v_norm=.1, kapaninca=f); oz = {k: yol for k in D.GENIS}
        r = np.random.default_rng(0); n = 2048; L = jax.nn.log_softmax(jnp.asarray(r.normal(0, 2, (n, 17)).astype(np.float32))); ad = np.argsort(r.random((n, 17)), 1)[:, :3].astype(np.int32); a = jnp.asarray(ad[:, 0]); G = r.normal(size=(n, 3, 1)) * (0 if zayif else 1) + .3 * r.normal(size=(n, 3, 2)); G = G * (not sifir)
        z, dl, _ = D.karsilastir(G, D.PLAN); zt = z if ayni else D.dondur(z, 0); zg = np.clip(r.normal(size=n), -2, 2).astype(np.float32); be = jnp.float32(.5); d17 = lambda q: X.duzelt17(L, jnp.asarray(q), be)
        t = dict(a=a, aday=jnp.asarray(ad), z=jnp.asarray(z), z_ters=jnp.asarray(zt), z_gae=jnp.asarray(zg), L=L, duz=d17(np.zeros((n, 17), np.float32)), gae=X.duzelt(L, a, jnp.asarray(zg), be), kar=d17(D.z17_kur(ad, z)), ters=d17(D.z17_kur(ad, zt)))
        s0 = {k: np.zeros((n, 3, 2)) for k in ("hasar", "can", "besin", "su", "enerji", "basarim", "olum", "yeme", "icme")}; H = dict(s0, G=G, GV=G, adim=np.full((n, 3, 2), 16), delta=dl, z_gae=zg, ayni_obs=np.zeros((n, 3, 2), bool), ayni_durum=np.zeros((n, 3, 2), bool))
        gz = dict(pozitif=.01, negatif=-.01); fk = dict(kar_z=gz, gae_z=gz, ters_z=gz, kar_yon_uyumu=.7, kl=.001)
        dn = dict(eylem_ayrilan=0, olay_ayrilan=0, akis_farki=0., blok_sonu_tam_sayilar_ayni=True, blok_sonu_fark=0., tek_dunya_tam_sayilar_ayni=True, tek_dunya_fark=0., secilen_gozlem_farki=0.)
        sy = dict(adim=8192, gecerli_pencere=7744, uyku_dislanan=1400, aday=6344, ornek=512, rms=.4, gae_sinyal_yok=False, kar_s=0. if sifir else .1, kar_sinyal_yok=sifir, gae_isaret=D.isaret_say(zg[:512]), kar_isaret=D.isaret_say(z[:512].ravel()), gae_kirpilan=9, kar_kirpilan=9, donus=dn, dal_sn=1., dal_adim=9, dal_adim_ust=9, kisa_ufuk=0)
        I.update(mekanizma=dict(n=n, kol={k: dict(hedefe_kl={h: .02 for h in ("gae", "kar", "ters", "duz")}) for k in D.KOLLAR}, fark={q: fk for q in ("C−A", "E−A", "C−B", "E−D", "E−F", "E−G", "D−G", "F−G", "E−C", "D−B")}, E_hedefi_izledi=izledi, C_hedefi_izledi=izledi, E_C_den_iyi_uydu=uydu, yol=oz),
                 sinama=dict(maske_ile_fiziksel_silme_farki=0., silinmisken_icerik_degisince_fark=0., bos_bellekte_okuma_agirligi=0., yol_kapaliyken_yol_silinmis_gibi=0., geri_alininca_A_farki={k: 0. for k in "BCDEFG"}, geri_alininca_agirlik_A_ile_ayni=True, temiz_surec_farki={k: 0. for k in D.KOLLAR}),
                 dunyalar=dict(cakisma=0, ozet=dict(ana=dict(n=512)), kimlikler=dict(ana=[f"a{i}" for i in range(512)], **{f"gecikmeli_{r}": [f"g{r}_{i}" for i in range(256)] for r in (1, 2, 3)}, **{f"kalici_{r}": [f"k{r}"] for r in (1, 2, 3)})),
                 davranis=dict(gozlem=2048, uyanik_gozlem=1700, yol=oz, kol={k: dict(tam_ogretmene=f, uyanik_tam_ogretmene=f, deger_sapmasi=0., risk_sapmasi=0.) for k in D.KOLLAR}, kollar_arasi={f"{x}−{y}": dict(f, kl=kl.get(f"{x}−{y}", .05)) for x, y in D.KIYAS + D.KESIF}), **{f"gecikmeli_kontrol/{r}": {k: 0. for k in D.KOLLAR} for r in (1, 2, 3)}, **{f"yol_gecikmeli/{r}": oz for r in (1, 2, 3)})
        tek = dict(odul=17.5, ders3_odul=17.5); pr = dict(ders3_ppo_ile_fark=dict(en_buyuk=0.), avantaj_bagimsiz_hesap_farki=0., genis_baslangic_farki=0.); gc = dict(karsilastirilabilir_cift=9, benzer_cift=3, benzerde_farkli_tercih=1, benzerde_farkli_oran=.33, benzer_olmayanda_farkli_oran=.5, benzerde_farkli_gecici_baglam=1., benzerlik_esigi=.99, dislanan_komsuluk=16)
        return json.loads(json.dumps(dict(deney="yapay", deneme=1, ortam=dict(aygit="yapay", jax="0", craftax="0"), prova=pr, tekrar=dict(eski=tek, yeni=tek), isler=I, sure={}, vram="0", oturum_sayisi=1, kaynak_dosyalari={},
                    ortak=dict(sinyal=[dict(sy, no=28 + i) for i in range(4)], hedef=D.hedef_ozeti(M, X, t), bilgi=D.bilgi_degeri(H, D.PLAN), gecmis=gc, tampon=dict(B="1", D="1", C="2", E="2", F="3", G="4"), adam_t=280208, ornek=2048, sure_sn=1., say=dict(gecis=262144)))))

    def k(self, **q):
        C, dos = D.rapor_uret(self.v(**q), self.yapi); m = dos["Ders4D.md"].decode(); self.assertIn(C["karar"]["hukum"], m); json.loads(dos["Ders4D.json"]); self.assertNotRegex(m, r"(?i)(?<!\w)(nan|inf)(?!\w)"); return C["karar"], m, C

    def test_olumlu_belirsiz_olumsuz(self):
        k, m, _ = self.k(gec=dict(E=1.), yolk=-1.); self.assertEqual((k["hukum"], k["ihtiyat"], k["sinyal_zayif"]), ("OLUMLU PİLOT", False, [])); self.assertIn("otomatik geçiş sağlamaz", k["terfi"]); self.assertIn("geniş MLP", k["mimari"]); self.assertIn("üç bağımsız tam eğitim değildir", m)
        k, *_ = self.k(); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("önerilmez", k["terfi"]); self.assertTrue(any("etki olmadığını göstermez" in y for y in k["yorum"]))
        k, *_ = self.k(gec=dict(E=-1.)); self.assertEqual(k["hukum"], "OLUMSUZ İŞARET"); self.assertTrue(any("E−A, E−C, E−D, E−F" in y for y in k["yorum"])); k, *_ = self.k(gec=dict(E=1., F=2.)); self.assertEqual((k["hukum"], k["isaret_gecikmeli"]["E−F"]), ("OLUMSUZ İŞARET", "−"))
        k, *_ = self.k(gec=dict(E=1.), ana=dict(E=-1.)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("ana panel aynı yönü" in y for y in k["yorum"]))

    def test_bir_tekrara_bagimli_sonuc_olumlu_olamaz(self):
        k, _, C = self.k(gec=dict(E=[4., -.5, -.5]), ana=dict(E=1.)); self.assertEqual(set(k["isaret_gecikmeli"].values()), {"+"}); self.assertEqual(set(k["pozitif_tekrar"].values()), {1}); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("en az ikisi pozitif değil" in y for y in k["yorum"]))
        f = C["gecikmeli"]["E−A"]["odul"]; self.assertAlmostEqual(np.mean(f["tekrar"]), f["ortalama"]); self.assertEqual((len(f["tekrar"]), f["n"]), (3, 768)); self.assertEqual(self.k(gec=dict(E=[2., 2., -.3]), ana=dict(E=1.))[0]["hukum"], "OLUMLU PİLOT")

    def test_ayrismayan_ve_zayif_sinyal(self):
        for q, yazi in ((dict(ayni=True), "tamamen aynı"), (dict(sifir=True), "tümüyle sıfır")):
            k, m, _ = self.k(gec=dict(E=1.), **q); self.assertEqual(k["hukum"], "AYRIŞMADI"); self.assertIn(yazi, m); self.assertIn("kapasitesi hakkında", m); self.assertIn("öğrenme sinyalini", k["mimari"])
        k, *_ = self.k(gec=dict(E=1.), yolk=-1., zayif=True); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(k["sinyal_zayif"]); self.assertIn("kapasite artırma kararı çıkmaz", k["mimari"])

    def test_mimari_kararlar_ayri(self):
        k, *_ = self.k(gec=dict(C=1., E=1., F=0.)); self.assertEqual(k["CB_isaret95"], "+"); self.assertIn("Mevcut ağla devam", k["mimari"]); k, *_ = self.k(uydu=True); self.assertIn("çelişkili hedefleri", k["mimari"])
        k, m, _ = self.k(izledi=False); self.assertIn("temiz bir sınaması sayılmaz", m); k, *_ = self.k(gec=dict(E=1.), yolk=1.); self.assertEqual(k["yol_etkisi_isaret95"], "−"); self.assertNotIn("Hibrit aday için", k["mimari"])

    def test_yakin_politika_uyarisi_hukmu_degistirmez(self):
        a, m, _ = self.k(gec=dict(E=1.), yolk=-1., kl={"E−C": 2.8e-6}); self.assertEqual((a["hukum"], a["yakin_politika"]), ("OLUMLU PİLOT", ["E−C"])); self.assertIn("neredeyse aynı olan çiftler: E−C (KL 0,000003)", m); self.assertEqual(self.k(kl={"E−C": 1.24e-4})[0]["yakin_politika"], [])

    def test_ihtiyat_uyarisi_ve_tekrar_bazinda(self):
        k, m, _ = self.k(gec=dict(E=1.), yolk=-1., gec_beceri={**{(q, 18): 1. for q in D.KOLLAR}, ("E", 18): .875}); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(k["ihtiyat"]); self.assertEqual(k["dusen_beceri"], dict(ana=[], gecikmeli=["demir toplama"])); self.assertEqual(k["dusen_beceri_tekrar"], [["demir toplama"]] * 3); self.assertIn("İHTİYAT UYARISI", m); self.assertIn("önerilmez", k["terfi"]); self.assertNotIn("Hibrit aday için", k["mimari"])
        for y in ((-3, 5), (5, -3)): self.assertTrue(self.k(gec=dict(E=1.), yasam=y)[0]["ihtiyat"])

    def test_esikte_sifir_ve_gecersiz(self):
        a = lambda alt, t=(.1, .1, .1): dict(ortalama=.2, ar95=[.1, .3], ar9875=[alt, .4], tekrar=list(t)); ad = ("E−A", "E−C", "E−D", "E−F", "C−B")
        def C(alt, g=.1, t=(.1, .1, .1)): return dict(gecikmeli={k: dict(odul=a(alt, t), uzunluk=dict(ortalama=1., tekrar=[1.] * 3)) for k in ad}, ana={k: dict(odul=dict(a(.1), ortalama=g), uzunluk=dict(ortalama=1.)) for k in ad}, teknik=dict(x=True), davranis=dict(kollar_arasi={k: dict(kl=.05) for k in ad}), beceri=dict(ana=[], gecikmeli=[]), beceri_tekrar=[[]] * 3,
            mekanizma=dict(E_hedefi_izledi=True, E_C_den_iyi_uydu=False), yol_etkisi=dict(gecikmeli=dict(odul=a(.1))), ortak=dict(hedef=dict(kar_hepsi_sifir=False, EF_ayni=False), bilgi=dict(uc_aday_esit=.1, tek_en_iyi_uyusma=.9, capraz_ar95=[.1, .2])))
        h = lambda *q: D.karar_ver(C(*q))["hukum"]; self.assertEqual([h(1e-9), h(0.), h(-1e-9), h(.1, 1e-9), h(.1, 0.), h(.1, .1, (.1, .1, 0.)), h(.1, .1, (.6, 0., 0.))], ["OLUMLU PİLOT", "BELİRSİZ", "BELİRSİZ", "OLUMLU PİLOT", "BELİRSİZ", "OLUMLU PİLOT", "BELİRSİZ"])
        q = C(.1); q["teknik"]["x"] = False; self.assertEqual(D.karar_ver(q)["hukum"], "GEÇERSİZ"); self.assertIn("mimari karar verilmez", D.karar_ver(q)["mimari"]); q["ortak"]["hedef"]["EF_ayni"] = True; self.assertEqual(D.karar_ver(q)["hukum"], "GEÇERSİZ"); q = C(.1); q["gecikmeli"]["E−C"]["odul"]["tekrar"][1] = float("nan")
        with self.assertRaises(D.BozukKayit): D.karar_ver(q)
        b = lambda x, y, n: D.dusen_beceriler([dict(beceri="b", n=n, x_sayi=x, y_sayi=y)]); self.assertEqual([b(76, 80, 100), b(75, 80, 100), b(70, 79, 100)], [[], ["b"], []])

    def test_aralik_katmanli(self):
        r = np.random.default_rng(0); x = [np.round(r.normal(m, 1, 256), 1) for m in (0, 1, 2)]; f = D.aralik(x, 20000, 1000); self.assertAlmostEqual(f["ortalama"], np.mean([q.mean() for q in x])); s = np.sqrt(sum(q.var() / 256 for q in x)) / 3
        self.assertAlmostEqual(f["ar95"][1] - f["ortalama"], 1.96 * s, delta=.006); self.assertAlmostEqual(f["ar9875"][1] - f["ortalama"], 2.498 * s, delta=.01); self.assertEqual(f["tekrar"], [float(np.rint(q * 1000).sum() / 256000) for q in x])       # tekrarlar arası fark aralığa girmez: koşullu aralık
        self.assertEqual(D.aralik([2.] * 9, 500)["ar95"], [2., 2.]); self.assertEqual(D.aralik(np.array([.1, .2, -.3] * 20), 500, 1000)["ortalama"], 0.)
        for kotu in ([], [np.nan], [np.inf], [.5]):
            with self.assertRaises(D.BozukKayit): D.aralik(kotu, 10)

    def test_eksik_fazla_yinelenen_karisik_veya_hatali_olcumde_hukum_yok(self):
        asil = self.v(gec=dict(E=1.))
        def dene(f):
            v = json.loads(json.dumps(asil)); f(v["isler"])
            with self.assertRaises(D.BozukKayit): D.rapor_uret(v, self.yapi)
        dene(lambda I: [I.pop(k) for k in list(I) if k.startswith("gecikmeli/3/")]); dene(lambda I: I.update({"gecikmeli/4/E/silinmis/0": I["gecikmeli/3/E/silinmis/0"]})); dene(lambda I: I.update({"gecikmeli/2/E/silinmis/1": I["gecikmeli/2/E/silinmis/0"]})); dene(lambda I: I.pop("ana/E/yolkapali/0"))
        dene(lambda I: I["ana/C/silinmis/0"]["odul"].pop()); dene(lambda I: I["ana/B/silinmis/2"]["odul"].__setitem__(5, float("nan"))); dene(lambda I: I["ana/A/bellekli/7"].pop("uzunluk")); dene(lambda I: I["gecikmeli/1/D/silinmis/1"]["uykuya_giris"].__setitem__(0, 3))
        for f in (lambda v: v["isler"]["aktarim/E"].update(guncelleme=31), lambda v: v["isler"]["dunyalar"]["kimlikler"]["gecikmeli_2"].__setitem__(0, "a0"), lambda v: v["isler"]["kalici/2/E"].update(kaynak_agirlik="wF"), lambda v: v["isler"]["kalici/1/F"].update(adam_t_yol=280336), lambda v: v["isler"]["kalici/2/A"].update(baslangic="b1"),
                  lambda v: v["ortak"]["tampon"].update(D="9"), lambda v: v["isler"]["aktarim/C"].update(mimari="genis-99954"), lambda v: v["ortak"]["sinyal"][1]["donus"].update(tek_dunya_tam_sayilar_ayni=False), lambda v: v["isler"]["kalici/3/G"].update(bellek_bos=False)):
            v = json.loads(json.dumps(asil)); f(v); self.assertEqual(D.rapor_uret(v, self.yapi)[0]["karar"]["hukum"], "GEÇERSİZ")


import unittest.mock
if __name__ == "__main__":
    unittest.main(verbosity=2)
