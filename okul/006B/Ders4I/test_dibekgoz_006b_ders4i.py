"""Dibekgoz 006B · Ders 4I CPU testleri.
Çalıştırma:  python test_dibekgoz_006b_ders4i.py ogrenci.npz Dibekgoz_006B_Ders4H_T4.py [ders_0003.npz] [4H ham klasörü] [test adı …]
  ogrenci.npz: depodaki okul/ogrenci.npz. İkinci dosya 4H'nin T4'te çalışan kodudur; korunan işlevler onunla metin olarak karşılaştırılır.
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


KOD = KOK / "Dibekgoz_006B_Ders4I_T4.py"
D = modul("d4i", KOD)
_a = [x for x in sys.argv[1:] if x.endswith((".npz", ".py", "/"))]
for x in _a: sys.argv.remove(x)
TOHUM, H4_YOL = Path(_a[0]).read_bytes(), Path(_a[1])
GERCEK, HAM4H = Path(_a[2]) if len(_a) > 2 else None, Path(_a[3]) if len(_a) > 3 else None
D.kurulum()
TA = D.tohum_oku(TOHUM)[0]
GERCEK_AYAR, GERCEK_KAYNAK, GERCEK_4H, PENCERE_ASIL = dict(D.AYAR), dict(D.KAYNAK), dict(D.DERS4H), (D.PENCERE, D.HAVUZ)
A = dict(D.AYAR, N=8, T=16, UFUK=2, YUVA=8, YAZ=2, OLC_N=8, OLC_T=60)
PLAN = dict(D.plan_kur("pilot"), GUNCELLEME=4, KAYIT=2, NOKTALAR=[2, 4], ESKI=16, ESKI_EN_COK=32, SONDA=16, BOOT=400, KOPYA_AKIS=2, DAL_AKIS=1)
D.PENCERE, D.HAVUZ, D.DAL_T, D.DAL_IZ, D.ESKI_PANEL = 32, 48, 50, 12, {904001: 1}
import jax, jax.numpy as jnp
GPU, TAKLIT = jax.default_backend() == "gpu", jax.default_backend() == "taklit"
TOL = 1e-4 if GPU else 1e-5


class HizliEnv:
    """YALNIZ test hızı için: mobsuz kum–su–kaya haritası. Beden, açlık, susuzluk ve uyku kuralları gerçek Craftax işlevinden gelir; hareket, içme ve gözlem gerçek oyunla adım adım karşılaştırılır.
    Bütün işlevler gerçek JAX'te de izlenebilen değer döndürür; hiçbir yerde None dönen sahte işlev yoktur."""
    def __init__(self, asil, su_payi=.15, hasar=.01, stok=None):
        from craftax.craftax_classic import game_logic as gl, constants as c
        self.a, self.gl, self.c, self.su, self.hasar, self.stok = asil, gl, c, su_payi, hasar, stok or {}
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
        s = s.replace(**{k: jnp.asarray(v, getattr(s, k).dtype) for k, v in self.stok.items()})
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


def ogrenci(M, tohum=4, keskin=10., su=1.5):
    """Yapay öğrenci: rastgele ağ, dolu 64 yuva yerine 8 yuva, sıfır olmayan Adam sayacı."""
    S, g, Y = M.ilk(), np.random.default_rng(tohum), M.A["YUVA"]
    b = np.zeros(17, np.float32); b[5] = su
    return dict(S, bellek=dict(obs=jnp.asarray(g.random((Y, 1345), np.float32)), sonuc=jnp.asarray(g.random((Y, 4), np.float32)), eylem=jnp.asarray(g.integers(17, size=Y).astype(np.int32)), oncelik=jnp.ones(Y, jnp.float32), sayi=jnp.ones(Y, jnp.int32), dolu=jnp.ones(Y, bool)),
                par=dict(S["par"], eylem_w=S["par"]["eylem_w"] * keskin, eylem_b=jnp.asarray(b)), adam=dict(S["adam"], t=jnp.asarray(16, jnp.int32)))


M = hizli_motor()
M_AZ = hizli_motor(stok=dict(player_drink=4, player_food=4))          # yalnız tabakalı seçim için: normal bölüm az suyla başlar, kısa bütçede kriz görülür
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


D4 = modul("d4h", H4_YOL)
D4.PENCERE = 32


def degistir(S, **k):
    """Dünya durumunda alan → {dünya: değer} değişikliği; gözlem yeniden üretilir."""
    d, y = S["dunya"], {}
    for ad, v in k.items():
        x = np.array(getattr(d, ad))
        for i, q in v.items(): x[i] = q
        y[ad] = jnp.asarray(x)
    d = d.replace(**y)
    return dict(S, dunya=d, obs=jax.vmap(M.env.get_obs)(d).astype(S["obs"].dtype))


def sabit_eylem(a, su=60.):
    """Her durumda aynı eylemi yapan öğrenci ağırlığı."""
    b = np.zeros(17, np.float32); b[a] = su
    return dict(K["par"], eylem_w=K["par"]["eylem_w"] * 0, eylem_b=jnp.asarray(b))


class Motor(unittest.TestCase):
    """Oyun, PPO, ek sinyal, ölçüm ve dallanma. Üretim motoru; hızlı oyun yalnız harita ve yaratık yükünü azaltır."""
    def test_hizli_oyun_gercek_craftax_ile_ayni(self):
        from craftax.craftax_env import make_craftax_env_from_name
        g = make_craftax_env_from_name("Craftax-Classic-Symbolic-v1", auto_reset=False); h, P, r = HizliEnv(g, hasar=0.), g.default_params, np.random.default_rng(3); bos = lambda m: m.replace(mask=jnp.zeros_like(m.mask), position=jnp.zeros_like(m.position)); mob = ("zombies", "cows", "skeletons", "arrows")
        for t in range(3):
            o, s = h.reset(jax.random.PRNGKey(t), P); s = M.guclu(s.replace(player_drink=jnp.asarray([9, 3, 8][t], s.player_drink.dtype), player_energy=jnp.asarray([9, 3, 8][t], s.player_energy.dtype), player_food=jnp.asarray([9, 0, 3][t], s.player_food.dtype), map=s.map.at[33, 32].set(M.su_blok))); gs = s
            for i in range(14):
                a = jnp.asarray(int([4, 5, 5][i] if i < 3 else r.choice([1, 2, 3, 4, 5, 5, 6 if t else 0])), jnp.int32); k = jax.random.PRNGKey(100 * t + i); o1, s, r1, b1, _ = h.step(k, s, a, P); o2, gs, r2, b2, _ = g.step(k, gs.replace(**{q: bos(getattr(gs, q)) for q in mob}), a, P); s, gs = M.guclu(s), M.guclu(gs); temiz = gs.replace(**{q: getattr(s, q) for q in mob}); x, y = np_(s), np_(temiz)
                self.assertEqual([q for q in x if q != "state_rng" and not np.array_equal(x[q], y[q])], [], (t, i)); np.testing.assert_array_equal(np.asarray(h.get_obs(s)), np.asarray(g.get_obs(temiz))); self.assertAlmostEqual(float(r1), float(r2), 5); self.assertEqual(bool(b1), bool(b2))

    def test_icme_fizigi_gercek_craftax(self):
        """Kurulu oyunda: ilk içme +1, sonraki 0; su 9'da başarım sayılır, su artmaz; susama sayacı sıfırlanır (aynı adımda +1)."""
        m = D.motor_kur(dict(A, N=2, OLC_N=2), TA); f = D.icme_fizigi(m, K); self.assertEqual([x["su_artisi"] for x in f], [1, 1, 0] * 2); np.testing.assert_allclose([x["odul"] for x in f], [1, 1, 1, 0, 0, 0], atol=1e-5); self.assertTrue(all(x["basarim_sonra"] for x in f)); self.assertEqual([x["fiziki_kayit"] for x in f], [True, True, False] * 2); self.assertEqual({x["susama"] for x in f}, {1.0})

    def test_baslangic_suyu(self):
        m = D.motor_kur(dict(A, N=2, OLC_N=2), TA); k = D.anahtar(m, "egitim", 1); h = np_(dict(zip("od", m.dogur(k, 2))))
        for su in (9, 7, 5, 3):
            a = np_(dict(zip("od", m.dogur_i(k, 2, jnp.asarray(su, jnp.int32))))); f = [q for q in a if not np.array_equal(a[q], h[q])]; self.assertEqual(f, [] if su == 9 else ["d/player_drink", "o"] if f[0] != "o" else ["o", "d/player_drink"]); self.assertTrue(all(a[q].dtype == h[q].dtype for q in a)); self.assertEqual(D.ihtiyaclar(a["o"]).tolist(), [[9, 9, su, 9]] * 2)

    def olay(self, su, **ek):
        T, sn = A["T"], int(M.P.max_timesteps); S = D.akis_baslat(M, K, 0, su, "prova-B")
        S = degistir(S, player_health={0: 1, 1: 1}, player_food={0: 0, 1: 0}, player_recover={0: -15., 1: float(-16 + T)}, timestep={2: sn - 1, 3: sn - T}); h = np.array(S["dunya"].map); h[4:6, 32, 33] = M.su_blok; S = dict(S, dunya=S["dunya"].replace(map=jnp.asarray(h), player_direction=jnp.asarray(np.full(A["N"], 2, np.array(S["dunya"].player_direction).dtype))), par=sabit_eylem(5))
        S2, o, R = M.blok_i(S, D.bos_eski(M, PLAN), D.egitim_ayi(M, su, **ek)); return S2, o, {q: np.asarray(v) for q, v in R.items()}

    def test_sinir_adimlari_ve_ek_sinyal(self):
        """0/1: ilk/son adımda ölüm. 2/3: ilk/son adımda süre kesimi. 4, 5: hep içen dünya. Ek sinyal ölümde 0, kesimde ödenir; sıfırlanan gözlemden değil, bölümün gerçek son gözleminden okunur."""
        T = A["T"]
        for su in (3, 9):
            S2, o, R = self.olay(su, pay=.02, sabit=.005); _, _, H = self.olay(su); self.assertTrue(R["olum"][0, 0] and R["olum"][T - 1, 1] and R["bitti"][0, 2] and R["bitti"][T - 1, 3] and not R["olum"][0, 2] and not R["olum"][T - 1, 3])
            self.assertEqual((R["ek"][0, 0], R["ek"][T - 1, 1]), (0, 0)); w = min(9, su + 0) / 9                       # 2. dünya: açlık yok, su başlangıçtaki gibi
            np.testing.assert_allclose(R["ek"][0, 2], .02 * w + .005, atol=1e-6); np.testing.assert_allclose(R["iyilik"][T - 1, 3], w if su == 9 else R["obs"][T - 1, 3, 1335:1339].min() * 10 / 9, atol=.12); self.assertGreater(R["ek"][T - 1, 3], 0)
            self.assertEqual(D.ihtiyaclar(R["obs"][1, [0, 2]]).tolist(), [[9, 9, su, 9]] * 2); self.assertEqual(D.ihtiyaclar(S2["obs"])[[1, 3]].tolist(), [[9, 9, su, 9]] * 2); self.assertFalse(np.asarray(S2["gecici"])[[1, 3]].any() or R["gecici"][1, [0, 2]].any())
            np.testing.assert_array_equal(R["odul"], H["odul"]); np.testing.assert_array_equal(R["a"], H["a"]); self.assertFalse(H["ek"].any()); np.testing.assert_allclose(D.gae_bagimsiz(dict(R, odul=R["odul"] + R["ek"]), R["v_uc"], .99, .95), R["av"], atol=1e-4); np.testing.assert_allclose(R["av"][T - 1, 1], R["odul"][T - 1, 1] - R["v"][T - 1, 1], atol=1e-5)
            np.testing.assert_allclose(R["av"][T - 1, 3], R["odul"][T - 1, 3] + R["ek"][T - 1, 3] + .99 * R["v_son"][T - 1, 3] - R["v"][T - 1, 3], atol=1e-5); np.testing.assert_allclose(float(o["kes"]["ek"]), R["ek"].sum(), rtol=1e-4); np.testing.assert_allclose(float(o["kes"]["odul"]), R["odul"].sum(), atol=1e-3)
            if su == 3: q = R["iyilik"][:6, 4]; np.testing.assert_allclose(q * 9, np.minimum(9, 4 + np.arange(6)), atol=1e-5)      # her geçerli içişte pay artar, 9'da durur

    def test_potansiyel_ozdesligi(self):
        """Ham ihtiyaç farkı Φ(s′) − Φ(s), kaydırılmış değerle, (1 − γ)Φ(s′) payıyla aynı avantajı verir; iskonto uyumlu fark ise PPO'yu hiç değiştirmez."""
        for su in (3, 9):
            S2, _, R = self.olay(su); w0, wu = np.asarray(M.iyilik(jnp.asarray(R["obs"]))), np.asarray(M.iyilik(S2["obs"])); self.assertLess(D.potansiyel_ozdesligi(R, w0, wu, 2., .99, .95), 1e-4)
            f0, f1 = 2 * w0, 2 * R["iyilik"]; ham = dict(R, odul=R["odul"] + .99 * f1 - f0, v=R["v"] - f0, v_son=R["v_son"] - f1 * (R["bitti"] & ~R["olum"])); np.testing.assert_allclose(D.gae_bagimsiz(ham, R["v_uc"] - 2 * wu, .99, .95), D.gae_bagimsiz(R, R["v_uc"], .99, .95), atol=1e-4)
            self.assertGreater(D.potansiyel_ozdesligi(dict(R, iyilik=R["iyilik"] + R["olum"]), w0, wu, 2., .99, .95), 1e-2)     # terminal potansiyeli yanlışsa test kırılır

    def test_sahte_kazanc_yok(self):
        """Pay toplamları: suyu düşürüp yükseltme, tavanda içme, bekleme ve ölme döngülerinden kâr yok."""
        g, c = .99, 2.; pay = lambda w, son_olum=False: sum(g ** t * (1 - g) * c * (0 if son_olum and t == len(w) - 1 else x / 9) for t, x in enumerate(w)); tavan = pay([9] * 2000); self.assertLessEqual(tavan, c + 1e-9)
        self.assertLess(pay([9, 8, 7, 8, 9] * 50), pay([9] * 250)); self.assertLess(pay([3, 4, 3, 4] * 50), pay([4] * 200)); self.assertLess(pay([5] * 50, True), pay([5] * 51)); self.assertLess(pay([3] * 30, True), pay([3] * 200)); self.assertEqual(pay([9] * 10), pay([min(9, 9 + 1)] * 10))
        o = np.zeros((4, 1345), np.float32); o[:, 1335:1339] = np.array([[9, 9, 3, 9], [9, 9, 9, 2], [0, 9, 9, 9], [9, 9, 9, 9]]) / 10; np.testing.assert_allclose(np.asarray(M.iyilik(jnp.asarray(o))) * 9, [3, 2, 0, 9], atol=1e-5)     # yalnız suyu doldurmak, en kötü başka ihtiyaçsa kazandırmaz

    def test_sifir_ekler_ozgun_ppo_ile_ayni(self):
        y = D.ozgun_cekirdek_denetimi(M, K); self.assertLessEqual(y[-1]["en_buyuk_fark"], TOL); self.assertEqual(y[-1]["ayrilan_dunya"], 0)
        if TAKLIT: self.assertEqual(y[-1]["en_buyuk_fark"], 0.)
        with mock.patch.object(M, "blok_i", lambda S, X, ay, f=M.blok_i: f(S, X, dict(ay, sabit=jnp.asarray(.5, jnp.float32)))): self.assertRaises(D.DersHatasi, D.ozgun_cekirdek_denetimi, M, K)

    def test_4H_ile_ayni_guncelleme_ve_olcum(self):
        """Aynı ayarla 4H'nin gerçek motoru: K güncellemesi ve B ölçümü birebir."""
        m4 = None
        from craftax import craftax_env as ce; asil = ce.make_craftax_env_from_name
        with mock.patch.object(ce, "make_craftax_env_from_name", lambda *a, **q: HizliEnv(asil(*a, **q))): m4 = D4.motor_kur(A, TA)
        E, oz = D.eski_topla(M, K, 1, PLAN); lq = D.logsoftmax(E["logit"]); X = D.cihaza(M, E, lq); s, ma = D.sunum_dizisi(np.arange(8)[None], 8); S = D.akis_baslat(M, K, 1, 3)
        a = M.blok_i(S, X, D.egitim_ayi(M, 3, kat=.05, sira=s[0], maske=ma[0]))[0]; b = m4.blok_h(S, dict(X), dict(b=jnp.asarray(True), yaz=jnp.asarray(False), kat=jnp.asarray(.05, jnp.float32), sira=jnp.asarray(np.arange(8, dtype=np.int32))))[0]
        x, f = D.agac_farki(D.numpyye(M, a), D.numpyye(M, b)); self.assertTrue(x); self.assertLessEqual(f, TOL)
        for o in "AB":
            k = jax.random.fold_in(D.anahtar(M, f"panel-{o}", 1), 0); e, _ = m4.olc_h(K["par"], K["bellek"], jnp.array(D.TUM_ACIK, jnp.float32), k, jnp.asarray(o == "B")); y, _ = M.olc_i(K["par"], K["bellek"], jnp.array(D.TUM_ACIK, jnp.float32), k, jnp.asarray(D.ORTAM_SU[o], jnp.int32)); self.assertEqual([q for q in e if not np.array_equal(np.asarray(e[q]), np.asarray(y[q]))], []); self.assertEqual(set(y) - set(e), {"getiri", "iyilik", *D.OLCUM_YENI})

    def test_olcum_oyunu_degistirmez_ve_yeni_sayaclar(self):
        y, _ = D.parti_olc(M, K["par"], K["bellek"], D.TUM_ACIK, 900601, None); h = D.parti_i(M, K["par"], K["bellek"], dict(resmi=900601, ortam="A")); self.assertEqual({k: h[k] for k in y}, y)
        # Bağımsız tek tek oynatma: indirimli getiri, w ve içme fırsatları
        x = dict(amac="panel-B", akis=1, parti=0, ortam="B"); h = D.parti_i(M, K["par"], K["bellek"], x); D.panel_denetle(h, 8, "b", "B", 0); kd, ka = jax.random.split(D.panel_anahtari(M, x)); o, d = M.dogur_i(kd, 8, jnp.asarray(3, jnp.int32)); gc_, canli = jnp.zeros((8, 21), jnp.float32), np.ones(8, bool); g, w, fz, kz, i128 = np.zeros(8), np.zeros(8), np.zeros(8), np.zeros(8), np.zeros(8)
        for t in range(A["OLC_T"]):
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t)); a = jax.random.categorical(k1, M.karar(K["par"], K["bellek"], o, gc_)["logit"]).astype(jnp.int32); o2, d2, e = M.oyna(k2, d, o, a, 8); yon = np.array([[0, 0], [0, -1], [0, 1], [-1, 0], [1, 0]])[np.asarray(d.player_direction)]; p = np.asarray(d.player_position) + yon; f = (np.asarray(d.map)[np.arange(8), p[:, 0], p[:, 1]] == M.su_blok) & ~np.asarray(d.is_sleeping) & canli & (np.asarray(d.player_drink) <= 5)
            g += .99 ** t * np.asarray(e["odul"]) * canli; w += np.asarray(D.ihtiyaclar(o2)).min(1) / 9 * canli * ~np.asarray(e["olum"]); fz += f; kz += f & (np.asarray(a) == 5); i128 += np.asarray(e["icme"]) * canli * (t < 32); gc_ = jnp.concatenate([jax.nn.one_hot(a, 17), e["fark"] / 10.], 1); canli &= ~np.asarray(e["bitti"]); o, d = o2, d2
        np.testing.assert_allclose(h["getiri"], g, atol=2e-4); np.testing.assert_allclose(h["iyilik"], w, atol=2e-3); self.assertEqual(h["firsat_az"], fz.astype(int).tolist()); self.assertEqual(h["kullan_az"], kz.astype(int).tolist()); self.assertEqual(h["icme_128"], i128.astype(int).tolist()); self.assertGreater(fz.sum(), 0)

    def test_toparlanma_sinirlari(self):
        """su 3→4 toparlanır; 3→3 (tavan değil, sayaç düşüşüyle aynı adım) ve iki artışla eşik altında kalan toparlanmaz."""
        class Sulu(HizliEnv):
            def reset(self, k, P): o, s = super().reset(k, P); s = s.replace(map=s.map.at[33, 32].set(M.su_blok), player_direction=jnp.asarray(4, s.player_direction.dtype), player_thirst=jnp.asarray(0., s.player_thirst.dtype)); return self.get_obs(s), s
        from craftax import craftax_env as ce; asil = ce.make_craftax_env_from_name
        with mock.patch.object(ce, "make_craftax_env_from_name", lambda *a, **q: Sulu(asil(*a, **q), hasar=0.)): m = D.motor_kur(dict(A, OLC_N=4, OLC_T=40), TA)
        o = lambda p, su: jax.device_get(m.olc_i(p, K["bellek"], jnp.array(D.TUM_ACIK, jnp.float32), D.anahtar(M, "panel-B", 1), jnp.asarray(su, jnp.int32)))[0]
        h = o(sabit_eylem(5), 3); self.assertEqual(np.asarray(h["top_ilk"]).tolist(), [1] * 4); h = o(sabit_eylem(5), 1); self.assertEqual(np.asarray(h["icme_oyun"]).tolist(), [1] * 4); self.assertEqual(np.asarray(h["top_ilk"]).tolist(), [3] * 4)          # iki artış (1→3) eşiği aşmaz; üçüncüsü aşar
        h = o(sabit_eylem(0), 3); self.assertEqual(np.asarray(h["top_ilk"]).tolist(), [-1] * 4); self.assertEqual(np.asarray(h["icme_oyun"]).tolist(), [-1] * 4); self.assertEqual(np.asarray(h["kullan_az"]).tolist(), [0] * 4); self.assertEqual(np.asarray(h["firsat_az"]).tolist(), [40] * 4)

    def test_eski_kayip_maske_ve_basliklar(self):
        E, _ = D.eski_topla(M, K, 1, PLAN); lq = D.logsoftmax(E["logit"][::-1]); X = D.cihaza(M, E, lq); f = lambda p, i, m: M.eski_kayip(p, K["bellek"], dict({q: X[q][jnp.asarray(np.array(i))] for q in X}, maske=jnp.asarray(np.array(m, np.float32)))); t = [float(f(K["par"], [i, 0], [1, 0])) for i in (3, 5)]
        self.assertAlmostEqual(float(f(K["par"], [3, 5], [1, 1])), sum(t) / 2, 4); self.assertEqual(float(f(K["par"], [3, 5], [0, 0])), 0.); lp = D.logsoftmax(np.asarray(M.karar(K["par"], K["bellek"], X["obs"], X["gecici"])["logit"])); self.assertAlmostEqual(t[0], float((np.exp(lq[3]) * (lq[3] - lp[3])).sum()), 3)
        g = jax.value_and_grad(lambda p: f(p, [3, 5], [1, 1]))(K["par"])[1]; self.assertFalse(any(np.asarray(g[k]).any() for k in ("deger_w", "deger_b", "risk_w", "risk_b"))); self.assertTrue(np.asarray(g["orta_w"]).any()); g = jax.value_and_grad(lambda p: f(p, [3, 5], [0, 0]))(K["par"])[1]; self.assertFalse(any(np.asarray(v).any() for v in g.values()))

    def test_ogrenme_carpani(self):
        S = D.akis_baslat(M, K, 1, 3); X = D.bos_eski(M, PLAN); p = {lr: D.numpyye(M, M.blok_i(S, X, D.egitim_ayi(M, lr=lr))[0]["par"]) for lr in (1., .25, 0.)}; u = lambda q: float(np.sqrt(sum(np.square(q[k] - np.asarray(K["par"][k])).sum() for k in q))); self.assertEqual(u(p[0.]), 0.); self.assertTrue(.1 < u(p[.25]) / u(p[1.]) < .45)

    def test_dallanma_kopyasi_ve_esli_anahtar(self):
        """Kopya, ilk içişin bittiği andaki tam durumdur; dallanma bağımsız döngüyle aynıdır; zorlama yalnız ilk adımları değiştirir; ölçüm kaynağı bozmaz."""
        k0, kd = D.anahtar(M, "dal-kaynak", 1), D.anahtar(M, "dal-devam", 1); kop, t = M.ilk_icis(K["par"], K["bellek"], k0, jnp.asarray(3, jnp.int32)); t = np.asarray(t); var = t > 0; self.assertTrue(var.any()); a_, b_ = jax.random.split(k0); o, d = M.dogur_i(a_, 8, jnp.asarray(3, jnp.int32)); g = jnp.zeros((8, 21), jnp.float32); w = int(np.flatnonzero(var)[0])
        def ilerle(o, d, g, k, i, zor=False):
            k1, k2 = jax.random.split(jax.random.fold_in(k, i)); a = jax.random.categorical(k1, M.karar(K["par"], K["bellek"], o, g)["logit"]).astype(jnp.int32); a = jnp.full(8, 5, jnp.int32) if zor else a; o2, d2, x = M.oyna(k2, d, o, a, 8); return o2, d2, jnp.concatenate([jax.nn.one_hot(a, 17), x["fark"] / 10.], 1), x, a
        for i in range(t[w]): o, d, g, x, a = ilerle(o, d, g, b_, i)
        al = lambda t_: {k: v[w] for k, v in np_(t_).items()}; q, z = al(dict(o=o, d=d, g=g)), al(dict(o=kop[1], d=kop[0], g=kop[2])); self.assertEqual([k for k in q if not np.array_equal(q[k], z[k])], []); self.assertTrue(np.asarray(d.achievements)[w, M.icme_no]); oz = D.agac_ozeti(kop)
        for zor in (0, 4):
            s, iz = M.dal(K["par"], K["bellek"], kop, jnp.asarray(var), kd, jnp.asarray(zor, jnp.int32)); o, d, g = kop[1], kop[0], kop[2]; yas, get, canli, ic = 0, 0., True, 0
            for i in range(D.DAL_T):
                o, d, g, x, a = ilerle(o, d, g, kd, i, i < zor)
                if i < D.DAL_IZ: self.assertEqual(int(np.asarray(iz["a"])[i, w]), int(np.asarray(a)[w]))
                yas += 1; get += .99 ** i * float(np.asarray(x["odul"])[w]); ic += int(np.asarray(x["icme"])[w])
                if np.asarray(x["bitti"])[w]: canli = False; break
            self.assertEqual((int(np.asarray(s["yasam"])[w]), int(np.asarray(s["icme"])[w]), bool(np.asarray(s["acik"])[w])), (yas, ic, canli)); self.assertAlmostEqual(float(np.asarray(s["getiri"])[w]), get, 3); self.assertTrue((np.asarray(s["yasam"])[~var] == 0).all())
        self.assertEqual(D.agac_ozeti(kop), oz)

    def test_eski_secimi_tabakali_ve_havuz(self):
        su, yas = np.array([9, 5, 3, 3, 3, 4, 5, 3, 3, 9]), np.ones(10, bool); f = np.zeros(10, bool); f[3] = True; b = np.full(10, 9); b[1] = 2; ad = np.ones(10, bool); ad[9] = False; y = D.tabaka_bul(su, b, np.full(10, 9), f, ad, yas); self.assertEqual(y.tolist(), [4, 3, 1, 0, 1, 2, 2, 1, 1, -1]); yas[9] = False; self.assertEqual(D.tabaka_bul(su, b, np.full(10, 9), f, ad, yas)[7:9].tolist(), [-2, -2])        # toparlanamayan düşük su kararı hedef olmaz
        O = {}
        for tur in ("ilk128", "havuz", "tabakali"):
            E, oz = D.eski_topla(M_AZ, K, 1, PLAN, tur); E2, oz2 = D.eski_topla(M_AZ, K, 1, PLAN, tur); self.assertTrue(D.eski_ayni_mi(oz, oz2)); self.assertEqual(len(set(E["secim"][:, 0])), 16); self.assertLess(E["secim"][:, 1].max(), 32 if tur == "ilk128" else 48); O[tur] = oz
        self.assertFalse(D.eski_ayni_mi(O["havuz"], O["tabakali"])); self.assertEqual(O["havuz"]["havuz"], O["tabakali"]["havuz"]); self.assertEqual(O["tabakali"]["tabaka"].get("az_su_basarisiz", 0), 0); self.assertGreater(O["tabakali"]["su_en_cok_3"], O["ilk128"]["su_en_cok_3"]); self.assertGreaterEqual(sum(v > 0 for v in O["tabakali"]["tabaka"].values()), 3); self.assertEqual(PENCERE_ASIL, (128, 512))
        def az(p, B, a, b, c, no, W): x, R = M.eski_oyna(p, B, a, b, c, no, W); return dict(x, aday=jnp.asarray(np.asarray(x["aday"]) & ~np.isin(np.asarray(no), kapali)[None])), R
        kapali = [2, 5]; self.assertEqual(D.eski_topla(M, K, 1, PLAN, "ilk128", az)[1]["yedek_dunya"], 2); kapali = list(range(20)); self.assertRaises(D.DersHatasi, D.eski_topla, M, K, 1, PLAN, "ilk128", az)

    def test_her_kol_bir_guncelleme(self):
        """Bütün ek kollar gerçekten farklı ve sonlu bir güncelleme yapar; hiçbiri boş değildir."""
        kim, ol = {}, hizli_motor(hasar=.15)                                 # sık ölüm: bölüm başı suyu gerçekten uygulanır
        for k, t in D.KOL_TANIM.items():
            X, s, m = D.bos_eski(M, PLAN), np.zeros((4, 8, 2), np.int32), np.zeros((4, 8, 2), np.float32)
            if t["eski"]:
                E, _ = D.eski_topla(M_AZ, K, 1, PLAN, t["eski"].replace("_yanlis", "")); lq = D.logsoftmax(E["logit"]); lq = lq[D.yanlis_es(16, 1)] if t["eski"].endswith("_yanlis") else lq; X = D.cihaza(M, E, lq); s, m = D.sunum_dizisi(D.sunum_destesi(16, 1, dict(PLAN, SUNUM=t["sunum"])), t["sunum"])
            su = D.su_plani(t, 1, PLAN); pay, sab = D.sinyal_paylari(t, A, PLAN, .4); S = D.akis_baslat(M, K, 1, su[0])
            for i in range(4): S, o, _ = ol.blok_i(S, X, D.egitim_ayi(M, su[i], pay, sab, t["kat"], t["lr"], s[i], m[i])); D.seri_satiri(jax.device_get(o))
            kim[k] = D.agirlik_id(D.numpyye(M, S["par"])); self.assertEqual(int(S["adam"]["t"]), 48)
        self.assertEqual(len(set(kim.values())), len(kim), kim)


class Plan(unittest.TestCase):
    def test_sunum_ve_su_plani(self):
        P = D.plan_kur("pilot")
        for n in (2, 8, 16):
            d = D.sunum_destesi(96, 1, dict(P, SUNUM=n)); s, m = D.sunum_dizisi(d, n); self.assertEqual(s.shape, (64, 8, 2)); self.assertEqual(m.sum(), 64 * n); self.assertTrue(all(sorted(s[i][m[i] > 0]) == sorted(d[i]) for i in range(64))); self.assertTrue(all(len(set(x)) == n for x in d.tolist()))
        self.assertRaises(D.DersHatasi, D.sunum_dizisi, np.zeros((1, 4), int), 4); a, b = [D.su_plani(D.KOL_TANIM[k], 1, P) for k in ("SK", "SM")]; self.assertEqual(sorted(a), sorted(b)); self.assertNotEqual(a.tolist(), b.tolist()); self.assertEqual(a.tolist(), [9] * 16 + [7] * 16 + [5] * 16 + [3] * 16); self.assertEqual(set(D.su_plani(D.KOL_TANIM["N"], 1, P)), {9})
        self.assertEqual(D.sinyal_paylari(D.KOL_TANIM["P"], GERCEK_AYAR, P, .4), (0., 0.)); np.testing.assert_allclose(D.sinyal_paylari(D.KOL_TANIM["H"], GERCEK_AYAR, P, .4), (.02, 0)); np.testing.assert_allclose(D.sinyal_paylari(D.KOL_TANIM["Y"], GERCEK_AYAR, P, .4), (0, .008)); self.assertEqual(GERCEK_AYAR["MINI"] * GERCEK_AYAR["GECIS"], 8)

    def test_4H_ilk_128_penceresi_susuzlugu_gormez(self):
        """Normal oyunda su 9'dan 3'e, uyanık ve içmeden, ancak 126. geçişte iner: 4H'nin 96 kararı su krizini neredeyse hiç içeremezdi."""
        S = D.akis_baslat(M, K, 0, 9, "prova-B"); o, d = S["obs"], S["dunya"]; su = [9]
        for t in range(128): o, d, _ = M.oyna(jax.random.PRNGKey(t), d.replace(player_health=jnp.full(8, 9, d.player_health.dtype)), o, jnp.zeros(8, jnp.int32), 8); su.append(int(np.asarray(d.player_drink)[0]))
        self.assertEqual(su.index(3), 126); self.assertEqual(sum(x <= 3 for x in su[:128]), 2)

    def test_kimlik_kip_ve_anahtarlar(self):
        f = lambda p=None, a=GERCEK_AYAR, k=GERCEK_KAYNAK, q=GERCEK_4H: D.kimlik_kur(a, p or D.plan_kur("pilot"), k, q)[0]; a = f(); self.assertEqual(a, f())
        for y in (f(D.plan_kur("dogrulama")), f(D.plan_kur("pilot", ("K",))), f(dict(D.plan_kur("pilot"), C=1.)), f(a=dict(GERCEK_AYAR, LR=1e-4)), f(k=dict(GERCEK_KAYNAK, npz="0")), f(q=dict(GERCEK_4H, tamam="0"))): self.assertNotEqual(a, y)
        with degis("KOD_OZETI", "x"): self.assertNotEqual(a, f())
        with degis("DUZEY", .95), mock.patch.dict(D.HIPOTEZLER, duzey=.95): self.assertNotEqual(a, f())
        for e in ("X",), ("H",), ("K", "K"): self.assertRaises(D.DersHatasi, D.plan_kur, "pilot", e)
        self.assertRaises(D.DersHatasi, D.plan_kur, "tam"); p, q = D.anahtar_plani(D.plan_kur("pilot")), D.anahtar_plani(D.plan_kur("dogrulama")); self.assertFalse(set(p) & set(q)); self.assertFalse({hashlib.sha256(f"4H-v1|{x}|akis={r}".encode()).digest()[:8].hex() for x in ("panel-A", "panel-B", "egitim") for r in range(1, 5)} & (set(p) | set(q)))
        self.assertEqual(D.plan_kur("dogrulama")["AKIS"], 8); self.assertEqual(D.plan_kur("pilot")["KOLLAR"], ["N", "P", "Y", "H"])


class Kayit(unittest.TestCase):
    def test_devam_kaydi_ve_agirlik_paketi(self):
        S = M.blok_i(D.akis_baslat(M, K, 1, 3), D.bos_eski(M, PLAN), D.egitim_ayi(M, pay=.02))[0]; b = dict(is_="1/H", deney="d", pay=[.02, 0.]); h = D.devam_paketi(M, S, dict(b, guncelleme=1, seri=[0], adam_bas=16)); T, _ = D.devam_ac(M, h, K, b); self.assertTrue(ayni(T, S))
        for y in (dict(b, is_="1/P"), dict(b, pay=[0., 0.]), dict(b, deney="e")): self.assertRaises(D.BozukKayit, D.devam_ac, M, h, K, y)
        q = bytearray(h); q[len(q) // 2] ^= 1; self.assertRaises(D.BozukKayit, D.devam_ac, M, bytes(q), K, b); self.assertRaises(D.BozukKayit, D.devam_ac, M, h[:-40], K, b); self.assertRaises(D.BozukKayit, D.devam_ac, M, D.devam_paketi(M, S, dict(b, guncelleme=2, seri=[0, 0], adam_bas=16)), K, b); self.assertRaises(D.BozukKayit, D.devam_paketi, M, dict(S, gecici=S["gecici"] * float("nan")), b)
        h = D4.ag_paketi(D4.numpyye(M, K["par"]), dict(kol="P", akis=1)); p, m = D.ag_ac(h, M.par0); self.assertTrue(ayni(p, K["par"]))          # 4H'nin paket biçimi okunur

    def test_yazma_kapisi_ve_kayit_sorusu(self):
        with tempfile.TemporaryDirectory() as t:
            k = D.Klasor(t, "abc"); self.assertRaises(D.DersHatasi, k.yaz, "a.json", b"1"); k.oturum_ac()
            for a in ("../x", "a/b", "/etc/x", ".."): self.assertRaises(D.DersHatasi, k.yaz, a, b"1")
            k.yaz("a.json", b"1"); self.assertEqual(sorted(str(p.relative_to(t)) for p in Path(t).rglob("*") if p.is_file()), ["Ders4I/abc/a.json", "Ders4I/abc/oturum.json"]); self.assertRaises(D.Cakisma, D.Klasor(t, "abc", makine="b").oturum_ac)
        f = lambda *c: sessiz(D.kayit_sor, lambda _, i=iter(c): next(i))[0]; self.assertEqual([f("E"), f("evet"), f("e "), f("H"), f(""), f("x", "h")], [True, True, True, False, False, False]); self.assertRaises(D.DersHatasi, f, "x", "y", "z")

    def test_korunan_islevler_4H_ile_bayt_bayt(self):
        a, b = KOD.read_text("utf-8"), H4_YOL.read_text("utf-8") + "\n"
        def al(s, ad, g):
            i = re.search(rf"(?m)^{g}(def|class) {ad}\b", s).start(); q = re.search(rf"(?m)^{g}(?=[^\s)\]}}#])", s[s.index("\n", i) + 1:]); return s[i:s.index("\n", i) + 1 + q.start()].split("\n    # ──")[0].split("\n# ══")[0].rstrip()
        for ad in ("guclu", "sec", "govde", "eski_oku", "birim", "ag_tam", "ag", "dogur", "oyna", "oyna_k", "kriz_adim", "gecici_yap", "ilk_durum", "sonuclar", "bellek_yaz", "kayip", "adam", "gae", "blok_iz", "ileri", "hasar_ayir", "olc"): self.assertEqual(al(a, ad, "    "), al(b, ad, "    "), ad)
        for ad in ("ac", "paketle", "duzle", "topla", "agirlik_id", "tohum_oku", "craftax_ayni", "kurulum", "parti_olc", "gae_bagimsiz", "cekilis_agirligi", "ag_ac", "Isler"): self.assertEqual(al(a, ad, ""), al(b, ad, ""), ad)
        x, y = al(a, "olc_i", "    ").split("\n"), al(b, "olc_h", "    ").split("\n"); self.assertEqual(len(x), len(y)); self.assertEqual(sum(p != q for p, q in zip(x, y)), 5); i, j = a.index("AYAR = dict("), b.index("AYAR = dict("); self.assertEqual(a[i:a.index("\nBASARIM_SAYISI", i)], b[j:b.index("\nBASARIM_SAYISI", j)])

    def test_dosyalar_ve_yasak_yollar(self):
        s = KOD.read_text("utf-8"); b = (KOK / "Baslat_Ders4I.py").read_text("utf-8"); self.assertIn(hashlib.sha256(KOD.read_bytes()).hexdigest(), b); self.assertIn(f"Ders4I_Teslim/{KOD.name}", b); self.assertEqual(D.KOD_DOSYASI, KOD.name); n = json.loads((KOK / "Baslat_Ders4I.ipynb").read_text("utf-8")); h = [c for c in n["cells"] if c["cell_type"] == "code"]; self.assertEqual(["".join(c["source"]) for c in h], [b]); self.assertEqual(h[0]["outputs"], [])
        for t in (s, b): self.assertFalse(re.search(r"(?i)qhm|qwen|requests|urllib|socket|api\.github|openai|anthropic|git push|DIBEKGOZ_TOKEN|1PUZ|drive\.google\.com|dibekgöz", t))
        self.assertEqual(hashlib.sha256(s.replace(D.KOD_OZETI, "@@KOD_OZETI@@", 1).encode()).hexdigest()[:16], D.KOD_OZETI)

    @unittest.skipUnless(GERCEK, "gerçek 3. ders kaydı verilmedi")
    def test_gercek_ogrenci(self):
        """Gerçek ders_0003.npz ve 64 dolu yuva: sıfır ekler özgün PPO ile aynı; payın PPO avantajına göre büyüklüğü."""
        h = GERCEK.read_bytes(); self.assertEqual(hashlib.sha256(h).hexdigest(), GERCEK_KAYNAK["npz"]); d, m, t = D.ac(h); self.assertEqual((t, m["ayar"], m["son_agirlik"]), (TOHUM, GERCEK_AYAR, GERCEK_KAYNAK["agirlik"])); m2 = hizli_motor(dict(YUVA=64)); al = lambda o: {k[len(o):]: jnp.asarray(v) for k, v in d.items() if k.startswith(o)}
        G = dict(m2.ilk(), par=al("par/"), bellek=al("bellek/"), adam=dict(m=al("adam/m/"), v=al("adam/v/"), t=jnp.asarray(d["adam/t"]))); self.assertLessEqual(D.ozgun_cekirdek_denetimi(m2, G)[-1]["en_buyuk_fark"], TOL); S, o, R = m2.blok_i(D.akis_baslat(m2, G, 1, 3), D.bos_eski(m2, PLAN), D.egitim_ayi(m2, pay=.02)); self.assertEqual(int(S["adam"]["t"]), 279960); self.assertTrue(ayni(S["bellek"], G["bellek"]))


class Teshis(unittest.TestCase):
    def test_dilim_ve_ayrisma(self):
        n = 6; h = dict(icme_oyun=[1, 32, 33, 128, 129, -1], top_ilk=[1, 40, -1, 128, 200, -1], uzunluk=[50, 60, 40, 200, 300, 90], olum=[1, 1, 1, 0, 1, 1], sure=[0, 0, 0, 1, 0, 0], bitmedi=[0] * 6, dusuk_su=[5] * 6, susuz=[0] * 6, icme=[3, 2, 1, 1, 4, 0], hasar_yaratik=[1] * 6, hasar_ihtiyac=[0] * 6, odul=[1.] * 6, olum_susuz=[0] * 6)
        with degis("PENCERE", 128): y = D.dilim_tablosu(h); f = dict(h, top_ilk=[1, 1, 1, -1, -1, -1], uzunluk=[60, 60, 60, 60, 60, 60]); a = D.ayristir(f, h)
        self.assertEqual([y[k]["n"] for k in D.DILIM_ADI], [2, 1, 0, 1, 1, 1]); self.assertEqual(y["1–32"]["sure_ort"], 4.); self.assertEqual(y["33–64"]["sure_ort"], None); self.assertEqual(y["33–64"]["hic"], 1); self.assertEqual(y["97–128"]["top8"], dict(pay=1, payda=1, oran=1.)); self.assertIsNone(y["65–96"]["yasam"]); self.assertNotIn("sure_ort", y["içmedi"]); self.assertEqual((y["97–128"]["olum"], y["97–128"]["sure"]), (0, 1)); self.assertEqual(y["128 sonrası"]["gec"], 1)
        self.assertEqual({k: v["n"] for k, v in a.items()}, dict(ikisi=2, yalniz_F=1, yalniz_kol=1, hicbiri=2)); self.assertAlmostEqual(sum(v["yasam_katki"] for v in a.values()), np.mean(np.array(h["uzunluk"]) - 60))

    def test_sinir_127_128_129_ve_paydalar(self):
        h = json.loads(json.dumps(Tablo.panel("B"))); h.update(top_ilk=[127, 128, 129, -1, 1, 5, -1, 130], icme_oyun=[127, 128, 129, 10, 1, 3, -1, 2], ilk_icme=[127, 128, 129, 10, 1, -1, -1, 2], uzunluk=[300, 128, 300, 128, 129, 60, 127, 300], olum=[0, 1, 0, 1, 1, 0, 1, 0])
        with degis("PENCERE", 128): o = D.olculer(h, "B")
        self.assertEqual(o["toparlanma"].tolist(), [1, 1, 0, 0, 1, 1, 0, 0]); self.assertEqual(o["icme128"].tolist(), [1, 1, 0, 1, 1, 1, 0, 1]); self.assertEqual(o["fiziki128"].tolist(), [1, 1, 0, 1, 1, 0, 0, 1]); self.assertEqual(o["erken_olum"].tolist(), [0, 1, 0, 1, 0, 0, 1, 0]); self.assertEqual(o["top8"].tolist(), [1, 1, 1, 0, 1, 1, 0, 0]); self.assertEqual({len(v) for v in o.values()}, {8}); self.assertNotIn("toparlanma", D.olculer(h, "A"))

    def test_dallanma_ozetinde_hic_icen_yoksa(self):
        q = {a: [1, 2] for a in ("yasam", "getiri", "odul", "icme", "gecerli_icme", "firsat", "yeni_kriz")}; g = lambda n: dict(icen=n, ilk_icis=[1, 3] if n else [-1, -1], dal={f"{k}/{z}": q for k in "FPK" for z in (0, 4)}); y = D.dal_ozeti([dict(kaynak=dict(F=g(2), P=g(0), K=g(0))), dict(kaynak=dict(F=g(0), P=g(0), K=g(2)))])
        self.assertEqual([len(y[k]["kollar"]) for k in "FPK"], [3, 0, 3]); json.dumps(y, allow_nan=False); self.assertEqual(y["F"]["kollar"]["P"]["yasam"], 1.5)

    def test_tani_kurali(self):
        q = lambda g, ga, u: dict(B=dict(fark=dict(P=dict(getiri=dict(ortalama=g, akis=[g] * 4, dunya95=ga), uzunluk=dict(ortalama=u, akis=[u] * 4, dunya95=[u - 5, u + 5]))))); f = D.tani_hukmu
        self.assertTrue(f(q(.1, [-.1, .3], -80)).startswith("GÜÇLENDİ")); self.assertTrue(f(q(-.5, [-.7, -.3], -80)).startswith("ÇÜRÜDÜ")); self.assertTrue(f(q(-.05, [-.2, .1], -80)).startswith("BELİRSİZ")); self.assertTrue(f(q(.1, [-.1, .3], -2)).startswith("BELİRSİZ"))

    @unittest.skipUnless(HAM4H, "gerçek 4H ham kayıtları verilmedi")
    def test_gercek_4H_sayilari(self):
        """B'deki F, P ve K kayıtlarından talimattaki tablo ve bizim ayrışmamız."""
        P = {}
        for k in "FPK":
            L = []
            for r in range(1, 5):
                for q in range(4):
                    z = json.loads((HAM4H / f"olcum_{k}_{r}_B_{q}.json").read_text()); self.assertEqual(hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True).encode()).hexdigest(), z["sha256"]); L.append(z["veri"]["veri"]["panel"])
            P[k] = D.birlestir(*L)
        kay = SimpleNamespace(bek=dict(kollar=["F", "P", "K"], akis=4, parti=4, dunya=64), hukum4h="ZARAR UYARISI", is4h=lambda ad: dict(panel=dict({a: v[slice(*(64 * ((int(ad.split("_")[2]) - 1) * 4 + int(ad.split("_")[4])) + x for x in (0, 64)))] for a, v in P[ad.split("_")[1]].items()}, **({} if ad.split("_")[3] == "B" else dict(dunya=["A" + w for w in P["F"]["dunya"][slice(*(64 * ((int(ad.split("_")[2]) - 1) * 4 + int(ad.split("_")[4])) + x for x in (0, 64)))]])))))
        with degis("PENCERE", 128): y = D.kayit_teshisi(kay)
        self.assertEqual([[y["tablo"][k][a] for k in "FPK"] for a in ("icti", "toparlandi", "icti_yetismedi", "gec", "hic", "hic_iki_artis", "hic_erken_icen")], [[819, 803, 810], [784, 680, 725], [35, 123, 85], [14, 20, 18], [21, 103, 67], [15, 95, 63], [11, 60, 37]]); self.assertEqual([round(y["tablo"][k]["yasam"], 2) for k in "FPK"], [394.96, 307.77, 331.07]); self.assertEqual(y["ortak"]["K"], dict(ikisi_icti=709, F_toparlandi=689, kol_toparlandi=644, yalniz_F=154, yalniz_kol=95)); self.assertEqual([y["uyusmayan"][f"B/{k}"]["farkli"] for k in "FPK"], [0, 0, 0])
        self.assertAlmostEqual(y["ayrisma"]["P"]["ikisi"]["yasam_katki"], -54.83, 1); self.assertAlmostEqual(y["ayrisma"]["K"]["ikisi"]["yasam_katki"], -42.97, 1); kay.bek["kollar"] = ["F", "P"]; P["P"]["dunya"] = P["P"]["dunya"][::-1]; self.assertRaises(D.BozukKayit, D.kayit_teshisi, kay)


class Istatistik(unittest.TestCase):
    def test_t_esikleri(self):
        for sd, p, b in ((3, .95, 3.182446), (3, .99, 5.840909), (7, .95, 2.364624), (7, .9875, 3.335), (1, .95, 12.7062), (30, .95, 2.042272)): self.assertAlmostEqual(D.t_kritik(sd, p), b, 2 if p == .9875 else 3)

    def test_bootstrap_bagimsiz_hesapla_ayni(self):
        g = np.random.default_rng(1); f = g.normal(size=(5, 12)); y = D.fark_tablosu(dict(a=f), 300, .9875)["a"]; h = np.random.default_rng([D.ANALIZ_TOHUMU, 5, 12]); a, d = h.integers(5, size=(300, 5, 1)), h.integers(12, size=(300, 5, 12)); o = [np.mean([f[a[i, j, 0]][d[i, j]].mean() for j in range(5)]) for i in range(300)]
        np.testing.assert_allclose(y["ark"], np.percentile(o, [.625, 99.375]), atol=1e-9); np.testing.assert_allclose(y["ar95"], np.percentile(o, [2.5, 97.5]), atol=1e-9); m = f.mean(1); np.testing.assert_allclose(y["birini_cikaran"], [np.delete(m, i).mean() for i in range(5)]); self.assertIsNone(D.fark_tablosu(dict(a=f[:2]), 100)["a"]["tk"]); self.assertRaises(D.BozukKayit, D.fark_tablosu, dict(a=f * np.nan), 100)
        e = D.eslik_ozeti([f[0], f[1], []]); self.assertAlmostEqual(e["ortalama"], (f[0].mean() + f[1].mean()) / 2); self.assertIsNone(D.eslik_ozeti([[]]))

    def test_panel_denetimi(self):
        h = Tablo.panel("B"); D.panel_denetle(h, 8, "x", "B", 0); d = lambda **k: dict(h, **k)
        for q in ({k: v for k, v in h.items() if k != "getiri"}, d(fazla=[0] * 8), d(odul=[float("nan")] + h["odul"][1:]), d(dunya_no=h["dunya_no"][::-1]), d(dunya=[h["dunya"][0]] * 8), d(ilk_su=[9] * 8), d(kullan_az=[99] * 8), d(iyilik=[1e6] * 8), d(ilk_icme=[1] * 8, icme_oyun=[-1] * 8), d(top_ilk=h["uzunluk"], icme_oyun=[1] * 8, olum=[1] * 8, sure=[0] * 8, bitmedi=[0] * 8)): self.assertRaises(D.BozukKayit, D.panel_denetle, q, 8, "x", "B", 0)


class Tablo(unittest.TestCase):
    """Yapay sonuçlarla karar sözleşmesi."""
    _p = {}
    @classmethod
    def panel(cls, o="A"):
        if o not in cls._p: cls._p[o] = D.parti_i(M, K["par"], K["bellek"], dict(amac=f"panel-{o}", akis=1, parti=0, ortam=o))
        return cls._p[o]

    def T(self, r=8, **k):
        n, g, T = 32, np.random.default_rng(3), {}
        for o in "AB":
            T[o] = {}
            for a, b in D.CIFTLER:
                F = {}
                for m in ("odul", "uzunluk", "toparlanma"): v = np.broadcast_to(np.asarray(k.get(f"{o}_{a}_{b}_{m}", 0.), float), r); e = g.normal(size=(r, n)) * .02; F[m] = v[:, None] + e - e.mean(1, keepdims=True)
                T[o][f"{a}−{b}"] = D.fark_tablosu(F, 1000)
        return T
    IYI = dict(B_H_F_toparlanma=.1, A_H_F_odul=.1, B_H_P_uzunluk=60., B_H_Y_uzunluk=20.)

    def test_hukumler(self):
        h = lambda d=None, **k: D.karar_ver(self.T(**k), d or dict(A=[], B=[])); k = h(**self.IYI); self.assertEqual(k["hukum"], "İHTİYACINI DAHA İYİ YÖNETMEYİ ÖĞRENDİ"); self.assertEqual(set(k["saglanan"]), {"UYUM", "KORUMA", "AZ_KAYIP", "ICERIK"}); self.assertIn("aktarım yoktur", k["ilerleme"])
        k = h(**dict(self.IYI, B_H_F_toparlanma=0., B_H_F_uzunluk=-10.)); self.assertEqual(k["hukum"], "YALNIZ DAHA AZ KAYBETTİ"); self.assertIn("kısmi iyileşme", " ".join(k["yorum"]))          # P'yi geçip F'yi geçmeyen aday yeni beceri sayılmaz
        self.assertEqual(h(**dict(self.IYI, B_H_F_toparlanma=0., B_H_P_uzunluk=0.))["hukum"], "KORUDU, YENİ UYUM GÖSTERİLEMEDİ"); self.assertEqual(h(**dict(self.IYI, A_H_F_odul=[-3., 3.] * 4))["hukum"], "YENİ UYUM VAR, KORUMA GÖSTERİLEMEDİ"); self.assertEqual(h(A_H_F_odul=[-1., 1.] * 4)["hukum"], "BELİRSİZ")
        k = h(**dict(self.IYI, B_H_Y_uzunluk=0.)); self.assertNotIn("ICERIK", k["saglanan"]); self.assertIn("ihtiyaç içeriğine bağlanamaz", " ".join(k["yorum"])); self.assertEqual(h(**dict(self.IYI, B_H_F_toparlanma=.029))["hukum"], "YALNIZ DAHA AZ KAYBETTİ")
        for o in "AB": k = h(**dict(self.IYI, **{f"{o}_H_F_uzunluk": -40.})); self.assertEqual((k["hukum"], k["zarar"]), ("ZARAR UYARISI", [f"{o}: H−F yaşam"]))
        k = h(**dict(self.IYI, B_H_F_toparlanma=[.9] + [0.] * 7)); self.assertNotIn("UYUM", k["saglanan"]); self.assertIn("masa kurma", " ".join(h(dict(A=["masa kurma"], B=[]), **self.IYI)["yorum"]))

    def test_pilot_hukum_vermez(self):
        f = lambda **k: D.pilot_yonu(self.T(2, **k), 64); k = f(B_H_P_uzunluk=[30., 5.]); self.assertTrue(k["dogrulama_onerisi"]); self.assertEqual(k["hukum"], "PİLOT · HÜKÜM YOK"); self.assertFalse(f(B_H_P_uzunluk=[60., -5.])["dogrulama_onerisi"]); self.assertFalse(f(B_H_P_uzunluk=[60., 50.], A_H_F_odul=-.6)["dogrulama_onerisi"]); self.assertIn("ilan edilmez", " ".join(k["yorum"])); y = {b: (0, 100) for b in D.BASARIMLAR}; b = D.BASARIMLAR[0]; self.assertEqual(D.dusen_beceriler(dict(y, **{b: (75, 100)}), dict(y, **{b: (80, 100)})), [b])


class Kesinti(BaseException): pass


def zarfla(v): return json.dumps(dict(sha256=hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode()).hexdigest(), veri=v), ensure_ascii=False, sort_keys=True).encode()


def yapay_006b(kok, m=None, ayar=None):
    """Küçük yapay 006B: 3. ders kaydı ve 4H biçiminde bitmiş bir koşu. 4H ölçümleri 4H anahtarlarıyla, gerçek ölçüm işleviyle üretilir."""
    m = m or M; kok = Path(kok); S = ogrenci(m); k = D.agirlik_id(S["par"]); n = m.A["OLC_N"]; son = {a: D.parti_olc(m, S["par"], S["bellek"], D.TUM_ACIK, no, None)[0] for a, no in D.OLCUM_SETLERI.items()}
    h = D.paketle(D.numpyye(m, S), dict(sema=D.SEMA, ogrenci=D.OGRENCI, ayar=m.A, toplam=dict(guncelleme=2, gecis=64), son_agirlik=k, ders=dict(no=3, durum="bitti", olcumler=dict(son=son))), TOHUM)
    for a in ("son.npz", "ders_0003.npz"): (kok / a).write_bytes(h)
    d = kok / "Ders4H" / "yapay4h"; d.mkdir(parents=True); (kok / "Ders4E").mkdir(); (kok / "Ders4E" / "x.json").write_text("{}"); g, dos = np.random.default_rng(5), {}
    def koy(ad, b): (d / ad).write_bytes(b); dos[ad] = hashlib.sha256(b).hexdigest()
    for kol in ("F", "P", "K", "S", "T"):
        for r in (1, 2):
            par = D.numpyye(m, S["par"]) if kol == "F" else {a: np.asarray(v) + (g.normal(size=v.shape) * .02).astype(np.float32) for a, v in D.numpyye(m, S["par"]).items()}; kim = D.agirlik_id(par); p = {a: jnp.asarray(v) for a, v in par.items()}
            if kol != "F": koy(f"ag_{kol}_{r}.npz", D.ag_paketi(par, dict(kol=kol, akis=r))); koy(f"egitim_{kol}_{r}.json", zarfla(dict(is_=f"egitim_{kol}_{r}", deney="yapay4h", veri=dict(agirlik=kim))))
            for o in "AB": x = D.parti_i(m, p, S["bellek"], dict(ders="4H", amac=f"panel-{o}", akis=r, parti=0, ortam=o)); koy(f"olcum_{kol}_{r}_{o}_0.json", zarfla(dict(is_=f"olcum_{kol}_{r}_{o}_0", deney="yapay4h", veri=dict(agirlik=kim, panel={a: v for a, v in x.items() if a not in ("getiri", "iyilik", *D.OLCUM_YENI)}))))
    (d / "TAMAM.json").write_bytes(zarfla(dict(deney="yapay4h", hukum="ZARAR UYARISI", dosyalar=dos)))
    return dict(GERCEK_KAYNAK, npz=hashlib.sha256(h).hexdigest(), agirlik=k, guncelleme=2, gecis=64, adam=16), dict(GERCEK_4H, deney="yapay4h", tamam=hashlib.sha256((d / "TAMAM.json").read_bytes()).hexdigest(), akis=2, parti=1, dunya=n)


def zamansiz(x):
    if isinstance(x, dict): return {k: zamansiz(v) for k, v in x.items() if k not in ("guncelleme_sn", "sure_sn", "on_kontrol")}
    return [zamansiz(v) for v in x] if isinstance(x, list) else x


class Akis(unittest.TestCase):
    """Bütün deney, küçük bütçe: ön kontrol, 4H teşhisi, kopyalar, dallanma, eğitim, ölçüm, karar ve rapor kodu gerçektir."""
    @classmethod
    def setUpClass(cls):
        cls.gec = tempfile.TemporaryDirectory(); cls.kok = Path(cls.gec.name) / "006B"; cls.kok.mkdir(); cls.bek, cls.h4 = yapay_006b(cls.kok); cls.eski4h = D.DERS4H; D.DERS4H = cls.h4; cls.once = cls.izle(cls.kok); cls.on = None; cls.C, cls.cikti = cls.yurut(cls.kok); cls.klasor = next((cls.kok / "Ders4I").iterdir())
    @classmethod
    def tearDownClass(cls): D.DERS4H = cls.eski4h; cls.gec.cleanup()
    @staticmethod
    def izle(kok): return {str(p.relative_to(kok)): (p.stat().st_mtime_ns, p.read_bytes()) for p in Path(kok).rglob("*") if p.is_file() and "Ders4I" not in p.parts}
    @classmethod
    def yurut(cls, kok, kanca=None, hizli=False, plan=None, **k):
        asil = D.on_kontrol
        def on(*a): y = asil(*a) if cls.on is None or not hizli else cls.on; cls.on = cls.on or y; return y
        with mock.patch.object(D, "on_kontrol", on): return sessiz(D.deney_yurut, kok, A, dict(PLAN, **(plan or {})), cls.bek, cls.h4, gpu_sart=False, motor=M, kanca=kanca, **k)
    def yeni(self): t = Path(tempfile.mkdtemp(dir=self.gec.name)) / "006B"; shutil.copytree(self.kok, t, ignore=shutil.ignore_patterns("Ders4I")); return t

    def test_kesintisiz_kosu(self):
        C, d = self.C, self.klasor; ad = {p.name for p in d.iterdir()}; self.assertTrue({*D.RAPOR_DOSYALARI, "TAMAM.json", "yapilandirma.json", "on_kontrol.json", "ag_H_1_2.npz", "ag_H_1_4.npz", "dal_1.json", "kayit4h.json", D.KOD_DOSYASI} <= ad); self.assertFalse([a for a in ad if a.startswith(("bozuk", "DURDU")) or "gecici" in a]); self.assertEqual(self.izle(self.kok), self.once); self.assertEqual((d / D.KOD_DOSYASI).read_bytes(), KOD.read_bytes())
        self.assertEqual(C["sayac"]["yeni_gecis"], 2 * 4 * 4 * 128); self.assertEqual(C["sayac"]["adam_adimi"], 2 * 4 * 4 * 8); self.assertEqual(C["karar"]["hukum"], "PİLOT · HÜKÜM YOK"); self.assertEqual(C["on_kontrol"]["tekrar_4h"]["P"]["ayni"], 8); self.assertEqual(C["on_kontrol"]["olcum_esligi"]["ayni"], 8); self.assertTrue(all(C["on_kontrol"]["resmi"][q]["birebir_ayni_dunya"] == 8 for q in ("eski", "yeni"))); self.assertGreater(sum(sum(v["icen"]) for v in C["dal"].values()), 0)
        self.assertEqual(C["egitim"]["P"]["kes"]["ek"], 0); self.assertGreater(C["egitim"]["H"]["kes"]["ek"], 0); self.assertGreater(C["egitim"]["Y"]["kes"]["ek"], 0); t = json.loads((d / "TAMAM.json").read_text())["veri"]; self.assertEqual({a: hashlib.sha256((d / a).read_bytes()).hexdigest() for a in t["dosyalar"]}, t["dosyalar"]); self.assertIn("Ders4H/yapay4h/TAMAM.json", t["kaynak_dosyalari"])
        m = (d / "Ders4I.md").read_text("utf-8"); [self.assertIn(q, m) for q in ("PİLOT · HÜKÜM YOK", "Kayıp ne zaman başlıyor", "İkisi de 128'de toparlandı", "Fizik kontrolü", "su 9, ilk içme", "İki akışla akışlar arası belirsizlik hesaplanamaz")]; self.assertFalse(re.search(r"(?i)\bnan\b|None|\binf\b|dibekgöz", m)); t = [q for q in m.split("\n") if q.startswith("|")]
        for a, b in zip(t, t[1:]):
            if set(b) <= set("|-"): self.assertEqual(a.count("|"), b.count("|"))
        w = (d / "dunya_kayitlari.csv").read_text().strip().split("\n"); self.assertEqual(len(w), 1 + 2 * 2 * 8 * (1 + 4 * 2)); iz = (d / "kritik_izler.csv").read_text().split("\n"); self.assertEqual(iz[0].split(";"), list(D.IZ_BASLIK)); self.assertGreater(len(iz), 10); self.assertLess(len(self.cikti.split("\n")), 250)

    def test_ikinci_run_ve_bozuk_veri(self):
        once = {p.name: p.read_bytes() for p in self.klasor.iterdir()}
        with mock.patch.object(D, "motor_kur", side_effect=AssertionError): C, s = sessiz(D.deney_yurut, self.kok, A, PLAN, self.bek, self.h4)
        self.assertIn("daha önce tamamlanmış", s); self.assertEqual({p.name: p.read_bytes() for p in self.klasor.iterdir()}, once); t = Path(self.gec.name) / "b" / "006B"; shutil.copytree(self.kok, t); d = next((t / "Ders4I").iterdir()); (d / "Ders4I.md").unlink(); sessiz(D.deney_yurut, t, A, PLAN, self.bek, self.h4); self.assertEqual((d / "Ders4I.md").read_bytes(), once["Ders4I.md"]); (d / "olcum_H_4_1_A_0.json").write_bytes(once["olcum_H_4_2_A_0.json"]); self.assertRaises(D.BozukKayit, sessiz, D.deney_yurut, t, A, PLAN, self.bek, self.h4)

    def test_kesinti_her_noktada_ayni_sonuc(self):
        """Teşhis, dallanma, eğitim ortası, ölçüm, rapor ve TAMAM öncesi art arda kesinti; sonuç kesintisiz koşuyla birebir aynı, hiçbir güncelleme yinelenmez."""
        t, yap = self.yeni(), []; d = lambda: next((t / "Ders4I").iterdir())
        for n in ("olcum/kopya_P_1_B", "dal/1", "guncelleme/1/Y/2", "egitildi/H/1", "olcum/olcum_P_2_2_B_0", "guncelleme/2/H/4", "rapor", "rapor/Ders4I.json", "tamam"):
            def kes(ad, n=n):
                if ad.startswith("guncelleme"): yap.append(ad)
                if ad == n: raise Kesinti(ad)
            with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
            self.assertFalse((d() / "TAMAM.json").exists() or (d() / "DURDU.json").exists())
        C, _ = self.yurut(t, lambda ad: yap.append(ad) if ad.startswith("guncelleme") else None, hizli=True); self.assertEqual(zamansiz(json.loads(json.dumps(C))), zamansiz(json.loads(json.dumps(self.C)))); self.assertEqual((len(yap), len(set(yap))), (2 * 4 * 2,) * 2); self.assertEqual(self.izle(t).keys(), self.once.keys())

    def test_bozuk_devam_ve_teknik_hata(self):
        t = self.yeni(); d = lambda: next((t / "Ders4I").iterdir())
        def kes(ad):
            if ad == "guncelleme/1/P/4": raise Kesinti()
        with self.assertRaises(Kesinti): self.yurut(t, kes, hizli=True)
        a = max((p for p in d().glob("devam_P_1_*.npz")), key=lambda p: p.stat().st_mtime_ns); h = bytearray(a.read_bytes()); h[len(h) // 2] ^= 255; a.write_bytes(bytes(h)); p = d() / "olcum_F_0_1_A_0.json"; p.write_text("{")
        def boz(ad):
            if ad == "egitildi/Y/1": raise ValueError("yapay hata")
        with self.assertRaises(ValueError): self.yurut(t, boz, hizli=True)
        z = json.loads((d() / "DURDU.json").read_text())["veri"]; self.assertEqual((z["neden"], z["son_guvenilir_is"]), ("ValueError: yapay hata", "egitim_Y_1")); C, _ = self.yurut(t, hizli=True); self.assertEqual(zamansiz(json.loads(json.dumps(C["ham"]))), zamansiz(json.loads(json.dumps(self.C["ham"])))); self.assertTrue(list(d().glob("bozuk_*"))); self.assertTrue(json.loads((d() / "DURDU.json").read_text())["veri"]["sonradan_tamamlandi"])

    def test_kaynak_korumasi_ve_gpu(self):
        t = self.yeni(); p = t / "Ders4H/yapay4h/olcum_K_1_B_0.json"; h = p.read_bytes(); p.write_bytes(h[:-1] + b" "); self.assertRaisesRegex(D.BozukKayit, "SHA-256", self.yurut, t, None, True); p.write_bytes(h); q = t / "ders_0003.npz"; e = q.read_bytes(); q.write_bytes(e + b"0"); self.assertRaisesRegex(D.BozukKayit, "SHA-256", self.yurut, t); q.write_bytes(e)
        def degis_(ad):
            if ad == "egitildi/N/1": (t / "Ders4E/x.json").write_text("[]")
        self.assertRaises(D.Cakisma, self.yurut, t, degis_, True)
        if not GPU: t = self.yeni(); self.assertRaisesRegex(D.DersHatasi, "T4 GPU seç", sessiz, D.deney_yurut, t, A, PLAN, self.bek, self.h4); self.assertFalse((t / "Ders4I").exists())
        t = self.yeni(); C, s = self.yurut(t, plan=dict(KIP="prova")); self.assertIsNone(C); self.assertFalse((t / "Ders4I").exists())

    def test_drive_disi_kayit_ve_zip(self):
        t = self.yeni(); y = Path(self.gec.name) / "yerel"; y.mkdir(); C, _ = self.yurut(t, hizli=True, yaz_kok=y); self.assertFalse((t / "Ders4I").exists()); self.assertEqual(set(self.izle(t)), set(self.once)); d = next((y / "Ders4I").iterdir()); z, s = sessiz(D.yerel_teslim, d, y); import zipfile
        with zipfile.ZipFile(z) as f: ad = [a.split("/")[1] for a in f.namelist()]; self.assertIn("TAMAM.json", ad); self.assertFalse([a for a in ad if a.startswith("devam_")]); self.assertIsNone(f.testzip())

    def test_eski_kararli_kol_ve_dogrulama_kipi(self):
        """K ve KY kollarıyla, doğrulama kipinde (4 akış) uçtan uca; eski gözlemler diske yazılmaz; doğrulama dünyaları pilottan ayrıdır."""
        t = self.yeni(); P = dict(KIP="dogrulama", AKIS=4, NOKTALAR=[4], KOPYA_AKIS=0, DAL_AKIS=0, KOLLAR=[*D.TEMEL_KOLLAR, "K", "KY"]); C, s = self.yurut(t, hizli=True, plan=P); d = next((t / "Ders4I").iterdir()); self.assertIn("iddialar", C["karar"]); self.assertEqual(C["egitim"]["K"]["sunum"], 4 * 4 * 8); self.assertIn("eski96", C["egitim"]["K"]["uzaklik"][0]); o = lambda q, a: json.loads((q / a).read_text())["veri"]["veri"]["panel"]["dunya"]; self.assertFalse(set(o(d, "olcum_F_0_1_A_0.json")) & set(o(self.klasor, "olcum_F_0_1_A_0.json")))
        for p in d.glob("eski_*.json"): self.assertLess(p.stat().st_size, 4000); self.assertFalse(re.search(r'"(obs|logit|gecici|secim)"', p.read_text()))
        for p in d.glob("*.npz"):
            with np.load(p) as f: self.assertFalse([k for k in f.files if k != "meta" and f[k].shape[:1] == (16,) and f[k].shape[1:] in ((1345,), (17,), (21,))], p.name)
        D.ETKIN_KIP[0] = "pilot"; m = (d / "Ders4I.md").read_text("utf-8"); self.assertIn("| İddia |", m); self.assertNotIn("None", m)

    def test_eksik_ve_karisik_kayit(self):
        t = Path(self.gec.name) / "c" / "006B"; shutil.copytree(self.kok, t); d = next((t / "Ders4I").iterdir()); k = D.Klasor(t, d.name); yapi = k.json_oku("yapilandirma.json"); f = lambda: D.kayitlari_topla(k, yapi, 1); oku = lambda a: json.loads((d / a).read_text())["veri"]; P = {p.name: p.read_bytes() for p in d.iterdir()}; f()
        def sina(ad, g): z = oku(ad); g(z); (d / ad).write_bytes(zarfla(z)); self.assertRaises(D.BozukKayit, f); (d / ad).write_bytes(P[ad])
        a = "olcum_H_4_1_B_0.json"; (d / a).unlink(); self.assertRaisesRegex(D.BozukKayit, "Eksik", f); (d / a).write_bytes(P[a]); (d / "olcum_H_4_1_B_7.json").write_bytes(P[a]); self.assertRaisesRegex(D.BozukKayit, "fazla", f); (d / "olcum_H_4_1_B_7.json").unlink()
        sina(a, lambda z: z["veri"].update(panel=oku("olcum_H_4_2_B_0.json")["veri"]["panel"])); sina(a, lambda z: z["veri"].update(agirlik=oku("olcum_H_2_1_B_0.json")["veri"]["agirlik"])); sina(a, lambda z: z.update(deneme=2)); sina("egitim_H_1.json", lambda z: z["veri"].update(adam=1)); sina("egitim_H_1.json", lambda z: z["veri"]["baslangic"].update(anahtar="x")); f()



if __name__ == "__main__":
    unittest.main(verbosity=2)
