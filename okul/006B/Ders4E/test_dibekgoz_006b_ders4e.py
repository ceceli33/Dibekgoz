"""Dibekgoz 006B · Ders 4E otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4e.py ogrenci.npz [ders_0003.npz ders4d_kodu.py]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya (3. dersin özel tam kaydı ve T4'te çalışan 4D 1.1 kodu) verilirse çekirdek onlarla karşılaştırılır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4e", KOK / "Dibekgoz_006B_Ders4E_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
TAM, DERS4D = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=2)
PLAN = dict(D.PLAN, ORTAK=3, SON=2, ORNEK=8, DAL_UFUK=3, DAL_GRUP=4, MB=8, KALICI=1, PARTI=1, GEC_PARTI=1, PANEL_ADIM=4, PANEL_DUNYA=2, DIZI_ADIM=4, DIZI_DUNYA=2, BOOT=500)
D.ESKI_PANEL, D.ESKI_EGITIM = {904101: 1, 9044011: 1}, (9044013,)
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


K0, META, HAM, BEK = kaynak_uret()          # K0: yapay 3. ders kaydı, geçmiş izi yok
S0 = D.gecmis_ekle(M, K0)                   # aynı kopya + sıfır iz
TEMIZ_SUREC, GERCEK_DAL, OZET0, D_SINIR = D.temiz_surecte_sina, D.dallari_uret, D.agac_ozeti(S0), int(M.P.max_timesteps)


def SINYALLI(M_, X_, p, B, an, L, a, kim, *q, **k):
    """Küçük testte üç adımda ödül ve ihtiyaç değişimi oluşmaz. G ve N'ye yalnız örnek ve eyleme bağlı yapay birer sinyal eklenir; akışın geri kalanı gerçektir."""
    ad, d = GERCEK_DAL(M_, X_, p, B, an, L, a, kim, *q, **k); f = lambda w, u: np.sin(ad * w + np.asarray(kim)[:, None] * u)[:, :, None].astype(np.float32); s, n = f(1.7, .9), f(2.3, .4) * np.float32(.01)
    return ad, dict(d, G=d["G"] + s, GV=d["GV"] + s, N=d["N"] + n, N_su=d["N_su"] + n)


D.dallari_uret = SINYALLI
hizli = lambda A_, p, dz, b, k: {q: 0. for q in p}


class Kop(Exception): pass


class Ortam(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.kok = Path(self._t.name) / "006B"; self.kok.mkdir()
        for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(HAM)
        for ad in ("onceki.npz", "ders_0001.npz", "ders_0002.npz", "ders_0001.json"): (self.kok / ad).write_bytes(ad.encode())
        for d in ("Ders4A", "Ders4B", "Ders4C", "Ders4D"): (self.kok / d / "eski").mkdir(parents=True); (self.kok / d / "eski" / "TAMAM.json").write_bytes(d.encode())
        self.ana = self.anlik(); self._iz = M.blok_iz; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt, ders arşivi, 4A–4D klasörü değişti!")
        M.blok_iz = self._iz; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {str(p.relative_to(self.kok)): p.read_bytes() for p in self.kok.rglob("*") if p.is_file() and "Ders4E" not in p.parts}
    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            if ad == kes: raise Kop(ad)
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("plan", PLAN), bek or BEK, **k)
    @property
    def yol(self): return self.kok / "Ders4E" / D.kimlik_kur(A, PLAN, BEK)[0]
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
        n = json.loads((KOK / "Dibekgoz_006B_Ders4E_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4E_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertEqual(n["metadata"]["colab"]["gpuType"], "T4")
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo", "drive.google.com", "permissions"): self.assertNotIn(yasak, k[0])

    def test_kayitli_ayarlar_talimattaki_gibi(self):
        p = D.PLAN
        self.assertEqual({k: p[k] for k in p if k not in ("PANEL_ADIM", "PANEL_DUNYA", "DIZI_ADIM", "DIZI_DUNYA", "DAL_GRUP")}, dict(ORTAK=32, SON=4, ORNEK=512, ADAY=3, DAL_TEKRAR=2, DAL_UFUK=16, BETA=.5, KIRP_Z=2., RMS_ALT=1e-8, IHTIYAC_KAT=.5, YOL=16, MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5, TEKRAR=3, KALICI=16, PARTI=8, GEC_PARTI=4, BOOT=20000))
        self.assertEqual(D.KIYAS, (("E", "A"), ("E", "D"), ("E", "C"), ("E", "F"))); self.assertEqual(D.KOLLAR, tuple("ABCDEFG")); self.assertEqual((D.GENIS, D.ZAMANSAL), (tuple("BCDEFG"), tuple("DEFG"))); self.assertEqual((D.HEDEF_KOL["B"], D.HEDEF_KOL["C"]), (D.HEDEF_KOL["D"], D.HEDEF_KOL["E"])); self.assertEqual(p["SON"] * p["ORNEK"] * p["ADAY"] * p["DAL_TEKRAR"] * p["DAL_UFUK"], 196608); self.assertEqual(p["PANEL_ADIM"] * p["PANEL_DUNYA"], 2048)
        self.assertEqual((D.GECMIS_KALAN, D.GECMIS_YENI, D.GECMIS_KAT, D.KRITIK, D.KRIZ_PENCERE, D.ODUL_MARJI), (.9375, .0625, .5, 3, 32, .2)); self.assertEqual(D.KOD_SURUMU, "006B-Ders4E-1.0")
        self.assertEqual((D.AYAR["N"], D.AYAR["T"], D.AYAR["GAMMA"], D.AYAR["YUVA"], D.AYAR["GIZLI"]), (64, 128, .99, 64, 128)); self.assertEqual(len(D.beklenen_olcumler(p)), 2 + 8 * 9 + 2 * 8 + 3 * 9 * 4)

    def test_anahtarlar_ayrik(self):
        eski = [904001, 904101, 904102, 904103, 904201, 904301, 904401, 904402, 904403, 904501, 904901, *range(9042011, 9042030), *range(9043011, 9043030), *(q for q in range(9044011, 9044050) if q != 9044046), 905003, 77003, 31003, 6006, 601]
        v = list(D.ANAHTAR.values()) + list(D.OLCUM_SETLERI.values()) + eski; self.assertEqual(len(v), len(set(v))); self.assertNotIn(D.ANAHTAR["prova"] + 1, v); self.assertEqual(D.ANAHTAR["yol"], 9044046)       # U başlangıcı bilerek 4D ile aynı; dünya anahtarı değildir

    def test_kimlik_her_karari_kapsar(self):
        k = D.kimlik_kur(A, PLAN, BEK)[0]
        for ad in ("BETA", "IHTIYAC_KAT", "DAL_UFUK", "TEKRAR", "YOL"): self.assertNotEqual(k, D.kimlik_kur(A, dict(PLAN, **{ad: 9}), BEK)[0])
        self.assertNotEqual(k, D.kimlik_kur(A, PLAN, dict(BEK, npz="x"))[0]); self.assertNotEqual(k, D.kimlik_kur(dict(A, LR=1e-3), PLAN, BEK)[0])
        for ad in ("KOD_OZETI", "KURAL", "ANAHTAR", "HIPOTEZLER", "KOL_ADI", "KIYAS", "KESIF", "LP_TOL", "YAKIN_KL", "ORAN_TOL", "ODUL_MARJI", "HEDEF_KOL", "GENIS", "ZAMANSAL"):
            asil = getattr(D, ad)
            try: setattr(D, ad, "x" if isinstance(asil, str) else asil * 2 if isinstance(asil, float) else dict(asil, yeni=1) if isinstance(asil, dict) else asil[:-1]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, BEK)[0], ad)
            finally: setattr(D, ad, asil)
        self.assertEqual((D.KURAL["iz"]["kalan"], D.KURAL["iz"]["yeni"], D.KURAL["iz"]["kat"]), (.9375, .0625, .5)); json.dumps(D.kimlik_kur(A, PLAN, BEK)[1])


class Cekirdek(unittest.TestCase):
    @unittest.skipUnless(TAM, "3. dersin tam kaydı ve 4D kodu verilmedi")
    def test_gercek_4D_cekirdegi_ve_tam_kayitla_ayni(self):
        """Gerçek tam kayıt (ağırlık, Adam, 64 yuva, dünya) ve T4'te çalışan 4D 1.1 kodu: politika, değer, risk, sayaçlar ve bir PPO güncellemesi."""
        E = modul("d4d_t4", DERS4D); self.assertEqual(E.KOD_SURUMU, "006B-Ders4D-1.1"); self.assertEqual(E.AYAR, D.AYAR); self.assertEqual(E.KAYNAK, D.KAYNAK)
        h = TAM.read_bytes(); self.assertEqual(hashlib.sha256(h).hexdigest(), D.KAYNAK["npz"])
        a, L, C, O, W = dict(D.AYAR, N=8, T=16, OLC_N=4, OLC_T=24), [], [], [], []
        for m in (E, D):
            duz, _, t = m.ac(h); B = m.motor_kur(m.AYAR, m.tohum_oku(t)[0]); S = m.durumu_yukle(B, duz); e = m.motor_kur(a, m.tohum_oku(t)[0])
            al = lambda x: jax.tree_util.tree_map(lambda q: q[:8], x)
            S = dict(S, dunya=al(S["dunya"]), obs=S["obs"][:8], gecici=S["gecici"][:8], bol=al(S["bol"]))
            self.assertEqual(m.agirlik_id(S["par"]), D.KAYNAK["agirlik"]); self.assertEqual(int(np.asarray(S["adam"]["t"])), 279952)
            L.append([np.asarray(q) for q in e.ag(S["par"], S["bellek"], jnp.ones(3, jnp.float32), S["obs"], S["gecici"])])
            y, o, iz = e.blok_iz(S); C.append(y); O.append(m.duzle(jax.device_get(o)))
            if m is D:
                self.assertEqual(set(iz), {"obs", "gecici", "a", *D.SECIM_ALANLARI}); y2, o2, iz2 = e.blok_iz(dict(S, gecmis=dict(m=e.iz_bos(8), acik=jnp.float32(0.)))); C.append({k: v for k, v in y2.items() if k != "gecmis"}); self.assertEqual(set(iz2) - set(iz), {"m"}); self.assertGreater(np.abs(np.asarray(iz2["m"])).max(), 0)
                for q in iz: np.testing.assert_allclose(np.asarray(iz[q]).astype(float), np.asarray(iz2[q]).astype(float), atol=TOL, err_msg=q)
            else: self.assertEqual(set(iz), {"obs", "gecici", "a", *D.SECIM_ALANLARI}); izler = iz
            if m is D:
                for q in izler: np.testing.assert_allclose(np.asarray(iz[q]).astype(float), np.asarray(izler[q]).astype(float), atol=TOL, err_msg=q)        # gözlem, eylem, olay ve risk akışı
            r, bas = e.olc(S["par"], S["bellek"], jnp.array(m.TUM_ACIK, jnp.float32), jax.random.PRNGKey(5)); W.append({k: np.asarray(v) for k, v in r.items()})
        for x, y in zip(*L): np.testing.assert_allclose(x, y, atol=TOL)
        g = D.genislet(M, S["par"]); self.assertEqual(D.mimari_adi(g), "genis-99954")                      # gerçek öğrenci + sıfır ek yol: aynı politika, değer ve risk
        for x, y in zip(L[1], e.ag(g, S["bellek"], jnp.ones(3, jnp.float32), S["obs"], S["gecici"])): np.testing.assert_allclose(x, np.asarray(y), atol=TOL)
        for q in C[1:]:
            tam, en = D.agac_farki(D.numpyye(M, C[0]), D.numpyye(M, q)); self.assertTrue(tam); self.assertLessEqual(en, TOL)
        self.assertEqual(set(O[0]), set(O[1]))
        for k in O[0]: np.testing.assert_allclose(O[0][k], O[1][k], atol=TOL * 100, err_msg=k)
        self.assertTrue(set(W[0]) < set(W[1]))
        for k in W[0]: np.testing.assert_allclose(W[0][k].astype(float), W[1][k].astype(float), atol=TOL * 100, err_msg=k)       # su, kriz ve iz takibi ölçümü değiştirmez
        print(f"\n  4D çekirdeği ve gerçek tam kayıt: tam sayılar aynı, en büyük fark {en:.1e}; pasif iz açık/kapalı aynı; 4D ölçüm alanlarının {len(W[0])}'i aynı")

    def test_ek_alanlar_acik_kapali(self):
        a, b = M.blok(K0), M.blok_iz(K0); tam, en = D.agac_farki(D.numpyye(M, a[0]), D.numpyye(M, b[0])); self.assertTrue(tam); self.assertLessEqual(en, TOL)

    def test_tahmin_eylemden_once_ve_olaylar_hizali(self):
        """Akıştaki risk, o adımın eylem öncesi gözleminden ve güncellemenin BAŞINDAKİ ağırlıklardan gelir. Hasar/yeme/içme bir sonraki gözlemdeki ihtiyaç değişimiyle eşleşir."""
        S2, _, R = M.blok_iz(S0); n = R["a"].size; ob, gc = R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21)
        np.testing.assert_allclose(np.asarray(X.cikar(S0["par"], S0["bellek"], X.acik, ob, gc, R["m"].reshape(n, 128))["risk"]).reshape(R["risk"].shape), np.asarray(R["risk"]), atol=max(TOL, 1e-5) * 10)
        self.assertGreater(np.abs(np.asarray(X.cikar(S2["par"], S2["bellek"], X.acik, ob, gc, R["m"].reshape(n, 128))["risk"]).reshape(R["risk"].shape) - np.asarray(R["risk"])).max(), 1e-4)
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
        c.an, c.r = D.ana_don(M, X, S0, c.S2, c.R, c.sec); c.L = X.cikar(S0["par"], S0["bellek"], X.acik, c.an["obs"], c.an["gecici"], c.R["m"].reshape(-1, 128)[jnp.asarray(c.sec)])["lp"]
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
        for k, v in (("a", (self.R["a"] + 1) % 17), ("odul", self.R["odul"] + 1), ("bitti", ~self.R["bitti"]), ("obs", self.R["obs"] + .1), ("m", self.R["m"] + .1)):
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
        if gor and gor[0] is None:                                          # gerçek JAX: derlenmiş kod içinden anahtarları geri çağrıyla oku
            gor.clear()
            def izle2(k, d, o, a, n): jax.debug.callback(lambda q: gor.append(np.asarray(q)), k if k.dtype == jnp.uint32 else jax.random.key_data(k), ordered=True); return asil(k, d, o, a, n)
            M2.oyna_k = izle2; self.oynat(M2, an, [[1, 2, 3]], kk); jax.effects_barrier()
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
        self.assertEqual((D.mimari_adi(S0["par"]), D.mimari_adi(self.g)), ("mevcut-97618", "genis-99954")); u = np.asarray(self.g["yol_u"], float); np.testing.assert_allclose(u.T @ u, np.eye(16), atol=1e-5); self.assertFalse(np.asarray(self.g["yol_b"]).any() or np.asarray(self.g["yol_v"]).any()); m = jnp.asarray(np.random.default_rng(1).normal(size=(A["N"], 128)).astype(np.float32))
        for y in (0, 1):
            for kol in D.GENIS:
                for k in ("lp", "deger", "risk"): np.testing.assert_array_equal(np.asarray(X.cikar(self.g, S0["bellek"], X.maske(kol, yeni=y), self.o, self.c, m)[k]), np.asarray(X.cikar(S0["par"], S0["bellek"], X.maske("A", yeni=y), self.o, self.c, m)[k]))
        np.testing.assert_array_equal(np.asarray(D.genislet(M, S0["par"])["yol_u"]), np.asarray(self.g["yol_u"]))

    def test_yol_elle_ve_4D_ile_ayni_anlik_yol(self):
        """Anlık kol 4D'nin y = tanh(x@U + b) yoludur; zamansal kol girişe 0,5·m ekler. Değer ve risk etkilenmez."""
        p = dict(self.g, yol_v=self.g["yol_v"] + jnp.asarray(np.random.default_rng(2).normal(0, .3, (16, 17)).astype(np.float32)), yol_b=self.g["yol_b"] + .1); B = D.bos_bellek(M); x = np.asarray(X.temsil(p, B, X.maske("A"), self.o, self.c)[1], float); l0 = x @ np.asarray(p["eylem_w"], float) + np.asarray(p["eylem_b"], float); m = np.random.default_rng(1).normal(size=(A["N"], 128)); jm = jnp.asarray(m.astype(np.float32))
        for kol, g in (("C", x), ("E", x + .5 * m)):
            l = l0 + np.tanh(g @ np.asarray(p["yol_u"], float) + .1) @ np.asarray(p["yol_v"], float); np.testing.assert_allclose(np.asarray(X.cikar(p, B, X.maske(kol), self.o, self.c, jm)["lp"]), l - np.log(np.exp(l).sum(1, keepdims=True)), atol=1e-4)
            y = X.yol_oku(p, B, X.maske(kol), self.o, self.c, jm); np.testing.assert_allclose(np.asarray(y["katki"]), l - l0, atol=1e-4)
            np.testing.assert_allclose(np.asarray(X.cikar(p, B, X.maske(kol, yol=0), self.o, self.c, jm)["lp"]), np.asarray(X.cikar(D.daralt(p), B, X.maske("A"), self.o, self.c, jm)["lp"]), atol=1e-6)
            for k in ("deger", "risk"): np.testing.assert_array_equal(np.asarray(X.cikar(p, B, X.maske(kol), self.o, self.c, jm)[k]), np.asarray(X.cikar(D.daralt(p), B, X.maske("A"), self.o, self.c, jm)[k]))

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


class Ihtiyac(unittest.TestCase):
    """Kaynak ölçüsü, ihtiyaç getirisi N ve ölüm kuralı; elle hesapla."""
    def dunya(self, *q):
        d = S0["dunya"]; return d.replace(**{k["alan"]: jnp.asarray(np.full(A["N"], v, np.asarray(getattr(d, k["alan"])).dtype)) for k, v in zip(D.KAYNAKLAR, q)})

    def test_kaynak_sirasi_yonu_ve_ust_siniri(self):
        self.assertEqual([(k["ad"], k["alan"], k["alt"], k["ust"], k["yon"], k["agirlik"], k["gozlem"]) for k in D.KAYNAKLAR], [("can", "player_health", 0, 9, 1, .25, 1335), ("besin", "player_food", 0, 9, 1, .25, 1336), ("su", "player_drink", 0, 9, 1, .25, 1337), ("enerji", "player_energy", 0, 9, 1, .25, 1338)])
        for i in range(4):
            v = [9, 9, 9, 9]; v[i] = 4; d = self.dunya(*v); o = np.asarray(jax.vmap(M.env.get_obs)(d)); np.testing.assert_allclose(o[:, D.IHTIYAC] * 10, [v] * A["N"], atol=2e-2); q = np.asarray(M.doluluk(d)); np.testing.assert_allclose(q[0], np.array(v) / 9, atol=1e-6)
        z = self.dunya(9, 9, 9, 9)                                          # gerçek oyun kuralı: dolu kaynak 9'u geçmez
        o, d2, *_ = jax.vmap(M.env.step, in_axes=(0, 0, 0, None))(jax.random.split(jax.random.PRNGKey(1), A["N"]), z, jnp.zeros(A["N"], jnp.int32), M.P); self.assertLessEqual(max(int(np.asarray(getattr(d2, k["alan"])).max()) for k in D.KAYNAKLAR), 9)

    def test_maliyet_elle(self):
        f = lambda *q: float(np.asarray(M.maliyet(self.dunya(*q)))[0])
        self.assertEqual(f(9, 9, 9, 9), 0.); self.assertAlmostEqual(f(0, 0, 0, 0), 1., places=6); self.assertAlmostEqual(f(9, 9, 0, 9), .25, places=6); self.assertAlmostEqual(f(9, 9, 3, 9), .25 * (6 / 9) ** 2, places=6)
        self.assertGreater(f(9, 9, 1, 9) - f(9, 9, 2, 9), f(9, 9, 7, 9) - f(9, 9, 8, 9))       # kıtlık arttıkça aynı bir birim daha değerli

    @classmethod
    def setUpClass(c):
        c.S2, _, c.R = M.blok_iz(S0); c.sec = np.array([0]); c.an, _ = D.ana_don(M, X, S0, c.S2, c.R, c.sec)

    def senaryo(self, t0=None):
        """İlk eylem 7: su her adım 1 artar. 2: 2. adımda ölür. 3: bir şey değişmez. Ölüm sonrası ortam su doldursa da sayılmamalı."""
        M2 = type(M)(**vars(M)); M2.PLAN = dict(PLAN, DAL_UFUK=5); t0 = int(np.asarray(self.an["dunya"].timestep)[0]) if t0 is None else t0
        def oyna_k(k, d, o, a, n):
            o2, d2, e = M.oyna_k(k, d, o, a, n); s = d.timestep - t0; ilk = jnp.where(s == 0, a, o[:, 0].astype(jnp.int32)); o2 = o2.at[:, 0].set(ilk.astype(jnp.float32)); ol = (s == 1) & (ilk == 2); g = d.player_drink.dtype
            su = jnp.where(ilk == 7, d.player_drink + 1, jnp.where(s > 1, 9, d.player_drink)); su = jnp.where((ilk == 3), d.player_drink, su)
            d2 = d2.replace(player_drink=su.astype(g), player_health=jnp.where(ol, 0, d.player_health).astype(d.player_health.dtype), player_food=d.player_food, player_energy=d.player_energy)
            return o2, d2, dict(e, odul=jnp.zeros(n, jnp.float32), olum=ol, sure=jnp.zeros(n, bool), bitti=ol)
        M2.oyna_k = oyna_k; M2.ag = lambda p, B, m, o, gc: (jnp.zeros((o.shape[0], 17), jnp.float32), jnp.full(o.shape[0], 10., jnp.float32), None, None); return M2

    def bir_an(self, su=3, adim=None):
        i = jnp.asarray(np.array([0])); an = jax.tree_util.tree_map(lambda x: x[i], self.an); d = an["dunya"]; y = lambda ad, v: jnp.asarray(np.array([v], np.asarray(getattr(d, ad)).dtype)); d = d.replace(player_drink=y("player_drink", su), player_health=y("player_health", 9), player_food=y("player_food", 9), player_energy=y("player_energy", 9))
        return dict(an, dunya=d if adim is None else d.replace(timestep=y("timestep", adim)))

    def oynat(self, M2, an, aday): return jax.device_get(D.dal_kur(M2).dallan(S0["par"], S0["bellek"], an, jnp.asarray(np.array([aday], np.int32)), X.dal.ornek_anahtari(1, 0, jnp.arange(1))))

    def test_N_elle_olumde_kalan_ufuk_ve_bilesenler(self):
        r = self.oynat(self.senaryo(), self.bir_an(), [7, 2, 3]); g, c = .99 ** np.arange(5), lambda su: .25 * (1 - su / 9) ** 2; c0 = c(3)
        artan = sum(g[t] * (c0 - c(4 + t)) for t in range(5)) / g.sum(); olen = sum(g[t] * (c0 - 1) for t in range(1, 5)) / g.sum()
        np.testing.assert_allclose(r["N"][0, :, 0], [artan, olen, 0.], atol=1e-6); np.testing.assert_allclose(r["N_su"][0, :, 0], [artan, 0, 0], atol=1e-6); np.testing.assert_allclose(r["N_olum"][0, :, 0], [0, olen, 0], atol=1e-6)
        for k in ("can", "besin", "enerji"): np.testing.assert_allclose(r["N_" + k][0], 0, atol=1e-7)       # can 0'a iner ama ölüm tek kez, N_olum'da sayılır
        self.assertEqual(r["adim"][0, :, 0].tolist(), [5, 2, 5]); self.assertFalse(r["G"].any())          # ölüm sonrasında gerçek adım ve ödül yok
        self.assertLess(r["N"][0, 1, 0], r["N"][0, 2, 0])                                                # erken ölüm maliyeti azaltamaz

    def test_sure_siniri_olum_degil_ortak_ufku_kisaltir(self):
        r = self.oynat(self.senaryo(D_SINIR - 2), self.bir_an(adim=D_SINIR - 2), [7, 9, 3]); g, c = .99 ** np.arange(2), lambda su: .25 * (1 - su / 9) ** 2
        self.assertTrue((r["ufuk"] == 2).all()); np.testing.assert_allclose(r["N_olum"], 0); np.testing.assert_allclose(r["N"][0, 0, 0], sum(g[t] * (c(3) - c(4 + t)) for t in range(2)) / g.sum(), atol=1e-6)

    def test_tam_dolulukta_ve_uykuda_esit_adaylar(self):
        an = self.bir_an(9); an = dict(an, dunya=an["dunya"].replace(is_sleeping=jnp.asarray(np.array([True])), player_energy=jnp.asarray(np.array([3], np.asarray(an["dunya"].player_energy).dtype)))); r = self.oynat(M, an, [1, 5, 11])
        for k in range(2): self.assertTrue((r["N"][:, 0, k] == r["N"][:, 1, k]).all() and (r["N"][:, 0, k] == r["N"][:, 2, k]).all())
        self.assertFalse(D.karsilastir(r["N"], PLAN)[0].any())

    def test_N_bilesenleri_ve_sinirlar_gercek_oyunda(self):
        n = np.arange(6); an, _ = D.ana_don(M, X, S0, self.S2, self.R, n); L = X.cikar(S0["par"], S0["bellek"], X.acik, an["obs"], an["gecici"], S0["gecmis"]["m"][:1])["lp"]; _, d = GERCEK_DAL(M, X, S0["par"], S0["bellek"], an, L, self.R["a"].reshape(-1)[jnp.asarray(n)], n, 3)
        np.testing.assert_allclose(sum(d["N_" + k] for k in (*D.KAYNAK_ADI, "olum")), d["N"], atol=1e-6); self.assertLessEqual(np.abs(d["N"]).max(), 1.)


class Birlesim(unittest.TestCase):
    P = dict(D.PLAN)
    def test_ayni_G_farkli_N_ve_tersi(self):
        G = np.zeros((2, 3, 2)); N = np.zeros((2, 3, 2)); N[0] = [[.3, .3], [0, 0], [-.3, -.3]]; G[1] = [[1, 1], [0, 0], [-1, -1]]; zG, zN = D.karsilastir(G, self.P)[0], D.karsilastir(N, self.P)[0]; z = D.birlestir_z(zG, zN, self.P)
        np.testing.assert_array_equal(z[0], np.float32(.5) * zN[0]); np.testing.assert_array_equal(z[1], zG[1]); self.assertGreater(z[0, 0], 0); self.assertEqual(z[0, 1], 0)

    def test_sifir_katsayi_asiri_deger_ve_kirpma(self):
        r = np.random.default_rng(0); zG, zN = [np.clip(r.normal(0, 2, (400, 3)), -2, 2).astype(np.float32) for _ in range(2)]; z = D.birlestir_z(zG, zN, self.P); np.testing.assert_allclose(z, np.clip(zG + .5 * zN, -2, 2), atol=1e-6); self.assertEqual(np.abs(z).max(), 2.); self.assertEqual(z.dtype, np.float32)
        for q in (zN, D.dondur(zN, 1)): np.testing.assert_array_equal(D.birlestir_z(zG, q, dict(self.P, IHTIYAC_KAT=0.)), zG)
        np.testing.assert_array_equal(np.sort(D.dondur(zN, 1), 1), np.sort(zN, 1))

    def H(self, n=512, faydali=True, bag=.5, tohum=0):
        r = np.random.default_rng(tohum); G = np.round(r.normal(size=(n, 3, 1)) + .5 * r.normal(size=(n, 3, 2)), 1); G[r.random(n) < bag] = 0; N = (r.normal(size=(n, 3, 1)) * faydali + (.5 if faydali else 1) * r.normal(size=(n, 3, 2))) * .01
        s = {k: np.zeros((n, 3, 2)) for k in ("hasar", "can", "besin", "su", "enerji", "olum")}; bil = {f"N_{k}": 0 * N for k in (*D.KAYNAK_ADI, "olum")}; bil["N_su"] = N; f = lambda q: q.mean(2) - q.mean(2).mean(1, keepdims=True)
        return dict(s, G=G, N=N, **bil, blok=np.arange(n) // 256, akis=np.arange(n) % 64, delta=f(G), delta_N=f(N), zN=D.karsilastir(N, self.P)[0], ufuk=np.full((n, 3, 2), 16))

    def test_capraz_secim_yalniz_oteki_tekrari_okur(self):
        for faydali in (True, False):
            b = D.ihtiyac_bilgisi(self.H(faydali=faydali), self.P); json.dumps(b, allow_nan=False); g = b["GN_eksi_G"]["N"]; self.assertEqual(g["akis"], 64); self.assertEqual(g["ar95_akis"][0] > 0, faydali); (self.assertGreater if faydali else self.assertLess)(b["G_esitken"]["N"]["ortalama"], .002)
        H = self.H(64); H["G"][:] = np.random.default_rng(1).normal(size=(64, 3, 2)); H["N"][:] = 0; b = D.ihtiyac_bilgisi(H, self.P); self.assertIsNone(b["G_esitken"]); self.assertEqual((b["G_esit_ornek"], b["GN_eksi_G"]["G"]["ortalama"]), (0, 0.)); self.assertEqual(b["tercih_ayni"], [1., 1.])

    def test_capraz_elle_ve_beraberlik(self):
        G = np.zeros((1, 3, 2)); N = np.array([[[1., 5.], [1., 7.], [0., 0.]]]); H = self.H(1, bag=0); H.update(G=G, N=N, blok=np.zeros(1, int), akis=np.zeros(1, int)); b = D.ihtiyac_bilgisi(H, self.P)
        self.assertAlmostEqual(b["G_esitken"]["N"]["ortalama"], ((6 - 4) + (1 - 2 / 3)) / 2); self.assertEqual([q["esit"] for q in b["G_esit_yon"]], [1, 1]); self.assertAlmostEqual(b["GN_eksi_G"]["N"]["ortalama"], ((6 - 4) + (1 - 2 / 3)) / 2)       # 1. tekrarda iki aday bağlı: öbür tekrardaki ortalamaları alınır

    def test_esitlik_alt_kumesi_yalniz_secim_tekrarina_bakar(self):
        H = self.H(4, bag=0); H["G"] = np.zeros((4, 3, 2)); H["G"][0, 0, 1] = 1.; H["blok"], H["akis"] = np.zeros(4, int), np.arange(4); b = D.ihtiyac_bilgisi(H, self.P); self.assertEqual([q["esit"] for q in b["G_esit_yon"]], [4, 3]); self.assertEqual((b["G_esit_ornek"], b["G_esit_iki_yonde"]), (4, 3))

    def test_kucuk_farklar_ve_akis_grubu_araligi(self):
        H = self.H(); H["delta_N"] = H["delta_N"] * 0 + 5e-4; b = D.ihtiyac_bilgisi(H, self.P); self.assertEqual(b["kucuk_farkla_buyuyen"]["hucre"], 1.)
        x = np.repeat(np.random.default_rng(3).normal(size=64), 32); q = D.oran_araligi(x, np.repeat(np.arange(64), 32)); self.assertGreater(np.ptp(q["ar95_akis"]), 3 * np.ptp(q["ar95"]))       # akış içi bağımlılık aralığı genişletir


class Gecmis(unittest.TestCase):
    """Bölüm içi geçmiş izi ve beş bağımsız maske."""
    def setUp(self):
        self.g = dict(D.genislet(M, S0["par"])); r = np.random.default_rng(5); self.p = dict(self.g, yol_v=self.g["yol_v"] + jnp.asarray(r.normal(0, .5, (16, 17)).astype(np.float32))); self.o, self.c = S0["obs"], S0["gecici"]; self.m = jnp.asarray(np.random.default_rng(6).normal(0, .5, (A["N"], 128)).astype(np.float32)); self.B = D.bos_bellek(M)

    def lp(self, p, m, **k): return np.asarray(X.cikar(p, self.B, X.maske("E", **k), self.o, self.c, m)["lp"])

    def test_iz_elle(self):
        h = [jnp.asarray(np.full((2, 128), v, np.float32)) for v in (1., -2., 3.)]; b = [np.array([False, False]), np.array([False, True]), np.array([False, False])]; m = M.iz_bos(2); L = [np.asarray(m)]
        for x, y in zip(h, b): m = M.iz_guncelle(m, x, jnp.asarray(y)); L.append(np.asarray(m))
        self.assertFalse(L[0].any()); np.testing.assert_allclose(L[1], .0625); np.testing.assert_allclose(L[2][0], .9375 * .0625 - .125); self.assertFalse(L[2][1].any()); np.testing.assert_allclose(L[3][0], .9375 * L[2][0, 0] + .1875, rtol=1e-6); np.testing.assert_allclose(L[3][1], .1875)
        np.testing.assert_array_equal(np.asarray(M.iz_guncelle(m, h[0])), np.asarray(M.iz_guncelle(m, h[0], jnp.zeros(2, bool))))

    def test_akis_blok_sinirinda_surer_bolum_sonunda_sifirlanir(self):
        d = S0["dunya"]; v = np.array(d.player_health); v[1] = 1; f = lambda x, q: jnp.asarray(np.where(np.arange(A["N"]) == 1, q, np.asarray(x)).astype(np.asarray(x).dtype)); d = d.replace(player_health=f(d.player_health, 1), player_food=f(d.player_food, 0), player_drink=f(d.player_drink, 0), player_energy=f(d.player_energy, 0), player_recover=f(d.player_recover, -13.))
        S = dict(S0, dunya=d, obs=jax.vmap(M.env.get_obs)(d)); S2, _, R = M.blok_iz(S); m, b = np.asarray(R["m"]), np.asarray(R["bitti"]); self.assertTrue(b[:, 1].any()); self.assertFalse(b[:, 0].any()); t = int(np.flatnonzero(b[:, 1])[0])
        self.assertFalse(m[0].any()); self.assertTrue(m[1].any(1).all()); self.assertTrue(m[t, 1].any()); (self.assertFalse(m[t + 1, 1].any()) if t + 1 < A["T"] else self.assertFalse(np.asarray(S2["gecmis"]["m"])[1].any())); self.assertTrue(m[-1, 0].any())
        en, son = D.iz_bagimsiz(M, X, S, R); self.assertLess(en, 1e-5); np.testing.assert_allclose(son, np.asarray(S2["gecmis"]["m"]), atol=1e-5); _, _, R2 = M.blok_iz(S2); np.testing.assert_array_equal(np.asarray(R2["m"])[0], np.asarray(S2["gecmis"]["m"]))       # blok sınırında devam
        h = np.asarray(X.temsil(S["par"], S["bellek"], X.acik, S["obs"], S["gecici"])[0]); np.testing.assert_allclose(m[1, 0], .0625 * h[0], atol=1e-7)       # ikinci adım yalnız ilk h'yi taşır
        S3 = dict(S, obs=S["obs"].at[3].set(0.)); m3 = np.asarray(M.blok_iz(S3)[2]["m"]); np.testing.assert_allclose(m3[1, [0, 2]], m[1, [0, 2]], atol=1e-7); self.assertGreater(np.abs(m3[1, 3] - m[1, 3]).max(), 1e-3)       # dünyalar arası sızıntı yok

    def test_pasif_iz_eski_davranisi_degistirmez(self):
        a, b = M.blok(K0)[0], M.blok_iz(S0)[0]; tam, en = D.agac_farki(D.numpyye(M, a), D.numpyye(M, {k: v for k, v in b.items() if k != "gecmis"})); self.assertTrue(tam); self.assertLessEqual(en, TOL); self.assertNotIn("m", M.blok_iz(K0)[2])

    def test_maskeler_bagimsiz(self):
        p, m, kot = self.p, self.m, self.m * 1000 + 50; acik, kap, yolsuz = self.lp(p, m), self.lp(p, m, gecmis=0), self.lp(p, m, yol=0); self.assertGreater(np.abs(acik - kap).max(), 1e-3); self.assertGreater(np.abs(kap - yolsuz).max(), 1e-3)
        np.testing.assert_array_equal(kap, self.lp(p, kot, gecmis=0)); np.testing.assert_array_equal(kap, self.lp(p, m * 0)); np.testing.assert_array_equal(yolsuz, self.lp(p, kot, yol=0)); np.testing.assert_array_equal(kap, np.asarray(X.cikar(p, self.B, X.maske("C"), self.o, self.c, m)["lp"]))       # kapalı geçmiş = anlık ağ
        for k in ("deger", "risk"): np.testing.assert_array_equal(np.asarray(X.cikar(p, self.B, X.maske("E"), self.o, self.c, m)[k]), np.asarray(X.cikar(p, self.B, X.maske("E", yol=0), self.o, self.c, kot)[k]))
        L = lambda y, g: np.asarray(X.cikar(p, S0["bellek"], X.maske("E", yeni=y, gecmis=g), self.o, self.c, m)["lp"]); self.assertGreater(np.abs(L(1, 0) - L(0, 0)).max(), 1e-3)       # yuva maskesi geçmişten ayrı çalışır
        self.assertEqual(D.kol_maske("E"), (1, 1, 0, 1, 1)); self.assertEqual(D.kol_maske("E", gecmis=0), (1, 1, 0, 1, 0)); self.assertEqual(D.kol_maske("E", yol=0), (1, 1, 0, 0, 1)); self.assertEqual(D.kol_maske("C", yeni=1), (1, 1, 1, 1, 0))
        with self.assertRaises(D.DersHatasi): M.ag_tam(p, self.B, jnp.ones(3, jnp.float32), self.o, self.c, m=m)

    def test_gecmisi_kullanan_yapay_ornek(self):
        """Aynı gözlem, farklı geçmiş → farklı eylem. Yalnız düzeneğin bunu yapabildiğini gösterir; gerçek ağdan istenmez."""
        u = np.zeros((128, 16), np.float32); u[0, 0] = 40; v = np.zeros((16, 17), np.float32); v[0, 3], v[0, 8] = 60, -60; x = np.asarray(X.temsil(self.g, self.B, X.maske("A"), self.o, self.c)[1]); p = dict(self.g, yol_u=jnp.asarray(u), yol_b=jnp.asarray(np.r_[-40 * x[0, 0], np.zeros(15)].astype(np.float32)), yol_v=jnp.asarray(v)); f = lambda s: jnp.asarray(np.where(np.arange(128) == 0, s, 0.)[None].repeat(A["N"], 0).astype(np.float32))
        self.assertEqual((self.lp(p, f(.8))[0].argmax(), self.lp(p, f(-.8))[0].argmax()), (3, 8)); np.testing.assert_array_equal(self.lp(p, f(.8), gecmis=0), self.lp(p, f(-.8), gecmis=0))

    def test_ppo_her_satirda_kendi_izini_kullanir(self):
        S = dict(S0, par=self.p, adam=D.adam_genislet(M, S0["adam"], self.p), gecmis=dict(m=self.m, acik=jnp.float32(1.))); S2, o, R = M.blok_iz(S); self.assertLess(D.ilk_oran(M, X, S, R, "E"), 1e-4); np.testing.assert_array_equal(np.asarray(R["m"])[0], np.asarray(self.m))
        with self.assertRaisesRegex(D.DersHatasi, "ilk politika oranı"): D.ilk_oran(M, X, S, R, "C")                                             # yanlış maske
        with self.assertRaisesRegex(D.DersHatasi, "ilk politika oranı"): D.ilk_oran(M, X, S, dict(R, m=jnp.zeros_like(R["m"]) + S2["gecmis"]["m"][None]), "E")       # son iz bütün satırlara yayılırsa
        k = M.blok_iz(dict(S, gecmis=dict(m=self.m, acik=jnp.float32(0.)))); self.assertFalse(np.array_equal(np.asarray(k[2]["lp"]), np.asarray(R["lp"])))
        n = R["a"].size; x = dict(obs=R["obs"].reshape(n, 1345), gecici=R["gecici"].reshape(n, 21), a=R["a"].reshape(n), lp=R["lp"].reshape(n), av=R["av"].reshape(n), getiri=R["av"].reshape(n), y=jnp.zeros((n, 2), bool), gecerli=jnp.zeros((n, 2), bool), m=R["m"].reshape(n, 128)); f = lambda x: M.kayip(self.p, S0["bellek"], x, jnp.ones(5, jnp.float32))[1]
        self.assertLess(abs(float(f(x)["kl"])), 1e-6); self.assertGreater(float(f(dict(x, m=x["m"][::-1]))["kl"]), 1e-6); j = jnp.asarray(np.random.default_rng(0).permutation(n)); self.assertLess(abs(float(f({k: v[j] for k, v in x.items()})["kl"])), 1e-6)

    def test_dizi_yeniden_uretimi_ve_kayit(self):
        S2, _, R = M.blok_iz(S0); bas = jnp.concatenate([jnp.ones((1, A["N"]), bool), R["bitti"][:-1]], 0); lp, m = M.dizi_oku(S0["par"], S0["bellek"], X.acik, R["obs"], R["gecici"], bas); np.testing.assert_allclose(np.asarray(m), np.asarray(R["m"]), atol=1e-6)
        np.testing.assert_allclose(np.take_along_axis(np.asarray(lp), np.asarray(R["a"])[..., None], 2)[..., 0], np.asarray(R["lp"]), atol=1e-4)
        h = D.arsivle(S2, {}, TOHUM, M); duz = D.arsiv_ac(h)[0]; self.assertEqual(D.agac_ozeti(D.durumu_yukle(M, duz, True)), D.agac_ozeti(S2)); self.assertRaises(D.BozukKayit, D.durumu_yukle, M, duz); self.assertNotIn("gecmis", K0)
        a, b = M.blok_iz(S2)[0], M.blok_iz(D.durumu_yukle(M, duz, True))[0]; self.assertEqual(D.agac_ozeti(a), D.agac_ozeti(b))                 # kesip sürdürünce iz de aynı

    def test_mekanizma_hatasi_yakalanir(self):
        S2, _, R = M.blok_iz(S0)
        with self.assertRaisesRegex(D.DersHatasi, "bölüm sınırında sıfır"): D.kol_hedefleri(M, X, S0, S2, dict(R, m=R["m"] * 0), 0)
        with self.assertRaisesRegex(D.DersHatasi, "yeniden kurulamadı"): D.ana_don(M, X, S0, S2, dict(R, m=R["m"] + .01), np.array([5]))

    def test_gozlem_paneli_ve_karistirilmis_gecmis(self):
        g, dz = X.gozlem_topla(S0["par"], S0["bellek"], jax.random.PRNGKey(4)); self.assertEqual({k: v.shape[0] for k, v in g.items()}, {k: 8 for k in ("obs", "gecici", "m", "m_baska")}); self.assertTrue(np.asarray(dz["bas"])[0].all()); self.assertFalse(np.asarray(g["m"])[:2].any())
        self.assertTrue(all((np.asarray(g["m"])[i] != np.asarray(g["m_baska"])[i]).any() for i in range(2, 8))); r = D.gecmis_davranisi(M, X, {"A": S0["par"], "E": self.p, "C": self.p}, g); self.assertEqual(set(r["kol"]), {"E"}); e = r["kol"]["E"]; self.assertEqual((e["maske_ile_sifir_farki"], e["sifir"]["risk_farki"]), (0., 0.)); self.assertGreater(min(e["sifir"]["kl"], e["baska"]["kl"]), 0); self.assertLessEqual(r["etkin"], r["uyanik"])
        q = D.iz_olcegi(M, X, S0["par"], g); self.assertEqual(q["gecmisi_olan"], 6); self.assertGreater(q["eklenen_bolu_x"]["y50"], 0); json.dumps(q, allow_nan=False)


class SuTakibi(unittest.TestCase):
    """Yalnız ölçümde kullanılan görünürlük ve 32 adımlık kriz sayımı; elle kurulmuş diziler."""
    def yurut(self, su, olum=None, sure=None, gorunur=None):
        """su: T+1 değer. Dönüş: sıfırdan farklı sayaçlar."""
        n = len(su) - 1; k = M.kriz_bos(1); yas = jnp.asarray(np.array([-1])); say = {}; gor = gorunur or [False] * (n + 1); d = lambda v: jnp.asarray(np.array([[9, 9, v, 9]]))
        for t in range(n):
            yas, _ = M.su_yasi(yas, jnp.asarray(np.array([gor[t]]))); g = M.su_yasi(yas, jnp.asarray(np.array([gor[t + 1]])))[1]
            k, s = M.kriz_adim(k, d(su[t]), d(su[t + 1]), jnp.asarray(np.array([t == olum])), jnp.asarray(np.array([t == sure])), g)
            for a, v in s.items():
                if bool(np.asarray(v)[0]): say[a] = say.get(a, 0) + 1
        return say, bool(np.asarray(k["acik"])[0, D.SU_NO])

    def test_gorulme_yasi_ve_gruplar(self):
        y, L = jnp.asarray(np.array([-1])), []
        for g in [0, 0, 1, *[0] * 40, 1, 0]: y, k = M.su_yasi(y, jnp.asarray(np.array([bool(g)]))); L.append((int(np.asarray(y)[0]), D.SU_GRUP[int(np.asarray(k)[0])]))
        self.assertEqual(L[:4], [(-1, "hic"), (-1, "hic"), (0, "gorunur"), (1, "1_8")]); self.assertEqual([L[2 + q] for q in (8, 9, 32, 33)], [(8, "1_8"), (9, "9_32"), (32, "9_32"), (33, "33")]); self.assertEqual(L[-2:], [(0, "gorunur"), (1, "1_8")])

    def test_kriz_sonuclari(self):
        f = self.yurut
        self.assertEqual(f([5, 4, 3, 2, 3, 4, 5]), ({"kriz_su_hic_basari": 1}, False)); self.assertEqual(f([4, 3] + [3] * 31 + [4]), ({"kriz_su_hic_basari": 1}, False))       # tam 32. adımda içme
        self.assertEqual(f([4, 3] + [3] * 32 + [4]), ({"kriz_su_hic_doldu": 1}, False)); self.assertEqual(f([4, 3, 2, 1], olum=2), ({"kriz_su_hic_olum": 1}, False)); self.assertEqual(f([4, 3], olum=0), ({"kriz_su_hic_olum": 1}, False)); self.assertEqual(f([4, 3, 2, 2], sure=2), ({"kriz_su_hic_sansur": 1}, False)); self.assertEqual(f([4, 3, 2]), ({}, True))
        self.assertEqual(f([4, 3, 4, 3, 4]), ({"kriz_su_hic_basari": 2}, False)); self.assertEqual(f([4, 3] + [2, 3] * 20 + [4, 3, 4]), ({"kriz_su_hic_doldu": 1, "kriz_su_hic_basari": 1}, False))       # süren kriz yeniden sayılmaz, yenisi sayılır
        self.assertEqual(f([5, 4, 3, 4], gorunur=[True, False, False, False]), ({"kriz_su_1_8_basari": 1}, False)); self.assertEqual(f([4, 3, 4], gorunur=[False, True, False]), ({"kriz_su_gorunur_basari": 1}, False)); self.assertEqual(f([9, 9]), ({}, False))

    def test_gorunurluk_gozlem_kodundan(self):
        d = S0["dunya"]; h = np.array(d.map); yer = np.asarray(d.player_position); h[:] = 2; h[0, yer[0, 0] + 3, yer[0, 1] - 4] = M.su_blok; h[1, yer[1, 0] + 4, yer[1, 1]] = M.su_blok; h[2, yer[2, 0], yer[2, 1] + 5] = M.su_blok; h[3, yer[3, 0] - 3, yer[3, 1] + 4] = M.su_blok
        for isik in (1., 0.): o = np.asarray(jax.vmap(M.env.get_obs)(d.replace(map=jnp.asarray(h.astype(np.asarray(d.map).dtype)), light_level=jnp.full(A["N"], isik, jnp.float32)))); self.assertEqual((o[:, :1323].reshape(-1, 63, 21)[..., M.su_blok] > 0).any(1).tolist(), [True, False, False, True])       # 7×9 pencere; simgesel gözlem karanlıkta da aynıdır

    def test_gercek_olcumde_tutarli_ve_ogrenciye_girmez(self):
        e = D.motor_kur(dict(A, OLC_T=160), TA); p = S0["par"]; h, _ = D.parti_olc(e, p, S0["bellek"], D.TUM_ACIK, 3, 0); D.panel_denetle(h, 4, "deneme"); k = D.kriz_ozeti(h); json.dumps(k, allow_nan=False); self.assertEqual(sum(k["adim"]["su_grup"].values()), sum(h["uzunluk"])); self.assertGreater(k["su"]["kriz"], 0); self.assertEqual(k["su"]["kriz"], sum(k["su_grup"][g]["kriz"] for g in D.SU_GRUP))
        with self.assertRaises(D.BozukKayit): D.panel_denetle(dict(h, su_adim_hic=[q + 1 for q in h["su_adim_hic"]]), 4, "deneme")
        import inspect; self.assertNotIn("kriz", inspect.getsource(D.kol_hedefleri) + inspect.getsource(D.dallari_uret) + inspect.getsource(D.ornek_sec))


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4E").exists())

    def test_eksik_bozuk_celisen(self):
        (self.kok / "son.npz").write_bytes(HAM[:-9]); self.reddet(D.Cakisma)
        (self.kok / "son.npz").unlink(); self.reddet(D.Cakisma)
        (self.kok / "ders_0003.npz").write_bytes(HAM[:-9]); self.reddet(D.BozukKayit)
        (self.kok / "ders_0003.npz").unlink(); self.reddet(D.BozukKayit)

    def test_yanlis_kimlik_sayac_ayar_nan(self):
        def koy(S=K0, **k):
            h = D.paketle(D.numpyye(M, S), dict(META, **k), TOHUM)
            for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(h)
            return dict(BEK, npz=hashlib.sha256(h).hexdigest())
        self.reddet(bek=koy(S=dict(K0, par=dict(K0["par"], bos=S0["par"]["bos"] + 1))))
        self.reddet(bek=koy(toplam=dict(META["toplam"], guncelleme=3))); self.reddet(bek=koy(ayar=dict(A, LR=1e-3)))
        self.reddet(bek=koy(ders=dict(META["ders"], no=2))); self.reddet(bek=koy(ders=dict(META["ders"], durum="suruyor"))); self.reddet(bek=koy(ogrenci="baska"))
        for kotu in (np.nan, np.inf):
            try: b = koy(S=dict(K0, adam=dict(K0["adam"], m=dict(K0["adam"]["m"], bos=jnp.float32(kotu)))))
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
            if ad == "ana/A/silinmis/0": (self.kok / "Ders4D" / "eski" / "TAMAM.json").write_bytes(b"baska")
        with self.assertRaisesRegex(D.Cakisma, "4A–4D"): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_dunya_cakismasi_durdurur(self):
        with unittest.mock.patch.dict(D.ANAHTAR, gecikmeli_2=D.ANAHTAR["ana"]):
            with self.assertRaisesRegex(D.DersHatasi, "çakışması"): D.dunyalari_denetle(M, S0, PLAN)
        g = D.dunyalari_denetle(M, S0, PLAN); self.assertEqual({k: len(v) for k, v in g["kimlikler"].items()}, {k: 4 for k in ("ana", "gecikmeli_1", "gecikmeli_2", "gecikmeli_3", "kalici_1", "kalici_2", "kalici_3")}); self.assertEqual((g["ozet"]["eski_panel_904101"]["n"], g["ozet"]["eski_panel_9044011"]["n"], g["ozet"]["eski_egitim_9044013"]["n"]), (4, 4, 4))


class Akis(Ortam):
    NOKTALAR = ("iz/0", "ortak_ara", "iz/1", "dal/2", "ortak_son", "yardimci/E/2", "temiz/F", "mekanizma", "silme", "ana/F/silinmis/0", "ana/E/gecmiskapali/0", "ana/E/yolkapali/0", "ana/E/bellekli/0", "kalici/1/D", "gecikmeli/1/G/silinmis/0", "kalici/2/E", "gecikmeli/2/E/gecmiskapali/0", "kalici/3/C", "gecikmeli/3/B/silinmis/0", "gecikmeli/3/E/yolkapali/0", "rapor", "son_arsiv", "rapor/Ders4E.json", "tamam")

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
        C2, _ = self.yurut(); b = self.durum(); self.assertEqual(b["oturum_sayisi"], len(self.NOKTALAR) + 1); self.assertIn("E · 2 yardımcı güncelleme geri yüklendi", cik[6]); self.assertFalse((self.yol / "yardimci_ara.bin").exists())
        self.es(a["isler"], b["isler"])
        if not GPU:
            self.assertEqual(b["deneme"], 1); self.assertEqual(self.temizle(a["ortak"]), self.temizle(b["ortak"]))
            for k in ("ana", "gecikmeli", "karar", "davranis", "beceri", "uyku", "teknik", "mekanizma", "etkilesim", "kapatma", "oranlar", "ihtiyac", "yol_gecikmeli"): self.assertEqual(C[k], C2[k], k)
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
        (self.yol / "Ders4E.md").unlink(); (self.yol / "Ders4E.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4E.md", "Ders4E.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"])
        (self.yol / "kol_E_temiz.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "kol_E_temiz.npz").read_bytes(), b"x")

    def test_son_arsivde_bozulma_tamamlandi_yazdirmaz(self):
        with self.assertRaises(Kop): self.yurut(kes="rapor")
        for ad in ("ortak.npz", "kol_E_tekrar2_temiz.npz", "kol_B_temiz.npz"):
            h = (self.yol / ad).read_bytes(); (self.yol / ad).write_bytes(h[:-7])
            with self.assertRaises(D.DersHatasi, msg=ad): self.yurut()
            self.assertEqual((self.yol / ad).read_bytes(), h[:-7]); self.assertFalse((self.yol / "TAMAM.json").exists()); self.assertFalse((self.yol / "Ders4E.md").exists()); (self.yol / ad).write_bytes(h)
        self.yurut(); self.assertTrue((self.yol / "TAMAM.json").exists())

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        gorulen = []; asil = D.Klasor.yaz
        def izle(k, ad, ham): gorulen.append((ad, bytes(ham))); return asil(k, ad, ham)
        D.Klasor.yaz = izle
        try: self.yurut()
        finally: D.Klasor.yaz = asil
        self.assertEqual(sorted(p.name for p in self.kok.iterdir() if p.is_dir()), ["Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E"]); self.assertEqual([p.name for p in (self.kok / "Ders4E").iterdir()], [self.yol.name])
        t, oz, hm = [], [], []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz, hm); b = D.tampon_birlestir(M, t); ic = np.flatnonzero(np.concatenate([h["sec"] for h in hm]) >= A["N"])       # blok başı anı, sürdürme kaydındaki etkin durumun kendisidir; onun dışındakiler diske düşmemeli
        iz = [np.asarray(b[q]).astype(np.float32)[i].tobytes()[:64] for q in ("oyun", "ihtiyac", "ters", "duz") for i in range(4)] + [np.asarray(b["obs"])[i].tobytes() for i in ic]; izm = [np.asarray(b["m"])[i].tobytes() for i in ic if np.asarray(b["m"])[i].any()]; self.assertTrue(np.asarray(b["z"]).any() and izm and len(ic) >= 4)
        for ad, ham in gorulen:
            if ad.endswith((".npz", ".bin")) and ham != b"kapandi":
                with np.load(io.BytesIO(ham if ad.endswith(".npz") else ham[32:]), allow_pickle=False) as f:
                    self.assertTrue(all(k in ("tohum_npz", "meta") or k.startswith("par/" if "temiz" in ad else "S/") for k in f.files), ad)
                    ust = {k.split("/")[1] for k in f.files if k.startswith("S/")}
                    if ad.endswith(".bin"): self.assertEqual(ust, {"par", "adam"}); self.assertIn({k.split("/")[2] for k in f.files if k.startswith("S/par/")}, (set(D.EGITILEN), set(D.EGITILEN + D.YOL_PAR)))
                    elif "temiz" not in ad: self.assertEqual(ust, set(S0))
                    duz = b"".join(f[k].tobytes() for k in f.files if f[k].dtype.kind == "f" and k != "S/gecmis/m")          # etkin izin kendisi sınırlı boyutta saklanır; örnek izleri değil
                    self.assertEqual([k for k in f.files if any(q in f[k].tobytes() for q in iz + izm) and k != "S/bellek/obs"], [], ad); self.assertEqual(f["S/gecmis/m"].shape if "S/gecmis/m" in f.files else (A["N"], 128), (A["N"], 128)); self.assertEqual("S/gecmis/m" in f.files, ad.startswith("ortak"), ad)       # iz yalnız ortak eğitim durumunda; temiz pakette yok
            elif ad.endswith(".json"):
                def gez(x, yol=""):
                    if isinstance(x, dict):
                        for k, v in x.items():
                            if k in ("secilen", "lp", "z", "zG", "zN", "zN_ters", "z_ters", "z_gae", "av", "a", "L", "GV", "delta", "delta_N", "sec"): self.assertIsInstance(v, str)      # yalnız kural metni; sayı dizisi olamaz
                            if k in ("N", "m", "akis"): self.assertNotIsInstance(v, list)                                             # özet sayısı olabilir, örnek dizisi olamaz
                            if k == "G" and "E" not in x: self.assertNotIsInstance(v, list)                                          # G kolunun özeti olabilir, dal getirisi dizisi olamaz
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
        self.assertFalse((self.kok / "Ders4E").exists())

    def test_cekirdek_sapmasi_yakalanir_tek_seferlik_eylem_farki_durdurmaz(self):
        asil = M.blok_iz; boz = lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:]
        M.blok_iz = lambda S: boz(asil(S))
        with self.assertRaises(D.DersHatasi): self.yurut(yalniz_prova=True)
        say = [0]
        def bir(S): say[0] += 1; return boz(asil(S)) if say[0] == 1 else asil(S)
        M.blok_iz = bir; r, c = self.yurut(yalniz_prova=True); self.assertIn("bir kez daha", c); self.assertIn("GEÇTİ", c); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4E").exists())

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
        for ad in ("../../son.npz", "/tmp/x", "alt/x", "..", "../../Ders4A/eski/TAMAM.json", "../../Ders4D/eski/TAMAM.json"):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Aktarim(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t, c.oz, c.h = [], [], []; c.S, _ = D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], c.t, c.oz, c.h); c.b = D.tampon_birlestir(M, c.t)
        c.kol = {"A": c.S["par"], **{k: D.aktar(M, X, D.genislet(M, c.S["par"]), k, D.kol_verisi(c.b, k))[0] for k in "BCDEFG"}}

    def test_hedefler_ortak_orneklerden_ve_B_D_C_E_ayni(self):
        S = S0
        for _ in range(PLAN["ORTAK"] - PLAN["SON"]): S = M.blok_iz(S)[0]
        for i, q, h in zip(range(PLAN["ORTAK"] - PLAN["SON"], PLAN["ORTAK"]), self.t, self.h):
            S2, _, R = M.blok_iz(S); r = {k: np.asarray(R[k]) for k in D.SECIM_ALANLARI}; ob = np.asarray(R["obs"]).reshape(-1, 1345); sec, havuz, _ = D.ornek_sec(r, ob[:, 1344].reshape(r["bitti"].shape) > .5, i, PLAN, A["UFUK"])
            np.testing.assert_array_equal(sec, h["sec"]); np.testing.assert_array_equal(ob[sec], np.asarray(q["obs"])); np.testing.assert_array_equal(np.asarray(R["a"]).ravel()[sec], np.asarray(q["a"])); np.testing.assert_array_equal(np.asarray(R["m"]).reshape(-1, 128)[sec], np.asarray(q["m"]))
            L = X.cikar(S["par"], S["bellek"], X.acik, q["obs"], q["gecici"], q["m"])["lp"]; np.testing.assert_allclose(np.asarray(L)[np.arange(len(sec)), np.asarray(q["a"])], r["lp"].ravel()[sec], atol=max(TOL, 1e-5) * 10)
            zG, zN = [D.karsilastir(h[k], PLAN)[0] for k in "GN"]; np.testing.assert_array_equal(zG, np.asarray(q["zG"])); np.testing.assert_array_equal(zN, np.asarray(q["zN"])); zt = D.dondur(zN, i)
            for ad, z in (("oyun", zG), ("ihtiyac", np.clip(zG + np.float32(.5) * zN, -2, 2)), ("ters", np.clip(zG + np.float32(.5) * zt, -2, 2)), ("duz", 0 * zG)): np.testing.assert_allclose(np.asarray(X.duzelt17(L, jnp.asarray(D.z17_kur(h["aday"], z)), jnp.float32(.5))), np.asarray(q[ad]), atol=max(TOL, 1e-5), err_msg=ad)
            S = S2
        o = D.tampon_ozetleri(self.b); self.assertEqual((o["B"], o["C"]), (o["D"], o["E"])); self.assertEqual(len({o[k] for k in "BCFG"}), 4); D.hedef_sinamalari(M, X, self.b); self.assertGreater(float(np.abs(np.asarray(self.b["m"])).sum()), 0)
        for k in "BCDEFG": self.assertEqual(set(D.kol_verisi(self.b, k)), {"obs", "gecici", "m", "hedef"})

    def test_hedef_sinamalari_bozugu_yakalar(self):
        for k, v in (("ihtiyac", self.b["ters"]), ("ters", self.b["ihtiyac"]), ("oyun", self.b["duz"]), ("zN_ters", self.b["zN_ters"] * .5), ("z", self.b["zG"]), ("duz", self.b["oyun"])):
            with self.assertRaises(D.DersHatasi, msg=k): D.hedef_sinamalari(M, X, dict(self.b, **{k: v}))
        with self.assertRaises(D.DersHatasi): D.tampon_birlestir(M, [dict(self.t[0], ihtiyac=self.t[0]["ihtiyac"] * np.float32(np.nan)), self.t[1]])

    def uret(self, S2, R, g, n):
        def d(*q, **k): ad, r = GERCEK_DAL(*q, **k); s = (ad[:, :, None] % 3).astype(np.float32); return ad, dict(r, G=r["G"] + g * s, N=r["N"] + n * s, N_su=r["N_su"] + n * s)
        D.dallari_uret = d
        try: return D.kol_hedefleri(M, X, S0, S2, R, 0)[0]
        finally: D.dallari_uret = SINYALLI

    def test_gelecek_yalniz_hedefi_degistirir(self):
        S2, _, R = M.blok_iz(S0); a, b, c = self.uret(S2, R, 1., 0.), self.uret(S2, R, 1., .01), self.uret(S2, R, 0., .01)
        for q in (b, c):
            for k in ("obs", "gecici", "m", "a", "aday", "duz", "L"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(q[k]))
        np.testing.assert_array_equal(np.asarray(a["oyun"]), np.asarray(b["oyun"])); np.testing.assert_array_equal(np.asarray(a["ihtiyac"]), np.asarray(a["oyun"])); self.assertGreater(np.abs(np.asarray(b["ihtiyac"]) - np.asarray(b["oyun"])).max(), 1e-3); np.testing.assert_array_equal(np.asarray(c["oyun"]), np.asarray(c["duz"]))

    def test_ihtiyac_katsayisi_veya_beta_sifirsa_ayni_egitim(self):
        for ek, esit in ((dict(IHTIYAC_KAT=0.), "DEF"), (dict(BETA=0.), "DEFG")):
            try: M.PLAN = dict(PLAN, **ek); t = []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, []); b = D.tampon_birlestir(M, t)
            finally: M.PLAN = PLAN
            o = D.tampon_ozetleri(b); self.assertEqual(len({o[k] for k in esit}), 1); g = D.genislet(M, self.S["par"]); p = {k: D.agirlik_id(D.aktar(M, X, g, k, D.kol_verisi(b, k))[0]) for k in "BCDEFG"}; self.assertEqual(p["B"], p["C"]); self.assertEqual(len({p[k] for k in esit}), 1); self.assertNotEqual(p["B"], p["D"])       # geçmiş maskesi ayrı

    def test_sifir_gecmiste_anlik_ve_zamansal_egitim_ayni(self):
        b = dict(self.b, m=self.b["m"] * 0); g = D.genislet(M, self.S["par"]); f = lambda k: D.agirlik_id(D.aktar(M, X, g, k, D.kol_verisi(b, k))[0]); self.assertEqual((f("B"), f("C")), (f("D"), f("E")))

    def test_sinyal_yoksa_raporlanir(self):
        S2, _, R = M.blok_iz(S0); D.dallari_uret = lambda *q, **k: (lambda ad, r: (ad, dict(r, G=r["G"] * 0, N=r["N"] * 0)))(*GERCEK_DAL(*q, **k))
        try: t, oz, h = D.kol_hedefleri(M, X, S0, S2, R, 0)
        finally: D.dallari_uret = SINYALLI
        self.assertTrue(oz["oyun_sinyal_yok"] and oz["ihtiyac_sinyal_yok"]); o = D.hedef_ozeti(M, X, t); self.assertTrue(o["ihtiyac_hepsi_sifir"] and o["EF_ayni"]); json.dumps([o, D.bilgi_degeri(h, PLAN), D.ihtiyac_bilgisi(h, PLAN), D.iz_olcegi(M, X, S0["par"], t)], allow_nan=False); np.testing.assert_array_equal(np.asarray(t["ihtiyac"]), np.asarray(t["duz"]))

    def test_yol_gradyani_ilk_V_sonra_U(self):
        for k in "BG": r = D.yol_gradyan_sinamasi(M, X, self.S["par"], D.kol_verisi(self.b, k), k); self.assertEqual(r["ilk_U"], 0.); self.assertGreater(min(r["ilk_V"], r["ikinci_U"]), 0)

    def test_akis_disindan_etiketleme_ve_sonsuz_deger_durdurur(self):
        S2, _, R = M.blok_iz(S0)
        with self.assertRaisesRegex(D.DersHatasi, "log olasılığı"): D.kol_hedefleri(M, X, dict(S0, par=dict(S0["par"], eylem_w=S0["par"]["eylem_w"] * 1.5)), S2, R, 0)
        for k in ("av", "lp", "v", "m"):
            with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): D.kol_hedefleri(M, X, S0, S2, dict(R, **{k: R[k] * np.float32(np.nan)}), 0)

    def test_mekanizma_ve_yol_ozeti(self):
        try: M.PLAN = dict(PLAN, YGECIS=60); g = D.genislet(M, self.S["par"]); uzun = {k: (v if k == "A" else D.aktar(M, X, g, k, D.kol_verisi(self.b, k), lr=5e-4)[0]) for k, v in self.kol.items()}
        finally: M.PLAN = PLAN
        q = D.mekanizma(M, X, self.S["par"], uzun, self.b); json.dumps(q, allow_nan=False); self.assertTrue(q["E_ihtiyaci_izledi"] and q["C_ihtiyaci_izledi"]); self.assertLess(q["kol"]["E"]["hedefe_kl"]["ihtiyac"], q["kol"]["F"]["hedefe_kl"]["ihtiyac"]); self.assertLess(q["kol"]["F"]["hedefe_kl"]["ters"], q["kol"]["E"]["hedefe_kl"]["ters"]); self.assertGreater(q["E_aktarim_orani"]["pozitif"], .2)
        self.assertEqual(set(q["yol"]), set(D.GENIS)); e = q["yol"]["E"]; self.assertGreater(min(e["logit_katki_ort"], e["kapaninca"]["kl"], e["gecmis_logit_katkisi"], e["gecmis_kapaninca"]["kl"], e["izdusum_rms"]["gecmis"]), 0); self.assertGreaterEqual(e["etkin_boyut"], 1); self.assertEqual((q["yol"]["C"]["gecmis_logit_katkisi"], q["yol"]["C"]["izdusum_rms"]["gecmis"]), (0., 0.))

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
        x = D.kol_verisi(self.b, "C"); kl = lambda p: D.dagilim_farki(x["hedef"], X.cikar(p, D.bos_bellek(M), X.maske("C"), x["obs"], x["gecici"], x["m"])["lp"])["kl"]; self.assertLess(kl(D.aktar(M, X, self.S["par"], "C", x, lr=1e-3)[0]), kl(self.S["par"]))

    def test_turev_sayisal_farkla_uyusur(self):
        x = D.kol_verisi(self.b, "E"); bos = D.bos_bellek(M); r = np.random.default_rng(3); p = dict(self.kol["E"], yol_v=jnp.asarray(r.normal(0, .3, (16, 17)).astype(np.float32))); f = lambda p: X.yardimci(p, X.yard_adam(p), bos, x, jnp.float32(0.), X.maske("E"))       # geçmişli yol açık
        kl = lambda p: float(np.asarray(f(p)[2]["kl"])); ad = f(p); olcek = min(1., PLAN["YGRAD"] / (float(np.asarray(ad[2]["gradyan"])) + 1e-8))
        for k in D.EGITILEN + D.YOL_PAR:
            g = np.asarray(ad[1]["m"][k]) / .1 / olcek; boy = np.sqrt((g ** 2).sum()); e = 2e-2 / max(boy, 1)
            say = (kl(dict(p, **{k: p[k] + jnp.asarray(e * g / boy, jnp.float32)})) - kl(dict(p, **{k: p[k] - jnp.asarray(e * g / boy, jnp.float32)}))) / (2 * e); self.assertLess(abs(say - boy), .05 * boy + 1e-4, (k, say, boy))

    def test_silme_sinamalari_gecer_ve_her_kolda_sizintiyi_yakalar(self):
        o, g, m = self.b["obs"], self.b["gecici"], self.b["m"]; s = D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], self.kol, o, g, m); self.assertEqual((s["kapali_yol_sizinti"], s["kapali_gecmis_sizinti"], s["sifir_gecmis_farki"], s["yol_kapaliyken_gecmis_etkisi"]), (0., 0., 0., 0.))
        self.assertEqual(s["bos_bellekte_okuma_agirligi"], 0); self.assertEqual(s["geri_alininca_A_farki"], {k: 0. for k in "BCDEFG"}); self.assertLessEqual(s["yol_kapaliyken_yol_silinmis_gibi"], 1e-6); self.assertTrue(s["geri_alininca_agirlik_A_ile_ayni"])
        for k in "BCDEFG":
            with self.assertRaises(D.DersHatasi, msg=k): D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, **{k: dict(self.kol[k], govde_b=self.kol[k]["govde_b"] + .01)}), o, g, m)

    def test_kalicilik_ortak_baslar_ve_bellek_her_guncellemede_bosalir(self):
        bos, asil, gor = D.bos_bellek(M), M.blok_iz, []
        for k, v in bos.items(): self.assertEqual((v.shape, np.dtype(v.dtype)), (S0["bellek"][k].shape, np.dtype(S0["bellek"][k].dtype))); self.assertFalse(np.asarray(v).any())
        M.blok_iz = lambda S: (gor.append(any(np.asarray(v).any() for v in S["bellek"].values())), asil(S))[1]
        try:
            M.PLAN = dict(PLAN, KALICI=2); r = {k: D.kalici_egit(M, X, self.S, self.kol[k], bos, 1, k) for k in ("A", "C", "E")}; r2 = D.kalici_egit(M, X, self.S, self.kol["A"], bos, 2, "A")[1]
        finally: M.blok_iz, M.PLAN = asil, PLAN
        self.assertEqual(gor, [False] * 8); self.assertEqual([r[k][1]["gecmis_acik"] for k in "ACE"], [0., 0., 1.]); self.assertLess(max(r[k][1]["ilk_oran_sapmasi"] for k in "ACE"), 1e-4); self.assertTrue(np.asarray(r["E"][0]["gecmis"]["m"]).any()); self.assertEqual(r["C"][1]["baslangic"], r["E"][1]["baslangic"]); self.assertNotEqual(r2["baslangic"], r["A"][1]["baslangic"]); self.assertEqual((r["A"][1]["adam_t_yol"], r["E"][1]["adam_t_yol"]), (None, 2 * A["MINI"] * A["GECIS"])); self.assertEqual(r["A"][1]["baslangic"], r["E"][1]["baslangic"]); self.assertFalse(any(np.asarray(v).any() for v in r["E"][0]["bellek"].values()))
        self.assertEqual(r["E"][1]["adam_t"], int(np.asarray(self.S["adam"]["t"])) + 2 * A["MINI"] * A["GECIS"])

    def test_olcum_ogrenmez_ve_uyku_sayaclari_tutarli(self):
        """Yorgun ve uyumaya zorlanan bir öğrenciyle gerçek ortamda uyku girişleri; kimlik: giriş = dinç + bölünme + ölüm + kesilme."""
        p = dict(self.S["par"], eylem_b=self.S["par"]["eylem_b"] + jnp.asarray(np.eye(17, dtype=np.float32)[6] * 50)); kim = D.agac_ozeti(dict(p=p, b=self.S["bellek"])); dg = M.dogur
        e = D.motor_kur(dict(A, OLC_T=100), TA)
        h, _ = D.parti_olc(e, p, self.S["bellek"], D.TUM_ACIK, 3, 0); self.assertEqual(D.agac_ozeti(dict(p=p, b=self.S["bellek"])), kim); D.panel_denetle(h, 4, "deneme"); u = D.uyku_ozeti(h)
        self.assertGreater(u["giren"], 0); self.assertGreater(u["toplam"]["uyanma_dinc"], 0); self.assertEqual(u["giren"] + u["hic_girmeyen"], 4); self.assertGreaterEqual(u["firsat_olan"], u["giren"]); print("\n  zorlanmış uyku:", u["toplam"])

    def test_temiz_paket_ve_ayri_cpu_sureci(self):
        h = D.temiz_paket(self.kol["E"], TOHUM, dict(kol="E")); par, m, t = D.temiz_ac(h); self.assertEqual((m["agirlik"], t), (D.agirlik_id(self.kol["E"]), TOHUM))
        with np.load(io.BytesIO(h), allow_pickle=False) as f: self.assertFalse([k for k in f.files if "adam" in k or "bellek" in k or "obs" in k or "gecmis" in k]); self.assertEqual({k for k in f.files if not k.startswith("par/")}, {"meta", "tohum_npz"})
        b = bytearray(h); b[len(b) // 2] ^= 255
        for kotu in (bytes(b), h[:-20], HAM):
            with self.assertRaises(D.BozukKayit): D.temiz_ac(kotu)
        with self.assertRaises(D.BozukKayit): D.temiz_paket(dict(self.kol["E"], bos=jnp.float32(np.nan)), TOHUM, {})
        g, dz = X.gozlem_topla(self.S["par"], self.S["bellek"], jax.random.PRNGKey(2)); uz = {k: dict(p, yol_v=p["yol_v"] + jnp.asarray(np.random.default_rng(1).normal(0, .5, (16, 17)).astype(np.float32))) if k != "A" else p for k, p in self.kol.items()}; bek = {k: D.dizi_lp(M, X, p, k, dz)[0] for k, p in uz.items()}; self.assertGreater(np.abs(np.asarray(bek["E"]) - np.asarray(D.dizi_lp(M, X, uz["E"], "C", dz)[0])).max(), 1e-3)       # izin etkisi büyütülmüş yolla
        with tempfile.TemporaryDirectory() as d:
            f = TEMIZ_SUREC(A, {k: D.temiz_paket(p, TOHUM, dict(kol=k)) for k, p in uz.items()}, dz, bek, d); self.assertEqual(os.listdir(d), []); self.assertEqual(set(f), set(D.KOLLAR)); self.assertLess(max(f.values()), 1e-5 if not GPU else D.TEMIZ_TOL)
            self.assertGreater(TEMIZ_SUREC(A, {"E": D.temiz_paket(uz["E"], TOHUM, dict(kol="C"))}, dz, {"E": bek["E"]}, d)["E"], 1e-3)       # yanlış kol maskesi yakalanır


class Karar(unittest.TestCase):
    """Yapay dünya ölçümlerinden bütün istatistik ve rapor hattı. Gerçek sonuç değildir."""
    @classmethod
    def setUpClass(c): c.yapi = json.loads(json.dumps(D.kimlik_kur(D.AYAR, dict(D.PLAN, BOOT=2000), D.KAYNAK)[1]))

    def v(self, kl={}, gec=None, ana=None, gk=0., yolk=0., odul=0., beceri={}, gec_beceri={}, hasar=0, ayni=False, sifir=False, izledi=True, faydali=True, gecmissiz=False):
        """gec: kol → yaşam kayması (adım) veya üç tekrarın listesi. gk/yolk: geçmiş/yol kapanınca E'nin yaşam kayması. odul: E'nin ödül kayması."""
        I, P = {}, D.PLAN; gec, ana = gec or {}, (gec or {}) if ana is None else ana
        def panel(q, kay, bec, k, d, od=0., has=0):
            t = np.random.default_rng([q, d]); n = 64; g = np.random.default_rng([q, d, "ABCDEFG".index(k)]); h = {s: np.zeros(n, int).tolist() for s in D.OLCUM_SAYILARI}; b = np.zeros((n, 22), int); b[:, :5] = 1
            for (kk, i), p in bec.items():
                if kk == k: b[:, i] = np.arange(n) < round(p * n)
            uz = np.rint(500 + t.integers(-99, 99, n) + kay + g.integers(-9, 10, n)).astype(int); uy = b[:, 15]; h.update(uzunluk=uz.tolist(), uyanik=uz.tolist(), odul=np.round(17 + t.normal(0, 1, n) + od + g.normal(0, .3, n), 1).tolist(), uyku_firsati=np.ones(n, int).tolist(), uykuya_giris=uy.tolist(), uyanma_dinc=uy.tolist())
            h.update({s: np.zeros(n, int).tolist() for s in ("sure", "bitmedi", "lav", "uykuda_kesilen", "ilk_yeme", "ilk_icme", "uyku_en_uzun")}, olum=np.ones(n, int).tolist(), basarim=b.sum(1).tolist(), basarim_bit=(b << np.arange(22)).sum(1).tolist(), dunya_no=[q * n + i for i in range(n)], maliyet=np.round(uz * .1 + .123, 5).tolist())
            h.update(su_adim_gorunur=(uz - 40).tolist(), su_adim_1_8=[40] * n, su_dusuk_1_8=[20] * n, dusuk_su=[20] * n, kriz_su_1_8_basari=[1] * n, kriz_su_gorunur_doldu=(np.arange(n) % 2).tolist(), kriz_besin_olum=(np.arange(n) % 3 == 0).astype(int).tolist(), hasar=(20 + g.integers(0, 5, n) + has).tolist()); return h
        al = lambda s, k, r: (s.get(k, 0)[r] if isinstance(s.get(k, 0), (list, tuple)) else s.get(k, 0)); od = lambda k: odul * (k == "E")
        for k in D.KOLLAR:
            for q in range(P["PARTI"]):
                x = al(ana, k, 0); a = (beceri, k, 0, od(k), hasar * (k == "E")); I[f"ana/{k}/silinmis/{q}"] = panel(q, x, *a)
                if k in D.BELLEKLI_KOL: I[f"ana/{k}/bellekli/{q}"] = panel(q, x, *a)
                if k == "E": I[f"ana/E/gecmiskapali/{q}"] = panel(q, x + gk, *a); I[f"ana/E/yolkapali/{q}"] = panel(q, x + yolk, *a)
            geni = k in D.GENIS; I[f"aktarim/{k}"] = dict(guncelleme=0 if k == "A" else 32, sure_sn=1., ilk_kl=.1, son_kl=.05, mimari="genis-99954" if geni else "mevcut-97618", agirlik="w" + k)
            for r in (1, 2, 3):
                for q in range(P["GEC_PARTI"]):
                    x = al(gec, k, r - 1); a = (gec_beceri, k, r, od(k), hasar * (k == "E")); I[f"gecikmeli/{r}/{k}/silinmis/{q}"] = panel(q, x, *a)
                    if k == "E": I[f"gecikmeli/{r}/E/gecmiskapali/{q}"] = panel(q, x + gk, *a); I[f"gecikmeli/{r}/E/yolkapali/{q}"] = panel(q, x + yolk, *a)
                I[f"kalici/{r}/{k}"] = dict(guncelleme=16, baslangic=f"b{r}", sure_sn=1., gecis=131072, adam_t=280208 + 128, adam_t_yol=128 if geni else None, bellek_bos=True, kaynak_agirlik="w" + k, gecmis_acik=float(k in D.ZAMANSAL), ilk_oran_sapmasi=1e-6)
        for k in D.OLCUM_SETLERI: I[f"tekrar/{k}"] = panel(0, 0, {}, "A", 5)
        f = dict(kl=.05, en_olasi_eylem_uyusmasi=.9); yol = dict(logit_katki_ort=.01, logit_katki_en_buyuk=.1, eski_logit_yayilim=1., etkin_boyut=3., gecmis_logit_katkisi=.001, izdusum_rms=dict(x=.3, gecmis=.02), u_degisim=.1, b_norm=.1, v_norm=.1, kapaninca=f, gecmis_kapaninca=f); oz = {k: yol for k in D.GENIS}
        r = np.random.default_rng(0); n = 2048; L = jax.nn.log_softmax(jnp.asarray(r.normal(0, 2, (n, 17)).astype(np.float32))); ad = np.argsort(r.random((n, 17)), 1)[:, :3].astype(np.int32); H = Birlesim().H(n, faydali)
        if sifir: H["N"] = H["N"] * 0; H["N_su"] = H["N"]
        zG, zN = [D.karsilastir(H[q], D.PLAN)[0] for q in "GN"]; zNt = zN if ayni else D.dondur(zN, 0); z, zt = [D.birlestir_z(zG, q, D.PLAN) for q in (zN, zNt)]; d17 = lambda q: X.duzelt17(L, jnp.asarray(D.z17_kur(ad, q)), jnp.float32(.5))
        t = dict({k: jnp.asarray(q) for k, q in dict(aday=ad, a=ad[:, 0], zG=zG, zN=zN, zN_ters=zNt, z=z, z_ters=zt).items()}, L=L, duz=d17(0 * z), oyun=d17(zG), ihtiyac=d17(z), ters=d17(zt), obs=jnp.zeros((n, 1345), jnp.float32), gecici=jnp.zeros((n, 21), jnp.float32), m=jnp.asarray(r.normal(0, .2, (n, 128)).astype(np.float32)))
        H.update(GV=H["G"], adim=np.full((n, 3, 2), 16), basarim=0 * H["G"], yeme=0 * H["G"], icme=0 * H["G"], z_gae=zG[:, 0], zN=zN, ayni_obs=np.zeros((n, 3, 2), bool), ayni_durum=np.zeros((n, 3, 2), bool))
        gz = dict(pozitif=.01, negatif=-.01); fk = dict(ihtiyac_z=gz, oyun_z=gz, birlesik_z=gz, ters_z=gz, ihtiyac_yon_uyumu=.7, kl=.001); say = D.isaret_say(z[:512].ravel())
        dn = dict(eylem_ayrilan=0, olay_ayrilan=0, akis_farki=0., blok_sonu_tam_sayilar_ayni=True, blok_sonu_fark=0., tek_dunya_tam_sayilar_ayni=True, tek_dunya_fark=0., secilen_gozlem_farki=0.)
        sy = dict(adim=8192, aday=6344, ornek=512, gae_rms=.4, s_oyun=.2, s_ihtiyac=0. if sifir else .01, oyun_isaret=say, ihtiyac_isaret=say, oyun_doygun=9, ihtiyac_doygun=9, birlesik_doygun=9, donus=dn, dal_sn=1., dal_adim=9, dal_adim_ust=9, kisa_ufuk=0, olen_dal=1, gecmissiz_an=1, bolum_adimi_medyan=200.)
        gm = dict(kl=.001, en_olasi_eylem_uyusmasi=.99, risk_farki=0.)
        I.update(mekanizma=dict(n=n, kol={k: dict(hedefe_kl={h: .02 for h in D.HEDEFLER}) for k in D.KOLLAR}, fark={f"{x}−{y}": fk for x, y in D.MEKANIZMA_CIFT}, E_ihtiyaci_izledi=izledi, C_ihtiyaci_izledi=izledi, E_aktarim_orani=dict(pozitif=.1, negatif=.1), C_aktarim_orani=dict(pozitif=.1, negatif=None), yol=oz),
                 sinama=dict({k: 0. for k in ("maske_ile_fiziksel_silme_farki", "silinmisken_icerik_degisince_fark", "bos_bellekte_okuma_agirligi", "yol_kapaliyken_yol_silinmis_gibi", "cizge_log_farki", "cizge_olasilik_farki", "kapali_yol_sizinti", "kapali_gecmis_sizinti", "sifir_gecmis_farki", "yol_kapaliyken_gecmis_etkisi")}, geri_alininca_A_farki={k: 0. for k in "BCDEFG"}, geri_alininca_agirlik_A_ile_ayni=True, temiz_surec_farki={k: 0. for k in D.KOLLAR}),
                 dunyalar=dict(cakisma=0, ozet=dict(ana=dict(n=512)), kimlikler=dict(ana=[f"a{i}" for i in range(512)], **{f"gecikmeli_{r}": [f"g{r}_{i}" for i in range(256)] for r in (1, 2, 3)}, **{f"kalici_{r}": [f"k{r}"] for r in (1, 2, 3)})),
                 davranis=dict(gozlem=2048, uyanik_gozlem=1700, yol=oz, gecmis=dict(gozlem=2048, uyanik=1700, etkin=1690, kol={k: dict(sifir=gm, baska=gm, maske_ile_sifir_farki=0.) for k in D.ZAMANSAL}), kol={k: dict(tam_ogretmene=f, uyanik_tam_ogretmene=f, deger_sapmasi=0., risk_sapmasi=0.) for k in D.KOLLAR}, kollar_arasi={f"{x}−{y}": dict(f, kl=kl.get(f"{x}−{y}", .05)) for x, y in D.KIYAS + D.KESIF}),
                 **{f"gecikmeli_kontrol/{r}": {k: 0. for k in D.KOLLAR} for r in (1, 2, 3)}, **{f"yol_gecikmeli/{r}": oz for r in (1, 2, 3)})
        tek = dict(odul=17.5, ders3_odul=17.5, yasam=500., ders3_yasam=500.); pr = dict(ders3_ppo_ile_fark=dict(en_buyuk=0.), avantaj_bagimsiz_hesap_farki=0., genis_baslangic_farki=0., gecmis_bagimsiz_fark=0.)
        return json.loads(json.dumps(dict(deney="yapay", deneme=1, ortam=dict(aygit="yapay", jax="0", craftax="0"), prova=pr, tekrar=dict(eski=tek, yeni=tek), isler=I, sure={}, vram="0", oturum_sayisi=1, kaynak_dosyalari={},
                    ortak=dict(sinyal=[dict(sy, no=28 + i) for i in range(4)], hedef=D.hedef_ozeti(M, X, t), bilgi=D.bilgi_degeri(H, D.PLAN), ihtiyac=D.ihtiyac_bilgisi(H, D.PLAN), iz_olcegi=D.iz_olcegi(M, X, S0["par"], t), gecmissiz_an=2048 if gecmissiz else 4, tampon=dict(B="1", D="1", C="2", E="2", F="3", G="4"), adam_t=280208, ornek=2048, sure_sn=1., say=dict(gecis=262144)))))

    def k(self, **q):
        C, dos = D.rapor_uret(self.v(**q), self.yapi); m = dos["Ders4E.md"].decode(); self.assertIn(C["karar"]["hukum"], m); json.loads(dos["Ders4E.json"]); self.assertNotRegex(m, r"(?i)(?<!\w)(nan|inf|None)(?!\w)"); return C["karar"], m, C

    def test_olumlu_belirsiz_olumsuz(self):
        k, m, C = self.k(gec=dict(E=20)); self.assertEqual((k["hukum"], k["zarar"], k["odul_korundu"], k["mimari_kural"]), ("OLUMLU PİLOT", False, True, ["olumlu"])); self.assertIn("768 bağımsız eğitim değildir", m); self.assertIn("4D'de ödüldü, 4E'de yaşam", m); self.assertTrue(all(q in m for q in D.KOL_ADI.values()))
        self.assertGreater(m.count("Kollar: **A**"), 12)                    # harflerin anlamı tablolarla birlikte
        k, *_ = self.k(); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("önerilmez", k["terfi"]); self.assertTrue(any("etki olmadığını göstermez" in y for y in k["yorum"]))
        k, *_ = self.k(gec=dict(E=-20)); self.assertEqual(k["hukum"], "OLUMSUZ İŞARET"); self.assertTrue(any("E−A (toplam fayda), E−D" in y for y in k["yorum"])); k, *_ = self.k(gec=dict(E=20, D=40)); self.assertEqual((k["hukum"], k["isaret_gecikmeli"]["E−D"]), ("OLUMSUZ İŞARET", "−"))
        k, *_ = self.k(gec=dict(E=20), ana=dict(E=-20)); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("ana panel aynı yönü" in y for y in k["yorum"]))

    def test_bir_tekrara_bagimli_sonuc_olumlu_olamaz(self):
        k, _, C = self.k(gec=dict(E=[90, -10, -10]), ana=dict(E=20)); self.assertEqual(set(k["isaret_gecikmeli"].values()), {"+"}); self.assertEqual(set(k["pozitif_tekrar"].values()), {1}); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("en az ikisi pozitif değil" in y for y in k["yorum"]))
        f = C["gecikmeli"]["E−A"]["uzunluk"]; self.assertAlmostEqual(np.mean(f["tekrar"]), f["ortalama"]); self.assertEqual((len(f["tekrar"]), f["n"]), (3, 768)); self.assertEqual(self.k(gec=dict(E=[40, 40, -6]), ana=dict(E=20))[0]["hukum"], "OLUMLU PİLOT")

    def test_odulu_dusuren_yasam_artisi_gizlenmez(self):
        k, m, _ = self.k(gec=dict(E=20), odul=-1.); self.assertEqual((k["hukum"], k["odul_korundu"]), ("OLUMLU PİLOT", False)); self.assertIn("Ödülün korunduğu gösterilemedi", m); self.assertIn("önerilmez", k["terfi"])
        k, m, _ = self.k(gec=dict(E=20), hasar=15); self.assertTrue(k["zarar"]); self.assertIn("ZARAR UYARISI", m); self.assertTrue(any("can kaybı arttı" in q for q in k["zarar_olculeri"]))
        k, m, _ = self.k(gec=dict(E=20), gec_beceri={**{(q, 18): 1. for q in D.KOLLAR}, ("E", 18): .875}); self.assertEqual(k["hukum"], "OLUMLU PİLOT"); self.assertTrue(k["zarar"]); self.assertEqual(k["dusen_beceri"], dict(ana=[], gecikmeli=["demir toplama"])); self.assertEqual(k["dusen_beceri_tekrar"], [["demir toplama"]] * 3); self.assertIn("önerilmez", k["terfi"])

    def test_ayrismayan_olculemeyen_ve_zayif_sinyal(self):
        for q, yazi in ((dict(ayni=True), "bütünüyle aynı"), (dict(sifir=True), "tümüyle sıfır")):
            k, m, _ = self.k(gec=dict(E=20), **q); self.assertEqual(k["hukum"], "AYRIŞMADI"); self.assertIn(yazi, m); self.assertEqual(k["mimari_kural"], ["sinyal"])
        k, m, _ = self.k(gec=dict(E=20), gecmissiz=True); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("ölçülemedi ve olumlu hüküm verilemez", m)
        k, *_ = self.k(gec=dict(E=20), faydali=False); self.assertFalse(k["ihtiyac_yararli"]); self.assertEqual(k["mimari_kural"], ["sinyal"]); self.assertIn("Yeni parametre ekleme", k["mimari"])

    def test_mimari_kararlar_ve_gecmis_kapatma(self):
        k, *_ = self.k(izledi=False); self.assertEqual(k["mimari_kural"], ["aktarim"]); k, *_ = self.k(gec=dict(C=20, E=20)); self.assertTrue(k["CB_tutarli"]); self.assertEqual(k["mimari_kural"], ["anlik"])
        k, m, _ = self.k(gk=20.); self.assertEqual(k["gecmis_kapatma_isaret95"]["gecikmeli"], "−"); self.assertEqual(k["mimari_kural"], ["yanlis_hatirlama"]); self.assertIn("yaşamı uzatıyor", m)
        k, m, _ = self.k(gk=-20.); self.assertEqual(k["gecmis_kapatma_isaret95"]["gecikmeli"], "+"); self.assertIn("yaşamı kısaltıyor", m); k, m, _ = self.k(); self.assertIn("gerekli olduğu söylenemez", m); self.assertEqual(k["mimari_kural"], ["ayrismadi"])
        k, m, _ = self.k(kl={"E−C": 2.8e-6}); self.assertEqual(k["yakin_politika"], ["E−C"]); self.assertIn("neredeyse aynı olan çiftler: E−C (KL 0,000003)", m); self.assertEqual(self.k(kl={"E−C": 1.24e-4})[0]["yakin_politika"], [])

    def test_esikte_sifir_ve_gecersiz(self):
        v = self.v(gec=dict(E=20)); C0 = D.sonuc_kur(v, self.yapi)
        def h(alt=.1, g=.1, t=(.1, .1, .1), od=0., **ek):
            C = json.loads(json.dumps(C0)); a = lambda alt, t: dict(ortalama=.2, ar95=[.1, .3], ar9875=[alt, .4], tekrar=list(t))
            for q in ("E−A", "E−C", "E−D", "E−F"): C["gecikmeli"][q]["uzunluk"] = a(alt, t); C["ana"][q]["uzunluk"]["ortalama"] = g
            C["gecikmeli"]["E−A"]["odul"]["ar95"][0] = od; C["teknik"].update(ek); return D.karar_ver(C)
        self.assertEqual([h(*q)["hukum"] for q in ((1e-9,), (0.,), (-1e-9,), (.1, 1e-9), (.1, 0.), (.1, .1, (.1, .1, 0.)), (.1, .1, (.6, 0., 0.)))], ["OLUMLU PİLOT", "BELİRSİZ", "BELİRSİZ", "OLUMLU PİLOT", "BELİRSİZ", "OLUMLU PİLOT", "BELİRSİZ"])
        self.assertEqual([h(od=q)["odul_korundu"] for q in (-.199, -.2, -.201)], [True, False, False]); k = h(x=False); self.assertEqual((k["hukum"], k["mimari_kural"]), ("GEÇERSİZ", ["gecersiz"]))
        with self.assertRaises(D.BozukKayit): h(alt=float("nan"))
        b = lambda x, y, n: D.dusen_beceriler([dict(beceri="b", n=n, x_sayi=x, y_sayi=y)]); self.assertEqual([b(76, 80, 100), b(75, 80, 100), b(70, 79, 100)], [[], ["b"], []])

    def test_aralik_katmanli_ondalikli_ve_oran(self):
        r = np.random.default_rng(0); x = [np.rint(r.normal(m, 10, 256)) for m in (0, 1, 2)]; f = D.aralik(x, 20000); self.assertAlmostEqual(f["ortalama"], np.mean([q.mean() for q in x])); s = np.sqrt(sum(q.var() / 256 for q in x)) / 3
        self.assertAlmostEqual(f["ar95"][1] - f["ortalama"], 1.96 * s, delta=.06); self.assertAlmostEqual(f["ar9875"][1] - f["ortalama"], 2.498 * s, delta=.1); self.assertEqual(f["tekrar"], [float(q.sum() / 256) for q in x])       # tekrarlar arası fark aralığa girmez: koşullu aralık
        self.assertEqual(D.aralik([2.] * 9, 500)["ar95"], [2., 2.]); self.assertEqual(D.aralik(np.array([.1, .2, -.3] * 20), 500, 1000)["ortalama"], 0.)
        y = r.normal(size=(3, 64)); f = D.aralik(y, 500, None); self.assertAlmostEqual(f["ortalama"], y.mean(), places=12)                                  # ondalıklı ölçü tam sayıya zorlanmaz
        for kotu in ([], [np.nan], [np.inf], [.5]):
            with self.assertRaises(D.BozukKayit): D.aralik(kotu, 10)
        a, b = [dict(p=[1, 0, 2, 1], q=[2, 2, 4, 2])], [dict(p=[0, 0, 1, 1], q=[2, 2, 2, 2])]; o = D.oran_farki(a, b, "p", "q", 500); self.assertAlmostEqual(o["ortalama"], 4 / 10 - 2 / 8); self.assertLess(o["ar95"][0], o["ar95"][1]); self.assertIsNone(D.oran_farki([dict(p=[0], q=[0])], b, "p", "q", 50))

    def test_eksik_fazla_yinelenen_karisik_veya_hatali_olcumde_hukum_yok(self):
        asil = self.v(gec=dict(E=20))
        def dene(f):
            v = json.loads(json.dumps(asil)); f(v["isler"])
            with self.assertRaises(D.BozukKayit): D.rapor_uret(v, self.yapi)
        dene(lambda I: [I.pop(k) for k in list(I) if k.startswith("gecikmeli/3/")]); dene(lambda I: I.update({"gecikmeli/4/E/silinmis/0": I["gecikmeli/3/E/silinmis/0"]})); dene(lambda I: I.update({"gecikmeli/2/E/silinmis/1": I["gecikmeli/2/E/silinmis/0"]})); dene(lambda I: I.pop("ana/E/gecmiskapali/0"))
        dene(lambda I: I["ana/C/silinmis/0"]["odul"].pop()); dene(lambda I: I["ana/B/silinmis/2"]["maliyet"].__setitem__(5, float("nan"))); dene(lambda I: I["ana/A/bellekli/7"].pop("uzunluk")); dene(lambda I: I["gecikmeli/1/D/silinmis/1"]["su_dusuk_1_8"].__setitem__(0, 3))
        for f in (lambda v: v["isler"]["aktarim/E"].update(guncelleme=31), lambda v: v["isler"]["dunyalar"]["kimlikler"]["gecikmeli_2"].__setitem__(0, "a0"), lambda v: v["isler"]["kalici/2/E"].update(kaynak_agirlik="wF"), lambda v: v["isler"]["kalici/1/F"].update(adam_t_yol=280336), lambda v: v["isler"]["kalici/2/A"].update(baslangic="b1"),
                  lambda v: v["ortak"]["tampon"].update(D="9"), lambda v: v["isler"]["aktarim/C"].update(mimari="mevcut-97618"), lambda v: v["ortak"]["sinyal"][1]["donus"].update(tek_dunya_tam_sayilar_ayni=False), lambda v: v["isler"]["kalici/3/C"].update(gecmis_acik=1.), lambda v: v["isler"]["kalici/3/G"].update(ilk_oran_sapmasi=.5), lambda v: v["isler"]["sinama"].update(kapali_gecmis_sizinti=1e-9)):
            v = json.loads(json.dumps(asil)); f(v); self.assertEqual(D.rapor_uret(v, self.yapi)[0]["karar"]["hukum"], "GEÇERSİZ")


import unittest.mock
if __name__ == "__main__":
    unittest.main(verbosity=2)
