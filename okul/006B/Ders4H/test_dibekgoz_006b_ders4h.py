"""Dibekgoz 006B · Ders 4H otomatik testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4h.py ogrenci.npz Dibekgoz_006B_Ders4F_T4.py [ders_0003.npz] [test adı …]
  ogrenci.npz: depodaki okul/ogrenci.npz. İkinci dosya 4F'nin T4'te çalışan kodudur; korunan işlevler onunla metin olarak karşılaştırılır.
  ders_0003.npz (isteğe bağlı): gerçek 3. ders kaydı; verilirse gerçek öğrenci de sınanır.
JAX, Flax ve Craftax gerekir; kurulu gerçek JAX ile de çalışır. Drive'a dokunmaz, her şey geçici klasördedir."""
import contextlib, hashlib, importlib.util, io, json, os, re, shutil, sys, tempfile, time, unittest, ast, weakref, gc
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import numpy as np

KOK = Path(__file__).resolve().parent


def modul(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s); sys.modules[ad] = m; s.loader.exec_module(m)
    return m


KOD = KOK / "Dibekgoz_006B_Ders4H_T4.py"
D = modul("d4h", KOD)
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py"))]
for x in _a: sys.argv.remove(x)
TOHUM, F4_YOL = Path(_a[0]).read_bytes(), Path(_a[1])
GERCEK = Path(_a[2]) if len(_a) > 2 else None
D.kurulum()
TA = D.tohum_oku(TOHUM)[0]
GERCEK_PLAN, GERCEK_AYAR, GERCEK_KAYNAK, GERCEK_4F, GERCEK_PENCERE = dict(D.PLAN), dict(D.AYAR), dict(D.KAYNAK), dict(D.DERS4F), D.PENCERE
A = dict(D.AYAR, N=8, T=16, UFUK=2, YUVA=8, YAZ=2, OLC_N=8, OLC_T=60)          # MINI=4, GECIS=2 gerçekteki gibi: 8 Adam adımı
PLAN = dict(D.PLAN, GUNCELLEME=4, KAYIT=2, PARTI=2, ESKI=16, ESKI_EN_COK=32, SONDA=16, BOOT=400)
D.PENCERE, D.ESKI_PANEL, D.ESKI_EGITIM = 32, {904001: 1}, (9045013,)
import jax, jax.numpy as jnp
GPU, TAKLIT = jax.default_backend() == "gpu", jax.default_backend() == "taklit"
TOL = 1e-4 if GPU else 1e-5


class HizliEnv:
    """YALNIZ test hızı için: mobsuz kum–su–kaya haritası. Beden, açlık, susuzluk ve uyku kuralları gerçek Craftax işlevinden gelir; hareket, içme ve gözlem gerçek oyunla adım adım karşılaştırılır.
    Bütün işlevler gerçek JAX'te de izlenebilen değer döndürür; hiçbir yerde None dönen sahte işlev yoktur."""
    def __init__(self, asil, su_payi=.05, hasar=.01):
        from craftax.craftax_classic import game_logic as gl, constants as c
        self.a, self.gl, self.c, self.su, self.hasar = asil, gl, c, su_payi, hasar
        self.default_params = asil.default_params
        taban = asil.reset(jax.random.PRNGKey(1), asil.default_params)[1]
        bos = lambda m: m.replace(mask=jnp.zeros_like(m.mask), position=jnp.zeros_like(m.position))
        self.taban = taban.replace(**{k: bos(getattr(taban, k)) for k in ("zombies", "cows", "skeletons", "arrows")})

    def action_space(self, P): return self.a.action_space(P)

    def reset(self, k, P):
        B, i = self.c.BlockType, jnp.arange(64)
        u, orta = jax.random.uniform(k, (64, 64)), (jnp.abs(i - 32) <= 1)
        m = jnp.where(u < self.su, B.WATER.value, jnp.where(u > .95, B.STONE.value, B.SAND.value)).astype(jnp.int32)
        s = self.taban.replace(map=jnp.where(orta[:, None] & orta[None], B.SAND.value, m).astype(self.taban.map.dtype))
        return self.get_obs(s), s

    def get_obs(self, s):
        B = self.c.BlockType
        g = jnp.pad(s.map, (11, 11), constant_values=B.OUT_OF_BOUNDS.value)
        ust = s.player_position - jnp.array([7, 9], dtype=jnp.int32) // 2 + 11
        h = jax.nn.one_hot(jax.lax.dynamic_slice(g, ust, (7, 9)), num_classes=17)
        iht = jnp.array([s.player_health, s.player_food, s.player_drink, s.player_energy]).astype(jnp.float16) / 10.0
        return jnp.concatenate([jnp.concatenate([h, jnp.zeros((7, 9, 4), jnp.float32)], -1).flatten(), jnp.zeros(12, jnp.float32), iht, jax.nn.one_hot(s.player_direction - 1, num_classes=4), jnp.array([s.light_level, s.is_sleeping])])

    def step(self, k, s, a, P):
        B, Y = self.c.BlockType, self.c.DIRECTIONS
        can0, bas0 = s.player_health, s.achievements
        a = jax.lax.select(s.is_sleeping, 0, a)
        h = s.player_position + Y[s.player_direction]
        ic = (a == 5) & (s.map[h[0], h[1]] == B.WATER.value)
        s = s.replace(player_drink=jnp.where(ic, jnp.minimum(9, s.player_drink + 1), s.player_drink), player_thirst=jnp.where(ic, 0.0, s.player_thirst), achievements=s.achievements.at[self.c.Achievement.COLLECT_DRINK.value].set(s.achievements[self.c.Achievement.COLLECT_DRINK.value] | ic))
        y = jnp.where((a >= 1) & (a <= 4), a, 0)
        q = s.player_position + Y[y]
        ici = ((q >= 0) & (q < 64)).all()
        s = s.replace(player_position=jnp.where(ici & (s.map[jnp.clip(q[0], 0, 63), jnp.clip(q[1], 0, 63)] == B.SAND.value), q, s.player_position), player_direction=jnp.where(y > 0, y, s.player_direction))
        s = self.gl.update_player_intrinsics(s, a)
        s = s.replace(player_health=jnp.maximum(0, s.player_health - 3 * (jax.random.uniform(k, ()) < self.hasar)))
        odul = s.achievements.astype(jnp.float32).sum() - bas0.astype(jnp.float32).sum() + (s.player_health - can0) * 0.1
        s = s.replace(timestep=s.timestep + 1, light_level=self.gl.calculate_light_level(s.timestep + 1, P))
        return self.get_obs(s), s, odul, self.gl.is_game_over(s, P), {}


def hizli_motor(ayar=None, plan=None, **k):
    """Üretim motorunun kendisi; yalnız oyun nesnesi hızlı eşdeğeriyle kurulur."""
    from craftax import craftax_env as ce
    asil = ce.make_craftax_env_from_name
    with mock.patch.object(ce, "make_craftax_env_from_name", lambda *a, **q: HizliEnv(asil(*a, **q), **k)):
        m = D.motor_kur(dict(A, **(ayar or {})), TA)
    m.PLAN = dict(PLAN, **(plan or {}))
    return m


def sessiz(f, *a, **k):
    c = io.StringIO()
    with contextlib.redirect_stdout(c):
        r = f(*a, **k)
    return r, c.getvalue()


def ogrenci(M, tohum=4, keskin=40., su=0.):
    """Yapay öğrenci: rastgele ağ, dolu 64 yuva yerine 8 yuva, sıfır olmayan Adam sayacı."""
    S, g, Y = M.ilk(), np.random.default_rng(tohum), M.A["YUVA"]
    b = np.zeros(17, np.float32); b[5] = su
    return dict(S, bellek=dict(obs=jnp.asarray(g.random((Y, 1345), np.float32)), sonuc=jnp.asarray(g.random((Y, 4), np.float32)), eylem=jnp.asarray(g.integers(17, size=Y).astype(np.int32)), oncelik=jnp.ones(Y, jnp.float32), sayi=jnp.ones(Y, jnp.int32), dolu=jnp.ones(Y, bool)),
                par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * keskin, eylem_b=jnp.asarray(b)), adam=dict(S["adam"], t=jnp.asarray(16, jnp.int32)))


M = hizli_motor()
K = ogrenci(M)
np_ = lambda t: {k: np.asarray(v) for k, v in D.duzle(jax.device_get(t)).items()}


def ayni(a, b):
    a, b = np_(a), np_(b)
    return set(a) == set(b) and all(a[k].dtype == b[k].dtype and np.array_equal(a[k], b[k]) for k in a)


@contextlib.contextmanager
def degis(ad, v):
    e = getattr(D, ad); setattr(D, ad, v)
    try: yield
    finally: setattr(D, ad, e)


def kayitlar(r=1, m=None, k=None):
    E, oz = D.eski_topla(m or M, k or K, r, (m or M).PLAN)
    H, z, es = D.hedefler(E, r, (m or M).PLAN)
    return E, oz, H, z, es


_KAY = {}


def ortak():
    if not _KAY: _KAY["x"] = kayitlar()
    return _KAY["x"]


class Motor(unittest.TestCase):
    """Oyun, PPO ve eski karar yolu. Üretim motoru; hızlı oyun yalnız harita ve mob yükünü azaltır."""
    def test_hizli_oyun_gercek_craftax_ile_ayni(self):
        from craftax.craftax_env import make_craftax_env_from_name
        g = make_craftax_env_from_name("Craftax-Classic-Symbolic-v1", auto_reset=False); h, P, r = HizliEnv(g, hasar=0.), g.default_params, np.random.default_rng(3)
        for t in range(3):
            o, s = h.reset(jax.random.PRNGKey(t), P); s = s.replace(player_drink=jnp.asarray(int(r.integers(1, 9)), s.player_drink.dtype), player_energy=jnp.asarray([9, 3, 8][t], s.player_energy.dtype), player_food=jnp.asarray([9, 0, 3][t], s.player_food.dtype)); s = M.guclu(s); gs = s
            np.testing.assert_array_equal(np.asarray(h.get_obs(s)), np.asarray(g.get_obs(s)))
            for i in range(14):
                a = jnp.asarray(int(r.choice([1, 2, 3, 4, 5, 5, 6 if t else 0])), jnp.int32); k = jax.random.PRNGKey(100 * t + i)
                o1, s, r1, b1, _ = h.step(k, s, a, P)
                bos = lambda m: m.replace(mask=jnp.zeros_like(m.mask), position=jnp.zeros_like(m.position))
                o2, gs, r2, b2, _ = g.step(k, gs.replace(**{q: bos(getattr(gs, q)) for q in ("zombies", "cows", "skeletons", "arrows")}), a, P); s, gs = M.guclu(s), M.guclu(gs)
                temiz = gs.replace(**{q: getattr(s, q) for q in ("zombies", "cows", "skeletons", "arrows")})
                if not np.asarray(temiz.is_sleeping) and int(temiz.player_health) != int(s.player_health): self.fail("beden ayrıldı")
                x, y = np_(s), np_(temiz)
                self.assertEqual([q for q in x if q not in ("state_rng",) and not np.array_equal(x[q], y[q])], [], (t, i)); np.testing.assert_array_equal(np.asarray(h.get_obs(s)), np.asarray(g.get_obs(temiz))); self.assertAlmostEqual(float(r1), float(r2), 5); self.assertEqual(bool(b1), bool(b2))
        self.assertEqual(np.asarray(h.get_obs(s)).dtype, np.asarray(o2).dtype)

    def test_B_baslangici_gercek_craftax(self):
        m = D.motor_kur(dict(A, N=2, OLC_N=2), TA); k = D.anahtar(m, "egitim", 1); (oa, da), (ob, db), (oh, dh) = m.dogur_h(k, 2, jnp.asarray(False)), m.dogur_h(k, 2, jnp.asarray(True)), m.dogur(k, 2)
        self.assertTrue(ayni(dict(o=oa, d=da), dict(o=oh, d=dh))); a, b = np_(da), np_(db)
        self.assertEqual([q for q in a if not np.array_equal(a[q], b[q])], ["player_drink"]); self.assertEqual(a["player_drink"].dtype, b["player_drink"].dtype); self.assertEqual(b["player_drink"].tolist(), [3, 3]); self.assertEqual(a["player_drink"].tolist(), [9, 9])
        self.assertTrue(np.array_equal(a["player_thirst"], b["player_thirst"])); self.assertEqual(np.flatnonzero((np.asarray(oa) != np.asarray(ob)).any(0)).tolist(), [1337]); self.assertEqual(np.asarray(oa).dtype, np.asarray(ob).dtype); self.assertEqual(D.ihtiyaclar(ob).tolist(), [[9, 9, 3, 9]] * 2)
        np.testing.assert_array_equal(np.asarray(ob), np.asarray(jax.vmap(m.env.get_obs)(db)))

    def olayli(self, b, **k):
        S = D.akis_baslat(M, K, 0, "prova-B", b); d = S["dunya"]; n = A["N"]; koy = {}
        for ad, v in k.items(): x = np.array(getattr(d, ad)); [x.__setitem__(i, q) for i, q in v.items()]; koy[ad] = jnp.asarray(x)
        d = d.replace(**koy); return dict(S, dunya=d, obs=jax.vmap(M.env.get_obs)(d).astype(S["obs"].dtype))

    def test_ilk_ve_son_adimda_olum_icme_sure_siniri(self):
        """0: ilk adımda açlıktan ölüm. 1: son adımda ölüm. 2: ilk adımda süre sınırı. 3: son adımda süre sınırı. 4, 5: suya bakıp hep içen dünya (ilk ve son adımda içme)."""
        E, oz, H, z, es = ortak(); T, sn = A["T"], int(M.P.max_timesteps); X = D.cihaza(M, E, H["K"])
        for b in (0, 1):
            S = self.olayli(b, player_health={0: 1, 1: 1}, player_food={0: 0, 1: 0}, player_recover={0: -15., 1: float(-16 + T)}, timestep={2: sn - 1, 3: sn - T}); h = np.array(S["dunya"].map); h[4:6, 32, 33] = M.su_blok; S = dict(S, dunya=S["dunya"].replace(map=jnp.asarray(h), player_direction=jnp.asarray(np.full(A["N"], 2, np.array(S["dunya"].player_direction).dtype))))
            e = np.zeros(17, np.float32); e[5] = 60.; S = dict(S, par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * 0, eylem_b=jnp.asarray(e)))
            S2, o, R = M.blok_h(S, X, D.egitim_ayi(M, "P", np.arange(8), b)); R = {q: np.asarray(v) for q, v in R.items()}; su = 3 if b else 9
            self.assertTrue(R["olum"][0, 0] and R["olum"][T - 1, 1] and R["bitti"][0, 2] and R["bitti"][T - 1, 3] and not R["olum"][0, 2] and not R["olum"][T - 1, 3])
            self.assertEqual(D.ihtiyaclar(R["obs"][1, [0, 2]]).tolist(), [[9, 9, su, 9]] * 2); self.assertEqual(D.ihtiyaclar(S2["obs"])[[1, 3]].tolist(), [[9, 9, su, 9]] * 2)
            self.assertEqual(np.asarray(S2["dunya"].player_drink)[[1, 3]].tolist(), [su] * 2); self.assertFalse(np.asarray(S2["gecici"])[[1, 3]].any() or R["gecici"][1, [0, 2]].any()); self.assertEqual(np.asarray(S2["bol"]["uzunluk"])[[1, 3]].tolist(), [0, 0])
            self.assertEqual((R["v_son"][0, 0], R["v_son"][T - 1, 1]), (0, 0)); self.assertTrue(R["v_son"][0, 2] != 0 and R["v_son"][T - 1, 3] != 0)
            np.testing.assert_allclose(R["av"][T - 1, 1], R["odul"][T - 1, 1] - R["v"][T - 1, 1], atol=1e-5); np.testing.assert_allclose(R["av"][T - 1, 3], R["odul"][T - 1, 3] + A["GAMMA"] * R["v_son"][T - 1, 3] - R["v"][T - 1, 3], atol=1e-5)
            np.testing.assert_allclose(D.gae_bagimsiz(R, R["v_uc"], A["GAMMA"], A["LAM"]), R["av"], atol=1e-4)
            if b: self.assertTrue(R["icme"][0, 4] and R["icme"][:6, 4].all()); self.assertEqual(int(np.asarray(o["say"]["icme"])), int(R["icme"].sum()))
        S = self.olayli(1); self.assertEqual(int(np.asarray(M.blok_h(S, X, D.egitim_ayi(M, "P", np.arange(8)))[1]["say"]["gecis"])), A["N"] * T)

    def test_sifir_katsayili_P_ozgun_ppo_ile_ayni(self):
        E, oz, H, z, es = ortak(); X = {k: D.cihaza(M, E, H[k]) for k in D.OGRENEN}; y = D.ozgun_cekirdek_denetimi(M, K, X); self.assertLessEqual(y[-1]["en_buyuk_fark"], TOL); self.assertEqual(y[-1]["ayrilan_dunya"], 0)
        if TAKLIT: self.assertEqual(y[-1]["en_buyuk_fark"], 0.)
        a, _, Ra = M.blok_iz(K); self.assertFalse(ayni(a["bellek"], K["bellek"]))                       # özgün çekirdek gerçekten yuvaya yazıyor
        bozuk = dict(M.PLAN, KATSAYI=5.)
        with mock.patch.object(M, "blok_h", lambda S, X_, ay: M_blok(S, X["T"], dict(ay, kat=jnp.asarray(5., jnp.float32)))): self.assertRaises(D.DersHatasi, D.ozgun_cekirdek_denetimi, M, K, X)

    def test_eski_kayip_gradyani_ve_birlesik_adim(self):
        E, oz, H, z, es = ortak(); X = {k: D.cihaza(M, E, H[k]) for k in D.OGRENEN}; f = lambda p, x: M.eski_kayip(p, K["bellek"], x); s = {q: v[:3] for q, v in X["T"].items()}
        g = {k: np.asarray(v) for k, v in jax.value_and_grad(f)(K["par"], s)[1].items()}
        for k in ("deger_w", "deger_b", "risk_w", "risk_b"): self.assertFalse(g[k].any(), k)
        for k, i in (("eylem_b", (3,)), ("orta_b", (5,)), ("eylem_w", (7, 2))):
            e = 1e-2; q = np.array(K["par"][k]); a, b = q.copy(), q.copy(); a[i] += e; b[i] -= e; t = (float(f(dict(K["par"], **{k: jnp.asarray(a)}), s)) - float(f(dict(K["par"], **{k: jnp.asarray(b)}), s))) / (2 * e); self.assertAlmostEqual(float(g[k][i]), t, delta=2e-3 + .02 * abs(t))
        lp = D.logsoftmax(np.asarray(M.karar(K["par"], K["bellek"], s["obs"], s["gecici"])["logit"])); lq = np.asarray(s["lq"], float); self.assertAlmostEqual(float(f(K["par"], s)), float((np.exp(lq) * (lq - lp)).sum(-1).mean()), 4)
        self.assertLessEqual(abs(float(f(K["par"], {q: v[:3] for q, v in X["K"].items()}))), 1e-5)
        R = D.cekirdek_sinamalari(M, K, X, H, TA, s := D.Sina()); self.assertGreaterEqual(len(s.gecen), 15); self.assertEqual(R["obs"].shape[:2], (A["T"], A["N"]))

    def test_yuva_salt_okunur_ama_okunuyor(self):
        E, oz, H, z, es = ortak(); X = D.cihaza(M, E, H["K"]); S = D.akis_baslat(M, K, 1)
        S2 = M.blok_h(S, X, D.egitim_ayi(M, "K", np.arange(8)))[0]; self.assertTrue(ayni(S2["bellek"], K["bellek"]))
        bos = {k: jnp.zeros_like(v) for k, v in K["bellek"].items()}; a, b = [np.asarray(M.karar(K["par"], q, S["obs"], S["gecici"])["logit"]) for q in (K["bellek"], bos)]; self.assertGreater(np.abs(a - b).max(), 1e-4)
        self.assertEqual(int(S2["adam"]["t"]), int(K["adam"]["t"]) + 8)

    def test_dort_kol_ayni_baslangic_kaynak_adam(self):
        a, b = D.akis_baslat(M, K, 1), D.akis_baslat(M, K, 2); self.assertTrue(ayni(D.akis_baslat(M, K, 1), a)); self.assertFalse(np.array_equal(np.asarray(a["dunya"].map), np.asarray(b["dunya"].map)))
        self.assertTrue(ayni(a["par"], K["par"]) and ayni(a["adam"], K["adam"])); self.assertFalse(np.asarray(a["gecici"]).any()); self.assertTrue((np.asarray(a["dunya"].player_drink) == 3).all())

    def test_eski_kayit_tek_tek_yeniden_oynatmayla_ayni(self):
        """Seçilen her karar; ayrı, tek dünyalı ve düz Python döngüsüyle yürütülen bağımsız oyundan yeniden kurulur."""
        E, oz, H, z, es = ortak(); kok = [D.anahtar(M, a, 1) for a in ("eski-dunya", "eski-eylem", "eski-cevre")]; f = jax.random.fold_in
        for j in (0, 7):
            w, t0 = E["secim"][j]; o, d = M.env.reset(f(kok[0], int(w)), M.P); d, gec, iz, bit = M.guclu(d), jnp.zeros((1, 21), jnp.float32), [], False
            for t in range(A["OLC_T"]):
                y = M.karar(K["par"], K["bellek"], o[None], gec); a = int(jax.random.categorical(f(f(kok[1], int(w)), t), y["logit"][0]))
                o2, d2, od, b, _ = M.env.step(f(f(kok[2], int(w)), t), d, jnp.asarray(a, jnp.int32), M.P); iz.append(dict(o=np.asarray(o), g=np.asarray(gec[0]), l=np.asarray(y["logit"][0]), a=a, v=float(y["v"][0]), r=float(od), u=bool(d.is_sleeping)))
                fr = np.round((np.asarray(o2, np.float32)[1335:1339] - np.asarray(o, np.float32)[1335:1339]) * 10.); g = np.zeros((1, 21), np.float32); g[0, a] = 1; g[0, 17:] = fr / 10.; gec, o, d = jnp.asarray(g), o2, M.guclu(d2)
                if bool(b): bit = True; break
            uc = 0. if bit else float(M.karar(K["par"], K["bellek"], o[None], gec)["v"][0]); av = 0.
            for q, son in zip(iz[::-1], [uc] + [q["v"] for q in iz[::-1]][:-1]): av = q["r"] + .99 * son - q["v"] + .99 * .95 * av; q["av"] = av
            q = iz[t0]; self.assertFalse(q["u"]); self.assertEqual(int(E["a"][j]), q["a"]); np.testing.assert_array_equal(E["obs"][j], q["o"].astype(np.float32)); np.testing.assert_allclose(E["gecici"][j], q["g"], atol=1e-6)
            np.testing.assert_allclose(E["logit"][j], q["l"], atol=1e-4); self.assertAlmostEqual(float(E["v"][j]), q["v"], 4); self.assertAlmostEqual(float(E["av"][j]), q["av"], 3)
        self.assertEqual(len(E["obs"]), PLAN["ESKI"]); self.assertEqual(len(set(E["secim"][:, 0].tolist())), PLAN["ESKI"]); self.assertTrue((E["secim"][:, 1] < D.PENCERE).all()); self.assertGreater(oz["sinirda_kesilen_bolum"], 0)      # sınırda önyükleme gerçekten kullanıldı

    def test_yedek_dunya_ve_ust_sinir(self):
        """Gerçek toplama çıktısında bazı dünyaların uygun kararı kaldırılır: sıradaki yedek kullanılır ve sayılır."""
        def oyna(p, B, a, b, c, no):
            x, R = M.eski_oyna(p, B, a, b, c, no); n = np.asarray(no); return dict(x, aday=jnp.asarray(np.asarray(x["aday"]) & ~np.isin(n, kapali)[None])), R
        kapali = [2, 5, 16]; E, oz = D.eski_topla(M, K, 1, PLAN, oyna); self.assertEqual((oz["yedek_dunya"], oz["kayit"], oz["bakilan_dunya"]), (3, 16, 19)); self.assertEqual(E["secim"][-2:, 0].tolist(), [17, 18]); self.assertFalse(set(E["secim"][:, 0]) & set(kapali))
        kapali = list(range(17)); self.assertRaises(D.DersHatasi, D.eski_topla, M, K, 1, PLAN, oyna)
        g = GERCEK_PLAN; self.assertEqual((g["ESKI"], g["ESKI_EN_COK"], GERCEK_PENCERE), (96, 192, 128))

    def test_eski_kayit_kararli_akislara_ozel_ve_bozulma_yakalanir(self):
        E, oz, *_ = ortak(); E2, oz2 = D.eski_topla(M, K, 1, PLAN); E3, oz3 = D.eski_topla(M, K, 2, PLAN); self.assertTrue(D.eski_ayni_mi(oz, oz2)); self.assertEqual(oz["tam_ozet"], oz2["tam_ozet"]); self.assertFalse(D.eski_ayni_mi(oz, oz3))
        k = dict(oz2, sayisal=dict(oz2["sayisal"], av_ort=oz2["sayisal"]["av_ort"] + .01)); self.assertFalse(D.eski_ayni_mi(oz, k)); uz = lambda x: max([len(x)] + [uz(q) for q in x]) if isinstance(x, list) else max([uz(q) for q in x.values()], default=0) if isinstance(x, dict) else 0; self.assertLessEqual(uz(json.loads(json.dumps(oz))), 17); self.assertNotIn('"obs"', json.dumps(oz))
        def bozuk(*a): x, R = M.eski_oyna(*a); return dict(x, av=x["av"] + .1), R
        self.assertRaisesRegex(D.DersHatasi, "GAE", D.eski_topla, M, K, 1, PLAN, bozuk)
        def bozuk2(*a): x, R = M.eski_oyna(*a); return dict(x, gecici=x["gecici"][::-1]), R
        self.assertRaisesRegex(D.DersHatasi, "özgün dağılımı", D.eski_topla, M, K, 1, PLAN, bozuk2)

    def test_olcum_kopyasi_A_da_ozgun_olcumle_ayni_B_de_uc_alan(self):
        y, _ = D.parti_olc(M, K["par"], K["bellek"], D.TUM_ACIK, 900601, None); h = D.parti_h(M, K["par"], K["bellek"], dict(resmi=900601, ortam="A")); self.assertEqual({k: h[k] for k in y}, y); self.assertEqual(set(h) - set(y), {*D.OLCUM_EK, "dunya"})
        b = D.parti_h(M, K["par"], K["bellek"], dict(amac="panel-B", akis=1, parti=1, ortam="B")); D.panel_denetle(b, 8, "b", "B", 1); D.panel_denetle(h, 8, "a", "A", 0); self.assertEqual(set(b["ilk_su"]), {3}); self.assertEqual(b["dunya_no"], list(range(8, 16)))
        self.assertRaises(D.BozukKayit, D.panel_denetle, b, 8, "b", "A", 1); self.assertTrue(np.array_equal(np.array(h["ilk_yeme"]), np.array(y["ilk_yeme"])))

    def test_toparlanma_ve_ilk_icme_oyun_kaydindan(self):
        """Suya bakan ve hep içen öğrenci: B'de ilk geçişte 4'e çıkar. Suya bakmayan hiç toparlanmaz. A'da başarım yine ilk içmeyi verir."""
        class Sulu(HizliEnv):
            def reset(self, k, P):
                o, s = super().reset(k, P); s = s.replace(map=s.map.at[33, 32].set(M.su_blok), player_direction=jnp.asarray(4 if su else 3, s.player_direction.dtype)); return self.get_obs(s), s
        from craftax import craftax_env as ce; asil = ce.make_craftax_env_from_name; e = np.zeros(17, np.float32); e[5] = 60.
        for su in (1, 0):
            with mock.patch.object(ce, "make_craftax_env_from_name", lambda *a, **q: Sulu(asil(*a, **q), hasar=0.)): m = D.motor_kur(dict(A, OLC_N=4, OLC_T=40), TA)
            p = dict(K["par"], eylem_w=K["par"]["eylem_w"] * 0, eylem_b=jnp.asarray(e)); h = D.parti_h(m, p, K["bellek"], dict(amac="panel-B", akis=1, parti=0, ortam="B")); a = D.parti_h(m, p, K["bellek"], dict(amac="panel-A", akis=1, parti=0, ortam="A"))
            self.assertEqual((h["top_ilk"], h["icme_oyun"]), ([1] * 4, [1] * 4) if su else ([-1] * 4, [-1] * 4)); self.assertEqual(a["icme_oyun"], [1] * 4 if su else [-1] * 4); self.assertEqual(a["ilk_icme"], [-1] * 4)      # su 9 iken içince ihtiyaç artmaz; oyun kaydı yine sayar
            o = D.olculer(h, "B"); self.assertEqual(o["toparlanma"].tolist(), [float(su)] * 4); self.assertNotIn("toparlanma", D.olculer(a, "A"))

    def test_uygun_adim_secimi(self):
        aday = np.zeros(32, bool); aday[[3, 9, 20, 31]] = True; k = D.kok_ozeti("eski-secim", 1); t = [D.eski_adim_sec(aday, k, w) for w in range(4000)]; self.assertEqual(set(t), {3, 9, 20, 31}); s = np.bincount(t)[[3, 9, 20, 31]]; self.assertLess(np.square(s - 1000).sum() / 1000, 16.3); self.assertEqual(t[:50], [D.eski_adim_sec(aday, k, w) for w in range(50)]); self.assertIsNone(D.eski_adim_sec(aday * False, k, 1))


M_blok = M.blok_h


class Hedef(unittest.TestCase):
    def yapay(self, n=96, av=None):
        g = np.random.default_rng(1); return dict(logit=g.normal(size=(n, 17)).astype(np.float32) * 2, a=g.integers(17, size=n).astype(np.int32), av=(g.normal(size=n) if av is None else np.asarray(av)).astype(np.float32))

    def test_K_S_T_hedefleri(self):
        E = self.yapay(); H, z, es = D.hedefler(E, 1, GERCEK_PLAN); s = lambda l: np.exp(l) / np.exp(l).sum(-1, keepdims=True); l = E["logit"].astype(float)
        np.testing.assert_allclose(np.exp(H["K"]), s(l), atol=1e-9); a = E["av"].astype(float); zz = np.clip((a - a.mean()) / a.std(), -2, 2); np.testing.assert_allclose(z, zz); m = l.copy()
        for i in range(96): m[i, E["a"][i]] += .5 * zz[i]
        np.testing.assert_allclose(np.exp(H["S"]), s(m), atol=1e-9); np.testing.assert_array_equal(H["T"], H["K"][es]); self.assertIs(H["P"], H["K"]); np.testing.assert_allclose(np.exp(np.stack(list(H.values()))).sum(-1), 1)
        for i in range(96): d = np.exp(H["S"][i]) - np.exp(H["K"][i]); self.assertTrue(np.sign(d[E["a"][i]]) == np.sign(zz[i]) and (np.sign(np.delete(d, E["a"][i])) == -np.sign(zz[i])).all())
        o = D.hedef_ozeti(H, z, es, E); self.assertEqual(o["sabit_nokta"], 0); self.assertGreater(o["T_K"], o["S_K"]); self.assertGreater(o["S_K"], 0)

    def test_sifir_ve_uc_avantaj(self):
        for av in (np.zeros(96), np.full(96, 7.25)):
            H, z, es = D.hedefler(self.yapay(av=av), 1, GERCEK_PLAN); self.assertFalse(z.any()); np.testing.assert_array_equal(H["S"], H["K"])
        a = np.zeros(96); a[0] = 1e6; H, z, _ = D.hedefler(self.yapay(av=a), 1, GERCEK_PLAN); self.assertEqual(z[0], 2.); self.assertTrue(np.isfinite(H["S"]).all())
        H, z, _ = D.hedefler(self.yapay(av=np.linspace(0, 1e-9, 96)), 1, GERCEK_PLAN); self.assertLess(np.abs(z).max(), 1e-2)          # payda en az 1e-6

    def test_yanlis_eslemede_sabit_nokta_yok(self):
        for r in range(1, 5):
            for n in (2, 3, 16, 96): p = D.yanlis_es(n, r); self.assertEqual(sorted(p), list(range(n))); self.assertFalse((p == np.arange(n)).any()); np.testing.assert_array_equal(p, D.yanlis_es(n, r))
        self.assertRaises(D.DersHatasi, D.yanlis_es, 1, 1); self.assertNotEqual(D.yanlis_es(96, 1).tolist(), D.yanlis_es(96, 2).tolist())

    def test_her_turda_sekiz_ayri_sunum(self):
        for r in range(1, 5):
            d = D.sunum_destesi(96, r, GERCEK_PLAN); self.assertEqual(d.shape, (64, 8)); self.assertTrue(all(len(set(x)) == 8 for x in d.tolist())); y = d.ravel()
            for i in range(5): self.assertEqual(sorted(y[96 * i:96 * i + 96]), list(range(96)))
            s = np.bincount(y, minlength=96); self.assertEqual((s.sum(), s.min(), s.max()), (512, 5, 6)); np.testing.assert_array_equal(d, D.sunum_destesi(96, r, GERCEK_PLAN))
        self.assertRaises(D.DersHatasi, D.sunum_destesi, 95, 1, GERCEK_PLAN); g = GERCEK_AYAR; self.assertEqual(g["MINI"] * g["GECIS"], GERCEK_PLAN["SUNUM"]); y = D.yeni_deneyim(g, GERCEK_PLAN); self.assertEqual((y["kol_basina"], y["toplam"], y["yeniden_sunum"]), (524288, 8388608, 8192))


class SahteSurec:
    """Temiz süreç işlevinin kendisini aynı Python içinde, hızlı oyunlu motorla çalıştırır; yalnız süreç açma maliyetini kaldırır. Gerçek alt süreç ayrı testtedir."""
    def __init__(self, g, motor): D.temiz_surec(json.loads(json.dumps(g)), motor)
    def poll(self): return 0


def yerinde(m): return lambda g: SahteSurec(g, m)


class Kayit(unittest.TestCase):
    """Devam kaydı, ağırlık paketi, temiz süreç ve yazma kapısı."""
    def test_devam_kaydi_geri_alma_ve_bozulma(self):
        E, oz, H, z, es = ortak(); X = D.cihaza(M, E, H["K"]); S = M.blok_h(D.akis_baslat(M, K, 1), X, D.egitim_ayi(M, "K", np.arange(8)))[0]; b = dict(is_="1/K", deney="d", eski=oz["ayrik_ozet"]); h = D.devam_paketi(M, S, dict(b, guncelleme=1, seri=[0], adam_bas=16))
        T, m = D.devam_ac(M, h, K, b); self.assertTrue(ayni(T, S)); a, c = [M.blok_h(q, X, D.egitim_ayi(M, "K", np.arange(8, 16)))[0] for q in (S, T)]; self.assertTrue(ayni(a, c))
        for y in (dict(b, is_="1/S"), dict(b, eski="x"), dict(b, deney="e")): self.assertRaises(D.BozukKayit, D.devam_ac, M, h, K, y)
        self.assertRaises(D.BozukKayit, D.devam_ac, M, h[:-40], K, b); q = bytearray(h); q[len(q) // 2] ^= 1; self.assertRaises(D.BozukKayit, D.devam_ac, M, bytes(q), K, b)
        self.assertRaises(D.BozukKayit, D.devam_ac, M, D.devam_paketi(M, S, dict(b, guncelleme=2, seri=[0, 0], adam_bas=16)), K, b)          # Adam sayacı ile güncelleme sayısı uyuşmuyor
        with np.load(io.BytesIO(h)) as f: self.assertFalse([k for k in f.files if "bellek" in k or "eski" in k.replace("kapi_eski", "").replace("keskin", "")]); self.assertEqual({k.split("/")[1] for k in f.files if k != "meta"}, {"par", "adam", "dunya", "obs", "gecici", "bol", "anahtar"})

    def test_agirlik_paketi_yalniz_agirlik(self):
        h = D.ag_paketi(D.numpyye(M, K["par"]), dict(kol="K", akis=1)); p, m = D.ag_ac(h, M.par0); self.assertTrue(ayni(p, K["par"])); self.assertEqual(sum(v.size for v in p.values()), 97618)
        with np.load(io.BytesIO(h)) as f: self.assertEqual({k.split("/")[0] for k in f.files}, {"meta", "par"}); self.assertFalse(re.search("adam|obs|tohum|eski|logit", str(f["meta"]).lower().replace("kapi_eski", "").replace("keskin", "")))
        q = bytearray(h); q[200] ^= 4; self.assertRaises(D.BozukKayit, D.ag_ac, bytes(q), M.par0); self.assertRaises(D.BozukKayit, D.ag_ac, D.ag_paketi(dict(p, orta_b=p["orta_b"][:5]), {}), M.par0); self.assertRaises(D.BozukKayit, D.ag_paketi, dict(p, orta_b=p["orta_b"] * np.nan), {})

    def sonda(self): g = np.random.default_rng(2); return dict(obs=np.asarray(D.akis_baslat(M, K, 1)["obs"], np.float32), gecici=g.random((8, 21), np.float32))

    def test_gercek_alt_surec_gercek_craftax(self):
        """Ayrı Python süreci, gerçek Craftax, en küçük bütçe: karar eşliği, yalnız izinli dosyalar, sıra ve sonuç eşliği."""
        ay = dict(A, OLC_N=2, OLC_T=3, N=2, T=2, MINI=2); m = D.motor_kur(ay, TA); m.PLAN = PLAN; al = {}
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, DIBEKGOZ_TOKEN="gizli"):
            asil = D.surec_baslat; gor = {}
            def bas(g): p = asil(g); gor["g"] = g; return p
            y = D.temiz_degerlendir(m, K, TOHUM, dict(K_1=D.ag_paketi(D.numpyye(M, K["par"]), {})), [dict(ad="a", paket="K_1", amac="panel-B", akis=1, parti=q, ortam="B") for q in range(1)], self.sonda(), t, GPU, lambda ad, v: al.update({ad: v}), bas)
            self.assertEqual([p.name for p in Path(t).iterdir() if p.name != "derleme"], [])                      # geçici girdi silindi
        self.assertLessEqual(max(y["karar_farki"].values()), D.LP_TOL); self.assertEqual(y["acilan"], ["ag_K_1.npz", "ortak.npz", "sonda.npz"]); self.assertEqual(al["a"], D.parti_h(m, K["par"], K["bellek"], dict(amac="panel-B", akis=1, parti=0, ortam="B"))); self.assertEqual(set(al["a"]["ilk_su"]), {3})
        self.assertEqual(set(gor["g"]), {"ayar", "dizin", "gpu", "paketler", "isler"}); self.assertNotIn("gizli", json.dumps(gor["g"]))

    def test_temiz_surec_hatalari(self):
        p, i, s = dict(K_1=D.ag_paketi(D.numpyye(M, K["par"]), {})), [dict(ad="a", paket="K_1", amac="panel-B", akis=1, parti=0, ortam="B")], self.sonda()
        class Bozan(SahteSurec):
            def __init__(z, g, motor, f): f(g); super().__init__(g, motor)
        def agirlik(g): q = D.numpyye(M, K["par"]); (Path(g["dizin"]) / "ag_K_1.npz").write_bytes(D.ag_paketi(dict(q, eylem_b=q["eylem_b"] + np.arange(17, dtype=np.float32)), {}))
        def yuva(g): f = Path(g["dizin"]) / "ortak.npz"; o = dict(np.load(f)); o["sonuc"] = o["sonuc"] * 0; np.savez(f, **o)
        class Olen(SahteSurec):
            def __init__(z, g, motor): (Path(g["dizin"]) / "surec.txt").write_text("iz: patladı")
            def poll(z): return 1
        with tempfile.TemporaryDirectory() as t:
            for f in (agirlik, yuva): self.assertRaises(D.DersHatasi, D.temiz_degerlendir, M, K, TOHUM, p, i, s, t, False, surec=lambda g, f=f: Bozan(g, M, f))
            self.assertRaisesRegex(D.DersHatasi, "patladı", D.temiz_degerlendir, M, K, TOHUM, p, i, s, t, False, surec=lambda g: Olen(g, M)); self.assertEqual(list(Path(t).iterdir()), [])
            if not GPU: self.assertRaisesRegex(D.DersHatasi, "GPU görmüyor", D.temiz_degerlendir, M, K, TOHUM, p, i, s, t, True, surec=yerinde(M))

    def test_ayni_durum_kurali(self):
        a = dict(x=np.arange(3), y=np.ones(3, np.float32)); b = dict(a, y=a["y"] + np.float32(5e-5)); c = dict(a, x=np.array([0, 1, 3])); f = D.ayni_durum
        self.assertEqual([f(True, a, a), f(True, a, b), f(False, a, b), f(False, a, c), f(False, a, dict(a, y=a["y"] + np.float32(1e-3)))], [True, False, True, False, False])

    def test_yazma_kapisi(self):
        with tempfile.TemporaryDirectory() as t:
            k = D.Klasor(t, "abc"); self.assertRaises(D.DersHatasi, k.yaz, "a.json", b"1"); k.oturum_ac()
            for a in ("../x", "a/b", "/etc/x", ".."): self.assertRaises(D.DersHatasi, k.yaz, a, b"1")
            k.yaz("a.json", b"1"); k2 = D.Klasor(t, "abc", makine="baska"); self.assertRaises(D.Cakisma, k2.oturum_ac); k2.oturum_ac(zorla=True); self.assertRaises(D.Cakisma, k.yaz, "a.json", b"2"); self.assertEqual(sorted(str(p.relative_to(t)) for p in Path(t).rglob("*") if p.is_file()), ["Ders4H/abc/a.json", "Ders4H/abc/oturum.json"])

    def test_kimlik_ve_anahtarlar(self):
        f = lambda A_=GERCEK_AYAR, p=GERCEK_PLAN, k=GERCEK_KAYNAK, q=GERCEK_4F: D.kimlik_kur(A_, p, k, q)[0]; a = f(); self.assertEqual(a, f()); self.assertEqual(len(a), 12)
        for y in (f(dict(GERCEK_AYAR, LR=1e-4)), f(p=dict(GERCEK_PLAN, KATSAYI=.1)), f(k=dict(GERCEK_KAYNAK, npz="0")), f(q=dict(GERCEK_4F, kod="0"))): self.assertNotEqual(a, y)
        with degis("KOD_OZETI", "x"): self.assertNotEqual(a, f())
        with degis("ANAHTAR_SURUMU", "4H-v2"): self.assertNotEqual(a, f())
        with degis("BIRINCIL", D.BIRINCIL[:4]): self.assertEqual(len(D.HIPOTEZLER["birincil"]), 5)
        p = D.anahtar_plani(GERCEK_PLAN); self.assertEqual(len(p), 9 * 4 + 4); self.assertEqual(np.asarray(D.anahtar(M, "panel-A", 1)).dtype, np.uint32); self.assertEqual(np.asarray(D.anahtar(M, "panel-A", 1)).shape, np.asarray(jax.random.PRNGKey(0)).shape); self.assertRaises(D.DersHatasi, D.kok_ozeti, "bilinmeyen", 1)
        self.assertEqual((GERCEK_PLAN["KATSAYI"], GERCEK_PLAN["DUZELTME"], GERCEK_PLAN["GUNCELLEME"], GERCEK_PLAN["AKIS"], GERCEK_PLAN["PARTI"] * GERCEK_AYAR["OLC_N"], GERCEK_PLAN["BOOT"]), (.05, .5, 64, 4, 256, 20000))

    def test_dunya_cakismasi_yakalanir(self):
        y = D.dunyalari_denetle(M, PLAN); self.assertEqual(y["yeni_dunya"], 4 * (4 * 8 + 8) + 5 * 32 + 8 + 16); self.assertEqual(y["ozet"]["panel/1/A/0"]["n"], 8)
        asil = D.kok_ozeti
        with degis("kok_ozeti", lambda a, r: asil("panel-A" if a == "panel-B" else a, r)): self.assertRaisesRegex(D.DersHatasi, "Dünya çakışması", D.dunyalari_denetle, M, PLAN)

    def test_korunan_islevler_4F_ile_bayt_bayt(self):
        a, b = KOD.read_text("utf-8"), F4_YOL.read_text("utf-8")
        def al(s, ad, g):
            i = re.search(rf"(?m)^{g}def {ad}\(", s).start(); q = re.search(rf"(?m)^{g}(?=[^\s)\]}}#])", s[s.index("\n", i) + 1:]); return s[i:s.index("\n", i) + 1 + q.start()].split("\n    # ──")[0].split("\n# ══")[0].rstrip()
        for ad in ("guclu", "sec", "govde", "eski_oku", "birim", "ag_tam", "ag", "dogur", "oyna", "oyna_k", "maliyet", "su_yasi", "kriz_adim", "gecici_yap", "ilk_durum", "sonuclar", "bellek_yaz", "kayip", "adam", "gae", "blok_iz", "ileri", "hasar_ayir", "olc"): self.assertEqual(al(a, ad, "    "), al(b, ad, "    "), ad)
        for ad in ("ac", "paketle", "duzle", "topla", "agirlik_id", "tohum_oku", "eski_referans", "craftax_ayni", "kurulum", "parti_olc", "gae_bagimsiz", "agac_farki"): self.assertEqual(al(a, ad, ""), al(b, ad, ""), ad)
        x, y = al(a, "olc_h", "    ").split("\n"), al(b, "olc", "    ").split("\n"); self.assertEqual(len(x), len(y)); fark = [i for i, (p, q) in enumerate(zip(x, y)) if p != q]; self.assertEqual(len(fark), 5)
        i, j = a.index("AYAR = dict("), b.index("AYAR = dict("); self.assertEqual(a[i:a.index("\nBASARIM_SAYISI", i)], b[j:b.index("\nBASARIM_SAYISI", j)])

    def test_kodda_yasak_yollar_yok(self):
        s = KOD.read_text("utf-8"); self.assertFalse(re.search(r"(?i)qhm|qwen|requests|urllib|socket|api\.github|openai|anthropic|git push|DIBEKGOZ_TOKEN\"\]", s)); self.assertEqual(re.findall(r"\w*DIBEKGOZ_TOKEN\w*", s), ["DIBEKGOZ_TOKEN"]); self.assertNotIn("1PUZ", s); self.assertNotIn("drive.google.com", s)
        n = json.loads((KOK / "Dibekgoz_006B_Ders4H_T4.ipynb").read_text("utf-8")); h = [c for c in n["cells"] if c["cell_type"] == "code"]; self.assertEqual(len(h), 1); self.assertEqual("".join(h[0]["source"]), s); self.assertEqual(h[0]["outputs"], []); self.assertEqual(hashlib.sha256(s.replace(D.KOD_OZETI, "@@KOD_OZETI@@", 1).encode()).hexdigest()[:16], D.KOD_OZETI)

    @unittest.skipUnless(GERCEK, "gerçek 3. ders kaydı verilmedi")
    def test_gercek_ogrenci(self):
        """Gerçek ders_0003.npz: kimlik, sayaçlar, 64 yuva, tam ayarda gerçek Craftax başlangıcı ve sıfır katsayı/yuva kuralı."""
        h = GERCEK.read_bytes(); self.assertEqual(hashlib.sha256(h).hexdigest(), GERCEK_KAYNAK["npz"]); d, m, t = D.ac(h); self.assertEqual(t, TOHUM); self.assertEqual(m["ayar"], GERCEK_AYAR); self.assertEqual(m["son_agirlik"], GERCEK_KAYNAK["agirlik"]); self.assertEqual(d["bellek/obs"].shape, (64, 1345)); e = m["ders"]["olcumler"]["son"]
        for k, v in GERCEK_KAYNAK["resmi"].items(): self.assertAlmostEqual(np.mean(e[k]["odul"]), v["odul"], 2); self.assertAlmostEqual(np.mean(e[k]["uzunluk"]), v["yasam"], 1); self.assertEqual(len(e[k]["odul"]), 64)
        m2 = hizli_motor(dict(YUVA=64)); par = {k[4:]: jnp.asarray(v) for k, v in d.items() if k.startswith("par/")}; B = {k[7:]: jnp.asarray(v) for k, v in d.items() if k.startswith("bellek/")}; S0 = m2.ilk(); G = dict(S0, par=par, bellek=B, adam=dict(m={k[7:]: jnp.asarray(v) for k, v in d.items() if k.startswith("adam/m/")}, v={k[7:]: jnp.asarray(v) for k, v in d.items() if k.startswith("adam/v/")}, t=jnp.asarray(d["adam/t"])))
        self.assertEqual(D.agirlik_id(par), GERCEK_KAYNAK["agirlik"]); E, oz, H, z, es = kayitlar(1, m2, G); X = {k: D.cihaza(m2, E, H[k]) for k in D.OGRENEN}; y = D.ozgun_cekirdek_denetimi(m2, G, X); self.assertLessEqual(y[-1]["en_buyuk_fark"], TOL)
        S = D.akis_baslat(m2, G, 1); S2, o, _ = m2.blok_h(S, X["S"], D.egitim_ayi(m2, "S", np.arange(8))); self.assertEqual(int(S2["adam"]["t"]), 279952 + 8); self.assertTrue(ayni(S2["bellek"], B)); q = D.seri_satiri(m2, "S", jax.device_get(o)); self.assertGreater(q["gr_eski"], 0); print(f"\n  gerçek öğrenci, küçük prova: S eski KL {q['eski_kl']:.2e}, 0,05·eski/PPO {q['eski_ppo_orani']:.2e}", file=sys.stderr)


class Istatistik(unittest.TestCase):
    def test_bootstrap_bagimsiz_hesapla_ayni(self):
        g = np.random.default_rng(1); F = dict(a=g.normal(size=(4, 12)), b=g.integers(-1, 2, (4, 12)).astype(float)); y = D.fark_tablosu(F, 300); h = np.random.default_rng([D.ANALIZ_TOHUMU, 4, 12]); a, d = h.integers(4, size=(300, 4, 1)), h.integers(12, size=(300, 4, 12))
        for k, f in F.items():
            o = [np.mean([f[a[i, j, 0]][d[i, j]].mean() for j in range(4)]) for i in range(300)]; np.testing.assert_allclose(y[k]["ar99"], np.percentile(o, [.5, 99.5]), atol=1e-9); np.testing.assert_allclose(y[k]["ar95"], np.percentile(o, [2.5, 97.5]), atol=1e-9)
            m = f.mean(1); s = m.std(ddof=1) / 2; np.testing.assert_allclose(y[k]["t99"], [m.mean() - 5.840909309733355 * s, m.mean() + 5.840909309733355 * s]); np.testing.assert_allclose(y[k]["birini_cikaran"], [np.delete(m, i).mean() for i in range(4)]); np.testing.assert_allclose(y[k]["akis"], m)
        self.assertRaises(D.BozukKayit, D.fark_tablosu, dict(a=np.full((4, 3), np.nan)), 100); self.assertRaises(D.BozukKayit, D.fark_tablosu, dict(a=np.zeros((4, 0))), 100)
        w = D.cekilis_agirligi(4, 12, 300); self.assertTrue((w.sum(1) == 48).all()); u = w.reshape(300, 4, 12).sum(2) / 12; self.assertTrue(((u == np.rint(u)).all()) and u.max() >= 3)          # aynı akış birden çok seçilebiliyor

    def test_olcu_tanimlari_ve_payda(self):
        h = json.loads(json.dumps(Tablo.panel())); n = 8; h.update(top_ilk=[1, 32, 33, -1, -1, 5, -1, 40], icme_oyun=[1, 30, 33, 4, -1, 5, -1, 2], uzunluk=[60, 60, 60, 32, 33, 60, 10, 60], olum=[0, 0, 0, 1, 1, 1, 0, 0], sure=[0] * 6 + [1, 0]); o = D.olculer(h, "B")
        self.assertEqual(o["toparlanma"].tolist(), [1, 1, 0, 0, 0, 1, 0, 0]); self.assertEqual(o["icme128"].tolist(), [1, 1, 0, 1, 0, 1, 0, 1]); self.assertEqual(o["ilk_icme_sinirli"].tolist(), [1, 30, 32, 4, 32, 5, 32, 2]); self.assertEqual(o["erken_olum"].tolist(), [0, 0, 0, 1, 0, 0, 0, 0]); self.assertEqual({len(v) for v in o.values()}, {n})

    def test_panel_denetimi_bozuklugu_yakalar(self):
        h = Tablo.panel("B"); D.panel_denetle(h, 8, "x", "B", 0); d = lambda **k: dict(h, **k)
        for q in ({k: v for k, v in h.items() if k != "odul"}, d(fazla=[0] * 8), d(odul=h["odul"][:7]), d(odul=[float("nan")] + h["odul"][1:]), d(dunya_no=h["dunya_no"][::-1]), d(dunya=[h["dunya"][0]] * 8), d(ilk_su=[9] * 8), d(top_ilk=[1] * 8, icme_oyun=[-1] * 8), d(uzunluk=[0] * 8), d(olum=[1] * 8, sure=[1] * 8), d(top_ilk=h["uzunluk"], olum=[1] * 8, sure=[0] * 8, bitmedi=[0] * 8)):
            self.assertRaises(D.BozukKayit, D.panel_denetle, q, 8, "x", "B", 0)


class Tablo(unittest.TestCase):
    """Yapay sonuçlarla karar sözleşmesi: hüküm ve metinler yalnız sağlanan koşullardan çıkar."""
    _p = {}
    @classmethod
    def panel(cls, o="A"):
        if o not in cls._p: cls._p[o] = D.parti_h(M, K["par"], K["bellek"], dict(amac=f"panel-{o}", akis=1, parti=0, ortam=o))
        return cls._p[o]

    def hukum(self, dusen=None, **k):
        """k: 'B_K_F_toparlanma' → dört akış ortalaması (dizi) veya tek sayı; dünya gürültüsü küçük ve ortalaması sıfır. Kalan bütün farklar K ve P için tutarlı kurulur."""
        n, g = 64, np.random.default_rng(3); T = {}
        for o in "AB":
            T[o] = {}
            for a, b in D.CIFTLER:
                F = {}
                for m in ("odul", "uzunluk", "toparlanma"):
                    v = np.broadcast_to(np.asarray(k.get(f"{o}_{a}_{b}_{m}", 0.), float), 4); e = g.normal(size=(4, n)) * k.get("gur", .02); F[m] = v[:, None] + e - e.mean(1, keepdims=True)
                T[o][f"{a}−{b}"] = D.fark_tablosu(F, 2000)
        return D.karar_ver(T, dusen or dict(A=[], B=[]))

    IYI = dict(B_K_F_toparlanma=[.2, .21, .19, .2], A_K_F_odul=[.1, .11, .09, .1], B_K_P_toparlanma=[.01, .0, .02, .01], A_K_P_odul=[1., 1.1, .9, 1.], A_K_S_odul=[.5, .52, .48, .5], A_P_F_odul=[-.9, -1., -.8, -.9])

    def test_pozitif(self):
        k = self.hukum(**self.IYI); self.assertEqual(k["hukum"], "UYUM VE KORUMA BİRLİKTE DESTEKLENDİ"); self.assertEqual(len(k["desteklenen"]), 5); self.assertTrue(k["p_kaybi"]); m = " ".join(k["yorum"]); self.assertIn("korunmuş olabilir", m); self.assertIn("kaybı azaltmış olabilir", m); self.assertIn("aktarım yoktur", k["ilerleme"]); self.assertNotIn("önledik", m)

    def test_uc_gecer_dort_bes_gecmez(self):
        k = self.hukum(**dict(self.IYI, A_K_P_odul=[1., -.9, .8, -.7], A_K_S_odul=0., A_P_F_odul=0.)); self.assertEqual(k["hukum"], "UYUM VE KORUMA BİRLİKTE DESTEKLENDİ"); m = " ".join(k["yorum"]); self.assertIn("koruma üstünlüğü gösterilemedi", m); self.assertIn("(S) geçtiği gösterilemedi", m); self.assertIn("unutmanın önlendiği söylenemez", m); self.assertNotIn("kaybı azaltmış", m)

    def test_olumsuz_bos_ve_uc_tek_akis(self):
        k = self.hukum(**dict(self.IYI, B_K_F_toparlanma=-.2, A_K_F_odul=[-1., -1.1, -.9, -1.])); self.assertEqual(k["hukum"], "KOŞULLAR SAĞLANMADI"); self.assertEqual([b["hukum"] for b in k["birincil"]][:2], ["MARJIN ALTINDA"] * 2)
        k = self.hukum(); h = [b["hukum"] for b in k["birincil"]]; self.assertEqual(k["hukum"], "BELİRSİZ"); self.assertEqual(h, ["BELİRSİZ", "DESTEKLENDİ", "DESTEKLENDİ", "BELİRSİZ", "BELİRSİZ"]); self.assertIn("Belirsizlik, başarısızlık veya eşitlik", " ".join(k["yorum"]))
        k = self.hukum(**dict(self.IYI, B_K_F_toparlanma=[.9, 0., 0., 0.], A_K_P_odul=[9., 0, 0, 0])); b = k["birincil"]; self.assertEqual((b[0]["hukum"], b[3]["hukum"]), ("BELİRSİZ", "BELİRSİZ")); self.assertIn("tek_akis", b[0]["eksik"]); self.assertIn("t", b[0]["eksik"]); self.assertGreater(b[0]["sonuc"]["ortalama"], .03)

    def test_marj_kenarlari(self):
        o = lambda v, ar=None: dict(ortalama=v, ar99=ar or [v, v], t99=ar or [v, v], birini_cikaran=[v] * 4); f = lambda *a: D.birincil_hukum(*a)["hukum"]
        self.assertEqual(f(o(.03), 0., .03), "DESTEKLENDİ"); self.assertEqual(f(o(.0299), 0., .03), "BELİRSİZ"); self.assertEqual(f(o(0.), 0., None), "BELİRSİZ"); self.assertEqual(f(o(-.2), -.2, None), "BELİRSİZ"); self.assertEqual(f(o(-.19), -.2, None), "DESTEKLENDİ"); self.assertEqual(f(o(-.21), -.2, None), "MARJIN ALTINDA")
        self.assertEqual(f(dict(o(1.), t99=[-.1, 2.]), 0., None), "BELİRSİZ"); self.assertEqual(f(dict(o(1.), ar99=[-.1, 2.]), 0., None), "BELİRSİZ"); self.assertEqual(f(dict(o(1.), birini_cikaran=[1, 1, 1, 0.]), 0., None), "BELİRSİZ"); self.assertEqual(f(dict(o(1.), t99=None), 0., None), "BELİRSİZ")

    def test_zarar_olumlu_oneriyi_durdurur(self):
        for o in "AB":
            k = self.hukum(**dict(self.IYI, **{f"{o}_K_F_uzunluk": [-40., -41., -39., -40.]})); self.assertEqual(k["hukum"], "ZARAR UYARISI"); self.assertEqual(k["zarar"], [f"{o}: K−F yaşam"]); self.assertIn("Olumlu genel öneri yoktur", k["ilerleme"])
        k = self.hukum(**dict(self.IYI, A_K_F_uzunluk=[-90., 30., -60., 20.])); self.assertEqual(k["zarar"], []); self.assertIn("zarar olmadığını göstermez", " ".join(k["yorum"]))
        k = self.hukum(dict(A=["masa kurma"], B=[]), **self.IYI); self.assertIn("masa kurma", " ".join(k["yorum"])); f = D.dusen_beceriler; self.assertEqual(f(["a", "b", "c"], dict(a=(75, 100), b=(76, 100), c=(10, 100)), dict(a=(80, 100), b=(80, 100), c=(79, 100))), ["a"])


class Kesinti(BaseException): pass


def zarfla(v): return json.dumps(dict(sha256=hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode()).hexdigest(), veri=v), ensure_ascii=False, sort_keys=True).encode()


def yapay_006b(kok, m=None):
    """Küçük biçimli yapay 006B: 3. ders kaydı (kendi motorunun gerçek ölçümüyle) ve bitmiş görünen 4F koşusu."""
    m = m or M; kok = Path(kok); S = ogrenci(m); k = D.agirlik_id(S["par"]); son = {a: D.parti_olc(m, S["par"], S["bellek"], D.TUM_ACIK, no, None)[0] for a, no in D.OLCUM_SETLERI.items()}
    h = D.paketle(D.numpyye(m, S), dict(sema=D.SEMA, ogrenci=D.OGRENCI, ayar=m.A, toplam=dict(guncelleme=2, gecis=64), son_agirlik=k, ders=dict(no=3, durum="bitti", olcumler=dict(son=son))), TOHUM)
    for a in ("son.npz", "ders_0003.npz"): (kok / a).write_bytes(h)
    d = kok / "Ders4F" / "yapay4f"; d.mkdir(parents=True); (kok / "Ders4E").mkdir(); (kok / "Ders4E" / "x.json").write_text("{}"); (d / "Dibekgoz_006B_Ders4F_T4.py").write_bytes(F4_YOL.read_bytes()); (d / "TAMAM.json").write_bytes(zarfla(dict(deney="yapay4f", dosyalar={}))); o = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    return dict(GERCEK_KAYNAK, npz=hashlib.sha256(h).hexdigest(), agirlik=k, guncelleme=2, gecis=64, adam=16), dict(GERCEK_4F, deney="yapay4f", tamam=o(d / "TAMAM.json"), kod=o(d / "Dibekgoz_006B_Ders4F_T4.py"))


def zamansiz(x):
    """Süre, bellek ve oturum gibi ölçüm dışı alanlar çıkarılmış sonuç."""
    if isinstance(x, dict): return {k: zamansiz(v) for k, v in x.items() if k not in ("guncelleme_sn", "on_kontrol", "toplam_sn", "vram", "acilan", "bu_surecte", "parti")}
    return [zamansiz(v) for v in x] if isinstance(x, list) else x


class Akis(unittest.TestCase):
    """Bütün deney, küçük bütçe. Motor üretim motorudur, oyun hızlı eşdeğerdir; ön kontrol, eğitim, silme, ölçüm, kayıt, karar ve rapor kodu gerçektir."""
    @classmethod
    def setUpClass(cls):
        cls.gec = tempfile.TemporaryDirectory(); cls.kok = Path(cls.gec.name) / "006B"; cls.kok.mkdir(); cls.bek, cls.f4 = yapay_006b(cls.kok); cls.once = cls.izle(cls.kok); cls.on = None
        cls.C, cls.cikti = cls.yurut(cls.kok); cls.klasor = next((cls.kok / "Ders4H").iterdir())

    @classmethod
    def tearDownClass(cls): cls.gec.cleanup()
    @staticmethod
    def izle(kok): return {str(p.relative_to(kok)): (p.stat().st_mtime_ns, p.read_bytes()) for p in Path(kok).rglob("*") if p.is_file() and "Ders4H" not in p.parts}

    @classmethod
    def yurut(cls, kok, kanca=None, hizli=False, plan=None, **k):
        """hizli: ön kontrolün bir kez üretilmiş sonucu kullanılır (kesinti sınamaları); ilk koşuda ön kontrol gerçektir."""
        asil = D.on_kontrol
        def on(*a): y = asil(*a) if cls.on is None or not hizli else cls.on; cls.on = cls.on or y; return y
        with mock.patch.object(D, "on_kontrol", on): return sessiz(D.deney_yurut, kok, A, dict(PLAN, **(plan or {})), cls.bek, cls.f4, gpu_sart=False, motor=k.pop("motor", M), surec=k.pop("surec", yerinde(M)), kanca=kanca, **k)

    def yeni(self):
        t = Path(tempfile.mkdtemp(dir=self.gec.name)) / "006B"; shutil.copytree(self.kok, t, ignore=shutil.ignore_patterns("Ders4H")); return t

    def test_kesintisiz_kosu(self):
        C, d = self.C, self.klasor; ad = {p.name for p in d.iterdir()}; self.assertTrue({"Ders4H.json", "Ders4H.md", "ortam.json", "akis_olculeri.csv", "karar_tablosu.csv", "TAMAM.json", "yapilandirma.json", "on_kontrol.json", "ilerleme.json", "Dibekgoz_006B_Ders4H_T4.py", "ag_K_1.npz", "acilis_ogrenen.json"} <= ad); self.assertFalse([a for a in ad if "gecici" in a or a.startswith(("bozuk", "DURDU"))])
        self.assertEqual(len([a for a in ad if a.startswith("olcum_")]), 5 * 2 * 4 * 2); self.assertEqual((d / "Dibekgoz_006B_Ders4H_T4.py").read_bytes(), KOD.read_bytes()); self.assertEqual(self.izle(self.kok), self.once); self.assertEqual(sorted(p.name for p in self.kok.iterdir()), ["Ders4E", "Ders4F", "Ders4H", "ders_0003.npz", "son.npz"])
        self.assertEqual(C["sayac"]["yeni_gecis"], 4 * 4 * 4 * A["N"] * A["T"]); self.assertEqual(C["sayac"]["yeniden_sunum"], 4 * 4 * 4 * 8); self.assertEqual(C["ham"]["B"]["K"]["toparlanma"]["n"], 64); self.assertIn("✔ TAMAMLANDI", self.cikti); self.assertIn("Tahmini kalan süre", self.cikti); self.assertIn("Ön kontrol GEÇTİ", self.cikti)
        t = json.loads((d / "TAMAM.json").read_text())["veri"]; self.assertEqual({a: hashlib.sha256((d / a).read_bytes()).hexdigest() for a in t["dosyalar"]}, t["dosyalar"]); self.assertEqual(set(t["kaynak_dosyalari"]), {"son.npz", "ders_0003.npz", "Ders4E/x.json", "Ders4F/yapay4f/TAMAM.json", "Ders4F/yapay4f/Dibekgoz_006B_Ders4F_T4.py"})
        m = (d / "Ders4H.md").read_text("utf-8")
        for s in ("Birincil kıyas", "B: K−F toparlanma", "A: K−S ödül", "su 1–8 adım önce", "64 yuva bütün kollarda", "su hiç görülmedi", "Ana öğrenci değişmedi", "Kosinüs", "128 sayılır"): self.assertIn(s, m)
        for q in m.split("\n"): self.assertFalse(re.search(r"\bnan\b|None|\binf\b", q), q[:200])
        t = [q for q in m.split("\n") if q.startswith("|")]
        for a, b in zip(t, t[1:]):
            if set(b) <= set("|-"): self.assertEqual(a.count("|"), b.count("|"))
        o = C["on_kontrol"]; self.assertEqual(o["resmi"]["eski"]["birebir_ayni_dunya"], 8); self.assertGreaterEqual(o["resmi"]["eski"]["karsilastirilan_alan"], 46); self.assertEqual(o["olc_h"]["ayni_dunya"], 8); self.assertEqual(C["silme"][0]["bellekte_kalan_dizi"], 0); self.assertEqual(C["egitim"]["P"]["gr_eski"][0] > 0, True)
        self.assertLess(abs(C["egitim"]["K"]["karar_kl"][0][1]), 1e-6); self.assertGreater(C["egitim"]["K"]["karar_kl"][-1][1], 0); self.assertEqual(C["egitim"]["T"]["karar_kl"][0][1], C["egitim"]["K"]["karar_kl"][0][1])

    def test_eski_anilar_diske_dusmez(self):
        """96'lık kayıtların gözlemi, logiti veya kendi hedefi hiçbir dosyada yok (düz veya sıkıştırılmış)."""
        E, oz, H, z, es = ortak(); iz = [E["obs"].tobytes()[:0]]; aranan = {hashlib.sha256(np.asarray(v, np.float32).tobytes()).hexdigest() for k in ("logit",) for v in E[k]}
        for p in self.klasor.rglob("*"):
            if p.suffix == ".npz":
                with np.load(p) as f:
                    for k in f.files:
                        if k == "meta": self.assertFalse(re.search(r'"(logit|obs|gecici|q|lq)": *[\[{]', str(f[k]))); continue
                        self.assertNotEqual(f[k].shape[:1], (PLAN["ESKI"],) if f[k].ndim > 1 and f[k].shape[1:] in ((17,), (1345,), (21,)) else (-1,), k); v = f[k].reshape(-1, f[k].shape[-1]) if f[k].ndim else f[k].reshape(1, 1)
                        if v.shape[-1] == 17: self.assertFalse({hashlib.sha256(np.asarray(q, np.float32).tobytes()).hexdigest() for q in v} & aranan)
            elif p.suffix == ".json" and p.name.startswith(("eski_", "silme_", "egitim_")): self.assertFalse(re.search(r'"(logit|obs|gecici|secim|a|q)": *[\[{]', p.read_text())); self.assertLess(p.stat().st_size, 40000)

    def test_ikinci_run_yalniz_rapor(self):
        once = {p.name: p.read_bytes() for p in self.klasor.iterdir()}
        with mock.patch.object(D, "motor_kur", side_effect=AssertionError("motor kuruldu")): C, s = sessiz(D.deney_yurut, self.kok, A, PLAN, self.bek, self.f4, gpu_sart=True)
        self.assertIn("daha önce tamamlanmış", s); self.assertEqual({p.name: p.read_bytes() for p in self.klasor.iterdir()}, once); self.assertEqual(json.loads(json.dumps(C)), json.loads(json.dumps(self.C)))
        t = self.klasor.parent.parent.parent / "b" / "006B"; shutil.copytree(self.kok, t); d = next((t / "Ders4H").iterdir()); (d / "Ders4H.md").unlink(); (d / "karar_tablosu.csv").write_text("x"); sessiz(D.deney_yurut, t, A, PLAN, self.bek, self.f4); self.assertEqual((d / "Ders4H.md").read_bytes(), once["Ders4H.md"]); self.assertEqual((d / "karar_tablosu.csv").read_bytes(), once["karar_tablosu.csv"])
        (d / "olcum_K_1_A_0.json").write_bytes(once["olcum_K_2_A_0.json"]); self.assertRaises(D.BozukKayit, sessiz, D.deney_yurut, t, A, PLAN, self.bek, self.f4)

    def test_kesinti_her_noktada_ayni_sonuc(self):
        """Eğitim ortası, silme, F ve öğrenen değerlendirmesi, son rapor ve TAMAM öncesi: aynı klasörde art arda altı kesinti; sonuç kesintisiz koşuyla birebir aynı."""
        t = self.yeni(); d = lambda: next((t / "Ders4H").iterdir()); yapilan = []
        for nokta in ("olcum/olcum_F_2_B_1", "guncelleme/2/K/2", "egitildi/egitim_S_2", "silme/3", "olcum/olcum_T_3_A_1", "rapor", "rapor/Ders4H.json", "tamam"):
            def kes(ad, nokta=nokta):
                if ad.startswith(("guncelleme", "olcum/")): yapilan.append(ad)
                if ad == nokta: raise Kesinti(ad)
            with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
            self.assertFalse((d() / "TAMAM.json").exists()); self.assertFalse((d() / "DURDU.json").exists())
        C, s = self.yurut(t, yapilan.append and (lambda ad: yapilan.append(ad) if ad.startswith(("guncelleme", "olcum/")) else None), hizli=True); self.assertEqual(zamansiz(json.loads(json.dumps(C))), zamansiz(json.loads(json.dumps(self.C))))
        g = [a for a in yapilan if a.startswith("guncelleme")]; self.assertEqual(len(g), len(set(g))); self.assertEqual(len(g), 4 * 4 * 2); o = [a for a in yapilan if a.startswith("olcum/")]; self.assertEqual(len(o) - len(set(o)), 2)          # yalnız kesinti anındaki iki parti yinelendi
        self.assertEqual(self.izle(t).keys(), self.once.keys())

    def test_bozuk_devam_kaydi_ve_bozuk_is_dosyasi(self):
        t = self.yeni(); d = lambda: next((t / "Ders4H").iterdir())
        def kes(ad):
            if ad == "guncelleme/1/S/4": raise Kesinti()
        with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
        a, b = [d() / f"devam_S_1_{i}.npz" for i in (0, 1)]; self.assertTrue(a.is_file() and b.is_file()); h = bytearray(a.read_bytes()); h[len(h) // 2] ^= 255; a.write_bytes(bytes(h)); p = d() / "egitim_K_1.json"; p.write_bytes(p.read_bytes()[:-50]); q = d() / "olcum_F_1_A_0.json"; q.write_text("{")
        C, s = self.yurut(t, hizli=True); self.assertIn("devam_S_1_0.npz kullanılmadı", s); self.assertIn("egitim_K_1.json doğrulanamadı", s); self.assertIn("S · 2. güncellemeden sürüyor", s); self.assertEqual(zamansiz(json.loads(json.dumps(C)))["ham"], zamansiz(json.loads(json.dumps(self.C)))["ham"]); self.assertTrue([x for x in d().iterdir() if x.name.startswith("bozuk_")])

    def test_yeniden_uretilemeyen_eski_kayit_durdurur(self):
        t = self.yeni()
        def kes(ad):
            if ad == "guncelleme/1/K/2": raise Kesinti()
        with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
        with self.assertRaisesRegex(D.BozukKayit, "yeniden üretilemedi"): self.yurut(t, hizli=True, oyna=lambda p, B, a, b, c, no: M.eski_oyna(p, B, b, a, c, no))
        z = json.loads((next((t / "Ders4H").iterdir()) / "DURDU.json").read_text())["veri"]; self.assertIn("yeniden üretilemedi", z["neden"]); self.assertEqual(z["son_guvenilir_is"], "egitim_P_1")

    def test_teknik_hata_DURDU_yazar_ve_surdurulur(self):
        t = self.yeni()
        def boz(ad):
            if ad == "egitildi/egitim_K_2": raise ValueError("yapay hata")
        with self.assertRaises(ValueError): self.yurut(t, boz, hizli=True)
        d = next((t / "Ders4H").iterdir()); z = json.loads((d / "DURDU.json").read_text())["veri"]; self.assertEqual((z["neden"], z["son_guvenilir_is"]), ("ValueError: yapay hata", "egitim_K_2")); C, _ = self.yurut(t, hizli=True); self.assertEqual(C["karar"], self.C["karar"]); self.assertTrue(json.loads((d / "DURDU.json").read_text())["veri"]["sonradan_tamamlandi"])

    def test_bellekte_kalan_eski_kayit_yakalanir(self):
        t, tut = self.yeni(), []; asil = D.hedefler
        def sizdir(E, r, p): tut.append(E["obs"]); return asil(E, r, p)
        with mock.patch.object(D, "hedefler", sizdir), self.assertRaisesRegex(D.DersHatasi, "bellekte kaldı"): self.yurut(t, hizli=True)

    def test_kaynak_korumasi(self):
        t = self.yeni(); p = t / "ders_0003.npz"; h = p.read_bytes(); p.write_bytes(h + b"0"); self.assertRaisesRegex(D.BozukKayit, "SHA-256", self.yurut, t); p.unlink(); self.assertRaisesRegex(D.BozukKayit, "bulunamadı", self.yurut, t); p.write_bytes(h); q = t / "Ders4F/yapay4f/TAMAM.json"; e = q.read_bytes(); q.write_bytes(e + b" "); self.assertRaises(D.BozukKayit, self.yurut, t); q.write_bytes(e); self.assertFalse((t / "Ders4H").exists())
        def degistir(ad):
            if ad == "silme/1": (t / "Ders4E/x.json").write_text("[]")
        self.assertRaises(D.Cakisma, self.yurut, t, degistir, True)
        with mock.patch.dict(self.bek, adam=17): self.assertRaisesRegex(D.BozukKayit, "adam", self.yurut, self.yeni())

    def test_gpu_yoksa_acik_hata(self):
        if GPU: self.skipTest("GPU var")
        t = self.yeni(); self.assertRaisesRegex(D.DersHatasi, "T4 GPU seç", sessiz, D.deney_yurut, t, A, PLAN, self.bek, self.f4); self.assertFalse((t / "Ders4H").exists())

    def test_eksik_fazla_karisik_kayit_hukmu_durdurur(self):
        t = self.klasor.parent.parent.parent / "c" / "006B"; shutil.copytree(self.kok, t); d = next((t / "Ders4H").iterdir()); k = D.Klasor(t, d.name); yapi = k.json_oku("yapilandirma.json"); self.assertEqual(D.rapor_uret(k, yapi, 1)[0]["karar"], self.C["karar"]); f = lambda: D.kayitlari_topla(k, yapi, 1); oku = lambda a: json.loads((d / a).read_text())["veri"]; P = {p.name: p.read_bytes() for p in d.iterdir()}
        def sina(ad, g):
            z = oku(ad); g(z); (d / ad).write_bytes(zarfla(z)); self.assertRaises(D.BozukKayit, f); (d / ad).write_bytes(P[ad])
        a = "olcum_K_1_A_1.json"; (d / a).unlink(); self.assertRaisesRegex(D.BozukKayit, "Eksik", f); (d / a).write_bytes(P[a]); (d / "olcum_K_1_A_7.json").write_bytes(P[a]); self.assertRaisesRegex(D.BozukKayit, "fazla", f); (d / "olcum_K_1_A_7.json").unlink()
        sina(a, lambda z: z.update(is_="olcum_K_2_A_1")); sina(a, lambda z: z["veri"].update(panel=oku("olcum_K_2_A_1.json")["veri"]["panel"])); sina(a, lambda z: z["veri"].update(panel=oku("olcum_K_1_A_0.json")["veri"]["panel"])); sina(a, lambda z: z["veri"].update(agirlik=oku("olcum_P_1_A_1.json")["veri"]["agirlik"])); sina(a, lambda z: z.update(deneme=2)); sina(a, lambda z: z.update(ortam=dict(z["ortam"], jax="0")))
        sina("egitim_T_3.json", lambda z: z["veri"].update(adam=1)); sina("egitim_T_3.json", lambda z: z["veri"].update(deste="x")); sina("egitim_T_3.json", lambda z: z["veri"]["baslangic"].update(dunya="x")); sina("eski_2.json", lambda z: z["veri"].update(ayrik_ozet=oku("eski_1.json")["veri"]["ayrik_ozet"])); sina("silme_1.json", lambda z: z["veri"].update(bellekte_kalan_dizi=1)); f()

    def test_farkli_ortamda_deneme_karismaz(self):
        t = self.yeni()
        def kes(ad):
            if ad == "silme/1": raise Kesinti()
        with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
        asil = D.surumler
        with mock.patch.object(D, "surumler", lambda m=None: dict(asil(m), jax="9.9")): C, s = self.yurut(t, hizli=True)
        self.assertIn("Ortamlar karıştırılmadı", s); self.assertEqual(C["deneme"], 2); d = next((t / "Ders4H").iterdir()); self.assertTrue((d / "ag_K_1.npz").is_file() and (d / "ag_K_1.deneme2.npz").is_file()); self.assertEqual(C["karar"], self.C["karar"])

    def test_yalniz_prova_ve_resmi_tekrar_hatasi(self):
        t = self.yeni(); C, s = self.yurut(t, yalniz_prova=True); self.assertIsNone(C); self.assertFalse((t / "Ders4H").exists()); k = SimpleNamespace(resmi=json.loads(json.dumps(dict(eski=D.parti_olc(M, K["par"], K["bellek"], D.TUM_ACIK, 900601, None)[0], yeni=D.parti_olc(M, K["par"], K["bellek"], D.TUM_ACIK, 903003, None)[0])))); D.resmi_tekrar(M, K, k); k.resmi["yeni"]["odul"] = [v + 1.01 for v in k.resmi["yeni"]["odul"]]; self.assertRaisesRegex(D.DersHatasi, "yeniden üretilemedi", D.resmi_tekrar, M, K, k)



if __name__ == "__main__":
    unittest.main(verbosity=2)
