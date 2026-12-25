"""Dibekgoz 006B · Ders 4F otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4f.py ogrenci.npz [ders_0003.npz ders4e_kodu.py] [test adı …]
  ogrenci.npz: depodaki okul/ogrenci.npz. Son iki dosya (3. dersin özel tam kaydı ve T4'te çalışan 4E kodu) verilirse çekirdek onlarla karşılaştırılır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile (CPU veya T4) çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, re, sys, tempfile, time, unittest
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4f", KOK / "Dibekgoz_006B_Ders4F_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM = Path(_a[0]).read_bytes()
TAM, DERS4E = (Path(_a[1]), Path(_a[2])) if len(_a) > 2 else (None, None)
D.kurulum()
TA, TM = D.tohum_oku(TOHUM)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=2)
GERCEK_PLAN, GERCEK_UFUK, GERCEK_ESKI = dict(D.PLAN), D.TAHMIN_UFUK, (dict(D.ESKI_PANEL), D.ESKI_EGITIM)
PLAN = dict(D.PLAN, ORTAK=3, SON=2, ORNEK=8, DAL_UFUK=3, ARA_UFUK=(1, 2, 3), DAL_GRUP=4, MB=8, KALICI=2, YARDIMCI_AN=(0, 1, 2, 4), PPO_AN=(1, 2), GRADYAN_AN=(1, 2, 3), EZBER_ORNEK=8, EZBER_ADIM=4,
            PPO_1=2, PPO_2=1, PARTI_1=1, PARTI_2=1, KAYIT=1, ORTAK_ADIM=8, OZ_ADIM=8, DIZI_ADIM=4, DIZI_DUNYA=2, SONDA_PENCERE=3, BOOT=500)
D.TAHMIN_UFUK = (2, 4)
D.SERI = tuple(k for k in D.SERI if not re.search(r"\d", k)) + tuple(f"{a}{h}" for h in (2, 4) for a in ("kare", "bce", "bos_terim"))
D.ESKI_PANEL, D.ESKI_EGITIM = {904101: 1, 9045011: 1}, (9045013,)
M = D.motor_kur(A, TA); M.PLAN = PLAN
jax, jnp = M.jax, M.jnp
X = D.arac_kur(M)
M._arac, M._arac_ayar = X, dict(PLAN)
GPU = jax.default_backend() == "gpu"
TAKLIT = jax.default_backend() == "taklit"
TOL = 1e-4 if GPU else 1e-5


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
    S = jax.tree_util.tree_map(jnp.asarray, S)
    k = D.agirlik_id(S["par"])
    son = {kume: D.parti_olc(M, S["par"], S["bellek"], D.TUM_ACIK, no, None)[0] for kume, no in D.OLCUM_SETLERI.items()}
    m = dict(sema=D.SEMA, ogrenci=D.OGRENCI, ayar=A, toplam=top, son_agirlik=k, ders=dict(no=3, durum="bitti", son_agirlik=k, olcumler=dict(son=son)))
    h = D.paketle(D.numpyye(M, S), m, TOHUM)
    return S, m, h, dict(npz=hashlib.sha256(h).hexdigest(), agirlik=k, guncelleme=2, gecis=2 * A["N"] * A["T"], adam=2 * A["MINI"] * A["GECIS"], ders=3, parametre=int(sum(np.size(x) for x in jax.tree_util.tree_leaves(S["par"]))))


K0, META, HAM, BEK = kaynak_uret()          # K0: yapay 3. ders kaydı
S0 = D.gecmis_ekle(M, K0)                   # Aşama I için aynı kopya + sıfır iz
TEMIZ_SUREC, GERCEK_DAL, OZET0, D_SINIR = D.temiz_surecte_sina, D.dallari_uret, D.agac_ozeti(S0), int(M.P.max_timesteps)


def SINYALLI(M_, X_, p, B, an, L, a, kim, *q, **k):
    """Küçük testte üç adımda ödül ve ihtiyaç değişimi oluşmaz. G ve N'ye yalnız örnek ve eyleme bağlı YAPAY birer sinyal eklenir; akışın geri kalanı gerçektir."""
    ad, d = GERCEK_DAL(M_, X_, p, B, an, L, a, kim, *q, **k); f = lambda w, u: np.sin(ad * w + np.asarray(kim)[:, None] * u)[:, :, None].astype(np.float32); s, n = f(1.7, .9), f(2.3, .4) * np.float32(.01)
    aN = np.array(d["ara_N"]); aN[..., 2] += n[..., None]
    return ad, dict(d, G=d["G"] + s, GV=d["GV"] + s, N=d["N"] + n, N_su=d["N_su"] + n, ara_G=d["ara_G"] + s[..., None], ara_N=aN)


D.dallari_uret = SINYALLI
hizli = lambda A_, p, dz, b, k: {q: 0. for q in p}


class Kop(Exception): pass


class Ortam(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.kok = Path(self._t.name) / "006B"; self.kok.mkdir()
        for ad in ("son.npz", "ders_0003.npz"): (self.kok / ad).write_bytes(HAM)
        for ad in ("onceki.npz", "ders_0001.npz", "ders_0002.npz", "ders_0001.json"): (self.kok / ad).write_bytes(ad.encode())
        for d in D.ESKI_DERSLER: (self.kok / d / "eski").mkdir(parents=True); (self.kok / d / "eski" / "TAMAM.json").write_bytes(d.encode())
        self.ana = self.anlik(); self._bi, self._bd = M.blok_iz, M.blok_dizi; D.temiz_surecte_sina = hizli

    def tearDown(self):
        self.assertEqual(self.anlik(), self.ana, "Ana kayıt, ders arşivi veya 4A–4E klasörü değişti!")
        M.blok_iz, M.blok_dizi = self._bi, self._bd; D.temiz_surecte_sina = TEMIZ_SUREC; self._t.cleanup()

    def anlik(self): return {str(p.relative_to(self.kok)): p.read_bytes() for p in self.kok.rglob("*") if p.is_file() and "Ders4F" not in p.parts}

    def yurut(self, kes=None, bek=None, **k):
        def kanca(ad):
            self.gorulen.append(ad)
            if ad == kes: raise Kop(ad)
        self.gorulen = []
        k = dict(dict(gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca), **k)
        return sessiz(D.deney_yurut, self.kok, A, k.pop("plan", PLAN), bek or BEK, **k)

    @property
    def yol(self): return self.kok / "Ders4F" / D.kimlik_kur(A, PLAN, BEK)[0]
    def durum(self): return json.loads((self.yol / "durum.json").read_text("utf-8"))["veri"]

    def temizle(self, x):
        """Süreler, zaman damgalı arşiv özetleri ve kalınan yer dışındaki bilimsel içerik."""
        if isinstance(x, dict): return {k: self.temizle(v) for k, v in x.items() if not k.endswith("sure_sn") and k not in ("dal_sn", "dosya_sha256", "temiz_sha256", "kaldigi")}
        return [self.temizle(v) for v in x] if isinstance(x, list) else x

    def es(self, a, b):
        a, b = self.temizle(a), self.temizle(b)
        if GPU: a, b = [{k: v for k, v in q.items() if k.split("/")[0] in ("tekrar", "dunyalar")} for q in (a, b)]
        self.assertEqual(a, b)


import unittest.mock


class Defter(unittest.TestCase):
    def test_tek_hucre(self):
        n = json.loads((KOK / "Dibekgoz_006B_Ders4F_T4.ipynb").read_text("utf-8"))
        k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4F_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertIn("\nYALNIZ_PROVA = False", k[0]); self.assertIn("\nZORLA_DEVAM = False", k[0]); self.assertEqual((n["metadata"]["colab"]["gpuType"], n["metadata"]["accelerator"]), ("T4", "GPU"))
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN\")", "pickle=True", "colab()", "def yayinla", "DriveDepo", "drive.google.com", "permissions", "@@"): self.assertNotIn(yasak, k[0])
        s = k[0]; i = re.search(r'KOD_OZETI = "(\w{16})"', s); self.assertEqual(hashlib.sha256(s.replace(i.group(1), "@@KOD_OZETI@@").encode()).hexdigest()[:16], i.group(1))

    def test_kayitli_ayarlar_talimattaki_gibi(self):
        p = GERCEK_PLAN; al = lambda *k: tuple(p[q] for q in k)
        self.assertEqual(al("ORTAK", "SON", "ORNEK", "ADAY", "DAL_TEKRAR", "DAL_UFUK", "BETA", "KIRP_Z", "IHTIYAC_KAT", "YOL", "MB", "YGECIS", "YLR", "YGRAD", "KALICI"), (32, 4, 512, 3, 2, 16, .5, 2., .5, 16, 128, 2, 1e-4, .5, 16))
        self.assertEqual(al("ARA_UFUK", "YARDIMCI_AN", "PPO_AN", "GRADYAN_AN", "EZBER_ORNEK", "EZBER_ADIM"), ((4, 8, 16), (0, 1, 8, 16, 32), (1, 4, 16), (1, 2, 8), 128, 128))
        self.assertEqual(al("AKIS", "PPO_1", "PPO_2", "KATSAYI", "PARTI_1", "PARTI_2", "ORTAK_ADIM", "SONDA_PENCERE", "SONDA_L2", "BOOT"), (4, 32, 16, .1, 2, 4, 128, 32, 1., 20000)); self.assertEqual((GERCEK_UFUK, D.DURUM), ((8, 32), 32))
        self.assertEqual({k: D.AYAR[k] for k in ("N", "T", "MINI", "GECIS", "LR", "GRAD", "KIRP", "GAMMA", "YUVA", "OLC_N", "OLC_T")}, dict(N=64, T=128, MINI=4, GECIS=2, LR=3e-4, GRAD=.5, KIRP=.2, GAMMA=.99, YUVA=64, OLC_N=64, OLC_T=2048))
        self.assertEqual(p["AKIS"] * len(D.KOLLAR) * (p["PPO_1"] + p["PPO_2"]) * 64 * 128, 7864320); self.assertEqual((p["PPO_1"] + p["PPO_2"]) * 8192, 393216); self.assertEqual(len(D.beklenen_olcumler(p)), 2 + 4 * 5 * 2 + 4 * 10 * 4)
        self.assertEqual(D.IKINCIL_AILE, ("E−C", "E−D", "(E−D)−(C−B)", "E açık−geçmiş kapalı", "E açık−yuvalar boş")); self.assertEqual((D.KOD_SURUMU, D.ODUL_MARJI), ("006B-Ders4F-1.0", .2)); self.assertAlmostEqual(D.T3, 3.1824463, places=6)

    def test_anahtarlar_ayrik(self):
        v = [q for k, q in D.ANAHTAR.items() if k not in ("sira", "yol")]; self.assertEqual(len(v), len(set(v))); self.assertEqual((D.ANAHTAR["sira"], D.ANAHTAR["yol"]), (9045045, 9044046))        # 4E'nin yardımcı sırası ve U başlangıcı bilerek aynı
        self.assertFalse(set(v) & ({*GERCEK_ESKI[0], *GERCEK_ESKI[1], *D.OLCUM_SETLERI.values()} | set(range(9042000, 9046000)))); self.assertFalse({D.ANAHTAR["prova"] + i for i in (1, 20, 21, 22)} & set(v)); self.assertNotIn(D.ANAHTAR["genel"] + 1, v)
        self.assertTrue({9045011, 9045021, 9045022, 9045023, 9045049} <= set(GERCEK_ESKI[0])); self.assertTrue({9045013, 9045031, 9045032, 9045033} <= set(GERCEK_ESKI[1]))

    def test_kimlik_her_karari_kapsar(self):
        k = D.kimlik_kur(A, PLAN, BEK)[0]
        for ad in ("BETA", "DAL_UFUK", "AKIS", "PPO_1", "PPO_2", "KATSAYI", "PARTI_2", "BOOT", "SONDA_L2"): self.assertNotEqual(k, D.kimlik_kur(A, dict(PLAN, **{ad: 99}), BEK)[0], ad)
        self.assertNotEqual(k, D.kimlik_kur(A, PLAN, dict(BEK, npz="x"))[0]); self.assertNotEqual(k, D.kimlik_kur(dict(A, LR=1e-3), PLAN, BEK)[0])
        for ad in ("KOD_OZETI", "KURAL", "ANAHTAR", "HIPOTEZLER", "KOL_ADI", "DURUMLAR", "IKINCIL_AILE", "LP_TOL", "ORAN_TOL", "DURUM_TOL", "ODUL_MARJI", "HEDEF_KOL", "KAPILI", "ZAMANSAL", "TAHMINLI", "TAHMIN_UFUK", "TANI_CIFT"):
            asil = getattr(D, ad)
            try: setattr(D, ad, "x" if isinstance(asil, str) else asil * 2 if isinstance(asil, float) else dict(asil, yeni=("A", 1., None, True)) if isinstance(asil, dict) else asil[:-1]); self.assertNotEqual(k, D.kimlik_kur(A, PLAN, BEK)[0], ad)
            finally: setattr(D, ad, asil)
        y = D.kimlik_kur(A, PLAN, BEK)[1]; self.assertEqual(y, json.loads(json.dumps(y)))


class Cekirdek(unittest.TestCase):
    @unittest.skipUnless(TAM, "3. dersin tam kaydı ve 4E kodu verilmedi")
    def test_gercek_4E_cekirdegi_ve_tam_kayitla_ayni(self):
        """Gerçek tam kayıt (ağırlık, Adam, 64 yuva, dünya) ve T4'te çalışan 4E kodu: politika, değer, risk, bir özgün PPO güncellemesi ve ölçüm. Sonra yeni A: aynı oyun, dizi sırası; sıra sabitken 4E'nin kaybı ve Adam'ıyla aynı ağırlık."""
        self.assertEqual(hashlib.sha256(DERS4E.read_bytes()).hexdigest(), "fffc734abe5fb32f787aca8bf84029b16acb5459f2c52769bad852a16456fd67")
        E = modul("d4e_t4", DERS4E); self.assertEqual(E.KOD_SURUMU, "006B-Ders4E-1.0"); self.assertEqual(E.AYAR, D.AYAR); self.assertEqual(E.KAYNAK, D.KAYNAK)
        h = TAM.read_bytes(); self.assertEqual(hashlib.sha256(h).hexdigest(), D.KAYNAK["npz"]); a, C, O, W, L = dict(D.AYAR, N=8, T=16, OLC_N=4, OLC_T=24), [], [], [], []
        for m in (E, D):
            duz, meta, t = m.ac(h); B = m.motor_kur(m.AYAR, m.tohum_oku(t)[0]); S = m.durumu_yukle(B, duz); e = m.motor_kur(a, m.tohum_oku(t)[0]); al = lambda x: jax.tree_util.tree_map(lambda q: q[:8], x)
            S = dict(S, dunya=al(S["dunya"]), obs=S["obs"][:8], gecici=S["gecici"][:8], bol=al(S["bol"])); self.assertEqual(m.agirlik_id(S["par"]), D.KAYNAK["agirlik"]); self.assertEqual(int(np.asarray(S["adam"]["t"])), 279952)
            for Z in (S, m.gecmis_ekle(e, S)): y, o, iz = e.blok_iz(Z); C.append(m.numpyye(e, y)); O.append(m.duzle(jax.device_get(o))); L.append({k: np.asarray(v) for k, v in iz.items()})
            r, _ = e.olc(S["par"], S["bellek"], jnp.array(m.TUM_ACIK, jnp.float32), jax.random.PRNGKey(5)); W.append({k: np.asarray(v) for k, v in r.items()})
        en = 0.
        for i in (0, 1):
            tam, f = D.agac_farki(C[i], C[i + 2]); en = max(en, f); self.assertTrue(tam); self.assertLessEqual(f, TOL); self.assertEqual(set(L[i]), set(L[i + 2]))
            for k in L[i]: np.testing.assert_allclose(L[i][k].astype(float), L[i + 2][k].astype(float), atol=TOL, err_msg=k)
            for k in O[i]: np.testing.assert_allclose(O[i][k], O[i + 2][k], atol=TOL * 100, err_msg=k)
        self.assertEqual(set(W[0]) - set(W[1]), set())
        for k in W[0]: np.testing.assert_allclose(W[0][k].astype(float), W[1][k].astype(float), atol=TOL * 100, err_msg=k)
        # Yeni A: aynı başlangıçtan aynı oyun; yalnız minibatch sırası farklı.
        ay = dict(gec=jnp.float32(0.), kat=jnp.float32(0.), yard=jnp.float32(1.)); S2, q, V = e.blok_dizi(dict(S, m=jnp.zeros((8, 32), jnp.float32)), ay)
        for k in ("a", "obs", "lp", "bitti", "av"): np.testing.assert_allclose(np.asarray(V[k]).astype(float), L[0][k].astype(float), atol=max(TOL, 1e-5), err_msg=k)
        for k in ("bellek", "dunya", "obs", "gecici", "anahtar"): tam, f = D.agac_farki({k: D.numpyye(e, S2)[k]}, {k: C[0][k]}); self.assertTrue(tam, k); self.assertLessEqual(f, TOL)
        self.assertEqual(int(S2["adam"]["t"]), 279952 + 8); self.assertGreater(max(np.abs(np.asarray(S2["par"][k]) - C[0]["par"][k]).max() for k in C[0]["par"]), 0.)
        kp = jax.random.split(S["anahtar"], 3)[2]; sira = np.concatenate([np.asarray(jax.random.permutation(k, 8)).reshape(4, -1) for k in jax.random.split(kp, 2)]); p, ad = S["par"], S["adam"]
        duz_ = lambda x: x.reshape((-1,) + x.shape[2:])
        for i in sira:                                  # 4E'nin özgün kayıp ve Adam işlevleri, aynı dünya dizileri satırlara açılarak
            x = {k: duz_(V[k][:, jnp.asarray(i)]) for k in ("obs", "gecici", "a", "lp", "av", "getiri", "y", "gecerli")}; (_, _), g = jax.value_and_grad(e.kayip, has_aux=True)(p, S["bellek"], x, jnp.ones(3, jnp.float32)); p, ad, _ = e.adam(p, ad, g)
        tam, f = D.agac_farki(D.numpyye(e, dict(p=p, a=ad)), D.numpyye(e, dict(p=S2["par"], a=S2["adam"]))); self.assertTrue(tam); self.assertLessEqual(f, max(TOL, 1e-5))
        print(f"\n  4E çekirdeği ve gerçek tam kayıt: tam sayılar aynı, en büyük fark {en:.1e}; {len(W[0])} ölçüm alanı aynı; yeni A sıra sabitken 4E PPO'suyla en büyük fark {f:.1e}")

    def test_ek_alanlar_acik_kapali(self):
        a, b = M.blok(K0), M.blok_iz(K0); tam, en = D.agac_farki(D.numpyye(M, a[0]), D.numpyye(M, b[0])); self.assertTrue(tam); self.assertLessEqual(en, TOL)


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

    def test_en_iyi_bag(self):
        G = np.array([[[1, 0], [3, 1], [2, 5]], [[1, 2], [4, 6], [4, 3]], [[0, 0], [0, 0], [0, 0]]], float); self.assertEqual(D.en_iyi(G[:, :, 0]).tolist(), [[False, True, False], [False, True, True], [True, True, True]])

    def test_ayrilmis_anlarda_olcek_disaridan_gelir(self):
        G = np.random.default_rng(1).normal(size=(9, 3, 2)); z, d, s = D.karsilastir(G, self.P, 2.); self.assertEqual(s, 2.); np.testing.assert_allclose(z, np.clip(d / 2, -2, 2), rtol=1e-6); self.assertNotEqual(D.karsilastir(G, self.P)[2], 2.)


class Mimari(unittest.TestCase):
    def setUp(self): self.g = D.genislet(M, S0["par"]); self.o, self.c = S0["obs"], S0["gecici"]

    def test_parametre_sayisi_ve_baslangic_esitligi(self):
        self.assertEqual((D.mimari_adi(S0["par"]), D.mimari_adi(self.g)), ("mevcut-97618", "genis-99954")); u = np.asarray(self.g["yol_u"], float); np.testing.assert_allclose(u.T @ u, np.eye(16), atol=1e-5); self.assertFalse(np.asarray(self.g["yol_b"]).any() or np.asarray(self.g["yol_v"]).any()); m = jnp.asarray(np.random.default_rng(1).normal(size=(A["N"], 128)).astype(np.float32))
        for y in (0, 1):
            for kol in D.GENIS:
                for k in ("lp", "deger", "risk"): np.testing.assert_allclose(atol=TOL, actual=np.asarray(X.cikar(self.g, S0["bellek"], X.maske(kol, yeni=y), self.o, self.c, m)[k]), desired=np.asarray(X.cikar(S0["par"], S0["bellek"], X.maske("A", yeni=y), self.o, self.c, m)[k]))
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
        h = D.temiz_paket(self.g, TOHUM, {}); par, m, _ = D.temiz_ac(h); self.assertEqual(m["mimari"], "genis-99954"); self.assertTrue(D.sablona_uyar(M, D.daralt(par))); self.assertFalse(D.sablona_uyar(M, par))       # Aşama I ağırlığı Aşama II paketi sayılmaz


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


class SuTakibi(unittest.TestCase):
    """Yalnız ölçümde kullanılan görünürlük ve 32 adımlık kriz sayımı; elle kurulmuş diziler."""
    def yurut(self, su, olum=None, sure=None, gorunur=None, icme=(), hepsi=False):
        """su: T+1 değer. Dönüş: sıfırdan farklı sayaçlar."""
        n = len(su) - 1; k = M.kriz_bos(1); yas = jnp.asarray(np.array([-1])); say = {}; gor = gorunur or [False] * (n + 1); d = lambda v: jnp.asarray(np.array([[9, 9, v, 9]]))
        for t in range(n):
            yas, _ = M.su_yasi(yas, jnp.asarray(np.array([gor[t]]))); g = M.su_yasi(yas, jnp.asarray(np.array([gor[t + 1]])))[1]
            k, s = M.kriz_adim(k, d(su[t]), d(su[t + 1]), jnp.asarray(np.array([t == olum])), jnp.asarray(np.array([t == sure])), g, jnp.asarray(np.array([t in icme])))
            for a, v in s.items():
                if bool(np.asarray(v)[0]) and (hepsi or not a.startswith(("kriz_ilk", "kriz_icme"))): say[a] = say.get(a, 0) + 1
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

    def test_ilk_kriz_ve_icme_ayri(self):
        """İlk kriz ile sonrakiler ve içme ile toparlanma ayrı sayılır; kriz dışındaki içme sayılmaz."""
        f = lambda *a, **k: self.yurut(*a, hepsi=True, **k)[0]
        self.assertEqual(f([4, 3, 4, 3, 4], icme=(1, 3)), {"kriz_su_hic_basari": 2, "kriz_ilk_hic_basari": 1, "kriz_icme_hic": 2}); self.assertEqual(f([4, 3, 2, 3, 2, 1], olum=4, icme=(2,)), {"kriz_su_hic_olum": 1, "kriz_ilk_hic_olum": 1, "kriz_icme_hic": 1})
        self.assertEqual(f([5, 4, 3, 4], icme=(0,)), {"kriz_su_hic_basari": 1, "kriz_ilk_hic_basari": 1}); self.assertEqual(f([4, 3], olum=0), {"kriz_su_hic_olum": 1, "kriz_ilk_hic_olum": 1}); self.assertEqual(f([4, 3, 4, 3], olum=2), {"kriz_su_hic_basari": 1, "kriz_ilk_hic_basari": 1, "kriz_su_hic_olum": 1})


class KaynakDenetimi(Ortam):
    def reddet(self, tur=D.DersHatasi, **k):
        self.ana = self.anlik()
        with self.assertRaises(tur): self.yurut(**k)
        self.assertFalse((self.kok / "Ders4F").exists())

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
            if ad == "p1/1/A/0": (self.kok / "son.npz").write_bytes(b"yeni ogrenci")
        with self.assertRaises(D.Cakisma): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_eski_ders_klasoru_degisirse_durur(self):
        def kanca(ad):
            if ad == "p1/1/A/0": (self.kok / "Ders4E" / "eski" / "TAMAM.json").write_bytes(b"baska")
        with self.assertRaisesRegex(D.Cakisma, "4A–4E"): self.yurut(kanca=kanca)
        self.assertFalse((self.yol / "TAMAM.json").exists()); self.ana = self.anlik()

    def test_dunya_cakismasi_durdurur(self):
        for a, b in (("panel2_2", "panel1_1"), ("egitim_3", "egitim_1"), ("ortak_1", "oz_1")):
            with unittest.mock.patch.dict(D.ANAHTAR, {a: D.ANAHTAR[b]}):
                with self.assertRaisesRegex(D.DersHatasi, "çakışması", msg=a): D.dunyalari_denetle(M, S0, PLAN)
        g = D.dunyalari_denetle(M, S0, PLAN)["kimlikler"]; self.assertEqual(set(g), {"prova", "tani_ppo", "genel", *(f"{a}_{r}" for r in range(1, 5) for a in ("panel1", "panel2", "egitim", "ortak", "oz"))}); self.assertEqual({len(v) for k, v in g.items() if k != "prova"}, {4})


def buyuk_v(p, tohum=1, kat=.5):
    """Küçük V'nin arkasına saklanmayan sınama ağı."""
    return dict(p, yv_w=p["yv_w"] + jnp.asarray(np.random.default_rng(tohum).normal(0, kat, (D.DURUM, 17)).astype(np.float32)))


AY = lambda g=1., k=.1, y=1.: dict(gec=jnp.float32(g), kat=jnp.float32(k), yard=jnp.float32(y))
VERI = lambda: ("obs", "gecici", "a", "lp", "bitti", "av", "getiri", "y", "gecerli", *(f"{a}{h}" for h in D.TAHMIN_UFUK for a in "dsog"))


def olumcul(S, dunya=1, can=1):
    """Bir dünyayı birkaç adımda ihtiyaçtan ölecek hâle getirir; gerçek oyun kuralıyla ölür ve yeniden doğar."""
    d = S["dunya"]; f = lambda x, q: jnp.asarray(np.where(np.arange(A["N"]) == dunya, q, np.asarray(x)).astype(np.asarray(x).dtype))
    d = d.replace(player_health=f(d.player_health, can), player_food=f(d.player_food, 0), player_drink=f(d.player_drink, 0), player_energy=f(d.player_energy, 0), player_recover=f(d.player_recover, -13.)); return dict(S, dunya=d, obs=jax.vmap(M.env.get_obs)(d))


class KapiliYol(unittest.TestCase):
    """Öğrenilen kısa süreli durumun matematiği, başlangıcı ve yalıtımı."""
    @classmethod
    def setUpClass(c):
        c.S = {k: D.akis_baslat(M, K0, 1, k) for k in D.KOLLAR}; c.p = c.S["E"]["par"]; c.g = buyuk_v(c.p); c.o, c.c = S0["obs"], jnp.asarray(np.random.default_rng(3).normal(size=(A["N"], 21)).astype(np.float32)); c.m = jnp.asarray(np.random.default_rng(4).uniform(-.9, .9, (A["N"], D.DURUM)).astype(np.float32))

    def L(self, p, m, kol="E", B=None, **k): return np.asarray(M.tek_karar(p, S0["bellek"] if B is None else B, X.maske(kol, yeni=k.pop("yeni", 1), **k), self.o, self.c, m)["logit"])

    def test_parametre_sayisi_ve_ilk_degerler(self):
        asil = D.TAHMIN_UFUK
        try: D.TAHMIN_UFUK = GERCEK_UFUK; y = {k: np.asarray(v, float) for k, v in D.kapi_baslangici(M, 1).items()}
        finally: D.TAHMIN_UFUK = asil
        self.assertEqual(sum(v.size for v in y.values()), 24170); self.assertEqual(sum(v.size for v in y.values()) + sum(np.size(v) for v in K0["par"].values()), 121788); self.assertEqual(set(y), set(D.KAPI_PAR)); self.assertEqual((y["yv_w"].shape, y["yp_w"].shape), ((32, 17), (32, 10)))
        for k in ("yz_w", "yr_w", "yc_w", "yo_w"): self.assertEqual(y[k].shape, (181, 32)); np.testing.assert_allclose(y[k].T @ y[k], np.eye(32), atol=1e-5)
        self.assertEqual(len({y[k].tobytes() for k in ("yz_w", "yr_w", "yc_w", "yo_w")}), 4); np.testing.assert_allclose(y["yp_w"].T @ y["yp_w"], .01 * np.eye(10), atol=1e-6); self.assertTrue((y["yz_b"] == -1).all()); self.assertFalse(any(y[k].any() for k in ("yr_b", "yc_b", "yo_b", "yv_w", "yp_b")))

    def test_baslangicta_ayni_eylem_deger_risk_ve_yeni_tensorler(self):
        kim = {k: D.agirlik_id({q: v for q, v in self.S[k]["par"].items() if q in D.KAPI_PAR}) for k in "BCDE"}; self.assertEqual(len(set(kim.values())), 1); self.assertEqual({D.ortak_baslangic_ozeti(s) for s in self.S.values()}.__len__(), 1)
        a = X.cikar(K0["par"], K0["bellek"], X.maske("A", yeni=1), self.o, self.c, None)
        for kol in "BCDE":
            q = M.tek_karar(self.S[kol]["par"], K0["bellek"], X.maske(kol, yeni=1), self.o, self.c, self.m)
            for x, y in (("lp", "lp"), ("deger", "deger"), ("risk", "risk")): np.testing.assert_allclose(np.asarray(q[x]), np.asarray(a[y]), atol=TOL, err_msg=kol)
        y = [D.akis_baslat(M, K0, r, "E") for r in (1, 2)]; self.assertNotEqual(D.agirlik_id(D.kapi_baslangici(M, 1)), D.agirlik_id(D.kapi_baslangici(M, 2))); self.assertNotEqual(D.agac_ozeti({"d": y[0]["dunya"]}), D.agac_ozeti({"d": y[1]["dunya"]})); self.assertFalse(np.array_equal(np.asarray(y[0]["anahtar"]), np.asarray(y[1]["anahtar"])))
        s = self.S["E"]; self.assertEqual(int(s["adam"]["t"]), int(K0["adam"]["t"])); self.assertEqual(D.agac_ozeti(s["bellek"]), D.agac_ozeti(K0["bellek"])); self.assertFalse(np.asarray(s["m"]).any() or np.asarray(s["gecici"]).any() or np.asarray(s["bol"]["uzunluk"]).any())
        for k in ("m", "v"):
            for q in K0["par"]: np.testing.assert_array_equal(np.asarray(s["adam"][k][q]), np.asarray(K0["adam"][k][q]))
            for q in D.KAPI_PAR: self.assertFalse(np.asarray(s["adam"][k][q]).any())

    def test_hucre_bagimsiz_hesapla_ayni(self):
        r = np.random.default_rng(0); T = 9; x, g = r.normal(size=(T, 3, 128)).astype(np.float32), r.normal(size=(T, 3, 21)).astype(np.float32); b = r.random((T, 3)) < .25; b[3, 1] = True; m0 = r.uniform(-1, 1, (3, 32)).astype(np.float32)
        for gec in (0., 1.):
            mm, kat, tah = D.hucre_bagimsiz(self.g, x, g, b, m0, gec); m = jnp.asarray(m0)
            for t in range(T):
                np.testing.assert_allclose(np.asarray(m), mm[t], atol=2e-6); m2, bb, z, o = M.hucre(self.g, jnp.asarray(x[t]), jnp.asarray(g[t]), m, jnp.float32(gec)); np.testing.assert_allclose(np.asarray(bb @ self.g["yv_w"]), kat[t], atol=1e-5); np.testing.assert_allclose(np.asarray(bb @ self.g["yp_w"] + self.g["yp_b"]), tah[t], atol=1e-5)
                self.assertTrue(((np.asarray(z) > 0) & (np.asarray(z) < 1) & (np.asarray(o) > 0) & (np.asarray(o) < 1)).all()); m = jnp.asarray(np.asarray(m2) * (1 - b[t].astype(np.float32))[:, None])

    def test_gecmis_yalnizca_D_ve_E_de_etkili(self):
        """Aynı güncel gözleme farklı geçmiş: D/E'de sentetik ağırlıkla karar değişebilir, B/C'de hiçbir geçmiş çıktıyı değiştiremez."""
        cop = [self.m, self.m * 0, -self.m[::-1], self.m * 1000 + 7]
        for kol in "BC":
            for q in cop[1:]: np.testing.assert_array_equal(self.L(self.g, cop[0], kol), self.L(self.g, q, kol))
        for kol in "DE": self.assertGreater(np.abs(self.L(self.g, cop[0], kol) - self.L(self.g, cop[1], kol)).max(), 1e-2)
        v = np.zeros((32, 17), np.float32); v[0, 3], v[0, 8] = 400, -400; w = np.array(self.p["yz_b"]); w[0] = -30.; p = dict(self.p, yz_b=jnp.asarray(w), yv_w=jnp.asarray(v)); m = lambda s: jnp.asarray(np.where(np.arange(32) == 0, s, 0.)[None].repeat(A["N"], 0).astype(np.float32))       # yapay: 0. birim eskiyi tutar
        self.assertEqual((set(self.L(p, m(.9)).argmax(1)), set(self.L(p, m(-.9)).argmax(1))), ({3}, {8})); np.testing.assert_array_equal(self.L(p, m(.9), gecmis=0), self.L(p, m(-.9), gecmis=0))

    def test_gecmis_yol_ve_yuva_anahtarlari_karismaz(self):
        kap, yolsuz, acik = self.L(self.g, self.m, gecmis=0), self.L(self.g, self.m, yol=0), self.L(self.g, self.m); self.assertGreater(np.abs(kap - yolsuz).max(), 1e-3); self.assertGreater(np.abs(acik - kap).max(), 1e-3)       # m'yi sıfırlamak yolu kapatmak değildir
        np.testing.assert_allclose(yolsuz, np.asarray(X.cikar(K0["par"], S0["bellek"], X.maske("A", yeni=1), self.o, self.c, None)["logit"]), atol=TOL); np.testing.assert_array_equal(acik, self.L(self.g, self.m))          # açık → kapalı → açık
        bos = D.bos_bellek(M); np.testing.assert_allclose(self.L(self.g, self.m, B=bos), self.L(self.g, self.m, yeni=0), atol=1e-5); self.assertGreater(np.abs(self.L(self.g, self.m, B=bos) - acik).max(), 1e-3); self.assertGreater(np.abs(self.L(self.g, self.m, B=bos, gecmis=0) - self.L(self.g, self.m, B=bos)).max(), 1e-3)
        self.assertEqual({d: (k, D.kol_maske(k, yeni=1, yol=y, gecmis=g), b) for d, (k, y, g, b) in D.DURUMLAR.items()}, dict(A=("A", (1, 1, 1, 1, 0), True), B=("B", (1, 1, 1, 1, 0), True), C=("C", (1, 1, 1, 1, 0), True), D=("D", (1, 1, 1, 1, 1), True), E=("E", (1, 1, 1, 1, 1), True), E_gecmissiz=("E", (1, 1, 1, 1, 0), True), E_yuvasiz=("E", (1, 1, 1, 1, 1), False), E_ikisiz=("E", (1, 1, 1, 1, 0), False), E_yolsuz=("E", (1, 1, 1, 0, 1), True), A_yuvasiz=("A", (1, 1, 1, 1, 0), False)))

    def test_deger_risk_ve_tahmin_karardan_ayri(self):
        """Değer ve risk eski x'i okur. Tahmin başlığı kararı doğrudan etkilemez."""
        a, b = [M.tek_karar(q, S0["bellek"], X.maske("E", yeni=1), self.o, self.c, self.m) for q in (self.g, dict(self.g, yp_w=self.g["yp_w"] + 5., yp_b=self.g["yp_b"] - 3.))]
        for k in ("logit", "deger", "risk", "m"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(b[k]))
        self.assertGreater(np.abs(np.asarray(a["tahmin"]) - np.asarray(b["tahmin"])).max(), .1); c = M.tek_karar(self.g, S0["bellek"], X.maske("E", yeni=1), self.o, self.c, -self.m)
        for k in ("deger", "risk"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(c[k]))


class Gelecek(unittest.TestCase):
    """8 ve 32 adım etiketleri; elle kurulmuş diziler."""
    def et(self, T, olum=(), sure=(), q=None, N=1, uf=(8, 32)):
        ol, su = np.zeros((T, N), bool), np.zeros((T, N), bool)
        for t, n in olum: ol[t, n] = True
        for t, n in sure: su[t, n] = True
        q = np.random.default_rng(0).random((T, N, 4)).astype(np.float32) if q is None else q; q2 = np.random.default_rng(1).random((T, N, 4)).astype(np.float32); asil = D.TAHMIN_UFUK
        try: D.TAHMIN_UFUK = uf; e = D.motor_kur(A, TA)
        finally: D.TAHMIN_UFUK = asil
        y = {k: np.asarray(v) for k, v in e.gelecek(*[jnp.asarray(v) for v in (q, q2, ol | su, ol)]).items()}
        for h in uf:
            d, s, o, g = D.gelecek_bagimsiz(q, q2, ol | su, ol, h); np.testing.assert_allclose(y[f"d{h}"], d, atol=1e-6)
            for a, b in zip("sog", (s, o, g)): np.testing.assert_array_equal(y[f"{a}{h}"], b, err_msg=f"{a}{h}")
        return y, q, q2

    def test_elle_sekiz_ve_otuziki(self):
        y, q, q2 = self.et(40); self.assertEqual((int(y["s8"].sum()), int(y["s32"].sum()), int(y["g32"].sum())), (33, 9, 9)); np.testing.assert_allclose(y["d8"][0, 0], q2[7, 0] - q[0, 0], atol=1e-6); np.testing.assert_allclose(y["d32"][8, 0], q2[39, 0] - q[8, 0], atol=1e-6); self.assertFalse(y["d32"][9:].any() or y["o8"].any())

    def test_tam_ufukta_ve_erken_olum(self):
        y, *_ = self.et(40, olum=[(20, 0)]); s, o, g = [y[k][:, 0] for k in ("s8", "o8", "g8")]; self.assertEqual(np.flatnonzero(o).tolist(), list(range(13, 21))); self.assertTrue(s[12] and not s[13]); self.assertTrue(g[:33].all()); self.assertFalse(g[33:].any()); self.assertTrue(s[21])       # 13: ölüm tam 8. geçişte; 21 yeni bölüm
        self.assertEqual(np.flatnonzero(y["o32"][:, 0]).tolist(), list(range(21))); self.assertFalse(y["s32"].any())
        y, *_ = self.et(40, olum=[(38, 0)]); self.assertTrue(y["g32"][7:39, 0].all()); self.assertTrue(y["o32"][38, 0]); self.assertFalse(y["g32"][39, 0]); self.assertTrue(y["g8"][36, 0] and y["o8"][36, 0])       # blok sonuna k adım kalmasa da görülen ölüm bilinir

    def test_erken_sure_siniri_ve_tam_ufukta_sure(self):
        y, q, q2 = self.et(40, sure=[(20, 0)]); g, s = y["g8"][:, 0], y["s8"][:, 0]; self.assertTrue(s[13]); np.testing.assert_allclose(y["d8"][13, 0], q2[20, 0] - q[13, 0], atol=1e-6)       # sıfırlama öncesi gözlem
        self.assertFalse(g[14:21].any()); self.assertTrue(s[21:33].all()); self.assertFalse(y["o8"].any())

    def test_yeni_dogum_ve_dunyalar_arasi_sizinti_yok(self):
        a, *_ = self.et(40, olum=[(10, 0)], N=2); b, *_ = self.et(40, olum=[(10, 0), (25, 1)], N=2)
        for k in a: np.testing.assert_array_equal(a[k][:, 0], b[k][:, 0])
        self.assertTrue(a["s8"][11, 0]); self.assertFalse(a["s8"][3:11, 0].any()); self.assertTrue(a["g8"][:33, 1].all())

    def test_bos_maske_kayip_ve_elle_deger(self):
        y, *_ = self.et(4); self.assertFalse(y["g8"].any() or y["s8"].any())
        z = {k: jnp.asarray(np.repeat(np.zeros((1, 1, 4) if k == "d" else (1, 1), np.float32 if k == "d" else bool), 5, 0)) for k in "dsog"}; bos = {f"{k}{h}": v for h in D.TAHMIN_UFUK for k, v in z.items()}; t = jnp.asarray(np.random.default_rng(0).normal(size=(5, 10)).astype(np.float32)); k, o = M.tahmin_kaybi(t, bos); self.assertEqual(float(k), 0.); self.assertEqual([float(o[f"bos_terim{h}"]) for h in D.TAHMIN_UFUK], [2., 2.])
        h1, h2 = D.TAHMIN_UFUK; e = dict(bos, **{f"s{h1}": jnp.asarray(np.array([[1], [0], [1], [0], [0]], bool)), f"g{h1}": jnp.asarray(np.array([[1], [1], [1], [0], [0]], bool)), f"o{h1}": jnp.asarray(np.array([[0], [1], [0], [0], [0]], bool)), f"d{h1}": jnp.asarray(np.full((5, 1, 4), .25, np.float32))})
        T = np.asarray(t, float); kare = np.square(np.tanh(T[[0, 2], :4]) - .25).mean(); p = 1 / (1 + np.exp(-T[:3, 4])); bce = -np.log([1 - p[0], p[1], 1 - p[2]]).mean(); self.assertAlmostEqual(float(M.tahmin_kaybi(t, e)[0]), (.5 * kare + .5 * bce) / 2, places=5)

    def test_normalizasyon_gercek_sinirlar(self):
        o = np.zeros((3, 1345), np.float32); o[:, D.IHTIYAC] = np.array([[9, 9, 9, 9], [0, 3, 4, 5], [9, 0, 9, 1]]) / 10; np.testing.assert_allclose(np.asarray(M.gercek_q(jnp.asarray(o))), np.array([[1, 1, 1, 1], [0, 3 / 9, 4 / 9, 5 / 9], [1, 0, 1, 1 / 9]]), atol=1e-6)
        np.testing.assert_allclose(np.asarray(M.gercek_q(S0["obs"])), np.asarray(M.doluluk(S0["dunya"])), atol=1e-6)


class Dizi(unittest.TestCase):
    """Dizi eğitimi: oyunla denklik, gradyanlar ve bilerek bozulmuş örnekler."""
    @classmethod
    def setUpClass(c):
        s = D.akis_baslat(M, K0, 1, "E"); c.S = olumcul(dict(s, par=buyuk_v(s["par"]), m=jnp.asarray(np.random.default_rng(2).uniform(-.5, .5, (A["N"], D.DURUM)).astype(np.float32)))); c.S2, c.o, c.V = M.blok_dizi(c.S, AY()); c.x = {k: c.V[k] for k in VERI()}

    def oran(self, V=None, m0=None, kol="E", p=None):
        V = self.V if V is None else V; c = M.dizi_ileri(self.S["par"] if p is None else p, self.S["bellek"], X.maske(kol, yeni=1), V["obs"], V["gecici"], self.S["m"] if m0 is None else m0, V["bitti"])
        lp = np.asarray(jax.nn.log_softmax(c["logit"])); return float(np.abs(lp[np.arange(len(lp)), np.asarray(V["a"]).ravel()] - np.asarray(V["lp"]).ravel()).max())

    def test_tek_tek_ve_toplu_ayni_ilk_oran_bir(self):
        self.assertTrue(np.asarray(self.V["bitti"])[:, 1].any()); self.assertLess(self.oran(), 1e-4); d = {k: float(v) for k, v in self.o["denk"].items()}; self.assertLess(max(d.values()), 1e-4); m = self.S["m"]                # dizi, blok ortasında gerçek ölüm içerir
        for t in range(A["T"]):
            np.testing.assert_allclose(np.asarray(m), np.asarray(self.V["m"])[t], atol=1e-5); q = M.tek_karar(self.S["par"], self.S["bellek"], X.maske("E", yeni=1), self.V["obs"][t], self.V["gecici"][t], m); np.testing.assert_allclose(np.take_along_axis(np.asarray(q["lp"]), np.asarray(self.V["a"])[t][:, None], 1)[:, 0], np.asarray(self.V["lp"])[t], atol=1e-4); m = q["m"] * (1 - self.V["bitti"][t].astype(jnp.float32))[:, None]
        np.testing.assert_allclose(np.asarray(m), np.asarray(self.S2["m"]), atol=1e-5)

    def test_bilerek_bozulan_ornekler_yakalanir(self):
        V, bit = self.V, np.asarray(self.V["bitti"]); j = jnp.asarray(np.random.default_rng(1).permutation(A["T"]))
        self.assertGreater(self.oran(m0=self.S["m"][::-1]), 1e-3)                                                          # başka dünyanın geçmişi
        kay = {k: jnp.concatenate([V[k][1:], V[k][:1]], 0) for k in ("obs", "gecici")}; self.assertGreater(self.oran(dict(V, **kay)), 1e-3)          # t yerine t+1
        self.assertGreater(self.oran({k: V[k][j] for k in ("obs", "gecici", "a", "lp", "bitti")}), 1e-3)                       # zaman satırlarını karıştırmak
        self.assertGreater(self.oran(dict(V, bitti=jnp.zeros_like(V["bitti"]))), 1e-4)                                          # ölümden sonra taşınan durum
        self.assertGreater(self.oran(kol="C"), 1e-3); self.assertTrue(bit.any())
        asil = M.blok_dizi
        def boz(S, ay): r = asil(S, ay); return r[0], dict(r[1], denk=dict(r[1]["denk"], oran=np.float32(.02))), r[2]
        try:
            M.blok_dizi = boz
            with self.assertRaisesRegex(D.DersHatasi, "yeniden üretemedi"): D.akis_egit(M, D.akis_baslat(M, K0, 1, "E"), "E", 0, 1)
        finally: M.blok_dizi = asil

    def test_gelecek_kare_dunya_ve_bolum_sizintisi_yok(self):
        f = lambda V, m0=None: {k: np.asarray(v).reshape((A["T"], A["N"], -1)) for k, v in M.dizi_ileri(self.S["par"], self.S["bellek"], X.maske("E", yeni=1), V["obs"], V["gecici"], self.S["m"] if m0 is None else m0, V["bitti"]).items() if k in ("logit", "m_once", "m_sonra")}; a = f(self.V)
        o = np.array(self.V["obs"]); o[5:] = 0; b = f(dict(self.V, obs=jnp.asarray(o))); np.testing.assert_array_equal(a["logit"][:5], b["logit"][:5]); self.assertGreater(np.abs(a["logit"][5:] - b["logit"][5:]).max(), 0)
        o = np.array(self.V["obs"]); o[:, 3] = 0; b = f(dict(self.V, obs=jnp.asarray(o))); np.testing.assert_allclose(a["m_sonra"][:, :3], b["m_sonra"][:, :3], atol=1e-6); self.assertGreater(np.abs(a["m_sonra"][:, 3] - b["m_sonra"][:, 3]).max(), 1e-3)
        t = int(np.flatnonzero(np.asarray(self.V["bitti"])[:, 1])[0]); self.assertLess(t, A["T"] - 1); m0 = np.array(self.S["m"]); m0[1] = .7; b = f(self.V, jnp.asarray(m0)); self.assertFalse(a["m_once"][t + 1, 1].any()); np.testing.assert_array_equal(a["logit"][t + 1:, 1], b["logit"][t + 1:, 1]); self.assertGreater(np.abs(a["logit"][:t + 1, 1] - b["logit"][:t + 1, 1]).max(), 1e-4)

    def test_gradyan_bolum_ve_blok_sinirinda_kesik(self):
        """İkinci bölümün kaybı birinci bölümün girdisinden gradyan almaz; m0'a gradyan gitmez; aynı bölümde geçmişe gradyan gider."""
        V, w = self.V, X.maske("E", yeni=1); t = int(np.flatnonzero(np.asarray(V["bitti"])[:, 1])[0])
        def g(bas, son, dunya, kap=False):
            m_ = np.zeros((A["T"], A["N"]), np.float32); m_[bas:son, dunya] = 1
            def f(p): c = M.dizi_ileri(p["ag"], self.S["bellek"], w if not kap else X.maske("B", yeni=1), V["obs"], V["gecici"], p["m0"], V["bitti"]); return (jnp.square(c["logit"]).sum(-1).reshape(A["T"], A["N"]) * jnp.asarray(m_)).sum(), c["v"]
            return jax.value_and_grad(f, has_aux=True)(dict(ag=self.S["par"], m0=self.S["m"]))[1]
        self.assertFalse(np.asarray(g(0, A["T"], 0)["m0"]).any())                                                                # blok sınırı: değer taşınır, gradyan taşınmaz
        # Son adımın kaybı, geçmişi açıkken kapalı hâlden farklı gradyan üretir: BPTT gerçekten geriye gidiyor.
        a, b = [np.asarray(g(A["T"] - 1, A["T"], 0, kap=q)["ag"]["yz_w"]) for q in (False, True)]; self.assertGreater(np.abs(a - b).max(), 1e-6)
        def tek(sil):
            """Bölüm sonrasındaki ilk adımın gradyanı, önceki bölümün gözlemlerine bağlı olmamalı."""
            o = np.array(V["obs"]); o[:t + 1, 1] = 0 if sil else o[:t + 1, 1]; m_ = np.zeros((A["T"], A["N"]), np.float32); m_[t + 1, 1] = 1
            def f(p): c = M.dizi_ileri(p, self.S["bellek"], w, jnp.asarray(o), V["gecici"], self.S["m"], V["bitti"]); return (jnp.square(c["logit"]).sum(-1).reshape(A["T"], A["N"]) * jnp.asarray(m_)).sum(), c["v"]
            return np.asarray(jax.value_and_grad(f, has_aux=True)(self.S["par"])[1]["yz_w"])
        np.testing.assert_allclose(tek(False), tek(True), atol=1e-7)

    def test_analitik_gradyan_sonlu_farkla_uyusur(self):
        i = jnp.asarray(np.array([0, 1])); x = {k: v[:, i] for k, v in self.x.items()}; w = X.maske("E", yeni=1)
        for ad, kat in (("ppo", 0.), ("tahmin", 50.)):
            f = lambda p: M.kayip_dizi(p, self.S["bellek"], x, self.S["m"][i], w, jnp.float32(kat)); g = jax.value_and_grad(f, has_aux=True)(self.S["par"])[1]
            for k in D.KAPI_PAR:
                if ad == "ppo" and k in D.YARD_PAR: self.assertFalse(np.asarray(g[k]).any()); continue
                y = np.asarray(g[k], float); boy = np.sqrt((y ** 2).sum()); self.assertGreater(boy, 0, k); e = min(2e-2, 2e-2 / boy); d = lambda s: float(np.asarray(f(dict(self.S["par"], **{k: self.S["par"][k] + jnp.asarray((s * e * y / boy).astype(np.float32))}))[0])); say = (d(1) - d(-1)) / (2 * e); self.assertLess(abs(say - boy), .06 * boy + 2e-4, (ad, k, say, boy))

    def test_tahmin_kaybi_ana_aga_dokunmaz_davranis_kapilara_ulasir(self):
        g1, g2 = M.ayri_gradyan(self.S["par"], self.S["bellek"], self.x, self.S["m"], X.maske("E", yeni=1)); n = lambda g, k: float(np.abs(np.asarray(g[k])).max())
        self.assertEqual(max(n(g2, k) for k in K0["par"]), 0.); self.assertEqual(n(g2, "yv_w"), 0.); self.assertGreater(min(n(g2, k) for k in ("yz_w", "yr_w", "yc_w", "yo_w", "yp_w", "yp_b")), 0.); self.assertGreater(min(n(g1, k) for k in ("yz_w", "yr_w", "yc_w", "yo_w", "yv_w", "orta_w", "govde_w")), 0.); self.assertEqual(max(n(g1, k) for k in D.YARD_PAR), 0.)
        r = D.kayip_gradyanlari(M, X, self.S["par"], self.S["bellek"], self.V, "E"); self.assertIsNone(r["ana_ag"]["kosinus"]); self.assertIsNone(r["V"]["kosinus"]); self.assertTrue(-1 <= r["kapilar"]["kosinus"] <= 1); json.dumps(r, allow_nan=False)

    def test_ilk_gradyan_V_sonra_kapilar(self):
        s = D.akis_baslat(M, K0, 1, "D"); V = {k: self.V[k] for k in VERI()}; f = lambda p: jax.value_and_grad(M.kayip_dizi, has_aux=True)(p, s["bellek"], V, s["m"], X.maske("D", yeni=1), jnp.float32(0.))[1]; g = f(s["par"]); self.assertGreater(np.abs(np.asarray(g["yv_w"])).max(), 0); self.assertFalse(any(np.asarray(g[k]).any() for k in D.KAPI_PAR if k != "yv_w"))
        p, ad, _ = M.adam_dizi(s["par"], s["adam"], g, jnp.float32(1.)); g = f(p); self.assertGreater(min(np.abs(np.asarray(g[k])).max() for k in D.KAPI_PAR if k not in D.YARD_PAR), 0)

    def test_katsayi_sifirken_C_B_ve_E_D_ayni(self):
        for a, b, g in (("C", "B", 0.), ("E", "D", 1.)):
            s = D.akis_baslat(M, K0, 2, a); x, y = M.blok_dizi(s, AY(g, 0.))[0], M.blok_dizi(D.akis_baslat(M, K0, 2, b), D.egitim_ayari(M, b, 0))[0]; self.assertEqual(D.agac_ozeti(x), D.agac_ozeti(y)); z = M.blok_dizi(s, D.egitim_ayari(M, a, 0))[0]; self.assertNotEqual(D.agirlik_id(x["par"]), D.agirlik_id(z["par"]))
            for k in D.YARD_PAR: np.testing.assert_array_equal(np.asarray(x["par"][k]), np.asarray(s["par"][k]))          # B/D'de tahmin başlığı fiilen eğitilmez
        c, d = [M.blok_dizi(D.akis_baslat(M, K0, 2, k), D.egitim_ayari(M, k, 0))[0] for k in "BD"]; self.assertNotEqual(D.agirlik_id(c["par"]), D.agirlik_id(d["par"]))

    def test_iki_donem_sayaclar_ve_donuk_baslik(self):
        s = D.akis_baslat(M, K0, 1, "E"); t0, n = int(K0["adam"]["t"]), A["MINI"] * A["GECIS"]; s1, say, seri, _ = D.akis_egit(M, s, "E", 0, 2); s2, *_ = D.akis_egit(M, s1, "E", 2, 3); f = lambda s: tuple(int(s["adam"][k]) for k in ("t", "t_yol", "t_yard")); self.assertEqual((f(s1), f(s2)), ((t0 + 2 * n, 2 * n, 2 * n), (t0 + 3 * n, 3 * n, 2 * n)))
        for k in D.YARD_PAR:
            np.testing.assert_array_equal(np.asarray(s1["par"][k]), np.asarray(s2["par"][k]))
            for q in "mv": np.testing.assert_array_equal(np.asarray(s1["adam"][q][k]), np.asarray(s2["adam"][q][k])); self.assertTrue(np.asarray(s1["adam"][q][k]).any())
        for k in ("yz_w", "yc_w", "yv_w"): self.assertGreater(np.abs(np.asarray(s1["par"][k]) - np.asarray(s2["par"][k])).max(), 0)
        self.assertEqual([float(D.egitim_ayari(M, k, i)["kat"]) for k in "ABCDE" for i in (0, 2)], [0, 0, 0, 0, float(np.float32(.1)), 0, 0, 0, float(np.float32(.1)), 0]); self.assertEqual((say["gecis"], len(seri)), (2 * A["N"] * A["T"], 2)); D.adam_denetle(M, s1, "E", 2, t0)
        for boz in (dict(t=s1["adam"]["t"] + 1), dict(t_yol=s1["adam"]["t_yol"] - 1), dict(t_yard=s1["adam"]["t_yard"] + 1)):
            with self.assertRaisesRegex(D.BozukKayit, "Adam sayaçları"): D.adam_denetle(M, dict(s1, adam=dict(s1["adam"], **boz)), "E", 2, t0)

    def test_adam_yerel_sayac_ve_kirpma_elle(self):
        s = D.akis_baslat(M, K0, 1, "E"); p = s["par"]; ad = dict(s["adam"], t=jnp.asarray(279952, jnp.int32), m={k: v * 0 for k, v in s["adam"]["m"].items()}, v={k: v * 0 for k, v in s["adam"]["v"].items()}); g = {k: jnp.ones_like(v) * 1e-3 for k, v in p.items()}; q, y, o = M.adam_dizi(p, ad, g, jnp.float32(1.)); n = sum(np.size(v) for v in p.values()); e = 1e-3 * min(1, .5 / (1e-3 * np.sqrt(n)))
        for k in ("yc_w", "yp_w"): np.testing.assert_allclose(np.asarray(q[k]) - np.asarray(p[k]), -A["LR"] * e / (e + 1e-5), rtol=2e-2)
        self.assertGreater(np.abs(np.asarray(q["eylem_b"]) - np.asarray(p["eylem_b"])).max(), .99 * A["LR"] * .1 * e / (np.sqrt(.001) * e + 1e-5)); n0 = sum(np.size(v) for k, v in p.items() if k not in D.KAPI_PAR); self.assertAlmostEqual(float(o["olcek_eski"]), min(1, .5 / (1e-3 * np.sqrt(n0))), places=4); self.assertAlmostEqual(float(o["olcek"]), min(1, .5 / (1e-3 * np.sqrt(n))), places=4)       # yeni tensörler ortak kırpmayı da etkiler; ayrıca ölçülür

    def test_blok_sinirinda_deger_tasinir_uykuda_iz_guncellenir(self):
        a = self.S2; _, _, V2 = M.blok_dizi(a, AY()); np.testing.assert_array_equal(np.asarray(V2["m"])[0], np.asarray(a["m"])); self.assertTrue(np.asarray(a["m"])[0].any())
        s = D.akis_baslat(M, K0, 1, "E"); d = s["dunya"]; d = d.replace(is_sleeping=jnp.ones_like(d.is_sleeping), player_energy=jnp.full_like(d.player_energy, 2) if hasattr(jnp, "full_like") else d.player_energy * 0 + 2); s = dict(s, dunya=d, obs=jax.vmap(M.env.get_obs)(d)); _, _, V = M.blok_dizi(s, AY()); u, m = np.asarray(V["obs"])[:, :, 1344] > .5, np.asarray(V["m"]); self.assertTrue(u[:3].any(0).all()); self.assertTrue(all((m[t + 1, n] != m[t, n]).any() for t in range(2) for n in range(A["N"]) if u[t, n]))

    def test_minibatch_butun_diziler_ve_ayni_yuva(self):
        """Dünya indeksleri karışır, her dünya her turda bir kez; rollout ve eğitim aynı blok başı yuvaları kullanır; yazım sonradır."""
        kp = jax.random.split(self.S["anahtar"], 3)[2]
        for q in jax.random.split(kp, A["GECIS"]): self.assertEqual(sorted(np.asarray(jax.random.permutation(q, A["N"])).tolist()), list(range(A["N"])))
        B = dict(self.S["bellek"], sonuc=self.S["bellek"]["sonuc"][::-1] + 1.); c = M.dizi_ileri(self.S["par"], B, X.maske("E", yeni=1), self.V["obs"], self.V["gecici"], self.S["m"], self.V["bitti"]); lp = np.asarray(jax.nn.log_softmax(c["logit"])); self.assertGreater(np.abs(lp[np.arange(len(lp)), np.asarray(self.V["a"]).ravel()] - np.asarray(self.V["lp"]).ravel()).max(), 1e-3)

    def test_kollar_ve_akislar_rng_paylasmaz(self):
        a = {k: M.blok_dizi(D.akis_baslat(M, K0, 1, k), D.egitim_ayari(M, k, 0)) for k in "AE"}; np.testing.assert_array_equal(np.asarray(a["A"][0]["anahtar"]), np.asarray(a["E"][0]["anahtar"])); np.testing.assert_array_equal(np.asarray(a["A"][2]["a"]), np.asarray(a["E"][2]["a"]))       # V = 0: ilk blokta aynı oyun
        b = M.blok_dizi(D.akis_baslat(M, K0, 1, "A"), D.egitim_ayari(M, "A", 0)); self.assertEqual(D.agac_ozeti(a["A"][0]), D.agac_ozeti(b[0]))                                                   # yürütme sırası sonucu değiştirmez
        self.assertFalse(np.array_equal(np.asarray(M.blok_dizi(D.akis_baslat(M, K0, 2, "A"), D.egitim_ayari(M, "A", 0))[2]["obs"]), np.asarray(a["A"][2]["obs"])))


class Asama1(unittest.TestCase):
    """4E'nin yeniden kurulan aktarımı ve tanı ölçüleri."""
    @classmethod
    def setUpClass(c):
        c.t, c.oz, c.h = [], [], []; c.S, _ = D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], c.t, c.oz, c.h); c.b = D.tampon_birlestir(M, c.t); c.ham = {k: np.concatenate([x[k] for x in c.h]) for k in c.h[0]}
        c.kol = {k: D.aktar(M, X, D.genislet(M, c.S["par"]), k, D.kol_verisi(c.b, k))[0] for k in D.TANI_KOLLAR}; c.olcek = tuple(float(np.sqrt(np.mean([x[k] ** 2 for x in c.oz]))) for k in ("s_oyun", "s_ihtiyac")); c.g, c.goz, c.uygun = D.genelleme_ornekleri(M, X, c.S, c.olcek)

    def test_hedefler_ve_kol_verisi(self):
        o = D.tampon_ozetleri(self.b); self.assertEqual((o["B"], o["C"]), (o["D"], o["E"])); self.assertEqual(len({o[k] for k in "BCF"}), 3); D.hedef_sinamalari(M, X, self.b)
        for k in D.TANI_KOLLAR: self.assertEqual(set(D.kol_verisi(self.b, k)), {"obs", "gecici", "m", "hedef"})
        for k, v in (("ihtiyac", self.b["ters"]), ("ters", self.b["ihtiyac"]), ("oyun", self.b["duz"]), ("zN_ters", self.b["zN_ters"] * .5), ("z", self.b["zG"]), ("duz", self.b["oyun"])):
            with self.assertRaises(D.DersHatasi, msg=k): D.hedef_sinamalari(M, X, dict(self.b, **{k: v}))

    @unittest.skipUnless(TAM, "4E kodu verilmedi")
    def test_aktarim_4E_koduyla_ayni_agirligi_verir(self):
        E = sys.modules.get("d4e_t4") or modul("d4e_t4", DERS4E); m = E.motor_kur(A, TA); m.PLAN = dict(E.PLAN, **{k: PLAN[k] for k in ("ORTAK", "SON", "ORNEK", "DAL_UFUK", "DAL_GRUP", "MB", "YGECIS")}); x = E.arac_kur(m); g = E.genislet(m, self.S["par"]); self.assertEqual(E.agirlik_id(g), D.agirlik_id(D.genislet(M, self.S["par"])))
        for k in D.TANI_KOLLAR: p, q = E.aktar(m, x, g, k, E.kol_verisi(self.b, k)); tam, en = D.agac_farki(D.numpyye(M, p), D.numpyye(M, self.kol[k])); self.assertTrue(tam); self.assertLessEqual(en, TOL, k)

    def test_yalniz_izinli_agirliklar_ve_silme(self):
        g = D.genislet(M, self.S["par"])
        for k in D.TANI_KOLLAR: D.donuk_denetimi(X, g, self.kol[k])
        with self.assertRaises(D.DersHatasi): D.donuk_denetimi(X, g, dict(self.kol["E"], deger_b=self.kol["E"]["deger_b"] + 1))
        q = (self.b["obs"], self.b["gecici"], self.b["m"]); s = D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, A=self.S["par"]), *q); self.assertEqual((s["kapali_yol_sizinti"], s["kapali_gecmis_sizinti"], s["sifir_gecmis_farki"], s["bos_bellekte_okuma_agirligi"]), (0, 0, 0, 0))
        with self.assertRaises(D.DersHatasi): D.silme_sinamalari(M, X, self.S["par"], self.S["bellek"], dict(self.kol, A=self.S["par"], E=dict(self.kol["E"], govde_b=self.kol["E"]["govde_b"] + .01)), *q)

    def test_ayrilmis_panel_ayri_anahtar_ve_egitim_olcegi(self):
        self.assertEqual(len(self.g["obs"]), PLAN["ORNEK"]); self.assertEqual((self.goz["s_oyun"], self.goz["s_ihtiyac"]), self.olcek); self.assertGreaterEqual(self.uygun, PLAN["ORNEK"]); a, b = [np.asarray(q["obs"]) for q in (self.g, self.b)]; self.assertFalse(any((x == y).all() for x in a for y in b)); json.dumps(self.goz, allow_nan=False)
        try: M.PLAN = dict(PLAN, ORNEK=10 ** 4); g, oz, n = D.genelleme_ornekleri(M, X, self.S, self.olcek)
        finally: M.PLAN = PLAN
        self.assertIsNone(g); self.assertIsNone(oz); self.assertGreater(n, 0)                                                 # yetersiz an: sayı raporlanır, eğitim durmaz

    def test_kol_tanisi_kayit_noktalari_ve_yon(self):
        once = D.agac_ozeti(self.S); r = D.kol_tanisi(M, X, self.S, self.b, self.g); self.assertEqual(D.agac_ozeti(self.S), once); json.dumps(r, allow_nan=False); self.assertEqual(r["anlar"], ["y0", "y1", "y2", "y4", "p1", "p2"]); self.assertEqual(set(r["kol"]), {"egitim", "ayrilmis"}); K = r["kol"]["egitim"]
        for k in D.TANI_KOLLAR: self.assertEqual((K[k]["y0"]["ham_logit"], K[k]["y0"]["isaret_uyumu"]), (0., None)); self.assertGreater(K[k]["y4"]["ham_logit"], 0); self.assertEqual(K[k]["y4"]["gecmis_kapaninca"] is None, k in "BC"); self.assertEqual((r["ppo"][k]["ilk"]["adam_t_yol"], r["ppo"][k]["son"]["adam_t_yol"]), (4, 8))
        self.assertEqual(r["cift"]["egitim"]["E−D"]["y0"]["fark"]["kl"], 0.); self.assertIsNone(r["cift"]["egitim"]["E−C"]["y4"]["hedefe_izdusum"]); np.testing.assert_allclose(K["E"]["y4"]["kendi_hedefine_kl"], K["E"]["y4"]["ihtiyac_hedefine_kl"]); np.testing.assert_allclose(K["D"]["y4"]["kendi_hedefine_kl"], K["D"]["y4"]["oyun_hedefine_kl"])
        q = D.basamak_yaz(dict(kollar=r, gradyan=D.gradyan_tanisi(M, X, self.S, self.b), hedef=D.hedef_ozeti(M, X, self.b))); self.assertEqual(list(q["basamak"]), list(D.BASAMAK_ADI)); self.assertTrue(q["basamak"]["hedef_degisiyor"]["var"] and q["basamak"]["gradyan_olusuyor"]["var"] and q["basamak"]["agirlik_degisiyor"]["var"])
        z = json.loads(json.dumps(r)); z["cift"].pop("ayrilmis"); q = D.basamak_yaz(dict(kollar=z, gradyan=D.gradyan_tanisi(M, X, self.S, self.b), hedef=D.hedef_ozeti(M, X, self.b))); self.assertIsNone(q["basamak"]["genelleniyor"]["var"])

    def test_yon_ve_izdusum_elle(self):
        """Bilinen bir kayma: hedef farkının yarısı kadar ilerleyen öğrencide izdüşüm ≈ 0,5 ve yön uyumu %100."""
        d = D.tani_dizisi(self.b); a, b = d["oyun"], d["ihtiyac"]; P = np.exp(a) + .5 * (np.exp(b) - np.exp(a)); q = D.cift_olcusu(np.log(P), a, d, "E", "D"); self.assertAlmostEqual(q["hedefe_izdusum"], .5, places=3); self.assertAlmostEqual(q["hedefle_kosinus"], 1., places=3); ters = D.cift_olcusu(np.log(np.exp(a) - .3 * (np.exp(b) - np.exp(a))), a, d, "E", "D"); self.assertAlmostEqual(ters["hedefe_izdusum"], -.3, places=2)

    def test_gradyan_tanisi_ilk_adim_ve_kosinus(self):
        g = D.gradyan_tanisi(M, X, self.S, self.b); self.assertEqual(list(g), ["1", "2", "3"]); self.assertEqual((g["1"]["yol_u"]["oyun"], g["1"]["yol_u"]["kosinus"]), (0., None)); self.assertGreater(g["1"]["yol_v"]["oyun"], 0); self.assertGreater(g["2"]["yol_u"]["ihtiyac"], 0); self.assertIsNone(g["1"]["yol_v"]["guncelleme_bolu_agirlik"]["oyun"]); json.dumps(g, allow_nan=False)
        x = {k: v for k, v in D.kol_verisi(self.b, "E").items()}; p = D.genislet(M, self.S["par"]); a = X.hedef_gradyan(p, D.bos_bellek(M), x, X.maske("E")); m = X.yardimci(p, X.yard_adam(p), D.bos_bellek(M), x, jnp.float32(0.), X.maske("E")); s = min(1, PLAN["YGRAD"] / (float(m[2]["gradyan"]) + 1e-8))
        for k in D.EGITILEN: np.testing.assert_allclose(np.asarray(m[1]["m"][k]), .1 * s * np.asarray(a[k]), atol=1e-6)

    def test_ezber_ogrenir_ve_mimari_secmez(self):
        try: M.PLAN = dict(PLAN, EZBER_ADIM=60, YLR=2e-3); r = D.ezber_tanisi(M, X, self.S, self.b)
        finally: M.PLAN = PLAN
        self.assertLess(r["ihtiyac"]["kalan_kl_orani"], .5); self.assertLess(r["dondurulmus"]["kalan_kl_orani"], .5); self.assertIn("genelleme ölçüsü değildir", r["etiket"]); self.assertEqual((r["ihtiyac"]["ornek"], r["ihtiyac"]["adim"]), (8, 60)); json.dumps(r, allow_nan=False); import inspect; self.assertNotIn("tani/", inspect.getsource(D.akis_isi) + inspect.getsource(D.akis_baslat) + inspect.getsource(D.egitim_ayari))

    def H(self, n=512, faydali=True, tohum=0, olum=0.):
        """Yapay sinyal: iki bağımsız çekiliş. Gerçek oyun sonucu değildir."""
        r = np.random.default_rng(tohum); N = (r.normal(size=(n, 3, 1)) * faydali + (.5 if faydali else 1) * r.normal(size=(n, 3, 2))) * .01; G = r.normal(size=(n, 3, 1)) + .5 * r.normal(size=(n, 3, 2)); ol = r.random((n, 3, 2)) < olum; aN = np.zeros((n, 3, 2, 3, 5)); aN[..., 2] = N[..., None]; aN[..., 4] = -.5 * ol[..., None]
        return dict(ara_G=np.repeat(G[..., None], 3, -1), ara_N=aN, ara_olum=np.repeat(ol[..., None], 3, -1), G_can=.1 * N, blok=np.arange(n) // 256, akis=np.arange(n) % 64, olum=ol, ufuk=np.full((n, 3, 2), 16))

    def test_capraz_secim_bagimsiz_cekilis(self):
        p = dict(PLAN, DAL_UFUK=16, ARA_UFUK=(4, 8, 16))
        for f in (True, False):
            s = D.sinyal_tanisi(self.H(faydali=f), p); q = s["secim"]["N@16"]["16"]["N"]; self.assertEqual(q["ar95"][0] > 0, f); self.assertEqual((q["n"], q["akis"]), (512, 64)); json.dumps(s, allow_nan=False)       # bilgi yoksa öteki çekilişte kazanç yok; an sayısı iki katına çıkmaz
        H = self.H(olum=.1); s = D.sinyal_tanisi(H, p); self.assertEqual(s["olen_dal"], int(H["olum"].sum())); self.assertNotEqual(s["secim"]["N@16"]["16"]["N"]["ortalama"], s["secim"]["N ölümsüz@16"]["16"]["N"]["ortalama"]); self.assertGreater(abs(s["cift_sayim"]["G_can_ile_N_can_korelasyonu"]), -1)
        r = np.random.default_rng(3); H = self.H(); H["ara_N"] = H["ara_N"][r.permutation(512)]; self.assertAlmostEqual(D.sinyal_tanisi(H, p)["secim"]["N@16"]["16"]["N"]["n"], 512)
        k = self.H(); k["ara_N"][:, :, 1] = k["ara_N"][r.permutation(512), :, 1]; self.assertLess(D.sinyal_tanisi(k, p)["secim"]["N@16"]["16"]["N"]["ar95"][0], 0.)                         # etiketler karıştırılınca çapraz kazanç kaybolur

    def test_ara_ufuklar_ve_can_payi_gercek_dallarda(self):
        H = self.H_gercek(); np.testing.assert_allclose(H["ara_G"][..., -1], H["G"], atol=1e-6); np.testing.assert_allclose(H["ara_N"][..., -1, :].sum(-1), H["N"], atol=1e-6); np.testing.assert_array_equal(H["ara_olum"][..., -1], H["olum"]); s = D.sinyal_tanisi(H, PLAN); self.assertEqual(s["an"], len(H["blok"]))
        U = [D.ham_ufuk(H, k) for k in range(3)]; self.assertTrue(all(np.allclose(u["N"], u["N_olumsuz"] + u["olum_payi"]) for u in U))

    def H_gercek(self):
        S2, _, R = M.blok_iz(S0); D.dallari_uret = GERCEK_DAL
        try: return D.kol_hedefleri(M, X, S0, S2, R, 0)[2]
        finally: D.dallari_uret = SINYALLI

    def test_akis_grubu_araligi(self):
        x = np.repeat(np.random.default_rng(3).normal(size=64), 32); q = D.akis_araligi(x, np.repeat(np.arange(64), 32)); self.assertAlmostEqual(np.ptp(q["ar95"]), 2 * 1.96 * x.std() / 8, delta=.08); self.assertIsNone(D.akis_araligi([], [])); self.assertIsNone(D.akis_araligi([np.nan], [0]))


class IcKullanim(unittest.TestCase):
    """Karar testi, su etiketi, doğrusal sonda ve beden öngörüsü."""
    def test_es_secimi(self):
        u = np.array([[0, 0, 1, 1], [0, 1, 0, 0]], bool); b = np.array([[0, 1, 0, 0], [0, 0, 0, 0]], bool); r = D.es_sec(u, b); self.assertEqual(r.tolist(), [[-1, 0, 3, 2], [2, -1, 3, 0]]); self.assertTrue(all(r[t, n] != n for t in range(2) for n in range(4)))          # uyku durumu eşit, eş ilk adımda değil

    def test_su_etiketi_elle(self):
        su = np.zeros((7, 1, 7, 9), bool); bas = np.zeros((7, 1), bool); bas[0] = bas[5] = True; f = lambda t, *k: [su.__setitem__((t, 0, 3 + a, 4 + b), True) for a, b in k]
        f(1, (0, -3), (3, 1)); f(3, (-2, 2), (2, 0)); g, y, d = D.su_etiketi(su, bas); self.assertEqual(y[:, 0].tolist(), [-1, 0, 1, 0, 1, -1, -1]); self.assertEqual(d[:, 0].tolist(), [-1, 2, 2, 1, 1, -1, -1]); self.assertEqual(g[:, 0].tolist(), [False, True, False, True, False, False, False])       # yeni bölümde unutulur
        for k, yon in (([(-1, 0)], 0), ([(1, 1)], 1), ([(-2, 2)], 0), ([(0, 2)], 3), ([(1, 2)], 3), ([(0, 0)], -1), ([(-1, 0), (0, -1)], 0), ([(0, 1), (0, -1)], 2), ([(3, 3), (1, 0)], 1)):
            su[:] = False; f(0, *k); self.assertEqual(int(D.su_etiketi(su, bas)[2][0, 0]), yon, k)                                 # eşitlikte önce satır, sonra sütun; eksen eşitse düşey

    def test_ridge_bilinen_cozum_karisik_ve_eksik_sinif(self):
        r = np.random.default_rng(0); y = (r.random(600) < .15).astype(int); X1 = np.c_[y * 3. + r.normal(size=600), r.normal(size=600)] * [100, .01]; e = np.arange(600) < 300; q = D.sonda_olc({"x": X1, "g": r.normal(size=(600, 2))}, y, e, 5, 1.); self.assertGreater(q["x"]["dengeli_dogruluk"], .85); self.assertLess(abs(q["x"]["karisik_etiket"] - .5), .15); self.assertLess(abs(q["g"]["dengeli_dogruluk"] - .5), .12); self.assertEqual(q["eksik_sinif"], []); self.assertEqual(q["sinif"]["1"]["egitim"] + q["sinif"]["1"]["sinama"], int(y.sum()))
        Z = (X1 - X1[e].mean(0)) / X1[e].std(0); w = np.where(y[e] == 1, 150 / (y[e] == 1).sum(), 150 / (y[e] == 0).sum()); B = np.c_[Z[e], np.ones(300)]; K = np.linalg.solve((B * w[:, None]).T @ B + np.diag([1, 1, 0.]), (B * w[:, None]).T @ np.where(y[e] == 1, 1., -1.)); np.testing.assert_array_equal(D.ridge(X1[e], y[e], X1[~e], np.array([0, 1]), 1.), (np.c_[Z[~e], np.ones(300)] @ K > 0).astype(int))
        q = D.sonda_olc({"x": X1}, np.where(e, 0, y), e, 5, 1.); self.assertTrue(q["olculemedi"]); self.assertEqual(q["eksik_sinif"], [1]); y3 = y.copy(); y3[~e & (np.arange(600) % 7 == 0)] = 2; self.assertEqual(D.sonda_olc({"x": X1}, y3, e, 5, 1.)["eksik_sinif"], [2])

    def test_beden_olcusu_elle(self):
        T = 6; q = np.random.default_rng(0).random((T, 1, 4)).astype(np.float32); q2 = np.concatenate([q[1:], q[:1]]); b = np.zeros((T, 1), bool); b[4] = True; R = dict(q=jnp.asarray(q), q2=jnp.asarray(q2), bitti=jnp.asarray(b), olum=jnp.asarray(b)); t = np.zeros((T, 10)); r = D.beden_olc(M, t, R, {str(h): .25 for h in D.TAHMIN_UFUK}); h = str(D.TAHMIN_UFUK[0]); x = r[h]; d, s, o, g = D.gelecek_bagimsiz(q, q2, b, b, D.TAHMIN_UFUK[0]); s = s[:, 0]
        self.assertEqual((x["durum_payda"], x["olum_payda"], x["olum"]), (int(s.sum()), int(g.sum()), int(o.sum()))); self.assertAlmostEqual(x["kare_hata"]["hepsi"], float((d[s] ** 2).mean()), places=6); self.assertEqual(x["kare_hata"], x["degismez_hatasi"]); self.assertAlmostEqual(x["brier"], .25); self.assertAlmostEqual(x["sabit_brier"], float(((.25 - o[g]) ** 2).mean())); self.assertIsNone(D.beden_olc(M, t, R, {str(h): None for h in D.TAHMIN_UFUK})[h]["sabit_brier"])

    def test_gercek_agda_butun_olculer(self):
        P = {k: D.akis_baslat(M, K0, 1, k)["par"] for k in D.KOLLAR}; P.update({k: buyuk_v(P[k]) for k in D.KAPILI}); B = {k: K0["bellek"] for k in P}; tb = {k: {str(h): .1 for h in D.TAHMIN_UFUK} for k in D.TAHMINLI}; o, dz = D.ic_kullanim(M, X, 1, P, B, tb); json.dumps(o, allow_nan=False)
        for k in "BC": self.assertEqual((o["karar"][k]["sifir"]["logit_en_buyuk"], o["karar"][k]["baska"]["kl"]), (0., 0.))
        for k in "DE": self.assertGreater(min(o["karar"][k]["sifir"]["kl"], o["karar"][k]["baska"]["logit"]), 0)
        self.assertEqual(set(o["sonda"]), {"D", "E"}); self.assertEqual(set(o["beden_kendi"]), {"C", "E"}); self.assertEqual(set(dz), {"obs", "gecici", "bas"}); asil = D.kol_maske
        try:                                            # B'de geçmiş yanlışlıkla açılırsa deney durur
            D.kol_maske = lambda kol, **k: asil("E" if kol == "B" else kol, **k)
            with self.assertRaisesRegex(D.DersHatasi, "önceki durumdan etkilendi"): D.ic_kullanim(M, X, 1, P, B, tb)
        finally: D.kol_maske = asil


class TemizSurec(unittest.TestCase):
    def test_paket_ve_ayri_surec(self):
        s = D.akis_baslat(M, K0, 1, "E"); p = {"A": K0["par"], "C": buyuk_v(s["par"]), "E": buyuk_v(s["par"])}; h = {k: D.temiz_paket(v, TOHUM, dict(kol=k)) for k, v in p.items()}
        with np.load(io.BytesIO(h["E"]), allow_pickle=False) as f: self.assertEqual({k for k in f.files if not k.startswith("par/")}, {"meta", "tohum_npz"}); self.assertEqual({k[4:] for k in f.files if k.startswith("par/")}, set(p["E"]))        # Adam, oyun, m, yuva veya örnek yok
        par, m, t = D.temiz_ac(h["E"]); self.assertEqual((m["agirlik"], t, m["mimari"].split("-")[0]), (D.agirlik_id(p["E"]), TOHUM, "kapili")); self.assertTrue(D.sablona_uyar(M, par)); self.assertFalse(D.sablona_uyar(M, {k: v for k, v in par.items() if k != "yo_b"})); b = bytearray(h["E"]); b[len(b) // 2] ^= 255
        for kotu in (bytes(b), h["E"][:-20], HAM):
            with self.assertRaises(D.BozukKayit): D.temiz_ac(kotu)
        with self.assertRaises(D.BozukKayit): D.ac(h["E"])
        with self.assertRaises(D.BozukKayit): D.temiz_paket(dict(p["E"], bos=jnp.float32(np.nan)), TOHUM, {})
        R = M.topla_dizi(K0["par"], K0["bellek"], X.maske("A", yeni=1), jax.random.PRNGKey(2), 8); dz = {k: R[k][:, :2] for k in ("obs", "gecici", "bas")}
        with tempfile.TemporaryDirectory() as d:
            f = D.temiz_denetim(M, X, p, h, dz, d); self.assertEqual(os.listdir(d), []); self.assertEqual(set(f), set(p)); self.assertLess(max(f.values()), 1e-5 if not GPU else D.TEMIZ_TOL)
            with self.assertRaisesRegex(D.DersHatasi, "farklı karar"): D.temiz_denetim(M, X, {"E": p["E"]}, {"E": D.temiz_paket(p["E"], TOHUM, dict(kol="C"))}, dz, d)          # yanlış kol etiketi yakalanır


KOSU = {}


def tam_kosu():
    """Kesintisiz küçük deney bir kez koşulur; sonucu kesinti ve karar sınamaları paylaşır."""
    if not KOSU:
        t = Ortam(); t.setUp()
        try:
            gor, asil = [], D.Klasor.yaz
            def izle(k, ad, ham): gor.append((ad, bytes(ham))); return asil(k, ad, ham)
            D.Klasor.yaz = izle
            try: C, c = t.yurut()
            finally: D.Klasor.yaz = asil
            KOSU.update(C=C, cikti=c, durum=t.durum(), dosya={p.name: p.read_bytes() for p in t.yol.iterdir()}, yazilan=gor, noktalar=t.gorulen, dizin=sorted(p.name for p in t.kok.iterdir() if p.is_dir()), yapi=D.kimlik_kur(A, PLAN, BEK)[1])
        finally: t.tearDown()
    return KOSU


class Akis(Ortam):
    NOKTALAR = ("asama/1/4", "tekrar/yeni", "asama/2/4", "iz/0", "ortak_ara", "dal/2", "genelleme", "tani_sinyal", "tani_kol/C", "tani_aktarim/E", "tani_gradyan", "tani_ezber", "asama/3/4", "egitim/1/A/1", "guncelleme/B/1", "guncelleme/E/1", "p1/1/C/0", "gecis_32_48/1", "egitim/1/D/2", "guncelleme/D/3", "p2/1/E/0", "p2/1/E_gecmissiz/0", "p2/1/E_ikisiz/0", "p2/1/A_yuvasiz/0", "ic/1",
                "guncelleme/C/1", "egitim/3/E/2", "p2/4/E_yolsuz/0", "asama/4/4", "rapor", "son_arsiv", "rapor/Ders4F.json", "rapor/Ders4F.md", "tamam")

    def setUp(self): tam_kosu(); super().setUp()

    def test_kesintiler_ile_kesintisiz_kosu_esit(self):
        a = tam_kosu(); self.assertIn("✔ TAMAMLANDI", a["cikti"]); self.assertEqual(a["cikti"].count("Ön kontrol GEÇTİ"), 1); self.assertIn("Tahmini süre", a["cikti"]); self.assertTrue(set(self.NOKTALAR) <= set(a["noktalar"]), set(self.NOKTALAR) - set(a["noktalar"])); cik = []; atla, D.on_kontrol = D.on_kontrol, lambda *q: a["durum"]["prova"]         # ön kontrol her sürdürmede aynıdır; burada bir kez koşuldu
        try:
            for n in self.NOKTALAR:
                def kanca(ad, n=n):
                    if ad == n: raise Kop(ad)
                k = io.StringIO()
                with contextlib.redirect_stdout(k), self.assertRaises(Kop, msg=n): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=kanca)
                cik.append(k.getvalue()); self.assertFalse((self.yol / "TAMAM.json").exists(), n)
            C2, son = self.yurut()
        finally: D.on_kontrol = atla
        b = self.durum(); self.assertEqual(b["oturum_sayisi"], len(self.NOKTALAR) + 1); self.assertIn("güncellemeden sürüyor", "".join(cik) + son); self.es(a["durum"]["isler"], b["isler"])
        if not GPU:
            self.assertEqual((b["deneme"], b.get("tani_yeniden", 0)), (1, 0)); self.assertEqual(self.temizle(a["durum"]["ortak"]), self.temizle(b["ortak"]))
            for k in ("p1", "p2", "ikincil", "oran", "karar", "tani", "ic", "beceri", "teknik", "kriz"): self.assertEqual(self.temizle(json.loads(json.dumps(a["C"][k]))), self.temizle(json.loads(json.dumps(C2[k]))), k)
            for ad in a["dosya"]:
                if ad.startswith("akis") and ad.endswith("_48.npz"): self.assertEqual(D.agac_ozeti(D.arsiv_ac(a["dosya"][ad])[0]), D.agac_ozeti(D.arsiv_ac((self.yol / ad).read_bytes())[0]), ad)      # ağırlık, Adam, dünya, RNG, m, bağlam ve yuvalar
        print(f"\n  {len(self.NOKTALAR)} kesinti ve sürdürme: {len(b['isler'])} işin bilimsel içeriği {'bire bir aynı' if not GPU else 'karşılaştırıldı'}")

    def test_butun_isler_sayaclar_ve_kimlikler(self):
        a = tam_kosu(); I = a["durum"]["isler"]; n = A["MINI"] * A["GECIS"]; t0 = int(K0["adam"]["t"]); self.assertEqual(set(I), {"dunyalar", *D.ASAMA1_ISLER, *D.beklenen_olcumler(PLAN), *(f"{x}/{r}" for x in ("ic", "temiz") for r in range(1, 5)), *(f"egitim/{r}/{k}/{d}" for r in range(1, 5) for k in D.KOLLAR for d in (1, 2))})
        for r in range(1, 5):
            for k in D.KOLLAR:
                x, y = I[f"egitim/{r}/{k}/1"], I[f"egitim/{r}/{k}/2"]; self.assertEqual((x["adam_t"], y["adam_t"]), (t0 + 2 * n, t0 + 3 * n)); self.assertEqual((x["adam_t_yol"], y["adam_t_yol"], y["adam_t_yard"]), (None, None, None) if k == "A" else (2 * n, 3 * n, 2 * n)); self.assertEqual((x["gecis"], y["gecis"]), (2 * 32, 32)); self.assertEqual(y["ilk_donem_agirlik"], x["agirlik"])
        self.assertTrue(all(v is True for v in a["C"]["teknik"].values()), a["C"]["teknik"]); self.assertEqual(a["C"]["butce"]["ogrenci_gecisi"], 4 * 5 * 3 * 32); self.assertEqual(len({x["agirlik"] for k, x in I.items() if k.startswith("egitim/")}), 40); self.assertNotEqual(a["durum"]["deney"], D.kimlik_kur(D.AYAR, GERCEK_PLAN, D.KAYNAK)[0])        # küçük ayar gerçek kimlik üretmez

    def test_yalniz_deney_klasorune_yazilir_ve_ornekler_diske_dusmez(self):
        a = tam_kosu(); self.assertEqual(a["dizin"], [*D.ESKI_DERSLER, "Ders4F"]); t, oz, hm = [], [], []; D.ortak_ilerlet(M, X, S0, 0, PLAN["ORTAK"], t, oz, hm); b = D.tampon_birlestir(M, t); ic = np.flatnonzero(np.concatenate([h["sec"] for h in hm]) >= A["N"]); self.assertGreaterEqual(len(ic), 4)
        R = M.topla_dizi(D.temiz_ac(a["dosya"]["akis1_A_temiz.npz"])[0], {k[7:]: jnp.asarray(v) for k, v in D.arsiv_ac(a["dosya"]["akis1_A_48.npz"])[0].items() if k.startswith("bellek/")}, X.maske("A", yeni=1), jax.random.PRNGKey(D.ANAHTAR["ortak_1"]), PLAN["ORTAK_ADIM"])
        iz = [np.asarray(b[q]).astype(np.float32)[i].tobytes()[:64] for q in ("oyun", "ihtiyac", "ters", "duz") for i in range(4)] + [np.asarray(b["obs"])[i].tobytes() for i in ic] + [np.asarray(R["obs"])[k, 0].tobytes() for k in range(1, 6)]; beklenen = {"par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar"}; adlar = set()
        for ad, ham in a["yazilan"]:
            adlar.add(ad)
            if ad.endswith(".npz"):
                with np.load(io.BytesIO(ham[32:] if ad.startswith("devam") else ham), allow_pickle=False) as f:
                    ust = {k.split("/")[1] for k in f.files if k.startswith("S/")}
                    if "temiz" in ad: self.assertEqual(ust, set()); self.assertTrue(all(k in ("tohum_npz", "meta") or k.startswith("par/") for k in f.files), ad)
                    else: self.assertEqual(ust, beklenen | ({"gecmis"} if ad.startswith("ortak") else {"m"}), ad); self.assertEqual(f["S/obs"].shape, (A["N"], 1345))
                    self.assertEqual([k for k in f.files if any(q in f[k].tobytes() for q in iz) and k != "S/bellek/obs"], [], ad)
            elif ad.endswith(".json"):
                def gez(x, yol=""):
                    if isinstance(x, dict):
                        for k, v in x.items():
                            if k in ("lp", "L", "zG", "zN", "zN_ters", "z_ters", "GV", "ara_G", "ara_N", "obs", "delta", "logits"): self.assertNotIsInstance(v, list, yol + "/" + k)
                            gez(v, yol + "/" + k)
                    elif isinstance(x, list): self.assertLessEqual(len(x), 256, yol)
                gez(json.loads(ham))
        self.assertEqual({k for k in adlar if k.startswith("devam")}, {"devam.npz", "devam_onceki.npz"}); self.assertFalse([k for k in a["dosya"] if k.endswith("gecici")])       # dönüşümlü kayıt sayısı sabit
        for ad, ham in a["dosya"].items():
            if ad.endswith(".npz"):
                with self.assertRaises(D.BozukKayit, msg=ad): D.ac(ham)                                                        # araştırma kopyası ana kayıt sanılamaz

    def koy(self, silinen=(), bitmis=True):
        """Kesintisiz koşunun dosyalarını bu geçici klasöre kurar."""
        a = tam_kosu(); self.yol.mkdir(parents=True)
        for ad, h in a["dosya"].items():
            if ad not in silinen and (bitmis or ad not in ("TAMAM.json", *D.RAPOR_DOSYALARI)): (self.yol / ad).write_bytes(h)
        return a

    def test_bitmis_deney_tekrarlanmaz_ve_rapor_onarilir(self):
        self.koy(); once = {p.name: p.read_bytes() for p in self.yol.iterdir()}; M.blok_dizi = M.blok_iz = None                   # eğitim denenirse hata verir
        _, c = self.yurut(); self.assertIn("eğitim tekrarlanmadı", c); self.assertEqual(once, {p.name: p.read_bytes() for p in self.yol.iterdir()}); (self.yol / "Ders4F.md").unlink(); (self.yol / "Ders4F.json").write_bytes(b"bozuk"); self.yurut()
        for ad in ("Ders4F.md", "Ders4F.json"): self.assertEqual((self.yol / ad).read_bytes(), once[ad])
        self.assertEqual([p.read_bytes() for p in self.yol.glob("bozuk_*")], [b"bozuk"]); (self.yol / "akis2_E_48.npz").write_bytes(b"x")
        with self.assertRaises(D.BozukKayit): self.yurut()
        self.assertEqual((self.yol / "akis2_E_48.npz").read_bytes(), b"x")

    def test_son_arsivde_bozulma_tamamlandi_yazdirmaz(self):
        self.koy(bitmis=False); atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]
        try:
            for ad in ("akis1_A_48.npz", "akis3_E_32.npz", "akis4_C_temiz.npz"):
                h = (self.yol / ad).read_bytes(); (self.yol / ad).write_bytes(h[:-7])
                with self.assertRaises(D.DersHatasi, msg=ad): self.yurut()
                self.assertEqual((self.yol / ad).read_bytes(), h[:-7]); self.assertFalse((self.yol / "TAMAM.json").exists() or (self.yol / "Ders4F.md").exists()); (self.yol / ad).write_bytes(h)
            self.yurut(); self.assertTrue((self.yol / "TAMAM.json").exists())
        finally: D.on_kontrol = atla

    def test_bozuk_veya_yabanci_devam_kaydindan_surulmez(self):
        atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]
        try:
            self.koy(bitmis=False); v = self.durum()                                          # 3. akış D kolunun ilk dönemi yarımken
            for k in [k for k in v["isler"] if re.match(r"(egitim/3/[DE]|egitim/3/./2|p1/3|p2/3|ic/3|temiz/3|.*/4/)", k)]: v["isler"].pop(k)
            m = json.dumps(v, ensure_ascii=False, sort_keys=True); (self.yol / "durum.json").write_text(json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=v)), "utf-8")
            with self.assertRaises(Kop): self.yurut(kes="guncelleme/D/1")
            p = self.yol / "devam.npz"; h = bytearray(p.read_bytes()); h[len(h) // 2] ^= 255; p.write_bytes(bytes(h))
            with self.assertRaises(Kop) as _: self.yurut(kes="guncelleme/D/2")
            k = io.StringIO()
            with contextlib.redirect_stdout(k), self.assertRaises(Kop): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=lambda ad: (_ for _ in ()).throw(Kop()) if ad == "egitim/3/E/1" else None)
            self.assertEqual(self.durum()["isler"]["egitim/3/D/1"]["agirlik"], tam_kosu()["durum"]["isler"]["egitim/3/D/1"]["agirlik"])
            with self.assertRaisesRegex(D.BozukKayit, "özet uyuşmuyor"): D.zarf_ac(bytes(h))
            y = tam_kosu()["dosya"]["akis1_E_32.npz"]
            with self.assertRaisesRegex(D.BozukKayit, "başka bir işe"): D.akis_yukle(M, y, "E", dict(is_="2/E/1"))
            with self.assertRaisesRegex(D.BozukKayit, "alanları"): D.akis_yukle(M, y, "A", {})
            S = D.akis_yukle(M, y, "E", {})[0]; S = dict(S, adam=dict(S["adam"], t=S["adam"]["t"] + 1))
            with self.assertRaisesRegex(D.BozukKayit, "Adam sayaçları"): D.akis_yukle(M, D.arsivle(S, dict(guncelleme=2, adam_bas=int(K0["adam"]["t"])), TOHUM, M), "E", {})
        finally: D.on_kontrol = atla

    def test_asama1_yeniden_uretilemezse_yalniz_tani_yenilenir(self):
        atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]
        try:
            with self.assertRaises(Kop): self.yurut(kes="tani_gradyan")
            asil = M.blok_iz; M.blok_iz = lambda S: (lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + 1e-6)),) + r[1:])(asil(S))
            k = io.StringIO()
            with contextlib.redirect_stdout(k), self.assertRaises(Kop): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=lambda ad: (_ for _ in ()).throw(Kop()) if ad == "asama/3/4" else None)
            M.blok_iz = asil; v = self.durum(); self.assertIn("bire bir yeniden üretilemedi", k.getvalue()); self.assertEqual((v["deneme"], v["tani_yeniden"]), (1, 1)); self.assertTrue(set(D.ASAMA1_ISLER) <= set(v["isler"])); self.assertIn("tekrar/eski", v["isler"])
        finally: D.on_kontrol = atla

    def test_kol_sirasi_sonucu_degistirmez(self):
        atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]; dur = lambda ad: (_ for _ in ()).throw(Kop()) if ad == "asama/3/4" and "p2/1/A_yuvasiz/0" in self.durum()["isler"] else None
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(Kop): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kol_sirasi=("E", "C", "A", "D", "B"), kanca=dur)
        finally: D.on_kontrol = atla
        a, b = tam_kosu()["durum"]["isler"], self.durum()["isler"]; k = [q for q in b if q.split("/")[0] in ("egitim", "p1", "p2", "ic")]; self.assertGreaterEqual(len(k), 26); self.es({q: a[q] for q in k}, {q: b[q] for q in k})

    def test_on_kontrol_ve_cekirdek_hatasi(self):
        def hata(*a): raise D.DersHatasi("temiz süreç")
        D.temiz_surecte_sina = hata
        with self.assertRaises(D.DersHatasi): self.yurut()
        self.assertFalse((self.kok / "Ders4F").exists()); D.temiz_surecte_sina = hizli
        asil = M.blok_iz; M.blok_iz = lambda S: (lambda r: (dict(r[0], par=dict(r[0]["par"], orta_b=r[0]["par"]["orta_b"] + .01)),) + r[1:])(asil(S))
        with self.assertRaisesRegex(D.DersHatasi, "3. dersinkinden ayrıldı"): self.yurut(yalniz_prova=True)
        M.blok_iz = asil; asil = M.blok_dizi; M.blok_dizi = lambda S, ay: (lambda r: (r[0], r[1], dict(r[2], d2=r[2]["d2"] + .01)))(asil(S, ay))
        with self.assertRaisesRegex(D.DersHatasi, "bağımsız hesapla"): self.yurut(yalniz_prova=True)
        M.blok_dizi = asil; r, c = self.yurut(yalniz_prova=True); self.assertIsNone(r); self.assertIn("başlatılmadı", c); self.assertFalse((self.kok / "Ders4F").exists())

    def test_sonlu_olmayan_guncelleme_durdurur(self):
        asil = M.blok_dizi; M.blok_dizi = lambda S, ay: (lambda r: (r[0], dict(r[1], sonlu=np.False_), r[2]))(asil(S, ay))
        with self.assertRaisesRegex(D.DersHatasi, "sonlu olmayan"): D.akis_egit(M, D.akis_baslat(M, K0, 1, "D"), "D", 0, 1)

    def test_farkli_ortam_karistirilmaz_ve_bozuk_durum_onceki_kopyadan_surer(self):
        atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]
        try:
            with self.assertRaises(Kop): self.yurut(kes="asama/2/4")
            (self.yol / "durum.json").write_bytes(b"{yarim")
            with self.assertRaises(Kop): self.yurut(kes="iz/0")
            self.assertEqual([p.read_bytes() for p in self.yol.glob("durum_bozuk_*")], [b"{yarim"]); v = self.durum(); self.assertEqual(v["deneme"], 1); v["ortam"]["jax"] = "0.0"; m = json.dumps(v, ensure_ascii=False, sort_keys=True); (self.yol / "durum.json").write_text(json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=v)), "utf-8")
            k = io.StringIO()
            with contextlib.redirect_stdout(k), self.assertRaises(Kop): D.deney_yurut(self.kok, A, PLAN, BEK, gpu_sart=False, gecici_kok=self._t.name, motor=M, kanca=lambda ad: (_ for _ in ()).throw(Kop()) if ad == "asama/2/4" else None)
            self.assertIn("farklı bir ortamda", k.getvalue()); self.assertEqual(self.durum()["deneme"], 2)
        finally: D.on_kontrol = atla

    def test_ikinci_oturum(self):
        atla, D.on_kontrol = D.on_kontrol, lambda *q: tam_kosu()["durum"]["prova"]
        try:
            with self.assertRaises(Kop): self.yurut(kes="asama/2/4")
            o = json.loads((self.yol / "oturum.json").read_text()); o.update(makine="baska", acik=True, zaman=time.time()); (self.yol / "oturum.json").write_text(json.dumps(o))
            with self.assertRaises(D.Cakisma): self.yurut()
            def devral(ad):
                if ad == "iz/1": (self.yol / "oturum.json").write_text(json.dumps(dict(o, kimlik="yeni")))
            with self.assertRaisesRegex(D.Cakisma, "devraldı"): self.yurut(zorla=True, kanca=devral)
            self.assertNotIn("tani/sinyal", self.durum()["isler"])
        finally: D.on_kontrol = atla

    def test_olcum_sirasinda_agirlik_degisirse_durur(self):
        atla, asil, D.on_kontrol = D.on_kontrol, D.parti_olc, lambda *q: tam_kosu()["durum"]["prova"]
        def boz(M_, par, *a): r = asil(M_, par, *a); par["orta_b"] = par["orta_b"] + 1e-3; return r
        D.parti_olc = boz
        try:
            with self.assertRaisesRegex(D.DersHatasi, "Ölçüm sırasında ağırlık"): self.yurut()
        finally: D.parti_olc, D.on_kontrol = asil, atla
        self.assertFalse((self.yol / "TAMAM.json").exists())

    def test_yarim_yazma_ve_yazma_kapisi(self):
        k = D.Klasor(self.kok, "deneme")
        with self.assertRaises(D.DersHatasi): k.yaz("a.json", b"x")
        k.oturum_ac(); k.yaz("a.json", b"saglam"); asil = D.os.replace
        def kes(a, b):
            if str(b).endswith("a.json"): raise OSError("bağlantı koptu")
            return asil(a, b)
        D.os.replace = kes
        try:
            with self.assertRaises(OSError): k.yaz("a.json", b"yarim kalan")
        finally: D.os.replace = asil
        self.assertEqual((k.yol / "a.json").read_bytes(), b"saglam"); self.assertFalse(list(k.yol.glob(".*gecici")))
        for ad in ("../../son.npz", "/tmp/x", "alt/x", "..", "../../Ders4A/eski/TAMAM.json", "../../Ders4E/eski/TAMAM.json"):
            with self.assertRaises(D.DersHatasi): k.yaz(ad, b"x")


class Istatistik(unittest.TestCase):
    """Birincil istatistiğin elle hesaplanan küçük örnekleri."""
    def test_iki_asamali_bagimsiz_dongu_ile_ayni(self):
        r = np.random.default_rng(0); f = np.rint(r.normal([[0], [5], [9], [-3]], 8, (4, 6))); q = D.fark_ozeti(f, 300); a, d = D.iki_asama_cekilis(4, 6, 300); el = [np.mean([f[a[b, i], d[b, i, j]] for i in range(4) for j in range(6)]) for b in range(300)]
        np.testing.assert_allclose(q["ar95"], np.percentile(el, [2.5, 97.5]), atol=1e-9); np.testing.assert_allclose(q["ar99"], np.percentile(el, [.5, 99.5]), atol=1e-9); self.assertAlmostEqual(q["ortalama"], f.mean()); np.testing.assert_allclose(q["akis"], f.mean(1)); np.testing.assert_allclose(q["birini_cikaran"], [np.delete(f.mean(1), i).mean() for i in range(4)])
        s = f.mean(1).std(ddof=1) / 2; np.testing.assert_allclose(q["t95"], [f.mean() - 3.182446305 * s, f.mean() + 3.182446305 * s], atol=1e-7); ayni = [b for b in range(300) if len(set(a[b])) < 4]; b = ayni[0]; i, j = [np.flatnonzero(a[b] == v)[:2] for v in a[b] if (a[b] == v).sum() > 1][0]; self.assertFalse(np.array_equal(d[b, i], d[b, j]))            # aynı akış iki kez: iç çekilişler ayrı

    def test_sabit_ters_ve_tek_akis(self):
        q = D.fark_ozeti(np.full((4, 9), 3.), 200); self.assertEqual((q["ar95"], q["sabit95"], q["t95"], q["ortalama"]), ([3., 3.], [3., 3.], [3., 3.], 3.)); r = np.random.default_rng(1); f = np.rint(r.normal(2, 9, (4, 50))); a, b = D.fark_ozeti(f, 500), D.fark_ozeti(-f, 500); np.testing.assert_allclose(a["ar95"], [-b["ar95"][1], -b["ar95"][0]]); np.testing.assert_allclose(a["t95"], [-b["t95"][1], -b["t95"][0]])
        f = np.rint(r.normal(0, 5, (4, 256))); f[2] += 80; q = D.fark_ozeti(f, 5000); self.assertGreater(q["sabit95"][0], 0); self.assertLessEqual(q["ar95"][0], 1.); self.assertLess(q["t95"][0], 0); self.assertLess(q["birini_cikaran"][2], 2)          # yalnız dünya belirsizliği yanıltıcı biçimde dar olurdu
        self.assertGreater(np.ptp(q["ar95"]), 5 * np.ptp(q["sabit95"])); self.assertEqual(D.fark_ozeti(np.array([.1, .2, -.3] * 4).reshape(4, 3), 50, 1000)["ortalama"], 0.)

    def test_hatali_giris_ve_sifir_payda(self):
        for kotu in ([], [[np.nan]], [[np.inf]], [[.5]]):
            with self.assertRaises(D.BozukKayit): D.fark_ozeti(kotu, 10)
        X_, Y_ = [dict(p=[1, 0, 2, 1], q=[2, 2, 4, 2])] * 4, [dict(p=[0, 0, 1, 1], q=[2, 2, 2, 2])] * 4; o = D.oran_ozeti(X_, Y_, "p", "q", 400); self.assertAlmostEqual(o["ortalama"], 4 / 10 - 2 / 8); self.assertEqual(o["ham"], [dict(pay=16., payda=40.), dict(pay=8., payda=32.)]); self.assertLess(o["ar95"][0], o["ar95"][1])
        z = D.oran_ozeti([dict(p=[0], q=[0])] * 4, [dict(p=[0], q=[1])] * 4, "p", "q", 50); self.assertEqual((z["ortalama"], z["ar95"], z["ham"][0]), (None, None, dict(pay=0., payda=0.))); a = D.oran_ozeti([dict(p=[1, 0], q=[1, 0])] * 4, [dict(p=[1, 0], q=[1, 1])] * 4, "p", "q", 200); self.assertIsNotNone(a["ortalama"]); self.assertIsNone(a["ar95"])          # bazı çekilişlerde payda yok

    def test_hukum_her_dal_ve_esik(self):
        f = lambda ar=(1, 9), t=(1, 9), ak=(5, 5, 5, 5), p1=3., tek=True: D.birincil_hukum(dict(ortalama=5., akis=list(ak), ar95=list(ar), t95=list(t)), dict(ortalama=p1), dict(a=tek))
        self.assertEqual(f(), "OLUMLU PİLOT")
        for q in (dict(ar=(0, 9)), dict(t=(0, 9)), dict(ar=(-1, 9)), dict(ak=(9, 9, 0, 0)), dict(p1=0.), dict(p1=-1.)): self.assertEqual(f(**q), "BELİRSİZ", q)
        self.assertEqual(f(ak=(9, 9, 9, -1)), "OLUMLU PİLOT"); self.assertEqual(f(ar=(1e-9, 1), t=(1e-9, 1)), "OLUMLU PİLOT"); n = dict(ar=(-9, -1), t=(-9, -1), ak=(-5, -5, -5, 1), p1=9.); self.assertEqual(f(**n), "OLUMSUZ İŞARET")
        for q in (dict(ar=(-9, 0)), dict(t=(-9, 0)), dict(ak=(-5, -5, 0, 1))): self.assertEqual(f(**dict(n, **q)), "BELİRSİZ", q)
        self.assertEqual(f(tek=False), "GEÇERSİZ"); self.assertEqual(f(tek=np.bool_(True)), "GEÇERSİZ")
        with self.assertRaises(D.BozukKayit): f(ar=(float("nan"), 1))


class Karar(unittest.TestCase):
    """Küçük koşunun gerçek iş yapısına YAPAY dünya ölçümleri konur; bütün istatistik, karar ve rapor hattı çalışır. Gerçek sonuç değildir."""
    @classmethod
    def setUpClass(c):
        k = tam_kosu(); c.asil = json.loads(json.dumps(k["durum"])); y = json.loads(json.dumps(k["yapi"])); y["ayar"]["OLC_N"] = 64; y["plan"].update(PARTI_1=2, PARTI_2=4, BOOT=2000); c.yapi = y

    def panel(self, tohum, q, kay, bec=(), od=0., oran_=0., durum=""):
        n, t = 64, np.random.default_rng([*tohum, q]); g = np.random.default_rng([*tohum, q, *durum.encode()]); h = {s: np.zeros(n, int).tolist() for s in D.OLCUM_SAYILARI}; b = np.zeros((n, 22), int); b[:, :5] = 1
        for i, p in bec: b[:, i] = np.arange(n) < round(p * n)
        uz = np.rint(500 + t.integers(-99, 99, n) + kay + g.integers(-9, 10, n)).astype(int); uy = b[:, 15]; h.update(uzunluk=uz.tolist(), uyanik=uz.tolist(), odul=np.round(17 + t.normal(0, 1, n) + od + g.normal(0, .3, n), 1).tolist(), uyku_firsati=np.ones(n, int).tolist(), uykuya_giris=uy.tolist(), uyanma_dinc=uy.tolist())
        h.update({s: np.zeros(n, int).tolist() for s in ("sure", "bitmedi", "lav", "uykuda_kesilen", "ilk_yeme", "ilk_icme", "uyku_en_uzun")}, olum=np.ones(n, int).tolist(), basarim=b.sum(1).tolist(), basarim_bit=(b << np.arange(22)).sum(1).tolist(), dunya_no=[q * n + i for i in range(n)], maliyet=np.round(uz * .1, 5).tolist())
        c = np.arange(n) % 2; h.update(su_adim_gorunur=(uz - 40).tolist(), su_adim_1_8=[40] * n, su_dusuk_1_8=[20] * n, dusuk_su=[20] * n, dusuk_herhangi=[20] * n, dusuk_can=(10 + g.integers(0, 3, n) + int(oran_)).tolist(), kriz_su_1_8_basari=[1] * n, kriz_ilk_1_8_basari=[1] * n, kriz_su_gorunur_doldu=c.tolist(), kriz_icme_1_8=c.tolist(), hasar=(20 + g.integers(0, 5, n)).tolist()); return h

    def v(self, kay=None, p1=None, beceri=None, odul=0., can=0., ayar=None):
        """kay: durum → yaşam kayması veya dört akışın listesi. p1: 32. güncelleme için aynısı."""
        v = json.loads(json.dumps(self.asil)); I = v["isler"]; kay, beceri = kay or {}, beceri or {}; p1 = {k: q for k, q in kay.items() if k in D.KOLLAR} if p1 is None else p1; al = lambda s, k, r: s.get(k, 0)[r - 1] if isinstance(s.get(k, 0), (list, tuple)) else s.get(k, 0)
        for k in [k for k in I if k.split("/")[0] in ("p1", "p2")]: I.pop(k)
        for r in range(1, 5):
            for q in range(2):
                for k in D.KOLLAR: I[f"p1/{r}/{k}/{q}"] = self.panel((1, r), q, al(p1, k, r), durum=k)
            for q in range(4):
                for d, (k, *_) in D.DURUMLAR.items(): I[f"p2/{r}/{d}/{q}"] = self.panel((2, r), q, al(kay, d, r) if d in kay else al(kay, k, r), beceri.get(k, ()), odul * (k == "E"), can * (k == "E"), durum=d)
            I["dunyalar"]["kimlikler"].update({f"panel1_{r}": [f"a{r}_{i}" for i in range(128)], f"panel2_{r}": [f"b{r}_{i}" for i in range(256)]})
        if ayar: ayar(v)
        return v

    def k(self, **q):
        C, dos = D.rapor_uret(self.v(**q), self.yapi); m = dos["Ders4F.md"].decode(); self.assertIn(C["karar"]["hukum"], m); json.loads(dos["Ders4F.json"]); self.assertNotRegex(m, r"(?i)(?<!\w)(nan|inf|None)(?!\w)"); g = [[x.count("|") for x in t.splitlines()] for t in re.findall(r"(?m)(?:^\|.*\n)+", m)]; self.assertTrue(all(len(set(x)) == 1 for x in g)); return C["karar"], m, C

    def test_olumlu_belirsiz_olumsuz_ve_ilk_ekran(self):
        k, m, C = self.k(kay=dict(E=20)); self.assertEqual((k["hukum"], k["zarar"], k["odul_korundu"]), ("OLUMLU PİLOT", False, True)); self.assertIn("dogrula", k["mimari_kural"]); ilk = m.split("## 1 · Aşama I")[0]
        for s in ("ana öğrenci değişmedi", "Akış", "ödül", "4E'de aktarım kaybının yeri", "geçmişi kapatmak", "Öneri", "zarar uyarısı", "1.024 bağımsız eğitim değildir", "otomatik aktarım yok"): self.assertIn(s, ilk)
        self.assertTrue(all(q in m for q in D.KOL_ADI.values())); self.assertEqual(C["p2"]["E−A"]["uzunluk"]["n"], 1024); k, m, _ = self.k(); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("durduruldu", k["ilerleme"]); self.assertIn("eşdeğer olduğunu göstermez", m); self.assertEqual(self.k(kay=dict(E=-20))[0]["hukum"], "OLUMSUZ İŞARET")
        self.assertEqual(self.k(kay=dict(E=20), p1=dict(E=-20))[0]["hukum"], "BELİRSİZ"); self.assertEqual(self.k(kay=dict(E=[90, -2, -2, -2]))[0]["hukum"], "BELİRSİZ"); self.assertEqual(self.k(kay=dict(E=-20), p1=dict(E=20))[0]["hukum"], "OLUMSUZ İŞARET")

    def test_koruma_ve_zarar_ilerlemeyi_durdurur(self):
        k, m, _ = self.k(kay=dict(E=20), odul=-1.); self.assertEqual((k["hukum"], k["odul_korundu"]), ("OLUMLU PİLOT", False)); self.assertIn("Korunma gösterilemedi", m); self.assertIn("durduruldu", k["ilerleme"]); k, m, _ = self.k(kay=dict(E=20), can=9); self.assertTrue(k["zarar"]); self.assertIn("düşük can payı", k["zarar_uyarilari"]); self.assertIn("ZARAR UYARISI", m); self.assertIn("durduruldu", k["ilerleme"])
        tam = {q: [(18, 1.)] for q in "ABCD"}; k, _, C = self.k(kay=dict(E=20), beceri=dict(tam, E=[(18, .875)])); self.assertEqual(k["dusen_beceri"], ["demir toplama"]); self.assertEqual(k["dusen_beceri_akis"], [["demir toplama"]] * 4); self.assertTrue(k["zarar"]); b = lambda x, y, n: D.dusen_beceriler([dict(beceri="b", n=n, x_sayi=x, y_sayi=y)]); self.assertEqual([b(76, 80, 100), b(75, 80, 100), b(70, 79, 100)], [[], ["b"], []])
        C2 = json.loads(json.dumps(C)); f = lambda x: (C2["p2"]["E−A"]["odul"].update(ar95=[x, 1.]), D.karar_ver(C2)["odul_korundu"])[1]; self.assertEqual([f(-.199), f(-.2), f(-.201)], [True, False, False])

    def test_ikincil_aile_kapatmalar_ve_etkilesim(self):
        k, m, C = self.k(kay=dict(E=20, D=0, C=0, B=0, E_gecmissiz=0, E_yuvasiz=[26, 14, 26, 14], E_ikisiz=0)); self.assertEqual(set(C["ikincil"]), set(D.IKINCIL_AILE)); s = k["isaret_ikincil99"]; self.assertEqual((s["E açık−geçmiş kapalı"], s["E açık−yuvalar boş"], s["(E−D)−(C−B)"], s["E−C"], s["E−D"]), ("+", "0", "+", "+", "+")); self.assertIn("yaşamı kısaltıyor", m); self.assertIn("etkilesim", k["mimari_kural"]); self.assertNotIn("birlikte", k["mimari_kural"])
        k, m, _ = self.k(kay=dict(E=20, E_gecmissiz=0, E_yuvasiz=0, E_ikisiz=0)); self.assertIn("birlikte", k["mimari_kural"]); k, *_ = self.k(kay=dict(D=20, E=-20)); self.assertIn("ongoru_girisimi", k["mimari_kural"]); k, *_ = self.k(kay=dict(C=20)); self.assertIn("kapi_maliyeti", k["mimari_kural"]); self.assertEqual(k["isaret_ikincil99"]["E−C"], "−")
        k, m, C = self.k(kay=dict(C=20, E=20, D=0, B=0)); self.assertEqual(k["isaret_ikincil99"]["(E−D)−(C−B)"], "0"); self.assertAlmostEqual(C["etkilesim"]["p2"]["uzunluk"]["ortalama"], C["p2"]["E−D"]["uzunluk"]["ortalama"] - C["p2"]["C−B"]["uzunluk"]["ortalama"], places=9); k, m, _ = self.k(kay=dict(E_gecmissiz=20)); self.assertIn("yaşamı uzatıyor", m); self.assertIn("gerekli olduğu söylenemez", self.k()[1])

    def test_tani_kurallari(self):
        def ayarla(ez=.1, dav=True, gen=True, kor=True, oku=None):
            def f(v):
                I = v["isler"]; I["tani/ezber"]["ihtiyac"]["kalan_kl_orani"] = ez; b = I["tani/basamak"]["basamak"]
                for k, x in (("davranis_degisiyor", dav), ("genelleniyor", gen), ("korunuyor", kor)): b[k] = dict(var=x, ortalama=.1, ar95=[.05 if x else -.05, .2])
                I["tani/basamak"].update(kanitin_azaldigi=next((k for k, x in b.items() if x["var"] is not True), None), olculemedi=False); S = I["tani/sinyal"]; [q.update(ayni_yon=.95) for q in S["ufuk_yonu"].values()]
                for a in S["GN_eksi_G"].values(): [x.update(ortalama=.1, ar95=[.05, .2]) for h in a.values() for x in h.values()]
                for r in range(1, 5):
                    q = I[f"ic/{r}"]["sonda"]["E"]["goruldu_mu"]; q.clear(); q.update(dict(sinif={}, eksik_sinif=[1], olculemedi=True) if oku is None else dict(sinif={}, eksik_sinif=[], sans=.5, **{o: dict(dengeli_dogruluk=.5 + oku, karisik_etiket=.5) for o in ("m", "x+kısa", "x+kısa+m")}))
            return f
        g = lambda **q: self.k(ayar=ayarla(**q)); self.assertEqual(g()[0]["mimari_kural"], ["belirsiz"]); self.assertEqual(g(ez=.6)[0]["mimari_kural"], ["ezber"]); self.assertEqual(g(gen=False)[0]["mimari_kural"], ["genelleme"]); self.assertEqual(g(kor=False)[0]["mimari_kural"], ["geri_alma"]); self.assertEqual(g(oku=.2)[0]["mimari_kural"], ["okunuyor_etkisiz"]); self.assertEqual(g(oku=.0)[0]["mimari_kural"], ["okunmuyor"])
        k, m, _ = g(gen=False); self.assertIn("“yeni dünyaya genelleniyor” basamağında azaldı", m); self.assertIn("altı basamak da sağlandı", g()[1])
        def h(v): ayarla()(v); v["isler"]["tani/sinyal"]["ufuk_yonu"][next(k for k in v["isler"]["tani/sinyal"]["ufuk_yonu"] if k.startswith("N"))]["ayni_yon"] = .6
        self.assertEqual(self.k(ayar=h)[0]["mimari_kural"], ["hedef"])
        def yok(v): ayarla()(v); K = v["isler"]["tani/kollar"]; K["kol"].pop("ayrilmis"); K["cift"].pop("ayrilmis"); K["ornek"].pop("ayrilmis"); v["ortak"]["ayrilmis"].update(ozet=None, ornek=0, uygun=17); v["isler"]["tani/basamak"]["basamak"]["genelleniyor"] = dict(var=None, ortalama=None, ar95=None); v["isler"]["tani/basamak"].update(kanitin_azaldigi="genelleniyor", olculemedi=True)
        k, m, _ = self.k(ayar=yok); self.assertIn("Ayrılmış panel ölçülemedi", m); self.assertIn("17 bulundu", m); self.assertNotIn("genelleme", k["mimari_kural"])

    def test_eksik_fazla_cift_veya_hatali_olcumde_sonuc_yok(self):
        asil = self.v(kay=dict(E=20))
        def dene(f):
            v = json.loads(json.dumps(asil)); f(v["isler"])
            with self.assertRaises(D.BozukKayit): D.rapor_uret(v, self.yapi)
        dene(lambda I: [I.pop(k) for k in list(I) if "/E/" in k and k.startswith("p2/3")]); dene(lambda I: I.update({"p2/5/E/0": I["p2/4/E/0"]})); dene(lambda I: I.update({"p2/2/E/1": I["p2/2/E/0"]})); dene(lambda I: I.pop("p2/1/E_gecmissiz/0")); dene(lambda I: I.pop("ic/2")); dene(lambda I: I.pop("egitim/2/C/2")); dene(lambda I: I.update({"egitim/5/C/2": 1}))
        dene(lambda I: I["p2/1/C/0"]["odul"].pop()); dene(lambda I: I["p1/1/B/1"]["maliyet"].__setitem__(5, float("nan"))); dene(lambda I: I["p2/1/A/3"].pop("uzunluk")); dene(lambda I: I["p2/1/D/1"]["su_dusuk_1_8"].__setitem__(0, 3)); dene(lambda I: I["p2/1/D/1"]["kriz_ilk_1_8_basari"].__setitem__(0, 0))
        E = lambda v, k: v["isler"][f"egitim/{k}"]
        for ad, f in dict(gecis=lambda v: E(v, "2/E/1").update(gecis=63), adam=lambda v: E(v, "3/D/2").update(adam_t=9), yol=lambda v: E(v, "3/D/2").update(adam_t_yol=9), tahmin=lambda v: E(v, "1/C/2").update(adam_t_yard=99), baslangic=lambda v: E(v, "1/B/1").update(baslangic="x"), tensor=lambda v: E(v, "2/B/1").update(yeni_tensor="x"), bag=lambda v: E(v, "2/B/2").update(ilk_donem_agirlik="x"), mimari=lambda v: E(v, "4/E/1").update(mimari="mevcut-97618"),
                          oran=lambda v: E(v, "4/E/1").update(en_buyuk_ilk_oran=.5), durum=lambda v: E(v, "4/E/1").update(en_buyuk_durum_farki=.5), dunya=lambda v: v["isler"]["dunyalar"]["kimlikler"]["panel2_2"].__setitem__(0, "a1_0"), temiz=lambda v: v["isler"]["temiz/1"].update(E=.1), sizinti=lambda v: v["isler"]["ic/1"]["karar"]["B"]["sifir"].update(logit_en_buyuk=1e-9), hedef=lambda v: v["ortak"]["tampon"].update(D="9"),
                          donus=lambda v: v["ortak"]["sinyal"][1]["donus"].update(tek_dunya_tam_sayilar_ayni=False), ayni_akis=lambda v: [E(v, f"2/{k}/1").update(baslangic=E(v, "1/A/1")["baslangic"]) for k in D.KOLLAR]).items():
            v = json.loads(json.dumps(asil)); f(v); C = D.rapor_uret(v, self.yapi)[0]; self.assertEqual((C["karar"]["hukum"], C["karar"]["mimari_kural"]), ("GEÇERSİZ", ["gecersiz"]), ad)

if __name__ == "__main__":
    unittest.main(verbosity=2)
