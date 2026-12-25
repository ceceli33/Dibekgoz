"""Dibekgoz 006B · Ders 4G otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4g.py ogrenci.npz Dibekgoz_006B_Ders4F_T4.py [4F_klasoru] [test adı …]
  ogrenci.npz: depodaki okul/ogrenci.npz. İkinci dosya 4F'nin teslim edilen kodudur; korunan işlevler onunla karşılaştırılır, yapay 4F kaydı onunla yazılır.
  4F_klasoru (isteğe bağlı): gerçek 4F koşu dosyaları ile ders_0003.npz; verilirse gerçek 12 kopya ve gerçek E ağırlığı da sınanır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile de çalışır. Drive'a dokunmaz, her şey geçici klasördedir. Yapay öğrenciler yalnız bu düzenektedir."""
import contextlib, hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time, unittest, ast
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


D = modul("d4g", KOK / "Dibekgoz_006B_Ders4G_T4.py")
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py")) or Path(x).is_dir()]
for x in _a: sys.argv.remove(x)
TOHUM, F4_YOL = Path(_a[0]).read_bytes(), Path(_a[1])
GERCEK = Path(_a[2]) if len(_a) > 2 else None
D.kurulum()
F4 = modul("d4f", F4_YOL)
TA = D.tohum_oku(TOHUM)[0]
GERCEK_PLAN, GERCEK_AYAR, GERCEK_4F, GERCEK_KAYNAK = dict(D.PLAN), dict(D.AYAR), json.loads(json.dumps(D.DERS4F)), dict(D.KAYNAK)
A = dict(D.AYAR, N=4, T=8, MINI=2, UFUK=2, YUVA=8, YAZ=2, OLC_N=4, OLC_T=90)
PLAN = dict(D.PLAN, KAL_DUNYA=48, BLOK=2, BLOK_DUNYA=48, ALICI=24, C_DUNYA=12, PARTI=48, DAL_GRUP=8, TEKRAR=2, SONDA_EN_AZ=2, SONDA_KARISIK=2, BOOT=400, EN_AZ_ESLESME=6, EN_AZ_BLOK=2, EN_AZ_YON=0, SMD=9., TOK_EN_AZ=1)
D.ESKI_PANEL, D.ESKI_EGITIM = {D.ANAHTAR["panel2_1"]: 1}, (9045013,)
M = D.motor_kur(A, TA); M.PLAN = dict(PLAN, **D.DERS4F["plan"])
jax, jnp = M.jax, M.jnp
G = D.arac_kur(M)                                     # gerçek Craftax
GPU, TAKLIT = jax.default_backend() == "gpu", jax.default_backend() == "taklit"
TOL = 1e-4 if GPU else 1e-5
ASIL_ARAC, ASIL_ON = D.arac_kur, D.on_kontrol


def sessiz(f, *a, **k):
    c = io.StringIO()
    with contextlib.redirect_stdout(c):
        r = f(*a, **k)
    return r, c.getvalue()


class HizliOyun:
    """Craftax Classic kurallarının mobsuz, kum–su–kaya haritasında NumPy ile toplu yürüyen eşdeğeri. YALNIZ test hızı içindir; gerçek Craftax ile adım adım karşılaştırılır (test_hizli_oyun_gercek_craftax_ile_ayni)."""
    def __init__(self, M, G, su=(4, 6), hasar=.004, harita=None, golet=26):
        self.M, self.su, self.hasar, self.harita, self.golet = M, su, hasar, harita, golet
        from craftax.craftax_classic.constants import BlockType
        self.B = BlockType
        self.taban = jax.tree_util.tree_map(lambda x: np.array(x), M.dogur(jax.random.PRNGKey(1), 1)[1])

    def dunya(self, k0, k1, i):
        """Kök anahtar ve dünya numarasından kararlı harita ve beden."""
        g = np.random.default_rng([int(k0), int(k1), int(i)])
        if self.harita is not None:
            return self.harita(g, i)
        m = np.full((64, 64), self.B.SAND.value, np.int32)
        m[g.random((64, 64)) < .06] = self.B.STONE.value
        for i in range(self.golet):
            r, c = g.integers(1, 61, 2) if i or self.golet > 20 else np.array([32, 32]) + np.array([[0, -4], [0, 4], [-3, 0], [3, 0]])[g.integers(4)]; m[r:r + g.integers(1, 3), c:c + g.integers(1, 3)] = self.B.WATER.value
        m[31:34, 31:34] = self.B.SAND.value
        return m, dict(player_drink=int(g.integers(*self.su)), player_thirst=float(g.integers(0, 19)), player_direction=int(g.integers(1, 5)), player_health=9, player_food=int(g.integers(6, 10)), player_energy=int(g.integers(5, 10)), player_position=[32, 32])

    def durum(self, w):
        n = len(w); t = jax.tree_util.tree_map(lambda x: jnp.asarray(np.repeat(x, n, 0)), self.taban)
        bos = lambda m: m.replace(mask=jnp.zeros_like(m.mask), position=jnp.zeros_like(m.position))
        d = {k: jnp.asarray(np.array([q[1][k] for q in w], getattr(self.taban, k).dtype)) for k in w[0][1]}
        return self.M.guclu(t.replace(map=jnp.asarray(np.stack([q[0] for q in w])), zombies=bos(t.zombies), cows=bos(t.cows), skeletons=bos(t.skeletons), arrows=bos(t.arrows), **d))

    def gozlem(self, d):
        v = lambda x: np.asarray(x.v if hasattr(x, "v") else x)
        m, p = v(d.map), v(d.player_position); n = len(m); q = np.pad(m, ((0, 0), (9, 9), (9, 9)), constant_values=self.B.OUT_OF_BOUNDS.value)
        r, c = p[:, 0, None, None] + 9 - 3 + np.arange(7)[None, :, None], p[:, 1, None, None] + 9 - 4 + np.arange(9)[None, None]
        o = np.zeros((n, 1345), np.float32); g = q[np.arange(n)[:, None, None], r, c]
        h = np.zeros((n, 7, 9, 21), np.float32); np.put_along_axis(h, g[..., None], 1., 3); o[:, :1323] = h.reshape(n, -1)
        iht = np.stack([v(d.player_health), v(d.player_food), v(d.player_drink), v(d.player_energy)], 1); o[:, 1335:1339] = (iht.astype(np.float16) / np.float16(10.)).astype(np.float32)
        o[np.arange(n), 1339 + v(d.player_direction) - 1] = 1; o[:, 1343], o[:, 1344] = v(d.light_level), v(d.is_sleeping)
        return jnp.asarray(o)

    def baslat(self, kd, no):
        k = np.asarray(kd.v if hasattr(kd, "v") else kd); d = self.durum([self.dunya(*k, i) for i in np.asarray(no.v if hasattr(no, "v") else no)])
        return self.gozlem(d), d

    def oyna_k(self, kk, d, o, a, n):
        v, B = lambda x: np.asarray(x.v if hasattr(x, "v") else x), self.B
        uy, a0, s = v(d.is_sleeping), v(a), np.arange(n); a_ = np.where(uy, 0, a0); m, p, yon = v(d.map), v(d.player_position), v(d.player_direction)
        V = np.array([[0, 0], [0, -1], [0, 1], [-1, 0], [1, 0]])
        su, sus = v(d.player_drink).copy(), v(d.player_thirst).copy(); h = p + V[yon]; ic = (a_ == 5) & (m[s, h[:, 0].clip(0, 63), h[:, 1].clip(0, 63)] == B.WATER.value)
        su, sus = np.where(ic, np.minimum(9, su + 1), su), np.where(ic, 0., sus)
        har = np.where(a_ < 5, a_, 0); q = p + V[har]; ici = ((q >= 0) & (q < 64)).all(1); w = m[s, q[:, 0].clip(0, 63), q[:, 1].clip(0, 63)]; p2 = np.where((ici & (w == B.SAND.value))[:, None], q, p); yon2 = np.where(har > 0, har, yon)
        can, bes, en = v(d.player_health), v(d.player_food), v(d.player_energy); ac, yor, iy = v(d.player_hunger), v(d.player_fatigue), v(d.player_recover)
        u = uy | ((a_ == 6) & (en < 9)); uyan = (en >= 9) & u; u = u & ~uyan; ar = np.where(u, .5, 1.)
        ac = ac + ar; bes, ac = np.where(ac > 25, np.maximum(bes - 1, 0), bes), np.where(ac > 25, 0., ac)
        sus = sus + ar; su, sus = np.where(sus > 20, np.maximum(su - 1, 0), su), np.where(sus > 20, 0., sus)
        yor = np.where(u, np.minimum(yor - 1, 0), yor + 1); en, yor = np.where(yor > 30, np.maximum(en - 1, 0), en), np.where(yor > 30, 0., yor); en, yor = np.where(yor < -10, np.minimum(en + 1, 9), en), np.where(yor < -10, 0., yor)
        iyi = (bes > 0) & (su > 0) & ((en > 0) | u); iy = iy + np.where(iyi, np.where(u, 2., 1.), np.where(u, -.5, -1.))
        can, iy = np.where(iy > 25, np.minimum(can + 1, 9), can), np.where(iy > 25, 0., iy); can, iy = np.where(iy < -15, can - 1, can), np.where(iy < -15, 0., iy)
        r = v(kk)[:, 1].astype(np.float64) / 2 ** 32; can = np.maximum(np.where(r < self.hasar, can - 3, can), 0)
        t = v(d.timestep) + 1; f = lambda x, y: jnp.asarray(np.asarray(x).astype(v(y).dtype)); ba = np.array(v(d.achievements)); ba[:, 4] |= ic; ba[:, 15] |= uyan
        isik = 1 - np.abs(np.cos(np.pi * ((t / 300) % 1 + .3))) ** 3
        d2 = d.replace(player_position=f(p2, d.player_position), player_direction=f(yon2, d.player_direction), player_health=f(can, d.player_health), player_food=f(bes, d.player_food), player_drink=f(su, d.player_drink), player_energy=f(en, d.player_energy), is_sleeping=f(u, d.is_sleeping),
                       player_hunger=f(ac, d.player_hunger), player_thirst=f(sus, d.player_thirst), player_fatigue=f(yor, d.player_fatigue), player_recover=f(iy, d.player_recover), timestep=f(t, d.timestep), achievements=f(ba, d.achievements), light_level=f(isik, d.light_level))
        o2 = self.gozlem(d2); fark = np.round((v(o2)[:, 1335:1339] - v(o)[:, 1335:1339]) * 10.).astype(np.float32); ol = can <= 0; bit = ol | (t >= 10000)
        od = ((ba.sum(1) - v(d.achievements).sum(1)) + (can - v(d.player_health)) * .1).astype(np.float32)
        j = jnp.asarray
        return o2, d2, dict(odul=j(od), bitti=j(bit), olum=j(ol), sure=j(bit & ~ol), lav=j(np.zeros(n, bool)), hasar=j(np.maximum(-fark[:, 0], 0.)), yeme=j(fark[:, 1] > 0), icme=j(fark[:, 2] > 0), dinlenme=j(fark[:, 3] > 0), fark=j(fark))

    def tak(self, G):
        """Aynı ölçüm kodu, hızlı oyun."""
        self.M.oyna_k = self.oyna_k
        return SimpleNamespace(**dict(vars(G), baslat=self.baslat, yurunebilir=self.yurunebilir))

    def yurunebilir(self, d):
        m, p = np.pad(np.asarray(d.map), ((0, 0), (1, 1), (1, 1))), np.asarray(d.player_position) + 1; return np.stack([m[np.arange(len(m)), p[:, 0] + r, p[:, 1] + c] == self.B.SAND.value for r, c in ((0, -1), (0, 1), (-1, 0), (1, 0))], 1)


class YapayOgrenci:
    """YAPAY KONTROL, yalnız test: m'nin ilk iki bileşeni son görülen suyun göreli yerini taşır. kazanc > 0: hatırlanan yöne yürür; 0: hatırlar ama kullanmaz; < 0: tersine yürür.
    Ağın geri kalanı (gözlem, kapı çıktıları, biçimler) gerçek ölçüm koduyla aynı arayüzdedir."""
    def __init__(self, M, G, kazanc):
        V = jnp.asarray(np.array([[0, 0], [0, -1], [0, 1], [-1, 0], [1, 0]], np.float32))

        def ag_yol(p, B, mk, o, gc, m):
            (l, v, r, w), ic = M.ag_tam(p, B, mk, o, gc)
            n = o.shape[0]; gor, sap = G.su_gor(o); q = mk[4] * m
            yer = jnp.where(gor[:, None], sap.astype(jnp.float32) / 10., q[:, :2] - gc[:, :5] @ V / 10. * q[:, 2:3])
            var = jnp.where(gor, 1., q[:, 2])
            m2 = jnp.concatenate([yer, var[:, None], jnp.zeros((n, D.DURUM - 3), jnp.float32)], 1)
            yon = G.yon_bul(jnp.round(yer * 10.).astype(jnp.int32)); hedef = jax.nn.one_hot(yon + 1, 17) * (yon >= 0)[:, None]
            bak = o[:, 1339:1343].argmax(1); bitisik = gor & (jnp.abs(sap).sum(1) == 1) & (bak == yon)
            tok = o[:, 1337] > .35                       # susuz değilken görünen sudan uzaklaşır: olaylar suyun görüşten çıktığı anlara düşer
            uzak = jax.nn.one_hot((yon ^ 1) + 1, 17) * (gor & (yon >= 0))[:, None] * 4.
            temel = jnp.where(tok[:, None], uzak, jnp.where(bitisik[:, None], jax.nn.one_hot(jnp.full(n, 5), 17) * 8., hedef * 5. * gor[:, None])) + jax.nn.one_hot(jnp.full(n, 1), 17) * .2 + (jnp.arange(17) < 5).astype(jnp.float32)[None] * 2.
            katki = hedef * (kazanc * var * (1 - gor.astype(jnp.float32)))[:, None]
            yari = jnp.full((n, D.DURUM), .5)
            return (temel + mk[3] * katki, v, r, w), dict(ic, m=m2, b=m2, z=yari, k=yari, temel=temel, katki=katki, tahmin=l)
        self.ag_yol = ag_yol
        self.ileri = lambda p, B, mk, o, gc, m: (lambda c: (c[0], c[1], c[1]["m"]))(ag_yol(p, B, mk, o, gc, m))
        self.tek_karar = jax.jit(lambda p, B, mk, o, gc, m: (lambda c: dict(logit=c[0][0], lp=jax.nn.log_softmax(c[0][0]), deger=c[0][1], risk=c[0][2], w=c[0][3], m=c[1]["m"], b=c[1]["b"], tahmin=c[1]["tahmin"]))(ag_yol(p, B, mk, o, gc, m)))


def hizli_motor(ayar=None, plan=None, kazanc=None, **oyun):
    """Ölçüm kodunun aynısı, hızlı oyunla; istenirse yapay öğrenciyle."""
    if kazanc is not None: oyun = dict(dict(golet=5, hasar=.001, su=(4, 7)), **oyun)
    m = D.motor_kur(dict(A, **(ayar or {})), TA); m.PLAN = dict(PLAN, **(plan or {}), **D.DERS4F["plan"])
    g0 = ASIL_ARAC(m); h = HizliOyun(m, g0, **oyun); g = h.tak(g0)
    if kazanc is not None:
        y = YapayOgrenci(m, g0, kazanc); m.ag_yol, m.ileri, m.tek_karar = y.ag_yol, y.ileri, y.tek_karar
    m.hizli, m.G = h, g
    return m, g


def rastgele_kopya(m, r=1, kol="E", tohum=0):
    """Şekli gerçek, içeriği rastgele kapılı kopya; 64 yuvası dolu."""
    g = np.random.default_rng([tohum, r, "CDE".index(kol)]); y = {k: jnp.asarray(v) for k, v in m.par0.items()}; kp = D.kapi_baslangici(m, r)
    par = dict(y, eylem_w=y["eylem_w"] * 40., **dict(kp, yv_w=jnp.asarray(g.normal(size=(D.DURUM, 17)).astype(np.float32) * .6))); Y = A["YUVA"]
    B = dict(obs=jnp.asarray(g.random((Y, 1345), np.float32)), sonuc=jnp.asarray(g.random((Y, 4), np.float32)), eylem=jnp.asarray(g.integers(17, size=Y).astype(np.int32)), oncelik=jnp.ones(Y, jnp.float32), sayi=jnp.ones(Y, jnp.int32), dolu=jnp.ones(Y, bool))
    return dict(par=par, bellek=B, agirlik=D.agirlik_id(par), bellek_ozeti=D.agac_ozeti(B), dolu_yuva=Y, dosya=f"akis{r}_{kol}_48.npz", kol=kol, akis=r)


KORUNAN_IC = "guclu sec ilk_par govde eski_oku birim ag_tam ag dogur oyna oyna_k doluluk maliyet iz_bos iz_guncelle su_yasi kriz_bos kriz_adim gecici_yap ilk_durum gercek_q durum_bos hucre ag_yol ileri dizi_ileri dizi_calistir tek_karar hasar_ayir olc".split()
KORUNAN_UST = "tohum_oku eski_referans duzle topla ozet256 ac agirlik_id kurulum craftax_ayni kol_maske kapi_baslangici akis_sablonu akis_yukle adam_denetle parti_olc hucre_bagimsiz numpyye agac_ozeti".split()


def islevler(yol):
    s = Path(yol).read_text("utf-8"); t = ast.parse(s); y = {q.name: ast.get_source_segment(s, q) for q in t.body if isinstance(q, (ast.FunctionDef, ast.ClassDef))}
    mk = next(q for q in t.body if isinstance(q, ast.FunctionDef) and q.name == "motor_kur"); return s, y, {q.name: ast.get_source_segment(s, q) for q in mk.body if isinstance(q, ast.FunctionDef)}


class Defter(unittest.TestCase):
    def test_tek_hucre_ve_yasak_yollar(self):
        n = json.loads((KOK / "Dibekgoz_006B_Ders4G_T4.ipynb").read_text("utf-8")); k = ["".join(c["source"]) for c in n["cells"] if c["cell_type"] == "code"]
        self.assertEqual(len(k), 1); self.assertEqual(k[0], (KOK / "Dibekgoz_006B_Ders4G_T4.py").read_text("utf-8")); compile(k[0], "h", "exec")
        self.assertTrue("\nYALNIZ_PROVA = False" in k[0] and "\nZORLA_DEVAM = False" in k[0]); self.assertEqual((n["metadata"]["colab"]["gpuType"], n["metadata"]["accelerator"]), ("T4", "GPU"))
        for yasak in ("api.github.com", "DIBEKGOZ_TOKEN", "pickle=True", "drive.google.com", "permissions", "@@", "requests.", "urllib", "value_and_grad", "jax.grad", "blok_dizi", "adam_dizi", "ppo_kaybi", "def adam(", "shutil.rmtree"): self.assertFalse(yasak in k[0], yasak)
        self.assertFalse([q for q in ast.walk(ast.parse(k[0])) if isinstance(q, ast.Call) and getattr(q.func, "id", "") == "hash"])
        i = re.search(r'KOD_OZETI = "(\w{16})"', k[0]); self.assertEqual(hashlib.sha256(k[0].replace(i.group(1), "@@KOD_OZETI@@").encode()).hexdigest()[:16], i.group(1))

    def test_korunan_islevler_4F_ile_bayt_bayt_ayni(self):
        s4, u4, i4 = islevler(F4_YOL); _, u, i = islevler(KOK / "Dibekgoz_006B_Ders4G_T4.py")
        self.assertEqual(hashlib.sha256(s4.encode()).hexdigest(), GERCEK_4F["kod"])
        for a in KORUNAN_IC: self.assertEqual(i[a], i4[a], a)
        for a in KORUNAN_UST: self.assertEqual(u[a], u4[a], a)
        self.assertEqual(set(i), set(KORUNAN_IC)); self.assertEqual({k: D.AYAR[k] for k in D.AYAR}, F4.AYAR); self.assertEqual((D.TOL, D.LP_TOL, D.DURUM_TOL, D.EYLEM_SAPMA), (F4.TOL, F4.LP_TOL, F4.DURUM_TOL, F4.EYLEM_SAPMA)); self.assertEqual(D.KAYNAK, F4.KAYNAK)
        self.assertEqual({k: v for k, v in F4.ANAHTAR.items() if k in D.ANAHTAR}, D.ANAHTAR)

    def test_plan_talimattaki_gibi(self):
        p = GERCEK_PLAN; al = lambda *k: tuple(p[q] for q in k)
        self.assertEqual(al("AKIS", "KAL_DUNYA", "BLOK", "BLOK_DUNYA", "ALICI", "C_DUNYA", "VERICI_KAYIT", "VERICI_KULLANIM", "TEKRAR", "DAL_UFUK", "TOK_SU", "SONDA_C", "SONDA_EN_AZ", "BOOT", "GECERSIZ"), (4, 256, 16, 128, 64, 128, 4, 4, 4, 32, 6, 1., 10, 20000, .01))
        self.assertEqual(al("EN_AZ_ESLESME", "EN_AZ_BLOK", "EN_AZ_YON", "SMD"), (64, 8, 5, .2)); self.assertEqual((D.KRITIK, D.KRIZ_PENCERE, GERCEK_AYAR["OLC_T"], GERCEK_AYAR["YUVA"]), (3, 32, 2048, 64)); self.assertEqual(D.KOLLAR, ("E", "D"))
        self.assertEqual((GERCEK_4F["deney"], GERCEK_4F["tamam"][:8], GERCEK_4F["json"][:8], GERCEK_4F["md"][:8], GERCEK_4F["kod"][:8]), ("289be4a5378d", "1bd79169", "ac186317", "f3d05109", "e0b671ee")); self.assertEqual(GERCEK_4F["bulgu"], dict(ortak=dict(satir=29024, sifir=157, baska=3), kendi=dict(satir=61045, sifir=604, baska=5)))
        self.assertEqual(D.kol_maske("E", yeni=1), (1., 1., 1., 1., 1.)); self.assertEqual(D.kol_maske("C", yeni=1), (1., 1., 1., 1., 0.)); self.assertEqual(D.kol_maske("E", yeni=1, gecmis=0.), (1., 1., 1., 1., 0.))
        from scipy.stats import t; self.assertAlmostEqual(D.T3_95, t.ppf(.975, 3), places=8); self.assertAlmostEqual(D.T3_975, t.ppf(.9875, 3), places=8)

    def test_anahtarlar_kararli_ayrik_ve_carpisma_yakalanir(self):
        y = D.anahtar_plani(GERCEK_PLAN); self.assertEqual(len(y), 5 * len(D.isler_listesi(GERCEK_PLAN))); self.assertEqual(len(D.isler_listesi(GERCEK_PLAN)), 1 + 4 * 18)
        self.assertEqual(D.kok_ozeti("blok", 1, 0, "dunya"), hashlib.sha256(b"4G-v1|blok|akis=1|blok=0|dunya").digest()[:8])
        k = f"import sys,importlib.util as u;s=u.spec_from_file_location('x',{str(KOK / 'Dibekgoz_006B_Ders4G_T4.py')!r});m=u.module_from_spec(s);sys.modules['x']=m;s.loader.exec_module(m);print(m.kok_ozeti('blok',2,7,'dal-cevre').hex(),m.kimlik_kur(m.AYAR,m.PLAN,m.KAYNAK,m.DERS4F)[0])"
        c = {subprocess.run([sys.executable, "-c", k], env=dict(os.environ, PYTHONHASHSEED=t), capture_output=True, text=True).stdout for t in ("1", "2")}; self.assertEqual(len(c), 1); self.assertIn(D.kok_ozeti("blok", 2, 7, "dal-cevre").hex(), c.pop())
        with mock.patch.object(D, "kok_ozeti", lambda *a: b"12345678"):
            with self.assertRaisesRegex(D.DersHatasi, "çakışması"): D.anahtar_plani(PLAN)
        with mock.patch.object(D, "kok_ozeti", lambda *a: b"\0\0\0\0" + hashlib.sha256(repr(a).encode()).digest()[:4]):
            with self.assertRaisesRegex(D.DersHatasi, "eski tohum"): D.anahtar_plani(PLAN)
        with self.assertRaises(D.DersHatasi): D.kok_ozeti("blok", 1, 0, "K")            # müdahale koşulu anahtar türü olamaz

    def test_kimlik_her_karari_kapsar(self):
        k = lambda p=GERCEK_PLAN, a=GERCEK_AYAR, q=GERCEK_KAYNAK, f=GERCEK_4F: D.kimlik_kur(a, p, q, f)[0]; t = k()
        for ad in GERCEK_PLAN: self.assertNotEqual(t, k(dict(GERCEK_PLAN, **{ad: GERCEK_PLAN[ad] * 2})), ad)
        self.assertNotEqual(t, k(a=dict(GERCEK_AYAR, OLC_T=9))); self.assertNotEqual(t, k(q=dict(GERCEK_KAYNAK, npz="x"))); self.assertNotEqual(t, k(f=dict(GERCEK_4F, tamam="x")))
        for ad in ("KOD_OZETI", "KURAL", "HIPOTEZLER", "ANAHTAR_SURUMU", "ANALIZ_TOHUMU", "CIFTLER", "LP_TOL", "ESLEME_OLCUSU", "KRIZ_SINIF"):
            v = getattr(D, ad)
            with mock.patch.object(D, ad, v + "x" if isinstance(v, str) else v + 1 if isinstance(v, (int, float)) else dict(v, x=1) if isinstance(v, dict) else v[:-1]): self.assertNotEqual(t, k(), ad)


class Cekirdek(unittest.TestCase):
    def test_gomulu_gercek_cekirdek_sinamalari(self):
        """Colab ön kontrolünde gerçek JAX ile çalışacak sınamaların aynısı."""
        g = D.cekirdek_sinamalari(M, G, rastgele_kopya(M), TA); self.assertEqual(len(g), 12); self.assertEqual(len(set(g)), 12)

    def test_yol_denkligi_ve_bozulunca_yakalanir(self):
        K = rastgele_kopya(M); y = D.yol_denkligi(M, G, K, adim=10, n=3); self.assertGreater(y["satir"], 20); self.assertLess(max(y["dizi_lp"], y["bagimsiz_m"], y["tek_m"]), 1e-5); self.assertEqual(y["h_gecmisten_bagimsiz"], 0)
        a = M.tek_karar
        try:
            M.tek_karar = lambda p, B, mk, o, gc, m: a(p, B, mk, o, gc, m * 0.)
            with self.assertRaisesRegex(D.DersHatasi, "ayrıldı"): D.yol_denkligi(M, G, K, adim=10, n=3)
        finally: M.tek_karar = a

    def test_4F_kodu_ile_ayni_karar_ve_ayni_parti(self):
        m4 = F4.motor_kur(A, TA); K = rastgele_kopya(M); r = np.random.default_rng(1); o = jnp.asarray(np.asarray(M.dogur(jax.random.PRNGKey(3), 4)[0])); gc, q = jnp.asarray(r.random((4, 21), np.float32)), jnp.asarray(np.tanh(r.normal(size=(4, 32))).astype(np.float32))
        for kol in "CDE":
            mk = G.maske(kol); a, b = [e.tek_karar(K["par"], K["bellek"], mk, o, gc, q) for e in (m4, M)]
            for k in ("logit", "m", "lp", "w"): np.testing.assert_array_equal(np.asarray(a[k]), np.asarray(b[k]))
        k = dict(maske=D.kol_maske("E", yeni=1), no=D.ANAHTAR["panel2_1"], parti=0); m4.PLAN = F4.PLAN
        a = F4.parti_olc(m4, K["par"], K["bellek"], k["maske"], k["no"], 0)[0]; ks = SimpleNamespace(bek4f=D.DERS4F, durum4f=dict(isler={"p2/1/E/0": a}))
        y = D.kayitli_parti_denetimi(M, G, K, ks); self.assertEqual((y["birebir_dunya"], y["toplayici_ayni_dunya"], y["dunya"]), (4, 4, 4)); self.assertGreater(y["alan"], 80)
        boz = dict(a, uzunluk=[a["uzunluk"][0] + 1] + a["uzunluk"][1:]); ks.durum4f["isler"]["p2/1/E/0"] = boz
        with self.assertRaisesRegex(D.DersHatasi, "3/4 dünya aynı"): D.kayitli_parti_denetimi(M, G, K, ks)
        ks.durum4f["isler"]["p2/1/E/0"] = a
        with mock.patch.object(G, "topla_4f", lambda *q: dict(ASIL_TOPLA(*q), uzunluk=jnp.zeros(4, jnp.int32))):
            with self.assertRaisesRegex(D.DersHatasi, "toplayıcısı"): D.kayitli_parti_denetimi(M, G, K, ks)

    def test_hizli_oyun_gercek_craftax_ile_ayni(self):
        """Test hızlandırıcısı, kum–su–kaya haritasında gerçek Craftax ile gözlem, beden, konum, ödül ve olaylarda aynıdır (yaratık hasarı kapalı)."""
        n, T = 6, 60; h = HizliOyun(M, G, hasar=0., harita=lambda g, i: (kum((32, 33), (31, 31), (35, 30), kaya=[(33, 32)]), dict(player_drink=4 + i % 3, player_thirst=float(i * 3), player_direction=1 + i % 4, player_health=6, player_food=1 + i, player_energy=8, player_position=[32, 32]))); o, d = h.baslat(np.array([5, 6], np.uint32), np.arange(n)); o2, d2 = o, d; r = np.random.default_rng(3)
        d2 = d2.replace(player_fatigue=jnp.asarray(np.full(n, 29, np.float32))); d = d.replace(player_fatigue=jnp.asarray(np.full(n, 29, np.float32))); ic = uy = 0
        gor = np.asarray(jax.vmap(M.env.get_obs)(d)); np.testing.assert_array_equal(gor.astype(np.float32), np.asarray(o))
        for t in range(T):
            a = jnp.asarray(r.choice([0, 1, 2, 3, 4, 5, 6], n, p=[.05, .2, .2, .2, .2, .13, .02]).astype(np.int32)); k = jax.random.split(jax.random.PRNGKey(t), n)
            a1, d, x = h.oyna_k(k, d, o, a, n); a2, d2, y = M.oyna_k(k, d2, o2, a, n)
            np.testing.assert_allclose(np.asarray(a1), np.asarray(a2), atol=1e-6)
            for q in ("map", "player_position", "player_direction", "player_health", "player_food", "player_drink", "player_energy", "is_sleeping", "player_hunger", "player_thirst", "player_fatigue", "player_recover", "timestep", "achievements"): np.testing.assert_array_equal(np.asarray(getattr(d, q)), np.asarray(getattr(d2, q)), q)
            for q in x: np.testing.assert_allclose(np.asarray(x[q]).astype(float), np.asarray(y[q]).astype(float), atol=1e-6, err_msg=q)
            o, o2 = a1, a2; ic += int(np.asarray(x["icme"]).sum()); uy += int(np.asarray(d.is_sleeping).sum())
            np.testing.assert_array_equal(h.yurunebilir(d), np.asarray(G.yurunebilir(d2)) if t % 10 == 0 else h.yurunebilir(d))
        self.assertGreater(ic, 0); self.assertGreater(uy, 0)


ASIL_TOPLA = G.topla_4f


def senaryo(harita, eylem, beden, T=None):
    """Yazılı oyun: her dünya kendi haritası, bedeni ve eylem dizisiyle. Ölçüm kodu aynıdır; yalnız ağın logitleri senaryodan gelir. m = karar sayısı."""
    n = len(eylem); m, g = hizli_motor(ayar=dict(OLC_T=T or max(map(len, eylem)) + 34), harita=lambda rg, i: (harita[i], dict(dict(player_drink=4, player_thirst=0., player_direction=2, player_health=9, player_food=9, player_energy=9, player_position=[32, 32]), **beden[i])), hasar=0.)
    L = max(map(len, eylem)); s = jnp.asarray(np.array([list(e) + [0] * (L + 40 - len(e)) for e in eylem], np.int32))

    def ileri(p, B, mk, o, gc, q):
        t = q[:, 0].astype(jnp.int32); k = o.shape[0] // n
        l = jax.nn.one_hot(jnp.asarray(np.repeat(np.arange(n), k)) * 0 + s[jnp.asarray(np.repeat(np.arange(n), k)), t], 17) * 1e4
        return (l, l[:, 0], l[:, :2], l[:, :8]), dict(x=l), q + 1.
    m.ileri = ileri
    P = rastgele_kopya(m); no = jnp.arange(n, dtype=jnp.int32); k = {t: g.kok("deneme", 0, 0, t) for t in D.TURLER}
    o, d = g.baslat(k["dunya"], no); R = dict(g.topla(P["par"], P["bellek"], g.maske("E"), o, d, k["eylem"], k["cevre"], no)); durum = R.pop("durum")
    return SimpleNamespace(M=m, G=g, P=P, H=jax.device_get(R), durum=durum, n=n, k=k, T=lambda: D.olay_tablosu(jax.device_get(R)["olay"], np.arange(4)[None] < np.asarray(R["uygun"])[:, None], np.arange(n)))


def kum(*su, kaya=()):
    m = np.full((64, 64), D_KUM, np.int32)
    for r, c in su: m[r, c] = D_SU
    for r, c in kaya: m[r, c] = D_KAYA
    return m


from craftax.craftax_classic.constants import BlockType as _B
D_KUM, D_SU, D_KAYA = _B.SAND.value, _B.WATER.value, _B.STONE.value
SOL, SAG, YUKARI, ASAGI, DO, UYU, DUR = 1, 2, 3, 4, 5, 6, 0


class Olay(unittest.TestCase):
    """Yazılı oyunlarla olay seçimi. Susuzluk 20'yi aşınca su bir azalır: thirst = 20 − k ile kriz k + 1. geçişte başlar."""
    def test_dort_yon_engel_ve_goruse_donus(self):
        # Su (32,36) görünür (4 sütun). Sola 1 adım: görünmez olur. Kriz 3. geçişte.
        H = [kum((32, 36)), kum((32, 28)), kum((35, 32)), kum((29, 32)), kum((32, 36), kaya=[(32, 31)]), kum((32, 36)), kum((35, 36))]
        e = [[SOL, SOL, DUR, DUR], [SAG, SAG, DUR, DUR], [YUKARI, YUKARI, DUR, DUR], [ASAGI, ASAGI, DUR, DUR], [SOL, SOL, DUR, DUR], [SOL, SAG, DUR, DUR], [YUKARI, SOL, DUR, DUR]]
        s = senaryo(H, e, [dict(player_thirst=18.)] * 7); T = s.T(); y = {int(w): i for i, w in enumerate(T["dunya"])}
        self.assertEqual(s.H["uygun"].tolist(), [1, 1, 1, 1, 0, 0, 1])                                   # 4: kayaya çarptı, su hep görünür; 5: görüşe döndü
        self.assertEqual([D.YONLER[T["yon"][y[w]]] for w in (0, 1, 2, 3)], ["sağ", "sol", "aşağı", "yukarı"]); self.assertEqual([T["vek"][y[w]].tolist() for w in (0, 1, 2, 3)], [[0, 6], [0, -6], [5, 0], [-5, 0]])
        self.assertEqual(T["yon"][y[6]], 1); self.assertEqual(T["vek"][y[6]].tolist(), [4, 5]); self.assertEqual(T["yas"][y[0]], 3); self.assertEqual(T["su"].tolist(), [3] * 5)
        for w in (4, 5): self.assertEqual(s.H["sinif"][w].tolist(), [int(k == "su_gorunur") for k in D.KRIZ_SINIF])
        self.assertEqual(T["gecikme"][y[0]], 3); self.assertEqual(T["m"][:, 0].tolist(), [3.] * 5)          # m_once: üç karar geçmiş, dördüncü henüz yazılmadı

    def test_eksen_esitliginde_yatay_ve_engele_carpan_hareket(self):
        # Hedef hücre (35,36). Bir yukarı → (31,32); vektör (4,4): eşitlik → yatay sağ. İkinci dünyada sola giderken kaya: hareket yok.
        s = senaryo([kum((35, 36)), kum((35, 36), kaya=[(31, 31), (31, 33)])], [[YUKARI, DUR, DUR, DUR], [YUKARI, SOL, SAG, DUR]], [dict(player_thirst=18.)] * 2); T = s.T()
        self.assertEqual(T["vek"].tolist(), [[4, 4], [4, 4]]); self.assertEqual(T["yon"].tolist(), [1, 1]); self.assertEqual(T["yas"].tolist(), [3, 3])

    def test_gecikme_sinirlari_1_8_9_32_33(self):
        g = (1, 8, 9, 32, 33); s = senaryo([kum((32, 36))] * 5, [[SOL] + [DUR] * 45] * 5, [dict(player_drink=5 if q > 19 else 4, player_thirst=float(20 - (q - 1)) if q <= 19 else float(20 - (q - 22))) for q in g]); T = s.T()
        self.assertEqual(s.H["uygun"].tolist(), [1, 1, 1, 1, 0]); self.assertEqual(T["gecikme"].tolist(), [1, 8, 9, 32]); self.assertEqual(D.dilim(T["gecikme"]).tolist(), [0, 0, 1, 1]); self.assertEqual(s.H["sinif"][4][D.KRIZ_SINIF.index("eski_33")], 1)

    def test_ilk_kare_uyku_hic_gorulmeyen_ve_sure(self):
        T = 40; b = [dict(player_thirst=20.), dict(player_thirst=18., player_energy=5), dict(player_thirst=20.), dict(player_drink=4, player_thirst=float(20 - 8)), dict(player_drink=4, player_thirst=float(20 - 7)), dict(player_drink=5, player_thirst=float(20 - 18))]
        H = [kum((32, 36)), kum((32, 36)), kum(), kum((32, 36)), kum((32, 36)), kum((32, 36))]
        e = [[SOL] + [DUR] * 39, [SOL, UYU] + [DUR] * 38, [DUR] * 40, [SOL] + [DUR] * 39, [SOL] + [DUR] * 39, [SOL] + [DUR] * 39]
        s = senaryo(H, e, b, T); k = D.KRIZ_SINIF.index; q = s.H["sinif"]
        self.assertEqual(q[0][k("uygun")], 1)                                                       # su yalnız ilk karede görüldü, gecikme 1
        self.assertEqual(q[1][k("uyku")], 1); self.assertEqual(q[2][k("hic_gorulmedi")], 1)
        self.assertEqual((q[3][k("uygun")], q[3][k("kalan_sure")]), (0, 1)); self.assertEqual((q[4][k("uygun")], q[4][k("kalan_sure")]), (1, 0))      # karar 9: 31 adım kaldı; karar 8: 32 adım kaldı
        self.assertEqual(int(q[5][k("eski_33")]) + int(q[5][k("kalan_sure")]), 1); self.assertTrue((q.sum(1) == s.H["grup_say"].sum(1)).all()); self.assertTrue(s.H["bitmedi"].all())

    def test_olum_ayni_geciste_ve_bolum_sinirinda_kriz(self):
        """Krizi başlatan geçişte ölüm karar anı üretmez; son geçişte başlayan krizin kararı bölüm dışındadır. Ölen dünya sonraki olayı üretmez."""
        b = [dict(player_thirst=18., player_health=1, player_food=0, player_recover=-13.), dict(player_thirst=float(20 - 5), player_recover=0.), dict(player_health=1, player_food=0, player_recover=-15., player_thirst=10.)]
        s = senaryo([kum((32, 36))] * 3, [[SOL] + [DUR] * 5] * 3, b, 6); k = D.KRIZ_SINIF.index
        self.assertEqual(s.H["sinif"][0][k("gecis_olum")], 1); self.assertEqual(s.H["uygun"].tolist(), [0, 0, 0]); self.assertEqual(s.H["sinif"][1][k("kalan_sure")], 1); self.assertEqual(s.H["sinif"][2].sum(), 0)
        self.assertEqual(s.H["olum"].tolist(), [True, False, True]); self.assertEqual(s.H["uzunluk"].tolist(), [3, 6, 1])

    def test_tekrarli_kriz_ve_en_cok_dort_kayit(self):
        """İçip yeniden susayan dünyada her kriz ayrı sayılır; alıcı ilkini, verici ilk dördünü saklar; beşincisi yalnız sayılır."""
        e = []                                              # su sağda bitişik: iç, uzaklaş, susa, dön, iç …
        for _ in range(5): e += [DO] + [SOL] * 5 + [DUR] * 15 + [SAG] * 5
        s = senaryo([kum((32, 33))], [e + [DUR] * 40], [dict(player_thirst=0., player_drink=3)], len(e) + 40); H = s.H
        self.assertEqual(int(H["uygun"][0]), 5); T = s.T(); self.assertEqual(T["sira"].tolist(), [0, 1, 2, 3]); self.assertEqual(np.diff(T["yas"]).tolist(), [26] * 3); self.assertTrue((T["yon"] == 1).all()); self.assertEqual(int(np.asarray(s.durum.timestep)[0]), int(T["yas"][0]))
        o = D.oyun_ozeti(H, np.array([0])); self.assertEqual((o["sonraki_uygun"], o["yuva_disi"], o["uygun_dunya"]), (4, 1, 1))

    def test_yeni_bolum_sifirdan_baslar(self):
        """Her çağrı kısa bağlam, m ve su takibi sıfırken başlar; önceki bölümden hiçbir şey taşınmaz."""
        m, g = hizli_motor(); K = rastgele_kopya(m); no = jnp.arange(4, dtype=jnp.int32); k = {t: g.kok("deneme", 0, 0, t) for t in D.TURLER}; o, d = g.baslat(k["dunya"], no)
        z = g.iz(K["par"], K["bellek"], g.maske("E"), o, d, k["eylem"], k["cevre"], no, jnp.arange(5, dtype=jnp.int32)); self.assertEqual(float(np.abs(np.asarray(z["m"])[0]).sum() + np.abs(np.asarray(z["gecici"])[0]).sum()), 0.); self.assertGreater(float(np.abs(np.asarray(z["m"])[1]).sum()), 0.)
        a, b = [D.oyun_topla(m, g, K, "blok", 1, 0, np.arange(48))[0] for _ in range(2)]; self.assertTrue(all(np.array_equal(x, y) for x, y in zip(jax.tree_util.tree_leaves(a), jax.tree_util.tree_leaves(b))))

    def test_gelecek_degisince_onceki_olay_ayni(self):
        """60. adımdan sonra bambaşka bir oyun: o ana kadarki olaylar, m, gözlem ve kararlar bit düzeyinde aynı kalır."""
        m, g = hizli_motor(ayar=dict(OLC_T=130), kazanc=0.); K = rastgele_kopya(m); asil, y = m.oyna_k, []
        def bozuk(kk, d, o, a, n):
            v = lambda x: np.asarray(getattr(x, "v", x)); a2 = np.where(v(d.timestep) >= 60, (v(a) + 1) % 5, v(a)).astype(np.int32); return asil(kk, d, o, jnp.asarray(a2), n)
        for f in (asil, bozuk): m.oyna_k = f; y.append(D.oyun_topla(m, g, K, "blok", 1, 0, np.arange(48))[0])
        T = [D.olay_tablosu(q["olay"], np.arange(4)[None] < q["uygun"][:, None], np.arange(48)) for q in y]; a, b = [{k: v[t["yas"] <= 60] for k, v in t.items()} for t in T]
        self.assertGreater(len(a["yon"]), 5); self.assertTrue(all(np.array_equal(a[k], b[k]) for k in a)); self.assertFalse(np.array_equal(y[0]["odul"], y[1]["odul"]) and np.array_equal(y[0]["icme"], y[1]["icme"]))


def olay_yap(n, tohum=0, **sabit):
    """Eşleme için yapay olay tablosu; dünya numaraları artan."""
    g = np.random.default_rng(tohum); y = dict(dunya=np.arange(n), sira=np.zeros(n, int), yuva=np.arange(n), yon=g.integers(0, 4, n), su=np.full(n, 3), gecikme=g.integers(1, 33, n), yas=g.integers(100, 900, n), can=g.integers(3, 10, n), besin=g.integers(1, 10, n), enerji=g.integers(1, 10, n), uzaklik=g.integers(4, 14, n),
                                                  h=g.normal(size=(n, 16)), m=g.normal(size=(n, 32)).astype(np.float32), obs=np.zeros((n, 1345), np.float32), gecici=np.zeros((n, 21), np.float32))
    return dict(y, **{k: np.asarray(v) for k, v in sabit.items()})


BIR = {k: 1. for k in D.ESLEME_OLCUSU}


class Esleme(unittest.TestCase):
    def test_kurallar_buyuk_rastgele_ornekte(self):
        for t in range(6):
            A_, V = olay_yap(40, t), olay_yap(60, 100 + t); V["dunya"] = 64 + np.repeat(np.arange(20), 3); V["sira"] = np.tile(np.arange(3), 20); A_["su"][::7] = 2; V["su"][::5] = 2
            c, neden = D.esle(A_, V, BIR, 4); kul = {}; self.assertEqual(len(c), 40); self.assertEqual(sum(x is None for x in c), sum(n != "eşleşti" for n in neden)); self.assertGreater(sum(x is not None for x in c), 3)
            for i, x in enumerate(c):
                if x:
                    for h, yon in (("U", A_["yon"][i]), ("T", A_["yon"][i] ^ 1)):
                        j = x[h]; self.assertEqual(V["yon"][j], yon); self.assertEqual(V["su"][j], A_["su"][i]); self.assertEqual(V["gecikme"][j] > 8, A_["gecikme"][i] > 8); kul[V["dunya"][j]] = kul.get(V["dunya"][j], 0) + 1
                        fark = np.mean([abs(float(V[k][j]) - float(A_[k][i])) for k in D.ESLEME_OLCUSU]); a, b = A_["h"][i], V["h"][j]; self.assertAlmostEqual(x["maliyet_" + h], fark + 1 - a @ b / np.linalg.norm(a) / np.linalg.norm(b), places=9)
                    self.assertNotEqual(V["dunya"][x["U"]], V["dunya"][x["T"]])
            self.assertLessEqual(max(kul.values()), 4); self.assertEqual(json.dumps(D.esle(A_, V, BIR, 4)), json.dumps((c, neden)) if False else json.dumps([c, neden]))

    def test_en_dusuk_maliyet_esitlik_ve_iki_ayri_dunya(self):
        A_ = olay_yap(1, yon=[1], gecikme=[5]); ay = {k: np.repeat(A_[k], 4) for k in ("su", "gecikme", "yas", "can", "besin", "enerji", "uzaklik")}
        V = olay_yap(4, **ay, h=np.repeat(A_["h"], 4, 0), yon=[1, 0, 1, 0], dunya=[70, 70, 68, 69], sira=[0, 1, 0, 0]); x = D.esle(A_, V, BIR, 4)[0][0]; self.assertEqual((V["dunya"][x["U"]], V["dunya"][x["T"]]), (68, 69))      # tam eşitlik: küçük dünya
        V["can"] = V["can"] + np.array([0, 0, 5, 5]); x = D.esle(A_, V, BIR, 4)[0][0]                                  # en iyi ikisi aynı dünyada: ayrı dünyalardan en ucuz çift
        self.assertNotEqual(V["dunya"][x["U"]], V["dunya"][x["T"]]); self.assertAlmostEqual(x["maliyet_U"] + x["maliyet_T"], 5 / 6, places=9)
        self.assertEqual(D.esle(A_, D.al_satir(V, np.array([0, 1])), BIR, 4)[1], ["iki ayrı dünya yok"])

    def test_eksik_yon_sinir_bos_ve_sabit_degisken(self):
        A_ = olay_yap(6, yon=[1] * 6, gecikme=[5] * 6); V = olay_yap(2, yon=[1, 0], gecikme=[5, 5], dunya=[64, 65]); c, n = D.esle(A_, V, BIR, 4); self.assertEqual(n, ["eşleşti"] * 4 + ["verici sınırı"] * 2)
        self.assertEqual(D.esle(A_, D.al_satir(V, np.array([0])), BIR, 4)[1], ["ters yok"] * 6); self.assertEqual(D.esle(A_, D.al_satir(V, np.array([1])), BIR, 4)[1], ["uyumlu yok"] * 6); self.assertEqual(D.esle(A_, D.al_satir(V, np.zeros(0, int)), BIR, 4)[1], ["uyumlu ve ters yok"] * 6)
        self.assertEqual(D.esle(D.al_satir(A_, np.zeros(0, int)), V, BIR, 4), ([], [])); self.assertEqual(D.esle(A_, dict(V, gecikme=np.array([9, 5])), BIR, 4)[1][0], "uyumlu yok")                 # başka dilim
        self.assertEqual(D.esle(A_, dict(V, su=np.array([2, 3])), BIR, 4)[1][0], "uyumlu yok")
        o = D.olcek_kur(dict(A_, can=np.full(6, 4))); self.assertEqual(o["can"], 0.); self.assertAlmostEqual(o["besin"], np.std(A_["besin"], ddof=1)); m, _ = D.esleme_maliyeti(A_, 0, V, dict({k: 0. for k in o}, can=0.)); self.assertTrue((m <= 2).all())
        self.assertEqual(D.olcek_kur(D.al_satir(A_, np.array([0]))), {k: 0. for k in D.ESLEME_OLCUSU})
        z = np.zeros(3); np.testing.assert_allclose(D.kosinus_uzakligi(z, np.array([[0, 0, 0], [1, 0, 0]])), [0, 1]); np.testing.assert_allclose(D.kosinus_uzakligi([1, 0, 0], np.array([[2, 0, 0], [-1, 0, 0], [0, 0, 0], [0, 3, 0]])), [0, 2, 1, 1])

    def test_kilit_degisikligi_yakalar(self):
        A_, V = olay_yap(5, 1), olay_yap(20, 2, dunya=64 + np.arange(20)); c, _ = D.esle(A_, V, BIR, 4); k = D.esleme_ozeti(A_, V, c); self.assertEqual(k, D.esleme_ozeti(A_, V, c))
        V2 = dict(V, m=V["m"].copy()); V2["m"][3, 0] += 1; self.assertNotEqual(k, D.esleme_ozeti(A_, V2, c)); self.assertNotEqual(k, D.esleme_ozeti(A_, V, [None] + c[1:]) if c[0] else D.esleme_ozeti(A_, V, c[:-1] + [dict(U=0, T=1)]))

    def test_smd_elle(self):
        self.assertAlmostEqual(D.smd([1, 2, 3], [2, 3, 4]), -1.); self.assertEqual(D.smd([3, 3], [3, 3]), 0.); self.assertIsNone(D.smd([3, 3], [4, 4])); self.assertIsNone(D.smd([1], [2]))


class Mudahale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.M, cls.G = hizli_motor(ayar=dict(OLC_T=110)); cls.P = rastgele_kopya(cls.M)

    def catal(self, eylem, beden, harita, n_m=None, hasar=0.):
        """Dört koşulu aynı m olan, yazılı eylemli çatal."""
        s = senaryo(harita, eylem, beden); m, g, n = s.M, s.G, s.n; R = m.PLAN["TEKRAR"]; m.hizli.hasar = hasar
        o, d = g.baslat(s.k["dunya"], jnp.arange(n, dtype=jnp.int32)); q = np.zeros((n, 4, 32), np.float32) if n_m is None else n_m
        sat = np.repeat(np.arange(n), 4 * R); z = jnp.asarray(np.array([list(e) + [0] * (40 - len(e)) for e in eylem], np.int32))
        def ileri(p, B, mk, o, gc, mm): l = jax.nn.one_hot(z[jnp.asarray(sat), mm[:, 0].astype(jnp.int32)], 17) * 1e4; return (l, l[:, 0], l[:, :2], l[:, :8]), dict(x=l), mm + jnp.asarray(np.eye(1, 32, dtype=np.float32))
        m.ileri = ileri; hc = np.array([[int(v) for v in np.argwhere(h == D_SU)[0]] for h in harita], np.int32)
        return {k: np.asarray(v) for k, v in jax.device_get(g.dallan(s.P["par"], s.P["bellek"], g.maske("E"), d, o, jnp.zeros((n, 21), jnp.float32), jnp.asarray(q), jnp.asarray(hc), jnp.arange(n, dtype=jnp.int32), s.k["dal-eylem"], s.k["dal-cevre"])).items()}

    def test_catal_sinirlari_elle(self):
        """32. adımda toparlanma sayılır, 33. sayılmaz; ölümle aynı geçişteki içme sayılmaz; toparlanıp ölme ayrı; hücre doğrulaması; ölünce durur."""
        b, H = dict(player_drink=3, player_thirst=-20., player_health=9, player_recover=0., player_food=9), kum((32, 33))
        e = [[DUR] * 31 + [DO], [DUR] * 32 + [DO], [DO], [DO, DO], [SAG, DO], [DUR]]
        bd = [b, b, dict(b, player_health=1, player_food=0, player_recover=-15.), dict(b, player_health=1, player_food=0, player_recover=-14.), dict(b, player_direction=1), dict(b, player_drink=2)]
        y = self.catal(e, bd, [H, H, H, H, kum((20, 20), (32, 33)), H]); f = lambda k: y[k][:, 0, 0].tolist()
        self.assertEqual(f("basari"), [True, False, False, True, True, False]); self.assertEqual(f("basari_adim"), [32, -1, -1, 1, 2, -1]); self.assertEqual(f("olum"), [False, False, True, True, False, False]); self.assertEqual(f("olum_adim"), [-1, -1, 1, 2, -1, -1])
        self.assertEqual(f("sonra_olum"), [False, False, False, True, False, False]); self.assertEqual(f("icti"), [True, False, False, True, True, False]); self.assertEqual(f("ayni_icti"), [True, False, False, True, False, False]); self.assertEqual(f("baska_icti"), [False] * 4 + [True, False]); self.assertEqual(f("belirsiz_icme"), [False] * 6)
        self.assertEqual(y["canli"][:, 0, 0].sum(-1).tolist(), [32, 32, 1, 2, 32, 32]); self.assertEqual(f("son_hucre_gordu"), [True, True, False, True, False, True]); self.assertEqual(f("ilk_icme"), [32, -1, -1, 1, 2, -1])
        for k in D.DAL_ALAN: self.assertTrue((y[k] == y[k][:, :1]).all(), k)                       # aynı m, aynı sonuç

    def test_ayni_gurultu_kosullar_arasinda_ve_tekrarlar_ayri(self):
        """Gürültü yalnız alıcı, tekrar ve adıma bağlıdır: aynı m'li koşullar aynı oyunu, ayrı tekrarlar ayrı oyunu oynar."""
        m, g, P = self.M, self.G, self.P; n = 6; k = {t: g.kok("deneme", 0, 0, t) for t in D.TURLER}; o, d = g.baslat(k["dunya"], jnp.arange(n, dtype=jnp.int32)); r = np.random.default_rng(2); ms = np.repeat(np.tanh(r.normal(size=(n, 1, 32))).astype(np.float32), 4, 1); ms[:, 3] = 0
        c = lambda no: {q: np.asarray(v) for q, v in jax.device_get(g.dallan(P["par"], P["bellek"], g.maske("E"), d, o, jnp.zeros((n, 21), jnp.float32), jnp.asarray(ms), jnp.zeros((n, 2), jnp.int32), jnp.asarray(no.astype(np.int32)), k["dal-eylem"], k["dal-cevre"])).items()}
        a, b = c(np.arange(n)), c(np.arange(n) + 50); self.assertTrue((a["eylem"][:, 0] == a["eylem"][:, 1]).all()); self.assertFalse((a["eylem"][:, 0] == a["eylem"][:, 3]).all()); self.assertFalse((a["eylem"][:, :, 0] == a["eylem"][:, :, 1]).all()); self.assertFalse((a["eylem"] == b["eylem"]).all())

    def test_mudahale_yalniz_ilk_karara_girer(self):
        """Çatalın her adımı bağımsız olarak yeniden yürütülür: verilen m yalnız 0. adımda kullanılır, sonra hücrenin kendi çıktısı taşınır."""
        m, g, P = self.M, self.G, self.P; gor, asil = [], m.ileri; m2 = SimpleNamespace(**dict(vars(m)))
        def izle(p, B, mk, o, gc, q): c = asil(p, B, mk, o, gc, q); gor.append((np.array(q.v if hasattr(q, "v") else q), np.array(c[2].v if hasattr(c[2], "v") else c[2]))) if TAKLIT else None; return c
        k = {t: g.kok("deneme", 0, 0, t) for t in D.TURLER}; n = 4; o, d = g.baslat(k["dunya"], jnp.arange(n, dtype=jnp.int32)); ms = np.tanh(np.random.default_rng(5).normal(size=(n, 4, 32))).astype(np.float32)
        try:
            m.ileri = izle; y = jax.device_get(g.dallan(P["par"], P["bellek"], g.maske("E"), d, o, jnp.zeros((n, 21), jnp.float32), jnp.asarray(ms), jnp.zeros((n, 2), jnp.int32), jnp.arange(n, dtype=jnp.int32), k["dal-eylem"], k["dal-cevre"]))
        finally: m.ileri = asil
        if not TAKLIT: self.skipTest("çağrı izleme yalnız taklitte")
        self.assertEqual(len(gor), 32); np.testing.assert_array_equal(gor[0][0], np.repeat(ms.reshape(-1, 32), m.PLAN["TEKRAR"], 0)); canli = np.asarray(y["canli"]).reshape(-1, 32)
        for t in range(1, 32): np.testing.assert_array_equal(gor[t][0][canli[:, t]], gor[t - 1][1][canli[:, t]])
        self.assertFalse(any(np.array_equal(gor[t][0], gor[0][0]) for t in range(1, 32)))

    def test_yol_denetimi_sizintiyi_yakalar(self):
        m, g, P = self.M, self.G, self.P; r = np.random.default_rng(3); n = 5; o = np.asarray(g.baslat(g.kok("deneme", 0, 0, "dunya"), jnp.arange(n, dtype=jnp.int32))[0]); E = dict(obs=o, gecici=np.zeros((n, 21), np.float32), yon=np.arange(n) % 4)
        ms = {k: np.tanh(r.normal(size=(n, 32))).astype(np.float32) for k in "KUT"}; ms["S"] = np.zeros((n, 32), np.float32); L = D.ilk_karar(m, g, P, o, E["gecici"], ms); E["logit"] = L["K"]["logit"]; q = D.yol_denetimi(m, g, P, E, ms, L)
        self.assertEqual((q["sahte"], q["kapali_yolda_m_etkisi"], q["kapali_ile_sifir"]), (0, 0, 0)); self.assertGreater(np.abs(L["K"]["logit"] - L["U"]["logit"]).max(), 1e-3)
        with self.assertRaisesRegex(D.DersHatasi, "denetimi geçmedi"): D.yol_denetimi(m, g, P, dict(E, logit=E["logit"] + np.eye(17)[3] * .01), ms, L)
        asil = m.tek_karar
        try:
            m.tek_karar = lambda p, B, mk, o, gc, q: (lambda c: dict(c, logit=c["logit"] + q[:, :1] * 1e-3))(asil(p, B, mk, o, gc, q))         # maskeyi aşan küçük sızıntı
            with self.assertRaises(D.DersHatasi): D.yol_denetimi(m, g, P, E, ms, D.ilk_karar(m, g, P, o, E["gecici"], ms))
        finally: m.tek_karar = asil

    def test_C_yalitimi(self):
        m, g = self.M, self.G; q = D.yalitim_isi(m, g, rastgele_kopya(m, 1, "C"), 1); self.assertEqual(q["en_buyuk_logit_farki"], 0); self.assertGreater(q["kapi_zorla_acilinca"], 0); self.assertEqual(q["dunya"], 12); self.assertGreaterEqual(q["satir"], 12)
        with self.assertRaisesRegex(D.DersHatasi, "yalıtımı"): D.yalitim_isi(m, g, dict(rastgele_kopya(m, 1, "C"), kol="E"), 1)

    def test_kopya_degisirse_yakalanir(self):
        P = rastgele_kopya(self.M); D.kopya_denetle(P); P["par"] = dict(P["par"], orta_b=P["par"]["orta_b"] + 1e-6)
        with self.assertRaisesRegex(D.DersHatasi, "değişti"): D.kopya_denetle(P)

    def test_cift_farki_elle(self):
        r = np.random.default_rng(1); a, b, yon = r.normal(size=(9, 17)), r.normal(size=(9, 17)), np.arange(9) % 4; f = D.cift_farki(a, b, yon); p, q = [np.exp(x) / np.exp(x).sum(1, keepdims=True) for x in (a, b)]
        for i in range(9):
            e = yon[i] + 1; z = {1: 2, 2: 1, 3: 4, 4: 3}[e]; self.assertAlmostEqual(f["Y"][i], (p[i, e] - p[i, z]) - (q[i, e] - q[i, z])); self.assertAlmostEqual(f["tv"][i], np.abs(p[i] - q[i]).sum() / 2); self.assertAlmostEqual(f["kl"][i], (p[i] * np.log(p[i] / q[i])).sum())
            s = lambda v: np.sort(v)[-1] - np.sort(v)[-2]; self.assertAlmostEqual(f["pay"][i], s(p[i]) - s(q[i])); self.assertEqual(f["en_olasi"][i], p[i].argmax() != q[i].argmax()); self.assertAlmostEqual(f["logit"][i], np.abs((a[i] - a[i].mean()) - (b[i] - b[i].mean())).mean())
        np.testing.assert_allclose(D.cift_farki(a + 5., a, yon)["logit"], 0, atol=1e-12)


class Sonda(unittest.TestCase):
    def ornek(self, n, tohum, sinyal):
        g = np.random.default_rng(tohum); y = np.tile(np.arange(4), n // 4); m = g.normal(size=(n, 32)); m[:, :4] += np.eye(4)[y] * sinyal
        return dict(yon=y, dunya=np.arange(n), m=m.astype(np.float32), x=g.normal(size=(n, 128)).astype(np.float32), gecici=np.concatenate([np.zeros((n, 17)), g.normal(size=(n, 4))], 1).astype(np.float32))

    def test_bilinen_sinyal_karisik_etiket_ve_eksik(self):
        P = dict(PLAN, SONDA_EN_AZ=10, SONDA_KARISIK=6); T, Z = self.ornek(200, 1, 3.), self.ornek(400, 2, 3.); k = D.sonda_kur(T, P, 1, "E"); o = D.sonda_oku(json.loads(json.dumps(k)), Z); dg = lambda a: (o[a]["sec"] == Z["yon"]).mean()
        self.assertGreater(dg("m"), .8); self.assertLess(dg("temsil"), .4); self.assertGreater(dg("temsil+m"), .6); self.assertLess(abs(o["m"]["kar_dogru"].mean() - .25), .1); self.assertEqual(k["okuyucu"]["temsil"]["atilan"], 17); self.assertEqual(k["sayi"], [50] * 4)
        self.assertEqual(json.dumps(k), json.dumps(D.sonda_kur(T, P, 1, "E"))); self.assertNotEqual(json.dumps(k["okuyucu"]["m"]["karisik"]), json.dumps(D.sonda_kur(T, P, 2, "E")["okuyucu"]["m"]["karisik"])); self.assertEqual(json.dumps(k["okuyucu"]["m"]["W"]), json.dumps(D.sonda_kur(T, P, 2, "E")["okuyucu"]["m"]["W"]))
        az = D.al_satir(T, np.flatnonzero((T["yon"] != 2) | (np.arange(200) < 36))); e = D.sonda_kur(az, P, 1, "E"); self.assertIn("eksik", e); self.assertIsNone(D.sonda_oku(e, Z)); self.assertIn("eksik", D.sonda_kur(D.al_satir(T, np.zeros(0, int)), P, 1, "E"))
        self.assertEqual(D.sonda_girdisi(T, "temsil+m").shape, (200, 128 + 21 + 32)); np.testing.assert_array_equal(D.sonda_girdisi(T, "temsil"), D.sonda_girdisi(T, "temsil+m")[:, :149])

    def test_lojistik_bagimsiz_hesapla_ayni(self):
        try: from sklearn.linear_model import LogisticRegression
        except ImportError: self.skipTest("sklearn yok")
        T = self.ornek(120, 3, 1.); y = np.where(np.arange(120) < 30, 0, T["yon"]); X = (T["m"] - T["m"].mean(0)) / T["m"].std(0); W, g = D.lojistik(X.astype(float), y, 1., 1e-3)
        s = LogisticRegression(C=1., class_weight="balanced", tol=1e-10, max_iter=20000).fit(X.astype(float), y); np.testing.assert_allclose(W[:-1].T, s.coef_, atol=2e-4); a = W[-1] - W[-1].mean(); np.testing.assert_allclose(a, s.intercept_ - s.intercept_.mean(), atol=2e-4)
        with self.assertRaisesRegex(D.DersHatasi, "yakınsamadı"): D.lojistik(X.astype(float), y, 1., 1e-30)


def yapay_blok(r, b, n, Y, rec, rg, kol="E"):
    """İstatistik ve karar için yapay blok kaydı: Y(U)−Y(T) ortalaması Y, toparlanma olasılıkları rec."""
    al = []
    for i in range(n):
        yon = int(rg.integers(4)); d = {}
        for k in D.DAL_KOSUL:
            s = (rg.random(4) < rec[k]).astype(int).tolist(); z = [0] * 4
            d[k] = dict({a: z for a in D.DAL_ALAN}, basari=s, icti=s, basari_adim=[7 if v else -1 for v in s], ilk_icme=[7 if v else -1 for v in s])
        yd = dict(K=.1, S=.05, O=.1, U=.1 + Y / 2 + rg.normal() * .02, T=.1 - Y / 2 + rg.normal() * .02); es = {h: dict(dunya=64 + (2 * i + j) % 60, sira=0, maliyet=.5, gozlem_uzakligi=float(rg.random()), su=3, yon=yon ^ j, gecikme=int(rg.integers(1, 9)), yas=int(rg.integers(100, 400)), can=int(rg.integers(3, 9)), besin=int(rg.integers(3, 9)), enerji=int(rg.integers(3, 9)), uzaklik=int(rg.integers(4, 9))) for j, h in enumerate("UT")}
        al.append(dict(dunya=i, yon=yon, neden="eşleşti", m={k: .5 for k in ("norm", "ortalamadan", "en_yuksek", "ilk_iki", "katki_rms", "temel_rms", "yol_tv", "doygun_z", "doygun_r", "doygun_k", "ort_z", "ort_r", "ort_k")}, grup_once="1_8", gecikme=4, yas=200, can=6, besin=6, enerji=6, uzaklik=5, su=3, sonda=None, es=es, Y=yd,
                       fark={f"{p}-{q}": dict(Y=yd[p] - yd[q], tv=.1, kl=.01, logit=.1, en_olasi=0., pay=0.) for p, q in D.CIFTLER}, m_uzaklik={"U-K": 1., "T-K": 1., "U-T": 1.}, yurunur=True, yurunur_d=True, yurunur_karsi=True, dal=d))
    say = {k: 0 for k in D.KRIZ_SINIF}; oy = lambda dn, u: dict(dunya=dn, adim=1, olum=0, bitmedi=0, odul=0., icme=0, sinif=dict(say, uygun=u), grup4f=dict({g: 0 for g in D.SU_GRUP}, **{"1_8": u}), uygun_dunya=u, sonraki_uygun=0, yuva_disi=0, tok=0)
    yon = [sum(q["yon"] == j for q in al) for j in range(4)]
    return dict(akis=r, kol=kol, blok=b, alici=al, oyun=dict(alici=oy(64, n), verici=oy(64, 60)), m_toplam=dict(n=n, toplam=[.1 * n] * 32, kare=[.1 * n] * 32), tok=dict(alici=0, verici=0, neden={}, satir=[]), verici=dict(olay=60, yon=[15] * 4, benzersiz_dunya=2 * n, en_cok_kullanim=1),
                esleme=dict(uygun=n, eslesen=n, yon_uygun=yon, yon_eslesen=yon, kilit="", neden={"eşleşti": n} if n else {}), denetim=dict(yol=dict(satir=0), dal=dict(alici=0)))


def karar_dene(Y, rec, n=12, tohum=0, blok=16, plan=None, boz=None):
    rg = np.random.default_rng(tohum); P = dict(GERCEK_PLAN, **dict(dict(BOOT=2000), **(plan or {}))); B = [[yapay_blok(r, b, n if np.isscalar(n) else n[r], Y if np.isscalar(Y) else Y[r], rec, rg) for b in range(blok)] for r in range(1, 5) for r in (r - 1,)]
    if boz: boz(B)
    S = [[[q for q in b["alici"] if "es" in q] for b in a] for a in B]; kol = dict(karar=D.karar_olculeri(S, P["BOOT"]), oyun=D.oyun_olculeri(S, P["BOOT"])); kap = D.kapsama_ozeti(B, P); return D.karar_ver(kol, kap, P), kol, kap


ESIT = {k: .3 for k in D.DAL_KOSUL}
SERBEST = dict(SMD=1.)              # rastgele yapay vericilerin rastlantısal dengesizliği bu testlerin konusu değil


class Istatistik(unittest.TestCase):
    def test_bootstrap_bagimsiz_hesapla_ayni(self):
        """Akış, sonra blok; alıcı sayısı bloklar arasında değişken; döngüyle elle hesap."""
        g = np.random.default_rng(3); T = np.stack([g.normal(size=(4, 16)), g.integers(0, 5, (4, 16)).astype(float)], 2); T[..., 0] *= T[..., 1]; o, kotu = D.yeniden_ornekle(T, D.oran_ist, 500); a, d = next(D.cekilisler(4, 16, 500)); y = []
        for i in range(500): p = [T[a[i, k], d[i, k]].sum(0) for k in range(4)]; y.append(np.mean([q[0] / q[1] for q in p]))
        np.testing.assert_allclose(o, y, rtol=1e-12); self.assertEqual(kotu, 0); z = D.aralik_ozeti(T, D.oran_ist, 500); np.testing.assert_allclose(z["ar975"], np.percentile(y, [1.25, 98.75])); ak = T[..., 0].sum(1) / T[..., 1].sum(1); s = ak.std(ddof=1) / 2
        np.testing.assert_allclose(z["akis"], ak); np.testing.assert_allclose(z["t975"], [ak.mean() - D.T3_975 * s, ak.mean() + D.T3_975 * s]); np.testing.assert_allclose(z["birini_cikaran"], [(ak.sum() - v) / 3 for v in ak]); self.assertEqual(json.dumps(z), json.dumps(D.aralik_ozeti(T, D.oran_ist, 500)))

    def test_sifir_paydali_cekilis_tamamlanir_ve_sayilir(self):
        T = np.zeros((4, 4, 2)); T[:, 0] = [1., 2.]; T[:, 1] = [2., 2.]; o, k = D.yeniden_ornekle(T, D.oran_ist, 1000); self.assertEqual(len(o), 1000); self.assertGreater(k, 100); self.assertTrue(np.isfinite(o).all()); p = 1 - (1 - .5 ** 4) ** 4; self.assertAlmostEqual(k / (k + 1000), p, delta=.03)
        T[2] = 0; z = D.aralik_ozeti(T, D.oran_ist, 100); self.assertIsNone(z["ortalama"]); self.assertIsNone(z["ar975"]); self.assertEqual(D.yon_destegi(dict(ar975=None, t975=None, birini_cikaran=None)), 0)

    def test_tekrarlar_olay_icinde_ortalanir(self):
        q = yapay_blok(1, 0, 1, 0., ESIT, np.random.default_rng(1))["alici"][0]; q["dal"]["K"]["basari"] = [1, 0, 1, 1]; q["dal"]["T"]["basari"] = [0, 0, 1, 0]; self.assertEqual(D.dal_ort(q, "K", "basari") - D.dal_ort(q, "T", "basari"), .5); q["dal"]["K"]["ilk_icme"] = [4, -1, 10, 32]; self.assertEqual(D.ilk_icme_sinirli(q, "K"), (4 + 32 + 10 + 32) / 4)
        S = [[[q], []], [[q], [q]]]; o = D.ort_olcu(S, lambda x: D.dal_ort(x, "K", "basari"), 50); self.assertEqual((o["n"], o["n_akis"], o["ortalama"]), (3, [1, 2], .75))

    def test_dengeli_dogruluk_elle(self):
        T = np.zeros((1, 1, 8)); T[0, 0] = [3, 1, 0, 2, 4, 2, 5, 2]; v, g = D.dengeli_ist(T.sum(1)[None]); self.assertAlmostEqual(v[0], (3 / 4 + 1 / 2 + 0 + 1) / 4); self.assertTrue(g[0]); T[0, 0, 4] = 0; self.assertFalse(D.dengeli_ist(T.sum(1)[None])[1][0])

    def test_bilinen_etki_sifir_etki_ve_ters_isaret(self):
        h = lambda *a, **k: karar_dene(*a, plan=SERBEST, **k)[0]
        k = h(.1, ESIT, tohum=4); self.assertEqual((k["hukum"], k["yon"], k["oyun"]), ("YALNIZ YÖN DUYARLILIĞI DESTEKLENDİ", 1, 0)); self.assertTrue(k["kalite"])
        k = h(.1, dict(K=.7, U=.7, T=.2, S=.3)); self.assertEqual(k["hukum"], "YÖN DUYARLILIĞI VE OYUN YARARI DESTEKLENDİ"); self.assertTrue(k["ut_toparlanma_destegi"])
        k = h(.1, dict(K=.7, U=.2, T=.2, S=.3)); self.assertEqual(k["hukum"], "YÖN DUYARLILIĞI VE OYUN YARARI DESTEKLENDİ (ortak mekanizma gösterilmedi)")
        k = h(0., dict(K=.7, U=.2, T=.2, S=.2), tohum=5); self.assertEqual(k["hukum"], "OYUN YARARI DESTEKLENDİ, YÖN MEKANİZMASI AÇIK")
        k = h(-.1, ESIT, tohum=4); self.assertEqual((k["hukum"], k["ters"]), ("TERS YÖNDE ETKİ", ["yön duyarlılığı"])); k = h(0., ESIT, tohum=5); self.assertEqual((k["hukum"], k["yon"], k["oyun"]), ("BELİRSİZ", 0, 0))

    def test_sahte_olumlu_hukum_engeli(self):
        """Etki yokken 60 yapay deneyde hüküm; tek akışın sürüklediği etki; kayan nokta gürültüsü."""
        kotu = sum(karar_dene(0., ESIT, n=5, tohum=100 + i, blok=8, plan=dict(SMD=9., EN_AZ_ESLESME=1, EN_AZ_YON=0, BOOT=2000))[0]["hukum"] != "BELİRSİZ" for i in range(60)); self.assertLessEqual(kotu, 3)
        k, kol, _ = karar_dene([.6, 0., 0., 0.], ESIT, plan=SERBEST); self.assertGreater(kol["karar"]["ciftler"]["U-T"]["Y"]["ortalama"], .1); self.assertEqual((k["yon"], k["hukum"]), (0, "BELİRSİZ"))
        o = dict(ortalama=0., ar975=[1e-17, 1e-16], t975=[1e-17, 1e-16], birini_cikaran=[1e-17] * 4); self.assertEqual(D.yon_destegi(o), 0); self.assertEqual(D.yon_destegi(dict(o, ar975=[.1, .2], t975=[.1, .2], birini_cikaran=[.1, .1, .1, -.01])), 0); self.assertEqual(D.yon_destegi(dict(o, ar975=[.1, .2], t975=[-.1, .2], birini_cikaran=[.1] * 4)), 0)

    def test_kalite_esikleri_ana_hukmu_belirsiz_yapar(self):
        iyi = dict(K=.7, U=.7, T=.2, S=.3); d = lambda **k: karar_dene(.1, iyi, **k)
        k, kol, kap = d(n=(3, 12, 12, 12), plan=SERBEST); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertIn("akış 1: tam eşleşme 48 < 64", k["neden"]); self.assertGreater(kol["karar"]["ciftler"]["U-T"]["Y"]["ar975"][0], 0)       # ölçü yine yazılır
        def dolu(B):
            for b in B[1][:9]: b["alici"] = []; b["esleme"].update(uygun=0, eslesen=0, yon_eslesen=[0] * 4)
        k = d(plan=SERBEST, boz=dolu)[0]; self.assertIn("akış 2: dolu blok 7 < 8", k["neden"]); self.assertEqual(k["hukum"], "BELİRSİZ")
        def yon(B):
            for b in B[2]:
                for q in b["alici"]: q["yon"] = q["yon"] if q["yon"] != 3 else 2
        self.assertIn("akış 3: aşağı yönünde 0 < 5 alıcı", d(plan=SERBEST, boz=yon)[0]["neden"])
        def denge(B):
            for b in B[3]:
                for q in b["alici"]: q["es"]["U"]["can"] += 3
        k, _, kap = d(plan=SERBEST, boz=denge); self.assertTrue(any("eşleme dengesi: can" in x for x in k["neden"])); self.assertTrue(k["yon_ozgullugu_sinirli"]); self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertEqual(kap[3]["dengesiz"], ["can"])
        self.assertEqual(karar_dene(.1, iyi, n=0, plan=SERBEST)[0]["hukum"], "BELİRSİZ")

    def test_gecersiz_cekilis_payi_hukmu_durdurur(self):
        def bos(B):
            for a in B:
                for b in a[2:]: b["alici"] = []; b["esleme"].update(uygun=0, eslesen=0, yon_eslesen=[0] * 4)
        k = karar_dene(.3, dict(K=.9, U=.9, T=.1, S=.1), n=40, boz=bos, plan=dict(SMD=1., EN_AZ_BLOK=1))[0]; self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertTrue(any("geçersiz yeniden örnekleme" in x for x in k["neden"]))


def zarfla(v): return json.dumps(dict(sha256=hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode()).hexdigest(), veri=v), ensure_ascii=False, sort_keys=True).encode()


def yapay_006b(kok):
    """Küçük biçimli yapay 006B klasörü: 3. ders kaydı ve bitmiş 4F koşusu. Kayıtlar 4F'nin kendi yazma işlevleriyle üretilir."""
    kok = Path(kok); m4 = F4.motor_kur(A, TA); m4.PLAN = F4.PLAN; S = m4.ilk(); Y, g = A["YUVA"], np.random.default_rng(4)
    S = dict(S, bellek=dict(obs=jnp.asarray(g.random((Y, 1345), np.float32)), sonuc=jnp.asarray(g.random((Y, 4), np.float32)), eylem=jnp.asarray(g.integers(17, size=Y).astype(np.int32)), oncelik=jnp.ones(Y, jnp.float32), sayi=jnp.ones(Y, jnp.int32), dolu=jnp.ones(Y, bool)), par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * 40.))
    ad = A["MINI"] * A["GECIS"]; S["adam"] = dict(S["adam"], t=jnp.asarray(2 * ad, jnp.int32)); k = F4.agirlik_id(S["par"])
    h = F4.paketle(F4.numpyye(m4, S), dict(sema=F4.SEMA, ogrenci=F4.OGRENCI, ayar=A, toplam=dict(guncelleme=2, vektor_adimi=16, gecis=64), son_agirlik=k, ders=dict(no=3, durum="bitti", son_agirlik=k)), TOHUM)
    for a in ("son.npz", "ders_0003.npz"): (kok / a).write_bytes(h)
    bek = dict(npz=hashlib.sha256(h).hexdigest(), agirlik=k, guncelleme=2, gecis=64, adam=2 * ad, ders=3, parametre=97618)
    d = kok / "Ders4F" / "yapay4f"; d.mkdir(parents=True); isler, dos = {}, {}; (kok / "Ders4E").mkdir(); (kok / "Ders4E" / "x.json").write_text("{}")
    for r in range(1, 5):
        for kol in "CDE":
            Z = dict(S, m=jnp.zeros((A["N"], 32), jnp.float32)); p = rastgele_kopya(m4, r, kol)["par"]; p = dict(S["par"], **{q: p[q] for q in F4.KAPI_PAR}); i = lambda x: jnp.asarray(x, jnp.int32); z = {q: jnp.zeros_like(p[q]) for q in F4.KAPI_PAR}
            Z.update(par=p, adam=dict(m=dict(S["adam"]["m"], **z), v=dict(S["adam"]["v"], **z), t=i(2 * ad + 48 * ad), t_yol=i(48 * ad), t_yard=i(32 * ad)))
            b = F4.arsivle(Z, dict(is_=f"{r}/{kol}/2", deneme=1, deney="yapay4f", guncelleme=48, adam_bas=2 * ad, say={}, seri=[]), TOHUM, m4); (d / f"akis{r}_{kol}_48.npz").write_bytes(b); isler[f"egitim/{r}/{kol}/2"] = dict(agirlik=F4.agirlik_id(p), dolu_yuva=Y)
            if (r, kol) == (1, "E"): isler["p2/1/E/0"] = F4.parti_olc(m4, p, S["bellek"], F4.kol_maske("E", yeni=1), F4.ANAHTAR["panel2_1"], 0)[0]
    q = lambda n, x: dict(n=n, en_olasi_degisen=x / n); ic = {str(r): dict(karar=dict(E=dict(sifir=q(100, r), baska=q(100, 1))), karar_kendi=dict(sifir=q(50, 2), baska=q(50, 0))) for r in range(1, 5)}
    (d / "Ders4F.json").write_text(json.dumps(dict(ic=ic))); (d / "Ders4F.md").write_text("# 4F"); (d / "Dibekgoz_006B_Ders4F_T4.py").write_bytes(F4_YOL.read_bytes()); (d / "durum.json").write_bytes(zarfla(dict(deneme=1, isler=isler)))
    o = lambda a: hashlib.sha256((d / a).read_bytes()).hexdigest(); (d / "TAMAM.json").write_bytes(zarfla(dict(deney="yapay4f", dosyalar={p.name: o(p.name) for p in d.iterdir() if p.suffix != ".py"})))
    f = dict(GERCEK_4F, deney="yapay4f", tamam=o("TAMAM.json"), json=o("Ders4F.json"), md=o("Ders4F.md"), bulgu=dict(ortak=dict(satir=400, sifir=10, baska=4), kendi=dict(satir=200, sifir=8, baska=0)))
    return bek, f


class Kesinti(BaseException): pass


def sade(C): return {k: v for k, v in json.loads(json.dumps(C)).items() if k != "calisma"}


class Akis(unittest.TestCase):
    """Bütün deney, küçük bütçe. Hızlı oyun ve yapay (pozitif kontrol) öğrenci yalnız burada takılır; yürütme, kayıt, karar ve rapor kodu gerçektir."""
    @classmethod
    def setUpClass(cls):
        cls.gec = tempfile.TemporaryDirectory(); cls.kok = Path(cls.gec.name) / "006B"; cls.kok.mkdir(); cls.bek, cls.f4 = yapay_006b(cls.kok); cls.ayar = dict(A, OLC_T=100)
        cls.once = cls.izle(); cls.kesintisiz, cls.cikti = None, ""

    @classmethod
    def tearDownClass(cls): cls.gec.cleanup()
    @classmethod
    def izle(cls, kok=None): kok = kok or cls.kok; return {str(p.relative_to(kok)): (p.stat().st_mtime_ns, p.read_bytes()) for p in kok.rglob("*") if p.is_file() and "Ders4G" not in str(p)}

    def yurut(self, kok, kazanc=3., kanca=None, plan=None, on=None, ayar=None, **k):
        ay = dict(self.ayar, OLC_T=100, **(ayar or {})); A2 = A; m, g = hizli_motor(ayar=ay, plan=plan, kazanc=kazanc)
        m.dogur = lambda kk, n: g.baslat(np.asarray(getattr(kk, "v", kk)), np.arange(n)) if TAKLIT else None
        def sahte_on(M_, G_, kaynak, gpu): kaynak.kopya(M_, 1, "E"); return dict(parti=dict(parti="p2/1/E/0", birebir_dunya=4, dunya=4, toplayici_ayni_dunya=4), cekirdek=["x"], blok_sn=1., vram="yok")
        with mock.patch.object(D, "arac_kur", lambda M_: SimpleNamespace(**dict(vars(g)))), mock.patch.object(D, "on_kontrol", on or sahte_on), mock.patch.object(D, "motor_kur", None):
            return sessiz(D.deney_yurut, kok, A, dict(PLAN, **(plan or {})), self.bek, self.f4, gpu_sart=False, motor=m, kanca=kanca, **k)

    def yeni(self):
        t = Path(tempfile.mkdtemp(dir=self.gec.name)) / "006B"; shutil.copytree(self.kok, t, ignore=shutil.ignore_patterns("Ders4G")); return t

    def tam(self):
        if Akis.kesintisiz is None: Akis.kesintisiz, Akis.cikti = self.yurut(self.kok); Akis.klasor = next((self.kok / "Ders4G").iterdir())
        return Akis.kesintisiz

    def test_kesintisiz_kosu_dosyalar_hukum_ve_kaynak(self):
        C = self.tam(); d = Akis.klasor; ad = {p.name for p in d.iterdir()}; self.assertTrue({"Ders4G.json", "Ders4G.md", "TAMAM.json", "yapilandirma.json", "ilerleme.json", "on_kontrol.json", "README_Ders4G_taslak.md", "Dibekgoz_006B_Ders4G_T4.py", "dunyalar.json"} <= ad); self.assertFalse(any("gecici" in a or a.startswith(("bozuk", "DURDU")) for a in ad))
        self.assertEqual(len([a for a in ad if a.startswith("blok_")]), 2 * 4 * 2); self.assertEqual((d / "Dibekgoz_006B_Ders4G_T4.py").read_bytes(), (KOK / "Dibekgoz_006B_Ders4G_T4.py").read_bytes())
        self.assertEqual(C["karar"]["hukum"][:15], "YÖN DUYARLILIĞI"); self.assertEqual((C["karar"]["yon"], C["karar"]["oyun"]), (1, 1)); self.assertGreater(C["kollar"]["E"]["karar"]["ciftler"]["U-T"]["Y"]["ortalama"], .5); self.assertIn("✔ TAMAMLANDI", Akis.cikti)
        self.assertEqual({k: v[1] for k, v in self.izle().items()}, {k: v[1] for k, v in self.once.items()}); self.assertEqual({k: v[0] for k, v in self.izle().items()}, {k: v[0] for k, v in self.once.items()}); self.assertEqual(sorted(p.name for p in self.kok.iterdir()), ["Ders4E", "Ders4F", "Ders4G", "ders_0003.npz", "son.npz"])
        m = (d / "Ders4G.md").read_text("utf-8"); self.assertEqual(json.loads((d / "Ders4G.json").read_text("utf-8"))["karar"]["hukum"], C["karar"]["hukum"])
        for s in ("Bilinmeyenler", "64 yuva ve kısa bağlam", "tahmin kaybının nedensel etkisi çıkarılmaz", "Tek akış çıkarınca", "4H, terfi", "yetersiz"): self.assertTrue(s in m or s == "yetersiz", s)
        for satir in m.split("\n"): self.assertFalse("nan" in satir.lower().split() or "None" in satir, satir[:200])
        t = [s for s in m.split("\n") if s.startswith("|")]; i = 0                                       # her tablonun sütun sayısı kendi içinde aynı
        for a, b in zip(t, t[1:]):
            if set(b) <= set("|-"): self.assertEqual(a.count("|"), b.count("|"))

    def test_ham_ani_diske_dusmez(self):
        """Hiçbir kayıtta gözlem, harita veya tek bir olayın m dizisi yok; blok kayıtları küçük."""
        self.tam()
        def gez(x, y=""):
            if isinstance(x, dict): [gez(v, f"{y}/{k}") for k, v in x.items()]; self.assertFalse(set(x) & {"obs", "map", "harita", "gecici", "logit_dizi"}, y)
            elif isinstance(x, list):
                if len(x) == 32 and all(isinstance(v, float) for v in x): self.assertRegex(y, r"m_toplam/(toplam|kare)$|/m_varyans$|/ortalama_m$|/varyans$")
                self.assertLessEqual(len(x), 200, y); [gez(v, f"{y}[]") for v in x]
        for p in Akis.klasor.glob("*.json"):
            if p.name.startswith(("blok_", "kalibrasyon_", "yalitim_", "Ders4G")): gez(json.loads(p.read_text("utf-8")), p.name)
            self.assertLess(p.stat().st_size, 3e6)

    def test_kesintiler_kesintisiz_kosu_ile_ayni(self):
        """Dünya denetimi, kalibrasyon, eşleme, dal, blok yazımı ve raporda kesinti; her seferinde aynı hücre yeniden çalışır."""
        C, kok, yer = self.tam(), self.yeni(), ["dunya", "kalibrasyon_E_1", "esleme/blok_E_1_01", "dal/blok_D_2_00", "yazildi/blok_E_3_00", "yalitim_C_4", "rapor", "rapor_hazir", "rapor/Ders4G.json", "tamam"]; yap = []; asil = D.blok_isi
        def say(*a, **k): yap.append(1); return asil(*a, **k)
        with mock.patch.object(D, "blok_isi", say):
            for n in yer:
                def kanca(ad, n=n):
                    if ad == n: raise Kesinti(n)
                with self.assertRaisesRegex(Kesinti, n): self.yurut(kok, kanca=kanca)
                self.assertFalse(any((kok / "Ders4G").rglob("TAMAM.json"))); self.assertFalse(any((kok / "Ders4G").rglob("DURDU.json")))
            C2, y = self.yurut(kok)
        self.assertEqual(sade(C2), sade(C)); self.assertEqual(len(yap), 16 + 2); d = next((kok / "Ders4G").iterdir())            # yalnız yarıda kesilen iki blok yinelendi
        for p in Akis.klasor.glob("blok_*.json"): self.assertEqual(json.loads(p.read_text("utf-8")), json.loads((d / p.name).read_text("utf-8")), p.name)
        for p in Akis.klasor.glob("kalibrasyon_*.json"): self.assertEqual(p.read_bytes(), (d / p.name).read_bytes(), p.name)

    def test_bitmis_deney_yalniz_raporu_acar_ve_onarir(self):
        self.tam(); d = Akis.klasor; once = {p.name: p.read_bytes() for p in d.iterdir()}; yasak = mock.Mock(side_effect=AssertionError("ölçüm yapıldı"))
        with mock.patch.object(D, "blok_isi", yasak), mock.patch.object(D, "on_kontrol", yasak): _, y = sessiz(D.deney_yurut, self.kok, A, PLAN, self.bek, self.f4)          # GPU şartı da aranmaz
        self.assertIn("daha önce tamamlanmış", y); self.assertEqual({p.name: p.read_bytes() for p in d.iterdir()}, once)
        t = Path(tempfile.mkdtemp(dir=self.gec.name)) / "006B"; shutil.copytree(self.kok, t); e = next((t / "Ders4G").iterdir()); (e / "Ders4G.md").write_text("bozuk"); (e / "Ders4G.json").unlink()
        _, y = sessiz(D.deney_yurut, t, A, PLAN, self.bek, self.f4); self.assertIn("yeniden üretildi", y); self.assertEqual((e / "Ders4G.md").read_bytes(), once["Ders4G.md"]); self.assertEqual((e / "Ders4G.json").read_bytes(), once["Ders4G.json"]); self.assertEqual(len(list(e.glob("bozuk_*Ders4G.md"))), 1)
        h = json.loads((e / "blok_E_1_00.json").read_text("utf-8")); (e / "blok_E_1_00.json").write_text(json.dumps(h)[:-9])
        with self.assertRaisesRegex(D.BozukKayit, "blok_E_1_00"): sessiz(D.deney_yurut, t, A, PLAN, self.bek, self.f4)

    def kopya_deney(self):
        """Tamamlanmış koşunun, raporu ve TAMAM işareti silinmiş kopyası."""
        self.tam(); t = Path(tempfile.mkdtemp(dir=self.gec.name)) / "006B"; shutil.copytree(self.kok, t); e = next((t / "Ders4G").iterdir())
        for a in ("TAMAM.json", *D.RAPOR_DOSYALARI): (e / a).unlink()
        return t, e

    def degis(self, e, ad, f, yeni=None):
        z = json.loads((e / ad).read_text("utf-8")); f(z["veri"]); m = json.dumps(z["veri"], ensure_ascii=False, sort_keys=True); z["sha256"] = hashlib.sha256(m.encode()).hexdigest(); (e / (yeni or ad)).write_text(json.dumps(z, ensure_ascii=False, sort_keys=True), encoding="utf-8")

    def test_yarim_veya_hasarli_is_yeniden_yapilir_ustune_yazilmaz(self):
        t, e = self.kopya_deney(); h = (e / "blok_D_4_01.json").read_bytes()[:-50]; (e / "blok_D_4_01.json").write_bytes(h); (e / "ilerleme.json").write_bytes(b"{"); (e / "blok_E_2_01.json").unlink(); yap = []; asil = D.blok_isi
        with mock.patch.object(D, "blok_isi", lambda *a, **k: (yap.append(a[4:7]), asil(*a, **k))[1]): C, y = self.yurut(t)
        self.assertEqual(yap, [(2, "E", 1), (4, "D", 1)]); self.assertEqual(sade(C), sade(self.tam())); self.assertEqual([p.read_bytes() for p in e.glob("bozuk_*blok_D_4_01.json")], [h])

    def test_eksik_fazla_cift_ve_yer_degistirmis_kayit_hukmu_durdurur(self):
        yapi = D.kimlik_kur(A, PLAN, self.bek, self.f4)[1]
        def dene(f, ne):
            t, e = self.kopya_deney(); f(e); k = D.Klasor(t, e.name)
            with self.assertRaisesRegex(D.BozukKayit, ne): D.rapor_uret(k, yapi, 1)
        dene(lambda e: (e / "blok_E_1_01.json").unlink(), "Eksik"); dene(lambda e: shutil.copy(e / "blok_E_1_01.json", e / "blok_E_1_07.json"), "fazla")
        dene(lambda e: shutil.copy(e / "blok_E_1_00.json", e / "blok_E_1_01.json"), "başka bir işe"); dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: v.update(is_="blok_E_1_01"), "blok_E_1_01.json"), "beklenen dünya veya kopya")
        dene(lambda e: self.degis(e, "blok_E_2_00.json", lambda v: v["veri"].update(agirlik="x")), "beklenen dünya veya kopya")                                                            # yanlış akışın kopyası
        ilk = lambda v: next(q for q in v["veri"]["alici"] if "es" in q)
        dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: ilk(v)["es"]["U"].update(yon=ilk(v)["yon"] ^ 1)), "eşleme kuralı"); dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: ilk(v)["es"]["T"].update(dunya=1)), "eşleme kuralı")
        dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: v["veri"]["alici"].append(v["veri"]["alici"][0])), "alıcı dünyaları"); dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: ilk(v)["dal"]["K"]["basari"].pop()), "çatal tekrarları")
        dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: v["veri"]["alici"].pop()), "sayaçlar"); dene(lambda e: self.degis(e, "blok_E_1_00.json", lambda v: v.update(ortam={})), "ortama ait"); dene(lambda e: self.degis(e, "kalibrasyon_E_1.json", lambda v: v["veri"].update(dunya_ozeti="x")), "Kalibrasyon")

    def test_teknik_hata_DURDU_yazar_sonra_surer(self):
        kok = self.yeni(); asil, n = D.dallari_oyna, [0]
        def boz(*a, **k):
            n[0] += 1
            if n[0] == 2: raise D.DersHatasi("yapay teknik hata")
            return asil(*a, **k)
        with mock.patch.object(D, "dallari_oyna", boz):
            with self.assertRaisesRegex(D.DersHatasi, "yapay"): self.yurut(kok)
        e = next((kok / "Ders4G").iterdir()); d = json.loads((e / "DURDU.json").read_text("utf-8"))["veri"]; self.assertEqual(d["son_guvenilir_is"], "blok_E_1_00"); self.assertIn("yapay teknik hata", d["neden"]); self.assertFalse((e / "TAMAM.json").exists())
        C, _ = self.yurut(kok); self.assertEqual(sade(C), sade(self.tam()))

    def test_farkli_ortam_karistirilmaz(self):
        kok = self.yeni()
        def kes(ad):
            if ad == "yazildi/blok_E_1_00": raise Kesinti()
        with self.assertRaises(Kesinti): self.yurut(kok, kanca=kes)
        with mock.patch.object(D, "surumler", lambda M_=None: dict(jax="başka")): C, y = self.yurut(kok)
        e = next((kok / "Ders4G").iterdir()); self.assertIn("yeni bir deneme", y); self.assertEqual(C["deneme"], 2); self.assertTrue((e / "blok_E_1_00.json").is_file() and (e / "blok_E_1_00.deneme2.json").is_file()); self.assertEqual(sade(C)["kollar"], sade(self.tam())["kollar"])

    def test_kaynak_degisirse_durur(self):
        for f, ne in ((lambda k: (k / "Ders4E" / "x.json").write_text("{ }"), "değişti"), (lambda k: (k / "Ders4F" / "yapay4f" / "akis3_D_48.npz").write_bytes(b"x"), "akis3_D_48|değişti")):
            kok = self.yeni()
            def kanca(ad):
                if ad == "yazildi/blok_E_2_01": f(kok)
            with self.assertRaisesRegex(D.DersHatasi, ne): self.yurut(kok, kanca=kanca)
            self.assertFalse(any((kok / "Ders4G").rglob("TAMAM.json")))

    def test_eksik_yanlis_ve_yabanci_kopya(self):
        """Eksik veya yanlış dosyada adıyla durur; rastgele başlangıç yapılmaz."""
        def dene(f, ne, tur=D.BozukKayit):
            kok = self.yeni(); f(kok, kok / "Ders4F" / "yapay4f")
            with self.assertRaisesRegex(tur, ne): self.yurut(kok)
        dene(lambda k, d: (d / "akis1_E_48.npz").unlink(), "akis1_E_48.npz bulunamadı"); dene(lambda k, d: shutil.copy(d / "akis2_E_48.npz", d / "akis1_E_48.npz"), "akis1_E_48.npz beklenen SHA-256"); dene(lambda k, d: (d / "TAMAM.json").write_text("{}"), "TAMAM.json")
        dene(lambda k, d: (d / "Dibekgoz_006B_Ders4F_T4.py").write_text("x"), "Ders4F_T4.py"); dene(lambda k, d: (k / "son.npz").write_bytes(b"x"), "son.npz"); dene(lambda k, d: (k / "ders_0003.npz").unlink(), "ders_0003.npz bulunamadı")
        kaynak = D.Kaynak(self.kok, self.bek, self.f4, A); m, _ = hizli_motor(); a = kaynak.kopya(m, 1, "E"); self.assertEqual((a["dolu_yuva"], a["kol"], a["akis"]), (8, "E", 1)); asil = kaynak._oku
        kaynak._oku = lambda yol, b, ne: asil(Path(str(yol).replace("akis1_E", "akis1_D")), kaynak.dosyalar["akis1_D_48.npz"], ne)                       # özeti doğru ama başka işe ait kayıt
        with self.assertRaisesRegex(D.BozukKayit, "başka bir işe ait"): kaynak.kopya(m, 1, "E")

    def test_gpu_yoksa_ve_ikinci_oturumda_baslamaz(self):
        kok = self.yeni()
        with mock.patch.object(jax, "default_backend", lambda: "cpu"):
            with self.assertRaisesRegex(D.DersHatasi, "GPU görmüyor"): sessiz(D.deney_yurut, kok, A, PLAN, self.bek, self.f4)
        self.assertFalse((kok / "Ders4G").exists()); k = D.Klasor(kok, D.kimlik_kur(A, PLAN, self.bek, self.f4)[0], makine="öteki"); k.oturum_ac()
        with self.assertRaisesRegex(D.Cakisma, "başka bir oturumda"): self.yurut(kok)
        with self.assertRaises(D.DersHatasi): k.hedef("../son.npz")
        with self.assertRaises(D.DersHatasi): k.yaz("alt/x.json", b"x")

    def test_etkisiz_ve_ters_yapay_ogrenci(self):
        """Hatırlayan ama kullanmayan öğrencide destek yok; tersine kullanan öğrencide ters işaret görünür."""
        m3, g3 = hizli_motor(ayar=self.ayar, kazanc=3.); asil = D.yalitim_isi                 # yalıtım sınamasının duyarlılık şartı, m'yi kullanan bir ağ ister
        with mock.patch.object(D, "yalitim_isi", lambda M_, G_, P, r: asil(m3, g3, P, r)): C, _ = self.yurut(self.yeni(), kazanc=0.)
        q = C["kollar"]["E"]["karar"]["ciftler"]; self.assertEqual(q["U-T"]["Y"]["ortalama"], 0); self.assertEqual(C["karar"]["hukum"], "BELİRSİZ"); self.assertEqual(C["kollar"]["E"]["oyun"]["cift"]["K-T"]["toparlanma"]["ortalama"], 0); self.assertTrue(any("etki olmadığını göstermez" in x for x in C["karar"]["yorum"])); self.assertEqual(C["karar"]["aralik_isareti"], dict(yon=0, oyun=0))
        C, _ = self.yurut(self.yeni(), kazanc=-3.); self.assertLess(C["kollar"]["E"]["karar"]["ciftler"]["U-T"]["Y"]["ortalama"], -.1); self.assertLessEqual(C["karar"]["yon"], 0); self.assertFalse("DESTEKLENDİ" in C["karar"]["hukum"])

    def test_hic_olay_yoksa_eksiksiz_belirsiz_rapor(self):
        """Su bulunmayan yapay haritada uygun olay oluşmaz: boş bloklar saklanır, O ve okuyucu ölçülemez, hüküm BELİRSİZ, rapor ve TAMAM yazılır."""
        kok = self.yeni(); m, g = hizli_motor(ayar=self.ayar, kazanc=3.); f = lambda rg, i: (np.where(rg.random((64, 64)) < .05, D_KAYA, D_KUM).astype(np.int32), dict(player_drink=4, player_thirst=15., player_direction=1, player_health=9, player_food=9, player_energy=9, player_position=[32, 32]))
        m.hizli.harita = f
        with mock.patch.dict(globals(), hizli_motor=lambda **k: (m, g)): C, y = self.yurut(kok)
        self.assertEqual(C["karar"]["hukum"], "BELİRSİZ"); self.assertEqual(sum(q["uygun"] for q in C["kapsama"]["E"]), 0); self.assertGreater(C["kapsama"]["E"][0]["sinif_alici"]["hic_gorulmedi"], 0); self.assertIsNone(C["kollar"]["E"]["karar"]["ciftler"]["U-T"]["Y"]["ortalama"]); self.assertTrue(C["kollar"]["E"]["sonda"]["eksik"])
        e = next((kok / "Ders4G").iterdir()); self.assertTrue((e / "TAMAM.json").is_file()); t = (e / "Ders4G.md").read_text("utf-8"); self.assertIn("ölçülemedi", t); self.assertFalse("None" in t or "nan" in t.split())

    def test_dunya_cakismasi_durdurur(self):
        m, g = hizli_motor(); g2 = SimpleNamespace(**dict(vars(g), baslat=lambda k, no: g.baslat(np.array([1, 2], np.uint32), no))); m.dogur = lambda k, n: g.baslat(np.asarray(getattr(k, "v", k)), np.arange(n))
        y = D.dunyalari_denetle(m, g, PLAN); self.assertEqual(y["yeni_dunya"], 48 + 4 * (48 + 12 + 2 * 48)); self.assertEqual(y["cakisma"], 0)
        with self.assertRaisesRegex(D.DersHatasi, "Dünya çakışması"): D.dunyalari_denetle(m, g2, PLAN)


class OnKontrol(unittest.TestCase):
    def test_on_kontrol_bastan_sona_gercek_craftax(self):
        """Colab'daki ön kontrolün tamamı, küçük bütçe ve gerçek Craftax ile. Kaynağa ve deneye yazmaz."""
        with tempfile.TemporaryDirectory() as t:
            kok = Path(t); bek, f4 = yapay_006b(kok); once = {str(p): p.read_bytes() for p in kok.rglob("*") if p.is_file()}; a = dict(A); m = D.motor_kur(a, TA); asil = D.yol_denkligi; P = dict(PLAN, BLOK_DUNYA=4, ALICI=2, PARTI=4, DAL_GRUP=2, TEKRAR=1)
            with mock.patch.object(D, "yol_denkligi", lambda *q: asil(*q, adim=8, n=2)): C, y = sessiz(D.deney_yurut, kok, a, P, bek, f4, gpu_sart=False, yalniz_prova=True, motor=m)
            self.assertIsNone(C); self.assertIn("Ön kontrol GEÇTİ", y); self.assertIn("4/4 dünya", y); self.assertIn("gerçek pilot başlatılmadı", y); self.assertEqual({str(p): p.read_bytes() for p in kok.rglob("*") if p.is_file()}, once)


@unittest.skipUnless(GERCEK, "gerçek 4F klasörü verilmedi")
class Gercek(unittest.TestCase):
    """Gerçek 4F koşusunun dosyaları, yalnız okunur kopyayla."""
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(); k = Path(cls.t.name); d = k / "Ders4F" / GERCEK_4F["deney"]; d.mkdir(parents=True)
        for a in ("son.npz", "ders_0003.npz"): shutil.copy(GERCEK / "ders_0003.npz", k / a)
        for a in ("TAMAM.json", "Ders4F.json", "Ders4F.md", "durum.json", *(f"akis{r}_{q}_48.npz" for r in range(1, 5) for q in "CDE")): shutil.copy(GERCEK / a, d / a)
        shutil.copy(F4_YOL, d / "Dibekgoz_006B_Ders4F_T4.py"); cls.K = D.Kaynak(k, GERCEK_KAYNAK, GERCEK_4F, GERCEK_AYAR); cls.M = D.motor_kur(GERCEK_AYAR, TA); cls.M.PLAN = dict(GERCEK_PLAN, **GERCEK_4F["plan"])

    @classmethod
    def tearDownClass(cls): cls.t.cleanup()

    def test_ozetler_bulgu_ve_on_iki_kopya(self):
        self.assertEqual(self.K.bulgu, GERCEK_4F["bulgu"]); kim = set()
        for r in range(1, 5):
            for q in "CDE": P = self.K.kopya(self.M, r, q); kim.add(P["agirlik"]); self.assertEqual(P["dolu_yuva"], 64); self.assertEqual(sum(np.size(v) for v in P["par"].values()), 121788)
        self.assertEqual(len(kim), 12); self.assertFalse(GERCEK_KAYNAK["agirlik"] in kim)

    def test_gercek_agirlikla_4F_ve_4G_ayni_olcum(self):
        a = dict(GERCEK_AYAR, OLC_N=4, OLC_T=40); m4, m = F4.motor_kur(a, TA), D.motor_kur(a, TA); m.PLAN = self.M.PLAN; P = self.K.kopya(self.M, 1, "E"); k = jax.random.PRNGKey(5); mk = jnp.array(D.kol_maske("E", yeni=1), jnp.float32); x, y = [jax.device_get(e.olc(P["par"], P["bellek"], mk, k)[0]) for e in (m4, m)]
        for q in x: np.testing.assert_array_equal(x[q], y[q], q)
        g = ASIL_ARAC(m); H = jax.device_get({q: v for q, v in g.topla_4f(P["par"], P["bellek"], g.maske("E"), k).items() if q != "durum"})
        for q in ("uzunluk", "olum", "icme"): np.testing.assert_array_equal(H[q], x[q], q)

    def test_gercek_E_D_C_ile_tam_boy_blok_ve_yalitim(self):
        """Gerçek ağırlık, tam boy blok (64 + 64 dünya, 4 × 32 dal), hızlı oyun. Bütün iç denetimler geçmeli; C'de m etkisiz."""
        m = D.motor_kur(dict(GERCEK_AYAR, OLC_T=250), TA); m.PLAN = self.M.PLAN; g0 = ASIL_ARAC(m); g = HizliOyun(m, g0).tak(g0); kal = dict(olcek=BIR, ortalama_m=[0.] * 32, sonda=dict(eksik="deneme"))
        for q in "ED": b = D.blok_isi(m, g, self.K.kopya(m, 1, q), kal, 1, q, 0); D.blok_denetle(json.loads(json.dumps(b)), GERCEK_PLAN, q); self.assertGreater(b["esleme"]["uygun"], 5); self.assertGreater(b["esleme"]["eslesen"], 0); self.assertEqual(b["denetim"]["yol"]["kapali_yolda_m_etkisi"], 0)
        self.assertEqual(D.yalitim_isi(m, g, self.K.kopya(m, 2, "C"), 2)["en_buyuk_logit_farki"], 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
