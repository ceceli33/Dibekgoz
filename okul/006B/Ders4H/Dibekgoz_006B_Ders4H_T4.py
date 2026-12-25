# AkbasCore · Dibekgoz 006B · Ders 4H · Eski beceriyi koruyarak yeni ihtiyaca uyum · Tek hücre
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.
# T4 GPU seç ve bir kez çalıştır. Kısa ön kontrol geçerse gerçek pilot aynı çalıştırmada başlar.

# ───────────── İSTEĞE BAĞLI AYARLAR (dokunmak gerekmez) ─────────────
YALNIZ_PROVA = False     # True: yalnız ön kontrolü yapar, deneyi başlatmaz.
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.
# ────────────────────────────────────────────────────────────────────

import dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import gc, shutil, subprocess, sys, tempfile, time, uuid, weakref
from pathlib import Path
from types import SimpleNamespace
import numpy as np

KOD_SURUMU = "006B-Ders4H-1.0"
KOD_OZETI = "a8ae6a8e4b405908"
SEMA = "dibekgoz-006b/1"
OGRENCI = "005R-106-4-0"
TOHUM_SHA256 = "4ce7cc7adc776e46d98e8010f2cc45ec53dd1e35a7245d04865700888d732ccd"
CRAFTAX_COMMIT = "d8499d3da008f21c8b67404aae72551c9b1d636a"
# Kurulu paketin, incelenen kaynakla aynı olduğunu gösteren Git blob kimlikleri.
CRAFTAX_DOSYALARI = {
    "craftax_env.py": "fa16742a75ae105082f9b32957d52968f6636f33",
    "environment_base/environment_bases.py": "f2656b5b87b26b7e37ebaf4bb02b374a84583b78",
    "environment_base/spaces.py": "af371f396fa31973575f6535ef404483b2f13057",
    "environment_base/util.py": "5730fab63f3b3dac5adfe1cac6c3bab01e1e3e49",
    "craftax_classic/constants.py": "2189ae3d3714d332a3e2277004baa7d004474f12",
    "craftax_classic/game_logic.py": "8bb5cfb114757be45e53bca8e290c890b4c9d468",
    "craftax_classic/renderer.py": "bd1493d09102b5d44e386255653f5281b56cb1a3",
    "craftax_classic/world_gen.py": "33efbfbf7a9fa6b35d470285c39c6091fbc2ecbc",
    "craftax_classic/envs/common.py": "4e24150e239800f4e0822f6d0f5ba68a13a09851",
    "craftax_classic/envs/craftax_state.py": "b7a53f528c846913fd8996bf57bb12467e51fbe2",
    "craftax_classic/envs/craftax_symbolic_env.py": "df6779e8d568563f08b3e3c727df7aac9a97f3bb",
    "craftax_classic/util/noise.py": "846544c0a409b13a9618b85f6949e435dc29e19f",
}

AYAR = dict(
    N=64, T=128,                # paralel dünya, güncelleme başına vektör adımı
    MINI=4, GECIS=2, GAMMA=.99, LAM=.95, KIRP=.2, LR=3e-4, GRAD=.5, ENT=.01, DEGER=.5, RISK=.1,
    HUCRE=8, GIZLI=128, ANAHTAR=32,
    UFUK=8,                     # bir gözlemin "sonucu" sayılan sonraki adım sayısı
    YUVA=64, YAZ=4,             # yeni bellek: 32 tehlike + 32 kazanç yuvası; güncelleme başına tür başına en çok yazma
    ESIK=.5, AYNI=.97, SONUM=.995, SIL=.02,
    OLC_N=64, OLC_T=2048,       # sabit test dünyası ve bölüm sınırı
)
IHTIYAC = slice(1335, 1339)     # gözlemde sağlık, besin, su, enerji (10'a bölünmüş)
BASARIM_SAYISI = 22
# Dört kaynak: ad, durum alanı, gözlem sırası, sınırlar, yön ve ağırlık. Üst sınır 9, kurulu Craftax Classic kaynağındaki min(9, …) kurallarından gelir; gözlem ise 10'a bölünür.
KAYNAKLAR = (
    dict(ad="can", alan="player_health", gozlem=1335, gozlem_boleni=10, alt=0, ust=9, yon=1, agirlik=.25),
    dict(ad="besin", alan="player_food", gozlem=1336, gozlem_boleni=10, alt=0, ust=9, yon=1, agirlik=.25),
    dict(ad="su", alan="player_drink", gozlem=1337, gozlem_boleni=10, alt=0, ust=9, yon=1, agirlik=.25),
    dict(ad="enerji", alan="player_energy", gozlem=1338, gozlem_boleni=10, alt=0, ust=9, yon=1, agirlik=.25))
KAYNAK_ADI = tuple(k["ad"] for k in KAYNAKLAR)
KAYNAK_SAYISI, SU_NO = len(KAYNAKLAR), KAYNAK_ADI.index("su")
KAYNAK_AGIRLIK = np.array([k["agirlik"] for k in KAYNAKLAR], np.float32)
# Aşağıdaki adları yalnız 4F'den bayt bayt alınan ortak işlevler ister. 4H'de kapılı yol, ek yol veya geçmiş izi yoktur.
DURUM, TAHMIN_UFUK = 32, (8, 32)
YARD_PAR = ("yp_w", "yp_b")                               # yalnız tahmin başlığı
KAPI_PAR = ("yz_w", "yz_b", "yr_w", "yr_b", "yc_w", "yc_b", "yo_w", "yo_b", "yv_w", *YARD_PAR)
KAPI_ISARET = "yz_w"
YOL_PAR = ("yol_u", "yol_b", "yol_v")
GECMIS_KALAN, GECMIS_YENI, GECMIS_KAT = .9375, .0625, .5
# Yalnız ölçümde kullanılan su takibi ve 32 adımlık kriz penceresi. Ağa, ödüle veya örnek seçimine girmez.
KRITIK, KRIZ_PENCERE = 3, 32
SU_GRUP = ("gorunur", "1_8", "9_32", "33", "hic")
KRIZ_SONUC = ("basari", "olum", "doldu", "sansur")
KRIZ_DIGER = tuple((i, ad) for i, ad in enumerate(KAYNAK_ADI) if ad != "su")
EK_SAYILAR = (*(f"su_adim_{g}" for g in SU_GRUP), *(f"su_dusuk_{g}" for g in SU_GRUP), *(f"dusuk_{ad}" for ad in KAYNAK_ADI), "dusuk_herhangi", "dusuk_coklu", "dusuk_su_besin", "dusuk_su_enerji", "hareketsiz", "bekle", "uyanik",
              *(f"kriz_su_{g}_{s}" for g in SU_GRUP for s in KRIZ_SONUC), *(f"kriz_{ad}_{s}" for _, ad in KRIZ_DIGER for s in KRIZ_SONUC),
              *(f"kriz_ilk_{g}_{s}" for g in SU_GRUP for s in KRIZ_SONUC), *(f"kriz_icme_{g}" for g in SU_GRUP))
IZ_ALANLARI = ("risk", "odul", "hasar", "olum", "yeme", "icme", "bitti", "sure", "lp", "v", "v_son")   # yalnız hedef kurma ve denetim için


class DersHatasi(RuntimeError): pass
class Cakisma(DersHatasi): pass
class BozukKayit(DersHatasi): pass


def yaz(*a):
    print(*a, flush=True)


def blob_kimligi(ham):
    return hashlib.sha1(b"blob %d\0" % len(ham) + ham).hexdigest()


# ═════════════ 1 · 006A başlangıç öğrencisi (salt okunur) ═════════════
def tohum_oku(ham):
    if hashlib.sha256(ham).hexdigest() != TOHUM_SHA256:
        raise BozukKayit("006A başlangıç dosyası beklenen SHA-256 ile eşleşmedi. Sıfırdan öğrenci üretilmedi.")
    with np.load(io.BytesIO(ham), allow_pickle=False) as f:
        m = json.loads(str(f["meta"]))
        a = {k: f[k].copy() for k in f.files if k != "meta"}
    dogru = (m["student"] == OGRENCI and m["version"] == "okul-1" and m["i"] == m["su"]["zaman"] == 85568
             and m["updates"] == 0 and len(a) == 70 and a["dolu"].all()
             and all(np.isfinite(x).all() for x in a.values()))
    if not dogru:
        raise BozukKayit("006A kaydının içeriği beklenen öğrenciyle uyuşmuyor.")
    return a, m


CIFT_I, CIFT_J = np.triu_indices(8, 1)


def eski_referans(a, bit):
    """004 tehlike okuması: 8 adet ±1 duyum → alarm ve iki anı. Yalnız sayısal referans."""
    bit = np.asarray(bit, float)
    z = np.concatenate([bit, bit[:, CIFT_I] * bit[:, CIFT_J], np.ones((len(bit), 1))], 1)
    sig = lambda t: 1 / (1 + np.exp(-np.clip(t, -40., 40.)))
    return np.column_stack([a["g"][0] * sig(z @ a["u"][0]), sig(z @ a["iz"][0].T)])


TUM_BIT = 2 * ((np.arange(256)[:, None] >> np.arange(8)) & 1).astype(float) - 1


# ═════════════ 2 · Kayıt biçimi ═════════════
def _yaprak(x):
    return hasattr(x, "shape") and hasattr(x, "dtype")


def duzle(x, ad=""):
    """İç içe sözlük / dataclass yapısını ada göre düz sözlüğe açar. JAX sürümünden bağımsızdır, pickle kullanmaz."""
    if _yaprak(x):
        return {ad: x}
    if isinstance(x, dict):
        parca = x.items()
    elif dataclasses.is_dataclass(x):
        parca = [(f.name, getattr(x, f.name)) for f in dataclasses.fields(x)]
    elif isinstance(x, (tuple, list)):
        parca = [(str(i), y) for i, y in enumerate(x)]
    elif x is None:
        return {}
    else:
        return {ad: x}
    d = {}
    for k, v in parca:
        d.update(duzle(v, f"{ad}/{k}" if ad else str(k)))
    return d


def topla(sablon, duz, cevir, ad=""):
    alt = lambda k, v: topla(v, duz, cevir, f"{ad}/{k}" if ad else str(k))
    if _yaprak(sablon):
        return cevir(duz[ad])
    if isinstance(sablon, dict):
        return {k: alt(k, v) for k, v in sablon.items()}
    if dataclasses.is_dataclass(sablon):
        return dataclasses.replace(sablon, **{f.name: alt(f.name, getattr(sablon, f.name))
                                              for f in dataclasses.fields(sablon)})
    if isinstance(sablon, (tuple, list)):
        return type(sablon)(alt(i, v) for i, v in enumerate(sablon))
    return None if sablon is None else cevir(duz[ad])


def ozet256(x):
    x = np.ascontiguousarray(x)
    return hashlib.sha256(f"{x.dtype.str}{x.shape}".encode() + x.tobytes()).hexdigest()


def paketle(S, meta, tohum):
    diz = {"S/" + k: np.asarray(v) for k, v in duzle(S).items()}
    diz["tohum_npz"] = np.frombuffer(tohum, np.uint8)
    for k, v in diz.items():
        if v.dtype.kind not in "biuf" or (v.dtype.kind == "f" and not np.isfinite(v).all()):
            raise BozukKayit(f"Kaydedilemez veya sonlu olmayan dizi: {k}")
    meta = dict(meta, manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in diz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(meta, ensure_ascii=False, sort_keys=True, allow_nan=False)), **diz)
    return f.getvalue()


def ac(ham, sema=SEMA):
    try:
        with np.load(io.BytesIO(ham), allow_pickle=False) as f:
            meta = json.loads(str(f["meta"]))
            diz = {k: f[k] for k in f.files if k != "meta"}
        man = meta.pop("manifest")
        saglam = (meta["sema"] == sema and meta["ogrenci"] == OGRENCI and set(man) == set(diz)
                  and all(man[k] == [v.dtype.str, list(v.shape), ozet256(v)] for k, v in diz.items()))
    except Exception as h:
        raise BozukKayit(f"006B kaydı açılamadı ({type(h).__name__}). Sıfırlama yapılmadı.") from None
    if not saglam:
        raise BozukKayit("006B kaydının kimliği, şeması veya bütünlük listesi uyuşmuyor. Sıfırlama yapılmadı.")
    tohum = diz.pop("tohum_npz").tobytes()
    tohum_oku(tohum)
    return {k[2:]: v for k, v in diz.items()}, meta, tohum


# ═════════════ 3 · Kimlik ve kurulum ═════════════
def agirlik_id(par):
    h=hashlib.sha256()
    for k,v in sorted(duzle(par).items()):
        h.update(k.encode())
        h.update(ozet256(np.asarray(v)).encode())
    return h.hexdigest()


def surum(ad):
    try:
        return importlib.metadata.version(ad)
    except importlib.metadata.PackageNotFoundError:
        return "yok"


def kurulum():
    if importlib.util.find_spec("jax") is None:
        raise DersHatasi("JAX bulunamadı. Colab'da Çalışma zamanı → Türü değiştir → T4 GPU seç.")
    eksik = [p for m, p in (("flax", "flax"), ("imageio", "imageio"), ("PIL", "pillow"), ("pygame","pygame-ce")) if importlib.util.find_spec(m) is None]
    once = surum("jax"), surum("jaxlib"), surum("numpy")
    def pip(*p):
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *p], capture_output=True, text=True)
        if r.returncode:
            raise DersHatasi("Paket kurulamadı: " + " ".join(p) + "\n" + r.stderr[-800:])
    if eksik:
        pip(*eksik)
    if not craftax_ayni():
        if "craftax" in sys.modules: raise DersHatasi("Eski Craftax bellekte. Oturumu yeniden başlat.")
        # Bağımlılık çözümü kapalı: Colab'ın CUDA uyumlu JAX sürümü değiştirilmesin.
        pip("--no-deps", "--force-reinstall", "craftax==1.7.0")
        importlib.invalidate_caches()
        if not craftax_ayni():
            raise DersHatasi("Kurulan Craftax, incelenen sabit kaynakla aynı değil.")
    if (surum("jax"), surum("jaxlib"), surum("numpy")) != once:
        raise DersHatasi("Kurulum temel paketleri değiştirdi. Çalışma zamanı → Oturumu yeniden başlat, sonra aynı hücreyi yeniden çalıştır.")


def craftax_ayni():
    b = importlib.util.find_spec("craftax")
    if b is None or not b.submodule_search_locations:
        return False
    kok = Path(list(b.submodule_search_locations)[0])
    return all((kok / y).is_file() and blob_kimligi((kok / y).read_bytes()) == k for y, k in CRAFTAX_DOSYALARI.items())


# ═════════════ 4 · Öğrenci, oyun ve 3. dersin PPO çekirdeği (JAX): 4F'den aynen ═════════════
def motor_kur(A, tohum):
    import jax
    import jax.numpy as jnp
    from jax import lax
    from craftax.craftax_env import make_craftax_env_from_name
    from craftax.craftax_classic.constants import Action, BlockType, Achievement

    N, T, M, H = A["N"], A["T"], A["YUVA"], A["UFUK"]
    env = make_craftax_env_from_name("Craftax-Classic-Symbolic-v1", auto_reset=False)
    P = env.default_params
    if not (env.action_space(P).n == len(Action) == 17 and len(Achievement) == BASARIM_SAYISI and N * T % A["MINI"] == 0):
        raise DersHatasi("Oyun arayüzü beklenenden farklı.")
    eski_u = jnp.asarray(tohum["u"][0], jnp.float32)
    eski_g = jnp.asarray(tohum["g"][0], jnp.float32)
    eski_iz = jnp.asarray(tohum["iz"][0], jnp.float32)

    sg = lax.stop_gradient

    def guclu(x):      # Zayıf tipli Python skalerlerini sabit tipli dizilere çevirir. Yeniden derlemeyi önler.
        return jax.tree_util.tree_map(lambda y: lax.convert_element_type(y, jnp.asarray(y).dtype), x)

    def sec(k, x, y):
        return jax.tree_util.tree_map(lambda a, b: jnp.where(k.reshape((-1,) + (1,) * (a.ndim - 1)), a, b), x, y)

    def ilk_par(tohum_no):
        r = np.random.default_rng(tohum_no)
        def dik(g, c, kazanc):
            q, _ = np.linalg.qr(r.normal(size=(max(g, c), min(g, c))))
            return (kazanc * (q if g >= c else q.T)).astype(np.float32)
        G, ek = A["GIZLI"], 17 + 4 + 3 + 21
        sifir = lambda *b: np.zeros(b, np.float32)
        return dict(hucre_w=dik(21, A["HUCRE"], 1.4), hucre_b=sifir(A["HUCRE"]),
                    govde_w=dik(63 * A["HUCRE"] + 22, G, 1.4), govde_b=sifir(G),
                    duyu_w=dik(G, 8, 1.4), duyu_b=sifir(8),
                    anahtar=dik(G, A["ANAHTAR"], 1.), keskin=np.float32(np.log(10.)), bos=np.float32(7.),
                    kapi_eski=np.full(3, -2., np.float32), kapi_yeni=np.float32(-2.),
                    orta_w=dik(G + ek, G, 1.4), orta_b=sifir(G),
                    eylem_w=dik(G, 17, .01), eylem_b=sifir(17), deger_w=dik(G, 1, 1.), deger_b=sifir(1),
                    risk_w=dik(G, 2, .01), risk_b=np.full(2, -2., np.float32))

    def govde(p, o):
        c = jax.nn.relu(o[:, :1323].reshape(-1, 63, 21) @ p["hucre_w"] + p["hucre_b"])
        return jnp.tanh(jnp.concatenate([c.reshape(-1, 63 * A["HUCRE"]), o[:, 1323:]], 1) @ p["govde_w"] + p["govde_b"])

    def eski_oku(bit):
        """Aktarılan 004 bileşenleri: anlık alarm g·σ(u·z) ve iki tehlike anısı σ(iz·z). Ağırlıkları değişmez."""
        z = jnp.concatenate([bit, bit[:, CIFT_I] * bit[:, CIFT_J], jnp.ones_like(bit[:, :1])], 1)
        sig = lambda t: jax.nn.sigmoid(jnp.clip(t, -40., 40.))
        return jnp.concatenate([eski_g * sig(z @ eski_u)[:, None], sig(z @ eski_iz.T)], 1)

    def birim(x):
        return x / jnp.sqrt((x * x).sum(-1, keepdims=True) + 1e-8)

    def ag_tam(p, B, maske, o, gecici, ek=None, m=None):
        """maske = [eski alarm, eski anılar, yeni bellek(, ek yol, geçmiş izi)]. Her biri ayrı kapatılabilir. m: eylem öncesi geçmiş izi, sabit girdi."""
        if m is not None and maske.shape[0] != 5:
            raise DersHatasi("Geçmiş izi beş öğeli maske ister.")
        h = govde(p, o)
        eski = eski_oku(jnp.tanh(h @ p["duyu_w"] + p["duyu_b"]))
        kapi_e = jax.nn.sigmoid(p["kapi_eski"]) * jnp.stack([maske[0], maske[1], maske[1]])
        # Bellek gözlemin kendisini tutar; anahtar her okumada güncel algıyla yeniden kurulur, eskimez.
        benzer = jnp.exp(p["keskin"]) * (birim(h @ p["anahtar"]) @ birim(govde(p, B["obs"]) @ p["anahtar"]).T)
        benzer = jnp.where(B["dolu"][None], benzer, -1e9)
        bos = jnp.ones_like(benzer[:, :1]) * p["bos"]
        w = jax.nn.softmax(jnp.concatenate([bos, benzer], 1), -1)[:, 1:]
        yeni = w @ jnp.concatenate([B["sonuc"], jax.nn.one_hot(B["eylem"], 17)], 1)
        x = jnp.concatenate([h, gecici, kapi_e * (2 * eski - 1), jax.nn.sigmoid(p["kapi_yeni"]) * maske[2] * yeni], 1)
        x = x @ p["orta_w"] + p["orta_b"]
        x = jnp.tanh(x if ek is None else x + ek)
        logit = x @ p["eylem_w"] + p["eylem_b"]
        if "yol_u" in p:            # Ek sinir yolu yalnız x'i görür: gizli dünya bilgisi, etiket veya yeni depolama girmez. maske[3] = 0 yolu kapatır.
            xy = x if m is None else x + GECMIS_KAT * maske[4] * m           # geçmiş yalnız ek yola girer; ana temsil x değişmez
            y = jnp.tanh(xy @ p["yol_u"] + p["yol_b"])
            logit = logit + (maske[3] if maske.shape[0] > 3 else 1.) * (y @ p["yol_v"])
        cik = (logit, (x @ p["deger_w"] + p["deger_b"])[:, 0], x @ p["risk_w"] + p["risk_b"], w)
        return cik, dict(h=h, x=x, eski=eski, yeni=yeni)

    def ag(p, B, maske, o, gecici, m=None):
        return ag_tam(p, B, maske, o, gecici, m=m)[0]

    ACIK = jnp.ones(3, jnp.float32)

    def dogur(k, n):
        o, s = jax.vmap(env.reset, in_axes=(0, None))(jax.random.split(k, n), P)
        return o, guclu(s)

    def oyna(k, d, o, a, n):
        return oyna_k(jax.random.split(k, n), d, o, a, n)

    def oyna_k(kk, d, o, a, n):
        """Bir gerçek env.step, dünya başına verilen alt anahtarlarla. Dönen gözlem ve durum sıfırlama ÖNCESİNE aittir; sonraki doğum olaylara karışmaz."""
        o2, d2, odul, bitti, _ = jax.vmap(env.step, in_axes=(0, 0, 0, None))(kk, d, a, P)
        d2 = guclu(d2)
        fark = jnp.round((o2[:, IHTIYAC] - o[:, IHTIYAC]) * 10.)
        konum = d2.player_position
        olum = d2.player_health <= 0
        return o2, d2, dict(
            odul=odul.astype(jnp.float32), bitti=bitti, olum=olum, sure=bitti & ~olum,
            lav=d2.map[jnp.arange(n), konum[:, 0], konum[:, 1]] == BlockType.LAVA.value,
            hasar=jnp.maximum(-fark[:, 0], 0.), yeme=fark[:, 1] > 0, icme=fark[:, 2] > 0, dinlenme=fark[:, 3] > 0,
            fark=fark)

    def doluluk(d):
        """Dört kaynağın gerçek durum değerinden [0, 1] doluluğu; sıra KAYNAKLAR'daki gibidir."""
        q = jnp.stack([(jnp.asarray(getattr(d, k["alan"]), jnp.float32) - k["alt"]) / (k["ust"] - k["alt"]) for k in KAYNAKLAR], -1)
        q = jnp.clip(q, 0., 1.)
        return jnp.stack([q[..., i] if k["yon"] > 0 else 1 - q[..., i] for i, k in enumerate(KAYNAKLAR)], -1)

    def maliyet(d):
        return (KAYNAK_AGIRLIK * jnp.square(1 - doluluk(d))).sum(-1)

    def iz_bos(n):
        return jnp.zeros((n, A["GIZLI"]), jnp.float32)

    def iz_guncelle(m, h, bitti=None):
        """Eylem seçildikten sonra, o andaki gövde ile. Bölüm bitince yeni bölümün ilk kararından önce sıfır."""
        y = GECMIS_KALAN * m + GECMIS_YENI * lax.stop_gradient(h)
        return y if bitti is None else y * (1 - bitti.astype(jnp.float32))[:, None]

    def su_yasi(yas, gorunur):
        """Suyun son görülmesinden bu yana adım: 0 görünür, −1 bu bölümde hiç görülmedi. Dönüş: (yaş, SU_GRUP sırası)."""
        y = jnp.where(gorunur, 0, jnp.where(yas >= 0, yas + 1, -1))
        return y, jnp.where(y < 0, 4, jnp.where(y == 0, 0, jnp.where(y <= 8, 1, jnp.where(y <= 32, 2, 3))))

    def kriz_bos(n):
        y, h = jnp.zeros((n, KAYNAK_SAYISI), jnp.int32), jnp.zeros(n, bool)
        return dict(acik=jnp.zeros((n, KAYNAK_SAYISI), bool), sure=y, grup=jnp.zeros(n, jnp.int32), once=h, ilk=h, icti=h)

    def kriz_adim(k, once, sonra, olum, sure, grup, icme=None):
        """Kaynak > 3'ten ≤ 3'e inince bir kriz başlar; aynı kriz sürerken yeniden sayılmaz. Sonraki 32 adımda > 3'e çıkış başarı, önce ölüm veya
        pencere sonunda hâlâ düşük olmak başarısızlık, erken süre bitimi sansürdür. grup: kriz başlarken suyun görünürlük grubu.
        ilk: dünyanın ilk su krizi. icti: su krizi penceresinde en az bir kez içildi; toparlanmadan ayrı sayılır."""
        icme = jnp.zeros_like(olum) if icme is None else icme
        du0, du1, ol, sn = once <= KRITIK, sonra <= KRITIK, olum[:, None], sure[:, None]
        s, a, bas = k["sure"] + 1, k["acik"], ~(once <= KRITIK) & (sonra <= KRITIK)
        dolar = s >= KRIZ_PENCERE
        o = dict(basari=a & ~ol & ~du1, olum=a & ol, doldu=a & ~ol & du1 & dolar, sansur=a & ~ol & du1 & ~dolar & sn)
        kapandi = o["basari"] | o["olum"] | o["doldu"] | o["sansur"]
        ani = dict(basari=jnp.zeros_like(a), olum=bas & ol, doldu=jnp.zeros_like(a), sansur=bas & ~ol & sn)       # başladığı adımda biten kriz
        yeni = bas & ~ol & ~sn
        su_bas = bas[:, SU_NO]
        g = jnp.where(su_bas, grup, k["grup"])
        ilk = jnp.where(su_bas, ~k["once"], k["ilk"])
        icti = jnp.where(su_bas, False, k["icti"] | (icme & a[:, SU_NO]))
        biter = {q: o[q][:, SU_NO] | ani[q][:, SU_NO] for q in KRIZ_SONUC}
        sayac = {f"kriz_{ad}_{q}": o[q][:, i] | ani[q][:, i] for i, ad in KRIZ_DIGER for q in KRIZ_SONUC}
        sayac.update({f"kriz_su_{ad}_{q}": biter[q] & (g == i) for i, ad in enumerate(SU_GRUP) for q in KRIZ_SONUC})
        sayac.update({f"kriz_ilk_{ad}_{q}": biter[q] & ilk & (g == i) for i, ad in enumerate(SU_GRUP) for q in KRIZ_SONUC})
        son = biter["basari"] | biter["olum"] | biter["doldu"] | biter["sansur"]
        sayac.update({f"kriz_icme_{ad}": son & icti & (g == i) for i, ad in enumerate(SU_GRUP)})
        return dict(acik=(a & ~kapandi) | yeni, sure=jnp.where(yeni, 0, s), grup=g, once=k["once"] | su_bas, ilk=ilk, icti=icti), sayac

    def gecici_yap(a, fark):
        return jnp.concatenate([jax.nn.one_hot(a, 17), fark / 10.], 1)

    def ilk_durum(par, k):
        k, k2 = jax.random.split(k)
        o, d = dogur(k2, N)
        sifir = jax.tree_util.tree_map(jnp.zeros_like, par)
        return dict(par=par, adam=dict(m=sifir, v=sifir, t=jnp.zeros((), jnp.int32)),
                    bellek=dict(obs=jnp.zeros((M, 1345), jnp.float32), sonuc=jnp.zeros((M, 4), jnp.float32),
                                eylem=jnp.zeros(M, jnp.int32), oncelik=jnp.zeros(M, jnp.float32),
                                sayi=jnp.zeros(M, jnp.int32), dolu=jnp.zeros(M, bool)),
                    dunya=d, obs=o, gecici=jnp.zeros((N, 21), jnp.float32),
                    bol=dict(uzunluk=jnp.zeros(N, jnp.int32), odul=jnp.zeros(N, jnp.float32)), anahtar=k)

    def sonuclar(R):
        olay = jnp.stack([R["hasar"] / 9., R["olum"].astype(jnp.float32),
                          R["yeme"].astype(jnp.float32), R["icme"].astype(jnp.float32)], -1)
        bitti = R["bitti"].astype(jnp.float32)
        canli, top = jnp.ones((T, N), jnp.float32), jnp.zeros((T, N, 4), jnp.float32)
        bilinen = jnp.ones((T, N), bool)
        for j in range(min(H, T)):
            kay = lambda x: jnp.concatenate([x[j:], jnp.zeros_like(x[:j])], 0)
            var = kay(jnp.ones((T, N), jnp.float32))
            bilinen = bilinen & ((canli == 0) | (var > 0))      # Bölüm bitmediyse ve veri yoksa sonuç bilinmiyor.
            top = top + (canli * var)[..., None] * kay(olay)
            canli = canli * (1 - kay(bitti))
        if H > T:
            bilinen = bilinen & (canli == 0)
        y = jnp.stack([top[..., 0] > 0, (top[..., 2] + top[..., 3]) > 0], -1)
        # Olay görüldüyse etiket, pencerenin geri kalanı eksik olsa da kesindir.
        return jnp.minimum(top, 1.), y, bilinen[..., None] | y, bilinen

    def bellek_yaz(B, R, sonuc, y, bilinen):
        kullan = jnp.minimum(1., R["w"].sum(0) / (N * T) * M)
        onc = jnp.where(B["dolu"], jnp.minimum(1., B["oncelik"] * A["SONUM"] + (1 - A["SONUM"]) * kullan), 0.)
        kalan = B["dolu"] & (onc >= A["SIL"])
        silme = (B["dolu"] & ~kalan).sum()
        B = dict(B, oncelik=jnp.where(kalan, onc, 0.), dolu=kalan)
        # Sürpriz, olaydan önce yapılmış kendi tahmininden gelir: gerçekleşen olay için 1 − p.
        surpriz = 1 - jax.nn.sigmoid(R["risk"])
        aday = []
        for tur in range(2):
            s = jnp.where(y[..., tur] & bilinen & (surpriz[..., tur] >= A["ESIK"]), surpriz[..., tur], -1.)
            t = jnp.argmax(s, 0)
            puan, n = lax.top_k(s[t, jnp.arange(N)], min(A["YAZ"], N))
            aday.append((R["obs"][t[n], n], sonuc[t[n], n], R["a"][t[n], n], puan, jnp.full(n.shape, tur, jnp.int32)))
        aday = jax.tree_util.tree_map(lambda a, b: jnp.concatenate([a, b], 0), aday[0], aday[1])
        bolge = jnp.arange(M) >= M // 2

        def bir(B, c):
            o, son, a, puan, tur = c
            alan = bolge == (tur == 1)
            ayni = (B["obs"][:, :1323].reshape(M, 63, 21) == o[:1323].reshape(1, 63, 21)).all(-1).mean(-1)
            es = alan & B["dolu"] & (ayni >= A["AYNI"])
            esli = es.any()
            onc = jnp.where(alan, jnp.where(B["dolu"], B["oncelik"], -1.), jnp.inf)
            i = jnp.where(esli, jnp.argmax(es), jnp.argmin(onc))
            yazilir = (puan > 0) & (esli | (puan > onc[i]))
            atilan = yazilir & ~esli & B["dolu"][i]
            koy = lambda x, v: x.at[i].set(jnp.where(yazilir, v, x[i]))
            B = dict(obs=koy(B["obs"], o), sonuc=koy(B["sonuc"], son), eylem=koy(B["eylem"], a),
                     oncelik=koy(B["oncelik"], puan), sayi=koy(B["sayi"], jnp.where(esli, B["sayi"][i] + 1, 1)),
                     dolu=koy(B["dolu"], True))
            return B, jnp.stack([yazilir & ~esli, yazilir & esli, atilan]).astype(jnp.int32)
        B, n = lax.scan(bir, B, aday)
        n = n.sum(0)
        return B, dict(yazma=n[0], tazeleme=n[1], silme=silme + n[2])

    def kayip(p, B, x, maske=ACIK):
        logit, v, risk, _ = ag(p, B, maske, x["obs"], x["gecici"], x.get("m"))
        lp = jax.nn.log_softmax(logit)
        yeni = jnp.take_along_axis(lp, x["a"][:, None], 1)[:, 0]
        oran = jnp.exp(yeni - x["lp"])
        av = (x["av"] - x["av"].mean()) / (x["av"].std() + 1e-8)
        pol = -jnp.minimum(oran * av, jnp.clip(oran, 1 - A["KIRP"], 1 + A["KIRP"]) * av).mean()
        deger = .5 * jnp.square(v - x["getiri"]).mean()
        ent = -(jnp.exp(lp) * lp).sum(-1).mean()
        y = x["y"].astype(jnp.float32)
        g = x["gecerli"].astype(jnp.float32)
        bce = ((jax.nn.softplus(risk) - y * risk) * g).sum() / jnp.maximum(g.sum(), 1.)
        top = pol + A["DEGER"] * deger - A["ENT"] * ent + A["RISK"] * bce
        lr = yeni - x["lp"]
        return top, dict(politika=pol, deger=deger, entropi=ent, risk=bce, kl=(jnp.exp(lr) - 1 - lr).mean(),
                         kirpilan=(jnp.abs(oran - 1) > A["KIRP"]).astype(jnp.float32).mean())

    def adam(p, ad, g):
        tm = jax.tree_util.tree_map
        norm = jnp.sqrt(sum((x * x).sum() for x in jax.tree_util.tree_leaves(g)))
        olcek = jnp.minimum(1., A["GRAD"] / (norm + 1e-8))
        t = ad["t"] + 1
        m = tm(lambda a, x: .9 * a + .1 * olcek * x, ad["m"], g)
        v = tm(lambda a, x: .999 * a + .001 * jnp.square(olcek * x), ad["v"], g)
        c1, c2 = 1 - .9 ** t.astype(jnp.float32), 1 - .999 ** t.astype(jnp.float32)
        if "t_yol" in ad:           # Sıfır momentli yeni parametrelere 279.952 adımlık düzeltme uygulanmaz.
            ty = ad["t_yol"] + 1
            y1, y2 = 1 - .9 ** ty.astype(jnp.float32), 1 - .999 ** ty.astype(jnp.float32)
            p = {k: tm(lambda q, a, b, k=k: q - A["LR"] * (a / (y1 if k in YOL_PAR else c1)) / (jnp.sqrt(b / (y2 if k in YOL_PAR else c2)) + 1e-5), p[k], m[k], v[k]) for k in p}
            return p, dict(m=m, v=v, t=t, t_yol=ty), norm
        p = tm(lambda q, a, b: q - A["LR"] * (a / c1) / (jnp.sqrt(b / c2) + 1e-5), p, m, v)
        return p, dict(m=m, v=v, t=t), norm

    def gae(R, v_uc):
        """Ölümde gelecek değer 0'dır. Süre dolumunda v_son, son gerçek gözlemin değerini taşır."""
        def geri(c, x):
            av, v2 = c
            sur = 1 - x["bitti"].astype(jnp.float32)
            delta = x["odul"] + A["GAMMA"] * (v2 * sur + x["v_son"]) - x["v"]
            av = delta + A["GAMMA"] * A["LAM"] * sur * av
            return (av, x["v"]), av
        return lax.scan(geri, (jnp.zeros_like(v_uc), v_uc), {x: R[x] for x in ("bitti", "odul", "v_son", "v")}, reverse=True)[1]

    def blok_iz(S):
        """3. dersin güncellemesi aynen. S'de "gecmis" varsa eylem öncesi geçmiş izi taşınır ve kaydedilir; ana ağın davranışına girmez, yalnız ek yolu olan zamansal kol kullanır. Ek olarak eylem öncesi gözlem, bağlam ve risk tahmini, gerçekleşen olaylar ve ham avantaj döner. Bunlar öğrenci girdisi değildir."""
        p, B = S["par"], S["bellek"]
        k, kr, kp = jax.random.split(S["anahtar"], 3)
        gm = S.get("gecmis")                          # None: 3. ders ve 4D ile aynı çizge
        maske = ACIK if gm is None else jnp.concatenate([jnp.ones(4, jnp.float32), gm["acik"][None]])

        def adim(c, k):
            d, o, gc, bol, m = c
            k1, k2, k3 = jax.random.split(k, 3)
            (logit, v, risk, w), ic = ag_tam(p, B, maske, o, gc, m=m)
            a = jax.random.categorical(k1, logit).astype(jnp.int32)
            lp = jnp.take_along_axis(jax.nn.log_softmax(logit), a[:, None], 1)[:, 0]
            o2, d2, e = oyna(k2, d, o, a, N)
            gc2 = gecici_yap(a, e["fark"])
            # Süre dolumu ölüm değildir: kesilen bölümün değeri, son gerçek gözlemden tamamlanır.
            v_son = lax.cond(e["sure"].any(), lambda: ag(p, B, ACIK, o2, gc2)[1], lambda: jnp.zeros(N, jnp.float32))
            uz, od = bol["uzunluk"] + 1, bol["odul"] + e["odul"]
            b = e["bitti"]
            bf = b.astype(jnp.float32)
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")},
                       obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0))
            if m is not None:
                cik["m"] = m                          # t kararında yalnız t öncesi
                m = iz_guncelle(m, ic["h"], b)
            say = dict(gecis=jnp.int32(N), bolum=b.sum(), olum=e["olum"].sum(), lav=e["lav"].sum(), sure=e["sure"].sum(),
                       yeme=e["yeme"].sum(), icme=e["icme"].sum(), dinlenme=e["dinlenme"].sum(),
                       hasar=e["hasar"].sum().astype(jnp.int32),
                       olurken_ac=(e["olum"] & (d2.player_food <= 0)).sum(), olurken_susuz=(e["olum"] & (d2.player_drink <= 0)).sum(),
                       olurken_yorgun=(e["olum"] & (d2.player_energy <= 0)).sum(),
                       bolum_uzunluk=(uz * b).sum(), bellek_okuma=(w.sum(-1) > .5).sum(),
                       basarim=(d2.achievements & b[:, None]).sum(0))
            say = {x: y.astype(jnp.int32) for x, y in say.items()}
            kes = dict(odul=e["odul"].sum(), bolum_odul=(od * bf).sum())
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            bol = dict(uzunluk=jnp.where(b, 0, uz), odul=jnp.where(b, 0., od))
            return (d3, o3, gc2 * (1 - bf)[:, None], bol, m), (cik, say, kes)

        (d, o, gc, bol, m_son), (R, say, kes) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"], None if gm is None else gm["m"]), jax.random.split(kr, T))
        av = gae(R, ag(p, B, ACIK, o, gc)[1])
        sonuc, y, gecerli, bilinen = sonuclar(R)
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli)
        if gm is not None and "yol_u" in p:
            veri["m"] = R["m"]                        # her satır kendi eylem öncesi iziyle karıştırılır
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            p, ad = c
            (_, b), g = jax.value_and_grad(kayip, has_aux=True)(p, B, jax.tree_util.tree_map(lambda x: x[i], veri), maske)
            p, ad, norm = adam(p, ad, g)
            return (p, ad), dict(b, gradyan=norm)
        sira = jnp.concatenate([jax.random.permutation(q, N * T).reshape(A["MINI"], -1) for q in jax.random.split(kp, A["GECIS"])], 0)
        (p2, ad), og = lax.scan(mini, (p, S["adam"]), sira)
        B2, bm = bellek_yaz(B, R, sonuc, y, bilinen)
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves((p2, ad))]).all()
        toplam = jax.tree_util.tree_map(lambda x: x.sum(0), say)
        olcu = dict(say=dict(toplam, **bm), kes=jax.tree_util.tree_map(lambda x: x.sum(0), kes),
                    ogr=dict(jax.tree_util.tree_map(lambda x: x.mean(0), og), kl_son=og["kl"][-1]), sonlu=sonlu,
                    durum=dict(dolu_tehlike=B2["dolu"][:M // 2].sum(), dolu_kazanc=B2["dolu"][M // 2:].sum(),
                               kapi_eski=jax.nn.sigmoid(p2["kapi_eski"]), kapi_yeni=jax.nn.sigmoid(p2["kapi_yeni"])))
        ek = {} if gm is None else dict(gecmis=dict(gm, m=m_son))
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k, **ek), olcu, dict({x: R[x] for x in ("obs", "gecici", "a", *IZ_ALANLARI, *(() if gm is None else ("m",)))}, av=av)

    def durum_bos(p, n):
        return jnp.zeros((n, DURUM), jnp.float32) if KAPI_ISARET in p else iz_bos(n)

    def hucre(p, x, gc, m, gec):
        """Tek kapı yazar ve eskiyi tutar (z), ayrı kapı okur (o). gec = 0: her karar p = 0 ile başlar, şu anki yazma ve okuma çalışır.
        Girdinin gradyanı kesiktir; kapıların, önceki durumun ve tahminin gradyanı kesilmez."""
        u, q = sg(jnp.concatenate([x, gc], -1)), gec * m
        uq = jnp.concatenate([u, q], -1)
        z, r = jax.nn.sigmoid(uq @ p["yz_w"] + p["yz_b"]), jax.nn.sigmoid(uq @ p["yr_w"] + p["yr_b"])
        c = jnp.tanh(jnp.concatenate([u, r * q], -1) @ p["yc_w"] + p["yc_b"])
        m2 = (1 - z) * q + z * c
        k = jax.nn.sigmoid(jnp.concatenate([u, m2], -1) @ p["yo_w"] + p["yo_b"])
        return m2, k * m2, z, k

    def ag_yol(p, B, maske, o, gc, m):
        """Temel ağ + kapılı yol. maske[3]: V katkısı, maske[4]: önceki durum. Değer ve risk eski x'i okur; tahmin karara bağlanmaz."""
        (l, v, risk, w), ic = ag_tam(p, B, maske, o, gc)
        m2, b, z, k = hucre(p, ic["x"], gc, m, maske[4])
        katki = b @ p["yv_w"]
        return (l + maske[3] * katki, v, risk, w), dict(ic, m=m2, b=b, z=z, k=k, temel=l, katki=katki, tahmin=b @ p["yp_w"] + p["yp_b"])

    def ileri(p, B, maske, o, gc, m):
        """Ölçümün tek adımı. Dönüş: çıktılar, iç değerler, bölüm sınırı uygulanmamış yeni durum."""
        if KAPI_ISARET in p:
            cik, ic = ag_yol(p, B, maske, o, gc, m)
            return cik, ic, ic["m"]
        cik, ic = ag_tam(p, B, maske, o, gc, m=m)
        return cik, ic, iz_guncelle(m, ic["h"])

    def hasar_ayir(d, d2, lav):
        """Can kaybını ihtiyaç (açlık/susuzluk/yorgunluk) ve yaratık olarak ayırır. Ölüm adımında can 0'da
        kesildiğinden yaratık hasarı alt sınırdır. Kurallar game_logic.update_player_intrinsics'ten türetildi."""
        sifirlandi = d2.player_recover == 0
        iht = (d.player_recover <= -14) & sifirlandi
        kaz = (d.player_recover >= 24) & sifirlandi
        top = jnp.maximum(kaz.astype(jnp.int32) + d.player_health - d2.player_health, 0)
        top = jnp.where((d.player_health == 9) & kaz & (top == 1), 0, top)        # can zaten 9 iken iyileşme sayılmaz
        return iht, jnp.where(lav, 0, jnp.maximum(top - iht.astype(jnp.int32), 0))

    def olc(p, B, maske, anahtar):
        """Sabit başlangıçlarda ölçüm. Rastgele akış 2. dersle aynı sıradadır; verilen p ve B değişmez."""
        n = A["OLC_N"]
        kd, ka = jax.random.split(anahtar)
        o, d = dogur(kd, n)
        i0 = lambda x=0: jnp.full(n, x, jnp.int32)
        e0 = dict({k: i0() for k in OLCUM_SAYILARI}, odul=jnp.zeros(n, jnp.float32), ilk_yeme=i0(-1), ilk_icme=i0(-1),
                  olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), lav=jnp.zeros(n, bool))
        g0 = dict(su=jnp.zeros(n, bool), besin=jnp.zeros(n, bool), acil=jnp.zeros(n, bool), su_yas=i0(-1), uyku_seri=i0(), kriz=kriz_bos(n))
        e0.update(maliyet=jnp.zeros(n, jnp.float32), uyku_en_uzun=i0())
        ort0 = dict(eski=jnp.zeros(3, jnp.float32), yeni=jnp.zeros(21, jnp.float32))

        def adim(c):
            t, d, o, gc, canli, e, gor, ort, m = c
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))      # Kollar arasında aynı rastgele akış.
            cik, ic, m1 = ileri(p, B, maske, o, gc, m)
            a = jax.random.categorical(k1, cik[0]).astype(jnp.int32)
            o2, d2, x = oyna(k2, d, o, a, n)
            harita = o[:, :1323].reshape(n, 63, 21)
            su_g = harita[..., BlockType.WATER.value].any(1)
            be_g = harita[..., 17 + 1].any(1) | harita[..., BlockType.RIPE_PLANT.value].any(1)
            gor = dict(gor, su=gor["su"] | su_g, besin=gor["besin"] | be_g)
            iht, yar = hasar_ayir(d, d2, x["lav"])
            su_k, be_k = d.player_drink <= 3, d.player_food <= 3
            giris, cozum = su_k & ~gor["acil"], gor["acil"] & ~su_k     # su ≤ 3'e düşüş ve içerek bundan çıkış
            gor["acil"] = su_k
            yas, grup = su_yasi(gor["su_yas"], su_g)
            su_g2 = o2[:, :1323].reshape(n, 63, 21)[..., BlockType.WATER.value].any(1)
            dus = jnp.stack([getattr(d, k["alan"]) <= KRITIK for k in KAYNAKLAR], 1)
            ham_ = lambda q: jnp.stack([getattr(q, k["alan"]) for k in KAYNAKLAR], 1)
            kr, kr_say = kriz_adim(gor["kriz"], ham_(d), ham_(d2), x["olum"], x["sure"], su_yasi(yas, su_g2)[1], x["icme"])
            seri = jnp.where(d.is_sleeping, gor["uyku_seri"] + 1, 0)
            gor.update(su_yas=jnp.where(canli, yas, gor["su_yas"]), uyku_seri=seri, kriz=sec(canli, kr, gor["kriz"]))
            uyanik = ~d.is_sleeping
            i_can, i_be, i_su, i_en = [KAYNAK_ADI.index(q) for q in ("can", "besin", "su", "enerji")]
            yeni_ek = dict({f"su_adim_{g}": grup == i for i, g in enumerate(SU_GRUP)}, **{f"su_dusuk_{g}": (grup == i) & dus[:, i_su] for i, g in enumerate(SU_GRUP)}, **{f"dusuk_{ad}": dus[:, i] for i, ad in enumerate(KAYNAK_ADI)},
                           dusuk_herhangi=dus.any(1), dusuk_coklu=dus.sum(1) >= 2, dusuk_su_besin=dus[:, i_su] & dus[:, i_be], dusuk_su_enerji=dus[:, i_su] & dus[:, i_en],
                           hareketsiz=uyanik & (d.player_position == d2.player_position).all(1), bekle=uyanik & (a == Action.NOOP.value), uyanik=uyanik, **kr_say)
            env0, env1 = d.inventory, d2.inventory
            art = lambda *ad: sum(jnp.maximum(getattr(env1, q) - getattr(env0, q), 0) for q in ad)
            oldu = lambda m0, m1: (m0.mask & ~m1.mask & (m1.health <= 0)).sum(1)
            ol = x["olum"]
            ek = dict(uzunluk=jnp.ones(n, jnp.int32), yeme=x["yeme"], icme=x["icme"], hasar=x["hasar"], dinlenme=x["dinlenme"],
                      hasar_ihtiyac=iht, hasar_yaratik=yar, hasar_uykuda=yar * d.is_sleeping, uyku=d.is_sleeping,
                      susuz=d2.player_drink <= 0, ac=d2.player_food <= 0, yorgun=d2.player_energy <= 0,
                      su_kritik_gorunur=su_k & su_g, su_kritik_gorulmus=su_k & ~su_g & gor["su"], su_kritik_hic=su_k & ~gor["su"],
                      besin_kritik_gorunur=be_k & be_g, besin_kritik_gorulmus=be_k & ~be_g & gor["besin"], besin_kritik_hic=be_k & ~gor["besin"],
                      acil_su=giris, acil_su_cozulen=cozum,
                      odun=art("wood"), tas=art("stone"), komur=art("coal"), demir=art("iron"), elmas=art("diamond"),
                      arac=art("wood_pickaxe", "stone_pickaxe", "iron_pickaxe", "wood_sword", "stone_sword", "iron_sword"),
                      zombi=oldu(d.zombies, d2.zombies), iskelet=oldu(d.skeletons, d2.skeletons),
                      olum_susuz=ol & (d2.player_drink <= 0), olum_ac=ol & (d2.player_food <= 0), olum_yorgun=ol & (d2.player_energy <= 0),
                      olum_son_ihtiyac=ol & iht & (yar == 0), olum_son_yaratik=ol & ~iht & (yar > 0), olum_son_ikisi=ol & iht & (yar > 0),
                      olum_su_gorulmus=ol & (d2.player_drink <= 0) & ~su_g & gor["su"])
            ek.update(yeni_ek)
            u0, u1 = d.is_sleeping, d2.is_sleeping                      # Uyku: 'uyu' eylemi, enerji < 9 iken başlar; uykuda eylem yok sayılır.
            ek.update(uyku_firsati=~u0 & (d.player_energy < 9), uykuya_giris=~u0 & u1, uykuda_olum=ol & (u0 | u1),
                      uyanma_dinc=u0 & ~u1 & ~ol & (d2.player_energy >= 9), uyanma_bolunme=u0 & ~u1 & ~ol & (d2.player_energy < 9))
            ck = canli.astype(jnp.int32)
            ilk = lambda once, olay: jnp.where((once < 0) & olay & canli, t + 1, once)
            e = dict({k: e[k] + (ek[k] * ck).astype(jnp.int32) for k in OLCUM_SAYILARI}, odul=e["odul"] + x["odul"] * ck,
                     ilk_yeme=ilk(e["ilk_yeme"], x["yeme"]), ilk_icme=ilk(e["ilk_icme"], x["icme"]),
                     olum=e["olum"] | (canli & ol), sure=e["sure"] | (canli & x["sure"]), lav=e["lav"] | (canli & x["lav"]),
                     maliyet=e["maliyet"] + maliyet(d2) * ck, uyku_en_uzun=jnp.maximum(e["uyku_en_uzun"], gor["uyku_seri"] * ck))
            ort = {k: ort[k] + (ic[k] * ck[:, None]).sum(0) for k in ort}
            o2, d2, gc2, m2 = sec(canli, (o2, d2, gecici_yap(a, x["fark"]), m1), (o, d, gc, m))
            return t + 1, d2, o2, gc2, canli & ~x["bitti"], e, gor, ort, m2
        c = lax.while_loop(lambda c: (c[0] < A["OLC_T"]) & c[4].any(), adim,
                           (jnp.zeros((), jnp.int32), d, o, jnp.zeros((n, 21), jnp.float32), jnp.ones(n, bool), e0, g0, ort0, durum_bos(p, n)))        # panel başında geçmiş ve kısa bağlam sıfırdır
        gec = c[5]["uzunluk"].sum()
        # Ölçüm sınırında açık kalan kriz penceresi sansürdür.
        kr, acik = c[6]["kriz"], c[6]["kriz"]["acik"] & c[4][:, None]
        c = c[:5] + (dict(c[5], **{f"kriz_{ad}_sansur": c[5][f"kriz_{ad}_sansur"] + acik[:, i] for i, ad in KRIZ_DIGER}, **{f"kriz_su_{g}_sansur": c[5][f"kriz_su_{g}_sansur"] + (acik[:, SU_NO] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)},
                          **{f"kriz_ilk_{g}_sansur": c[5][f"kriz_ilk_{g}_sansur"] + (acik[:, SU_NO] & kr["ilk"] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)}, **{f"kriz_icme_{g}": c[5][f"kriz_icme_{g}"] + (acik[:, SU_NO] & kr["icti"] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)}),) + c[6:]
        return dict(c[5], bitmedi=c[4], uykuda_kesilen=c[1].is_sleeping & (c[4] | c[5]["sure"]), basarim=c[1].achievements), {k: v / gec for k, v in c[7].items()}

    # ── Ders 4H ──
    def dogur_h(k, n, b):
        """Gerçek reset. b = 1 (B ortamı): yalnız su stoku 3 yapılır, veri türü korunur ve ilk gözlem değişen durumdan yeniden üretilir. İç susama sayacı dahil her şey aynı kalır. b = 0 (A): reset aynen."""
        o, s = dogur(k, n)
        s2 = s.replace(player_drink=jnp.where(b, jnp.asarray(B_SU, s.player_drink.dtype), s.player_drink))
        return jnp.where(b, jax.vmap(env.get_obs)(s2).astype(o.dtype), o), s2

    def eski_kayip(p, B, x):
        """KL(q ‖ öğrencinin eski girdideki güncel dağılımı): 17 eylemde toplam, örneklerde ortalama. q sabittir; eski kararın kendi kısa bağlamı kullanılır. Değer ve risk başlığına gradyan gitmez."""
        lp = jax.nn.log_softmax(ag(p, B, ACIK, x["obs"], x["gecici"])[0])
        return (lax.stop_gradient(x["q"]) * (lax.stop_gradient(x["lq"]) - lp)).sum(-1).mean()

    def norm_(t):
        return jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(t)))

    def blok_h(S, E, ay):
        """blok_iz'in aynısı, üç ekle. ay: b (bölüm başlangıcı A/B), yaz (64 yuvaya yazma: 1 özgün, 0 salt okunur), kat (eski karar kaybının katsayısı), sira (her optimizer adımı için bir eski kayıt numarası).
        Oyun, GAE, risk etiketi, kırpma ve Adam 3. dersin işlevleridir; rastgele akış sırası da aynıdır. Eski kayıt PPO oranına, değere veya riske girmez."""
        p, B = S["par"], S["bellek"]
        k, kr, kp = jax.random.split(S["anahtar"], 3)

        def adim(c, k):
            d, o, gc, bol = c
            k1, k2, k3 = jax.random.split(k, 3)
            logit, v, risk, w = ag(p, B, ACIK, o, gc)
            a = jax.random.categorical(k1, logit).astype(jnp.int32)
            lp = jnp.take_along_axis(jax.nn.log_softmax(logit), a[:, None], 1)[:, 0]
            o2, d2, e = oyna(k2, d, o, a, N)
            gc2 = gecici_yap(a, e["fark"])
            v_son = lax.cond(e["sure"].any(), lambda: ag(p, B, ACIK, o2, gc2)[1], lambda: jnp.zeros(N, jnp.float32))
            uz, od, b = bol["uzunluk"] + 1, bol["odul"] + e["odul"], e["bitti"]
            bf = b.astype(jnp.float32)
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")}, obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0))
            say = dict(gecis=jnp.int32(N), bolum=b.sum(), olum=e["olum"].sum(), sure=e["sure"].sum(), yeme=e["yeme"].sum(), icme=e["icme"].sum(), hasar=e["hasar"].sum().astype(jnp.int32), bolum_uzunluk=(uz * b).sum())
            kes = dict(odul=e["odul"].sum(), bolum_odul=(od * bf).sum())
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur_h(k3, N, ay["b"]), (o2, d2)), lambda: (o2, d2))
            bol = dict(uzunluk=jnp.where(b, 0, uz), odul=jnp.where(b, 0., od))
            return (d3, o3, gc2 * (1 - bf)[:, None], bol), (cik, {x: y.astype(jnp.int32) for x, y in say.items()}, kes)

        (d, o, gc, bol), (R, say, kes) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"]), jax.random.split(kr, T))
        v_uc = ag(p, B, ACIK, o, gc)[1]
        av = gae(R, v_uc)
        sonuc, y, gecerli, bilinen = sonuclar(R)
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli)
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            p, ad = c
            j, e = i
            (_, b), g = jax.value_and_grad(kayip, has_aux=True)(p, B, jax.tree_util.tree_map(lambda x: x[j], veri), ACIK)
            ke, ge = jax.value_and_grad(eski_kayip)(p, B, jax.tree_util.tree_map(lambda x: x[e[None]], E))
            n1, n2, ic = norm_(g), norm_(ge), sum((g[q] * ge[q]).sum() for q in g)
            p, ad, norm = adam(p, ad, {q: g[q] + ay["kat"] * ge[q] for q in g})         # tek birleşik gradyan, tek global kırpma, tek Adam adımı
            return (p, ad), dict(b, gradyan=norm, eski_kl=ke, gr_ppo=n1, gr_eski=n2, gr_ic=ic, kirpildi=(norm > A["GRAD"]).astype(jnp.float32))
        sira = jnp.concatenate([jax.random.permutation(q, N * T).reshape(A["MINI"], -1) for q in jax.random.split(kp, A["GECIS"])], 0)
        (p2, ad), og = lax.scan(mini, (p, S["adam"]), (sira, ay["sira"]))
        B2, _ = bellek_yaz(B, R, sonuc, y, bilinen)
        B2 = jax.tree_util.tree_map(lambda q, r: jnp.where(ay["yaz"], q, r), B2, B)
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves((p2, ad))]).all()
        topla = lambda t: jax.tree_util.tree_map(lambda x: x.sum(0), t)
        olcu = dict(say=topla(say), kes=topla(kes), adim=og, guncelleme_normu=norm_({q: p2[q] - p[q] for q in p}), sonlu=sonlu)
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k), olcu, dict({x: R[x] for x in ("obs", "gecici", "a", "lp", "v", "v_son", "odul", "bitti", "olum", "icme")}, av=av, v_uc=v_uc)

    kat_ = lambda k, no: jax.vmap(lambda n: jax.random.fold_in(k, n))(no)
    kat2_ = lambda ks, no: jax.vmap(jax.random.fold_in)(ks, no)

    def eski_oyna(p, B, kd, ke, kc, no):
        """Donuk başlangıç öğrencisi, no'daki her normal A dünyasında tek bölüm. Dünya başına anahtar: sonuç, dünyanın hangi grupta oynatıldığına bağlı değildir.
        İlk PENCERE adımın tam kararı, bölümün tamamının yalnız değer/ödül/son bilgisi tutulur; avantaj bütün yörüngeden hesaplanır. Bölüm sınırında yaşayan dünyada son değer önyüklenir."""
        n, W = no.shape[0], min(PENCERE, A["OLC_T"])
        o, s = jax.vmap(env.reset, in_axes=(0, None))(kat_(kd, no), P)
        d, de, dc = guclu(s), kat_(ke, no), kat_(kc, no)

        def adim(c, t):
            d, o, gc, canli = c
            tt = jnp.full(n, t, jnp.int32)
            logit, v, _, _ = ag(p, B, ACIK, o, gc)
            a = jax.vmap(jax.random.categorical)(kat2_(de, tt), logit).astype(jnp.int32)
            o2, d2, e = oyna_k(kat2_(dc, tt), d, o, a, n)
            gc2 = gecici_yap(a, e["fark"])
            v_son = lax.cond((e["sure"] & canli).any(), lambda: ag(p, B, ACIK, o2, gc2)[1], lambda: jnp.zeros(n, jnp.float32))
            cf = canli.astype(jnp.float32)
            r = dict(v=v * cf, odul=e["odul"] * cf, bitti=e["bitti"] | ~canli, v_son=v_son * e["sure"] * cf)
            return sec(canli, (d2, o2, gc2), (d, o, gc)) + (canli & ~e["bitti"],), r, dict(obs=o, gecici=gc, logit=logit, a=a, aday=canli & ~d.is_sleeping)

        c, (R1, K) = lax.scan(lambda c, t: (lambda q: (q[0], q[1:]))(adim(c, t)), (d, o, jnp.zeros((n, 21), jnp.float32), jnp.ones(n, bool)), jnp.arange(W, dtype=jnp.int32))
        bos = dict(v=jnp.zeros((A["OLC_T"], n), jnp.float32), odul=jnp.zeros((A["OLC_T"], n), jnp.float32), bitti=jnp.ones((A["OLC_T"], n), bool), v_son=jnp.zeros((A["OLC_T"], n), jnp.float32))
        R0 = {q: jnp.concatenate([R1[q], bos[q][W:]], 0) for q in bos}

        def surdur(x):
            t, c, R = x
            c, r, _ = adim(c, t)
            return t + 1, c, {q: R[q].at[t].set(r[q]) for q in R}
        _, c, R = lax.while_loop(lambda x: (x[0] < A["OLC_T"]) & x[1][3].any(), surdur, (jnp.asarray(W, jnp.int32), c, R0))
        v_uc = ag(p, B, ACIK, c[1], c[2])[1] * c[3]
        return dict(K, v=R["v"][:W], av=gae(R, v_uc)[:W], uzunluk=(~R["bitti"]).sum(0) + (~c[3]), kesik=c[3]), dict(R, v_uc=v_uc)

    def eski_olc(p, B, E):
        """Eski 96 girdide özgün dağılımdan uzaklaşma. Yalnız okur."""
        l0, l1 = jax.nn.log_softmax(E["logit"]), jax.nn.log_softmax(ag(p, B, ACIK, E["obs"], E["gecici"])[0])
        kl = (jnp.exp(l0) * (l0 - l1)).sum(-1)
        return dict(kl=kl.mean(), kl_en=kl.max(), eylem=jnp.abs(jnp.exp(l1) - jnp.exp(l0)).mean(0), en_olasi=(l0.argmax(-1) != l1.argmax(-1)).astype(jnp.float32).mean())

    def karar(p, B, o, gc):
        l, v, risk, _ = ag(p, B, ACIK, o, gc)
        return dict(logit=l, lp=jax.nn.log_softmax(l), v=v, risk=risk)

    def olc_h(p, B, maske, anahtar, b):
        """4F'nin ölçümü, dört ekle: b = 1 ise bölüm B başlangıcıyla açılır; ilk kez ölmeden su > 3 olan geçiş (top_ilk); oyunun kendi su içme başarımının ilk geçişi (icme_oyun); ilk karedeki su."""
        n = A["OLC_N"]
        kd, ka = jax.random.split(anahtar)
        o, d = dogur_h(kd, n, b)
        i0 = lambda x=0: jnp.full(n, x, jnp.int32)
        e0 = dict({k: i0() for k in OLCUM_SAYILARI}, odul=jnp.zeros(n, jnp.float32), ilk_yeme=i0(-1), ilk_icme=i0(-1),
                  olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), lav=jnp.zeros(n, bool))
        g0 = dict(su=jnp.zeros(n, bool), besin=jnp.zeros(n, bool), acil=jnp.zeros(n, bool), su_yas=i0(-1), uyku_seri=i0(), kriz=kriz_bos(n))
        e0.update(maliyet=jnp.zeros(n, jnp.float32), uyku_en_uzun=i0(), top_ilk=i0(-1), icme_oyun=i0(-1), ilk_su=d.player_drink)
        ort0 = dict(eski=jnp.zeros(3, jnp.float32), yeni=jnp.zeros(21, jnp.float32))

        def adim(c):
            t, d, o, gc, canli, e, gor, ort, m = c
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))      # Kollar arasında aynı rastgele akış.
            cik, ic, m1 = ileri(p, B, maske, o, gc, m)
            a = jax.random.categorical(k1, cik[0]).astype(jnp.int32)
            o2, d2, x = oyna(k2, d, o, a, n)
            harita = o[:, :1323].reshape(n, 63, 21)
            su_g = harita[..., BlockType.WATER.value].any(1)
            be_g = harita[..., 17 + 1].any(1) | harita[..., BlockType.RIPE_PLANT.value].any(1)
            gor = dict(gor, su=gor["su"] | su_g, besin=gor["besin"] | be_g)
            iht, yar = hasar_ayir(d, d2, x["lav"])
            su_k, be_k = d.player_drink <= 3, d.player_food <= 3
            giris, cozum = su_k & ~gor["acil"], gor["acil"] & ~su_k     # su ≤ 3'e düşüş ve içerek bundan çıkış
            gor["acil"] = su_k
            yas, grup = su_yasi(gor["su_yas"], su_g)
            su_g2 = o2[:, :1323].reshape(n, 63, 21)[..., BlockType.WATER.value].any(1)
            dus = jnp.stack([getattr(d, k["alan"]) <= KRITIK for k in KAYNAKLAR], 1)
            ham_ = lambda q: jnp.stack([getattr(q, k["alan"]) for k in KAYNAKLAR], 1)
            kr, kr_say = kriz_adim(gor["kriz"], ham_(d), ham_(d2), x["olum"], x["sure"], su_yasi(yas, su_g2)[1], x["icme"])
            seri = jnp.where(d.is_sleeping, gor["uyku_seri"] + 1, 0)
            gor.update(su_yas=jnp.where(canli, yas, gor["su_yas"]), uyku_seri=seri, kriz=sec(canli, kr, gor["kriz"]))
            uyanik = ~d.is_sleeping
            i_can, i_be, i_su, i_en = [KAYNAK_ADI.index(q) for q in ("can", "besin", "su", "enerji")]
            yeni_ek = dict({f"su_adim_{g}": grup == i for i, g in enumerate(SU_GRUP)}, **{f"su_dusuk_{g}": (grup == i) & dus[:, i_su] for i, g in enumerate(SU_GRUP)}, **{f"dusuk_{ad}": dus[:, i] for i, ad in enumerate(KAYNAK_ADI)},
                           dusuk_herhangi=dus.any(1), dusuk_coklu=dus.sum(1) >= 2, dusuk_su_besin=dus[:, i_su] & dus[:, i_be], dusuk_su_enerji=dus[:, i_su] & dus[:, i_en],
                           hareketsiz=uyanik & (d.player_position == d2.player_position).all(1), bekle=uyanik & (a == Action.NOOP.value), uyanik=uyanik, **kr_say)
            env0, env1 = d.inventory, d2.inventory
            art = lambda *ad: sum(jnp.maximum(getattr(env1, q) - getattr(env0, q), 0) for q in ad)
            oldu = lambda m0, m1: (m0.mask & ~m1.mask & (m1.health <= 0)).sum(1)
            ol = x["olum"]
            ek = dict(uzunluk=jnp.ones(n, jnp.int32), yeme=x["yeme"], icme=x["icme"], hasar=x["hasar"], dinlenme=x["dinlenme"],
                      hasar_ihtiyac=iht, hasar_yaratik=yar, hasar_uykuda=yar * d.is_sleeping, uyku=d.is_sleeping,
                      susuz=d2.player_drink <= 0, ac=d2.player_food <= 0, yorgun=d2.player_energy <= 0,
                      su_kritik_gorunur=su_k & su_g, su_kritik_gorulmus=su_k & ~su_g & gor["su"], su_kritik_hic=su_k & ~gor["su"],
                      besin_kritik_gorunur=be_k & be_g, besin_kritik_gorulmus=be_k & ~be_g & gor["besin"], besin_kritik_hic=be_k & ~gor["besin"],
                      acil_su=giris, acil_su_cozulen=cozum,
                      odun=art("wood"), tas=art("stone"), komur=art("coal"), demir=art("iron"), elmas=art("diamond"),
                      arac=art("wood_pickaxe", "stone_pickaxe", "iron_pickaxe", "wood_sword", "stone_sword", "iron_sword"),
                      zombi=oldu(d.zombies, d2.zombies), iskelet=oldu(d.skeletons, d2.skeletons),
                      olum_susuz=ol & (d2.player_drink <= 0), olum_ac=ol & (d2.player_food <= 0), olum_yorgun=ol & (d2.player_energy <= 0),
                      olum_son_ihtiyac=ol & iht & (yar == 0), olum_son_yaratik=ol & ~iht & (yar > 0), olum_son_ikisi=ol & iht & (yar > 0),
                      olum_su_gorulmus=ol & (d2.player_drink <= 0) & ~su_g & gor["su"])
            ek.update(yeni_ek)
            u0, u1 = d.is_sleeping, d2.is_sleeping                      # Uyku: 'uyu' eylemi, enerji < 9 iken başlar; uykuda eylem yok sayılır.
            ek.update(uyku_firsati=~u0 & (d.player_energy < 9), uykuya_giris=~u0 & u1, uykuda_olum=ol & (u0 | u1),
                      uyanma_dinc=u0 & ~u1 & ~ol & (d2.player_energy >= 9), uyanma_bolunme=u0 & ~u1 & ~ol & (d2.player_energy < 9))
            ck = canli.astype(jnp.int32)
            ilk = lambda once, olay: jnp.where((once < 0) & olay & canli, t + 1, once)
            e = dict({k: e[k] + (ek[k] * ck).astype(jnp.int32) for k in OLCUM_SAYILARI}, odul=e["odul"] + x["odul"] * ck,
                     ilk_yeme=ilk(e["ilk_yeme"], x["yeme"]), ilk_icme=ilk(e["ilk_icme"], x["icme"]), top_ilk=ilk(e["top_ilk"], ~ol & (d2.player_drink > KRITIK)), icme_oyun=ilk(e["icme_oyun"], d2.achievements[:, Achievement.COLLECT_DRINK.value]), ilk_su=e["ilk_su"],
                     olum=e["olum"] | (canli & ol), sure=e["sure"] | (canli & x["sure"]), lav=e["lav"] | (canli & x["lav"]),
                     maliyet=e["maliyet"] + maliyet(d2) * ck, uyku_en_uzun=jnp.maximum(e["uyku_en_uzun"], gor["uyku_seri"] * ck))
            ort = {k: ort[k] + (ic[k] * ck[:, None]).sum(0) for k in ort}
            o2, d2, gc2, m2 = sec(canli, (o2, d2, gecici_yap(a, x["fark"]), m1), (o, d, gc, m))
            return t + 1, d2, o2, gc2, canli & ~x["bitti"], e, gor, ort, m2
        c = lax.while_loop(lambda c: (c[0] < A["OLC_T"]) & c[4].any(), adim,
                           (jnp.zeros((), jnp.int32), d, o, jnp.zeros((n, 21), jnp.float32), jnp.ones(n, bool), e0, g0, ort0, durum_bos(p, n)))        # panel başında geçmiş ve kısa bağlam sıfırdır
        gec = c[5]["uzunluk"].sum()
        # Ölçüm sınırında açık kalan kriz penceresi sansürdür.
        kr, acik = c[6]["kriz"], c[6]["kriz"]["acik"] & c[4][:, None]
        c = c[:5] + (dict(c[5], **{f"kriz_{ad}_sansur": c[5][f"kriz_{ad}_sansur"] + acik[:, i] for i, ad in KRIZ_DIGER}, **{f"kriz_su_{g}_sansur": c[5][f"kriz_su_{g}_sansur"] + (acik[:, SU_NO] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)},
                          **{f"kriz_ilk_{g}_sansur": c[5][f"kriz_ilk_{g}_sansur"] + (acik[:, SU_NO] & kr["ilk"] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)}, **{f"kriz_icme_{g}": c[5][f"kriz_icme_{g}"] + (acik[:, SU_NO] & kr["icti"] & (kr["grup"] == i)) for i, g in enumerate(SU_GRUP)}),) + c[6:]
        return dict(c[5], bitmedi=c[4], uykuda_kesilen=c[1].is_sleeping & (c[4] | c[5]["sure"]), basarim=c[1].achievements), {k: v / gec for k, v in c[7].items()}

    ilk_par_no = 6006
    par0 = jax.tree_util.tree_map(jnp.asarray, ilk_par(ilk_par_no))
    return SimpleNamespace(
        jax=jax, jnp=jnp, env=env, P=P, A=A, eski_oku=eski_oku, oyna=oyna, oyna_k=oyna_k, guclu=guclu, sec=sec, kayip=kayip, eski_kayip=eski_kayip, adam=adam, su_blok=int(BlockType.WATER.value), icme_no=int(Achievement.COLLECT_DRINK.value),
        par0=par0, sablon=lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no)), ilk=lambda: jax.jit(ilk_durum)(par0, jax.random.PRNGKey(ilk_par_no)),
        dogur=dogur, dogur_ham=dogur_h, dogur_h=jax.jit(dogur_h, static_argnums=1), kat=kat_, blok_iz=jax.jit(blok_iz), blok_h=jax.jit(blok_h), eski_oyna=jax.jit(eski_oyna), eski_olc=jax.jit(eski_olc), karar=jax.jit(karar), olc=jax.jit(olc), olc_h=jax.jit(olc_h))


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


# ═════════════ 5 · Ders 4H yapılandırması: ölçümden önce kaydedilir ═════════════
DERS = "Ders4H"
SONUC_SEMA, DEVAM_SEMA, AG_SEMA = "dibekgoz-006b-4H/1", "dibekgoz-006b-4H-devam/1", "dibekgoz-006b-4H-ag/1"     # ana kayıt şemasından bilerek farklı: ana kayıt sanılamaz
ESKI_DERSLER = ("Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E", "Ders4F")     # yalnız okunur. 4G beklemededir, kaynak değildir; okunmaz ve yazılmaz.
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618,
    resmi=dict(eski=dict(odul=17.54, yasam=505.3), yeni=dict(odul=17.30, yasam=493.6)))       # yuvarlak ortalamalar yalnız gösterim; denetim dünya kayıtlarıyladır
DERS4F = dict(deney="289be4a5378d", tamam="1bd791698539d975d00fac9eb987a5a0c5ef2f5885f131155bdb4dfa51656777", kod="e0b671eee9d005065665a8b32c7872446d16f7e465ecb3d4274a6c39dba9ea80",
              ortam=dict(jax="0.11.1", jaxlib="0.11.1", flax="0.11.2", craftax="1.7.0", aygit="Tesla T4"))
B_SU, PENCERE = 3, 128                                    # B'de her bölüm başındaki su; toparlanma ve eski karar penceresi (geçiş)
OGRENEN = ("P", "K", "S", "T")
KOLLAR = ("F",) + OGRENEN
KOL_ADI = dict(F="donmuş kaynak öğrenci", P="yalnız olağan B PPO", K="B PPO + kendi eski karar dağılımı (birincil aday)", S="B PPO + avantajla düzeltilmiş eski hedef", T="B PPO + yanlış duruma bağlanmış eski dağılım (içerik kontrolü)")
ORTAMLAR = ("A", "B")
ORTAM_ADI = dict(A="normal Craftax Classic", B="her bölüm su 3 ile başlar")
PLAN = dict(
    AKIS=4, GUNCELLEME=64, KAYIT=8,                       # bağımsız oyun ve eğitim akışı; kol başına PPO güncellemesi; devam kaydı aralığı
    PARTI=4,                                              # akış ve ortam başına 64'lük değerlendirme partisi (256 dünya)
    ESKI=96, ESKI_EN_COK=192, SUNUM=8,                    # eski karar kaydı; bakılabilecek en çok dünya; güncelleme başına sunum
    KATSAYI=.05, DUZELTME=.5, KIRP_Z=2., STD_ALT=1e-6,    # önceden seçildi, sonuçtan sonra ayarlanmaz
    SONDA=256, BOOT=20000)
OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
# Önceki derslerde kullanılmış dünya anahtarları: yalnız çakışma denetimi içindir.
ESKI_PANEL = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2, 9042011: 8, 9042012: 4, 9042029: 2, 9043011: 8, 9043012: 4, 9043029: 2, 9044011: 8, 9044021: 4, 9044022: 4, 9044023: 4, 9044049: 2,
              9045011: 8, 9045021: 4, 9045022: 4, 9045023: 4, 9045049: 2, 9046049: 2, **{9046100 + 10 * r + 3: 2 for r in range(1, 5)}, **{9046100 + 10 * r + 4: 4 for r in range(1, 5)}}
ESKI_EGITIM = (904201, 904301, 9042013, 9042014, 9043013, 9043014, 9044013, 9044031, 9044032, 9044033, 9045013, 9045031, 9045032, 9045033, 9046031, 9046032, *(9046100 + 10 * r + i for r in range(1, 5) for i in (1, 5, 6)))
ANAHTAR_SURUMU, ANALIZ_TOHUMU = "4H-v1", 9048047
AMACLAR = ("egitim", "eski-dunya", "eski-eylem", "eski-cevre", "eski-secim", "deste", "yanlis-es", "panel-A", "panel-B", "prova-ppo", "prova-B", "prova-panel", "prova-eski")
TUM_ACIK = (1., 1., 1., 1., 0.)                           # 3. ders ölçümünün maskesi: eski alarm, eski izler, 64 yuva açık; ek yol ve geçmiş izi bu ağda yok

# Toleranslar ölçümden önce sabittir ve 4F'ninkilerdir. Aynı derlenmiş çizgede aynı girdiyle fark tam sıfır olmalıdır.
TOL, LP_TOL, AV_TOL = 1e-4, 1e-3, 1e-3                    # ayrı derlemede ağırlık ve gözlem; log olasılık ve logit; bağımsız GAE
EYLEM_SAPMA = 2                                           # ayrı derlenmiş aynı oyunun 64 dünyadan ayrılabileceği en çok dünya
RESMI_ODUL, RESMI_YASAM = 1., 100.                        # 3. ders ve 4F'nin resmî tekrar toleransı
SIFIR = 1e-12
T3_95, T3_99 = 3.182446305284263, 5.840909309733355       # t(3), iki taraflı %95 ve %99

# Birincil beş kıyas: (ad, ortam, ölçü, X, Y, marj, nokta koşulu). Sıra ve marjlar sonuçlardan önce kilitlidir.
BIRINCIL = (("B: K−F toparlanma", "B", "toparlanma", "K", "F", 0., .03), ("A: K−F ödül", "A", "odul", "K", "F", -.20, None), ("B: K−P toparlanma", "B", "toparlanma", "K", "P", -.03, None),
            ("A: K−P ödül", "A", "odul", "K", "P", 0., None), ("A: K−S ödül", "A", "odul", "K", "S", 0., None))
CIFTLER = (("K", "F"), ("K", "P"), ("K", "S"), ("K", "T"), ("P", "F"), ("S", "P"))
ZARAR_YASAM = -20.
KURAL = dict(
    soru="Kendi eski kararlarını sınırlı sayıda yeniden çalışması, susuz başlanan dünyalarda (B) öğrenirken normal oyundaki (A) eski becerileri koruyor mu?",
    sinir="Yalnız beceri korumasını sınar. Yön belleğini, yeni sinir yolu gereksinimini veya hipokampüsün bütün işlevlerini çözmez.",
    B="Gerçek reset sonrası yalnız su stoku 3 yapılır, veri türü korunur, ilk gözlem değişen durumdan yeniden üretilir. İç susama sayacı ve diğer her şey aynıdır. İlk doğum ve otomatik yeniden doğum aynı işlevdir. Mod etiketi yoktur. Doğal susuzluk krizinden farklı, yapay bir başlangıçtır.",
    akis="Dört akış da aynı 3. ders öğrencisinden başlar: dört ayrı köken değildir. Ağırlık, Adam momentleri ve sayaçları, 64 yuva kaynaktandır. Yalnız bölüm durumu, bölüm sayaçları, kısa bağlam ve dünya anahtarı yenilenir.",
    anahtar="Kök = SHA-256('4H-v1|amaç|akis=r') ilk 64 biti. Amaçlar ayrı alanlardır. Dört kol aynı akışta aynı başlangıç dünyalarını, aynı anahtar şemasını ve aynı eski örnek sırasını alır; politika ayrışınca oyun da ayrışır.",
    yuva="64 yuva bütün kollarda kaynak içeriğiyle salt okunurdur; olağan okuma açıktır. Bu deneysel bir kısıttır: 3. dersin olağan eğitiminde yuvalara yazılırdı.",
    ppo="3. dersin PPO çekirdeği: 64 dünya × 128 adım, 4 mini parti × 2 geçiş = 8 Adam adımı. GAE, indirim, kırpma, öğrenme hızı, entropi, değer ve risk katsayıları değişmez. Ödüle ek yoktur.",
    eski="Akış başına 96 ayrı normal A dünyasında donmuş kaynak birer bölüm oynar. İlk 128 adımın uyanık ve yaşayan kararlarından biri, SHA-256 ile dünya numarasından, sonuca bakmadan eş olasılıkla seçilir. Aday yoksa sıradaki yedek dünya (en çok 192). Avantaj bütün yörüngeden, doğru son maskeleriyle hesaplanır; sonra yörünge bırakılır. 96 karar yalnız RAM'dedir. Bir kayıt bir karardır.",
    sunum="96'lık deste sabit tohumla karıştırılır, bitince yeniden karıştırılır. Güncelleme başına 8 ayrı karar, Adam adımı başına bir karar, 64 güncellemede 512 sunum. Yeni optimizer adımı yoktur.",
    K="q = softmax(eski logit), sıcaklık 1.",
    S="z = kırp((eski avantaj − 96 kaydın ortalaması) / max(standart sapma, 1e-6), −2, 2). Yalnız gerçekleşen eylemin eski logitine 0,5·z eklenir, sonra softmax. Eski politikayı da içeren, sonuç düzeltmeli bir hedeftir.",
    T="q = başka bir kaydın K hedefi. Eş, sabit noktası olmayan bir permütasyondur ve eğitim boyunca değişmez.",
    kayip="PPO kaybı + 0,05 · KL(q ‖ eski girdideki güncel dağılım); eylemlerde toplam, örneklerde ortalama. P'de aynı hesap 0 katsayıyla yapılır. Stop-gradient yalnız hedeflerdedir. Tek birleşik gradyan, aynı global kırpma ve Adam. Eski kayıt PPO oranına, değere veya riske girmez; ortak gövde üzerinden dolaylı etkisi olabilir.",
    silme="Eğitim sonunda 96 kayıt ve hedefler bellekten bırakılır. Değerlendirme ayrı bir süreçte, yalnız öğrenilmiş ağırlık ve ortak kaynak bileşenleriyle (64 yuva, 006A tohumu) yapılır; optimizer yoktur. 64 yuva silinmez. Bütün belleğin silindiği veya belirli bir anının ağırlıklara yerleştiği ileri sürülmez.",
    A_olcu="Birincil A: normal oyunda bölüm başına ödül. Bölüm sınırı 3. dersinki gibi 2.048 geçiştir.",
    B_olcu="Birincil B: ilk 128 geçişte, ölmeden su > 3 olması; dünya başına tek ikili sonuç. Aynı geçişte ölüm başarısızlıktır. Erken ölüm ve süre sınırı paydada kalır. Yeniden doğuş sayılmaz.",
    icme="İlk su içme, oyunun kendi başarım kaydından (COLLECT_DRINK) okunur. Süre özeti 128 ile sınırlı ortalamadır: içmeyen dünya 128 sayılır, dışlanmaz.",
    kriz="A'da doğal su krizleri 4F tanımıyladır: su > 3'ten ≤ 3'e iner, 32 adımda sonuç. Gruplar ikincildir; yön bilgisinin kullanıldığı sonucu çıkarılmaz. B'nin başlangıcı bu sayaca girmez.",
    ortam_siniri="Ayrı derlenen iki program ~1e-6 fark üretebilir; bu yüzden özgün çekirdekle karşılaştırma toleranslıdır, aynı programdaki karşılaştırmalar tam eşittir. Ön kontrolde aygıtın aynı eğitim çağrısını birebir yinelemediği görülürse o karşılaştırmalarda tam sayılar birebir, ondalıklar 1e-4 içinde istenir ve bu yazılır.")
HIPOTEZLER = dict(
    birincil=[dict(ad=a, ortam=o, olcu=m, X=x, Y=y, marj=g, nokta=n) for a, o, m, x, y, g, n in BIRINCIL],
    marj="Marjlar pilot için araştırma tercihidir.",
    istatistik="Eşli dünya farkı, dört akışa eşit ağırlık. 20.000 yeniden örnekleme: önce akış, sonra seçilen akışta eşli dünyalar, geri koyarak. Her ölçüde %95; birincil beşte Bonferroni ile iki taraflı %99; dört akış farkından t(3) %99; sırayla bir akışı çıkarma.",
    destek="İki %99 alt sınır da marjın üstünde ve her tek akış çıkarmasında ortalama marjın üstünde. Birinci kıyasta ayrıca genel ortalama ≥ +3 yüzde puan. Aksi hâlde belirsiz; iki üst sınır marjın altındaysa 'marjın altında' yazılır. Belirsizlik eşitlik veya başarısızlık değildir.",
    yorum=["İlk üçü desteklenirse: yeni uyumla birlikte eski performans korunmuş olabilir.", "4 desteklenmeden K'nın olağan PPO'ya koruma üstünlüğü söylenmez.", "5 desteklenmeden K'nın sonuç düzeltmeli tekrarı geçtiği söylenmez.",
           "P'nin A ödül kaybı (P−F'nin %95 bootstrap ve t üst sınırları < 0) gösterilmediyse 'unutma önlendi' denmez.", "T'nin kötüleşmesi tek başına başarı değildir."],
    zarar="A veya B'de K−F yaşam farkının %95 üst sınırı (bootstrap veya t) −20 adımın altındaysa zarar uyarısı verilir ve olumlu genel öneri durur. Uyarı yokluğu zarar yokluğu değildir.",
    sinir="Dört akışla küçük etkiler belirsiz kalır. Hiçbir sonuçta ana öğrenciye terfi yoktur; sonraki ders başlatılmaz.")


def kok_ozeti(amac, akis):
    if amac not in AMACLAR:
        raise DersHatasi("Bilinmeyen anahtar amacı.")
    return hashlib.sha256(f"{ANAHTAR_SURUMU}|{amac}|akis={int(akis)}".encode()).digest()[:8]


def anahtar_plani(plan):
    """Bütün kök anahtarlar. İkisi aynıysa veya eski derslerin PRNGKey(tohum) biçimine düşerse deney başlamaz."""
    y = {}
    for amac in AMACLAR:
        for r in ((0,) if amac.startswith("prova") else range(1, plan["AKIS"] + 1)):
            h = kok_ozeti(amac, r).hex()
            if h in y or h.startswith("00000000"):
                raise DersHatasi(f"Anahtar çakışması: {amac}/{r}.")
            y[h] = f"{amac}/{r}"
    return y


def anahtar(M, amac, akis):
    return M.jnp.asarray(np.frombuffer(kok_ozeti(amac, akis), ">u4").astype(np.uint32))


def tohumlu(amac, akis):
    return np.random.default_rng(int.from_bytes(kok_ozeti(amac, akis), "big"))


def kimlik_kur(A, plan, kaynak, ders4f):
    y = dict(sema=SONUC_SEMA, kaynak=kaynak, ders4f=ders4f, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, kural=KURAL, hipotezler=HIPOTEZLER, kollar=KOL_ADI, ortamlar=ORTAM_ADI, ciftler=[list(c) for c in CIFTLER],
             anahtar=dict(surum=ANAHTAR_SURUMU, amaclar=list(AMACLAR), analiz=ANALIZ_TOHUMU, kokler=anahtar_plani(plan)), eski_paneller={str(k): v for k, v in ESKI_PANEL.items()}, eski_egitim=list(ESKI_EGITIM), resmi=OLCUM_SETLERI, maske=list(TUM_ACIK),
             esikler=dict(B_SU=B_SU, PENCERE=PENCERE, KRITIK=KRITIK, KRIZ_PENCERE=KRIZ_PENCERE, TOL=TOL, LP_TOL=LP_TOL, AV_TOL=AV_TOL, EYLEM_SAPMA=EYLEM_SAPMA, RESMI=[RESMI_ODUL, RESMI_YASAM], ZARAR_YASAM=ZARAR_YASAM, SIFIR=SIFIR, T3=[T3_95, T3_99]))
    y = json.loads(json.dumps(y, sort_keys=True, ensure_ascii=False))
    return hashlib.sha256(json.dumps(y, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12], y


def yeni_deneyim(A, plan):
    """Kol başına yeni geçiş, toplam yeni geçiş, yeniden sunum."""
    b = A["N"] * A["T"] * plan["GUNCELLEME"]
    return dict(kol_basina=b, toplam=b * plan["AKIS"] * len(OGRENEN), yeniden_sunum=plan["SUNUM"] * plan["GUNCELLEME"] * plan["AKIS"] * len(OGRENEN))


def agac_ozeti(x):
    """Bir durum ağacının ada, türe, şekle ve bütün baytlara bağlı özeti."""
    h = hashlib.sha256()
    for k, v in sorted(duzle(x).items()):
        h.update(k.encode()); h.update(ozet256(np.asarray(v)).encode())
    return h.hexdigest()


def ozet_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ═════════════ 6 · Kaynaklar: yalnız okunur ═════════════
class Kaynak:
    """Ana öğrenci, eski dersler ve gerçek 4F koşusu. Hiçbirine yazılmaz; hepsi başta ve sonda SHA-256 ile karşılaştırılır."""
    def __init__(self, kok, kaynak, ders4f, A):
        self.kok, self.bek4f = Path(kok), ders4f
        self.iz, self.eski_iz = self.izle(), self.eski_izle()
        ham = self._oku(self.kok / "ders_0003.npz", kaynak["npz"], "3. ders sonu öğrencisi")
        self._oku(self.kok / "son.npz", kaynak["npz"], "ana kayıt; farklıysa yeni veya çelişen bir öğrenci olabilir")
        self.duz, m, self.tohum = ac(ham)
        D = m["ders"]
        kim = agirlik_id({k[4:]: v for k, v in self.duz.items() if k.startswith("par/")})
        olcu = dict(ders=D["no"], durum=D["durum"], agirlik=kim, meta_agirlik=m["son_agirlik"], guncelleme=m["toplam"]["guncelleme"], gecis=m["toplam"]["gecis"], adam=int(self.duz["adam/t"]),
                    parametre=int(sum(v.size for k, v in self.duz.items() if k.startswith("par/"))))
        bek = dict(ders=kaynak["ders"], durum="bitti", agirlik=kaynak["agirlik"], meta_agirlik=kaynak["agirlik"], guncelleme=kaynak["guncelleme"], gecis=kaynak["gecis"], adam=kaynak["adam"], parametre=kaynak["parametre"])
        yanlis = [k for k in bek if olcu[k] != bek[k]] + ([] if m["ayar"] == A else ["ayar"]) + [k for k, v in self.duz.items() if v.dtype.kind == "f" and not np.isfinite(v).all()]
        if yanlis:
            raise BozukKayit("Kaynak öğrenci beklenen 3. ders sonu değil: " + ", ".join(yanlis) + ". Deney başlatılmadı.")
        if any(k.split("/")[1] in ("yz_w", *YOL_PAR) for k in self.duz if k.startswith("par/")):
            raise BozukKayit("Kaynakta 3. derste olmayan bir sinir yolu var.")
        self.olcu, self.resmi = olcu, D["olcumler"]["son"]
        self.ders4f_dogrula()

    def _oku(self, yol, beklenen, ne):
        yol = Path(yol)
        if not yol.is_file():
            raise BozukKayit(f"{yol} bulunamadı ({ne}). Doğru Drive hesabını bağla. Rastgele başlangıç veya yeniden eğitim yapılmadı.")
        ham = yol.read_bytes()
        if hashlib.sha256(ham).hexdigest() != beklenen:
            raise BozukKayit(f"{yol.name} beklenen SHA-256 değerini taşımıyor ({ne}). Deney başlatılmadı, dosyaya dokunulmadı.")
        return ham

    def ders4f_dogrula(self):
        """Kodun ve T4 sürelerinin geldiği gerçek 4F koşusu. 4F'nin öğrendiği hiçbir ağırlık kullanılmaz."""
        b, d = self.bek4f, self.kok / "Ders4F" / self.bek4f["deney"]
        z = json.loads(self._oku(d / "TAMAM.json", b["tamam"], "4F tamamlandı kaydı").decode("utf-8"))
        if hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"] or z["veri"]["deney"] != b["deney"]:
            raise BozukKayit("4F TAMAM.json iç zarfı veya deney kimliği uyuşmuyor.")
        self._oku(d / "Dibekgoz_006B_Ders4F_T4.py", b["kod"], "4F'nin yürüyen kaynağı; teslim edilen dosyayla aynı olmalı")

    def ogrenci(self, M):
        """Tam öğrenci kaydı: ağırlık, Adam, 64 yuva ve 3. dersin kendi oyun durumu. Alan, şekil ve tür uyuşmazsa sıfırlama yapılmaz."""
        s = M.sablon()
        b = duzle(s)
        if set(b) != set(self.duz) or any(tuple(v.shape) != self.duz[k].shape or np.dtype(v.dtype) != self.duz[k].dtype for k, v in b.items()):
            raise BozukKayit("Kaynak kaydın alanları bu ağınkiyle uyuşmuyor. Sıfırlama yapılmadı.")
        K = topla(s, self.duz, M.jnp.asarray)
        if agirlik_id(K["par"]) != self.olcu["agirlik"] or int(K["adam"]["t"]) != self.olcu["adam"]:
            raise BozukKayit("Kaynak öğrenci cihaza taşınırken değişti.")
        return K

    def izle(self):
        return {p.name: ozet_dosya(p) for p in sorted(self.kok.glob("*")) if p.is_file() and p.suffix in (".npz", ".json") and p.name.startswith(("son", "onceki", "ders_"))}

    def eski_izle(self):
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in ESKI_DERSLER for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self, tam=True):
        if self.izle() != self.iz or (tam and self.eski_izle() != self.eski_iz):
            raise Cakisma("Drive'daki ana kayıt, ders arşivleri veya 4A–4F klasörleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


# ═════════════ 7 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900


class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4H/<deney>/ altına gider."""
    def __init__(self, kok, deney, makine=None):
        self.ust = Path(kok).resolve() / DERS
        self.yol = self.ust / deney
        self.kimlik = uuid.uuid4().hex
        self.makine = makine or makine_kimligi()
        self.acik = False

    def hedef(self, ad):
        p = self.yol / ad
        if Path(ad).name != ad or p.resolve().parent != self.yol.resolve() or self.yol.resolve().parent != self.ust:
            raise DersHatasi(f"İzin verilmeyen yazma yolu: {ad}")
        return p

    def _ham_yaz(self, ad, ham):
        p = self.hedef(ad)
        g = p.with_name(f".{p.name}.{uuid.uuid4().hex}.gecici")
        try:
            with open(g, "wb") as f:
                f.write(ham); f.flush(); os.fsync(f.fileno())
            if g.read_bytes() != ham:
                raise BozukKayit(f"{ad} geri okumada farklı çıktı.")
            os.replace(g, p)
        finally:
            if g.exists():
                g.unlink()

    def oturum_ac(self, zorla=False):
        self.yol.mkdir(parents=True, exist_ok=True)
        p = self.yol / "oturum.json"
        if p.is_file():
            try:
                o = json.loads(p.read_text("utf-8"))
            except ValueError:
                o = {}
            yas = time.time() - o.get("zaman", 0)
            if o.get("acik") and o.get("makine") != self.makine and yas < OTURUM_SINIRI and not zorla:
                raise Cakisma(f"Bu deney {yas / 60:.0f} dk önce başka bir oturumda ilerliyordu. O oturum kapandıysa "
                              f"{(OTURUM_SINIRI - yas) / 60:.0f} dk sonra aynı hücreyi yeniden çalıştır.")
        self.acik = True
        self._nabiz()

    def _nabiz(self):
        self._ham_yaz("oturum.json", json.dumps(dict(kimlik=self.kimlik, makine=self.makine, zaman=time.time(), acik=self.acik)).encode())

    def yaz(self, ad, ham):
        if not self.acik:
            raise DersHatasi("Oturum açılmadan yazma denendi.")
        try:
            o = json.loads((self.yol / "oturum.json").read_text("utf-8"))
        except (OSError, ValueError):
            raise Cakisma("Oturum dosyası okunamadı. Yazma durduruldu.") from None
        if o["kimlik"] != self.kimlik:
            raise Cakisma("Başka bir oturum bu deneyi devraldı. Bu oturum yazmayı bıraktı.")
        self._ham_yaz(ad, ham)
        if self.hedef(ad).read_bytes() != ham:
            raise BozukKayit(f"{ad} son yazım sonrası doğrulanamadı.")
        self._nabiz()

    def kapat(self):
        if self.acik:
            self.acik = False
            try:
                if json.loads((self.yol / "oturum.json").read_text("utf-8"))["kimlik"] == self.kimlik:
                    self._nabiz()
            except (OSError, ValueError):
                pass

    # ── Özetli JSON: bozulma sessiz kalmaz ──
    def json_yaz(self, ad, veri, yedekle=False):
        m = json.dumps(veri, ensure_ascii=False, sort_keys=True, allow_nan=False)
        ham = json.dumps(dict(sha256=hashlib.sha256(m.encode()).hexdigest(), veri=veri), ensure_ascii=False, sort_keys=True).encode()
        if yedekle and (self.yol / ad).is_file():
            self.yaz(ad.replace(".json", "_onceki.json"), (self.yol / ad).read_bytes())
        self.yaz(ad, ham)

    def json_oku(self, ad):
        try:
            z = json.loads((self.yol / ad).read_text("utf-8"))
            if hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"]:
                raise ValueError
            return z["veri"]
        except (ValueError, KeyError, TypeError):
            raise BozukKayit(f"{ad} bozuk.") from None


def makine_kimligi():
    """Aynı Colab makinesinde çekirdek yeniden başlarsa 15 dakika beklemek gerekmesin."""
    try:
        return hashlib.sha256((Path("/proc/sys/kernel/random/boot_id").read_text() + os.uname().nodename).encode()).hexdigest()[:16]
    except OSError:
        return uuid.uuid4().hex[:16]


# ═════════════ 8 · Ölçüm yardımcıları: 4F'den aynen ═════════════
OLCUM_SAYILARI = (
    "uzunluk", "yeme", "icme", "hasar", "dinlenme", "hasar_ihtiyac", "hasar_yaratik", "hasar_uykuda", "uyku", "susuz", "ac", "yorgun",
    "su_kritik_gorunur", "su_kritik_gorulmus", "su_kritik_hic", "besin_kritik_gorunur", "besin_kritik_gorulmus", "besin_kritik_hic",
    "acil_su", "acil_su_cozulen", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "iskelet",
    "olum_susuz", "olum_ac", "olum_yorgun", "olum_son_ihtiyac", "olum_son_yaratik", "olum_son_ikisi", "olum_su_gorulmus",
    "uyku_firsati", "uykuya_giris", "uykuda_olum", "uyanma_dinc", "uyanma_bolunme") + EK_SAYILAR
BASARIMLAR = ("odun toplama", "masa kurma", "inek yeme", "fidan toplama", "su içme", "tahta kazma", "tahta kılıç", "fidan dikme",
              "zombi yenme", "taş toplama", "taş koyma", "bitki yeme", "iskelet yenme", "taş kazma", "taş kılıç", "uyanma",
              "fırın kurma", "kömür toplama", "demir toplama", "elmas toplama", "demir kazma", "demir kılıç")


log_yumusak = lambda x: x - x.max(-1, keepdims=True) - np.log(np.exp(x - x.max(-1, keepdims=True)).sum(-1, keepdims=True))


def basarim_matrisi(h):
    return (np.array(h["basarim_bit"])[:, None] >> np.arange(BASARIM_SAYISI)) & 1


def parti_olc(M, par, bellek, maske, no, parti):
    """64 dünyalık bir parti. no=None: 3. dersin resmî anahtarı aynen kullanılır."""
    jax, jnp = M.jax, M.jnp
    k = jax.random.PRNGKey(no) if parti is None else jax.random.fold_in(jax.random.PRNGKey(no), parti)
    e, ort = jax.device_get(M.olc(par, bellek, jnp.array(maske, jnp.float32), k))
    ham = {q: (np.round(np.asarray(v, float), 3) if q == "odul" else np.round(np.asarray(v, float), 5) if q == "maliyet" else np.asarray(v).astype(int)).tolist() for q, v in e.items() if q != "basarim"}
    n = len(ham["uzunluk"])
    ham["dunya_no"] = [(parti or 0) * n + i for i in range(n)]      # eksik, yinelenen veya yer değiştirmiş parti yakalansın
    b = np.asarray(e["basarim"])
    ham["basarim"] = b.sum(1).astype(int).tolist()
    ham["basarim_bit"] = (b.astype(np.int64) << np.arange(b.shape[1])).sum(1).tolist()
    return ham, np.asarray(ort["yeni"], float)


def oran(a, b):
    return round(float(a) / float(b), 4) if b else None


def tr(x, n=2):
    return "ölçülmedi" if x is None else f"{x:.{n}f}".replace(".", ",")


def yz(x):
    return "ölçülmedi" if x is None else f"%{100 * x:.1f}".replace(".", ",")


def bil(x):
    """Küçük değerler bilimsel gösterimle."""
    return "ölçülemedi" if x is None else "0" if x == 0 else f"{x:.2e}".replace(".", ",")


def ar_(a, n=1):
    return "[ölçülemedi]" if a is None else f"[{tr(a[0], n)}; {tr(a[1], n)}]"


def ana_bellek():
    try:
        import resource
        return f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20:.1f} GB"
    except Exception:
        return "ölçülmedi"


def vram(jax):
    try:
        return f"{jax.devices()[0].memory_stats()['peak_bytes_in_use'] / 2**30:.2f} GB"
    except Exception:
        return "ölçülmedi"


def duzgun(x):
    """JSON gösterimi için 10 ondalık. Kararlar bundan önce, yuvarlanmamış değerlerle verilir; bu adım yalnız dosyayı bire bir yeniden üretilebilir kılar."""
    if isinstance(x, dict):
        return {k: duzgun(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [duzgun(v) for v in x]
    return round(x, 10) if isinstance(x, float) and abs(x) > 1e-4 else x


def gae_bagimsiz(R, v_uc, gamma, lam):
    """PPO avantajının NumPy ile bağımsız hesabı. Ölümde gelecek 0; süre sınırında v_son; yaşayan blok sonunda uç değer; bölüm sınırından avantaj sızmaz."""
    r, v, b, vs = [np.asarray(R[k], np.float64) for k in ("odul", "v", "bitti", "v_son")]
    T, av, son = len(r), np.zeros_like(r), np.zeros(r.shape[1])
    for t in range(T - 1, -1, -1):
        ileri = np.asarray(v_uc, np.float64) if t == T - 1 else v[t + 1]
        delta = r[t] + gamma * (ileri * (1 - b[t]) + vs[t]) - v[t]
        son = delta + gamma * lam * (1 - b[t]) * son
        av[t] = son
    return av


def agac_farki(x, y):
    """(tam sayılar aynı mı, en büyük kayan nokta farkı)"""
    a, b, tam, en = duzle(x), duzle(y), True, 0.
    if set(a) != set(b):
        return False, float("inf")
    for k in a:
        p, q = np.asarray(a[k]), np.asarray(b[k])
        if p.dtype != q.dtype or p.shape != q.shape or not np.isfinite(p).all() or not np.isfinite(q).all():
            return False, float("inf")
        if p.dtype.kind == "f":
            en = max(en, float(np.abs(p - q).max()) if p.size else 0.)
        else:
            tam &= np.array_equal(p, q)
    return bool(tam), en


# ═════════════ 9 · Öğrencinin kendi eski kararları: 96 kayıt, yalnız RAM'de ═════════════
def logsoftmax(l):
    l = np.asarray(l, np.float64)
    l = l - l.max(-1, keepdims=True)
    return l - np.log(np.exp(l).sum(-1, keepdims=True))


def kl_ort(lp, lq):
    """Ortalama KL(p ‖ q), log olasılıklardan."""
    return float((np.exp(lp) * (lp - lq)).sum(-1).mean())


def eski_adim_sec(aday, kok, dunya):
    """aday[t]: uyanık ve yaşayan kararlar. Sonuç, avantaj veya eylem görülmez. Aday yoksa None."""
    t = np.flatnonzero(aday)
    if not len(t):
        return None
    return int(t[int.from_bytes(hashlib.sha256(kok + int(dunya).to_bytes(8, "big")).digest()[:8], "big") % len(t)])


def eski_topla(M, K, r, plan, oyna=None, amac=("eski-dunya", "eski-eylem", "eski-cevre", "eski-secim")):
    """96 ayrı normal A dünyası, birer bölüm; dünya başına bir karar. Döner: kayıtlar (RAM), özet (diske yazılabilir; ham anı içermez)."""
    jnp, n = M.jnp, plan["ESKI"]
    oyna = oyna or M.eski_oyna
    kok = [anahtar(M, a, r) for a in amac[:3]]
    al, secim, bakilan, gecis, gae_fark, kesik = {}, [], 0, 0, 0., 0
    for bas in range(0, plan["ESKI_EN_COK"], n):
        no = np.arange(bas, bas + n)
        D, R = M.jax.device_get(oyna(K["par"], K["bellek"], *kok, jnp.asarray(no.astype(np.int32))))
        D, R = {k: np.asarray(v) for k, v in D.items()}, {k: np.asarray(v) for k, v in R.items()}
        gae_fark = max(gae_fark, float(np.abs(gae_bagimsiz(R, R["v_uc"], M.A["GAMMA"], M.A["LAM"])[:len(D["av"])] - D["av"]).max()))
        gecis += int(D["uzunluk"].sum()); kesik += int(D["kesik"].sum())
        for i, w in enumerate(no):
            if len(secim) == n:
                break
            bakilan += 1
            t = eski_adim_sec(D["aday"][:, i], kok_ozeti(amac[3], r), w)
            if t is None:
                continue
            secim.append((int(w), t))
            for k in ("obs", "gecici", "logit", "a", "v", "av"):
                al.setdefault(k, []).append(D[k][t, i].copy())
        del D, R                                          # yörünge bırakılır; yalnız 96 karar kalır
        if len(secim) == n:
            break
    if len(secim) != n or len({w for w, _ in secim}) != n:
        raise DersHatasi(f"{r}. akışta {plan['ESKI_EN_COK']} dünyada yalnız {len(secim)} uygun eski karar bulundu.")
    if gae_fark > AV_TOL:
        raise DersHatasi(f"Eski kayıtların avantajı bağımsız GAE hesabıyla uyuşmadı (fark {gae_fark:.1e}).")
    E = {k: np.stack(v) for k, v in al.items()}
    E = dict(E, obs=E["obs"].astype(np.float32), a=E["a"].astype(np.int32), secim=np.array(secim, np.int32))
    y = M.jax.device_get(M.karar(K["par"], K["bellek"], jnp.asarray(E["obs"]), jnp.asarray(E["gecici"])))
    f = dict(logit_farki=float(np.abs(np.asarray(y["logit"]) - E["logit"]).max()), deger_farki=float(np.abs(np.asarray(y["v"]) - E["v"]).max()))
    if max(f.values()) > LP_TOL or not all(np.isfinite(v).all() for v in E.values()):
        raise DersHatasi(f"Eski kararların özgün dağılımı kayıtlı girdilerden yeniden kurulamadı: {f}")
    lp = logsoftmax(E["logit"])
    ozet = dict(kayit=n, bakilan_dunya=bakilan, yedek_dunya=max(0, bakilan - n), oynanan_gecis=gecis, sinirda_kesilen_bolum=kesik, gae_farki=gae_fark, yeniden_kurma=f,
                ayrik_ozet=agac_ozeti({k: E[k] for k in ("obs", "a", "secim", "gecici")}), tam_ozet=agac_ozeti(E),
                sayisal=dict(logit_ort=[float(v) for v in E["logit"].mean(0)], v_ort=float(E["v"].mean()), av_ort=float(E["av"].mean()), av_std=float(E["av"].std())),
                eylem=np.bincount(E["a"], minlength=17).tolist(), entropi=float(-(np.exp(lp) * lp).sum(-1).mean()), adim=dict(en_az=int(E["secim"][:, 1].min()), ortanca=float(np.median(E["secim"][:, 1])), en_cok=int(E["secim"][:, 1].max())))
    return E, ozet


def eski_ayni_mi(a, b):
    """Kesinti sonrası yeniden üretilen 96 kayıt aynı mı? Dünya, adım, eylem, gözlem ve bağlam birebir; kayan noktalı özetler LP_TOL içinde."""
    s, z = a["sayisal"], b["sayisal"]
    d = max(np.abs(np.array(s["logit_ort"]) - np.array(z["logit_ort"])).max(), *(abs(s[k] - z[k]) for k in ("v_ort", "av_ort", "av_std")))
    return a["ayrik_ozet"] == b["ayrik_ozet"] and bool(d <= LP_TOL)


def yanlis_es(n, r):
    """Sabit noktası olmayan permütasyon; akış boyunca değişmez."""
    if n < 2:
        raise DersHatasi("Kendine eşleşmesiz permütasyon için en az iki kayıt gerekir.")
    g = tohumlu("yanlis-es", r)
    while True:
        p = g.permutation(n)
        if (p != np.arange(n)).all():
            return p


def hedefler(E, r, plan):
    """Üç hedef dağılımının log olasılıkları. P, K hedefini sıfır katsayıyla hesaplar."""
    K = logsoftmax(E["logit"])
    av = np.asarray(E["av"], np.float64)
    z = np.clip((av - av.mean()) / max(float(av.std()), plan["STD_ALT"]), -plan["KIRP_Z"], plan["KIRP_Z"])
    l = np.asarray(E["logit"], np.float64).copy()
    l[np.arange(len(l)), E["a"]] += plan["DUZELTME"] * z
    S, es = logsoftmax(l), yanlis_es(len(l), r)
    return dict(P=K, K=K, S=S, T=K[es]), z, es


def hedef_ozeti(H, z, es, E):
    return dict(S_K=kl_ort(H["S"], H["K"]), T_K=kl_ort(H["T"], H["K"]), sabit_nokta=int((es == np.arange(len(es))).sum()), es_ozeti=ozet256(es.astype(np.int64)), ayni_dagilimli_es=int((np.abs(np.exp(H["T"]) - np.exp(H["K"])).max(1) < 1e-6).sum()),
                z=dict(ort=float(z.mean()), std=float(z.std()), kirpilan=int((np.abs(z) >= 2.).sum())), eylem_kaymasi=float(np.abs(np.exp(H["S"]) - np.exp(H["K"]))[np.arange(len(z)), E["a"]].mean()))


def sunum_destesi(n, r, plan):
    """[güncelleme, 8]: karıştırılmış desteden sırayla; deste bitince yeniden karıştırılır. Bir güncellemede aynı kayıt iki kez gelmez."""
    if n % plan["SUNUM"]:
        raise DersHatasi("Deste, güncelleme başına sunuma tam bölünmeli.")
    g, y = tohumlu("deste", r), []
    while sum(map(len, y)) < plan["GUNCELLEME"] * plan["SUNUM"]:
        y.append(g.permutation(n))
    d = np.concatenate(y)[:plan["GUNCELLEME"] * plan["SUNUM"]].reshape(plan["GUNCELLEME"], plan["SUNUM"]).astype(np.int32)
    if any(len(set(s.tolist())) != plan["SUNUM"] for s in d):
        raise DersHatasi("Bir güncellemede yinelenen eski kayıt.")
    return d


def cihaza(M, E, lq):
    """Bir kolun eski kayıtları ve sabit hedefi. Avantaj, değer ve eylem eğitim çizgesine girmez."""
    lq = np.asarray(lq, np.float32)
    return dict(obs=M.jnp.asarray(E["obs"]), gecici=M.jnp.asarray(E["gecici"]), logit=M.jnp.asarray(E["logit"]), lq=M.jnp.asarray(lq), q=M.jnp.asarray(np.exp(lq)))


# ═════════════ 10 · B eğitimi: kol başına 64 PPO güncellemesi ═════════════
def akis_baslat(M, K, r, amac="egitim", b=1):
    """Kaynağın ağırlık, Adam ve 64 yuvası; yeni dünyalar, sıfır kısa bağlam ve bölüm sayaçları. Dört kol aynı durumla başlar."""
    jax, jnp, n = M.jax, M.jnp, M.A["N"]
    k0, k1 = jax.random.split(anahtar(M, amac, r))
    o, d = M.dogur_h(k0, n, jnp.asarray(bool(b)))
    return dict(par=K["par"], adam=K["adam"], bellek=K["bellek"], dunya=d, obs=o, gecici=jnp.zeros((n, 21), jnp.float32), bol=dict(uzunluk=jnp.zeros(n, jnp.int32), odul=jnp.zeros(n, jnp.float32)), anahtar=k1)


def egitim_ayi(M, kol, sira, b=1, yaz_=0):
    j = M.jnp
    return dict(b=j.asarray(bool(b)), yaz=j.asarray(bool(yaz_)), kat=j.asarray(0. if kol == "P" else M.PLAN["KATSAYI"], j.float32), sira=j.asarray(np.asarray(sira, np.int32)))


SERI = ("politika", "deger", "entropi", "risk", "kl", "kirpilan", "gradyan", "kirpildi", "eski_kl", "gr_ppo", "gr_eski")
KARAR_SERI = ("kl", "kl_en", "en_olasi")


def seri_satiri(M, kol, o):
    """Bir güncellemenin sekiz Adam adımından özet. Sıfır normda kosinüs tanımsızdır (None)."""
    a = {k: np.asarray(v, float) for k, v in o["adim"].items()}
    carp = a["gr_ppo"] * a["gr_eski"]
    var = carp > 0
    y = {k: float(a[k].mean()) for k in SERI}
    y.update(kosinus=float((a["gr_ic"][var] / carp[var]).mean()) if var.any() else None, kosinus_tanimsiz=int((~var).sum()), guncelleme_normu=float(o["guncelleme_normu"]),
             eski_ppo_orani=float((M.PLAN["KATSAYI"] * a["gr_eski"] / np.maximum(a["gr_ppo"], 1e-30)).mean()))
    if not all(np.isfinite(v) for v in y.values() if v is not None):
        raise DersHatasi(f"{kol} kolunda sonlu olmayan eğitim ölçüsü.")
    return y


def durum_ozeti(S, alan=("par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar")):
    return {k: agac_ozeti({k: S[k]}) for k in alan}


def devam_paketi(M, S, bilgi):
    """Araştırma kopyasının devam durumu. 64 yuva yazılmaz: kaynaktan yeniden yüklenir ve özeti karşılaştırılır. 96 eski kayıt da yazılmaz; yalnız özeti vardır."""
    duz = {"S/" + k: np.asarray(v) for k, v in duzle(numpyye(M, {k: v for k, v in S.items() if k != "bellek"})).items()}
    if any(v.dtype.kind not in "biuf" or (v.dtype.kind == "f" and not np.isfinite(v).all()) for v in duz.values()):
        raise BozukKayit("Kaydedilemez veya sonlu olmayan devam durumu.")
    m = dict(bilgi, sema=DEVAM_SEMA, manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(m, ensure_ascii=False, sort_keys=True, allow_nan=False)), **duz)
    return f.getvalue()


def dizi_paketi_ac(ham, sema):
    try:
        with np.load(io.BytesIO(ham), allow_pickle=False) as f:
            m, duz = json.loads(str(f["meta"])), {k: f[k] for k in f.files if k != "meta"}
        man = m.pop("manifest")
        saglam = m["sema"] == sema and set(man) == set(duz) and all(man[k] == [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items())
    except Exception as h:
        raise BozukKayit(f"Kayıt açılamadı ({type(h).__name__}).") from None
    if not saglam:
        raise BozukKayit("Kaydın şeması veya bütünlük listesi uyuşmuyor.")
    return duz, m


def devam_ac(M, ham, K, bilgi):
    duz, m = dizi_paketi_ac(ham, DEVAM_SEMA)
    if any(m.get(k) != v for k, v in bilgi.items()):
        raise BozukKayit("Devam kaydı başka bir işe, denemeye veya eski kayıt kümesine ait.")
    s = {k: v for k, v in M.sablon().items() if k != "bellek"}
    b, duz = duzle(s), {k[2:]: v for k, v in duz.items()}
    if set(b) != set(duz) or any(tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype for k, v in b.items()):
        raise BozukKayit("Devam kaydının alanları uyuşmuyor. Sıfırlama yapılmadı.")
    S = dict(topla(s, duz, M.jnp.asarray), bellek=K["bellek"])
    if int(S["adam"]["t"]) != m["adam_bas"] + m["guncelleme"] * M.A["MINI"] * M.A["GECIS"] or len(m["seri"]) != m["guncelleme"]:
        raise BozukKayit("Devam kaydının Adam sayacı güncelleme sayısıyla uyuşmuyor.")
    return S, m


def ag_paketi(par, bilgi):
    """Değerlendirmeye giden tek şey: öğrenilmiş ağırlıklar. Optimizer, eski kayıt, hedef ve oyun durumu yoktur."""
    duz = {"par/" + k: np.asarray(v) for k, v in par.items()}
    if any(v.dtype.kind != "f" or not np.isfinite(v).all() for v in duz.values()):
        raise BozukKayit("Sonlu olmayan ağırlık paketlenmedi.")
    m = dict(bilgi, sema=AG_SEMA, agirlik=agirlik_id(par), manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(m, ensure_ascii=False, sort_keys=True)), **duz)
    return f.getvalue()


def ag_ac(ham, sablon=None):
    duz, m = dizi_paketi_ac(ham, AG_SEMA)
    par = {k[4:]: v for k, v in duz.items()}
    if not all(k.startswith("par/") for k in duz) or agirlik_id(par) != m["agirlik"] or (sablon is not None and (set(par) != set(sablon) or any(par[k].shape != tuple(sablon[k].shape) for k in par))):
        raise BozukKayit("Ağırlık paketi beklenen içerikte değil.")
    return par, m


def devam_bul(M, klasor, K, adlar, bilgi):
    """İki dönüşümlü kayıttan sağlam ve en ilerisi. Bozuk olan kullanılmaz; ikisi de yoksa baştan."""
    en = None
    for ad in adlar:
        p = klasor.yol / ad
        if p.is_file():
            try:
                S, m = devam_ac(M, p.read_bytes(), K, bilgi)
                if en is None or m["guncelleme"] > en[1]["guncelleme"]:
                    en = S, m
            except BozukKayit as h:
                yaz(f"  {ad} kullanılmadı: {h}")
    return en


def kol_egit(M, K, klasor, r, kol, E, H, deste, eski_ozet, bilgi, adlar, kanca=lambda ad: None):
    """64 güncelleme. Her sekizde bir devam kaydı. Döner: bitmiş kopyanın ağırlıkları ve özet kaydı."""
    plan, adim = M.PLAN, M.A["MINI"] * M.A["GECIS"]
    X = cihaza(M, E, H[kol])
    bilgi = dict(bilgi, is_=f"{r}/{kol}", eski=eski_ozet["ayrik_ozet"], deste=ozet256(deste), kaynak=agirlik_id(K["par"]))
    dev = devam_bul(M, klasor, K, adlar, bilgi)
    adam_bas = int(K["adam"]["t"])
    if dev is None:
        S = akis_baslat(M, K, r)
        durum = dict(guncelleme=0, seri=[], say={}, kes={}, karar=[eski_uzaklik(M, S["par"], K["bellek"], X, 0)], baslangic=durum_ozeti(S), sure=[])
    else:
        S, m = dev
        durum = {k: m[k] for k in ("guncelleme", "seri", "say", "kes", "karar", "baslangic", "sure")}
        yaz(f"  {kol} · {durum['guncelleme']}. güncellemeden sürüyor")
    while durum["guncelleme"] < plan["GUNCELLEME"]:
        i, b = durum["guncelleme"], time.monotonic()
        S, o, _ = M.blok_h(S, X, egitim_ayi(M, kol, deste[i]))
        o = M.jax.device_get(o)
        durum["sure"].append(round(time.monotonic() - b, 3))
        if not bool(o["sonlu"]):
            raise DersHatasi(f"{r}. akış {kol} kolunda {i + 1}. güncelleme sonlu olmayan sayı üretti.")
        durum["seri"].append(seri_satiri(M, kol, o))
        for a in ("say", "kes"):
            for k, v in o[a].items():
                durum[a][k] = durum[a].get(k, 0) + (int(v) if a == "say" else float(v))
        durum["guncelleme"] = i + 1
        if (i + 1) % plan["KAYIT"] == 0 or i + 1 == plan["GUNCELLEME"]:
            durum["karar"].append(eski_uzaklik(M, S["par"], K["bellek"], X, i + 1))
            klasor.yaz(adlar[((i + 1) // plan["KAYIT"]) % 2], devam_paketi(M, S, dict(bilgi, **durum, adam_bas=adam_bas)))
            kanca(f"guncelleme/{r}/{kol}/{i + 1}")
    if agac_ozeti(S["bellek"]) != agac_ozeti(K["bellek"]):
        raise DersHatasi("Salt okunur 64 yuva eğitimde değişti.")
    if int(S["adam"]["t"]) != adam_bas + plan["GUNCELLEME"] * adim or durum["say"]["gecis"] != M.A["N"] * M.A["T"] * plan["GUNCELLEME"]:
        raise DersHatasi("Adam veya geçiş sayacı plandakiyle uyuşmuyor.")
    par = numpyye(M, S["par"])
    return par, dict(akis=r, kol=kol, guncelleme=durum["guncelleme"], adam=int(S["adam"]["t"]), say=durum["say"], kes=durum["kes"], seri=durum["seri"], karar=durum["karar"], baslangic=durum["baslangic"], deste=ozet256(deste), sunum=int(deste.size), agirlik=agirlik_id(par),
                     yuva_ozeti=agac_ozeti(K["bellek"]), uzaklik=float(np.sqrt(sum(np.square(par[k].astype(float) - np.asarray(K["par"][k], float)).sum() for k in par))), guncelleme_sn=float(np.median(durum["sure"])))


def eski_uzaklik(M, par, bellek, X, n):
    y = M.jax.device_get(M.eski_olc(par, bellek, X))
    return dict(guncelleme=n, **{k: float(y[k]) for k in KARAR_SERI}, eylem=[float(v) for v in np.asarray(y["eylem"])])


# ═════════════ 11 · Temiz süreçte değerlendirme: öğrenilmiş ağ + ortak kaynak bileşenleri, öğrenme yok ═════════════
OLCUM_EK = ("top_ilk", "icme_oyun", "ilk_su")


def panel_anahtari(M, is_):
    if "resmi" in is_:
        return M.jax.random.PRNGKey(is_["resmi"])
    return M.jax.random.fold_in(anahtar(M, is_["amac"], is_["akis"]), is_["parti"])


def dunya_kimlikleri(harita):
    return [hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(harita)]


def panel_haritasi(M, is_):
    if not hasattr(M, "_harita"):
        M._harita = M.jax.jit(lambda k: M.dogur(k, M.A["OLC_N"])[1].map)
    return dunya_kimlikleri(M._harita(M.jax.random.split(panel_anahtari(M, is_))[0]))


def parti_h(M, par, bellek, is_):
    """64 dünyalık bir değerlendirme partisi; dünya başına bir bölüm. Ağırlık ve yuva yalnız okunur."""
    jnp = M.jnp
    e, _ = M.jax.device_get(M.olc_h(par, bellek, jnp.array(TUM_ACIK, jnp.float32), panel_anahtari(M, is_), jnp.asarray(is_["ortam"] == "B")))
    ham = {q: (np.round(np.asarray(v, float), 3) if q == "odul" else np.round(np.asarray(v, float), 5) if q == "maliyet" else np.asarray(v).astype(int)).tolist() for q, v in e.items() if q != "basarim"}
    n = len(ham["uzunluk"])
    ham["dunya_no"] = [(is_.get("parti") or 0) * n + i for i in range(n)]
    b = np.asarray(e["basarim"])
    ham["basarim"], ham["basarim_bit"] = b.sum(1).astype(int).tolist(), (b.astype(np.int64) << np.arange(b.shape[1])).sum(1).tolist()
    ham["dunya"] = panel_haritasi(M, is_)
    return ham


def temiz_surec(g=None, motor=None):
    """Ayrı süreç. Elinde yalnız ağırlık paketleri, 64 yuva + 006A tohumu ve sabit sınama girdisi vardır. Eski kayıt, hedef, optimizer veya eğitim durumu yoktur ve aranmaz."""
    g = g or json.loads(os.environ["DIBEKGOZ_4H_TEMIZ"])
    d, acilan, izle = Path(g["dizin"]), [], [True]
    sys.addaudithook(lambda ad, x: acilan.append(Path(str(x[0])).name) if izle[0] and ad == "open" and isinstance(x[0], (str, os.PathLike)) and str(x[0]).endswith((".npz", ".npy", ".pkl")) else None)
    bas = time.monotonic()
    with np.load(d / "ortak.npz", allow_pickle=False) as f:
        ortak = {k: f[k] for k in f.files}
    with np.load(d / "sonda.npz", allow_pickle=False) as f:
        so, sg = f["obs"], f["gecici"]
    M = motor or motor_kur(g["ayar"], tohum_oku(ortak.pop("tohum_npz").tobytes())[0])
    ortak.pop("tohum_npz", None)
    if g["gpu"] and M.jax.default_backend() != "gpu":
        raise DersHatasi("Temiz süreç GPU görmüyor.")
    B = {k: M.jnp.asarray(v) for k, v in ortak.items()}
    ag_, lp = {}, {}
    for ad, dosya in g["paketler"].items():
        par, m = ag_ac((d / dosya).read_bytes(), M.par0)
        ag_[ad] = {k: M.jnp.asarray(v) for k, v in par.items()}
        lp[ad] = np.asarray(M.karar(ag_[ad], B, M.jnp.asarray(so), M.jnp.asarray(sg))["lp"])
    once = {k: agac_ozeti(v) for k, v in dict(ag_, yuva=B).items()}

    def koy(ad, veri):
        p = d / "cikti" / ad
        p.with_suffix(".gecici").write_text(json.dumps(veri, allow_nan=False), "utf-8")
        os.replace(p.with_suffix(".gecici"), p)
    # Ağırlık ve karar eşliği ilk oyundan önce ana sürece bildirilir.
    koy("acilis.json", dict(lp={k: v.tolist() for k, v in lp.items()}, agirlik={k: agirlik_id(v) for k, v in ag_.items()}, yuva=once["yuva"]))
    sure = []
    for i, x in enumerate(g["isler"]):
        b = time.monotonic()
        y = parti_h(M, ag_[x["paket"]], B, x)
        sure.append(round(time.monotonic() - b, 3))
        koy(f"is_{i:04d}.json", dict(ad=x["ad"], veri=y))
    izle[0] = False
    if {k: agac_ozeti(v) for k, v in dict(ag_, yuva=B).items()} != once:
        raise DersHatasi("Değerlendirme ağırlıkları veya yuvaları değiştirdi.")
    koy("bitti.json", dict(acilan=sorted(set(acilan)), sure=sure, toplam_sn=round(time.monotonic() - bas, 1), vram=vram(M.jax)))


def surec_baslat(g):
    """Aynı hücrenin kodunu ayrı bir Python sürecinde açar. Ana süreç GPU belleğinin bir kısmını tuttuğundan çocuk süreç önceden bellek ayırmaz."""
    d = Path(g["dizin"])
    (d / "ders4h.py").write_text(kendi_kodu(), encoding="utf-8")
    c = {k: v for k, v in os.environ.items() if k != "DIBEKGOZ_TOKEN"}
    c.update(XLA_PYTHON_CLIENT_PREALLOCATE="false", JAX_COMPILATION_CACHE_DIR=str(d.parent / "derleme"), DIBEKGOZ_4H_TEMIZ=json.dumps(g), PYTHONUNBUFFERED="1")
    c.pop("MPLBACKEND", None)
    gunluk = open(d / "surec.txt", "wb")
    try:
        return subprocess.Popen([sys.executable, str(d / "ders4h.py")], env=c, stdout=gunluk, stderr=subprocess.STDOUT, cwd=str(d))
    finally:
        gunluk.close()


def temiz_degerlendir(M, K, tohum, paketler, isler, sonda, gecici, gpu, al=lambda ad, veri: None, surec=None, bekle=1800.):
    """paketler: ad → bayt. isler: parti listesi. Her biten parti al() ile hemen kaydedilir. Döner: açılış denetimi."""
    d = Path(gecici) / uuid.uuid4().hex[:8]
    (d / "cikti").mkdir(parents=True)
    p = None
    try:
        np.savez(d / "ortak.npz", tohum_npz=np.frombuffer(tohum, np.uint8), **{k: np.asarray(v) for k, v in K["bellek"].items()})
        np.savez(d / "sonda.npz", **sonda)
        for ad, ham in paketler.items():
            (d / f"ag_{ad}.npz").write_bytes(ham)
        g = dict(ayar=M.A, dizin=str(d), gpu=bool(gpu), paketler={a: f"ag_{a}.npz" for a in paketler}, isler=isler)
        p = (surec or surec_baslat)(g)
        i, son, acilis = 0, time.monotonic(), None

        def oku_(ad):
            q = d / "cikti" / ad
            return json.loads(q.read_text("utf-8")) if q.is_file() else None
        while True:
            kod = p.poll()
            if acilis is None and (y := oku_("acilis.json")):
                acilis, son = acilis_denetle(M, K, paketler, sonda, y), time.monotonic()
            while acilis is not None and i < len(isler) and (y := oku_(f"is_{i:04d}.json")):
                if y["ad"] != isler[i]["ad"]:
                    raise BozukKayit("Temiz süreç beklenen sıranın dışında bir parti yazdı.")
                al(y["ad"], y["veri"]); i += 1; son = time.monotonic()
            if kod is not None:
                break
            if time.monotonic() - son > bekle:
                raise DersHatasi("Temiz değerlendirme süreci uzun süre ilerlemedi.")
            time.sleep(.2)
        z = oku_("bitti.json")
        if kod or z is None or i != len(isler):
            raise DersHatasi("Temiz değerlendirme süreci tamamlanmadı:\n" + (d / "surec.txt").read_text("utf-8", "replace")[-1500:] if (d / "surec.txt").is_file() else "Temiz değerlendirme süreci tamamlanmadı.")
        bek = sorted(["ortak.npz", "sonda.npz", *(f"ag_{a}.npz" for a in paketler)])
        if not set(z["acilan"]) <= set(bek) or not {"ortak.npz"} <= set(z["acilan"]):
            raise DersHatasi(f"Temiz süreç beklenmeyen veri dosyası açtı: {sorted(set(z['acilan']) - set(bek))}")
        return dict(acilis, sure=z["sure"], toplam_sn=z["toplam_sn"], vram=z["vram"], acilan=z["acilan"])
    finally:
        if p is not None and p.poll() is None:
            p.kill(); p.wait()
        shutil.rmtree(d, ignore_errors=True)


def karar_lp(M, K, par, sonda):
    return np.asarray(M.karar({k: M.jnp.asarray(v) for k, v in par.items()}, K["bellek"], M.jnp.asarray(sonda["obs"]), M.jnp.asarray(sonda["gecici"]))["lp"])


def acilis_denetle(M, K, paketler, sonda, y):
    """Aynı ağırlık ve aynı girdi: ana süreçteki karar ile temiz açılıştaki karar."""
    fark = {}
    for ad, ham in paketler.items():
        par, m = ag_ac(ham, M.par0)
        fark[ad] = float(np.abs(karar_lp(M, K, par, sonda) - np.array(y["lp"][ad])).max())
        if y["agirlik"][ad] != m["agirlik"]:
            raise DersHatasi("Temiz süreç başka bir ağırlık açtı.")
    if set(y["lp"]) != set(paketler) or y["yuva"] != agac_ozeti(K["bellek"]) or not all(np.isfinite(v) and v <= LP_TOL for v in fark.values()):
        raise DersHatasi(f"Temiz süreç farklı karar dağılımı verdi: {fark}. Bilimsel sonuç üretilmedi.")
    return dict(karar_farki=fark, yuva=y["yuva"], girdi=len(sonda["obs"]))


def panel_isleri(kol, r, plan):
    return [dict(ad=f"olcum_{kol}_{r}_{o}_{q}", paket=f"{kol}_{r}" if kol != "F" else "F", amac=f"panel-{o}", akis=r, parti=q, ortam=o) for o in ORTAMLAR for q in range(plan["PARTI"])]


def panel_denetle(h, n, ad, ortam, parti):
    """Bir partinin bütün alanları tam, sonlu ve kendi içinde tutarlı mı?"""
    gerek = set(OLCUM_SAYILARI) | {"odul", "basarim", "basarim_bit", "olum", "sure", "bitmedi", "lav", "uykuda_kesilen", "dunya_no", "maliyet", "uyku_en_uzun", "ilk_yeme", "ilk_icme", "dunya", *OLCUM_EK}
    kotu = sorted(gerek ^ set(h)) or [k for k, v in h.items() if len(v) != n or (k != "dunya" and not np.isfinite(np.asarray(v, float)).all())]
    if not kotu:
        d = {k: np.array(h[k]) for k in ("olum", "sure", "bitmedi", "uzunluk", "top_ilk", "icme_oyun", "ilk_su", "dunya_no")}
        su9 = 9 if ortam == "A" else B_SU
        kriz = sum(np.array(h[k]) for k in EK_SAYILAR if k.startswith("kriz_su_"))
        kotu = [k for k, m in (("uzunluk", d["uzunluk"] >= 1), ("bölüm sonu", d["olum"] + d["sure"] + d["bitmedi"] == 1), ("başarım", basarim_matrisi(h).sum(1) == np.array(h["basarim"])), ("başlangıç suyu", d["ilk_su"] == su9),
                               ("dünya sırası", d["dunya_no"] == np.arange(parti * n, (parti + 1) * n)), ("içme başarımı", (d["icme_oyun"] > 0) == (basarim_matrisi(h)[:, BASARIMLAR.index("su içme")] == 1)),
                               ("olay zamanı", (d["top_ilk"] <= d["uzunluk"]) & (d["icme_oyun"] <= d["uzunluk"]) & (d["top_ilk"] != 0) & (d["icme_oyun"] != 0)),
                               ("toparlanma içmesiz olmaz", (ortam == "A") | (d["top_ilk"] < 0) | ((d["icme_oyun"] > 0) & (d["icme_oyun"] <= d["top_ilk"]))),
                               ("ölüm geçişi toparlanma sayılmaz", ~((d["olum"] == 1) & (d["top_ilk"] == d["uzunluk"]))),
                               ("su görünürlük grupları", sum(np.array(h[f"su_adim_{g}"]) for g in SU_GRUP) == d["uzunluk"]), ("kriz sayısı", kriz + (ortam == "B") >= np.array(h["acil_su"]))) if not np.all(m)]
        if len(set(h["dunya"])) != n:
            kotu.append("yinelenen dünya")
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")


# ═════════════ 12 · İstatistik ve karar sözleşmesi ═════════════
_BOOT = {}


def cekilis_agirligi(r, n, boot):
    """Her çekiliş için dünyaların seçilme sayısı [boot, r·n]. Önce r akış geri koyarak; sonra seçilen her konum için o akıştan ayrı n dünya geri koyarak. Bütün ölçüler aynı çekilişleri kullanır."""
    if (r, n, boot) not in _BOOT:
        _BOOT.clear()
        g, y = np.random.default_rng([ANALIZ_TOHUMU, r, n]), np.zeros((boot, r * n), np.float32)
        for i in range(0, boot, 1000):
            m = min(1000, boot - i)
            a, d = g.integers(r, size=(m, r, 1)), g.integers(n, size=(m, r, n))
            y[i:i + m] = np.bincount((np.arange(m)[:, None, None] * r * n + a * n + d).ravel(), minlength=m * r * n).reshape(m, r * n)
        _BOOT[r, n, boot] = y
    return _BOOT[r, n, boot]


def fark_tablosu(F, boot):
    """F: ölçü → eşli dünya farkı [akış, dünya]. Dört akış eşit ağırlıktadır. Değerler yuvarlanmaz."""
    ad = list(F)
    D = np.stack([np.asarray(F[k], np.float64) for k in ad], -1)
    if D.ndim != 3 or not D.size or not np.isfinite(D).all():
        raise BozukKayit("Eşli fark boş, eksik veya sonlu değil. Hüküm verilmedi.")
    r, n, _ = D.shape
    W, duz = cekilis_agirligi(r, n, boot), D.reshape(r * n, -1)
    O = np.concatenate([W[i:i + 2000].astype(np.float64) @ duz for i in range(0, boot, 2000)]) / (r * n)
    q = np.percentile(O, [2.5, 97.5, .5, 99.5], axis=0)
    y = {}
    for i, k in enumerate(ad):
        tek = D[..., i].sum(1) / n
        ort, s = float(tek.sum() / r), float(np.std(tek, ddof=1) / np.sqrt(r)) if r > 1 else None
        y[k] = dict(n=r * n, ortalama=ort, akis=[float(v) for v in tek], birini_cikaran=[float((tek.sum() - v) / (r - 1)) for v in tek] if r > 1 else [], ar95=[float(q[0, i]), float(q[1, i])], ar99=[float(q[2, i]), float(q[3, i])],
                    t95=[ort - T3_95 * s, ort + T3_95 * s] if r == 4 else None, t99=[ort - T3_99 * s, ort + T3_99 * s] if r == 4 else None)
    return y


ORTAK_OLCU = ("odul", "uzunluk", "icme128", "ilk_icme_sinirli", "icme_bolum", "erken_olum", "olum", "hasar", "hasar_yaratik", "dusuk_can_payi", "dusuk_besin_payi", "dusuk_su_payi", "dusuk_enerji_payi", "yeme", "icme", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "basarim")
OLCU_ADI = dict(toparlanma="128 geçişte toparlanma", toparlanma_sinirli="toparlanma süresi (128 ile sınırlı)", odul="bölüm ödülü", uzunluk="yaşam (adım)", icme128="128 geçişte ilk içme", ilk_icme_sinirli="ilk içme süresi (128 ile sınırlı)", icme_bolum="bölümde en az bir içme", erken_olum="ilk 128 geçişte ölüm",
                olum="ölümle biten bölüm", hasar="can kaybı", hasar_yaratik="yaratık hasarı", dusuk_can_payi="can ≤ 3 adım payı", dusuk_besin_payi="besin ≤ 3 adım payı", dusuk_su_payi="su ≤ 3 adım payı", dusuk_enerji_payi="enerji ≤ 3 adım payı", yeme="yeme", icme="içme (ihtiyaç artışı)", odun="odun", tas="taş", komur="kömür", demir="demir",
                elmas="elmas", arac="üretilen araç", zombi="yenilen zombi", basarim="başarım sayısı")
YUZDE = ("toparlanma", "icme128", "icme_bolum", "erken_olum", "olum", "dusuk_can_payi", "dusuk_besin_payi", "dusuk_su_payi", "dusuk_enerji_payi")


def olculer(h, ortam):
    """Bir panelin dünya başına ölçüleri. Paydalarda bütün dünyalar vardır."""
    d = {k: np.asarray(h[k], np.float64) for k in ("odul", "uzunluk", "olum", "hasar", "hasar_yaratik", "yeme", "icme", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "basarim")}
    t, w = np.asarray(h["icme_oyun"]), np.asarray(h["top_ilk"])
    ic = (t >= 1) & (t <= PENCERE)
    d.update(icme128=ic * 1., ilk_icme_sinirli=np.where(ic, t, PENCERE) * 1., icme_bolum=(t >= 1) * 1., erken_olum=((d["olum"] == 1) & (d["uzunluk"] <= PENCERE)) * 1.)
    d.update({f"dusuk_{a}_payi": np.asarray(h[f"dusuk_{a}"], np.float64) / d["uzunluk"] for a in KAYNAK_ADI})
    if ortam == "B":                                      # A'da bölüm su 9 ile başlar; bu ölçü orada anlamsızdır
        to = (w >= 1) & (w <= PENCERE)
        d.update(toparlanma=to * 1., toparlanma_sinirli=np.where(to, w, PENCERE) * 1.)
    b = basarim_matrisi(h)
    d.update({f"beceri/{ad}": b[:, i] * 1. for i, ad in enumerate(BASARIMLAR)})
    return d


def birincil_hukum(o, marj, nokta):
    """Destek: iki %99 alt sınır ve her tek akış çıkarması marjın üstünde; varsa genel ortalama nokta koşulunu sağlar."""
    if o["t99"] is None or not o["birini_cikaran"]:
        return dict(hukum="BELİRSİZ", eksik=["dört akış yok"])
    k = dict(bootstrap=o["ar99"][0] > marj + SIFIR, t=o["t99"][0] > marj + SIFIR, tek_akis=min(o["birini_cikaran"]) > marj + SIFIR)
    if nokta is not None:
        k["nokta"] = o["ortalama"] >= nokta - SIFIR
    alt = max(o["ar99"][1], o["t99"][1]) < marj - SIFIR
    return dict(hukum="DESTEKLENDİ" if all(k.values()) else "MARJIN ALTINDA" if alt else "BELİRSİZ", kosul={a: bool(v) for a, v in k.items()}, eksik=[a for a, v in k.items() if not v])


def dusen_beceriler(F, X, Y):
    """Kontrolde ≥ %80 olan ve en az 5 yüzde puan düşen beceriler; tam sayıyla sınanır. X, Y: beceri → (sayı, n)."""
    return [a for a in F if 5 * Y[a][0] >= 4 * Y[a][1] and 20 * (Y[a][0] - X[a][0]) >= Y[a][1]]


def karar_ver(T, beceri):
    """T[ortam][X−Y][ölçü] → aralık özeti. Metinler yalnız sağlanan koşullardan üretilir."""
    B = []
    for ad, o, m, x, y, marj, nokta in BIRINCIL:
        q = T[o][f"{x}−{y}"][m]
        B.append(dict(ad=ad, ortam=o, olcu=m, marj=marj, nokta=nokta, sonuc=q, **birincil_hukum(q, marj, nokta)))
    g = [b["hukum"] == "DESTEKLENDİ" for b in B]
    zarar = [f"{o}: K−F yaşam" for o in ORTAMLAR if min(q[1] for q in (T[o]["K−F"]["uzunluk"]["ar95"], T[o]["K−F"]["uzunluk"]["t95"]) if q is not None) < ZARAR_YASAM - SIFIR]
    pf = T["A"]["P−F"]["odul"]
    p_kaybi = pf["t95"] is not None and max(pf["ar95"][1], pf["t95"][1]) < -SIFIR
    uc = all(g[:3])
    y = []
    y.append("İlk üç kıyas desteklendi: yeni uyumla birlikte eski performans korunmuş olabilir." if uc else "İlk üç kıyasın hepsi desteklenmedi: uyum ve korumanın birlikte sağlandığı gösterilemedi. Belirsizlik, başarısızlık veya eşitlik demek değildir.")
    y.append("K, normal oyunda olağan PPO'dan daha yüksek ödül verdi; koruma üstünlüğü desteklendi." if g[3] else "K'nın olağan PPO'ya koruma üstünlüğü gösterilemedi.")
    y.append("K, sonuç düzeltmeli tekrarı (S) normal oyunda geçti." if g[4] else "K'nın sonuç düzeltmeli tekrarı (S) geçtiği gösterilemedi.")
    y.append("Olağan PPO'nun (P) normal oyunda ödül kaybettiği %95 aralıklarla görüldü." if p_kaybi else "Olağan PPO'nun eski beceriyi kaybettiği gösterilmedi; bu yüzden unutmanın önlendiği söylenemez.")
    if p_kaybi and g[3]:
        y.append("P'nin kaybı ve K'nın P'ye üstünlüğü birlikte görüldüğünden, eski kararların tekrarı bu pilotta kaybı azaltmış olabilir.")
    dusen = {o: beceri[o] for o in ORTAMLAR if beceri[o]}
    if zarar:
        y.append("ZARAR UYARISI: " + ", ".join(zarar) + " farkının %95 üst sınırı −20 adımın altında. Olumlu genel öneri durduruldu.")
    if dusen:
        y.append("K'da F'ye göre en az 5 puan düşen yerleşik beceriler: " + "; ".join(f"{o}: {', '.join(v)}" for o, v in dusen.items()) + ".")
    y.append("Zarar uyarısı olmaması zarar olmadığını göstermez. Dört akışla küçük etkiler belirsiz kalır.")
    hukum = "ZARAR UYARISI" if zarar else "UYUM VE KORUMA BİRLİKTE DESTEKLENDİ" if uc else "BELİRSİZ" if not any(b["hukum"] == "MARJIN ALTINDA" for b in B) else "KOŞULLAR SAĞLANMADI"
    return dict(hukum=hukum, birincil=B, desteklenen=[b["ad"] for b, v in zip(B, g) if v], p_kaybi=bool(p_kaybi), zarar=zarar, dusen_beceri=dusen, yorum=y,
                ilerleme="Hiçbir sonuçta ana öğrenciye aktarım yoktur ve sonraki ders başlatılmaz. " + ("Daha çok akışla doğrulama denemesi düşünülebilir." if uc and not zarar else "Olumlu genel öneri yoktur."))


# ═════════════ 13 · Ön kontrol: yalnız ayrı deneme anahtarları ve geçici klasör ═════════════
def surumler(M=None):
    y = {k: surum(k) for k in ("jax", "jaxlib", "flax", "craftax", "numpy")}
    y.update(python=sys.version.split()[0])
    if M is not None:
        a = M.jax.devices()[0]
        y.update(aygit=str(a.device_kind), arka_uc=str(M.jax.default_backend()), cuda=str(getattr(getattr(a, "client", None), "platform_version", "bilinmiyor")).replace("\n", " ")[:120])
    return y


class Sina:
    """Gerçek çekirdekte çalışan küçük sınamalar. Biri geçmezse deney başlamaz."""
    def __init__(self):
        self.gecen = []

    def __call__(self, ad, dogru):
        if not bool(dogru):
            raise DersHatasi(f"Çekirdek sınaması geçmedi: {ad}. Bilimsel sonuç üretilmedi.")
        self.gecen.append(ad)


def olayli_baslangic(M, K, b):
    """Prova dünyalarının ilk sekizde birinde ilk geçişte ölüm, ikinci sekizde birinde ilk geçişte süre sınırı kurulur."""
    jnp, n = M.jnp, M.A["N"]
    S, q = akis_baslat(M, K, 0, "prova-B", b), max(1, n // 8)
    d, i = S["dunya"], np.arange(n)
    ol, sn = jnp.asarray(i < q), jnp.asarray((i >= q) & (i < 2 * q))
    koy = lambda k, v, x: jnp.where(k, jnp.asarray(v, x.dtype), x)
    d = d.replace(player_health=koy(ol, 1, d.player_health), player_food=koy(ol, 0, d.player_food), player_recover=koy(ol, -15, d.player_recover), timestep=koy(sn, int(M.P.max_timesteps) - 1, d.timestep))
    return dict(S, dunya=d), np.asarray(ol), np.asarray(sn)


def ayni_durum(kararli, x, y):
    """Aynı program, aynı girdi. Aygıt aynı çağrıyı birebir yineliyorsa (kararli) tam eşitlik istenir. Yinelemiyorsa, ölçümden önce konmuş kural: tam sayılar birebir, ondalıklar TOL içinde."""
    tam, fark = agac_farki(x, y)
    return bool(tam and (fark == 0 if kararli else fark <= TOL))


def ihtiyaclar(o):
    return np.rint(np.asarray(o, np.float32)[..., IHTIYAC] * 10).astype(int)


def cekirdek_sinamalari(M, K, X, H, T, s):
    """Başlangıç, bölüm sınırı, GAE, kayıp ve yuva kuralları; kurulu gerçek JAX ve Craftax ile. Döner: prova güncellemesinin gözlemleri."""
    jnp, n = M.jnp, M.A["N"]
    np_ = lambda t: {k: np.asarray(v) for k, v in duzle(M.jax.device_get(t)).items()}
    s("eski tehlike okuması 256 durumda referansla aynı", np.abs(np.asarray(M.eski_oku(jnp.asarray(TUM_BIT, jnp.float32))) - eski_referans(T, TUM_BIT)).max() <= 1e-5)
    k = anahtar(M, "prova-B", 0)
    # Üçü aynı programda: ayrı derlemede harita eşiğine düşen bir yuvarlama farkı kural hatası sanılmasın.
    (oa, da), (ob, db), (oh, dh) = M.jax.jit(lambda k: (M.dogur_ham(k, n, jnp.asarray(False)), M.dogur_ham(k, n, jnp.asarray(True)), M.dogur(k, n)))(k)
    a, b, h = np_(dict(o=oa, d=da)), np_(dict(o=ob, d=db)), np_(dict(o=oh, d=dh))
    s("A başlangıcı gerçek reset ile birebir aynı", set(a) == set(h) and all(np.array_equal(a[q], h[q]) and a[q].dtype == h[q].dtype for q in a))
    fark = sorted(q for q in a if not np.array_equal(a[q], b[q]))
    s("aynı tohumda A ile B'nin tek durum farkı su; türler aynı", fark == ["d/player_drink", "o"] and all(a[q].dtype == b[q].dtype for q in a) and (b["d/player_drink"] == B_SU).all() and (a["d/player_drink"] == 9).all())
    s("ilk gözlem değişen durumdan: yalnız su hücresi farklı", np.flatnonzero((a["o"] != b["o"]).any(0)).tolist() == [IHTIYAC.start + SU_NO] and (ihtiyaclar(b["o"]) == [9, 9, B_SU, 9]).all())
    R = {}
    for b in (0, 1):
        S, ol, sn = olayli_baslangic(M, K, b)
        S2, o, R_ = M.blok_h(S, X["K"], egitim_ayi(M, "P", np.arange(8), b, 0))
        R[b] = r = {q: np.asarray(v) for q, v in M.jax.device_get(R_).items()}
        su = B_SU if b else 9
        s(f"{'B' if b else 'A'}: ilk geçişte ölüm ve süre sınırı ayrı; yeniden doğuş ilk doğumla aynı kuralda, kısa bağlam sıfır",
          r["olum"][0, ol].all() and r["bitti"][0, ol | sn].all() and not r["olum"][0, sn].any() and (ihtiyaclar(r["obs"][1, ol | sn]) == [9, 9, su, 9]).all() and not r["gecici"][1, ol | sn].any())
        s(f"{'B' if b else 'A'}: değer önyüklemesi yalnız süre sınırında; ölümde sıfır; GAE bağımsız hesapla aynı", not r["v_son"][0, ol].any() and (r["v_son"][0, sn] != 0).all() and np.abs(gae_bagimsiz(r, r["v_uc"], M.A["GAMMA"], M.A["LAM"]) - r["av"]).max() <= AV_TOL)
        s(f"{'B' if b else 'A'}: 64 yuva değişmedi, Adam sayacı 8 arttı", agac_ozeti(S2["bellek"]) == agac_ozeti(K["bellek"]) and int(S2["adam"]["t"]) == int(K["adam"]["t"]) + M.A["MINI"] * M.A["GECIS"])
    # Aynı program, aynı durum: sıfır katsayı eski kaydın içeriğinden bağımsız; K, S ve T gerçekten farklı öğrenir.
    S = akis_baslat(M, K, 0, "prova-B")
    son = {kol: M.blok_h(S, X[kol], egitim_ayi(M, kol, np.arange(8))) for kol in OGRENEN}
    p1, p2 = M.blok_h(S, X["P"], egitim_ayi(M, "P", np.arange(8))), M.blok_h(S, X["T"], egitim_ayi(M, "P", np.arange(8)[::-1].copy()))
    ag_ = lambda v: numpyye(M, v[0]["par"])
    M.KARARLI = agirlik_id(ag_(p1)) == agirlik_id(ag_(son["P"]))
    kim = {kol: agirlik_id(numpyye(M, v[0]["par"])) for kol, v in son.items()}
    s("P'nin sonucu eski kaydın içeriğine ve sırasına bağlı değil", ayni_durum(M.KARARLI, ag_(p2), ag_(son["P"])))
    s("dört kol aynı oyunu oynar ama farklı ağırlığa gider", len(set(kim.values())) == 4 and len({ozet256(np.asarray(v[2]["a"])) for v in son.values()}) == 1)
    a = {kol: {q: np.asarray(v, float) for q, v in M.jax.device_get(son[kol][1]["adim"]).items()} for kol in OGRENEN}
    s("K kaybı başta sıfır, S ve T'de pozitif", abs(a["K"]["eski_kl"][0]) <= 1e-4 and a["S"]["eski_kl"].max() > 0 and a["T"]["eski_kl"][0] > max(1e-4, 10 * abs(a["K"]["eski_kl"][0])))
    kat = M.PLAN["KATSAYI"]
    bek = np.sqrt(np.square(a["T"]["gr_ppo"]) + 2 * kat * a["T"]["gr_ic"] + kat * kat * np.square(a["T"]["gr_eski"]))
    s("birleşik gradyan = PPO + 0,05 · eski; kırpma birleşik normda", np.abs(bek / a["T"]["gradyan"] - 1).max() <= 1e-3 and np.abs(a["P"]["gradyan"] / a["P"]["gr_ppo"] - 1).max() <= 1e-5)
    g = M.jax.jit(M.jax.value_and_grad(M.eski_kayip))(K["par"], K["bellek"], {q: X["T"][q][:8] for q in X["T"]})[1]
    nrm = {q: float(np.abs(np.asarray(v)).max()) for q, v in g.items()}
    s("eski kaybın değer ve risk başlığına gradyanı tam sıfır, gövdeye değil", all(nrm[q] == 0 for q in ("deger_w", "deger_b", "risk_w", "risk_b")) and nrm["eylem_w"] > 0 and nrm["orta_w"] > 0)
    # Devam kaydı: yaz, aç, sürdür. Aynı programda birebir aynı güncelleme çıkmalı.
    S1 = son["K"][0]
    ham = devam_paketi(M, S1, dict(is_="prova", guncelleme=1, seri=[0], adam_bas=int(K["adam"]["t"])))
    S1b, _ = devam_ac(M, ham, K, dict(is_="prova"))
    x, y = [M.blok_h(q, X["K"], egitim_ayi(M, "K", np.arange(8, 16)))[0] for q in (S1, S1b)]
    s("devam kaydından sürdürme birebir aynı", durum_ozeti(S1) == durum_ozeti(S1b) and ayni_durum(M.KARARLI, numpyye(M, x), numpyye(M, y)))
    return R[1]


def ozgun_cekirdek_denetimi(M, K, X):
    """3. dersin kendi oyun durumunda tek gerçek PPO güncellemesi: değişmemiş özgün çekirdek (blok_iz) ile sıfır katsayılı P. Ayrı derlendikleri için ağırlıkta TOL geçerlidir.
    Önceden belirlenmiş üç anahtar: yuvarlama farkı bir örneklenen eylemi değiştirirse o anahtarda ağırlıklar karşılaştırılamaz; ayrılan dünya sayısı yine sınırlıdır."""
    y = []
    for i in range(3):
        S = dict(K, anahtar=M.jax.random.fold_in(anahtar(M, "prova-ppo", 0), i))
        S1, _, R1 = M.blok_iz(S)
        S2, _, R2 = M.blok_h(S, X["P"], egitim_ayi(M, "P", np.arange(8), 0, 1))
        ayri = int((np.asarray(R1["a"]) != np.asarray(R2["a"])).any(0).sum())
        if ayri > EYLEM_SAPMA:
            raise DersHatasi(f"Özgün çekirdek ile P {ayri} dünyada farklı eylem seçti. Tolerans büyütülmedi.")
        if ayri:
            y.append(dict(anahtar=i, ayrilan_dunya=ayri)); continue
        tam, fark = agac_farki(numpyye(M, S1), numpyye(M, S2))
        av = float(np.abs(np.asarray(R1["av"]) - np.asarray(R2["av"])).max())
        if not tam or fark > TOL or av > AV_TOL:
            raise DersHatasi(f"Sıfır katsayılı P, özgün PPO güncellemesiyle aynı değil (ayrık durum aynı: {tam}, en büyük fark {fark:.1e}, avantaj {av:.1e}).")
        S3 = M.blok_h(S, X["P"], egitim_ayi(M, "P", np.arange(8), 0, 0))[0]
        yuvasiz = lambda t: numpyye(M, {k: v for k, v in t.items() if k != "bellek"})
        if agac_ozeti(S3["bellek"]) != agac_ozeti(K["bellek"]) or not ayni_durum(False, yuvasiz(S3), yuvasiz(S2)):
            raise DersHatasi("Yuva yazma maskesi güncellemenin geri kalanını değiştirdi.")
        y.append(dict(anahtar=i, ayrilan_dunya=0, en_buyuk_fark=fark, avantaj_farki=av))
        return y
    raise DersHatasi("Üç anahtarda da en az bir eylem ayrıldı; özgün çekirdekle ağırlık karşılaştırması yapılamadı.")


def resmi_tekrar(M, K, kaynak):
    """3. dersin resmî 64 + 64 dünyası, değişmemiş özgün ölçümle. Karşılaştırma yuvarlak ortalamayla değil, 3. ders kaydındaki dünya değerleriyledir."""
    Y, R = {}, {}
    for kume, no in OLCUM_SETLERI.items():
        y, _ = parti_olc(M, K["par"], K["bellek"], TUM_ACIK, no, None)
        e = kaynak.resmi[kume]
        f = {k: float(np.mean(y[k]) - np.mean(e[k])) for k in ("odul", "uzunluk")}
        ortak = sorted(k for k in e if k in y and isinstance(e[k], list) and len(e[k]) == len(y[k]) and not isinstance(e[k][0], list))
        if not {"odul", "uzunluk"} <= set(ortak):
            raise BozukKayit("3. ders kaydında dünya bazlı ödül ve yaşam bulunamadı.")
        ayni = np.array([all(y[k][i] == e[k][i] for k in ortak) for i in range(len(y["odul"]))])
        R[kume] = dict(odul=float(np.mean(y["odul"])), ders3_odul=float(np.mean(e["odul"])), yasam=float(np.mean(y["uzunluk"])), ders3_yasam=float(np.mean(e["uzunluk"])), karsilastirilan_alan=len(ortak), birebir_ayni_dunya=int(ayni.sum()),
                       odul_yasam_ayni=int(sum(a == b and c == d for a, b, c, d in zip(y["odul"], e["odul"], y["uzunluk"], e["uzunluk"]))), dunya=len(ayni))
        if abs(f["odul"]) > RESMI_ODUL or abs(f["uzunluk"]) > RESMI_YASAM:
            raise DersHatasi(f"Resmî {kume} kümede 3. ders sonucu yeniden üretilemedi: {R[kume]}. Deney durduruldu.")
        Y[kume] = y
    return R, Y


def on_kontrol(M, K, kaynak, gpu, gecici, surec=None, oyna=None):
    """Deney klasörüne ve kaynağa yazmaz. Döner: denetim özeti ve temiz süreç için sabit sınama girdisi."""
    R, b0, plan, s = {}, time.monotonic(), M.PLAN, Sina()
    if gpu and not any(q in str(K["par"]["orta_w"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Ağırlıklar GPU'da değil. CPU'ya sessizce geçilmedi.")
    R["resmi"], Y = resmi_tekrar(M, K, kaynak)
    yaz("  3. ders resmî dünyaları: " + " · ".join(f"{k} ödül {tr(v['odul'])} (kayıt {tr(v['ders3_odul'])}), yaşam {tr(v['yasam'], 1)} ({tr(v['ders3_yasam'], 1)}), {v['odul_yasam_ayni']}/{v['dunya']} dünya aynı" for k, v in R["resmi"].items()))
    b = time.monotonic()
    E, oz = eski_topla(M, K, 0, plan, oyna, ("prova-eski",) * 4)
    R["eski_ilk_sn"] = round(time.monotonic() - b, 1)
    H, z, es = hedefler(E, 0, plan)
    ho = hedef_ozeti(H, z, es, E)
    X = {kol: cihaza(M, E, H[kol]) for kol in OGRENEN}
    s("96 kayıt, ayrı dünyalar, sabit noktasız yanlış eşleme", oz["kayit"] == plan["ESKI"] and ho["sabit_nokta"] == 0 and ho["T_K"] > 0 and ho["S_K"] > 0)
    b = time.monotonic()
    R["ozgun"] = ozgun_cekirdek_denetimi(M, K, X)
    yaz(f"  Özgün PPO çekirdeği ile sıfır katsayılı P: {R['ozgun'][-1]}")
    r = cekirdek_sinamalari(M, K, X, H, tohum_oku(kaynak.tohum)[0], s)
    R["ppo_sn"] = round(time.monotonic() - b, 1)
    o, gc = [r[k].reshape((-1,) + r[k].shape[2:]) for k in ("obs", "gecici")]
    i = np.linspace(0, len(o) - 1, plan["SONDA"]).astype(int)
    sonda = dict(obs=o[i].astype(np.float32), gecici=gc[i].astype(np.float32))
    # Hız: derlenmiş tam boy güncelleme
    S, sure = akis_baslat(M, K, 0, "prova-B"), []
    for t in range(3):
        b = time.monotonic(); S, q, _ = M.blok_h(S, X["K"], egitim_ayi(M, "K", np.arange(8))); M.jax.device_get(q["sonlu"]); sure.append(time.monotonic() - b)
    R["guncelleme_sn"] = round(float(np.median(sure)), 3)
    del E, H, X, z, es
    # Temiz süreç: karar eşliği, eski dosya aranmaması, 4H ölçümünün 3. ders ölçümüyle eşliği ve hız
    paket = dict(F=ag_paketi(numpyye(M, K["par"]), dict(kol="F", akis=0)), prova_0=ag_paketi(numpyye(M, S["par"]), dict(kol="K", akis=0)))
    al, b = {}, time.monotonic()
    isler = [dict(ad="resmi_eski", paket="F", resmi=OLCUM_SETLERI["eski"], ortam="A")] + [dict(ad=f"prova_{q}", paket="prova_0", amac="prova-panel", akis=0, parti=q, ortam="B") for q in range(2)]
    R["temiz"] = temiz_degerlendir(M, K, kaynak.tohum, paket, isler, sonda, gecici, gpu, lambda ad, v: al.update({ad: v}), surec)
    R["temiz_sn"] = round(time.monotonic() - b, 1)
    y, e = al["resmi_eski"], Y["eski"]
    ortak = [k for k in e if k not in ("maliyet",)]
    ayni = int(sum(all(y[k][i] == e[k][i] for k in ortak) for i in range(len(e["odul"]))))
    if len(e["odul"]) - ayni > EYLEM_SAPMA:
        raise DersHatasi(f"4H ölçümü 3. ders ölçümünü yeniden üretemedi: {ayni}/{len(e['odul'])} dünya, {len(ortak)} alan.")
    for q in range(2):
        panel_denetle(al[f"prova_{q}"], M.A["OLC_N"], f"prova_{q}", "B", q)
    s("4H ölçümü A'da özgün ölçümle aynı; B provasında her bölüm su 3 ile başladı", True)
    R.update(sinamalar=s.gecen, aygit_birebir_yineliyor=bool(M.KARARLI), olc_h=dict(ayni_dunya=ayni, alan=len(ortak)), vram=vram(M.jax), ana_bellek=ana_bellek())
    parti = float(np.median(R["temiz"]["sure"][1:]))
    n_ol, n_g = len(KOLLAR) * len(ORTAMLAR) * plan["AKIS"] * plan["PARTI"], len(OGRENEN) * plan["AKIS"] * plan["GUNCELLEME"]
    R["tahmini_dakika"] = dict(egitim=round(n_g * R["guncelleme_sn"] / 60 * 1.15, 1), degerlendirme=round(n_ol * parti / 60 * 1.1 + 2 * (R["temiz_sn"] - sum(R["temiz"]["sure"][1:])) / 60, 1), eski_ve_rapor=round(plan["AKIS"] * R["eski_ilk_sn"] / 60 + 4, 1))
    R.update(parti_sn=round(parti, 2), sure_sn=round(time.monotonic() - b0, 1))
    kaynak.denetle()
    yaz(f"Ön kontrol GEÇTİ · {len(s.gecen)} çekirdek sınaması · {R['sure_sn']:.0f} sn · derleme ve sınama: PPO {R['ppo_sn']:.0f} sn, temiz süreç {R['temiz_sn']:.0f} sn · güncelleme {R['guncelleme_sn']:.2f} sn · parti {parti:.1f} sn · VRAM en çok {R['vram']} + {R['temiz']['vram']}")
    yaz(f"Tahmini kalan süre ≈ {sum(R['tahmini_dakika'].values()):.0f} dk · {R['tahmini_dakika']}")
    return R, sonda


# ═════════════ 14 · Deneyin yürütülmesi: iş başına bir doğrulanmış kayıt ═════════════
RAPOR_DOSYALARI = (f"{DERS}.json", f"{DERS}.md", "ortam.json", "akis_olculeri.csv", "karar_tablosu.csv")
KOD_DOSYASI = "Dibekgoz_006B_Ders4H_T4.py"
IS_ON = ("dunyalar", "eski_", "egitim_", "silme_", "olcum_", "acilis_")


def isler_sirasi(plan):
    """Beklenen bütün işler: önce F ölçümü, sonra akış akış eğitim ve silme, en son temiz süreçte öğrenen kollar."""
    ak = range(1, plan["AKIS"] + 1)
    y = ["dunyalar"] + [x["ad"] for r in ak for x in panel_isleri("F", r, plan)] + ["acilis_F"]
    for r in ak:
        y += [f"eski_{r}"] + [f"egitim_{kol}_{r}" for kol in OGRENEN] + [f"silme_{r}"]
    return y + [x["ad"] for r in ak for kol in OGRENEN for x in panel_isleri(kol, r, plan)] + ["acilis_ogrenen"]


class Isler:
    """Biten her iş kendi dosyasındadır: atomik yazma, geri okuma, sağlama toplamı. Kesintide yalnız eksikler yapılır."""
    def __init__(self, klasor, ortam):
        self.k, y = klasor, None
        if (klasor.yol / "ilerleme.json").is_file():
            try:
                y = klasor.json_oku("ilerleme.json")
            except BozukKayit:
                self.sakla("ilerleme.json"); yaz("İlerleme günlüğü bozuk bulundu, ayrı adla saklandı. Tamamlanan işler kendi dosyalarından doğrulanıyor.")
        if y is None:                                      # günlük yoksa ortam, saklanan iş dosyalarından bulunur
            d = [q for q in (self._ham(p.name) for p in sorted(klasor.yol.glob("*.json")) if p.name.startswith(IS_ON)) if q]
            y = dict(deney=klasor.yol.name, deneme=max([q["deneme"] for q in d], default=1), ortam=None if not d else max(d, key=lambda q: q["deneme"])["ortam"], isler={}, oturum=0, sure={}, durdu=[])
        if y["ortam"] not in (None, ortam):
            yaz(f"Yarım deney farklı bir ortamda başlamış ({y['ortam']}). Ortamlar karıştırılmadı; eski kayıtlar korunarak yeni bir deneme kuruluyor.")
            y = dict(y, deneme=y["deneme"] + 1, isler={})
        self.v = dict(y, ortam=ortam, oturum=y["oturum"] + 1)
        self.kaydet()

    def sakla(self, ad):
        """Bozuk dosyanın üzerine yazılmaz: içeriği ayrı adla saklanır."""
        h = (self.k.yol / ad).read_bytes()
        self.k.yaz(f"bozuk_{hashlib.sha256(h).hexdigest()[:8]}_{ad}", h)

    def dosya(self, ad):
        return f"{ad}.json" if self.v["deneme"] == 1 else f"{ad}.deneme{self.v['deneme']}.json"

    def _ham(self, dosya):
        try:
            y = self.k.json_oku(dosya)
            return y if y["deney"] == self.k.yol.name and dosya.startswith(y["is_"] + ".") else None
        except (BozukKayit, KeyError, TypeError):
            return None

    def oku(self, ad):
        """Doğrulanmış sonuç veya None. Bozuk, yarım veya başka işe ait dosya tamamlanmış sayılmaz."""
        p = self.k.yol / self.dosya(ad)
        if not p.is_file():
            return None
        y = self._ham(p.name)
        if y is None or y["is_"] != ad or y["deneme"] != self.v["deneme"] or y["ortam"] != self.v["ortam"]:
            self.sakla(p.name)
            yaz(f"  {p.name} doğrulanamadı; ayrı adla saklandı ve iş yeniden yapılacak.")
            return None
        return y["veri"]

    def yap(self, ad, f):
        y = self.oku(ad)
        if y is None:
            b = time.monotonic()
            y = json.loads(json.dumps(f(), allow_nan=False))      # bellekteki sonuç diskten okunanla aynı türdedir
            self.k.json_yaz(self.dosya(ad), dict(is_=ad, deney=self.k.yol.name, deneme=self.v["deneme"], ortam=self.v["ortam"], veri=y))
            g = ad.split("_")[0]
            self.v["sure"][g] = round(self.v["sure"].get(g, 0.) + time.monotonic() - b, 2)
        if ad not in self.v["isler"]:
            self.v["isler"][ad] = dict(sha256=ozet_dosya(self.k.yol / self.dosya(ad)), zaman=round(time.time()))
            self.v["son"] = ad
            self.kaydet()
        return y

    def kaydet(self):
        self.k.json_yaz("ilerleme.json", self.v)


def dunyalari_denetle(M, plan):
    """Panel, eğitim başlangıcı, eski örnek, yedek, prova ve erişilebilir eski listelerin haritaları ayrık mı? Eğitimde sonradan doğan dünyalar bu listede yoktur; ayrı kök anahtardan türerler."""
    jax, jnp, g, gor = M.jax, M.jnp, {}, {}

    def ekle_(ad, v, eski=False):
        for q in v:
            if q in gor and not (eski and gor[q][1]):
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gor[q][0]}. Deney durduruldu.")
            gor.setdefault(q, (ad, eski))
        g[ad] = dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest())
    dogum = {n: jax.jit(lambda k, n=n: M.dogur(k, n)[1].map) for n in {M.A["N"], M.A["OLC_N"]}}
    ayri = jax.jit(lambda k, no: jax.vmap(M.env.reset, in_axes=(0, None))(M.kat(k, no), M.P)[1].map)
    for r in range(1, plan["AKIS"] + 1):
        for x in panel_isleri("F", r, plan):
            ekle_(f"panel/{r}/{x['ortam']}/{x['parti']}", panel_haritasi(M, x))
        ekle_(f"egitim/{r}", dunya_kimlikleri(dogum[M.A["N"]](jax.random.split(anahtar(M, "egitim", r))[0])))
    for r in range(plan["AKIS"] + 1):
        kok = anahtar(M, "eski-dunya" if r else "prova-eski", r)
        ekle_(f"eski/{r}", sum((dunya_kimlikleri(ayri(kok, jnp.arange(b, b + plan["ESKI"], dtype=jnp.int32))) for b in range(0, plan["ESKI_EN_COK"], plan["ESKI"])), []))
    ekle_("prova/B", dunya_kimlikleri(dogum[M.A["N"]](jax.random.split(anahtar(M, "prova-B", 0))[0])))
    for q in range(2):
        ekle_(f"prova/panel/{q}", panel_haritasi(M, dict(amac="prova-panel", akis=0, parti=q)))
    yeni = sum(v["n"] for v in g.values())
    for ad, no in OLCUM_SETLERI.items():
        ekle_(f"resmi/{ad}", panel_haritasi(M, dict(resmi=no)), True)
    for no, n in ESKI_PANEL.items():
        ekle_(f"eski_panel/{no}", sum((dunya_kimlikleri(dogum[M.A["OLC_N"]](jax.random.split(jax.random.fold_in(jax.random.PRNGKey(no), q))[0])) for q in range(n)), []), True)
    for no in ESKI_EGITIM:
        ekle_(f"eski_egitim/{no}", dunya_kimlikleri(dogum[M.A["N"]](jax.random.split(jax.random.PRNGKey(no))[0])), True)
    return dict(ozet=g, yeni_dunya=yeni, eski_dunya=sum(v["n"] for v in g.values()) - yeni, cakisma=0)


def deney_yurut(kok, A, plan, kaynak_bek, ders4f, *, gpu_sart=True, zorla=False, yalniz_prova=False, kanca=None, motor=None, surec=None, oyna=None):
    """Bütün akış. kanca(ad): testlerin belirli noktada kesinti üretmesi içindir. motor, surec ve oyna yalnız testlerde verilir."""
    kanca = kanca or (lambda ad: None)
    kaynak = Kaynak(kok, kaynak_bek, ders4f, A)
    yaz(f"Kaynaklar doğrulandı · {OGRENCI} · {kaynak.olcu['guncelleme']} güncelleme, {kaynak.olcu['gecis']} geçiş, Adam {kaynak.olcu['adam']} · {len(kaynak.iz) + len(kaynak.eski_iz)} dosya izleniyor · yalnız okunur")
    deney, yapi = kimlik_kur(A, plan, kaynak_bek, ders4f)
    klasor = Klasor(kok, deney)
    if (klasor.yol / "TAMAM.json").is_file():
        return bitmis_deney(klasor, kaynak, yapi)
    if gpu_sart:
        import jax
        if jax.default_backend() != "gpu":
            raise DersHatasi("JAX GPU görmüyor. Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU seç ve aynı hücreyi yeniden çalıştır. CPU'da başlatılmadı.")
    gecici = Path(tempfile.mkdtemp(prefix="dibekgoz4h_"))
    D = None
    try:
        M = motor or motor_kur(A, tohum_oku(kaynak.tohum)[0])
        M.PLAN = plan
        K, ortam = kaynak.ogrenci(M), surumler(M)
        yaz("Ortam: " + " · ".join(f"{k} {v}" for k, v in ortam.items()))
        ayri = {k: (ortam.get(k), v) for k, v in ders4f["ortam"].items() if ortam.get(k) != v}
        if ayri:
            yaz(f"Not: ortam 4F'den farklı ({ayri}). Kurulum değiştirilmedi; 3. ders dünyaları yeniden üretilemezse deney başlamaz.")
        yaz("▶ Ön kontrol (geçici kopyada; deney klasörüne ve kaynağa yazmaz)")
        prova, sonda = on_kontrol(M, K, kaynak, gpu_sart, gecici, surec, oyna)
        kanca("prova")
        if yalniz_prova:
            yaz("YALNIZ_PROVA açık: gerçek pilot başlatılmadı.")
            return None
        klasor.oturum_ac(zorla)
        if (klasor.yol / "yapilandirma.json").is_file():
            if klasor.json_oku("yapilandirma.json") != yapi:
                raise Cakisma("Deney klasöründeki protokol bu kodunkiyle aynı değil.")
        else:
            klasor.json_yaz("yapilandirma.json", yapi)         # Hipotez, marj, kural ve anahtarlar ilk sonuçtan önce mühürlenir.
        D = Isler(klasor, ortam)
        if not (klasor.yol / D.dosya("on_kontrol")).is_file():
            klasor.json_yaz(D.dosya("on_kontrol"), json.loads(json.dumps(dict(prova, ortam=ortam))))
        return _pilot(M, K, kaynak, klasor, yapi, D, sonda, gecici, gpu_sart, kanca, surec, oyna)
    except Exception as h:                                     # kesinti (KeyboardInterrupt) teknik hata sayılmaz
        durdu_yaz(klasor, D, h)
        raise
    finally:
        klasor.kapat()
        shutil.rmtree(gecici, ignore_errors=True)


def durdu_yaz(klasor, D, h):
    """DURDU kaydı: neden ve son güvenilir iş. Yazılamazsa asıl hatayı gizlemez."""
    try:
        k = dict(neden=f"{type(h).__name__}: {h}"[:1500], son_guvenilir_is=None if D is None else D.v.get("son"), tamamlanan=0 if D is None else len(D.v["isler"]), zaman=round(time.time()))
        if D is not None:
            D.v["durdu"].append(k); D.kaydet()
        klasor.json_yaz("DURDU.json", k)
        yaz(f"DURDU · {k['neden']} · son güvenilir iş: {k['son_guvenilir_is']}")
    except Exception:
        pass


def ag_dosyasi(D, kol, r):
    return D.dosya(f"ag_{kol}_{r}").replace(".json", ".npz")


def ag_oku(M, klasor, D, kol, r):
    """Kayıtlı ağırlık paketi (bayt) veya None. Eğitim kaydındaki ağırlık kimliğiyle aynı olmalıdır."""
    y, p = D.oku(f"egitim_{kol}_{r}"), klasor.yol / ag_dosyasi(D, kol, r)
    if y is None or not p.is_file():
        return None
    try:
        ham = p.read_bytes()
        return ham if ag_ac(ham, M.par0)[1]["agirlik"] == y["agirlik"] else None
    except BozukKayit:
        return None


def paketleri_olc(M, K, kaynak, klasor, D, adlar, acilis, isler, sonda, gecici, gpu, kanca, surec):
    """Yalnız eksik partiler, tek temiz süreçte. Her parti bitince ayrı kaydedilir."""
    eksik = [x for x in isler if D.oku(x["ad"]) is None]
    if not eksik and D.oku(acilis) is not None:
        return
    paket = {a: (ag_paketi(numpyye(M, K["par"]), dict(kol="F", akis=0)) if a == "F" else ag_oku(M, klasor, D, *a.split("_"))) for a in adlar}
    if any(v is None for v in paket.values()):
        raise BozukKayit("Değerlendirilecek ağırlık paketi eksik.")
    kim, bas = {a: ag_ac(h, M.par0)[1]["agirlik"] for a, h in paket.items()}, time.monotonic()
    yaz(f"▶ Temiz süreçte değerlendirme: {len(eksik)} eksik parti, {len(paket)} ağırlık paketi. Süreçte eski kayıt, hedef ve optimizer yok.")
    say = [0]

    def al(ad, veri):
        x = eksik[say[0]]
        panel_denetle(veri, M.A["OLC_N"], ad, x["ortam"], x["parti"])
        kanca(f"olcum/{ad}")
        D.yap(ad, lambda: dict(agirlik=kim[x["paket"]], panel=veri))
        say[0] += 1
        if say[0] % 16 == 0 or say[0] == len(eksik):
            kalan = (time.monotonic() - bas) / say[0] * (len(eksik) - say[0]) / 60
            yaz(f"  {say[0]}/{len(eksik)} parti · kalan ≈ {kalan:.0f} dk")
    y = temiz_degerlendir(M, K, kaynak.tohum, paket, eksik, sonda, gecici, gpu, al, surec)
    kanca(f"acilis/{acilis}")
    D.yap(acilis, lambda: dict({k: v for k, v in y.items() if k != "sure"}, agirlik=kim, parti=len(eksik)))


def akis_ogren(M, K, klasor, D, r, eksik, kanca, oyna):
    """Bir akışın eski kayıtları ve eksik kolları. Döner: 96 kaydın zayıf başvuruları; silmenin denetimi için."""
    plan, b = M.PLAN, time.monotonic()
    E, oz = eski_topla(M, K, r, plan, oyna)
    H, z, es = hedefler(E, r, plan)
    deste = sunum_destesi(plan["ESKI"], r, plan)
    oz.update(hedef=hedef_ozeti(H, z, es, E), deste=ozet256(deste))
    var = D.oku(f"eski_{r}")
    if var is not None and not (eski_ayni_mi(var, oz) and var["deste"] == oz["deste"] and var["hedef"]["es_ozeti"] == oz["hedef"]["es_ozeti"]):
        raise BozukKayit(f"{r}. akışın 96 eski kararı donmuş kaynaktan aynı biçimde yeniden üretilemedi. Eğitim sürdürülmedi.")
    if var is not None:
        yaz(f"  96 eski karar yeniden üretildi ve özetle doğrulandı ({'birebir' if var['tam_ozet'] == oz['tam_ozet'] else 'ayrık alanlar birebir, ondalıklar tolerans içinde'})")
    oz = D.yap(f"eski_{r}", lambda: oz)
    yaz(f"  Eski kararlar: {oz['kayit']} kayıt, {oz['yedek_dunya']} yedek dünya, {oz['oynanan_gecis']} geçiş (öğrenmesiz) · S−K hedef KL {bil(oz['hedef']['S_K'])}, T−K {bil(oz['hedef']['T_K'])}")
    kanca(f"eski/{r}")
    for kol in eksik:
        ad = f"egitim_{kol}_{r}"
        adlar = [D.dosya(f"devam_{kol}_{r}_{i}").replace(".json", ".npz") for i in range(2)]
        par, y = kol_egit(M, K, klasor, r, kol, E, H, deste, oz, dict(deney=klasor.yol.name, deneme=D.v["deneme"]), adlar, kanca)
        klasor.yaz(ag_dosyasi(D, kol, r), ag_paketi(par, dict(kol=kol, akis=r)))
        if D.oku(ad) is not None and D.oku(ad)["agirlik"] != y["agirlik"]:
            raise BozukKayit(f"{ad} yeniden kurulan ağırlık kayıtla aynı değil.")
        D.yap(ad, lambda: y)
        s = y["seri"][-1]
        yaz(f"  {kol} · 64 güncelleme bitti" .replace("64", str(plan["GUNCELLEME"])) + f" · eski dağılıma KL {bil(y['karar'][-1]['kl'])} · 0,05·eski/PPO gradyan oranı {bil(s['eski_ppo_orani'])} · içme {y['say']['icme']}, ölüm {y['say']['olum']}")
        kanca(f"egitildi/{ad}")
    return [weakref.ref(v) for v in E.values()] + [weakref.ref(v) for v in H.values()]


def silme_isi(M, K, klasor, D, r, zayif, sonda):
    """96 kayıt ve hedefler bırakıldı mı? Kaydedilen saf ağırlık paketi, optimizerli son durumla aynı kararı veriyor mu?"""
    gc.collect()
    canli = sum(z() is not None for z in zayif or [])
    if canli:
        raise DersHatasi(f"Eski kayıtların {canli} dizisi eğitimden sonra bellekte kaldı.")
    fark = {}
    for kol in OGRENEN:
        y = D.oku(f"egitim_{kol}_{r}")
        en = None
        for i in range(2):
            p = klasor.yol / D.dosya(f"devam_{kol}_{r}_{i}").replace(".json", ".npz")
            try:
                duz, m = dizi_paketi_ac(p.read_bytes(), DEVAM_SEMA)
                en = {k[6:]: v for k, v in duz.items() if k.startswith("S/par/")} if m["guncelleme"] == M.PLAN["GUNCELLEME"] else en
            except (OSError, BozukKayit):
                pass
        ham = ag_oku(M, klasor, D, kol, r)
        if en is None or ham is None or agirlik_id(en) != y["agirlik"]:
            raise BozukKayit(f"{kol}/{r} için eğitim sonu durumu veya ağırlık paketi doğrulanamadı.")
        fark[kol] = float(np.abs(karar_lp(M, K, en, sonda) - karar_lp(M, K, ag_ac(ham, M.par0)[0], sonda)).max())
        if fark[kol] != 0:
            raise DersHatasi("Aynı ağırlık aynı girdide farklı karar verdi.")
    return dict(akis=r, silinen_kayit=M.PLAN["ESKI"], bu_surecte=zayif is not None, bellekte_kalan_dizi=canli, karar_farki=fark, girdi=len(sonda["obs"]), diske_yazilan_eski_kayit=0)


def _pilot(M, K, kaynak, klasor, yapi, D, sonda, gecici, gpu, kanca, surec, oyna):
    plan, bas, sira = yapi["plan"], time.monotonic(), isler_sirasi(yapi["plan"])
    var = sum((klasor.yol / D.dosya(a)).is_file() for a in sira)
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum']} · kayıtlı iş {var}/{len(sira)} · klasör {DERS}/{klasor.yol.name}")
    dun = D.yap("dunyalar", lambda: dunyalari_denetle(M, plan))
    yaz(f"  Dünya çakışması yok: {dun['yeni_dunya']} yeni, {dun['eski_dunya']} eski harita")
    ak = range(1, plan["AKIS"] + 1)
    paketleri_olc(M, K, kaynak, klasor, D, ["F"], "acilis_F", [x for r in ak for x in panel_isleri("F", r, plan)], sonda, gecici, gpu, kanca, surec)
    for r in ak:
        kaynak.denetle()
        eksik = [kol for kol in OGRENEN if ag_oku(M, klasor, D, kol, r) is None]
        if eksik or D.oku(f"silme_{r}") is None:
            yaz(f"\n▶ Akış {r}/{plan['AKIS']} · eğitim: {', '.join(eksik) or 'tamam'} · geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM en çok {vram(M.jax)}")
            zayif = akis_ogren(M, K, klasor, D, r, eksik, kanca, oyna) if eksik else None
            kanca(f"silme/{r}")
            D.yap(f"silme_{r}", lambda: silme_isi(M, K, klasor, D, r, zayif, sonda))
            yaz("  96 eski kayıt ve hedefler silindi; ağırlık paketi silme öncesiyle aynı kararı veriyor")
    yaz("")
    paketleri_olc(M, K, kaynak, klasor, D, [f"{kol}_{r}" for r in ak for kol in OGRENEN], "acilis_ogrenen", [x for r in ak for kol in OGRENEN for x in panel_isleri(kol, r, plan)], sonda, gecici, gpu, kanca, surec)
    kaynak.denetle()
    D.v.update(vram=vram(M.jax), ana_bellek=ana_bellek())
    D.kaydet()
    yaz("\n▶ Karar ve rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v["deneme"], kanca)


def kayitlari_topla(klasor, yapi, deneme):
    """Rapor yalnız diskteki doğrulanmış kayıtlardan üretilir. Eksik, fazla, yinelenen, yer değiştirmiş veya başka ağırlığa ait kayıt hükmü durdurur."""
    plan, ek = yapi["plan"], "" if deneme == 1 else f".deneme{deneme}"
    sira = isler_sirasi(plan)
    bek = {f"{a}{ek}.json" for a in sira}
    var = {p.name for p in klasor.yol.glob("*.json") if p.name.startswith(IS_ON) and (".deneme" in p.name) == (deneme != 1) and (deneme == 1 or p.name.endswith(f"{ek}.json"))}
    if var != bek:
        raise BozukKayit(f"İş kayıtları beklenenle aynı değil. Eksik: {sorted(bek - var)[:5]} · fazla: {sorted(var - bek)[:5]}. Hüküm verilmedi.")
    y, ortam = {}, None
    for a in sira:
        q = klasor.json_oku(f"{a}{ek}.json")
        if q["is_"] != a or q["deney"] != klasor.yol.name or q["deneme"] != deneme or ortam not in (None, q["ortam"]):
            raise BozukKayit(f"{a} kaydı başka bir işe, denemeye veya ortama ait. Hüküm verilmedi.")
        ortam, y[a] = q["ortam"], q["veri"]
    kayitlari_denetle(y, yapi)
    return y, ortam


def kayitlari_denetle(y, yapi):
    A, plan = yapi["ayar"], yapi["plan"]
    adim, kay = plan["GUNCELLEME"] * A["MINI"] * A["GECIS"], yapi["kaynak"]
    for r in range(1, plan["AKIS"] + 1):
        for kol in KOLLAR:
            kim = kay["agirlik"] if kol == "F" else y[f"egitim_{kol}_{r}"]["agirlik"]
            for x in panel_isleri(kol, r, plan):
                q = y[x["ad"]]
                panel_denetle(q["panel"], A["OLC_N"], x["ad"], x["ortam"], x["parti"])
                if q["agirlik"] != kim or hashlib.sha256("".join(q["panel"]["dunya"]).encode()).hexdigest() != y["dunyalar"]["ozet"][f"panel/{r}/{x['ortam']}/{x['parti']}"]["sha256"]:
                    raise BozukKayit(f"{x['ad']} beklenen dünyalara veya ağırlığa ait değil. Hüküm verilmedi.")
        E = [y[f"egitim_{kol}_{r}"] for kol in OGRENEN]
        for kol, e in zip(OGRENEN, E):
            if (e["akis"], e["kol"], e["guncelleme"], e["adam"], e["say"]["gecis"], e["sunum"], len(e["seri"])) != (r, kol, plan["GUNCELLEME"], kay["adam"] + adim, yeni_deneyim(A, plan)["kol_basina"], plan["GUNCELLEME"] * plan["SUNUM"], plan["GUNCELLEME"]):
                raise BozukKayit(f"egitim_{kol}_{r} sayaçları plandakiyle aynı değil. Hüküm verilmedi.")
        if any(e["baslangic"] != E[0]["baslangic"] or e["deste"] != y[f"eski_{r}"]["deste"] or e["yuva_ozeti"] != E[0]["yuva_ozeti"] for e in E) or len({e["agirlik"] for e in E}) != len(E):
            raise BozukKayit(f"{r}. akışın kolları aynı başlangıç, deste ve yuvayı paylaşmıyor. Hüküm verilmedi.")
        if y[f"eski_{r}"]["kayit"] != plan["ESKI"] or y[f"eski_{r}"]["hedef"]["sabit_nokta"] or y[f"silme_{r}"]["bellekte_kalan_dizi"]:
            raise BozukKayit(f"{r}. akışın eski kayıtları kurala uymuyor. Hüküm verilmedi.")
    if len({y[f"eski_{r}"]["ayrik_ozet"] for r in range(1, plan["AKIS"] + 1)}) != plan["AKIS"]:
        raise BozukKayit("İki akış aynı eski kayıtları taşıyor. Hüküm verilmedi.")


def veri_dosyalari(klasor, yapi, deneme):
    ek = "" if deneme == 1 else f".deneme{deneme}"
    return ["yapilandirma.json"] + [f"{a}{ek}.json" for a in ("on_kontrol", *isler_sirasi(yapi["plan"]))] + [f"ag_{kol}_{r}{ek}.npz" for r in range(1, yapi["plan"]["AKIS"] + 1) for kol in OGRENEN]


def raporu_bitir(klasor, kaynak, yapi, deneme, kanca=lambda ad: None):
    C, dos = rapor_uret(klasor, yapi, deneme)
    kanca("rapor_hazir")
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    klasor.yaz(KOD_DOSYASI, kendi_kodu().encode())
    if (klasor.yol / "DURDU.json").is_file():               # eski durma kaydı kalır, ama çözüldüğü yazılır
        klasor.json_yaz("DURDU.json", dict(klasor.json_oku("DURDU.json"), sonradan_tamamlandi=True))
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, deneme=deneme, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(klasor, yapi, deneme), *RAPOR_DOSYALARI, KOD_DOSYASI]}, kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz)))
    goster(C, klasor)
    return C


def kendi_kodu():
    """Yürüyen hücrenin kendisi: temiz süreç bunu çalıştırır, koşu klasörüne kopyası konur."""
    try:
        k = get_ipython().user_ns["In"][-1]
        if KOD_OZETI in k and "def temiz_surec(" in k:
            return k
    except Exception:
        pass
    try:
        return Path(__file__).read_text("utf-8")
    except (NameError, OSError):
        raise DersHatasi("Hücrenin kendi kodu okunamadı; temiz süreç açılamıyor.") from None


def bitmis_deney(klasor, kaynak, yapi):
    """Ölçüm yapmadan doğrular ve raporu gösterir. Eksik rapor sağlam kayıtlardan yeniden üretilir; veri dosyası bozuksa durur."""
    t = klasor.json_oku("TAMAM.json")
    kotu = [a for a, h in t["dosyalar"].items() if not (klasor.yol / a).is_file() or ozet_dosya(klasor.yol / a) != h]
    veri = [a for a in kotu if a not in RAPOR_DOSYALARI]
    if veri:
        raise BozukKayit("Bitmiş deneyin veri dosyaları eksik veya değişmiş: " + ", ".join(veri) + ". Hiçbir dosyanın üzerine yazılmadı.")
    C, dos = rapor_uret(klasor, klasor.json_oku("yapilandirma.json"), t["deneme"])
    if kotu:
        klasor.oturum_ac()
        try:
            for a in kotu:
                p = klasor.yol / a
                if p.is_file():
                    h = p.read_bytes()
                    klasor.yaz(f"bozuk_{hashlib.sha256(h).hexdigest()[:8]}_{a}", h)
                klasor.yaz(a, dos[a])
                if ozet_dosya(p) != t["dosyalar"][a]:
                    raise BozukKayit(f"{a} yeniden üretildi ama özgün özetle aynı değil.")
        finally:
            klasor.kapat()
        yaz("Eksik veya bozuk rapor dosyaları sağlam kayıtlardan yeniden üretildi: " + ", ".join(kotu))
    kaynak.denetle()
    yaz("Bu deney daha önce tamamlanmış. Bütün dosyalar doğrulandı, ölçüm tekrarlanmadı.")
    goster(C, klasor)
    return C


# ═════════════ 15 · Rapor: yalnız doğrulanmış kayıtlardan ═════════════
RAPOR_OLCU = {"A": ("odul", "uzunluk", "basarim", "olum", "erken_olum", "icme_bolum", "icme128", "ilk_icme_sinirli", "dusuk_su_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "dusuk_can_payi", "hasar", "hasar_yaratik", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "yeme", "icme"),
              "B": ("toparlanma", "toparlanma_sinirli", "icme128", "ilk_icme_sinirli", "icme_bolum", "erken_olum", "odul", "uzunluk", "basarim", "olum", "dusuk_su_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "dusuk_can_payi", "hasar", "hasar_yaratik", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "yeme", "icme")}
KRIZ_ADI = dict(gorunur="su görünüyor", hic="su hiç görülmedi")
KRIZ_ADI.update({"1_8": "su 1–8 adım önce", "9_32": "su 9–32 adım önce", "33": "su 33+ adım önce"})


def birlestir(*h):
    return {k: sum((list(x[k]) for x in h), []) for k in h[0]}


def kriz_tablosu(P):
    """Doğal su krizleri, gruplara ve sonuçlara göre ham sayılar. Oran paydası sansürsüz krizlerdir."""
    y = {}
    for g in SU_GRUP:
        t = {s: int(sum(np.sum(h[f"kriz_su_{g}_{s}"]) for h in P)) for s in KRIZ_SONUC}
        n = t["basari"] + t["olum"] + t["doldu"]
        y[g] = dict(t, payda=n, icilen=int(sum(np.sum(h[f"kriz_icme_{g}"]) for h in P)), oran=t["basari"] / n if n else None)
    return y


def egitim_ozeti(E):
    """Bir kolun dört akıştaki eğitim ölçüleri. Seri: güncelleme başına, akış ortalaması."""
    ort = lambda k, dilim: [float(np.mean([q[k] for q in e["seri"][dilim] if q[k] is not None])) if any(q[k] is not None for q in e["seri"][dilim]) else None for e in E]
    n = len(E[0]["seri"])
    y = {k: ort(k, slice(0, n)) for k in (*SERI, "kosinus", "eski_ppo_orani", "guncelleme_normu")}
    y["kosinus_tanimsiz"] = [int(sum(q["kosinus_tanimsiz"] for q in e["seri"])) for e in E]
    y["ilk_eski_kl"], y["son_eski_kl"] = [e["seri"][0]["eski_kl"] for e in E], [e["seri"][-1]["eski_kl"] for e in E]
    y["karar_kl"] = [[k["guncelleme"], *(float(np.mean([e["karar"][i][a] for e in E])) for a in KARAR_SERI)] for i, k in enumerate(E[0]["karar"])]
    y["eylem"] = np.mean([e["karar"][-1]["eylem"] for e in E], 0).tolist()
    y.update(son_kl_akis=[e["karar"][-1]["kl"] for e in E], agirlik_uzakligi=[e["uzaklik"] for e in E], say={k: [int(e["say"][k]) for e in E] for k in E[0]["say"]}, guncelleme_sn=[e["guncelleme_sn"] for e in E], bolum_odul=[e["kes"]["bolum_odul"] / e["say"]["bolum"] if e["say"]["bolum"] else None for e in E])
    return y


def sonuc_kur(y, ortam, yapi, deneme, prova):
    plan, ak = yapi["plan"], range(1, yapi["plan"]["AKIS"] + 1)
    P = {o: {kol: [birlestir(*(y[f"olcum_{kol}_{r}_{o}_{q}"]["panel"] for q in range(plan["PARTI"]))) for r in ak] for kol in KOLLAR} for o in ORTAMLAR}
    O, T, ham, bec, dusen, kr = {}, {}, {}, {}, {}, {}
    for o in ORTAMLAR:
        for r in range(len(ak)):
            if any(P[o][kol][r]["dunya"] != P[o]["F"][r]["dunya"] for kol in KOLLAR):
                raise BozukKayit("Kollar aynı dünyalarda ölçülmemiş. Hüküm verilmedi.")
        O[o] = {kol: [olculer(h, o) for h in P[o][kol]] for kol in KOLLAR}
        ad = list(O[o]["F"][0])
        T[o] = {f"{a}−{b}": fark_tablosu({k: np.stack([p[k] - q[k] for p, q in zip(O[o][a], O[o][b])]) for k in ad}, plan["BOOT"]) for a, b in CIFTLER}
        ham[o] = {kol: {k: dict(akis=[float(q[k].mean()) for q in O[o][kol]], toplam=float(sum(q[k].sum() for q in O[o][kol])), n=int(sum(len(q[k]) for q in O[o][kol]))) for k in ad} for kol in KOLLAR}
        say = {kol: {b: (int(ham[o][kol][f"beceri/{b}"]["toplam"]), ham[o][kol][f"beceri/{b}"]["n"]) for b in BASARIMLAR} for kol in KOLLAR}
        bec[o] = say
        dusen[o] = {kol: dusen_beceriler(BASARIMLAR, say[kol], say["F"]) for kol in OGRENEN}
        kr[o] = {kol: kriz_tablosu(P[o][kol]) for kol in KOLLAR}
    egt = {kol: egitim_ozeti([y[f"egitim_{kol}_{r}"] for r in ak]) for kol in OGRENEN}
    d = yeni_deneyim(yapi["ayar"], plan)
    sayac = dict(yeni_gecis=sum(y[f"egitim_{kol}_{r}"]["say"]["gecis"] for kol in OGRENEN for r in ak), yeniden_sunum=sum(y[f"egitim_{kol}_{r}"]["sunum"] for kol in OGRENEN for r in ak), eski_toplama=sum(y[f"eski_{r}"]["oynanan_gecis"] for r in ak),
                 degerlendirme=int(sum(np.sum(h["uzunluk"]) for o in ORTAMLAR for kol in KOLLAR for h in P[o][kol])))
    if sayac["yeni_gecis"] != d["toplam"] or sayac["yeniden_sunum"] != d["yeniden_sunum"]:
        raise BozukKayit("Toplam deneyim sayaçları plandakiyle aynı değil. Hüküm verilmedi.")
    ko = [v for v in egt["K"]["eski_ppo_orani"]]
    C = dict(sema=SONUC_SEMA, ders=DERS, ogrenci=OGRENCI, kod=[KOD_SURUMU, KOD_OZETI], deneme=deneme, ortam=ortam, on_kontrol=prova, kaynak=yapi["kaynak"], plan=plan, sayac=sayac, ham=ham, fark=T, beceri=bec, dusen_beceri=dusen, kriz=kr, egitim=egt,
             eski=[{k: v for k, v in y[f"eski_{r}"].items() if k != "sayisal"} for r in ak], silme=[y[f"silme_{r}"] for r in ak], acilis=dict(F=y["acilis_F"], ogrenen=y["acilis_ogrenen"]), dunyalar={k: v for k, v in y["dunyalar"].items() if k != "ozet"},
             etki=dict(K_gradyan_orani=ko, cok_kucuk=bool(np.median(ko) < .01), son_kl={kol: egt[kol]["son_kl_akis"] for kol in OGRENEN}), sifir_fark={f"{o}/{c}": bool(all(v["ortalama"] == 0 and v["ar95"] == [0, 0] for v in t.values())) for o in T for c, t in T[o].items()})
    C["karar"] = karar_ver(T, {o: dusen[o]["K"] for o in ORTAMLAR})
    return C


def oc(k):
    return 100. if k in YUZDE else 1.


def deg(k, v):
    n = 2 if k == "odul" or k in ("basarim", "komur", "demir", "elmas", "arac", "zombi") else 1
    return "yok" if v is None else tr(oc(k) * v, n)


def far(k, q):
    return "yok" if q is None else f"{deg(k, q[0])} … {deg(k, q[1])}"


def rapor_yaz(C):
    s, k, F = [], C["karar"], C["fark"]
    birim = lambda a: OLCU_ADI[a] + (" (%)" if a in YUZDE else "")

    def tablo(bas, satir):
        s.extend(["| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas)] + ["| " + " | ".join(map(str, x)) + " |" for x in satir] + [""])
    s += [f"# Dibekgoz 006B · Ders 4H · Eski beceriyi koruyarak yeni ihtiyaca uyum", "", f"Kod {C['kod'][0]} ({C['kod'][1]}) · öğrenci {C['ogrenci']} · dört akış, akış ve ortam başına {C['ham']['A']['F']['odul']['n'] // C['plan']['AKIS']} eşli dünya", "", "## 1 · Karar", "", f"**{k['hukum']}**", ""]
    s += [f"- {x}" for x in k["yorum"]] + [f"- {k['ilerleme']}", ""]
    ust = lambda b: "yüzde puan" if b["olcu"] in YUZDE else ""
    tablo(["Birincil kıyas", "Marj", "Ortalama", "Bootstrap %99", "t(3) %99", "Tek akış çıkarınca", "Hüküm"],
          [[b["ad"] + (f" ({ust(b)})" if ust(b) else ""), "> " + deg(b["olcu"], b["marj"]) + (f", ort. ≥ +{deg(b['olcu'], b['nokta'])}" if b["nokta"] is not None else ""), deg(b["olcu"], b["sonuc"]["ortalama"]), far(b["olcu"], b["sonuc"]["ar99"]), far(b["olcu"], b["sonuc"]["t99"]),
            " / ".join(deg(b["olcu"], v) for v in b["sonuc"]["birini_cikaran"]), b["hukum"]] for b in k["birincil"]])
    s += ["A: normal Craftax Classic. B: her bölüm su 3 ile başlar. " + " ".join(f"{a}: {b}." for a, b in KOL_ADI.items()), "", "## 2 · Akış başına birincil ölçüler", ""]
    for o, a in (("B", "toparlanma"), ("A", "odul"), ("A", "uzunluk"), ("B", "uzunluk")):
        tablo([f"{o} · {birim(a)}", *(f"akış {i + 1}" for i in range(C["plan"]["AKIS"])), "ortalama", "ham"], [[kol, *(deg(a, v) for v in q["akis"]), deg(a, float(np.mean(q["akis"]))), f"{int(q['toplam'])}/{q['n']}" if a in YUZDE else f"toplam {tr(q['toplam'], 0)}, {q['n']} bölüm"] for kol in KOLLAR for q in [C["ham"][o][kol][a]]])
    s += ["## 3 · Farklar", "", "Parantez içi %95 bootstrap aralığıdır. Birincil beş dışındaki her sayı ikincildir.", ""]
    for o in ORTAMLAR:
        tablo([f"{o} · ölçü", *KOLLAR], [[birim(a), *(deg(a, float(np.mean(C["ham"][o][kol][a]["akis"]))) for kol in KOLLAR)] for a in RAPOR_OLCU[o]])
        on = (("toparlanma",) if o == "B" else ()) + ("odul", "uzunluk", "basarim", "erken_olum", "icme128", "ilk_icme_sinirli", "dusuk_su_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "hasar")
        tablo([f"{o} · fark", *F[o]], [[birim(a), *(f"{deg(a, q[a]['ortalama'])} ({far(a, q[a]['ar95'])})" for q in F[o].values())] for a in on])
        tablo([f"{o} · yaşam farkı", "Ortalama", "Bootstrap %95", "t(3) %95", "Akışlar"], [[c, deg("uzunluk", q["uzunluk"]["ortalama"]), far("uzunluk", q["uzunluk"]["ar95"]), far("uzunluk", q["uzunluk"]["t95"]), " / ".join(deg("uzunluk", v) for v in q["uzunluk"]["akis"])] for c, q in F[o].items()])
    s += ["İçme ve toparlanma süreleri 128 geçişle sınırlı ortalamadır: içmeyen veya erken ölen dünya 128 sayılır. İlk içme oyunun kendi başarım kaydından okunur.", "", "## 4 · Ortak beceriler", ""]
    for o in ORTAMLAR:
        n = C["beceri"][o]["F"][BASARIMLAR[0]][1]
        tablo([f"{o} · beceri (n = {n})", *KOLLAR, "K−F puan (%95)", "P−F puan (%95)", "K−P puan (%95)"], [[b, *(C["beceri"][o][kol][b][0] for kol in KOLLAR), *(f"{tr(100 * q['ortalama'], 1)} ({tr(100 * q['ar95'][0], 1)} … {tr(100 * q['ar95'][1], 1)})" for c in ("K−F", "P−F", "K−P") for q in [F[o][c][f"beceri/{b}"]])] for b in BASARIMLAR])
        s += [f"F'de en az %80 olup en az 5 puan düşen beceriler: " + " · ".join(f"{kol}: {', '.join(v) or 'yok'}" for kol, v in C["dusen_beceri"][o].items()) + ".", ""]
    s += ["## 5 · A'da doğal su krizleri (ikincil)", ""]
    tablo(["Kriz başlarken", *(f"{kol}: toparlanan / değerlendirilen (sansür)" for kol in KOLLAR)], [[KRIZ_ADI[g], *(f"{q['basari']}/{q['payda']} ({q['sansur']}) {yz(q['oran'])}" for kol in KOLLAR for q in [C["kriz"]["A"][kol][g]])] for g in SU_GRUP])
    s += ["Kollar farklı krizlere girer; bu oranlar eşli değildir. Yön bilgisinin kullanıldığı sonucu çıkarılamaz.", "", "## 6 · Eğitim: eski karar kaybı ne kadar etkiliydi?", ""]
    E, L = C["egitim"], lambda v: " / ".join(bil(x) for x in v)
    tablo(["Kol", "Son eski dağılıma KL (akışlar)", "0,05·eski / PPO gradyan normu", "PPO normu", "Eski norm", "Kosinüs", "Tanımsız kosinüs", "Kırpılan adım", "En olası eylemi değişen eski karar"],
          [[kol, L(q["son_kl_akis"]), L(q["eski_ppo_orani"]), L(q["gr_ppo"]), L(q["gr_eski"]), " / ".join(tr(v) for v in q["kosinus"]), sum(q["kosinus_tanimsiz"]), yz(float(np.mean(q["kirpildi"]))), yz(q["karar_kl"][-1][3])] for kol, q in E.items()])
    tablo(["Güncelleme", *(f"{kol}: eski 96 kararda KL" for kol in OGRENEN)], [[x[0], *(bil(E[kol]["karar_kl"][i][1]) for kol in OGRENEN)] for i, x in enumerate(E["K"]["karar_kl"])])
    tablo(["17 eylemde ortalama olasılık değişimi", *range(17)], [[kol, *(tr(100 * v, 1) for v in E[kol]["eylem"])] for kol in OGRENEN])
    h = [q["hedef"] for q in C["eski"]]
    s += [f"S ile K hedefi arasındaki KL: {L([q['S_K'] for q in h])}; T ile K: {L([q['T_K'] for q in h])}. P'nin satırında katsayı 0'dır; KL yalnız ölçülmüştür.",
          ("K'da eski karar gradyanının payı PPO gradyanının %1'inden küçüktür: müdahale çok zayıftır ve sonuçlar bu zayıflıkla okunmalıdır." if C["etki"]["cok_kucuk"] else "K'da eski karar gradyanının payı PPO gradyanının %1'inden büyüktür.") + f" Eğitim sonunda eski kararlara KL, akış ortalaması: P {bil(float(np.mean(E['P']['son_kl_akis'])))}, K {bil(float(np.mean(E['K']['son_kl_akis'])))}. T'nin kötüleşmesi tek başına K lehine kanıt değildir.", "",
          "## 7 · Deneyim, silme ve denetimler", ""]
    y, a = C["sayac"], C["acilis"]
    s += [f"- Yeni öğrenme geçişi {y['yeni_gecis']}; eski karar yeniden sunumu {y['yeniden_sunum']}; eski kayıt toplama {y['eski_toplama']} geçiş ve değerlendirme {y['degerlendirme']} geçiş (ikisi de öğrenmesiz).",
          f"- Eski kayıt: akış başına {C['plan']['ESKI']} karar; yedek dünya {', '.join(str(q['yedek_dunya']) for q in C['eski'])}. Kayıtlar diske yazılmadı; eğitimden sonra bellekte kalan dizi {sum(q['bellekte_kalan_dizi'] for q in C['silme'])}.",
          f"- Silme öncesi durum ile saf ağırlık paketi arasında karar farkı {max(max(q['karar_farki'].values()) for q in C['silme'])}; ayrı temiz süreçte en büyük log olasılık farkı {bil(max(max(q['karar_farki'].values()) for q in a.values()))}. Temiz sürecin açtığı veri dosyaları: yalnız ağırlık paketleri, 64 yuva ve sınama girdisi.",
          "- 64 yuva bütün kollarda kaynak içeriğiyle açık ve salt okunurdu; silinmedi. Bu, 3. dersin olağan eğitiminden farklı bir deney kısıtıdır. Bütün belleğin silindiği veya bir anının ağırlıklara yerleştiği söylenemez.",
          f"- Dünyalar: {C['dunyalar']['yeni_dunya']} yeni başlangıç haritası, {C['dunyalar']['eski_dunya']} eski haritayla ve birbiriyle çakışma yok.",
          "- 3. ders resmî dünyaları: " + " · ".join(f"{q} ödül {tr(v['odul'])}, yaşam {tr(v['yasam'], 1)}, {v['odul_yasam_ayni']}/{v['dunya']} dünya aynı" for q, v in C["on_kontrol"]["resmi"].items()) + ".", "",
          "## 8 · Sınırlar", "", "Ortam: " + ", ".join(f"{q} {v}" for q, v in sorted(C["ortam"].items())) + ".", "",
          "Dört akış aynı öğrenciden türedi; dünya sayısı bağımsız eğitim sayısı değildir. B yapay bir başlangıçtır. Bu pilot yalnız beceri korumasını sınar; bellek mimarisi, yön bilgisi veya yeni sinir yolu gereksinimi hakkında hüküm vermez. Ana öğrenci değişmedi.", ""]
    return "\n".join(s)


def csv_(satir):
    return ("\n".join(";".join(str(v) for v in x) for x in satir) + "\n").encode()


def rapor_uret(klasor, yapi, deneme):
    y, ortam = kayitlari_topla(klasor, yapi, deneme)
    prova = klasor.json_oku("on_kontrol.json" if deneme == 1 else f"on_kontrol.deneme{deneme}.json")
    C = duzgun(sonuc_kur(y, ortam, yapi, deneme, prova))
    n = yapi["plan"]["AKIS"]
    akis = [["ortam", "kol", "olcu", *(f"akis{i + 1}" for i in range(n)), "toplam", "n"]] + [[o, kol, a, *q["akis"], q["toplam"], q["n"]] for o in ORTAMLAR for kol in KOLLAR for a, q in C["ham"][o][kol].items()]
    karar = [["kiyas", "marj", "nokta", "ortalama", "boot99_alt", "boot99_ust", "t99_alt", "t99_ust", "boot95_alt", "boot95_ust", *(f"akis{i + 1}" for i in range(n)), "hukum"]] + [[b["ad"], b["marj"], b["nokta"], b["sonuc"]["ortalama"], *b["sonuc"]["ar99"], *(b["sonuc"]["t99"] or ["", ""]), *b["sonuc"]["ar95"], *b["sonuc"]["akis"], b["hukum"]] for b in C["karar"]["birincil"]]
    js = lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode()
    return C, {f"{DERS}.json": js(C), f"{DERS}.md": rapor_yaz(C).encode(), "ortam.json": js(ortam), "akis_olculeri.csv": csv_(akis), "karar_tablosu.csv": csv_(karar)}


def goster(C, klasor):
    yaz("\n" + (klasor.yol / f"{DERS}.md").read_text("utf-8").split("\n## 2 · ")[0] + f"\n… Raporun tamamı: Dibekgoz/006B/{DERS}/{klasor.yol.name}/{DERS}.md")
    yaz(f"\n✔ TAMAMLANDI · hüküm: {C['karar']['hukum']} · ana öğrenci ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · sonraki ders başlatılmadı · GitHub'a gönderim yok")


# ═════════════ 16 · Giriş ═════════════
def basla():
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4H · eski beceriyi koruyarak yeni ihtiyaca uyum")
    os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")      # temiz değerlendirme süreci aynı GPU'yu paylaşır
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. Önceki derslerin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    deney, _ = kimlik_kur(AYAR, PLAN, KAYNAK, DERS4F)
    if not (kok / DERS / deney / "TAMAM.json").is_file():
        kurulum()
    try:
        deney_yurut(kok, AYAR, PLAN, KAYNAK, DERS4F, zorla=ZORLA_DEVAM, yalniz_prova=YALNIZ_PROVA)
    except KeyboardInterrupt:
        yaz("Durduruldu. Tamamlanan işler ve her sekiz güncelleme kayıtlı; aynı hücreyi çalıştırınca kaldığı yerden sürer.")
    except DersHatasi:
        raise
    except Exception as h:
        if "RESOURCE_EXHAUSTED" in str(h):
            raise DersHatasi("GPU belleği yetmedi. Deney küçültülmedi. Oturumu yeniden başlatıp aynı hücreyi çalıştır.") from None
        raise
    finally:
        try:
            gdrive.flush_and_unmount()
        except Exception as h:
            yaz(f"Uyarı: Drive eşitlemesi kapanışta doğrulanamadı ({type(h).__name__}).")


if __name__ == "__main__":
    try:
        temiz_surec() if "DIBEKGOZ_4H_TEMIZ" in os.environ else basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None