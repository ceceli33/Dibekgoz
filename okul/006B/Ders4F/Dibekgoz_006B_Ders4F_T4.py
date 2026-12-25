# AkbasCore · Dibekgoz 006B · Ders 4F · Hangi deneyim saklanmalı, gelecek ihtiyaçlar nasıl öğrenilmeli? · Tek hücre
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.
# T4 GPU seç ve bir kez çalıştır. Kısa ön kontrol geçerse gerçek pilot aynı çalıştırmada başlar.

# ───────────── İSTEĞE BAĞLI AYARLAR (dokunmak gerekmez) ─────────────
YALNIZ_PROVA = False     # True: yalnız ön kontrolü yapar, deneyi başlatmaz.
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.
# ────────────────────────────────────────────────────────────────────

import dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import shutil, subprocess, sys, time, uuid
from pathlib import Path
from types import SimpleNamespace
import numpy as np

KOD_SURUMU = "006B-Ders4F-1.0"
KOD_OZETI = "87f2869eec7cbcef"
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
# Ders 4F'nin kapılı yolu: 32 boyutlu kısa süreli durum; tahmin ufukları 8 ve 32 gerçek geçiş. Boyut bir pilot bütçesidir, kapasite sınırı değildir.
DURUM, TAHMIN_UFUK = 32, (8, 32)
YARD_PAR = ("yp_w", "yp_b")                               # yalnız tahmin başlığı
KAPI_PAR = ("yz_w", "yz_b", "yr_w", "yr_b", "yc_w", "yc_b", "yo_w", "yo_b", "yv_w", *YARD_PAR)
KAPI_ISARET = "yz_w"
# Aşama I'de yeniden kurulan 4E izi: m[t+1] = KALAN · m[t] + YENI · stop_gradient(h[t]); ek yolun girişi x + KAT · m. Araştırmacının belirlediği sabit üstel özet, öğrenilen parametre değil.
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
SECIM_ALANLARI = IZ_ALANLARI + ("av",)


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


# ═════════════ 4 · Öğrenci, oyun ve öğrenme (JAX) ═════════════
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

    def guclu(x):      # Zayıf tipli Python skalerlerini sabit tipli dizilere çevirir. Yeniden derlemeyi önler.
        return jax.tree_util.tree_map(lambda y: lax.convert_element_type(y, jnp.asarray(y).dtype), x)

    def sec(k, x, y):
        return jax.tree_util.tree_map(lambda a, b: jnp.where(k.reshape((-1,) + (1,) * (a.ndim - 1)), a, b), x, y)

    # ── Ağ ──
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

    # ── Oyun ──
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

    # ── İhtiyaç ölçüsü, geçmiş izi ve ölçüm takibi ──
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

    def dizi_oku(p, B, maske, o, gecici, bas):
        """Gözlem dizisi (T, n) üzerinde geçmiş izini sıfırdan yeniden üretir. bas: bölümün ilk kararı. Ortam yürütülmez."""
        def adim(m, x):
            o, gc, b = x
            m = m * (1 - b.astype(jnp.float32))[:, None]
            c, ic = ag_tam(p, B, maske, o, gc, m=m)
            return iz_guncelle(m, ic["h"]), (jax.nn.log_softmax(c[0]), m)
        return lax.scan(adim, iz_bos(o.shape[1]), (o, gecici, bas))[1]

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

    # ── Sonuç etiketi: her gözlem için sonraki H adımda, aynı bölüm içinde ne oldu? ──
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

    # ── Yeni bellek yazımı: güncelleme sonunda, belirli sırayla, tek kez ──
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

    # ── PPO kaybı ──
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

    # ── Bir güncelleme: T vektör adımı oyna → öğren → belleğe yaz ──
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

    def blok(S):
        return blok_iz(S)[:2]

    # ── Ders 4F: öğrenilen kapılı kısa süreli durum, gelecek tahmini ve dizi eğitimi ──
    UFUKLAR, sg = tuple(TAHMIN_UFUK), lax.stop_gradient

    def gercek_q(o):
        """Gözlemdeki can, besin, su ve enerji: gerçek üst sınır 9 ile [0, 1]. Gözlem 16 bit kayan noktadan geldiği için önce tam sayıya döner."""
        return jnp.clip(jnp.round(o[..., IHTIYAC].astype(jnp.float32) * 10.) / 9., 0., 1.)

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

    def dizi_ileri(p, B, maske, obs, gecici, m0, bitti):
        """(T, n) dizisi, güncel parametrelerle baştan kurulur. m0: blok başında taşınan durum, sabit. bitti[t]: t geçişinden sonra yeni bölüm başlar; durum ve gradyan orada kesilir.
        Zamansal olmayan temel ağ bütün satırlar için bir kez hesaplanır; yalnız kapılı hücre adım adım yürür."""
        T_, n = bitti.shape
        duz = lambda x: x.reshape((T_ * n,) + x.shape[2:])
        (l, v, risk, w), ic = ag_tam(p, B, maske, duz(obs), duz(gecici))
        if KAPI_ISARET not in p:
            return dict(logit=l, v=v, risk=risk, x=ic["x"])

        def adim(m, y):
            x, g, b = y
            m2, bb, z, k = hucre(p, x, g, m, maske[4])
            return m2 * (1 - b.astype(jnp.float32))[:, None], (m, m2, bb, z, k)
        _, (once, sonra, bb, z, k) = lax.scan(adim, sg(m0), (sg(ic["x"]).reshape(T_, n, -1), gecici, bitti))
        bb = duz(bb)
        return dict(logit=l + maske[3] * (bb @ p["yv_w"]), v=v, risk=risk, x=ic["x"], temel=l, b=bb, m_once=duz(once), m_sonra=duz(sonra), z=duz(z), k=duz(k), tahmin=bb @ p["yp_w"] + p["yp_b"])

    def gelecek(q, q2, bitti, olum):
        """t kararından sonraki 8 ve 32 geçişin gerçek sonucu. q: karar anındaki, q2: geçişten sonraki ve sıfırlama ÖNCESİNDEKİ dört kaynak.
        Durum değişimi yalnız k geçiş aynı bölümde ve sonunda canlıysa; ölüm etiketi aralıkta ölüm varsa 1, k geçiş yaşayarak bittiyse 0, ikisi de değilse bilinmez."""
        T_, n = bitti.shape
        UZAK = jnp.int32(10 ** 6)

        def geri(c, x):
            b, ol = x
            kb, ko = jnp.where(b, 1, c[0] + 1), jnp.where(b, jnp.where(ol, 1, UZAK), c[1] + 1)
            return (kb, ko), (kb, ko)
        uz = jnp.full(n, 10 ** 6, jnp.int32)
        _, (kb, ko) = lax.scan(geri, (uz, uz), (bitti, olum), reverse=True)      # kaçıncı geçişte bölüm bitiyor / ölüyor
        kalan, y = (T_ - jnp.arange(T_))[:, None], {}
        for h in UFUKLAR:
            ol = ko <= h
            sag = (kalan >= h) & (kb >= h) & ~ol
            son = jnp.concatenate([q2[h - 1:], jnp.zeros((min(h - 1, T_), n, 4), jnp.float32)], 0)
            y[f"d{h}"], y[f"s{h}"] = jnp.where(sag[..., None], son - q, 0.), sag
            y[f"o{h}"], y[f"g{h}"] = ol, sag | ol
        return y

    def tahmin_kaybi(tah, y):
        """Her ufukta 0,5 · maskeli kare hata + 0,5 · ölüm BCE; iki ufkun ortalaması. Boş terim sıfırdır ve sayılır."""
        top, olc_ = 0., {}
        for i, h in enumerate(UFUKLAR):
            s, g, ol = [y[f"{a}{h}"].reshape(-1).astype(jnp.float32) for a in "sgo"]
            l = tah[:, 5 * i + 4]
            kare = (jnp.square(jnp.tanh(tah[:, 5 * i:5 * i + 4]) - y[f"d{h}"].reshape(-1, 4)) * s[:, None]).sum() / jnp.maximum(4 * s.sum(), 1.)
            bce = ((jax.nn.softplus(l) - ol * l) * g).sum() / jnp.maximum(g.sum(), 1.)
            top = top + (.5 * kare + .5 * bce) / len(UFUKLAR)
            olc_.update({f"kare{h}": kare, f"bce{h}": bce, f"bos_terim{h}": (s.sum() == 0).astype(jnp.float32) + (g.sum() == 0).astype(jnp.float32)})
        return top, olc_

    def ppo_kaybi(c, x):
        """3. dersin PPO kaybı, dizi satırları üzerinde: aynı terimler, aynı katsayılar."""
        d = lambda q: q.reshape((-1,) + q.shape[2:])
        lp = jax.nn.log_softmax(c["logit"])
        yeni = jnp.take_along_axis(lp, d(x["a"])[:, None], 1)[:, 0]
        lr = yeni - d(x["lp"])
        oran_, ham_av = jnp.exp(lr), d(x["av"])
        av = (ham_av - ham_av.mean()) / (ham_av.std() + 1e-8)
        pol = -jnp.minimum(oran_ * av, jnp.clip(oran_, 1 - A["KIRP"], 1 + A["KIRP"]) * av).mean()
        deger = .5 * jnp.square(c["v"] - d(x["getiri"])).mean()
        ent = -(jnp.exp(lp) * lp).sum(-1).mean()
        y, g = d(x["y"]).astype(jnp.float32), d(x["gecerli"]).astype(jnp.float32)
        bce = ((jax.nn.softplus(c["risk"]) - y * c["risk"]) * g).sum() / jnp.maximum(g.sum(), 1.)
        top = pol + A["DEGER"] * deger - A["ENT"] * ent + A["RISK"] * bce
        return top, dict(politika=pol, deger=deger, entropi=ent, risk=bce, kl=(jnp.exp(lr) - 1 - lr).mean(), kirpilan=(jnp.abs(oran_ - 1) > A["KIRP"]).astype(jnp.float32).mean())

    def kayip_dizi(p, B, x, m0, maske, kat):
        c = dizi_ileri(p, B, maske, x["obs"], x["gecici"], m0, x["bitti"])
        top, b = ppo_kaybi(c, x)
        if KAPI_ISARET in p:                       # B ve D'de aynı hesap sıfır katsayıyla yapılır.
            y, e = tahmin_kaybi(c["tahmin"], x)
            top, b = top + kat * y, dict(b, tahmin=y, **e)
        return top, b

    def norm_(t):
        return jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(t)))

    def adam_dizi(p, ad, g, yard):
        """Tek global kırpma, tek adım. Eski parametreler eski sayacı, yolun parametreleri kendi sıfırdan başlayan sayacını kullanır. yard = 0: tahmin başlığı ve momentleri donuktur."""
        if KAPI_ISARET not in p:
            q, ad2, n = adam(p, ad, g)
            return q, ad2, dict(gradyan=n, gr_eski=n, olcek=jnp.minimum(1., A["GRAD"] / (n + 1e-8)), olcek_eski=jnp.minimum(1., A["GRAD"] / (n + 1e-8)))
        n, eski = norm_(g), norm_({k: v for k, v in g.items() if k not in KAPI_PAR})
        olcek = jnp.minimum(1., A["GRAD"] / (n + 1e-8))
        t, ty, th = ad["t"] + 1, ad["t_yol"] + 1, ad["t_yard"] + yard.astype(jnp.int32)
        c = {s: (1 - .9 ** jnp.maximum(q, 1).astype(jnp.float32), 1 - .999 ** jnp.maximum(q, 1).astype(jnp.float32)) for s, q in (("e", t), ("y", ty), ("h", th))}
        p2, m2, v2 = {}, {}, {}
        for k in p:
            c1, c2 = c["h" if k in YARD_PAR else "y" if k in KAPI_PAR else "e"]
            m_, v_ = .9 * ad["m"][k] + .1 * olcek * g[k], .999 * ad["v"][k] + .001 * jnp.square(olcek * g[k])
            q = p[k] - A["LR"] * (m_ / c1) / (jnp.sqrt(v_ / c2) + 1e-5)
            if k in YARD_PAR:
                m_, v_, q = [jnp.where(yard > 0, a, b) for a, b in ((m_, ad["m"][k]), (v_, ad["v"][k]), (q, p[k]))]
            p2[k], m2[k], v2[k] = q, m_, v_
        yol = norm_({k: g[k] for k in KAPI_PAR if k not in YARD_PAR})
        return p2, dict(m=m2, v=v2, t=t, t_yol=ty, t_yard=th), dict(gradyan=n, gr_eski=eski, gr_yol=yol, gr_yard=norm_({k: g[k] for k in YARD_PAR}), olcek=olcek, olcek_eski=jnp.minimum(1., A["GRAD"] / (eski + 1e-8)))

    def blok_dizi(S, ay):
        """Ders 4F güncellemesi. Oyun, avantaj, risk etiketi ve yuva yazımı 3. dersteki gibidir; rastgele akış sırası da aynıdır. Fark: minibatch'ler bütün dünya dizileridir ve ek yol dizinin başından kurulur.
        ay: gec (önceki durum açık mı), kat (tahmin kaybı katsayısı), yard (tahmin başlığı öğreniyor mu)."""
        p, B, yol = S["par"], S["bellek"], KAPI_ISARET in S["par"]
        k, kr, kp = jax.random.split(S["anahtar"], 3)
        maske = jnp.concatenate([jnp.ones(4, jnp.float32), ay["gec"][None]])

        def adim(c, k):
            d, o, gc, bol, m = c
            k1, k2, k3 = jax.random.split(k, 3)
            if yol:
                (logit, v, risk, w), ic = ag_yol(p, B, maske, o, gc, m)
                m2, yk = ic["m"], dict(kapi_z=ic["z"].mean(), kapi_o=ic["k"].mean(), z_doygun=((ic["z"] < .05) | (ic["z"] > .95)).astype(jnp.float32).mean(), o_doygun=((ic["k"] < .05) | (ic["k"] > .95)).astype(jnp.float32).mean(),
                                       durum_rms=jnp.sqrt(jnp.square(ic["m"]).mean()), katki_rms=jnp.sqrt(jnp.square(ic["katki"]).mean()), temel_rms=jnp.sqrt(jnp.square(ic["temel"] - ic["temel"].mean(-1, keepdims=True)).mean()))
            else:
                logit, v, risk, w = ag(p, B, maske, o, gc)
                m2, yk = m, {}
            a = jax.random.categorical(k1, logit).astype(jnp.int32)
            lp = jnp.take_along_axis(jax.nn.log_softmax(logit), a[:, None], 1)[:, 0]
            o2, d2, e = oyna(k2, d, o, a, N)
            gc2 = gecici_yap(a, e["fark"])
            v_son = lax.cond(e["sure"].any(), lambda: ag(p, B, ACIK, o2, gc2)[1], lambda: jnp.zeros(N, jnp.float32))
            uz, od, b = bol["uzunluk"] + 1, bol["odul"] + e["odul"], e["bitti"]
            bf = b.astype(jnp.float32)
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")}, obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0), q=gercek_q(o), q2=gercek_q(o2), m=m)
            say = dict(gecis=jnp.int32(N), bolum=b.sum(), olum=e["olum"].sum(), sure=e["sure"].sum(), yeme=e["yeme"].sum(), icme=e["icme"].sum(), hasar=e["hasar"].sum().astype(jnp.int32), bolum_uzunluk=(uz * b).sum(), bellek_okuma=(w.sum(-1) > .5).sum())
            okuma = w / jnp.maximum(w.sum(-1, keepdims=True), 1e-9)
            yk = dict(yk, okuma_payi=w.sum(-1).mean(), etkin_yuva=jnp.exp(-(okuma * jnp.log(okuma + 1e-12)).sum(-1)).mean())
            kes = dict(odul=e["odul"].sum(), bolum_odul=(od * bf).sum())
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            bol = dict(uzunluk=jnp.where(b, 0, uz), odul=jnp.where(b, 0., od))
            return (d3, o3, gc2 * (1 - bf)[:, None], bol, m2 * (1 - bf)[:, None]), (cik, {x: y.astype(jnp.int32) for x, y in say.items()}, kes, yk)

        (d, o, gc, bol, m_son), (R, say, kes, yk) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"], S["m"]), jax.random.split(kr, T))
        av = gae(R, ag(p, B, ACIK, o, gc)[1])
        sonuc, y, gecerli, bilinen = sonuclar(R)
        etiket = gelecek(R["q"], R["q2"], R["bitti"], R["olum"])
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp", "bitti")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli, **etiket)
        al = lambda i: (jax.tree_util.tree_map(lambda x: x[:, i], veri), S["m"][i])
        sira = jnp.concatenate([jax.random.permutation(q, N).reshape(A["MINI"], -1) for q in jax.random.split(kp, A["GECIS"])], 0)      # 64 dünya indeksi karışır, zaman satırları karışmaz

        def ilk(_, i):
            """İlk güncellemeden önce: her minibatch'te yeniden kurulan olasılıklar oyundakiyle aynı mı?"""
            x, m0 = al(i)
            c = dizi_ileri(p, B, maske, x["obs"], x["gecici"], m0, x["bitti"])
            f = jnp.take_along_axis(jax.nn.log_softmax(c["logit"]), x["a"].reshape(-1)[:, None], 1)[:, 0] - x["lp"].reshape(-1)
            dm = jnp.abs(c["m_once"] - R["m"][:, i].reshape(-1, DURUM)).max() if yol else jnp.float32(0.)
            return 0, dict(lp=jnp.abs(f).max(), oran=jnp.abs(jnp.exp(f) - 1).max(), durum=dm)
        _, denk = lax.scan(ilk, 0, sira[:A["MINI"]])

        def mini(c, i):
            p, ad = c
            x, m0 = al(i)
            (_, b), g = jax.value_and_grad(kayip_dizi, has_aux=True)(p, B, x, m0, maske, ay["kat"])
            p, ad, e = adam_dizi(p, ad, g, ay["yard"])
            return (p, ad), dict(b, **e)
        (p2, ad), og = lax.scan(mini, (p, S["adam"]), sira)
        B2, bm = bellek_yaz(B, R, sonuc, y, bilinen)          # yalnız gerçek eğitim geçişleri bittikten sonra
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves((p2, ad, m_son))]).all()
        et = {}
        for h in UFUKLAR:
            g_, s_, o_ = etiket[f"g{h}"], etiket[f"s{h}"], etiket[f"o{h}"]
            et.update({f"ufuk{h}_durum": s_.sum(), f"ufuk{h}_olum_payda": g_.sum(), f"ufuk{h}_olum": o_.sum(), f"ufuk{h}_bilinmeyen": (~g_).sum()})
        olcu = dict(say=dict(jax.tree_util.tree_map(lambda x: x.sum(0), say), **bm, **{a: q.astype(jnp.int32) for a, q in et.items()}), kes=jax.tree_util.tree_map(lambda x: x.sum(0), kes),
                    ogr=dict(jax.tree_util.tree_map(lambda x: x.mean(0), og), kl_son=og["kl"][-1], guncelleme_normu=norm_({q: p2[q] - p[q] for q in p}), kirpma_sayisi=(og["olcek"] < 1).astype(jnp.float32).sum()),
                    yol=jax.tree_util.tree_map(lambda x: x.mean(0), yk), denk=jax.tree_util.tree_map(lambda x: x.max(), denk), sonlu=sonlu,
                    durum=dict(dolu_tehlike=B2["dolu"][:M // 2].sum(), dolu_kazanc=B2["dolu"][M // 2:].sum()))
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k, m=m_son), olcu, dict(veri, m=R["m"], m0=S["m"], q=R["q"], q2=R["q2"], olum=R["olum"], sure=R["sure"], v=R["v"], v_son=R["v_son"], odul=R["odul"])

    def ayri_gradyan(p, B, x, m0, maske):
        """Aynı salt okunur minibatch'te davranış (PPO) ve tahmin kaybının gradyanları. Hiçbir ağırlık değişmez."""
        f1 = lambda p: ppo_kaybi(dizi_ileri(p, B, maske, x["obs"], x["gecici"], m0, x["bitti"]), x)
        f2 = lambda p: tahmin_kaybi(dizi_ileri(p, B, maske, x["obs"], x["gecici"], m0, x["bitti"])["tahmin"], x)
        return jax.value_and_grad(f1, has_aux=True)(p)[1], jax.value_and_grad(f2, has_aux=True)(p)[1]

    def topla_dizi(p, B, maske, k, T_):
        """Donuk ağın yeni dünyalarda kendi oyunu. Öğrenme ve yazma yok; yalnız RAM'deki tanılar için."""
        k0, ks = jax.random.split(k)
        o, d = dogur(k0, N)

        def adim(c, k):
            d, o, gc, m, bas = c
            k1, k2, k3 = jax.random.split(k, 3)
            cik, ic, m2 = ileri(p, B, maske, o, gc, m)
            a = jax.random.categorical(k1, cik[0]).astype(jnp.int32)
            o2, d2, e = oyna(k2, d, o, a, N)
            b = e["bitti"]
            bf = 1 - b.astype(jnp.float32)
            y = dict(obs=o, gecici=gc, a=a, bas=bas, bitti=b, olum=e["olum"], sure=e["sure"], q=gercek_q(o), q2=gercek_q(o2), **(dict(tahmin=ic["tahmin"], m=m) if KAPI_ISARET in p else {}))
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            return (d3, o3, gecici_yap(a, e["fark"]) * bf[:, None], m2 * bf[:, None], b), y
        return lax.scan(adim, (d, o, jnp.zeros((N, 21), jnp.float32), durum_bos(p, N), jnp.ones(N, bool)), jax.random.split(ks, T_))[1]

    def dizi_calistir(p, B, maske, obs, gecici, bas):
        """Kayıtlı bir gözlem dizisini durum sıfırdan başlayarak yürütür. bas: bölümün ilk kararı."""
        bitti = jnp.concatenate([bas[1:], jnp.zeros((1, bas.shape[1]), bool)], 0)
        c = dizi_ileri(p, B, maske, obs, gecici, jnp.zeros((bas.shape[1], DURUM), jnp.float32), bitti)
        return dict(c, lp=jax.nn.log_softmax(c["logit"]))

    def tek_karar(p, B, maske, o, gc, m):
        """Aynı gözlemde, verilen önceki durumla bir karar."""
        (l, v, risk, w), ic = ag_yol(p, B, maske, o, gc, m)
        return dict(logit=l, lp=jax.nn.log_softmax(l), deger=v, risk=risk, w=w, m=ic["m"], b=ic["b"], tahmin=ic["tahmin"])

    # ── Sabit test dünyaları. Eğitim anahtarını, optimize ediciyi ve belleği değiştirmez. ──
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

    def bellek_fark(B0, B1):
        """Bir güncellemede hangi yuvalar yeni kayıtla değişti, hangileri tazelendi, hangileri boşaldı?"""
        degisti = (B0["obs"] != B1["obs"]).any(1) | (B0["eylem"] != B1["eylem"]) | (B0["sonuc"] != B1["sonuc"]).any(1)
        taze = B1["dolu"] & (B1["sayi"] > B0["sayi"]) & B0["dolu"]
        return dict(yeni=B1["dolu"] & degisti & ~taze, taze=taze, bosalan=B0["dolu"] & ~B1["dolu"])

    def bellek_olc(w):
        t = jnp.maximum(w.sum(-1, keepdims=True), 1e-9)
        q = w / t
        return dict(bos=1 - w.sum(-1), etkin_yuva=jnp.exp(-(q * jnp.log(q + 1e-12)).sum(-1)), en_buyuk=w.max(-1))

    def yokla(p, B, o, gc):
        """Eğitim gözlemlerinde yeni belleğin nasıl okunduğu ve kararı ne kadar değiştirdiği. Yalnız okur."""
        l, _, _, w = ag(p, B, ACIK, o, gc)
        l0, l1 = jax.nn.log_softmax(l), jax.nn.log_softmax(ag(p, B, jnp.array([1., 1., 0.], jnp.float32), o, gc)[0])
        return dict({k: v.mean() for k, v in bellek_olc(w).items()}, w=w.mean(0), kl=(jnp.exp(l0) * (l0 - l1)).sum(-1).mean(),
                    eylem_degisimi=(l0.argmax(-1) != l1.argmax(-1)).astype(jnp.float32).mean())

    def gozle(S, k):
        """Öğrenci kopyasını öğrenme olmadan T+UFUK adım yürütür. Risk tahmini, eski okumalar ve temsil bundan ölçülür."""
        p, B = S["par"], S["bellek"]

        def adim(c, k):
            d, o, gc = c
            k1, k2, k3 = jax.random.split(k, 3)
            (l, _, risk, w), ic = ag_tam(p, B, ACIK, o, gc)
            a = jax.random.categorical(k1, l).astype(jnp.int32)
            o2, d2, e = oyna(k2, d, o, a, N)
            b = e["bitti"]
            y = dict(risk=jax.nn.sigmoid(risk), eski=ic["eski"], h=ic["h"], x=ic["x"], hasar=e["hasar"] > 0,
                     kazanc=e["yeme"] | e["icme"], bitti=b, **bellek_olc(w))
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            return (d3, o3, gecici_yap(a, e["fark"]) * (1 - b.astype(jnp.float32))[:, None]), y
        return lax.scan(adim, (S["dunya"], S["obs"], S["gecici"]), jax.random.split(k, T + H))[1]

    def etki(p, B, o, gc):
        """Aynı gözlemde bir okuma kapatılınca eylem dağılımı ne kadar değişiyor?"""
        l0 = jax.nn.log_softmax(ag(p, B, ACIK, o, gc)[0])
        cik = {}
        for ad, m in (("eski", (0., 0., 1.)), ("yeni", (1., 1., 0.))):
            l1 = jax.nn.log_softmax(ag(p, B, jnp.array(m, jnp.float32), o, gc)[0])
            cik[ad] = dict(ort_logit_farki=jnp.abs(l1 - l0).mean(), kl=(jnp.exp(l0) * (l0 - l1)).sum(-1).mean(),
                           en_olasi_eylem_degisimi=(l0.argmax(-1) != l1.argmax(-1)).astype(jnp.float32).mean())
        return cik

    ilk_par_no = 6006
    par0 = jax.tree_util.tree_map(jnp.asarray, ilk_par(ilk_par_no))
    return SimpleNamespace(
        jax=jax, jnp=jnp, env=env, P=P, A=A, ag=ag, kayip=kayip, eski_oku=eski_oku, bellek_yaz=bellek_yaz, sonuclar=sonuclar, oyna=oyna, oyna_k=oyna_k, guclu=guclu, gae=gae,
        doluluk=doluluk, maliyet=maliyet, iz_guncelle=iz_guncelle, iz_bos=iz_bos, kriz_adim=kriz_adim, kriz_bos=kriz_bos, su_yasi=su_yasi, su_blok=int(BlockType.WATER.value), dizi_oku=jax.jit(dizi_oku),
        dogur=dogur, par0=par0, ilk=lambda: jax.jit(ilk_durum)(par0, jax.random.PRNGKey(ilk_par_no)),
        sablon=lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no)),
        blok=jax.jit(blok), blok_iz=jax.jit(blok_iz), olc=jax.jit(olc), etki=jax.jit(etki), yokla=jax.jit(yokla), gozle=jax.jit(gozle),
        bellek_fark=jax.jit(bellek_fark), ag_tam=ag_tam, ag_yol=ag_yol, hucre=hucre, dizi_ileri=dizi_ileri, gelecek=gelecek, tahmin_kaybi=tahmin_kaybi, kayip_dizi=kayip_dizi, adam_dizi=adam_dizi, durum_bos=durum_bos, gercek_q=gercek_q,
        blok_dizi=jax.jit(blok_dizi), ayri_gradyan=jax.jit(ayri_gradyan), topla_dizi=jax.jit(topla_dizi, static_argnums=4), dizi_calistir=jax.jit(dizi_calistir), tek_karar=jax.jit(tek_karar), hasar_ayir=hasar_ayir, adam=adam, sec=sec, gecici_yap=gecici_yap)


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


def gecmis_ekle(M, S, acik=0.):
    """3. ders kaydında geçmiş izi yoktur: burada sıfırdan başlar. Kaynak kayıt dönüştürülmez, yalnız RAM'deki kopyaya eklenir."""
    return dict(S, gecmis=dict(m=M.iz_bos(M.A["N"]), acik=M.jnp.float32(acik)))


def durumu_yukle(M, duz, gecmis=False):
    if not hasattr(M, "_sekil"):
        M._sekil = M.sablon()
    sekil = gecmis_ekle(M, dict(M._sekil)) if gecmis else M._sekil
    beklenen = duzle(sekil)
    if set(beklenen) != set(duz):
        raise BozukKayit("Kayıttaki alanlar bu kod sürümüyle uyuşmuyor. Sıfırlama yapılmadı.")
    for k, v in beklenen.items():
        if tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype:
            raise BozukKayit(f"Kayıttaki {k} dizisinin boyutu veya türü farklı. Sıfırlama yapılmadı.")
    return topla(sekil, duz, M.jnp.asarray)


# ═════════════ 5 · 3. dersin ölçüm özetleri ═════════════
OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
OLCUM_SAYILARI = (
    "uzunluk", "yeme", "icme", "hasar", "dinlenme", "hasar_ihtiyac", "hasar_yaratik", "hasar_uykuda", "uyku", "susuz", "ac", "yorgun",
    "su_kritik_gorunur", "su_kritik_gorulmus", "su_kritik_hic", "besin_kritik_gorunur", "besin_kritik_gorulmus", "besin_kritik_hic",
    "acil_su", "acil_su_cozulen", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "iskelet",
    "olum_susuz", "olum_ac", "olum_yorgun", "olum_son_ihtiyac", "olum_son_yaratik", "olum_son_ikisi", "olum_su_gorulmus",
    "uyku_firsati", "uykuya_giris", "uykuda_olum", "uyanma_dinc", "uyanma_bolunme") + EK_SAYILAR
BASARIMLAR = ("odun toplama", "masa kurma", "inek yeme", "fidan toplama", "su içme", "tahta kazma", "tahta kılıç", "fidan dikme",
              "zombi yenme", "taş toplama", "taş koyma", "bitki yeme", "iskelet yenme", "taş kazma", "taş kılıç", "uyanma",
              "fırın kurma", "kömür toplama", "demir toplama", "elmas toplama", "demir kazma", "demir kılıç")
def basarim_matrisi(h):
    return (np.array(h["basarim_bit"])[:, None] >> np.arange(BASARIM_SAYISI)) & 1


def ortalamada_sabitle(M, par, ort, hangi):
    """Okuma kapatılırken ağın alıştığı ortalama girdi korunur: etki sabit terimden mi, içerikten mi geliyor?"""
    jnp, G = M.jnp, M.A["GIZLI"]
    sig = lambda x: 1 / (1 + np.exp(-np.asarray(x, float)))
    w = np.asarray(par["orta_w"], float)
    if hangi == "eski":
        ek = (sig(par["kapi_eski"]) * (2 * np.array(ort["eski"]) - 1)) @ w[G + 21:G + 24]
    else:
        ek = (sig(par["kapi_yeni"]) * np.array(ort["yeni"])) @ w[G + 24:G + 45]
    return dict(par, orta_b=par["orta_b"] + jnp.asarray(ek, jnp.float32))


def oran(a, b):
    return round(float(a) / float(b), 4) if b else None


def olcum_ozeti(h):
    t = {k: int(np.sum(h[k])) for k in OLCUM_SAYILARI}
    ilk = lambda x: dict(ulasan=int((x > 0).sum()), ulasanlarda_ortanca=float(np.median(x[x > 0])) if (x > 0).any() else None)
    ol = int(np.sum(h["olum"]))
    kr = t["su_kritik_gorunur"] + t["su_kritik_gorulmus"] + t["su_kritik_hic"]
    bk = t["besin_kritik_gorunur"] + t["besin_kritik_gorulmus"] + t["besin_kritik_hic"]
    kan = t["hasar_ihtiyac"] + t["hasar_yaratik"]
    return dict(dunya=len(h["uzunluk"]), yasam_ort=round(float(np.mean(h["uzunluk"])), 2), odul_ort=round(float(np.mean(h["odul"])), 3),
                basarim_ort=round(float(np.mean(h["basarim"])), 3), olum=ol, lav=int(np.sum(h["lav"])), sure_dolumu=int(np.sum(h["sure"])),
                bitmeyen=int(np.sum(h["bitmedi"])), bin_geciste_olum=round(1000 * ol / t["uzunluk"], 3),
                ilk_icme=ilk(np.array(h["ilk_icme"])), ilk_yeme=ilk(np.array(h["ilk_yeme"])), toplam=t,
                olumde_su0=oran(t["olum_susuz"], ol), olumde_besin0=oran(t["olum_ac"], ol), olumde_enerji0=oran(t["olum_yorgun"], ol),
                son_darbe_ihtiyac=oran(t["olum_son_ihtiyac"], ol), son_darbe_yaratik=oran(t["olum_son_yaratik"], ol),
                can_kaybinda_ihtiyac=oran(t["hasar_ihtiyac"], kan), can_kaybinda_yaratik=oran(t["hasar_yaratik"], kan),
                yaratik_hasarinda_uyku=oran(t["hasar_uykuda"], t["hasar_yaratik"]), bin_adimda_yaratik_hasari=round(1000 * t["hasar_yaratik"] / t["uzunluk"], 2),
                bin_adimda_ihtiyac_hasari=round(1000 * t["hasar_ihtiyac"] / t["uzunluk"], 2),
                uyku_orani=oran(t["uyku"], t["uzunluk"]), su_kritik_adim=kr, su_kritik_gorunur=oran(t["su_kritik_gorunur"], kr),
                su_kritik_gorulmus=oran(t["su_kritik_gorulmus"], kr), su_kritik_hic=oran(t["su_kritik_hic"], kr),
                besin_kritik_adim=bk, besin_kritik_gorunur=oran(t["besin_kritik_gorunur"], bk), besin_kritik_gorulmus=oran(t["besin_kritik_gorulmus"], bk),
                acil_su_cozulme=oran(t["acil_su_cozulen"], t["acil_su"]))


def birlestir(*h):
    return {k: sum((list(x[k]) for x in h), []) for k in h[0]}


def ekle(hedef, o):
    for k, v in o["say"].items():
        v = np.asarray(v)
        if v.ndim:
            hedef[k] = (np.array(hedef.get(k, [0] * len(v))) + v).astype(int).tolist()
        else:
            hedef[k] = hedef.get(k, 0) + int(v)
    for k, v in o["kes"].items():
        hedef[k] = hedef.get(k, 0.) + float(v)


def tr(x, n=2):
    return "ölçülmedi" if x is None else f"{x:.{n}f}".replace(".", ",")


def yz(x):
    return "ölçülmedi" if x is None else f"%{100 * x:.1f}".replace(".", ",")


# ═════════════ 6 · Ders 4F yapılandırması: ölçümden önce kaydedilir ═════════════
DENEY_SEMA = "dibekgoz-006b-4F-arastirma/1"      # Ana kayıt şemasından bilerek farklı: ana kayıt sanılamaz.
TEMIZ_SEMA = "dibekgoz-006b-4F-temiz-agirlik/1"
ESKI_DERSLER = ("Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E")     # yalnız okunur
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
PLAN = dict(
    # Aşama I · 4E'nin değişmeyen ayarları
    ORTAK=32, SON=4, ORNEK=512, ADAY=3, DAL_TEKRAR=2, DAL_UFUK=16, DAL_GRUP=64, BETA=.5, KIRP_Z=2., RMS_ALT=1e-8, IHTIYAC_KAT=.5,
    YOL=16, MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5, KALICI=16, DIZI_ADIM=64, DIZI_DUNYA=8,
    # Aşama I · yalnız kayıt noktaları ve iki kontrol
    ARA_UFUK=(4, 8, 16), YARDIMCI_AN=(0, 1, 8, 16, 32), PPO_AN=(1, 4, 16), GRADYAN_AN=(1, 2, 8), EZBER_ORNEK=128, EZBER_ADIM=128,
    # Aşama II
    AKIS=4, PPO_1=32, PPO_2=16, KATSAYI=.1,      # bağımsız eğitim akışı; tahmin kaybı açık ve kapalı PPO güncellemesi; tahmin kaybı katsayısı (C, E)
    PARTI_1=2, PARTI_2=4,                        # 64'lük parti: 32. güncellemeden sonra 128, 48. güncellemeden sonra 256 dünya
    KAYIT=8,                                     # kaç güncellemede bir dönüşümlü devam kaydı
    ORTAK_ADIM=128, OZ_ADIM=256,                 # donuk A'nın ortak dizisi; ağın kendi oyunu (tanı)
    SONDA_PENCERE=32, SONDA_L2=1., BOOT=20000)
ANAHTAR = dict(ornek=9046041, aday=9046042, dal=9046043, karistirma=9046044, bootstrap=9046047, prova=9046049,
               tani_ppo=9046031, genel_dunya=9046032, genel=9046051, ezber=9046054,
               sira=9045045, yol=9044046,        # 4E'nin yardımcı minibatch sırası ve U başlangıcı aynen; dünya anahtarı değildir
               **{f"{ad}_{r}": 9046100 + 10 * r + i for r in range(1, 5) for i, ad in enumerate(("egitim", "yol", "panel1", "panel2", "ortak", "oz", "sonda"), 1)})
# Önceki derslerde kullanılmış dünya anahtarları: yalnız çakışma denetimi içindir, ölçümde kullanılmaz.
ESKI_PANEL = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2, 9042011: 8, 9042012: 4, 9042029: 2, 9043011: 8, 9043012: 4, 9043029: 2, 9044011: 8, 9044021: 4, 9044022: 4, 9044023: 4, 9044049: 2,
              9045011: 8, 9045021: 4, 9045022: 4, 9045023: 4, 9045049: 2}
ESKI_EGITIM = (904201, 904301, 9042013, 9042014, 9043013, 9043014, 9044013, 9044031, 9044032, 9044033, 9045013, 9045031, 9045032, 9045033)

# ── Aşama I: 4E'nin kolları, yalnız tanı için yeniden kurulur ──
TANI_KOLLAR = ("B", "C", "D", "E", "F")
TANI_ADI = dict(B="4E-B anlık yol + oyun hedefi", C="4E-C anlık yol + ihtiyaçlı hedef", D="4E-D sabit geçmiş izi + oyun hedefi", E="4E-E sabit geçmiş izi + ihtiyaçlı hedef", F="4E-F sabit geçmiş izi + karıştırılmış ihtiyaç")
GENIS = TANI_KOLLAR                                      # beşi de 99.954 parametre
HEDEFLER = ("oyun", "ihtiyac", "ters", "duz")
HEDEF_KOL = dict(B="oyun", C="ihtiyac", D="oyun", E="ihtiyac", F="ters")
TANI_CIFT = (("E", "D"), ("C", "B"), ("E", "F"), ("E", "C"))
EGITILEN = ("orta_w", "orta_b", "eylem_w", "eylem_b")    # orta_w içinde yeni okumaya ait son 21 satır donuktur
YOL_PAR = ("yol_u", "yol_b", "yol_v")                    # 4E yolu: logits += tanh((x + 0,5·m) @ yol_u + yol_b) @ yol_v

# ── Aşama II: 4F'nin kolları ──
KOLLAR = ("A", "B", "C", "D", "E")
KOL_ADI = dict(A="mevcut ağ, ek yol yok", B="yalnız şimdiki girdi, tahmin kaybı yok", C="yalnız şimdiki girdi + tahmin kaybı", D="kapılı geçmiş, tahmin kaybı yok", E="kapılı geçmiş + tahmin kaybı (birincil aday)")
KAPILI = ("B", "C", "D", "E")                            # dördü de 121.788 parametre ve aynı işlemler; B ve C'nin etkin zamansal kapasitesi yoktur
ZAMANSAL = ("D", "E", "F")                               # önceki durumu okuyan kollar (F yalnız Aşama I)
TAHMINLI = ("C", "E")
MASKE_SIRASI = ("eski alarm", "eski izler", "yeni bellek", "ek yol", "önceki durum")
# 48. güncelleme paneli: ad → (kol, ek yol, önceki durum, 64 yuva dolu mu)
DURUMLAR = dict({k: (k, 1., None, True) for k in KOLLAR}, E_gecmissiz=("E", 1., 0., True), E_yuvasiz=("E", 1., None, False), E_ikisiz=("E", 1., 0., False), E_yolsuz=("E", 0., None, True), A_yuvasiz=("A", 1., None, False))
DURUM_ADI = dict(KOL_ADI, E_gecmissiz="E, çalışma belleği kapalı (her adım p = 0)", E_yuvasiz="E, 64 yuva fiziksel olarak boş", E_ikisiz="E, ikisi de kapalı", E_yolsuz="E, ek yolun V katkısı kapalı", A_yuvasiz="A, 64 yuva fiziksel olarak boş")
IKINCIL_AILE = ("E−C", "E−D", "(E−D)−(C−B)", "E açık−geçmiş kapalı", "E açık−yuvalar boş")


def kol_maske(kol, yeni=0., yol=1., gecmis=None):
    """Beş bağımsız anahtar. Geçmiş kapatılınca yol açık kalır ve şu anki girdiyi okumayı sürdürür."""
    return (1., 1., float(yeni), float(yol), float(kol in ZAMANSAL) if gecmis is None else float(gecmis))


TUM_ACIK = kol_maske("A", yeni=1.)                       # öğretmen, ortak öğrenci ve 3. ders ölçümü: ek yolu yoktur
KURAL = dict(
    asama1="Salt tanıdır; Aşama II'nin ayarını, kolunu veya başlangıcını değiştirmez. 4E'nin T4'te çalışan işlevleri, hedef kuralı, minibatch sırası ve bellek boşaltması aynen kullanılır; an, aday, dal ve ek PPO dünyaları yeni anahtarlardandır.",
    havuz="4E ile aynı: 8 adımlık penceresi tam ve eylemden önce uyanık adımlar, eşit olasılık, geri koymadan. Seçim suya, tehlikeye veya sonuca bakmaz.",
    aday="Gerçek eylem + o andaki bellekli politikanın kalan 16 eyleminden Gumbel ile geri koymadan 2 eylem.",
    dal="Her aday 2 bağımsız tekrarda, ilk eylem dahil en çok 16 adım. Aynı tekrarda üç dal aynı çevre ve politika rastgele sayılarını kullanır.",
    kaynaklar=[dict(k) for k in KAYNAKLAR],
    getiri="G = toplam gamma^t · ortam ödülü. N = toplam gamma^t · (maliyet(q_baslangic) − maliyet(q_sonraki)) / toplam gamma^t; ölümden ortak ufkun sonuna kadar maliyet 1. Ortam ödülü 0,1 · can değişimi içerir; G ile N kısmen örtüşür.",
    capraz="Seçim ve ölçek yalnız bir çekilişten, sonuç yalnız öbür çekilişten. İki yön aynı örnekte ortalanır, 64 akış grup olarak yeniden örneklenir. Ölenler çıkarılmaz.",
    ayrilmis="32. güncellemenin donuk kopyası 64 yeni dünyada 128 adım oynar; 512 an kendi dallarını kurar. z ölçekleri dört eğitim bloğunun karesel ortalamasıdır, bu anlardan hesaplanmaz.",
    basamaklar="Hedef değişiyor: iki hedef arasındaki KL > 0. Gradyan oluşuyor: 2. veya 8. adımda fark normu > 0. Ağırlık değişiyor: E ile D ağırlıkları ayrıldı. Davranış / genelleniyor / korunuyor: anların ihtiyaç yönündeki E−D olasılık kaymasının akış gruplu %95 alt sınırı > 0; sırasıyla eğitim anlarında, ayrılmış anlarda, 16 olağan PPO sonrası ayrılmış anlarda. İlk sağlanmayan basamak 'kanıtın azaldığı yer' diye yazılır; sinyal zayıflığı teknik hata değildir.",
    hucre="u = [sg(x), sg(kısa)]; p = önceki durum veya 0; z = σ([u,p]Wz + bz); r = σ([u,p]Wr + br); c = tanh([u, r·p]Wc + bc); m = (1−z)·p + z·c; o = σ([u,m]Wo + bo); b = o·m; logit = temel + bV; tahmin = bP + bp. Yazma ile tutma tek kapıya bağlıdır, okuma ayrı kapıdır; bağımsız unutma kapısı yoktur.",
    baslangic="W'ler akışın yol tohumundan ayrı ortogonal çekimler (kazanç 1), bz = −1, diğer eğilimler 0, V = 0, P ortogonal kazanç 0,1. B–E aynı tensörlerle başlar. V sıfır olduğundan ilk davranış A ile aynıdır.",
    etiket="8 ve 32 geçiş: q[t+k] − q[t] (can, besin, su, enerji; üst sınır 9) ve aralıkta ölüm. Durum değişimi yalnız k geçiş aynı bölümde ve sonunda canlıysa. Ölümde ölüm etiketi 1. Erken süre sınırı ve blok sonu bilinmeyendir, maskelenir.",
    tahmin_kaybi="Her ufukta 0,5 · maskeli kare hata (tanh) + 0,5 · ölüm BCE; iki ufkun ortalaması. C ve E'de 0,1 katsayıyla PPO kaybına eklenir, B ve D'de aynı hesap 0 katsayıyla yapılır. İzlenen politikanın geleceğidir; seçilmemiş eylemlerin geleceği değildir.",
    dizi="Her PPO turunda 64 dünya indeksi karışır; 16 bütün dünya dizisi bir minibatch'tir. Durum blok başındaki kayıtlı değerden güncel parametrelerle yeniden kurulur; bölüm sonunda durum ve gradyan kesilir. Bloklar arasında değer taşınır, gradyan taşınmaz; taşınan durum bir önceki ağırlıkların ürünüdür. A aynı dünya sırasını kullanır.",
    akis="Dört akış da 3. ders sonunun ağırlık, ana Adam ve 64 yuva kopyasıyla başlar. Yalnız bölüm durumu, bölüm sayaçları, kısa bağlam ve m sıfırlanır; geçmişin birebir devamı değildir. Aynı akışta beş kol eşlidir.",
    ikinci_donem="33.–48. güncellemede tahmin kaybı kapalıdır, tahmin başlığı ve momentleri donuktur; kapılı yol PPO ile öğrenmeyi sürdürür. 64 yuva boşaltılmaz (4E'den fark); silme etkisi ayrı kopyada ölçülür.",
    maske=list(MASKE_SIRASI),
    kriz=dict(esik=KRITIK, pencere=KRIZ_PENCERE, su_gruplari=list(SU_GRUP), kural="> 3'ten ≤ 3'e iniş krizi başlatır. 32 adım içinde > 3'e çıkış toparlanma; önce ölüm; pencere sonunda hâlâ ≤ 3 doldu; pencere dolmadan süre bitimi sansür. Kriz sırasında içme ayrıca sayılır. İlk kriz ve bütün krizler ayrı verilir."),
    karar_testi="Donuk A'nın 64 yeni dünyada 128 adımlık dizisi. Her ağ kendi durumunu bu diziden kurar. Gerçek, sıfır ve aynı zaman noktasındaki başka dünyanın durumu karşılaştırılır; eş dünya aynı uyku durumunda ve bölümünün ilk adımında olmamalıdır. Eşleşmeyenler sayılır.",
    sonda="Su görünmezken: son 32 adımda görüldü mü; görüldüyse en son sol, sağ, üst, alt hangi bölgedeydi. 32 dünya eğitim, 32 dünya sınama. Dengeli ağırlıklı ridge, L2 = 1, ölçekleme yalnız eğitimden, dengeli doğruluk ve sabit tohumlu 20 etiket karıştırmasının ortalaması. m, karardan ÖNCEKİ durumdur. Sonda ajanı eğitmez, dosyaya yazılmaz.",
    beden="Karşılaştırma ölçütleri: 'durum değişmez' kare hatası ve o kolun ilk 32 güncellemesindeki ölüm sıklığından sabitlenen Brier skoru. Kendi oyunu ve ortak A dizisi ayrı verilir.",
    not_="Biyolojiden yalnız iki fikir alınır: seçici bellek ve öngörü. Bilinç, içgüdü veya beyin eşdeğerliği iddiası yoktur. 4F ile 4E arasında birden çok fark vardır; 4F−4E tarihsel farkına nedensellik yüklenmez.")
ORAN_TOL = 1e-2               # PPO'nun ilk olasılık oranının 1'den en büyük sapması
ODUL_MARJI = .20              # E−A gecikmeli ödülünün iki aşamalı %95 alt sınırı bunun altına inebiliyorsa 'korunma gösterilemedi'
T3 = 3.182446305284263        # t dağılımı, 3 serbestlik derecesi, iki taraflı %95
HIPOTEZLER = dict(
    birincil="Tek birincil sonuç: 48. güncelleme sonunda, tüm sistem açıkken E−A ortalama yaşam adımı. Her akışın 256 eşli dünya farkı ortalanır, dört akış eşit ağırlıktadır.",
    aralik="20.000 iki aşamalı bootstrap: önce dört akış, sonra her seçilen akışta eşli dünyalar geri koyarak çekilir; aynı akış iki kez seçilirse iç çekilişler ayrıdır. Ek olarak akışlar sabitken dünya aralığı ve dört ortalamadan t(3) aralığı.",
    olumlu_pilot="Bootstrap ve t(3) alt sınırları > 0, en az üç akış pozitif, 32. güncelleme ortalaması pozitif.",
    olumsuz_isaret="İki üst sınır < 0 ve en az üç akış negatif.",
    belirsiz="Kalan geçerli durumlar. 'Fark yok' veya 'eşdeğer' diye yazılmaz.",
    gecersiz="Teknik hata, sızıntı, eksik, fazla veya çift ölçüm, sayaç uyuşmazlığı, sonlu olmayan sayı veya kaynak değişimi.",
    koruma="E−A gecikmeli ödülün iki aşamalı %95 alt sınırı −0,20'nin üstünde değilse korunma gösterilemedi. A'nın en az %80 başardığı beceride E en az 5 puan düşerse uyarı. Düşük can, ölüm, hareketsizlik, uyku ve krizde geçen süre artışı raporlanır; iki aşamalı %95 alt sınırı > 0 olan artış zarar uyarısıdır. Koruma belirsizse veya uyarı varsa ilerleme önerilmez.",
    ikincil="Beş eşli kıyas, ayrı %99 aralıklarla: " + ", ".join(IKINCIL_AILE) + ". Etkileşimin pozitif olması E'nin daha iyi olduğunu göstermez.",
    bellek_gerekli="Geçmişi kapatınca kayıp gösterilmeden karar anında bellek gerekli denmez.",
    kesifsel="Diğer bütün ölçüler keşifseldir.",
    bagimsizlik="Dört akış aynı 3. ders öğrencisinden gelir; 1.024 dünya 1.024 bağımsız eğitim değildir. Dört akışla belirsizlik tahmini kırılgandır.",
    tekrar_esigi="Resmî iki kümede ortalama ödül 1,0'dan veya yaşam 100 adımdan çok saparsa deney durur.",
    eylem_bagi="Aşama I'de ikinci geçiş kaydedilen eylemlerle yürür ve dünya bire bir aynı çıkmalıdır. Eylemin yeniden örneklenmesi blok başına en çok 2/8.192 adımda ayrılabilir.")


def kimlik_kur(A, plan, kaynak):
    y = dict(kaynak=kaynak, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, anahtarlar=ANAHTAR, eski_panel_anahtarlari={str(k): v for k, v in ESKI_PANEL.items()}, eski_egitim_anahtarlari=list(ESKI_EGITIM),
             kural=KURAL, hipotezler=HIPOTEZLER, kollar=KOL_ADI, kapili=list(KAPILI), zamansal=list(ZAMANSAL), tahminli=list(TAHMINLI), durumlar={k: list(v) for k, v in DURUMLAR.items()}, ikincil=list(IKINCIL_AILE),
             tani_kollar=TANI_ADI, hedef_kol=HEDEF_KOL, tani_cift=[list(k) for k in TANI_CIFT], durum_boyutu=DURUM, tahmin_ufuklari=list(TAHMIN_UFUK), gecmis_izi=[GECMIS_KALAN, GECMIS_YENI, GECMIS_KAT],
             esikler=dict(TOL=TOL, TEMIZ_TOL=TEMIZ_TOL, LP_TOL=LP_TOL, AV_TOL=AV_TOL, EYLEM_SAPMA=EYLEM_SAPMA, ORAN_TOL=ORAN_TOL, DURUM_TOL=DURUM_TOL, ODUL_MARJI=ODUL_MARJI))
    y = json.loads(json.dumps(y, sort_keys=True, ensure_ascii=False))
    return hashlib.sha256(json.dumps(y, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12], y


def agac_ozeti(x):
    """Bir durum ağacının ada, türe, şekle ve bütün baytlara bağlı özeti."""
    h = hashlib.sha256()
    for k, v in sorted(duzle(x).items()):
        h.update(k.encode()); h.update(ozet256(np.asarray(v)).encode())
    return h.hexdigest()


# ═════════════ 7 · Kaynak öğrenci: yalnız okunur ═════════════
class Kaynak:
    def __init__(self, kok, kaynak, A):
        self.kok = Path(kok)
        self.yol = self.kok / "ders_0003.npz"
        if not self.yol.is_file():
            raise BozukKayit(f"{self.yol} bulunamadı. Doğru Drive hesabını bağla. Yeni öğrenci oluşturulmadı.")
        self.iz, self.eski_iz = self.izle(), self.eski_izle()
        ham = self.yol.read_bytes()
        if hashlib.sha256(ham).hexdigest() != kaynak["npz"]:
            raise BozukKayit("ders_0003.npz beklenen SHA-256 değerini taşımıyor. Deney başlatılmadı.")
        son = self.kok / "son.npz"
        if not son.is_file() or son.read_bytes() != ham:
            raise Cakisma("son.npz, ders_0003.npz ile aynı değil. Yeni veya çelişen bir öğrenci olabilir. Otomatik başlangıç durduruldu.")
        self.duz, self.meta, self.tohum = ac(ham)
        m, D = self.meta, self.meta["ders"]
        kim = agirlik_id({k[4:]: v for k, v in self.duz.items() if k.startswith("par/")})
        n = m["toplam"]["guncelleme"]
        olcu = dict(ders=D["no"], durum=D["durum"], agirlik=kim, meta_agirlik=m["son_agirlik"], ders_agirlik=D["son_agirlik"], guncelleme=n,
                    gecis=m["toplam"]["gecis"], adam=int(self.duz["adam/t"]), vektor=m["toplam"]["vektor_adimi"],
                    parametre=int(sum(v.size for k, v in self.duz.items() if k.startswith("par/"))))
        bek = dict(ders=kaynak["ders"], durum="bitti", agirlik=kaynak["agirlik"], meta_agirlik=kaynak["agirlik"], ders_agirlik=kaynak["agirlik"],
                   guncelleme=kaynak["guncelleme"], gecis=kaynak["gecis"], adam=kaynak["adam"], vektor=n * A["T"], parametre=kaynak["parametre"])
        yanlis = [k for k in bek if olcu[k] != bek[k]] + ([] if m["ayar"] == A else ["ayar"]) + \
                 ([] if olcu["gecis"] == n * A["N"] * A["T"] and olcu["adam"] == n * A["MINI"] * A["GECIS"] else ["sayaç tutarlılığı"]) + \
                 [k for k, v in self.duz.items() if v.dtype.kind == "f" and not np.isfinite(v).all()]
        if yanlis:
            raise BozukKayit("Kaynak öğrenci beklenen 3. ders sonu değil: " + ", ".join(yanlis) + ". Deney başlatılmadı.")
        self.olcu = olcu

    def izle(self):
        return {p.name: ozet_dosya(p) for p in sorted(self.kok.glob("*")) if p.is_file() and p.suffix in (".npz", ".json") and p.name.startswith(("son", "onceki", "ders_"))}

    def eski_izle(self):
        """4A–4E deney klasörleri de yalnız okunur; bütün dosyaları özetle izlenir."""
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in ESKI_DERSLER for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self):
        if self.izle() != self.iz or self.eski_izle() != self.eski_iz:
            raise Cakisma("Drive'daki ana kayıt, ders arşivleri veya 4A–4E klasörleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


def ozet_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ═════════════ 8 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900
class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4F/<deney>/ altına gider."""
    def __init__(self, kok, deney, makine=None):
        self.ust = Path(kok).resolve() / "Ders4F"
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


# ── Mimari: 97.618 (mevcut) · 99.954 (Aşama I, 4E yolu) · 121.788 (Aşama II, kapılı yol) ──
def genis_mi(par):
    return any(k in par for k in YOL_PAR)


def mimari_adi(par):
    return f"{'kapili' if KAPI_ISARET in par else 'genis' if genis_mi(par) else 'mevcut'}-{int(sum(np.size(v) for v in par.values()))}"


def egitilen(par):
    return EGITILEN + (YOL_PAR if genis_mi(par) else ())


def yol_baslangici(M):
    """Aşama I: 4E'nin geniş kollarının ortak başlangıcı, aynı anahtardan."""
    G, Y = M.A["GIZLI"], M.PLAN["YOL"]
    q, _ = np.linalg.qr(np.random.default_rng(ANAHTAR["yol"]).normal(size=(G, Y)))
    return dict(yol_u=M.jnp.asarray(q.astype(np.float32)), yol_b=M.jnp.zeros(Y, M.jnp.float32), yol_v=M.jnp.zeros((Y, 17), M.jnp.float32))


def kapi_baslangici(M, r):
    """Aşama II: r akışında B–E'nin ortak kapılı yolu. Dört W ayrı ortogonal çekim; V sıfır olduğundan ilk eylem dağılımı A ile aynıdır."""
    rg, G, h = np.random.default_rng(ANAHTAR[f"yol_{r}"]), M.A["GIZLI"] + 21 + DURUM, 5 * len(TAHMIN_UFUK)

    def dik(g, c, kazanc):
        q, _ = np.linalg.qr(rg.normal(size=(max(g, c), min(g, c))))
        return (kazanc * (q if g >= c else q.T)).astype(np.float32)
    y = {}
    for k, b in (("yz", -1.), ("yr", 0.), ("yc", 0.), ("yo", 0.)):
        y[k + "_w"], y[k + "_b"] = dik(G, DURUM, 1.), np.full(DURUM, b, np.float32)
    y.update(yv_w=np.zeros((DURUM, 17), np.float32), yp_w=dik(DURUM, h, .1), yp_b=np.zeros(h, np.float32))
    return {k: M.jnp.asarray(v) for k, v in y.items()}


def kapi_ekle(M, par, ad, r):
    """Eski parametre ve momentler bire bir korunur. Yeni tensörler sıfır moment ve yerel sayaçla başlar; tahmin başlığının sayacı ayrıdır."""
    y, s = kapi_baslangici(M, r), lambda: M.jnp.zeros((), M.jnp.int32)
    z = {k: M.jnp.zeros_like(v) for k, v in y.items()}
    return dict(par, **y), dict(m=dict(ad["m"], **z), v=dict(ad["v"], **z), t=ad["t"], t_yol=s(), t_yard=s())


def genislet(M, par):
    return dict(par, **yol_baslangici(M))


def daralt(par):
    return {k: v for k, v in par.items() if k not in YOL_PAR}


def adam_genislet(M, ad, par):
    """Eski momentler ve sayaç bire bir korunur. Yolun momentleri sıfırdır ve kendi sayacıyla (t_yol) düzeltilir."""
    z = {k: M.jnp.zeros_like(par[k]) for k in YOL_PAR}
    return dict(m=dict(ad["m"], **z), v=dict(ad["v"], **z), t=ad["t"], t_yol=M.jnp.zeros((), M.jnp.int32))


def sablona_uyar(M, par):
    b = dict(M.par0, **(kapi_baslangici(M, 1) if KAPI_ISARET in par else {}))
    return set(par) == set(b) and all(tuple(par[k].shape) == tuple(b[k].shape) and np.dtype(par[k].dtype) == np.dtype(b[k].dtype) for k in par)


# ── Temiz değerlendirme paketi: yalnız ağırlıklar ve 006A tohumu (eski alarm + iki eski iz) ──
def temiz_paket(par, tohum, bilgi):
    duz = {"par/" + k: np.asarray(v) for k, v in par.items()}
    if any(v.dtype.kind == "f" and not np.isfinite(v).all() for v in duz.values()):
        raise BozukKayit("Sonlu olmayan ağırlık paketlenmedi.")
    m = dict(bilgi, sema=TEMIZ_SEMA, ogrenci=OGRENCI, mimari=mimari_adi(par), agirlik=agirlik_id(par), manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(m, ensure_ascii=False, sort_keys=True)), tohum_npz=np.frombuffer(tohum, np.uint8), **duz)
    return f.getvalue()


def temiz_ac(ham):
    try:
        with np.load(io.BytesIO(ham), allow_pickle=False) as f:
            m = json.loads(str(f["meta"]))
            duz = {k: f[k] for k in f.files if k not in ("meta", "tohum_npz")}
            tohum = f["tohum_npz"].tobytes()
        par = {k[4:]: v for k, v in duz.items()}
        tamam = (m["sema"] == TEMIZ_SEMA and set(duz) == set(m["manifest"]) and all(k.startswith("par/") for k in duz)
                 and all(m["manifest"][k] == [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()) and agirlik_id(par) == m["agirlik"] and m["mimari"] == mimari_adi(par))
    except Exception as h:
        raise BozukKayit(f"Temiz ağırlık paketi açılamadı ({type(h).__name__}).") from None
    if not tamam:
        raise BozukKayit("Temiz ağırlık paketi beklenen içerikte değil.")
    tohum_oku(tohum)
    return par, m, tohum


# ═════════════ 9 · Ortak örnekler, aynı ana dönüş ve karşılaştırmalı prova ═════════════
def pencere(R, H):
    """Her t ve dünya için eylemden SONRAKİ en çok H adımın gerçek sonucu. Yalnız örnek seçmek içindir; öğrenciye girmez.
    Doğal ölüm pencereyi tamamlar. Blok sonu ve pencere bitmeden gelen süre sınırı eksiktir; eksik sonuç sıfır sayılmaz."""
    R = {k: np.asarray(R[k]) for k in ("hasar", "olum", "yeme", "icme", "bitti")}
    T, N = R["bitti"].shape
    acik, eksik = np.ones((T, N), bool), np.zeros((T, N), bool)
    hasar, olum, kazanc = np.zeros((T, N), np.int64), np.zeros((T, N), bool), np.zeros((T, N), bool)
    for j in range(H):
        kay = lambda x, bos=0: np.concatenate([x[j:], np.full((min(j, T), N), bos, x.dtype)], 0)[:T]
        var = np.arange(T)[:, None] + j < T
        eksik |= acik & ~var
        a = acik & var
        o, b = kay(R["olum"].astype(bool)), kay(R["bitti"].astype(bool))
        hasar += a * np.rint(kay(R["hasar"])).astype(np.int64)
        olum |= a & o
        kazanc |= a & (kay(R["yeme"].astype(bool)) | kay(R["icme"].astype(bool)))
        if j < H - 1:
            eksik |= a & b & ~o                 # süre sınırı pencereyi yarıda kesti
        acik = a & ~b
    return dict(gecerli=~eksik, hasar=hasar, olum=olum, kazanc=kazanc)


def ornek_sec(R, uyuyor, no, plan, ufuk, anahtar=None):
    """Bütün yardımcı kolların paylaştığı örnekler. 4B F yöntemi + uyanıklık filtresi: eşit olasılık, geri koymadan.
    Seçim avantaja, ödüle veya olaya bakmaz. Dönüş: düz sıra numarası t·N + dünya."""
    P = pencere(R, ufuk)
    uygun = P["gecerli"] & ~np.asarray(uyuyor, bool)
    aday = np.flatnonzero(uygun.ravel())
    if len(aday) < plan["ORNEK"]:
        raise DersHatasi(f"{no}. güncellemede yalnız {len(aday)} uygun ve uyanık aday var; {plan['ORNEK']} gerekli. Örnek tekrarlanmadı, deney durduruldu.")
    u = 1. - np.random.default_rng([ANAHTAR["ornek"] if anahtar is None else anahtar, no]).random(uygun.size)[aday]        # (0, 1]
    return aday[np.argsort(-u, kind="stable")[:plan["ORNEK"]]], aday, P


def sinyal(av, aday, plan):
    """z = kırp(av / RMS). RMS bütün uygun ve uyanık adaylardan gelir; merkezleme yok, işaret korunur."""
    av = np.asarray(av, np.float64).ravel()
    if not np.isfinite(av[aday]).all():
        raise DersHatasi("Avantaj dizisinde sonlu olmayan değer var. Deney durduruldu.")
    s = float(np.sqrt(np.mean(np.square(av[aday]))))
    if s <= plan["RMS_ALT"]:
        return np.zeros(av.shape), s, np.zeros(av.shape)
    return np.clip(av / s, -plan["KIRP_Z"], plan["KIRP_Z"]), s, av / s


def isaret_say(x):
    x = np.asarray(x, float)
    return dict(n=len(x), pozitif=int((x > 0).sum()), negatif=int((x < 0).sum()), sifir=int((x == 0).sum()))


def dondur(z, no, anahtar=None):
    """F kolu: her örneğin üç ihtiyaç değeri 1 veya 2 konum döner. Hiçbir aday kendi değerini almaz; eşit değerler eşit kalabilir."""
    k = np.random.default_rng([ANAHTAR["karistirma"] if anahtar is None else anahtar, no]).integers(1, z.shape[1], size=len(z))
    return z[np.arange(len(z))[:, None], (np.arange(z.shape[1])[None] + k[:, None]) % z.shape[1]]


def birlestir_z(zG, zN, plan):
    """z = kırp(zG + IHTIYAC_KAT · zN, ±KIRP_Z). İhtiyaç katsayısı 0 ise zG aynen kalır."""
    return np.clip(np.asarray(zG, np.float32) + np.float32(plan["IHTIYAC_KAT"]) * np.asarray(zN, np.float32), -np.float32(plan["KIRP_Z"]), np.float32(plan["KIRP_Z"])).astype(np.float32)


def dal_kur(M):
    """Salt okunur JAX işlemleri: aynı ana dönüş, tek dünyayı yeniden oynatma, aday çekme ve karşılaştırmalı dallar."""
    jax, jnp, A, plan = M.jax, M.jnp, M.A, M.PLAN
    lax, N, T, tm = jax.lax, A["N"], A["T"], jax.tree_util.tree_map
    ACIK = jnp.array(TUM_ACIK, jnp.float32)
    J, R, H, SINIR = plan["ADAY"], plan["DAL_TEKRAR"], plan["DAL_UFUK"], int(M.P.max_timesteps)

    def geri_don(S, iz, ts, ns):
        """Blok başından ikinci geçiş. PPO yok, sayaç yok, bellek yazımı yok. Geçmiş izi de yeniden kurulur. Yalnız seçilen anların eylem öncesi ve sonrası durumu saklanır."""
        p, B = S["par"], S["bellek"]
        _, kr, _ = jax.random.split(S["anahtar"], 3)

        def al(d, o, gc, o2, d2, e, k2):
            return dict(once=dict(dunya=tm(lambda x: x[ns], d), obs=o[ns], gecici=gc[ns]), sonra=dict(dunya=tm(lambda x: x[ns], d2), obs=o2[ns], odul=e["odul"][ns], bitti=e["bitti"][ns], olum=e["olum"][ns], sure=e["sure"][ns], fark=e["fark"][ns]),
                        anahtar=jax.random.split(k2, N)[ns])

        def adim(c, x):
            d, o, gc, kap, m = c
            t, k, z = x
            k1, k2, k3 = jax.random.split(k, 3)
            (l, *_), ic = M.ag_tam(p, B, ACIK, o, gc)
            ay = jax.random.categorical(k1, l).astype(jnp.int32)
            o2, d2, e = M.oyna(k2, d, o, z["a"], N)
            bu = ts == t
            kap = tm(lambda y, q: jnp.where(bu.reshape((-1,) + (1,) * (y.ndim - 1)), y, q), al(d, o, gc, o2, d2, e, k2), kap)
            ayri = sum((e[q] != z[q]).sum() for q in ("bitti", "olum", "sure", "yeme", "icme"))
            fark = jnp.stack([jnp.abs(o - z["obs"]).max(), jnp.abs(gc - z["gecici"]).max(), jnp.abs(e["odul"] - z["odul"]).max(), jnp.abs(e["hasar"] - z["hasar"]).max(), jnp.abs(m - z["m"]).max()])
            b = e["bitti"]
            o3, d3 = lax.cond(b.any(), lambda: M.sec(b, M.dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            return (d3, o3, M.gecici_yap(z["a"], e["fark"]) * (1 - b.astype(jnp.float32))[:, None], kap, M.iz_guncelle(m, ic["h"], b)), dict(eylem=(ay != z["a"]).sum().astype(jnp.int32), ayri=ayri.astype(jnp.int32), fark=fark)
        d0, o0, g0 = S["dunya"], S["obs"], S["gecici"]
        k0 = jax.random.split(kr, T)
        o1, d1, e1 = M.oyna(k0[0], d0, o0, iz["a"][0], N)
        bos = tm(jnp.zeros_like, al(d0, o0, g0, o1, d1, e1, k0[0]))
        (d, o, gc, kap, m), s = lax.scan(adim, (d0, o0, g0, bos, S["gecmis"]["m"]), (jnp.arange(T), k0, iz))
        return kap, dict(dunya=d, obs=o, gecici=gc, m=m), dict(eylem=s["eylem"].sum(), ayri=s["ayri"].sum(), fark=s["fark"].max(0))

    def tek_oyna(k, d, a):
        """Her seçili dünya kendi alt anahtarıyla tek başına oynatılır: yeniden split yok."""
        o2, d2, odul, bitti, _ = jax.vmap(M.env.step, in_axes=(0, 0, 0, None))(k, d, a, M.P)
        return dict(dunya=M.guclu(d2), obs=o2, odul=odul.astype(jnp.float32), bitti=bitti)

    def ornek_anahtari(ana, no, kim):
        k = jax.random.fold_in(jax.random.PRNGKey(ana), no)
        return jax.vmap(lambda i: jax.random.fold_in(k, i))(kim)

    def aday_cek(kk, L, a):
        """Gerçek eylem + maskeli Gumbel ile politikadan geri koymadan ADAY−1 farklı eylem. Oyunun gizli bilgisini görmez."""
        def bir(k, l, a):
            u = jnp.maximum(jax.random.uniform(k, (17,)), 1e-30)
            g = jnp.where(jnp.arange(17) == a, -jnp.inf, l - jnp.log(-jnp.log(u)))
            return jnp.concatenate([a[None], lax.top_k(g, J - 1)[1].astype(jnp.int32)])
        return jax.vmap(bir)(kk, L, a)

    def dallan(p, B, an, adaylar, kk):
        """Bir an grubunun bütün dalları. Dalların her biri kendi gözlemiyle karar verir; biten dalın sonrası maskelidir."""
        g = adaylar.shape[0]
        n = g * J * R
        ig, ij, ir = [np.asarray(q).reshape(-1) for q in np.meshgrid(np.arange(g), np.arange(J), np.arange(R), indexing="ij")]
        yay = lambda x: x[jnp.asarray(ig)]
        d0, o0, g0 = tm(yay, an["dunya"]), yay(an["obs"]), yay(an["gecici"])
        a0 = adaylar[jnp.asarray(ig), jnp.asarray(ij)]
        kt = jax.vmap(jax.random.fold_in)(yay(kk), jnp.asarray(ir))      # örnek ve tekrar; aday numarası girmez: üç dal eşlidir
        ufuk = jnp.minimum(H, jnp.maximum(SINIR - d0.timestep, 1))
        sifir, isl = jnp.zeros(n, jnp.float32), jnp.zeros(n, jnp.int32)
        c0 = (d0, o0, g0, jnp.ones(n, bool), dict(G=sifir, adim=isl, olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), hasar=sifir, yeme=isl, icme=isl, N=jnp.zeros((n, KAYNAK_SAYISI + 1), jnp.float32), pay=sifir, G_can=sifir))
        q0 = M.doluluk(d0)
        c_bas = KAYNAK_AGIRLIK * jnp.square(1 - q0)                     # kaynak başına başlangıç maliyeti
        kup = lambda x: x.reshape((g, J, R) + x.shape[1:])

        def adim(c, s):
            d, o, gc, canli, t = c
            ufukta = s < ufuk                                           # üç dalda aynı ortak ufuk
            k = jax.vmap(lambda q: jax.random.split(jax.random.fold_in(q, s)))(kt)
            a = jnp.where(s == 0, a0, jax.vmap(jax.random.categorical)(k[:, 1], M.ag(p, B, ACIK, o, gc)[0]).astype(jnp.int32))
            m = canli & (s < ufuk)
            mf, mi = m.astype(jnp.float32), m.astype(jnp.int32)
            o2, d2, e = M.oyna_k(k[:, 0], d, o, a, n)
            # İhtiyaç: yaşayan adımda gerçekleşen kaynak maliyeti; ölüm adımından ortak ufkun sonuna kadar maliyet 1.
            oldu = t["olum"] | (m & e["olum"])
            yasar = (m & ~e["olum"]).astype(jnp.float32)[:, None]
            gs = jnp.float32(A["GAMMA"]) ** s.astype(jnp.float32) * ufukta.astype(jnp.float32)
            kn = jnp.concatenate([(c_bas - KAYNAK_AGIRLIK * jnp.square(1 - M.doluluk(d2))) * yasar, ((c_bas.sum(-1) - 1.) * oldu.astype(jnp.float32))[:, None]], 1)
            t = dict(N=t["N"] + gs[:, None] * kn, pay=t["pay"] + gs, G_can=t["G_can"] + jnp.float32(A["GAMMA"]) ** s.astype(jnp.float32) * .1 * e["fark"][:, 0] * mf, G=t["G"] + jnp.float32(A["GAMMA"]) ** s.astype(jnp.float32) * e["odul"] * mf, adim=t["adim"] + mi, olum=t["olum"] | (m & e["olum"]), sure=t["sure"] | (m & e["sure"]),
                     hasar=t["hasar"] + e["hasar"] * mf, yeme=t["yeme"] + e["yeme"] * mi, icme=t["icme"] + e["icme"] * mi)
            # İlk eylemler gerçekten farklı bir sonraki gözleme veya duruma götürdü mü? (aday çiftleri)
            es = lambda x: jnp.stack([(kup(x)[:, u] == kup(x)[:, v]).reshape(g, R, -1).all(-1) for u, v in CIFT3], 1)
            ayni = dict(obs=es(o2), durum=jnp.stack([es(q) for q in jax.tree_util.tree_leaves(d2)]).all(0))
            d, o, gc = M.sec(m, (d2, o2, M.gecici_yap(a, e["fark"])), (d, o, gc))
            return (d, o, gc, m & ~e["bitti"], t), (ayni, dict(G=t["G"], N=t["N"] / t["pay"][:, None], olum=t["olum"]))
        (d, o, gc, _, t), (ayni, ara) = lax.scan(adim, c0, jnp.arange(H))
        V = M.ag(p, B, ACIK, o, gc)[1] * (1 - t["olum"].astype(jnp.float32))
        t = dict(t)
        bil = t.pop("N") / t.pop("pay")[:, None]
        son = dict(t, N=bil.sum(-1), **{f"N_{ad}": bil[:, i] for i, ad in enumerate((*KAYNAK_ADI, "olum"))}, GV=t["G"] + jnp.float32(A["GAMMA"]) ** t["adim"].astype(jnp.float32) * V, ufuk=ufuk, can=d.player_health, besin=d.player_food, su=d.player_drink, enerji=d.player_energy,
                   basarim=d.achievements.sum(1).astype(jnp.int32) - d0.achievements.sum(1).astype(jnp.int32))
        for k_, v in ara.items():                                       # 4, 8 ve 16. adım sonundaki birikim
            son[f"ara_{k_}"] = jnp.stack([v[min(q, H) - 1] for q in plan["ARA_UFUK"]], 1)
        return dict({k: kup(v) for k, v in son.items()}, ayni_obs=ayni["obs"][0], ayni_durum=ayni["durum"][0])
    return SimpleNamespace(geri_don=jax.jit(geri_don), tek_oyna=jax.jit(tek_oyna), ornek_anahtari=ornek_anahtari, aday_cek=jax.jit(aday_cek), dallan=jax.jit(dallan))


CIFT3 = ((0, 1), (0, 2), (1, 2))
IZ_DONUS = ("a", "obs", "gecici", "odul", "hasar", "bitti", "olum", "sure", "yeme", "icme", "m")


def ana_don(M, X, S, S2, R, sec):
    """Seçilen anların tam dünya durumunu yeniden kurar ve üç bağımsız yoldan doğrular. Uyuşmazlıkta deney durur."""
    jax, jnp, N = M.jax, M.jnp, M.A["N"]
    ts, ns = np.asarray(sec) // N, np.asarray(sec) % N
    kap, uc, s = X.dal.geri_don(S, {k: R[k] for k in IZ_DONUS}, jnp.asarray(ts), jnp.asarray(ns))
    s = {k: np.asarray(v) for k, v in s.items()}
    tam, en = agac_farki(uc, dict({k: S2[k] for k in ("dunya", "obs", "gecici")}, m=S2["gecmis"]["m"]))
    a = R["a"].reshape(-1)[jnp.asarray(sec)]
    tek = X.dal.tek_oyna(kap["anahtar"], kap["once"]["dunya"], a)
    tam2, en2 = agac_farki(tek, {k: kap["sonra"][k] for k in ("dunya", "obs", "odul", "bitti")})
    obs = float(np.abs(np.asarray(kap["once"]["obs"]) - np.asarray(R["obs"])[ts, ns]).max())
    r = dict(eylem_ayrilan=int(s["eylem"]), olay_ayrilan=int(s["ayri"]), akis_farki=float(s["fark"].max()), blok_sonu_tam_sayilar_ayni=tam, blok_sonu_fark=en, tek_dunya_tam_sayilar_ayni=tam2, tek_dunya_fark=en2, secilen_gozlem_farki=obs)
    if not tam or not tam2 or r["olay_ayrilan"] or r["eylem_ayrilan"] > EYLEM_SAPMA or not all(np.isfinite(r[k]) and r[k] <= TOL for k in ("akis_farki", "blok_sonu_fark", "tek_dunya_fark", "secilen_gozlem_farki")):
        raise DersHatasi(f"Oyun anı bire bir yeniden kurulamadı: {r}. Dallanma yapılmadı, deney durduruldu.")
    return kap["once"], r


def dallari_uret(M, X, p, B, an, L, a, kim, no, anahtar=None, grup=None):
    """Bütün anların dalları, küçük gruplarla. Anahtar yalnız blok, örnek ve tekrara bağlıdır; grup boyutu sonucu değiştirmez."""
    jax, jnp, plan = M.jax, M.jnp, M.PLAN
    ka, kd = (ANAHTAR["aday"], ANAHTAR["dal"]) if anahtar is None else (anahtar, anahtar + 1)
    g, n, kim = grup or plan["DAL_GRUP"], len(kim), jnp.asarray(np.asarray(kim, np.int32))
    aday = X.dal.aday_cek(X.dal.ornek_anahtari(ka, no, kim), L, a)
    kk, parca = X.dal.ornek_anahtari(kd, no, kim), []
    for i in range(0, n, g):
        j = jnp.asarray(np.minimum(np.arange(i, i + g), n - 1))          # son grup sabit boyuta tamamlanır, fazlası atılır
        r = jax.device_get(X.dal.dallan(p, B, jax.tree_util.tree_map(lambda x: x[j], an), aday[j], kk[j]))
        parca.append({k: np.asarray(v)[:min(g, n - i)] for k, v in r.items()})
    d = {k: np.concatenate([q[k] for q in parca]) for k in parca[0]}
    if not all(np.isfinite(d[k]).all() for k in ("G", "GV", "N", "hasar")):
        raise DersHatasi("Dallarda sonlu olmayan getiri var. Deney durduruldu.")
    aday = np.asarray(aday)
    if (np.sort(aday, 1)[:, 1:] == np.sort(aday, 1)[:, :-1]).any() or not np.array_equal(aday[:, 0], np.asarray(a)):
        raise DersHatasi("Aday eylemler farklı değil veya ilki gerçek eylem değil.")
    return aday, d


def karsilastir(G, plan, olcek=None):
    """G[örnek, aday, tekrar] → z[örnek, aday]. Eşit getirili adaylar eşit z alır; üçü eşitse z tam sıfırdır."""
    m = np.asarray(G, np.float64).mean(2)
    delta = m - m.mean(1, keepdims=True)
    delta[(m == m[:, :1]).all(1)] = 0.
    s = float(np.sqrt(np.mean(np.square(delta)))) if olcek is None else float(olcek)       # olcek: ayrılmış anlarda eğitim bloklarından gelir
    z = np.zeros_like(delta) if s <= plan["RMS_ALT"] else np.clip(delta / s, -plan["KIRP_Z"], plan["KIRP_Z"])
    return z.astype(np.float32), delta, s


def z17_kur(aday, z):
    q = np.zeros((len(z), 17), np.float32)
    np.put_along_axis(q, np.asarray(aday), z, 1)
    return q


# ═════════════ 10 · Aktarım işlemleri ═════════════
def bos_bellek(M):
    """obs, sonuc, eylem, oncelik, sayi, dolu alanlarının fiziksel olarak boş hâli. Tür ve şekil korunur."""
    y, jnp = M.A["YUVA"], M.jnp
    return dict(obs=jnp.zeros((y, 1345), jnp.float32), sonuc=jnp.zeros((y, 4), jnp.float32), eylem=jnp.zeros(y, jnp.int32),
                oncelik=jnp.zeros(y, jnp.float32), sayi=jnp.zeros(y, jnp.int32), dolu=jnp.zeros(y, bool))


def arac_kur(M):
    """Aktarımın JAX işlemleri. Ağ, oyun ve PPO 3. derstekiyle aynı M'den gelir."""
    jax, jnp, A = M.jax, M.jnp, M.A
    lax, G, N = jax.lax, A["GIZLI"], A["N"]
    donuk = G + 21 + 3                                  # giriş sırası: gövde G, geçici 21, eski 3, yeni okuma 21
    if M.par0["orta_w"].shape != (donuk + 21, G):
        raise DersHatasi("Orta katmanın giriş düzeni beklenenden farklı.")
    satir = (jnp.arange(donuk + 21) < donuk).astype(jnp.float32)[:, None]
    maske = lambda *a, **k: jnp.array(kol_maske(*a, **k), jnp.float32)
    acik = jnp.array(TUM_ACIK, jnp.float32)

    def cikar(p, B, maske, o, gc, m):
        (l, v, r, w), ic = M.ag_tam(p, B, maske, o, gc, m=m)
        return dict(logit=l, lp=jax.nn.log_softmax(l), deger=v, risk=r, yeni=ic["yeni"], w=w)

    def yardimci(p, ad, bos, x, lr, maske):
        """KL(öğretmen || öğrenci). Öğrenci yeni belleği göremez; hedef ve geçmiş izi sabittir, gradyan taşımaz. maske kolun kendi maskesidir."""
        t, m_ = lax.stop_gradient(x["hedef"]), lax.stop_gradient(x["m"])

        def kayip(alt):
            lp = cikar(dict(p, **alt), bos, maske, x["obs"], x["gecici"], m_)["lp"]
            return (jnp.exp(t) * (t - lp)).sum(-1).mean(), dict(uyum=(t.argmax(-1) == lp.argmax(-1)).astype(jnp.float32).mean())
        tm = jax.tree_util.tree_map
        (kl, b), g = jax.value_and_grad(kayip, has_aux=True)({k: p[k] for k in egitilen(p)})
        g = dict(g, orta_w=g["orta_w"] * satir)
        norm = jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(g)))
        olcek = jnp.minimum(1., M.PLAN["YGRAD"] / (norm + 1e-8))
        n = ad["t"] + 1
        m = tm(lambda a, q: .9 * a + .1 * olcek * q, ad["m"], g)
        v = tm(lambda a, q: .999 * a + .001 * jnp.square(olcek * q), ad["v"], g)
        c1, c2 = 1 - .9 ** n.astype(jnp.float32), 1 - .999 ** n.astype(jnp.float32)
        alt = tm(lambda q, a, c: q - lr * (a / c1) / (jnp.sqrt(c / c2) + 1e-5), {k: p[k] for k in egitilen(p)}, m, v)
        sonlu = jnp.stack([jnp.isfinite(q).all() for q in jax.tree_util.tree_leaves((alt, m, v, kl, norm))]).all()
        return dict(p, **alt), dict(m=m, v=v, t=n), dict(kl=kl, gradyan=norm, sonlu=sonlu, uyum=b["uyum"])

    def hedef_gradyan(p, bos, x, maske):
        """Aktarım kaybının gradyanı; hiçbir ağırlık değişmez."""
        t, m_ = lax.stop_gradient(x["hedef"]), lax.stop_gradient(x["m"])

        def kayip(alt):
            lp = cikar(dict(p, **alt), bos, maske, x["obs"], x["gecici"], m_)["lp"]
            return (jnp.exp(t) * (t - lp)).sum(-1).mean(), lp
        g = jax.value_and_grad(kayip, has_aux=True)({k: p[k] for k in egitilen(p)})[1]
        return dict(g, orta_w=g["orta_w"] * satir)

    def duzelt17(L, z17, beta):
        """hedef = log_softmax(L + beta · z17). Düzeltilmeyen eylemlerin birbirine oranı değişmez; hedef sabittir."""
        return lax.stop_gradient(jax.nn.log_softmax(L + beta * z17))

    def temsil(p, B, maske, o, gc):
        """Gövde h ve orta temsil x. İkisi de geçmiş izinden bağımsızdır."""
        ic = M.ag_tam(p, B, maske, o, gc)[1]
        return ic["h"], ic["x"]

    def yol_oku(p, B, maske, o, gc, m):
        """Ek yolun içi: girişin iki parçasının U izdüşümü, etkinlik ve logit katkısı."""
        x = temsil(p, B, maske, o, gc)[1]
        ux, um = x @ p["yol_u"], GECMIS_KAT * maske[4] * (m @ p["yol_u"])
        y = jnp.tanh(ux + um + p["yol_b"])
        return dict(ux=ux, um=um, y=y, katki=y @ p["yol_v"])

    def yard_adam(p):
        z = {k: jnp.zeros_like(p[k]) for k in egitilen(p)}
        return dict(m=z, v=z, t=jnp.zeros((), jnp.int32))

    return SimpleNamespace(cikar=jax.jit(cikar), duzelt17=jax.jit(duzelt17), temsil=jax.jit(temsil), yol_oku=jax.jit(yol_oku), dal=dal_kur(M), yardimci=jax.jit(yardimci), hedef_gradyan=jax.jit(hedef_gradyan), yard_adam=yard_adam, maske=maske, acik=acik, donuk=donuk)


def ortak_ilerlet(M, X, S, bas, son, tampon, ozetler, hamlar=None, kanca=lambda ad: None):
    """[bas, son) PPO güncellemeleri. Son SON güncellemede ortak örnekler, geçmiş izleri, dallar ve dört hedef yalnız RAM'e alınır."""
    jax, plan, say = M.jax, M.PLAN, {}
    for i in range(bas, son):
        S2, o, R = M.blok_iz(S)
        jax.block_until_ready(S2)
        o = jax.device_get(o)
        if not bool(o["sonlu"]):
            raise DersHatasi("Ortak aşamada sonlu olmayan parametre oluştu. Deney durduruldu.")
        ekle(say, o)
        if i >= plan["ORTAK"] - plan["SON"]:
            t, oz, ham = kol_hedefleri(M, X, S, S2, R, i, kanca=kanca)       # S: bu güncellemenin bütün kararlarını veren blok başı
            if hamlar is not None:
                hamlar.append(ham)
            tampon.append(t)
            ozetler.append(oz)
        S = S2
        kanca(f"iz/{i}")
    return S, say


def kol_hedefleri(M, X, S, S2, R, no, prova=None, kanca=lambda ad: None, olcek=(None, None)):
    """Bir bloğun ortak örneklerini, dallarını ve dört hedefini kurar. Öğretmen, eylemi üreten blok başı ağırlık ve bellektir; ek yolu yoktur.
    Dal sonuçları yalnız hedefe girer. Geçmiş izi, o bloğun gerçek gövde ağırlıklarıyla akışta üretilmiş eylem öncesi değerdir."""
    jax, jnp, plan, n, p, B = M.jax, M.jnp, M.PLAN, R["a"].size, S["par"], S["bellek"]
    r = {k: np.asarray(v) for k, v in jax.device_get({k: R[k] for k in (*SECIM_ALANLARI, "a", "m")}).items()}
    if not all(np.isfinite(r[k]).all() for k in ("risk", "odul", "av", "lp", "v", "m")):
        raise DersHatasi("Akışta sonlu olmayan risk, ödül, avantaj, değer, geçmiş izi veya log olasılık var.")
    if not np.array_equal((r["m"][1:] == 0).all(-1), r["bitti"][:-1]):
        raise DersHatasi("Geçmiş izi yalnız bölüm sınırında sıfır olmalıydı. Mekanizma hatası; deney durduruldu.")
    ob, gc = R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21)
    uyuyor = np.asarray(ob[:, 1344]).reshape(r["bitti"].shape) > .5
    sec, havuz_, P = ornek_sec(r, uyuyor, no, plan, M.A["UFUK"], prova)
    z_hep, rms, _ = sinyal(r["av"], havuz_, plan)                          # yalnız tanı: GAE 4E hedeflerine girmez
    a, j = r["a"].ravel()[sec].astype(np.int32), jnp.asarray(sec)
    o, g, m, ja = ob[j], gc[j], R["m"].reshape(n, -1)[j], jnp.asarray(a)
    L = X.cikar(p, B, X.acik, o, g, m)["lp"]
    lp_fark = float(np.abs(np.asarray(L)[np.arange(len(a)), a] - r["lp"].ravel()[sec]).max())
    if not np.isfinite(lp_fark) or lp_fark > LP_TOL:
        raise DersHatasi(f"Seçilen eylemin öğretmen log olasılığı akıştakiyle uyuşmuyor ({lp_fark:.1e}). Deney durduruldu.")
    an, donus = ana_don(M, X, S, S2, R, sec)
    b = time.monotonic()
    aday, D = dallari_uret(M, X, p, B, an, L, ja, sec, no, prova)
    sure = time.monotonic() - b
    kanca(f"dal/{no}")
    (zG, dG, sG), (zN, dN, sN) = karsilastir(D["G"], plan, olcek[0]), karsilastir(D["N"], plan, olcek[1])
    zNt = dondur(zN, no, prova)
    z, zt, beta = birlestir_z(zG, zN, plan), birlestir_z(zG, zNt, plan), jnp.float32(plan["BETA"])
    duz17 = lambda q: X.duzelt17(L, jnp.asarray(z17_kur(aday, q)), beta)
    t = dict({k: jnp.asarray(v) for k, v in dict(aday=aday, zG=zG, zN=zN, zN_ters=zNt, z=z, z_ters=zt).items()}, obs=o, gecici=g, m=m, a=ja, L=L, akis=sec % r["bitti"].shape[1],
             duz=duz17(np.zeros_like(z)), oyun=duz17(zG), ihtiyac=duz17(z), ters=duz17(zt))
    w, T_, N_ = np.asarray(P["gecerli"]).ravel(), *r["bitti"].shape
    yas = np.zeros((T_, N_), np.int64)                                      # örneğin bölüm içindeki adımı
    yas[0] = np.asarray(S["bol"]["uzunluk"])
    for q in range(1, T_):
        yas[q] = np.where(r["bitti"][q - 1], 0, yas[q - 1] + 1)
    yas = yas.ravel()[sec]
    esik = plan["KIRP_Z"]
    ozet = dict(no=no, adim=n, gecerli_pencere=int(w.sum()), uyku_dislanan=int((w & uyuyor.ravel()).sum()), aday=len(havuz_), ornek=len(sec), gae_rms=rms, s_oyun=sG, s_ihtiyac=sN, oyun_sinyal_yok=bool(sG <= plan["RMS_ALT"]), ihtiyac_sinyal_yok=bool(sN <= plan["RMS_ALT"]),
                oyun_isaret=isaret_say(zG.ravel()), ihtiyac_isaret=isaret_say(zN.ravel()), oyun_doygun=int((np.abs(zG) >= esik).sum()), ihtiyac_doygun=int((np.abs(zN) >= esik).sum()), birlesik_doygun=int((np.abs(z) >= esik).sum()),
                ornek_eylem=np.bincount(a, minlength=17).tolist(), aday_eylem=np.bincount(aday[:, 1:].ravel(), minlength=17).tolist(), dunya=len(set((sec % N_).tolist())), gecmissiz_an=int((np.asarray(m) == 0).all(1).sum()), bolum_adimi_medyan=float(np.median(yas)), bolum_adimi_16_alti=int((yas < 16).sum()),
                lp_fark=lp_fark, donus=donus, dal_sn=round(sure, 3), dal_adim=int(D["adim"].sum()), dal_adim_ust=int(np.prod(D["adim"].shape) * plan["DAL_UFUK"]), kisa_ufuk=int((D["ufuk"][:, 0, 0] < plan["DAL_UFUK"]).sum()), olen_dal=int(D["olum"].sum()))
    ham = dict(D, delta=dG, delta_N=dN, aday=aday, zG=zG, zN=zN, zN_ters=zNt, z=z, z_ters=zt, z_gae=z_hep[sec].astype(np.float32), sec=sec, akis=sec % N_, blok=np.full(len(sec), no))
    return t, ozet, ham


def tampon_birlestir(M, t):
    b = {k: M.jnp.concatenate([x[k] for x in t], 0) for k in t[0]}
    n = M.PLAN["SON"] * M.PLAN["ORNEK"]
    if any(len(v) != n or not np.isfinite(np.asarray(v)).all() for v in b.values()):
        raise DersHatasi("Geçici örnek tamponu beklenen boyutta veya sonlu değil.")
    for k in HEDEFLER:
        if np.abs(np.exp(np.asarray(b[k], np.float64)).sum(-1) - 1).max() > 1e-4:
            raise DersHatasi(f"{k} hedefi olasılık dağılımı değil.")
    return b


def kol_verisi(t, kol):
    """Aktarıma yalnız bunlar girer: aynı gözlem, bağlam ve eylem öncesi iz, bir de kolun hedefi. Eylem, getiri, ihtiyaç sonucu, dünya durumu ve gelecek bilgisi öğrenciye verilmez."""
    return dict(obs=t["obs"], gecici=t["gecici"], m=t["m"], hedef=t[HEDEF_KOL[kol]])


def tampon_ozetleri(t):
    r = {k: agac_ozeti(kol_verisi(t, k)) for k in HEDEF_KOL}
    if r["B"] != r["D"] or r["C"] != r["E"]:
        raise DersHatasi("B/D veya C/E hedefleri bire bir aynı değil.")
    return dict(r, sinyal=agac_ozeti({k: t[k] for k in ("a", "aday", "zG", "zN", "zN_ters", "z", "z_ters", "L")}), gecmis=agac_ozeti({"m": t["m"]}))


def kl_ornek(p, q):
    p, q = np.asarray(p, np.float64), np.asarray(q, np.float64)
    return (np.exp(p) * (p - q)).sum(-1)


kl_ort = lambda p, q: float(kl_ornek(p, q).mean())


def grup_ort(x, z):
    x, z = np.asarray(x).ravel(), np.asarray(z).ravel()
    f = lambda m: float(x[m].mean()) if m.any() else None
    return dict(pozitif=f(z > 0), negatif=f(z < 0))


def aday_olasilik(lp, aday):
    return np.take_along_axis(np.exp(np.asarray(lp, np.float64)), np.asarray(aday), 1)


def yuzdelik(x, q=(50, 90, 99)):
    x = np.asarray(x, np.float64)
    return dict(ort=float(x.mean()), **{f"y{k}": float(np.percentile(x, k)) for k in q})


def hedef_ozeti(M, X, t):
    """Hedefler gerçekten değişti mi ve ne kadar? Yalnız sayısal özet; hedefler diske yazılmaz."""
    ad, a = np.asarray(t["aday"]), np.asarray(t["a"])
    zG, zN, zNt, z, zt = [np.asarray(t[k], np.float64) for k in ("zG", "zN", "zN_ters", "z", "z_ters")]
    P, esik = {k: aday_olasilik(t[k], ad) for k in HEDEFLER}, M.PLAN["KIRP_Z"]
    ham = zG + M.PLAN["IHTIYAC_KAT"] * zN
    norm = lambda q: float(np.sqrt(np.square(q).sum(1).mean()))
    w = (zG != 0) & (zN != 0)
    r = dict(n=len(z), ihtiyac_hepsi_sifir=not zN.any(), oyun_hepsi_sifir=not zG.any(), EF_ayni=bool(np.array_equal(np.asarray(t["ihtiyac"]), np.asarray(t["ters"]))),
             F_coklu_kume_korundu=bool(np.array_equal(np.sort(zN, 1), np.sort(zNt, 1))), F_ihtiyaci_ayni_kalan_ornek=int((zN == zNt).all(1).sum()), F_hedefi_ayni_kalan_ornek=int((z == zt).all(1).sum()), F_deger_degisen=float((zN != zNt).mean()),
             norm=dict(oyun=norm(zG), ihtiyac=norm(z), ters=norm(zt), yalniz_zN=norm(zN)), doygun=dict(oyun=float((np.abs(zG) >= esik).mean()), ihtiyac=float((np.abs(z) >= esik).mean()), ters=float((np.abs(zt) >= esik).mean()), kirpilan_birlesim=float((np.abs(ham) > esik).mean())),
             etkin_ornek=dict(oyun=float((zG != 0).any(1).mean()), ihtiyac=float((zN != 0).any(1).mean()), birlesik=float((z != 0).any(1).mean()), yalniz_ihtiyac=float(((zN != 0).any(1) & ~(zG != 0).any(1)).mean())),
             zG_zN_ayni_isaret=float((np.sign(zG[w]) == np.sign(zN[w])).mean()) if w.any() else None, zG_zN_korelasyon=float((zG * zN).sum() / max(np.sqrt(np.square(zG).sum() * np.square(zN).sum()), 1e-30)), hedef={}, uzaklik={})
    for k, q in (("oyun", zG), ("ihtiyac", z), ("ters", zt)):
        e = P[k] - P["duz"]
        r["hedef"][k] = dict(oz_kl=yuzdelik(kl_ornek(t[k], t["duz"])), en_olasi_degisen=float((np.asarray(t[k]).argmax(-1) != np.asarray(t["duz"]).argmax(-1)).mean()), kendi_z=grup_ort(e, q), ihtiyac_z=grup_ort(e, zN), gercek_eylem_degisimi=float(np.abs(e[:, 0]).mean()))
    for x, y in (("ihtiyac", "oyun"), ("ihtiyac", "ters"), ("ihtiyac", "duz"), ("oyun", "duz"), ("ters", "oyun")):
        r["uzaklik"][f"{x}−{y}"] = kl_ort(t[x], t[y])
    return r


# ── Bilgi değeri: alternatifler öğrenmeye değer bir şey söylüyor mu? ──
def en_iyi(g):
    """Her örnekte en yüksek getirili adayların tamamı. Bağda rastgele birini seçip sahte doğru cevap üretmez."""
    return g == g.max(1, keepdims=True)




def iz_olcegi(M, X, p, t):
    """Geçmiş izi ile eklendiği orta temsilin gerçek büyüklükleri. Katsayı bu ölçüme göre ayarlanmaz; yalnız raporlanır."""
    h, x = [np.asarray(v, np.float64) for v in X.temsil(p, bos_bellek(M), X.maske("A"), t["obs"], t["gecici"])]
    m = np.asarray(t["m"], np.float64)
    var = (m != 0).any(1)
    boy = lambda v: np.linalg.norm(v, axis=1)
    k = GECMIS_KAT * m
    u = np.asarray(yol_baslangici(M)["yol_u"], np.float64)
    r = dict(n=len(m), gecmisi_olan=int(var.sum()), rms=dict(h=float(np.sqrt(np.square(h).mean())), x=float(np.sqrt(np.square(x).mean())), m=float(np.sqrt(np.square(m).mean())), eklenen=float(np.sqrt(np.square(k).mean()))))
    if var.any():
        o, c = boy(k)[var] / np.maximum(boy(x)[var], 1e-12), (k * x).sum(1)[var] / np.maximum(boy(k) * boy(x), 1e-12)[var]
        r.update(eklenen_bolu_x=yuzdelik(o, (10, 50, 90)), kosinus_eklenen_x=yuzdelik(c, (10, 50, 90)), h_m_kosinus=float(((h * m).sum(1)[var] / np.maximum(boy(h) * boy(m), 1e-12)[var]).mean()),
                 anlar_arasi_std=dict(x=float(x.std(0).mean()), eklenen=float(k.std(0).mean())), U_izdusum_rms=dict(x=float(np.sqrt(np.square(x @ u).mean())), eklenen=float(np.sqrt(np.square(k @ u).mean()))))
    return r




def yardimci_sira(M, n):
    return np.concatenate([np.random.default_rng([ANAHTAR["sira"], g]).permutation(n) for g in range(M.PLAN["YGECIS"])]).reshape(-1, M.PLAN["MB"])


def aktar(M, X, par, kol, tampon, lr=None, n_en=None, ara=None, sira=None):
    """4E'nin yardımcı güncellemeleri: aynı minibatch sırası, sıfır yardımcı Adam; ana Adam'a dokunulmaz. ara(kol, i, ağırlık) yalnız kayıt içindir."""
    jax, jnp, plan = M.jax, M.jnp, M.PLAN
    lr = plan["YLR"] if lr is None else lr
    bos, p, ad, seri, maske = bos_bellek(M), par, X.yard_adam(par), [], X.maske(kol)
    for i, s in enumerate((yardimci_sira(M, len(tampon["obs"])) if sira is None else sira)[:n_en]):
        x = {k: v[jnp.asarray(s)] for k, v in tampon.items()}
        p, ad, o = X.yardimci(p, ad, bos, x, jnp.float32(lr), maske)
        o = {k: float(v) for k, v in jax.device_get(o).items()}
        if not o["sonlu"]:
            raise DersHatasi(f"{kol} kolunun aktarımında sonlu olmayan sayı oluştu.")
        seri.append(o)
        if ara:
            ara(kol, i + 1, p)
    return p, dict(guncelleme=len(seri), ilk_kl=round(seri[0]["kl"], 7), son_kl=round(seri[-1]["kl"], 7), en_buyuk_gradyan=round(max(q["gradyan"] for q in seri), 5), kl_serisi=[round(q["kl"], 7) for q in seri])


def donuk_denetimi(X, once, sonra):
    """Yalnız izinli parametreler değişmiş mi?"""
    d = X.donuk
    kotu = [k for k in once if k not in egitilen(once) and not np.array_equal(np.asarray(once[k]), np.asarray(sonra[k]))]
    if not np.array_equal(np.asarray(once["orta_w"])[d:], np.asarray(sonra["orta_w"])[d:]):
        kotu.append("orta_w yeni okuma satırları")
    if set(once) != set(sonra):
        kotu.append("parametre kümesi")
    if kotu:
        raise DersHatasi("Dondurulması gereken parametre değişti: " + ", ".join(kotu))


# ═════════════ 11 · Aşama I: 4E'de aktarım nerede kayboluyor? ═════════════
HAM_ALAN = ("G", "N", "sag", "can", "besin", "su", "enerji", "olum_payi", "N_olumsuz")
_AKIS = {}


def akis_araligi(x, akis, boot=4000):
    """Örnek ortalaması; 64 dünya akışı grup olarak yeniden örneklenir. Aynı anın iki yönü önceden ortalanmıştır, ayrı veri sayılmaz."""
    x, akis = np.asarray(x, np.float64), np.asarray(akis)
    if not len(x) or not np.isfinite(x).all():
        return None
    g, ters = np.unique(akis, return_inverse=True)
    top, say = np.bincount(ters, x, len(g)), np.bincount(ters, minlength=len(g))
    if (len(g), boot) not in _AKIS:
        _AKIS[len(g), boot] = np.random.default_rng([ANAHTAR["bootstrap"], 91, len(g)]).integers(len(g), size=(boot, len(g)))
    j = _AKIS[len(g), boot]
    c = top[j].sum(1) / say[j].sum(1)
    return dict(n=len(x), akis=len(g), ortalama=float(x.mean()), ar95=[float(k) for k in np.percentile(c, [2.5, 97.5])])


def ham_ufuk(H, k):
    """k. kayıt ufkundaki sonuçlar [an, aday, çekiliş]. N parçaları: dört kaynak ve ölüm cezası."""
    G, P, o = np.asarray(H["ara_G"], np.float64)[..., k], np.asarray(H["ara_N"], np.float64)[..., k, :], np.asarray(H["ara_olum"])[..., k]
    return dict({ad: P[..., i] for i, ad in enumerate(KAYNAK_ADI)}, G=G, N=P.sum(-1), sag=1. - o, olum_payi=P[..., 4], N_olumsuz=P[..., :4].sum(-1))


def sinyal_tanisi(H, plan):
    """Bir çekilişte seç, ötekinde ölç, rolleri çevir. Ölçekler yalnız seçim çekilişinden. Aynı seçimin sonucu 4, 8 ve 16 adımda ayrı okunur."""
    uf, blok, akis = plan["ARA_UFUK"], np.asarray(H["blok"]), np.asarray(H["akis"])
    U, n, son = [ham_ufuk(H, k) for k in range(len(uf))], len(blok), len(uf) - 1
    bloklar = [np.flatnonzero(blok == b) for b in np.unique(blok)]

    def z_(alan, k, r):
        q = np.zeros((n, U[k]["G"].shape[1]))
        for j in bloklar:
            q[j] = karsilastir(U[k][alan][j][:, :, r:r + 1], plan)[0]
        return q
    secim = {f"{ad}@{uf[k]}": (lambda r, a=a, k=k: z_(a, k, r)) for k in range(len(uf)) for ad, a in (("G", "G"), ("N", "N"), ("N ölümsüz", "N_olumsuz"))}
    secim["G + N@" + str(uf[son])] = lambda r: birlestir_z(z_("G", son, r), z_("N", son, r), plan)
    secim["G + N ölümsüz@" + str(uf[son])] = lambda r: birlestir_z(z_("G", son, r), z_("N_olumsuz", son, r), plan)
    deger = {}
    for ad, f in secim.items():
        m = [en_iyi(f(r)) for r in (0, 1)]                                  # beraberlikte ilgili adayların ortalaması
        deger[ad] = {str(uf[k]): {a: sum((U[k][a][:, :, 1 - r] * m[r]).sum(1) / m[r].sum(1) - U[k][a][:, :, 1 - r].mean(1) for r in (0, 1)) / 2 for a in HAM_ALAN} for k in range(len(uf))}
    ar = {ad: {k: {a: akis_araligi(x, akis) for a, x in v.items()} for k, v in d.items()} for ad, d in deger.items()}
    gn, g = "G + N@" + str(uf[son]), "G@" + str(uf[son])
    fark = {ad: {k: {a: akis_araligi(deger[ad][k][a] - deger[g][k][a], akis) for a in HAM_ALAN} for k in deger[ad]} for ad in (gn, "G + N ölümsüz@" + str(uf[son]))}
    mer = lambda x: x - x.mean(1, keepdims=True)
    kor = lambda a, b: float((a * b).sum() / max(np.sqrt((a * a).sum() * (b * b).sum()), 1e-30))
    rms = lambda a: float(np.sqrt(np.square(a).mean()))
    Gc, S = mer(np.asarray(H["G_can"], np.float64)), U[son]
    cift = dict(G_ici_can_payi_rms=rms(Gc), G_rms=rms(mer(S["G"])), N_can_rms=rms(mer(S["can"])), N_rms=rms(mer(S["N"])), N_olum_rms=rms(mer(S["olum_payi"])), G_can_ile_N_can_korelasyonu=kor(Gc, mer(S["can"])), G_ile_N_korelasyonu=kor(mer(S["G"]), mer(S["N"])),
                G_ile_N_canli_can_haric=kor(mer(S["G"]) - Gc, mer(S["N"]) - mer(S["can"])))
    t = {}
    for k in range(len(uf) - 1):                                            # aday çiftlerinin yönü kısa ufukta ve 16 adımda aynı mı?
        for a in ("G", "N"):
            x, y = [np.concatenate([np.sign(U[q][a].mean(2)[:, u] - U[q][a].mean(2)[:, v]) for u, v in CIFT3]) for q in (k, son)]
            iki = (x != 0) & (y != 0)
            t[f"{a}: {uf[k]} ile {uf[son]}"] = dict(cift=int(iki.sum()), ayni_yon=float((x == y)[iki].mean()) if iki.any() else None)
    return dict(an=n, akis=len(np.unique(akis)), secim=ar, GN_eksi_G=fark, cift_sayim=cift, ufuk_yonu=t, olen_dal=int(np.asarray(H["olum"]).sum()), olumlu_an=int(np.asarray(H["olum"]).any((1, 2)).sum()), kisa_ufuklu_an=int((np.asarray(H["ufuk"])[:, 0, 0] < plan["DAL_UFUK"]).sum()),
                tercih_degisen=float(np.mean([(en_iyi(secim[gn](r)) != en_iyi(secim[g](r))).any(1).mean() for r in (0, 1)])))


# ── Kolların kayıt noktaları ──
log_yumusak = lambda x: x - x.max(-1, keepdims=True) - np.log(np.exp(x - x.max(-1, keepdims=True)).sum(-1, keepdims=True))
merkezli = lambda x: x - x.mean(-1, keepdims=True)


def karar_farki(a, b, dis=None):
    """İki logit dizisi arasındaki fark; hiçbir sayı yuvarlanmaz. dis: ölçülen satırlar."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if dis is not None:
        a, b = a[dis], b[dis]
    if not len(a):
        return None
    p, q = log_yumusak(a), log_yumusak(b)
    s = np.sort(a, -1)
    return dict(n=len(a), logit=float(np.abs(merkezli(a) - merkezli(b)).mean()), logit_en_buyuk=float(np.abs(merkezli(a) - merkezli(b)).max()), kl=float((np.exp(p) * (p - q)).sum(-1).mean()), toplam_degisim=float(.5 * np.abs(np.exp(p) - np.exp(q)).sum(-1).mean()),
                en_olasi_degisen=float((a.argmax(-1) != b.argmax(-1)).mean()), pay_ortanca=float(np.median(s[:, -1] - s[:, -2])))


def tani_dizisi(t):
    """Aşama I ölçülerinin ihtiyaç duyduğu sayılar; yalnız RAM'de."""
    y = {k: np.asarray(t[k], np.float64) for k in ("zG", "zN", "z", "z_ters", *HEDEFLER)}
    return dict(y, aday=np.asarray(t["aday"]), akis=np.asarray(t["akis"]))


def an_olcusu(L, L0, kapali, d, kol):
    h = HEDEF_KOL[kol]
    z = dict(oyun=d["zG"], ihtiyac=d["z"], ters=d["z_ters"])[h]
    lp, P, P0 = log_yumusak(L.astype(np.float64)), aday_olasilik(log_yumusak(L.astype(np.float64)), d["aday"]), aday_olasilik(log_yumusak(L0.astype(np.float64)), d["aday"])
    e, he, m = P - P0, aday_olasilik(d[h], d["aday"]) - aday_olasilik(d["duz"], d["aday"]), z != 0
    return dict(kendi_hedefine_kl=kl_ort(d[h], lp), oyun_hedefine_kl=kl_ort(d["oyun"], lp), ihtiyac_hedefine_kl=kl_ort(d["ihtiyac"], lp), ham_logit=float(np.abs(L.astype(np.float64) - L0).mean()), baslangictan=karar_farki(L, L0),
                olasilik_kaymasi=grup_ort(e, z), hedefteki_kayma=grup_ort(he, z), isaret_uyumu=float((np.sign(e[m]) == np.sign(z[m])).mean()) if m.any() and e.any() else None, gecmis_kapaninca=None if kapali is None else karar_farki(L, kapali))


def cift_olcusu(Lx, Ly, d, x, y):
    """İki kolun aynı anlardaki farkı: yön, büyüklük ve hedefteki farkın izdüşümü ayrı ayrı."""
    e = aday_olasilik(log_yumusak(Lx.astype(np.float64)), d["aday"]) - aday_olasilik(log_yumusak(Ly.astype(np.float64)), d["aday"])
    h = aday_olasilik(d[HEDEF_KOL[x]], d["aday"]) - aday_olasilik(d[HEDEF_KOL[y]], d["aday"])
    zN = d["zN"]
    m, hh = zN != 0, float((h * h).sum())
    return dict(fark=karar_farki(Lx, Ly), ihtiyac_yonu=grup_ort(e, zN), hedefte_ihtiyac_yonu=grup_ort(h, zN), isaret_uyumu=float((np.sign(e[m]) == np.sign(zN[m])).mean()) if m.any() else None,
                hedefe_izdusum=float((e * h).sum() / hh) if hh > 0 else None, hedefle_kosinus=float((e * h).sum() / max(np.sqrt(hh * (e * e).sum()), 1e-300)) if hh > 0 and (e * e).sum() > 0 else None,
                yonlu_kayma=akis_araligi((e * np.sign(zN)).sum(1), d["akis"]))


TANI_GRUP = dict(yol_u=("yol_u",), yol_b=("yol_b",), yol_v=("yol_v",), yol=YOL_PAR, ortak_orta=("orta_w", "orta_b"), ortak_eylem=("eylem_w", "eylem_b"))


def grup_duz(X, g, grup):
    """Bir parametre grubunun tek vektörü; donuk 21 satır sayılmaz."""
    return np.concatenate([np.asarray(g[k], np.float64)[:X.donuk].ravel() if k == "orta_w" else np.asarray(g[k], np.float64).ravel() for k in grup])


def oran_ya_da_yok(a, b):
    return float(a / b) if b > 1e-12 else None                # sıfır veya çok küçük payda: tanımsız


def tani_ppo(M, X, S, par, kol, ara):
    """4E'nin silme sonrası olağan PPO'su: aynı ana Adam, kendi yol sayacı, her güncellemede boş yuva. Dünyalar yeni tanı anahtarından."""
    jax, jnp, bos = M.jax, M.jnp, bos_bellek(M)
    k0, k1 = jax.random.split(jax.random.PRNGKey(ANAHTAR["tani_ppo"]))
    o, d = M.dogur(k0, M.A["N"])
    Z = dict(par=par, adam=adam_genislet(M, S["adam"], par), bellek=bos, dunya=d, obs=o, gecici=jnp.zeros_like(S["gecici"]), bol=jax.tree_util.tree_map(jnp.zeros_like, S["bol"]), anahtar=k1, gecmis=dict(m=M.iz_bos(M.A["N"]), acik=jnp.float32(kol in ZAMANSAL)))
    r = {}
    for i in range(M.PLAN["KALICI"]):
        Y = Z
        Z, q, iz = M.blok_iz(Y)
        q = jax.device_get(q)
        if not bool(q["sonlu"]) or q["say"]["bellek_okuma"] != 0:
            raise DersHatasi("Aşama I PPO'sunda sonlu olmayan sayı veya silinmiş bellekten okuma var.")
        if i in (0, M.PLAN["KALICI"] - 1):
            fark = {k: np.asarray(Z["par"][k], np.float64) - np.asarray(Y["par"][k], np.float64) for k in Z["par"]}
            r["ilk" if i == 0 else "son"] = dict(ppo=i + 1, ilk_oran_sapmasi=ilk_oran(M, X, Y, iz, kol), kirpilan=float(q["ogr"]["kirpilan"]), kl=float(q["ogr"]["kl"]), gradyan=float(q["ogr"]["gradyan"]), adam_t=int(Z["adam"]["t"]), adam_t_yol=int(Z["adam"]["t_yol"]),
                                                  guncelleme_normu=float(np.sqrt(sum(np.square(v).sum() for v in fark.values()))), grup={g: dict(norm=float(np.linalg.norm(grup_duz(X, fark, k))), agirliga_orani=oran_ya_da_yok(np.linalg.norm(grup_duz(X, fark, k)), np.linalg.norm(grup_duz(X, Y["par"], k)))) for g, k in TANI_GRUP.items()})
        Z = dict(Z, bellek=bos)
        ara(i + 1, Z["par"])
    if int(Z["adam"]["t"]) != int(S["adam"]["t"]) + M.PLAN["KALICI"] * M.A["MINI"] * M.A["GECIS"] or int(Z["adam"]["t_yol"]) != M.PLAN["KALICI"] * M.A["MINI"] * M.A["GECIS"]:
        raise DersHatasi("Aşama I PPO sayaçları beklenenden farklı.")
    return Z["par"], r


def kol_tanisi(M, X, S, t, g, kanca=lambda ad: None):
    """4E B–F aynı hedef ve sırayla yeniden kurulur. Eğitim anları ve ayrılmış anlar aynı ölçülerle, ayrı ayrı izlenir. Ağırlıklar burada kalır, Aşama II'ye geçmez."""
    plan, bos, kayit, egitim, ppo, agir = M.PLAN, bos_bellek(M), {}, {}, {}, {}
    panel = {"egitim": t, **({} if g is None else {"ayrilmis": g})}
    genis = genislet(M, S["par"])

    def yaz_(kol, an, p):
        for ad, q in panel.items():
            f = lambda **k: np.asarray(X.cikar(p, bos, X.maske(kol, **k), q["obs"], q["gecici"], q["m"])["logit"])
            kayit[ad, kol, an] = f(), f(gecmis=0) if kol in ZAMANSAL else None
    for kol in TANI_KOLLAR:
        kanca(f"tani_kol/{kol}")
        yaz_(kol, "y0", genis)
        p, egitim[kol] = aktar(M, X, genis, kol, kol_verisi(t, kol), ara=lambda k, i, q: yaz_(k, f"y{i}", q) if i in plan["YARDIMCI_AN"] else None)
        donuk_denetimi(X, genis, p)
        agir[kol] = p
        kanca(f"tani_aktarim/{kol}")
        _, ppo[kol] = tani_ppo(M, X, S, p, kol, lambda i, q, kol=kol: yaz_(kol, f"p{i}", q) if i in plan["PPO_AN"] else None)
    anlar = [f"y{i}" for i in plan["YARDIMCI_AN"]] + [f"p{i}" for i in plan["PPO_AN"]]
    d = {ad: tani_dizisi(q) for ad, q in panel.items()}
    kol_ = {ad: {k: {a: an_olcusu(kayit[ad, k, a][0], kayit[ad, k, "y0"][0], kayit[ad, k, a][1], d[ad], k) for a in anlar} for k in TANI_KOLLAR} for ad in panel}
    cift = {ad: {f"{x}−{y}": {a: cift_olcusu(kayit[ad, x, a][0], kayit[ad, y, a][0], d[ad], x, y) for a in anlar} for x, y in TANI_CIFT} for ad in panel}
    ayri = {f"{x}−{y}": {ad: dict(fark=float(np.linalg.norm(grup_duz(X, agir[x], k) - grup_duz(X, agir[y], k))), aktarimdaki_degisim=float(np.linalg.norm(grup_duz(X, agir[x], k) - grup_duz(X, genis, k)))) for ad, k in TANI_GRUP.items()} for x, y in TANI_CIFT}
    # 4E'nin silme, maske ve geri alma sınamaları yeniden kurulan kollarda da aynen geçmelidir.
    n = min(256, len(t["obs"]))
    s = silme_sinamalari(M, X, S["par"], S["bellek"], dict(A=S["par"], **agir), t["obs"][:n], t["gecici"][:n], t["m"][:n])
    return dict(anlar=anlar, egitim=egitim, ppo=ppo, kol=kol_, cift=cift, agirlik_ayrimi=ayri, ornek={ad: len(q["aday"]) for ad, q in d.items()}, silme={k: v for k, v in s.items()})


def genelleme_ornekleri(M, X, S, olcek):
    """32. güncellemenin donuk kopyası, 64 yeni dünya, 128 adım. PPO sonucu atılır. Ölçekler eğitim bloklarından gelir. Yeterli an yoksa (None, sayı)."""
    jax, jnp = M.jax, M.jnp
    k0, k1 = jax.random.split(jax.random.PRNGKey(ANAHTAR["genel_dunya"]))
    o, d = M.dogur(k0, M.A["N"])
    Z = dict(S, dunya=d, obs=o, gecici=jnp.zeros_like(S["gecici"]), bol=jax.tree_util.tree_map(jnp.zeros_like, S["bol"]), anahtar=k1, gecmis=dict(S["gecmis"], m=M.iz_bos(M.A["N"])))
    Z2, _, R = M.blok_iz(Z)
    r = {k: np.asarray(R[k]) for k in ("hasar", "olum", "yeme", "icme", "bitti")}
    uygun = int((pencere(r, M.A["UFUK"])["gecerli"] & (np.asarray(R["obs"][:, :, 1344]) <= .5)).sum())
    if uygun < M.PLAN["ORNEK"]:
        return None, None, uygun
    t, oz, ham = kol_hedefleri(M, X, Z, Z2, R, 0, ANAHTAR["genel"], olcek=olcek)
    return t, dict(oz, hedef=hedef_ozeti(M, X, t)), uygun


def gradyan_tanisi(M, X, S, t):
    """Aynı parametre ve aynı minibatch'te oyun hedefi ile ihtiyaçlı hedefin gradyanları. Yalnız ölçüm kopyaları; gerçek 4E aktarımından ayrıdır."""
    jnp, plan, bos = M.jnp, M.PLAN, bos_bellek(M)
    n = len(t["obs"])
    sira = yardimci_sira(M, n)
    p, ad, r, sifir = genislet(M, S["par"]), None, {}, 1e-12
    ad = X.yard_adam(p)
    for i in range(max(plan["GRADYAN_AN"])):
        j = jnp.asarray(sira[i % len(sira)])
        x = {k: {a: v[j] for a, v in dict(obs=t["obs"], gecici=t["gecici"], m=t["m"], hedef=t[k]).items()} for k in ("oyun", "ihtiyac")}
        yeni = {k: X.yardimci(p, ad, bos, x[k], jnp.float32(plan["YLR"]), X.maske("E")) for k in x}
        if i + 1 in plan["GRADYAN_AN"]:
            g = {k: X.hedef_gradyan(p, bos, x[k], X.maske("E")) for k in x}
            r[str(i + 1)] = {}
            for ad_, grup in TANI_GRUP.items():
                a, b, w = grup_duz(X, g["oyun"], grup), grup_duz(X, g["ihtiyac"], grup), np.linalg.norm(grup_duz(X, p, grup))
                na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
                r[str(i + 1)][ad_] = dict(oyun=na, ihtiyac=nb, fark=float(np.linalg.norm(b - a)), farkin_orani=oran_ya_da_yok(np.linalg.norm(b - a), na), kosinus=float(a @ b / (na * nb)) if na > sifir and nb > sifir else None,
                                          guncelleme_bolu_agirlik={k: oran_ya_da_yok(np.linalg.norm(grup_duz(X, yeni[k][0], grup) - grup_duz(X, p, grup)), w) for k in x})
        p, ad = yeni["ihtiyac"][:2]
    return r


def ezber_tanisi(M, X, S, t):
    """128 anlık sabit küçük küme, 128 yardımcı güncelleme: ezberleme kapasitesi. İkinci kopyada aynı bütçeyle ihtiyaç bileşeni adaylar arasında döndürülür. İkisi de mimari seçmez."""
    plan, n = M.PLAN, len(t["obs"])
    j = np.sort(np.random.default_rng(ANAHTAR["ezber"]).permutation(n)[:min(plan["EZBER_ORNEK"], n)])
    k = {a: v[M.jnp.asarray(j)] if a != "akis" else np.asarray(v)[j] for a, v in t.items()}
    d, bos, genis, r = tani_dizisi(k), bos_bellek(M), genislet(M, S["par"]), {}
    anlar = sorted({0, 1, 8, 32, 64, plan["EZBER_ADIM"]} & set(range(plan["EZBER_ADIM"] + 1)))
    sira = np.tile(np.arange(len(j)), (plan["EZBER_ADIM"], 1))
    L = lambda p: np.asarray(X.cikar(p, bos, X.maske("E"), k["obs"], k["gecici"], k["m"])["logit"])
    for ad, kol in (("ihtiyac", "E"), ("dondurulmus", "F")):
        L0, iz = L(genis), {}
        iz["0"] = an_olcusu(L0, L0, None, d, kol)
        _, q = aktar(M, X, genis, kol, kol_verisi(k, kol), sira=sira, ara=lambda k_, i, p: iz.__setitem__(str(i), an_olcusu(L(p), L0, None, d, k_)) if i in anlar else None)
        son = iz[str(plan["EZBER_ADIM"])]
        r[ad] = dict(ornek=len(j), adim=q["guncelleme"], iz={a: {b: v[b] for b in ("kendi_hedefine_kl", "ihtiyac_hedefine_kl", "olasilik_kaymasi", "hedefteki_kayma", "isaret_uyumu")} for a, v in iz.items()}, kalan_kl_orani=oran_ya_da_yok(son["kendi_hedefine_kl"], iz["0"]["kendi_hedefine_kl"]))
    return dict(r, etiket="ezberleme kapasitesi; genelleme ölçüsü değildir")


def basamak_yaz(T):
    """Önceden kayıtlı basamak kuralları. Her basamağın sayısı yanında verilir; ilk sağlanmayan basamak kanıtın azaldığı yerdir."""
    K, G, h = T["kollar"], T["gradyan"], T["hedef"]
    son = K["anlar"][len([a for a in K["anlar"] if a[0] == "y"]) - 1]
    alt = lambda q: None if q is None else dict(ortalama=q["ortalama"], ar95=q["ar95"], var=bool(q["ar95"][0] > 0))
    al = lambda panel, an: alt(K["cift"][panel]["E−D"][an]["yonlu_kayma"]) if panel in K["cift"] else None
    g = {a: G[a]["yol"]["fark"] + G[a]["ortak_orta"]["fark"] + G[a]["ortak_eylem"]["fark"] for a in G if int(a) >= 2}
    w = K["agirlik_ayrimi"]["E−D"]
    r = dict(hedef_degisiyor=dict(var=bool(h["uzaklik"]["ihtiyac−oyun"] > 0), olcu=h["uzaklik"]["ihtiyac−oyun"]), gradyan_olusuyor=dict(var=bool(g and max(g.values()) > 0), olcu=max(g.values()) if g else None),
             agirlik_degisiyor=dict(var=bool(w["yol"]["fark"] + w["ortak_orta"]["fark"] + w["ortak_eylem"]["fark"] > 0), olcu=w["ortak_orta"]["fark"], aktarimdaki_degisim=w["ortak_orta"]["aktarimdaki_degisim"]),
             davranis_degisiyor=al("egitim", son), genelleniyor=al("ayrilmis", son), korunuyor=al("ayrilmis", K["anlar"][-1]))
    for k in ("genelleniyor", "korunuyor"):
        r[k] = r[k] or dict(var=None, ortalama=None, ar95=None)
    ilk = next((k for k, v in r.items() if v["var"] is not True), None)
    return dict(basamak=r, kanitin_azaldigi=ilk, olculemedi=ilk is not None and r[ilk]["var"] is None, son_yardimci=son, son_ppo=K["anlar"][-1])


BASAMAK_ADI = dict(hedef_degisiyor="hedef değişiyor", gradyan_olusuyor="gradyan oluşuyor", agirlik_degisiyor="ağırlık değişiyor", davranis_degisiyor="davranış değişiyor", genelleniyor="yeni dünyaya genelleniyor", korunuyor="16 olağan PPO'dan sonra korunuyor")


# ═════════════ 12 · Ölçüm ve istatistik ═════════════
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


def dunya_ozetleri(M, no, partiler, tur="panel"):
    """Başlangıç dünyalarının kimlikleri: çakışma ve kol eşliği denetimi için."""
    jax = M.jax
    if not hasattr(M, "_harita"):
        M._harita = {n: jax.jit(lambda k, n=n: M.dogur(k, n)[1].map) for n in {M.A["N"], M.A["OLC_N"]}}
    kok, s = jax.random.PRNGKey(no), []
    for q in range(partiler):
        k = jax.random.split(jax.random.fold_in(kok, q) if tur == "panel" else kok)[0]
        s += [hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(M._harita[M.A["OLC_N"] if tur != "egitim" else M.A["N"]](k))]
    return s


_BOOT = {}


def _cekilis(r, n, boot):
    if (r, n, boot) not in _BOOT:
        _BOOT.clear()
        _BOOT[r, n, boot] = [np.random.default_rng([ANAHTAR["bootstrap"], r, q]).integers(n, size=(boot, n), dtype=np.int32) for q in range(r)]
    return _BOOT[r, n, boot]


def aralik(f, boot, olcek=1):
    """Eşli dünya farkı. f: tek panel (n) veya tekrar × dünya (r, n). Tekrarlar eşit ağırlıktadır; her tekrarın dünyaları kendi içinde yeniden örneklenir.
    olcek verilirse değerler o ölçekte tam sayıyla toplanır ve YUVARLANMAZ: sıfıra eşit bir sınır kayan nokta gürültüsüyle pozitif görünmez. Ondalıklı ölçülerde olcek=None kullanılır; tam sayıya zorlanmaz."""
    f = np.atleast_2d(np.asarray(f, float)) * (olcek or 1)
    if not f.size or not np.isfinite(f).all():
        raise BozukKayit("Eşli fark boş veya sonlu değil. Hüküm verilmedi.")
    r, n = f.shape
    t = f if olcek is None else np.rint(f).astype(np.int64)
    if np.abs(f - t).max() > 1e-3:
        raise BozukKayit("Ölçüm beklenen hassasiyette değil.")
    o = sum(np.concatenate([t[q][j[i:i + 2000]].sum(1) for i in range(0, boot, 2000)]) for q, j in enumerate(_cekilis(r, n, boot)))
    payda, sayi = r * n * (olcek or 1), float if olcek is None else int
    q = lambda a: [float(v) / payda for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])]
    return dict(n=r * n, ortalama=sayi(t.sum()) / payda, tekrar=[sayi(x.sum()) / (n * (olcek or 1)) for x in t], ar95=q(.05), ar9875=q(.05 / 4))


_CIFT = {}


def iki_asama_cekilis(r, n, boot):
    """Önce r akış geri koyarak, sonra seçilen her konum için ayrı n dünya geri koyarak. Aynı akış iki kez seçilse de iç çekilişler ayrıdır. Bütün ölçüler aynı çekilişleri kullanır."""
    if (r, n, boot) not in _CIFT:
        _CIFT.clear()
        g = np.random.default_rng([ANAHTAR["bootstrap"], 2, r, n])
        _CIFT[r, n, boot] = (g.integers(r, size=(boot, r), dtype=np.int32), g.integers(n, size=(boot, r, n), dtype=np.int32))
    return _CIFT[r, n, boot]


def cekilis_toplami(t, boot):
    """t[akış, dünya] → her çekilişte konum başına toplam [boot, akış]."""
    a, d = iki_asama_cekilis(*t.shape, boot)
    return np.concatenate([t[a[i:i + 1000, :, None], d[i:i + 1000]].sum(2) for i in range(0, boot, 1000)])


def fark_ozeti(f, boot, olcek=1):
    """Eşli dünya farkı f[akış, dünya]. ar95 / ar99: iki aşamalı bootstrap. sabit95: akışlar sabitken yalnız dünya belirsizliği. t95: akış ortalamalarından t. Değerler tam sayıyla toplanır, yuvarlanmaz."""
    f = np.atleast_2d(np.asarray(f, float)) * (olcek or 1)
    if not f.size or not np.isfinite(f).all():
        raise BozukKayit("Eşli fark boş veya sonlu değil. Hüküm verilmedi.")
    r, n = f.shape
    t = f if olcek is None else np.rint(f).astype(np.int64)
    if np.abs(f - t).max() > 1e-3:
        raise BozukKayit("Ölçüm beklenen hassasiyette değil.")
    payda = r * n * (olcek or 1)
    q = lambda o, a: [float(v) / payda for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])]
    top, tek = cekilis_toplami(t, boot).sum(1), t.sum(1) / (n * (olcek or 1))
    ort, s = float(t.sum()) / payda, float(np.std(tek, ddof=1)) / np.sqrt(r) if r > 1 else None
    return dict(n=r * n, ortalama=ort, akis=[float(v) for v in tek], birini_cikaran=[float((tek.sum() - v) / (r - 1)) for v in tek] if r > 1 else [], ar95=q(top, .05), ar99=q(top, .01), sabit95=aralik(f / (olcek or 1), boot, olcek)["ar95"],
                t95=[ort - T3 * s, ort + T3 * s] if r == 4 else None)


def oran_ozeti(X, Y, pay, payda, boot):
    """Oranların (pay / payda) farkı. Pay ve payda aynı dünyada birlikte yeniden örneklenir; akışlar eşit ağırlıktadır. Payda oluşmayan çekiliş varsa aralık, hiç oluşmazsa ölçü yoktur; sıfır payda sıfır başarı değildir."""
    top = lambda h, k: np.sum([np.asarray(h[q], np.float64) for q in ((k,) if isinstance(k, str) else k)], 0)
    P = [[np.stack([top(h, k) for h in q]) for k in (pay, payda)] for q in (X, Y)]
    ham = [dict(pay=float(p.sum()), payda=float(b.sum())) for p, b in P]
    if any((b.sum(1) == 0).any() for _, b in P):
        return dict(ortalama=None, akis=None, ar95=None, ar99=None, ham=ham)
    with np.errstate(divide="ignore", invalid="ignore"):
        x, y = [cekilis_toplami(p, boot) / cekilis_toplami(b, boot) for p, b in P]
    o, tek = (x - y).mean(1), P[0][0].sum(1) / P[0][1].sum(1) - P[1][0].sum(1) / P[1][1].sum(1)
    tam = bool(np.isfinite(o).all())
    q = lambda a: [float(v) for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])] if tam else None
    return dict(ortalama=float(tek.mean()), akis=[float(v) for v in tek], ar95=q(.05), ar99=q(.01), ham=ham)


IKINCIL = ("basarim", "yeme", "icme", "hasar", "demir", "arac", "zombi", "iskelet", "uyku_en_uzun", "uyanma_dinc", "uyanma_bolunme")
SU_KRIZ = {s: tuple(f"kriz_su_{g}_{s}" for g in SU_GRUP) for s in KRIZ_SONUC}
KRIZ_DEGER = ("basari", "olum", "doldu")                 # sansür paydaya girmez, ayrı verilir
GORULMUS = SU_GRUP[1:4]
ORANLAR = dict(olum_orani=("olum", "uzunluk"), hasar_orani=("hasar", "uzunluk"), uyku_payi=("uyku", "uzunluk"), hareketsiz_payi=("hareketsiz", "uyanik"), dusuk_can=("dusuk_can", "uzunluk"), dusuk_besin=("dusuk_besin", "uzunluk"), dusuk_su=("dusuk_su", "uzunluk"),
               dusuk_enerji=("dusuk_enerji", "uzunluk"), krizde_gecen=("dusuk_herhangi", "uzunluk"), su_krizi_toparlanma=(SU_KRIZ["basari"], sum((SU_KRIZ[s] for s in KRIZ_DEGER), ())),
               su_krizi_gorulmus_toparlanma=(tuple(f"kriz_su_{g}_basari" for g in GORULMUS), tuple(f"kriz_su_{g}_{s}" for g in GORULMUS for s in KRIZ_DEGER)))


def panel_farki(X, Y, boot, tam=True):
    """X, Y: akış listesi; dünyalar aynı sırada eşlidir. Birincil ölçü yaşam adımıdır (uzunluk)."""
    f = lambda k: fark_ozeti([np.array(x[k], float) - np.array(y[k], float) for x, y in zip(X, Y)], boot, 1000 if k == "odul" else 1)
    return {k: f(k) for k in ("uzunluk", "odul") + (IKINCIL if tam else ())}


def kriz_ozeti(h):
    """32 adımlık kriz penceresi: bütün krizler ve dünyanın ilk krizi ayrı; içme toparlanmadan ayrı; paylar paydalarıyla."""
    v = {k: np.asarray(h[k]) for k in EK_SAYILAR if k.startswith("kriz_")}

    def oz(say):
        t, d = {s: int(q.sum()) for s, q in say.items()}, sum(say.values())
        k = sum(t[s] for s in KRIZ_DEGER)
        return dict(t, kriz=int(d.sum()), degerlendirilen=k, toparlanma_orani=oran(t["basari"], k), krizsiz_dunya=int((d == 0).sum()), birden_cok_krizli_dunya=int((d > 1).sum()))
    al = lambda on, g: {s: v[f"kriz_{on}_{g}_{s}"] for s in KRIZ_SONUC}
    hep = lambda on: {s: sum(v[f"kriz_{on}_{g}_{s}"] for g in SU_GRUP) for s in KRIZ_SONUC}
    icme = {g: int(v[f"kriz_icme_{g}"].sum()) for g in SU_GRUP}
    r = dict(su=dict(oz(hep("su")), icilen_kriz=sum(icme.values())), su_ilk=oz(hep("ilk")), su_grup={g: dict(oz(al("su", g)), icilen_kriz=icme[g]) for g in SU_GRUP}, su_ilk_grup={g: oz(al("ilk", g)) for g in SU_GRUP})
    r.update({ad: oz({s: v[f"kriz_{ad}_{s}"] for s in KRIZ_SONUC}) for _, ad in KRIZ_DIGER})
    u, t = int(np.sum(h["uzunluk"])), lambda k: int(np.sum(h[k]))
    r["adim"] = dict(toplam=u, su_grup={g: t(f"su_adim_{g}") for g in SU_GRUP}, su_dusuk_grup={g: t(f"su_dusuk_{g}") for g in SU_GRUP}, dusuk={ad: t(f"dusuk_{ad}") for ad in KAYNAK_ADI}, herhangi=t("dusuk_herhangi"), coklu=t("dusuk_coklu"), su_besin=t("dusuk_su_besin"), su_enerji=t("dusuk_su_enerji"),
                     hareketsiz=t("hareketsiz"), bekle=t("bekle"), uyanik=t("uyanik"), uyku_en_uzun_ort=round(float(np.mean(h["uyku_en_uzun"])), 3), uyku_en_uzun=int(np.max(h["uyku_en_uzun"])))
    return r


def beceri_farki(X, Y, boot):
    a, b = [[basarim_matrisi(h) for h in q] for q in (X, Y)]
    return [dict(beceri=ad, n=sum(len(q) for q in a), x_sayi=int(sum(q[:, i].sum() for q in a)), y_sayi=int(sum(q[:, i].sum() for q in b)), fark=fark_ozeti([p[:, i] - q[:, i] for p, q in zip(a, b)], boot)) for i, ad in enumerate(BASARIMLAR)]


def beceri_sayimi(x, y):
    a, b = basarim_matrisi(x), basarim_matrisi(y)
    return [dict(beceri=ad, n=len(a), x_sayi=int(a[:, i].sum()), y_sayi=int(b[:, i].sum())) for i, ad in enumerate(BASARIMLAR)]


def dusen_beceriler(L):
    """Kontrolde ≥ %80 olan ve ≥ 5 yüzde puan düşen beceriler. Eşikler tam sayıyla sınanır, yuvarlama yoktur."""
    return [b["beceri"] for b in L if 5 * b["y_sayi"] >= 4 * b["n"] and 20 * (b["y_sayi"] - b["x_sayi"]) >= b["n"]]


def uyku_ozeti(h):
    """Uyku ve uyanma: fırsat, giriş, ölüm, sağ uyanma ve kesilme ayrı ayrı; paylar ve paydalarıyla."""
    v = {k: np.array(h[k]) for k in ("uyku_firsati", "uykuya_giris", "uyanma_dinc", "uyanma_bolunme", "uykuda_olum", "uykuda_kesilen")}
    sag = v["uyanma_dinc"] + v["uyanma_bolunme"]
    if not np.array_equal(v["uykuya_giris"], sag + v["uykuda_olum"] + v["uykuda_kesilen"]):
        raise BozukKayit("Uyku sayaçları tutarsız: her uyku sağ uyanma, ölüm veya kesilmeyle bitmeli.")
    g, resmi = v["uykuya_giris"] > 0, basarim_matrisi(h)[:, BASARIMLAR.index("uyanma")] > 0
    if (resmi & ~g).any():
        raise BozukKayit("Uykuya girmeden resmî uyanma başarımı görünüyor.")
    say = lambda m: int(m.sum())
    return dict(dunya=len(g), firsat_olan=say(v["uyku_firsati"] > 0), giren=say(g), hic_girmeyen=say(~g), resmi=say(resmi), resmi_oran=oran(say(resmi), len(g)), resmi_giren_orani=oran(say(resmi), say(g)),
                sag_uyanan=say(sag > 0), sag_giren_orani=oran(say(sag > 0), say(g)), dinc_uyanan=say(v["uyanma_dinc"] > 0),
                giren_uyanmadan_uykuda_olen=say(g & (sag == 0) & (v["uykuda_olum"] > 0)), giren_uyanmadan_kesilen=say(g & (sag == 0) & (v["uykuda_kesilen"] > 0)),
                resmi_ama_sag_uyanmamis=say(resmi & (sag == 0)), toplam={k: int(x.sum()) for k, x in v.items()})


# ═════════════ 13 · Hangi bilgi gerçekten kullanılıyor? ═════════════
SONDA_YON, SONDA_KARISIK = ("üst", "alt", "sol", "sağ"), 20


def es_sec(uyku, bas):
    """Aynı zaman noktasında, aynı uyku durumunda ve bölümünün ilk adımında olmayan en yakın sıradaki başka dünya. Yoksa −1; o satır karıştırma ölçüsüne girmez."""
    T, N = uyku.shape
    r = np.full((T, N), -1)
    for s in range(1, N):
        j = (np.arange(N) + s) % N
        uy = (r < 0) & (uyku == uyku[:, j]) & ~bas[:, j]
        r = np.where(uy, j[None], r)
    return r


def dizi_ozeti(M, X, p, B, kol, R):
    """Bir ağın, kayıtlı bir gözlem dizisini kendi durumuyla sıfırdan yürütmesi."""
    c = M.dizi_calistir(p, B, X.maske(kol, yeni=1), R["obs"], R["gecici"], R["bas"])
    return {k: c[k] for k in ("logit", "lp", "x", "m_once", "tahmin") if k in c}


def karar_testi(M, X, p, B, kol, R, c):
    """Aynı gözlemde gerçek, sıfır ve aynı andaki başka dünyanın önceki durumu. Eylemin aynı kalması 'etki yok' demek değildir."""
    jnp, (T, N) = M.jnp, np.asarray(R["bas"]).shape
    uyku, bas = np.asarray(R["obs"][:, :, 1344]) > .5, np.asarray(R["bas"])
    es = es_sec(uyku, bas)
    m = np.asarray(c["m_once"]).reshape(T, N, -1)
    duz = lambda x: x.reshape((T * N,) + x.shape[2:])
    baska = duz(m[np.arange(T)[:, None], np.maximum(es, 0)])
    f = lambda q: np.asarray(M.tek_karar(p, B, X.maske(kol, yeni=1), duz(R["obs"]), duz(R["gecici"]), jnp.asarray(q))["logit"])
    l0, l1, l2 = f(duz(m)), f(np.zeros_like(duz(m))), f(baska)
    olc, tam = ~uyku.ravel() & ~bas.ravel(), (es.ravel() >= 0)
    return dict(satir=T * N, uyanik_ve_gecmisli=int(olc.sum()), eslesmeyen=int((olc & ~tam).sum()), dizi_ile_tek_adim_farki=float(np.abs(log_yumusak(l0.astype(float)) - np.asarray(c["lp"], float)).max()),
                sifir=karar_farki(l0, l1, olc), baska=karar_farki(l0, l2, olc & tam), durum_rms=float(np.sqrt(np.square(m).mean())))


def su_etiketi(su, bas):
    """su[T, N, 7, 9]: görünen su. Dönüş: görünüyor mu; bu bölümde son görülmesinden bu yana adım (−1: hiç); son görülen karede en yakın suyun yönü (0 üst, 1 alt, 2 sol, 3 sağ, −1 belirsiz).
    En yakın: Manhattan; eşitlikte önce satır sonra sütun. Baskın eksen eşitse düşey. Eski görüş yönüdür, bugünkü rota değildir."""
    T, N = bas.shape
    dr, dc = np.meshgrid(np.arange(7) - 3, np.arange(9) - 4, indexing="ij")
    uz = (np.abs(dr) + np.abs(dc)).ravel() * 1000 + np.arange(63)               # satır, sonra sütun sırası
    yon_ = np.where((dr == 0) & (dc == 0), -1, np.where(np.abs(dr) >= np.abs(dc), np.where(dr < 0, 0, 1), np.where(dc < 0, 2, 3))).ravel()
    duz = su.reshape(T, N, 63)
    gor = duz.any(-1)
    simdi = yon_[np.where(duz, uz, 10 ** 9).argmin(-1)]
    yas, yon = np.full((T, N), -1), np.full((T, N), -1)
    y, d = np.full(N, -1), np.full(N, -1)
    for t in range(T):
        y, d = np.where(bas[t], -1, y), np.where(bas[t], -1, d)
        y = np.where(gor[t], 0, np.where(y >= 0, y + 1, -1))
        d = np.where(gor[t], simdi[t], d)
        yas[t], yon[t] = y, d
    return gor, yas, yon


def ridge(X1, y1, X2, sinif, l2):
    """Dengeli ağırlıklı doğrusal sınıflandırıcı; kapalı çözüm. Ölçekleme yalnız eğitim satırlarından; sabit terim cezalandırılmaz."""
    o, s = X1.mean(0), X1.std(0)
    s = np.where(s > 1e-8, s, 1.)
    Z = lambda X: np.concatenate([(X - o) / s, np.ones((len(X), 1))], 1)
    say = np.array([(y1 == c).sum() for c in sinif])
    w = (len(y1) / (len(sinif) * say))[np.searchsorted(sinif, y1)]
    A_, Y = Z(X1), np.where(y1[:, None] == sinif[None], 1., -1.)
    ceza = np.full(A_.shape[1], l2); ceza[-1] = 0.
    K = np.linalg.lstsq((A_ * w[:, None]).T @ A_ + np.diag(ceza), (A_ * w[:, None]).T @ Y, rcond=None)[0]
    return np.asarray(sinif)[(Z(X2) @ K).argmax(1)]


def sonda_olc(ozellik, y, egitim, anahtar, l2):
    """Dengeli doğruluk, sınıf sayıları ve karıştırılmış etiket kontrolü. Eksik sınıf açıkça yazılır; tek sınıf kalırsa ölçülemez."""
    sinif = np.unique(y)
    e1, e2 = np.unique(y[egitim]), np.unique(y[~egitim])
    say = {str(int(c)): dict(egitim=int((y[egitim] == c).sum()), sinama=int((y[~egitim] == c).sum())) for c in sinif}
    r = dict(sinif=say, eksik_sinif=sorted(set(map(int, sinif)) - (set(map(int, e1)) & set(map(int, e2)))))
    if len(e1) < 2 or len(e2) < 2:
        return dict(r, olculemedi=True)
    kar = [np.random.default_rng([anahtar, 5, i]).permutation(int(egitim.sum())) for i in range(SONDA_KARISIK)]
    r["sans"] = 1 / len(e1)
    for ad, X in ozellik.items():
        def dogru(y1, X=X.astype(np.float64)):
            t = ridge(X[egitim], y1, X[~egitim], e1, l2)
            return float(np.mean([(t[y[~egitim] == c] == c).mean() for c in e2]))
        x = [dogru(y[egitim][q]) for q in kar]                       # tek karıştırma güçlü bir özellikte şansla uçlara gidebilir; ortalama ve en büyüğü verilir
        r[ad] = dict(dengeli_dogruluk=dogru(y[egitim]), karisik_etiket=float(np.mean(x)), karisik_en_buyuk=float(np.max(x)))
    return r


def sonda(M, R, c, plan, anahtar):
    """İç durum eski su bilgisini taşıyor mu? Dünyalar ikiye bölünür; hiçbir örnek veya sınıflandırıcı saklanmaz."""
    bas = np.asarray(R["bas"])
    T, N = bas.shape
    su = np.asarray(R["obs"][:, :, :1323].reshape(T, N, 7, 9, 21)[..., M.su_blok]) > 0
    gor, yas, yon = su_etiketi(su, bas)
    eg_d = np.zeros(N, bool)
    eg_d[np.random.default_rng(anahtar).permutation(N)[:N // 2]] = True
    eg = np.broadcast_to(eg_d, (T, N))
    x, m = np.asarray(c["x"]), np.asarray(c["m_once"])
    xk = np.concatenate([x, np.asarray(R["gecici"]).reshape(T * N, -1)], 1)
    oz = {"x+kısa": xk, "m": m, "x+kısa+m": np.concatenate([xk, m], 1)}
    w = plan["SONDA_PENCERE"]
    a = (~gor & ~bas).ravel()
    yakin = ((yas > 0) & (yas <= w)).ravel()
    b = a & yakin & (yon.ravel() >= 0)
    f = lambda s, y: sonda_olc({k: v[s] for k, v in oz.items()}, y[s], eg.ravel()[s], anahtar, plan["SONDA_L2"]) if s.any() else dict(olculemedi=True, sinif={}, eksik_sinif=[])
    return dict(goruldu_mu=f(a, yakin.astype(int)), son_yon=f(b, yon.ravel()), belirsiz_yon=int((a & yakin & (yon.ravel() < 0)).sum()), ornek=int(a.sum()), yon_adlari=list(SONDA_YON))


def beden_olc(M, tahmin, R, taban):
    """8 ve 32 adım tahmininin hatası. Karşılaştırma: 'durum değişmez' ve eğitimden sabitlenmiş ölüm sıklığı."""
    y = {k: np.asarray(v) for k, v in M.gelecek(R["q"], R["q2"], R["bitti"], R["olum"]).items()}
    t, r = np.asarray(tahmin, np.float64), {}
    for i, h in enumerate(TAHMIN_UFUK):
        s, g, d, o = y[f"s{h}"].ravel(), y[f"g{h}"].ravel(), y[f"d{h}"].reshape(-1, 4).astype(np.float64), y[f"o{h}"].ravel().astype(np.float64)
        q, ol = np.tanh(t[:, 5 * i:5 * i + 4]), 1 / (1 + np.exp(-t[:, 5 * i + 4]))
        r[str(h)] = dict(durum_payda=int(s.sum()), olum_payda=int(g.sum()), olum=int(o[g].sum()), bilinmeyen=int((~g).sum()), olum_sikligi_egitim=taban[str(h)],
                         kare_hata=None if not s.any() else dict({k: float(np.square(q - d)[s][:, j].mean()) for j, k in enumerate(KAYNAK_ADI)}, hepsi=float(np.square(q - d)[s].mean())),
                         degismez_hatasi=None if not s.any() else dict({k: float(np.square(d)[s][:, j].mean()) for j, k in enumerate(KAYNAK_ADI)}, hepsi=float(np.square(d)[s].mean())),
                         brier=float(np.square(ol - o)[g].mean()) if g.any() else None, sabit_brier=float(np.square(taban[str(h)] - o)[g].mean()) if g.any() and taban[str(h)] is not None else None)
    return r


KAPI_GRUP = dict(z=("yz_w", "yz_b"), r=("yr_w", "yr_b"), c=("yc_w", "yc_b"), o=("yo_w", "yo_b"), V=("yv_w",), P=YARD_PAR, kapilar=("yz_w", "yz_b", "yr_w", "yr_b", "yc_w", "yc_b", "yo_w", "yo_b"))


def kayip_gradyanlari(M, X, p, B, V, kol):
    """Aynı salt okunur minibatch'te PPO ve tahmin kaybının gradyanları. Paylaşılan parça kapılardır; sıfır norm ve tanımsız kosinüs açıkça yazılır."""
    n = M.A["N"] // M.A["MINI"]
    x = {k: V[k][:, :n] for k in ("obs", "gecici", "a", "lp", "bitti", "av", "getiri", "y", "gecerli", *(f"{a}{h}" for h in TAHMIN_UFUK for a in "dsog"))}
    g1, g2 = M.ayri_gradyan(p, B, x, V["m0"][:n], X.maske(kol, yeni=1))
    al = lambda g, k: np.concatenate([np.asarray(g[q], np.float64).ravel() for q in k])
    r = {}
    for ad, k in dict(KAPI_GRUP, ana_ag=tuple(q for q in p if q not in KAPI_PAR)).items():
        a, b = al(g1, k), al(g2, k)
        na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
        r[ad] = dict(davranis=na, tahmin=nb, kosinus=float(a @ b / (na * nb)) if na > 1e-12 and nb > 1e-12 else None)
    return r


def ic_kullanim(M, X, r, par, bellek, taban, prova=False):
    """48. güncelleme sonunda bir akışın karar testi, sondası, beden tahmini ve kayıp gradyanları. Diziler yalnız RAM'dedir."""
    jax, plan = M.jax, M.PLAN
    no = {ad: ANAHTAR["prova"] + 20 + i if prova else ANAHTAR[f"{ad}_{r}"] for i, ad in enumerate(("ortak", "oz", "sonda"))}
    K = lambda ad: jax.random.PRNGKey(no[ad])
    R = M.topla_dizi(par["A"], bellek["A"], X.maske("A", yeni=1), K("ortak"), plan["ORTAK_ADIM"])          # donuk A'nın ortak dizisi
    o = dict(karar={}, sonda={}, beden_ortak={}, beden_kendi={}, akis=dict(bitti=int(np.asarray(R["bitti"]).sum()), olum=int(np.asarray(R["olum"]).sum()), uyku=float((np.asarray(R["obs"][:, :, 1344]) > .5).mean())))
    duz = lambda x: x.reshape((-1,) + x.shape[2:])
    dizi = {k: R[k][:plan["DIZI_ADIM"], :plan["DIZI_DUNYA"]] for k in ("obs", "gecici", "bas")}
    for kol in KAPILI:
        c = dizi_ozeti(M, X, par[kol], bellek[kol], kol, R)
        o["karar"][kol] = karar_testi(M, X, par[kol], bellek[kol], kol, R, c)
        if kol in ZAMANSAL:
            o["sonda"][kol] = sonda(M, R, c, plan, no["sonda"])
        if kol in TAHMINLI:
            o["beden_ortak"][kol] = beden_olc(M, c["tahmin"], R, taban[kol])
    for kol in TAHMINLI:
        Q = M.topla_dizi(par[kol], bellek[kol], X.maske(kol, yeni=1), K("oz"), plan["OZ_ADIM"])            # kendi oyunu; C ve E aynı dünyalarla başlar
        o["beden_kendi"][kol] = beden_olc(M, duz(Q["tahmin"]), Q, taban[kol])
        if kol == "E":
            o["karar_kendi"] = karar_testi(M, X, par[kol], bellek[kol], kol, Q, dizi_ozeti(M, X, par[kol], bellek[kol], kol, Q))
    if any(o["karar"][k][q] is not None and o["karar"][k][q]["logit_en_buyuk"] != 0 for k in KAPILI if k not in ZAMANSAL for q in ("sifir", "baska")):
        raise DersHatasi("Geçmişi kapalı kol önceki durumdan etkilendi. Mekanizma hatası; deney durduruldu.")
    if any(v["dizi_ile_tek_adim_farki"] > LP_TOL for v in (*o["karar"].values(), o["karar_kendi"])):
        raise DersHatasi("Dizi ile tek adım ileri geçişi farklı karar verdi.")
    return o, dizi


# ═════════════ 14 · Aşama II: dört akış, beş eşli kol ═════════════
def akis_baslat(M, K, r, kol):
    """3. ders sonunun ağırlık, ana Adam ve 64 yuva kopyası; yeni dünyalar ve yeni akış. Yalnız bölüm durumu, bölüm sayaçları, kısa bağlam ve m sıfırdır."""
    jax, jnp, n = M.jax, M.jnp, M.A["N"]
    k0, k1 = jax.random.split(jax.random.PRNGKey(ANAHTAR[f"egitim_{r}"]))
    o, d = M.dogur(k0, n)
    par, ad = (K["par"], K["adam"]) if kol not in KAPILI else kapi_ekle(M, K["par"], K["adam"], r)
    return dict(par=par, adam=ad, bellek=K["bellek"], dunya=d, obs=o, gecici=jnp.zeros((n, 21), jnp.float32), bol=dict(uzunluk=jnp.zeros(n, jnp.int32), odul=jnp.zeros(n, jnp.float32)), anahtar=k1, m=jnp.zeros((n, DURUM), jnp.float32))


def ortak_baslangic_ozeti(S):
    """Kollar arasında aynı olması gereken her şey: eski ağırlıklar, eski Adam, yuvalar, dünya, akış anahtarı, bağlam ve m."""
    eski = lambda x: {k: v for k, v in x.items() if k not in KAPI_PAR}
    return agac_ozeti(dict(S, par=eski(S["par"]), adam=dict(m=eski(S["adam"]["m"]), v=eski(S["adam"]["v"]), t=S["adam"]["t"])))


def akis_sablonu(M, kol):
    if not hasattr(M, "_sekil"):
        M._sekil = M.sablon()
    s, z = dict(M._sekil), lambda *b: np.zeros(b, np.int32)
    if kol in KAPILI:
        y = kapi_baslangici(M, 1)
        s.update(par=dict(s["par"], **y), adam=dict(m=dict(s["adam"]["m"], **y), v=dict(s["adam"]["v"], **y), t=s["adam"]["t"], t_yol=z(), t_yard=z()))
    return dict(s, m=np.zeros((M.A["N"], DURUM), np.float32))


def akis_yukle(M, ham, kol, bilgi):
    """Tam devam kaydı: ağırlık, Adam, sayaçlar, dünya, RNG, m, kısa bağlam ve 64 yuva. Alan, şekil, tür ve iş konumu uyuşmazsa sürdürülmez."""
    duz, m, _ = arsiv_ac(ham)
    if any(m.get(k) != v for k, v in bilgi.items()):
        raise BozukKayit("Devam kaydı başka bir işe ait.")
    s = akis_sablonu(M, kol)
    b = duzle(s)
    if set(b) != set(duz) or any(tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype for k, v in b.items()):
        raise BozukKayit("Devam kaydının alanları bu kolunkiyle uyuşmuyor. Sıfırlama yapılmadı.")
    S = topla(s, duz, M.jnp.asarray)
    adam_denetle(M, S, kol, m["guncelleme"], m["adam_bas"])
    return S, m


def adam_denetle(M, S, kol, n, bas):
    adim = M.A["MINI"] * M.A["GECIS"]
    ad, yard = S["adam"], min(n, M.PLAN["PPO_1"])
    if int(ad["t"]) != bas + n * adim or (kol in KAPILI and (int(ad["t_yol"]) != n * adim or int(ad["t_yard"]) != yard * adim)):
        raise BozukKayit(f"{kol} kolunun Adam sayaçları {n}. güncellemeyle uyuşmuyor. Sonuç üretilmedi.")


def egitim_ayari(M, kol, i):
    """i: 0'dan başlayan güncelleme. Tahmin kaybı yalnız C ve E'de ve yalnız ilk dönemde; ikinci dönemde tahmin başlığı donuktur."""
    ilk = i < M.PLAN["PPO_1"]
    return dict(gec=M.jnp.float32(kol in ZAMANSAL), kat=M.jnp.float32(M.PLAN["KATSAYI"] if ilk and kol in TAHMINLI else 0.), yard=M.jnp.float32(ilk))


SERI = ("gradyan", "gr_eski", "gr_yol", "gr_yard", "olcek", "olcek_eski", "kl_son", "kirpilan", "entropi", "guncelleme_normu", "kirpma_sayisi", "tahmin", *(f"{a}{h}" for h in TAHMIN_UFUK for a in ("kare", "bce", "bos_terim")))


def akis_egit(M, S, kol, bas, son, say=None, seri=None, kaydet=None, kanca=lambda ad: None):
    """[bas, son) güncellemeleri. Her blokta ilk oran, dizi ve taşınan durum denetlenir. Dönüş: durum, sayaçlar, seri, son bloğun verisi (RAM)."""
    jax, say, seri, V = M.jax, dict(say or {}), list(seri or []), None
    for i in range(bas, son):
        S2, o, V = M.blok_dizi(S, egitim_ayari(M, kol, i))
        o = jax.device_get(o)
        if not bool(o["sonlu"]):
            raise DersHatasi(f"{kol} kolunda sonlu olmayan parametre veya durum oluştu.")
        dk = {k: float(v) for k, v in o["denk"].items()}
        if not (np.isfinite(list(dk.values())).all() and dk["oran"] <= ORAN_TOL and dk["durum"] <= DURUM_TOL):
            raise DersHatasi(f"{kol} · {i + 1}. güncelleme: dizi eğitimi oyundaki kararı yeniden üretemedi {dk}. Sonuç geçersiz.")
        ekle(say, o)
        seri.append({**{k: float(f"{float(o['ogr'][k]):.6g}") for k in SERI if k in o["ogr"]}, **{k: float(f"{float(v):.6g}") for k, v in o["yol"].items()}, **{"ilk_" + k: v for k, v in dk.items()},
                     "dolu_yuva": int(o["durum"]["dolu_tehlike"]) + int(o["durum"]["dolu_kazanc"]), "yazma": int(o["say"]["yazma"]), "silme": int(o["say"]["silme"]), "tazeleme": int(o["say"]["tazeleme"]), "okuma": int(o["say"]["bellek_okuma"])})
        S = S2
        if kaydet and (i + 1 < son) and (i + 1) % M.PLAN["KAYIT"] == 0:
            kaydet(S, i + 1, say, seri)
        kanca(f"guncelleme/{kol}/{i + 1}")
    return S, say, seri, V


def olum_tabani(say):
    """Eğitimin ilk döneminde gözlenen ölüm sıklığı: Brier karşılaştırmasının sabit tahmini."""
    return {str(h): say[f"ufuk{h}_olum"] / say[f"ufuk{h}_olum_payda"] if say[f"ufuk{h}_olum_payda"] else None for h in TAHMIN_UFUK}


akis_ad = lambda r, kol, d: f"akis{r}_{kol}_{'32' if d == 1 else '48'}.npz"
temiz_ad = lambda r, kol: f"akis{r}_{kol}_temiz.npz"


def akis_isi(M, X, S0, kaynak, klasor, D, r, kol, donem, kanca):
    """Bir akış-kolun bir dönemi. Dönüşümlü iki devam kaydı; yalnız tamamlanmış PPO bloğunda kayıt. Bozuk özetli kayıttan sürülmez."""
    plan, I = M.PLAN, D.v["isler"]
    bas, son = (0, plan["PPO_1"]) if donem == 1 else (plan["PPO_1"], plan["PPO_1"] + plan["PPO_2"])
    adam_bas = int(np.asarray(S0["adam"]["t"]))
    kim = dict(is_=f"{r}/{kol}/{donem}", deney=klasor.yol.name, deneme=D.v["deneme"])
    b, S, say, seri = time.monotonic(), None, None, None
    ilk_ozet = ortak_baslangic_ozeti(akis_baslat(M, S0, r, kol)) if donem == 1 else None
    i0 = bas
    for ad in ("devam.npz", "devam_onceki.npz"):
        p = klasor.yol / ad
        if S is None and p.is_file():
            try:
                S, m = akis_yukle(M, zarf_ac(p.read_bytes()), kol, kim)
                i0, say, seri = m["guncelleme"], m["say"], m["seri"]
                yaz(f"  {r}. akış {kol}: {i0}. güncellemeden sürüyor.")
            except BozukKayit as h:
                S = None
                if "başka bir işe ait" not in str(h):
                    yaz(f"  Not: {ad} kullanılmadı ({h})")
    if S is None:
        S = akis_baslat(M, S0, r, kol) if donem == 1 else akis_dosyasi(M, klasor, D, r, kol, 1)
        i0 = bas

    def kaydet(S, n, say, seri):
        p = klasor.yol / "devam.npz"
        if p.is_file():
            klasor.yaz("devam_onceki.npz", p.read_bytes())
        klasor.yaz("devam.npz", zarf(arsivle(S, dict(kim, guncelleme=n, say=say, seri=seri, adam_bas=adam_bas), kaynak.tohum, M)))
    S, say, seri, V = akis_egit(M, S, kol, i0, son, say, seri, kaydet, kanca)
    adam_denetle(M, S, kol, son, adam_bas)
    if say["gecis"] != (son - bas) * M.A["N"] * M.A["T"] or len(seri) != son - bas:
        raise DersHatasi("Geçiş veya güncelleme sayacı beklenenle aynı değil.")
    ham = arsivle(S, dict(kim, guncelleme=son, say=say, seri=[], adam_bas=adam_bas), kaynak.tohum, M)
    klasor.yaz(akis_ad(r, kol, donem), ham)
    q = dict(guncelleme=son - bas, gecis=say["gecis"], say=say, seri=seri, agirlik=agirlik_id(S["par"]), mimari=mimari_adi(S["par"]), dosya_sha256=hashlib.sha256(ham).hexdigest(), adam_t=int(S["adam"]["t"]), adam_bas=adam_bas,
             adam_t_yol=int(S["adam"]["t_yol"]) if kol in KAPILI else None, adam_t_yard=int(S["adam"]["t_yard"]) if kol in KAPILI else None, dolu_yuva=int(np.asarray(S["bellek"]["dolu"]).sum()), baslangic=ilk_ozet, sure_sn=round(time.monotonic() - b, 2), kaldigi=i0,
             en_buyuk_ilk_oran=max(x["ilk_oran"] for x in seri), en_buyuk_durum_farki=max(x["ilk_durum"] for x in seri))
    if donem == 1:
        q["taban"] = olum_tabani(say)
        if kol in KAPILI:
            q["yeni_tensor"] = agirlik_id(kapi_baslangici(M, r))
            # Son bloğun verisi, güncellenmiş ağırlıkların önünde salt okunur yeni bir blokla değiştirilir: gradyanlar o anki politikanın kendi verisindedir.
            _, _, V = M.blok_dizi(S, egitim_ayari(M, kol, 0))
            q["kayip_gradyan"] = kayip_gradyanlari(M, X, S["par"], S["bellek"], V, kol)
    else:
        y = I[f"egitim/{r}/{kol}/1"]
        if kol in KAPILI and any(not np.array_equal(np.asarray(S["par"][k]), np.asarray(akis_dosyasi(M, klasor, D, r, kol, 1)["par"][k])) for k in YARD_PAR):
            raise DersHatasi("Tahmin başlığı ikinci dönemde değişti.")
        q["ilk_donem_agirlik"] = y["agirlik"]
        t = temiz_paket(S["par"], kaynak.tohum, dict(kol=kol, akis=r, deney=klasor.yol.name, deneme=D.v["deneme"]))
        klasor.yaz(temiz_ad(r, kol), t)
        q["temiz_sha256"] = hashlib.sha256(t).hexdigest()
    return q


def zarf(ham):
    """Dönüşümlü kaydın başındaki SHA-256: yarım veya bozuk dosyadan sürdürülmez."""
    return hashlib.sha256(ham).digest() + ham


def zarf_ac(h):
    if hashlib.sha256(h[32:]).digest() != h[:32]:
        raise BozukKayit("özet uyuşmuyor")
    return h[32:]


def akis_dosyasi(M, klasor, D, r, kol, donem):
    """Bitmiş bir dönemin tam kaydı; özeti ve ağırlık kimliği kayıtla aynı olmalıdır."""
    ad, y = akis_ad(r, kol, donem), D.v["isler"][f"egitim/{r}/{kol}/{donem}"]
    p = klasor.yol / ad
    if not p.is_file() or hashlib.sha256(ham := p.read_bytes()).hexdigest() != y["dosya_sha256"]:
        raise BozukKayit(f"{ad} yok veya kayıtlı özetle eşleşmiyor. Üzerine yazılmadı, deney durduruldu.")
    S, _ = akis_yukle(M, ham, kol, dict(is_=f"{r}/{kol}/{donem}", deneme=D.v["deneme"]))
    if agirlik_id(S["par"]) != y["agirlik"]:
        raise BozukKayit(f"{ad} ağırlığı kayıtla aynı değil.")
    return S


# ═════════════ 15 · Temiz süreç: yalnız ağırlık dosyasıyla çıkarım ═════════════
def kendi_kodu():
    try:
        k = get_ipython().user_ns["In"][-1]
        if KOD_OZETI in k and "def temiz_surec(" in k:
            return k
    except Exception:
        pass
    try:
        return Path(__file__).read_text("utf-8")
    except (NameError, OSError):
        raise DersHatasi("Hücrenin kendi kodu okunamadı; temiz süreç sınaması yapılamıyor.") from None


def temiz_surec():
    """Ayrı süreç. Elinde yalnız ağırlık paketleri ve sabit bir gözlem dizisi vardır. Kısa süreli durum ve 64 yuva pakette bulunmaz; durum sıfırdan, diziden yeniden üretilir."""
    g = json.loads(os.environ["DIBEKGOZ_4F_TEMIZ"])
    with np.load(g["gozlem"], allow_pickle=False) as f:
        o, gc, bas = f["obs"], f["gecici"], f["bas"]
    cik = {}
    for ad, yol in g["paketler"].items():
        par, m, tohum = temiz_ac(Path(yol).read_bytes())
        M = temiz_surec.M = getattr(temiz_surec, "M", None) or motor_kur(g["ayar"], tohum_oku(tohum)[0])
        jnp = M.jnp
        M.PLAN = PLAN
        if not sablona_uyar(M, par):
            raise BozukKayit("Paket temiz şablona uymuyor.")
        cik[ad] = np.asarray(M.dizi_calistir({k: jnp.asarray(v) for k, v in par.items()}, bos_bellek(M), jnp.array(kol_maske(m["kol"], yeni=1), jnp.float32), jnp.asarray(o), jnp.asarray(gc), jnp.asarray(bas))["lp"])
    np.savez(g["cikti"], **cik)


def temiz_surecte_sina(A, paketler, dizi, beklenen, gecici_kok):
    """Paketleri CPU'da çalışan yeni bir Python sürecinde yükler, aynı gözlem dizisini baştan yürütür ve ana süreçteki çıktıyla karşılaştırır."""
    d = Path(gecici_kok) / f"dibekgoz4f_{uuid.uuid4().hex[:8]}"
    d.mkdir(parents=True)
    try:
        (d / "ders4f.py").write_text(kendi_kodu(), encoding="utf-8")
        np.savez(d / "gozlem.npz", **{k: np.asarray(dizi[k]) for k in ("obs", "gecici", "bas")})
        yol = {}
        for k, h in paketler.items():
            (d / f"{k}.npz").write_bytes(h); yol[k] = str(d / f"{k}.npz")
        c = dict(os.environ, JAX_PLATFORMS="cpu", DIBEKGOZ_4F_TEMIZ=json.dumps(dict(ayar=A, paketler=yol, gozlem=str(d / "gozlem.npz"), cikti=str(d / "cikti.npz"))))
        c.pop("DIBEKGOZ_TOKEN", None)
        r = subprocess.run([sys.executable, str(d / "ders4f.py")], env=c, capture_output=True, text=True, timeout=900, cwd=str(d))
        if r.returncode or not (d / "cikti.npz").is_file():
            raise DersHatasi("Temiz süreç çalışmadı:\n" + (r.stderr or r.stdout)[-1200:])
        with np.load(d / "cikti.npz", allow_pickle=False) as f:
            return {k: float(np.abs(f[k] - np.asarray(beklenen[k])).max()) for k in paketler}
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ═════════════ 16 · Ön kontrol: yalnız geçici kopyada ═════════════
TOL = 1e-4          # GPU'da aynı işlemin iki derlenişi arasında kabul edilen en büyük kayan nokta farkı (log olasılık, gözlem, dal getirisi, bir güncelleme sonrası ağırlık)
TEMIZ_TOL = 2e-3    # GPU ile CPU'daki temiz süreç arasında log-olasılık farkı
LP_TOL = 1e-3       # Log olasılık: akıştaki değer ile yeniden hesap, dizi ile tek adım arasında
AV_TOL = 1e-3       # Akıştaki ham avantaj ile bağımsız hesaplanan GAE arasında
DURUM_TOL = 1e-3    # Taşınan kapılı durum: oyundaki ile dizi eğitiminde baştan kurulan arasında ([−1, 1] ölçeğinde)
EYLEM_SAPMA = 2     # İkinci geçişte yeniden örneklenen eylemin blok başına ayrılabileceği en çok adım (dünya yine kayıtlı eylemle yürür)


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


def silme_sinamalari(M, X, ortak_par, bellek, kollar, o, gc, m):
    """Aşama I kollarında 4E'nin denetimleri. Silme, üç bağımsız maske, geri alma ve sızıntı sınamaları. Her biri geçmek zorundadır. Sınırlar 4D 1.1 ile aynıdır."""
    jnp, bos, s = M.jnp, bos_bellek(M), {}
    lp = lambda p, B, k, m_=m, **q: np.asarray(X.cikar(p, B, X.maske(k, **q), o, gc, m_)["lp"])
    baska = dict(bellek, obs=bellek["obs"][::-1], sonuc=bellek["sonuc"][::-1] + 1., eylem=(bellek["eylem"] + 3) % 17)
    m_baska = m[::-1] * 50. + 7.

    def f(a, b):
        if a.shape != b.shape or not (np.isfinite(a).all() and np.isfinite(b).all()):
            raise DersHatasi("Geçersiz silme karşılaştırması.")
        return float(np.abs(a - b).max())
    # Farklı XLA çizgeleri (geniş ve dar ağ) için TOL ve ayrıca olasılık sınırı. Aynı geniş çizgede kapalı parça bire bir etkisiz olmalı.
    s.update(cizge_log_farki=0., cizge_olasilik_farki=0., kapali_yol_sizinti=0., kapali_gecmis_sizinti=0., sifir_gecmis_farki=0., yol_kapaliyken_gecmis_etkisi=0.)

    def denetle(k, p, dar):
        off = lp(p, bos, k, yol=0)
        zero, degis = dict(p, yol_v=jnp.zeros_like(p["yol_v"])), dict(p, yol_v=p["yol_v"] + jnp.linspace(-2., 2., 17)[None, :], yol_b=p["yol_b"] + 1.)
        s["kapali_yol_sizinti"] = max(s["kapali_yol_sizinti"], f(off, lp(degis, bos, k, yol=0)), f(off, lp(zero, bos, k)))
        s["cizge_log_farki"] = max(s["cizge_log_farki"], f(off, dar))
        s["cizge_olasilik_farki"] = max(s["cizge_olasilik_farki"], f(np.exp(off.astype(float)), np.exp(dar.astype(float))))
        # Geçmiş maskesi: kapalıyken iz ne olursa olsun çıktı aynı; iz sıfırken açık ile kapalı aynı; yol kapalıyken geçmişin hiçbir etkisi yok.
        guclu_ = dict(p, yol_v=p["yol_v"] + .3)                             # sınama, küçük V'nin arkasına saklanmasın
        for q in (p, guclu_):
            kap = lp(q, bos, k, gecmis=0)
            s["kapali_gecmis_sizinti"] = max(s["kapali_gecmis_sizinti"], f(kap, lp(q, bos, k, m_baska, gecmis=0)))
            s["sifir_gecmis_farki"] = max(s["sifir_gecmis_farki"], f(kap, lp(q, bos, k, jnp.zeros_like(m), gecmis=1)))
            s["yol_kapaliyken_gecmis_etkisi"] = max(s["yol_kapaliyken_gecmis_etkisi"], f(lp(q, bos, k, yol=0, gecmis=1), lp(q, bos, k, m_baska, yol=0, gecmis=0)))
        return f(off, dar)
    s["maske_ile_fiziksel_silme_farki"] = max(f(lp(p, bellek, k), lp(p, bos, k, yeni=1)) for k, p in kollar.items())
    s["silinmisken_icerik_degisince_fark"] = max(f(lp(p, bellek, k), lp(p, baska, k)) for k, p in kollar.items())
    s["bos_bellekte_okuma_agirligi"] = max(float(np.abs(np.asarray(X.cikar(p, bos, X.maske(k, yeni=1), o, gc, m)["w"])).sum()) for k, p in kollar.items())
    s["geri_alininca_A_farki"], s["geri_alininca_agirlik_A_ile_ayni"], s["yol_kapaliyken_yol_silinmis_gibi"] = {}, True, 0.
    a = lp(kollar["A"], bos, "A")
    for k, p in kollar.items():
        if k != "A":
            geri = dict(p, **{q: ortak_par[q] for q in EGITILEN})
            s["geri_alininca_A_farki"][k] = f(lp(daralt(geri), bos, "A"), a)
            s["geri_alininca_agirlik_A_ile_ayni"] &= agirlik_id(daralt(geri)) == agirlik_id(kollar["A"]) == agirlik_id(ortak_par)
            if genis_mi(p):
                denetle(k, geri, a)
                s["yol_kapaliyken_yol_silinmis_gibi"] = max(s["yol_kapaliyken_yol_silinmis_gibi"], denetle(k, p, lp(daralt(p), bos, "A")))
    limit = dict(cizge_log_farki=TOL, yol_kapaliyken_yol_silinmis_gibi=TOL, kapali_yol_sizinti=0., kapali_gecmis_sizinti=0., sifir_gecmis_farki=0., yol_kapaliyken_gecmis_etkisi=0., bos_bellekte_okuma_agirligi=0.)
    kotu = [k for k, v in s.items() if k != "geri_alininca_agirlik_A_ile_ayni" and any(not np.isfinite(x) or x > limit.get(k, 1e-5) for x in (v.values() if isinstance(v, dict) else [v]))]
    if not s["geri_alininca_agirlik_A_ile_ayni"]:
        kotu.append("geri_alininca_agirlik_A_ile_ayni")
    yaz(f"  Maske denetimi · kapalı yol sızıntısı {s['kapali_yol_sizinti']:.1e} · kapalı geçmiş sızıntısı {s['kapali_gecmis_sizinti']:.1e} · geniş/dar ağ log farkı {s['cizge_log_farki']:.1e} · olasılık farkı {s['cizge_olasilik_farki']:.1e}")
    if kotu:
        raise DersHatasi("Silme sınaması geçmedi, bilimsel sonuç üretilmedi: " + ", ".join(f"{k}={s[k]}" for k in kotu))
    return s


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


def hedef_sinamalari(M, X, t):
    """Hedef kurallarının cebirini gerçek örneklerde denetler. Her biri geçmek zorundadır."""
    jnp, beta, plan = M.jnp, M.PLAN["BETA"], M.PLAN
    L, ad = np.asarray(t["duz"], np.float64), np.asarray(t["aday"])
    zG, zN, zNt, z, zt = [np.asarray(t[k]) for k in ("zG", "zN", "zN_ters", "z", "z_ters")]
    s = {}
    for k, q in (("oyun", zG), ("ihtiyac", z), ("ters", zt), ("duz", 0 * zG)):
        d = np.asarray(t[k], np.float64) - L - beta * np.asarray(z17_kur(ad, q), np.float64)
        s[f"{k}_oran_farki"] = float((d.max(-1) - d.min(-1)).max())        # bütün eylemler arası oran tam olarak β·z kadar değişmeli
    s["toplam_olasilik_farki"] = max(float(np.abs(np.exp(np.asarray(t[k], np.float64)).sum(-1) - 1).max()) for k in HEDEFLER)
    s["beta0_farki"] = float(np.abs(np.asarray(X.duzelt17(t["L"], jnp.asarray(z17_kur(ad, z)), jnp.float32(0.))) - np.asarray(t["duz"])).max())
    s["ters_coklu_kume_korundu"] = bool(np.array_equal(np.sort(zN, 1), np.sort(zNt, 1)))
    s["birlesim_dogru"] = bool(np.array_equal(z, birlestir_z(zG, zN, plan)) and np.array_equal(zt, birlestir_z(zG, zNt, plan)))
    s["ihtiyac_katsayisi_0_iken_ayni"] = bool(all(np.array_equal(birlestir_z(zG, q, dict(plan, IHTIYAC_KAT=0.)), zG) for q in (zN, zNt)))
    s["z_siniri_dogru"] = bool(max(np.abs(q).max() for q in (zG, zN, z, zt)) <= plan["KIRP_Z"])
    kotu = [k for k, v in s.items() if v is False or (not isinstance(v, bool) and not v <= 1e-4)]
    if kotu:
        raise DersHatasi("Hedef sınaması geçmedi: " + ", ".join(f"{k}={s[k]}" for k in kotu))
    return s


def iz_bagimsiz(M, X, S, R):
    """Geçmiş izinin NumPy ile bağımsız hesabı: gövde blok başı ağırlıklarıyla, kural ve sıfırlama elle. Dönüş: (akıştakiyle en büyük fark, blok sonu izi)."""
    T, N = np.asarray(R["bitti"]).shape
    h = np.asarray(X.temsil(S["par"], S["bellek"], X.acik, R["obs"].reshape(T * N, 1345), R["gecici"].reshape(T * N, 21))[0], np.float64).reshape(T, N, -1)
    m, kay, b, en = np.asarray(S["gecmis"]["m"], np.float64), np.asarray(R["m"], np.float64), np.asarray(R["bitti"]), 0.
    for t in range(T):
        en = max(en, float(np.abs(m - kay[t]).max()))
        m = (GECMIS_KALAN * m + GECMIS_YENI * h[t]) * (1 - b[t].astype(np.float64))[:, None]
    return en, m


def ilk_oran(M, X, S, R, kol):
    """PPO yeniden değerlendirmesinin ağırlık güncellenmeden önceki olasılık oranı: her satır kendi iziyle, aynı maskeyle. 1'e çok yakın olmalı."""
    n = R["a"].size
    lp = np.asarray(X.cikar(S["par"], S["bellek"], X.maske(kol, yeni=1), R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21), R["m"].reshape(n, -1))["lp"], np.float64)
    f = float(np.abs(np.exp(lp[np.arange(n), np.asarray(R["a"]).ravel()] - np.asarray(R["lp"], np.float64).ravel()) - 1).max())
    if not np.isfinite(f) or f > ORAN_TOL:
        raise DersHatasi(f"{kol}: PPO'nun ilk politika oranı 1'den {f:.1e} saptı. Oyun ile yeniden değerlendirme aynı izi veya maskeyi kullanmıyor.")
    return f


def yol_gradyan_sinamasi(M, X, par, ver, kol="E"):
    """V sıfırken ilk adımda yalnız V gradyan alır; V açılınca U da öğrenir."""
    bos, mb = bos_bellek(M), min(M.PLAN["MB"], len(ver["obs"]))
    x = {k: v[:mb] for k, v in ver.items()}
    p, ad, n = genislet(M, par), X.yard_adam(genislet(M, par)), lambda q, k: float(np.abs(np.asarray(q["m"][k])).max())
    p1, a1, _ = X.yardimci(p, ad, bos, x, M.jnp.float32(M.PLAN["YLR"]), X.maske(kol))
    _, a2, _ = X.yardimci(p1, X.yard_adam(p1), bos, x, M.jnp.float32(M.PLAN["YLR"]), X.maske(kol))
    r = dict(ilk_V=n(a1, "yol_v"), ilk_U=n(a1, "yol_u"), ikinci_U=n(a2, "yol_u"))
    if not (r["ilk_V"] > 0 and r["ilk_U"] == 0 and r["ikinci_U"] > 0):
        raise DersHatasi(f"Ek yolun gradyanı beklenen sırada değil: {r}")
    return r


def hucre_bagimsiz(p, x, gc, bitti, m0, gec):
    """Kapılı hücrenin NumPy ile bağımsız hesabı, adım adım."""
    p = {k: np.asarray(p[k], np.float64) for k in KAPI_PAR}
    s, m, y = lambda t: 1 / (1 + np.exp(-t)), np.asarray(m0, np.float64), []
    for t in range(len(x)):
        u, q = np.concatenate([x[t], gc[t]], 1).astype(np.float64), gec * m
        a = np.concatenate([u, q], 1)
        z, r = s(a @ p["yz_w"] + p["yz_b"]), s(a @ p["yr_w"] + p["yr_b"])
        c = np.tanh(np.concatenate([u, r * q], 1) @ p["yc_w"] + p["yc_b"])
        n = (1 - z) * q + z * c
        b = s(np.concatenate([u, n], 1) @ p["yo_w"] + p["yo_b"]) * n
        y.append((m, b @ p["yv_w"], b @ p["yp_w"] + p["yp_b"]))
        m = n * (1 - bitti[t].astype(np.float64))[:, None]
    return [np.stack(v) for v in zip(*y)]


def gelecek_bagimsiz(q, q2, bitti, olum, h):
    """Etiketlerin döngüyle bağımsız hesabı."""
    T, N = bitti.shape
    d, s, o, g = np.zeros((T, N, 4)), np.zeros((T, N), bool), np.zeros((T, N), bool), np.zeros((T, N), bool)
    for t in range(T):
        for n in range(N):
            for j in range(h):
                if t + j >= T:
                    break                                  # blok sonu: bilinmiyor
                if olum[t + j, n]:
                    o[t, n] = g[t, n] = True
                    break
                if j == h - 1:
                    s[t, n] = g[t, n] = True
                    d[t, n] = q2[t + j, n].astype(np.float64) - q[t, n]
                    break
                if bitti[t + j, n]:
                    break                                  # erken süre sınırı: bilinmiyor
    return d, s, o, g


def kapili_sinama(M, X, K, R):
    """Aşama II çekirdeğinin gerçek kopyada sınanması. Yalnız prova anahtarı kullanılır."""
    jax, jnp, A = M.jax, M.jnp, M.A
    Z = {k: dict(akis_baslat(M, K, 1, k), anahtar=jax.random.fold_in(jax.random.PRNGKey(ANAHTAR["prova"]), 41)) for k in "AE"}
    p = Z["E"]["par"]
    y = {k: v for k, v in p.items() if k in KAPI_PAR}
    bek = 4 * ((A["GIZLI"] + 21 + DURUM) * DURUM + DURUM) + DURUM * 17 + (DURUM + 1) * 5 * len(TAHMIN_UFUK)
    if sum(np.size(v) for v in y.values()) != bek:
        raise DersHatasi("Kapılı yolun parametre sayısı beklenenden farklı.")
    R["kapili_mimari"], R["kapili_ek_parametre"] = mimari_adi(p), int(bek)
    adim_ = A["MINI"] * A["GECIS"]
    b = time.monotonic()
    A1, ao, av = M.blok_dizi(Z["A"], egitim_ayari(M, "A", 0)); jax.block_until_ready(A1)
    E1, eo, ev = M.blok_dizi(Z["E"], egitim_ayari(M, "E", 0)); jax.block_until_ready(E1)
    R["dizi_derleme_sn"] = round(time.monotonic() - b, 1)
    b = time.monotonic()
    E2, eo2, ev2 = M.blok_dizi(E1, egitim_ayari(M, "E", 1)); jax.block_until_ready(E2)
    R["dizi_guncelleme_sn"] = round(time.monotonic() - b, 3)
    b = time.monotonic()
    jax.block_until_ready(M.blok_dizi(A1, egitim_ayari(M, "A", 1))[0])
    R["dizi_guncelleme_A_sn"] = round(time.monotonic() - b, 3)
    R["dizi_denkligi"] = {k: max(float(o["denk"][k]) for o in (ao, eo, eo2)) for k in ("lp", "oran", "durum")}
    if not (all(bool(o["sonlu"]) for o in (ao, eo, eo2)) and R["dizi_denkligi"]["oran"] <= ORAN_TOL and R["dizi_denkligi"]["durum"] <= DURUM_TOL and R["dizi_denkligi"]["lp"] <= LP_TOL):
        raise DersHatasi(f"Dizi eğitimi oyundaki kararı yeniden üretemedi: {R['dizi_denkligi']}")
    # Başlangıçta eylem, değer ve risk A ile aynı; V sıfırken yolu açıp kapatmak aynı çizgede tam sıfır fark.
    T, N = ev["bitti"].shape
    duz = lambda x: x.reshape((T * N,) + x.shape[2:])
    o, gc, m = duz(ev["obs"]), duz(ev["gecici"]), duz(ev["m"])
    c = {k: M.tek_karar(p, K["bellek"], X.maske("E", yeni=1, **q), o, gc, m) for k, q in (("acik", {}), ("yolsuz", dict(yol=0)), ("gecmissiz", dict(gecmis=0)))}
    a = X.cikar(K["par"], K["bellek"], X.maske("A", yeni=1), o, gc, None)
    f = lambda u, v: float(np.abs(np.asarray(u, float) - np.asarray(v, float)).max())
    R["kapili_baslangic"] = dict(ayni_cizge=max(f(c["acik"][k], c[q][k]) for k in ("lp", "deger", "risk") for q in ("yolsuz", "gecmissiz")), A_log=f(c["acik"]["lp"], a["lp"]), A_olasilik=f(np.exp(np.asarray(c["acik"]["lp"], float)), np.exp(np.asarray(a["lp"], float))), A_deger=f(c["acik"]["deger"], a["deger"]), A_risk=f(c["acik"]["risk"], a["risk"]))
    q = R["kapili_baslangic"]
    if q["ayni_cizge"] != 0 or q["A_log"] > TOL or q["A_olasilik"] > 1e-5 or max(q["A_deger"], q["A_risk"]) > LP_TOL:
        raise DersHatasi(f"Kapılı yol başlangıç davranışını değiştirdi: {q}")
    # Gradyan sırası: ilk minibatch'te V, V açılınca kapılar da gerçek gradyan alır.
    deg = lambda S0_, S1_, k: float(np.abs(np.asarray(S1_["par"][k]) - np.asarray(S0_["par"][k])).max())
    R["kapili_ogrenme"] = {k: deg(E1, E2, k) for k in KAPI_PAR}
    if min(R["kapili_ogrenme"].values()) <= 0 or int(E2["adam"]["t"]) != int(K["adam"]["t"]) + 2 * adim_ or int(E2["adam"]["t_yol"]) != 2 * adim_ or int(E2["adam"]["t_yard"]) != 2 * adim_:
        raise DersHatasi("Kapılı yol PPO içinde öğrenmedi veya sayaçlar yanlış.")
    # Bağımsız hesap: hücre, taşınan durum ve etiketler
    guclu = dict(E2["par"], yv_w=E2["par"]["yv_w"] + .05 * jnp.linspace(-1., 1., 17)[None, :])          # sınama, küçük V'nin arkasına saklanmasın
    d = M.dizi_calistir(guclu, E2["bellek"], X.maske("E", yeni=1), ev2["obs"], ev2["gecici"], jnp.concatenate([jnp.ones((1, N), bool), ev2["bitti"][:-1]], 0))
    mm, kat, tah = hucre_bagimsiz(guclu, np.asarray(d["x"]).reshape(T, N, -1), np.asarray(ev2["gecici"]), np.asarray(ev2["bitti"]), np.zeros((N, DURUM)), 1.)
    R["hucre_bagimsiz_fark"] = max(f(d["m_once"], duz(mm)), f(np.asarray(d["logit"], float) - np.asarray(d["temel"], float), duz(kat)), f(d["tahmin"], duz(tah)))
    fark = 0.
    for h in TAHMIN_UFUK:
        e = gelecek_bagimsiz(*(np.asarray(ev2[k]) for k in ("q", "q2", "bitti", "olum")), h)
        if any(not np.array_equal(np.asarray(ev2[f"{k}{h}"]), v) for k, v in zip("sog", e[1:])):
            raise DersHatasi(f"{h} adımlık etiket maskeleri bağımsız hesapla uyuşmuyor.")
        fark = max(fark, f(ev2[f"d{h}"], e[0]))
    R["etiket_bagimsiz_fark"] = fark
    if R["hucre_bagimsiz_fark"] > TOL or fark > 1e-5:
        raise DersHatasi(f"Kapılı hücre veya etiketler bağımsız hesapla uyuşmuyor: {R['hucre_bagimsiz_fark']:.1e}, {fark:.1e}")
    # Geçmiş yalıtımı ve gelecek sızıntısı; 64 yuvanın fiziksel silinmesi = maskesi
    r = np.random.default_rng(3)
    cop = jnp.asarray(r.normal(size=m.shape).astype(np.float32))
    kap = [M.tek_karar(guclu, E2["bellek"], X.maske("B", yeni=1), o, gc, x)["logit"] for x in (m, cop)]
    ac_ = [M.tek_karar(guclu, E2["bellek"], X.maske("E", yeni=1), o, gc, x)["logit"] for x in (m, cop)]
    son = np.array(ev2["obs"]); son[-1] = 0
    d2 = M.dizi_calistir(guclu, E2["bellek"], X.maske("E", yeni=1), jnp.asarray(son), ev2["gecici"], jnp.concatenate([jnp.ones((1, N), bool), ev2["bitti"][:-1]], 0))
    sil_ = [M.tek_karar(guclu, B, X.maske("E", yeni=y_), o, gc, m)["lp"] for B, y_ in ((E2["bellek"], 0), (bos_bellek(M), 1))]
    R["yalitim"] = dict(kapali_gecmis_sizinti=f(*kap), acik_gecmis_etkisi=f(*ac_), gelecek_sizinti=f(np.asarray(d["logit"])[:-N], np.asarray(d2["logit"])[:-N]), silme_maske_farki=f(*sil_))
    q = R["yalitim"]
    if q["kapali_gecmis_sizinti"] != 0 or q["acik_gecmis_etkisi"] == 0 or q["gelecek_sizinti"] > 1e-5 or q["silme_maske_farki"] > 1e-5:
        raise DersHatasi(f"Geçmiş yalıtımı, gelecek sızıntısı veya silme sınaması geçmedi: {q}")
    # Tahmin katsayısı sıfırken C = B ve E = D: tek fark katsayıdır.
    D1 = M.blok_dizi(Z["E"], egitim_ayari(M, "D", 0))[0]
    E0 = M.blok_dizi(Z["E"], dict(egitim_ayari(M, "E", 0), kat=jnp.float32(0.)))[0]
    en = lambda u, v: max(f(u["par"][k], v["par"][k]) for k in u["par"])
    R["katsayi_sifir_farki"], R["katsayi_etkisi"] = en(D1, E0), en(D1, E1)
    if R["katsayi_sifir_farki"] > TOL or R["katsayi_etkisi"] <= R["katsayi_sifir_farki"]:
        raise DersHatasi("Tahmin katsayısı 0 iken E ile D aynı değil veya katsayı etkisiz.")
    # A'nın dizi minibatch'i ile 3. dersin satır karıştıran PPO'su: aynı başlangıç ve akış, yalnız minibatch sırası farklı. Yalnız raporlanır.
    W = {k: v for k, v in Z["A"].items() if k != "m"}
    s1 = M.blok(W)[0]
    na, ns = [{k: np.asarray(q["par"][k], float) - np.asarray(K["par"][k], float) for k in K["par"]} for q in (A1, s1)]
    nn = lambda t: float(np.sqrt(sum(np.square(v).sum() for v in t.values())))
    la, ls = [np.asarray(X.cikar(q["par"], K["bellek"], X.maske("A", yeni=1), o, gc, None)["logit"]) for q in (A1, s1)]
    R["A_dizi_satir_farki"] = dict(dizi_guncelleme=nn(na), satir_guncelleme=nn(ns), fark=nn({k: na[k] - ns[k] for k in na}), kosinus=float(sum((na[k] * ns[k]).sum() for k in na) / (nn(na) * nn(ns))), karar=karar_farki(la, ls))
    return E2, A1, ev2


def on_kontrol(M, X, K, kaynak, tohum_a, gpu_sart, gecici_kok):
    """Kaynağa ve deney klasörüne yazmaz. Başarısız olursa gerçek pilot başlamaz."""
    jax, jnp, plan, R = M.jax, M.jnp, M.PLAN, {}
    b0 = time.monotonic()
    once = agac_ozeti(K)
    S = gecmis_ekle(M, K)
    ayir = lambda Z: {k: v for k, v in Z.items() if k != "gecmis"}
    R["eski_256_farki"] = float(np.abs(np.asarray(M.eski_oku(jnp.asarray(TUM_BIT, jnp.float32))) - eski_referans(tohum_a, TUM_BIT)).max())
    o, d = M.env.reset(jax.random.PRNGKey(601), M.P)
    bek = np.array([d.player_health, d.player_food, d.player_drink, d.player_energy], float) / 10
    if R["eski_256_farki"] > 1e-5 or o.shape != (1345,) or np.abs(np.asarray(o)[IHTIYAC] - bek).max() > 1e-3 or float(o[1344]) != float(d.is_sleeping):
        raise DersHatasi("Eski alarm okuması veya Craftax gözlem düzeni beklenenden farklı.")
    q = np.asarray(M.doluluk(d), float)
    if [int(getattr(d, k["alan"])) for k in KAYNAKLAR] != [k["ust"] for k in KAYNAKLAR] or q.min() != 1 or float(M.maliyet(d)) != 0 or abs(float(M.maliyet(d.replace(**{k["alan"]: 0 for k in KAYNAKLAR}))) - 1) > 1e-6 \
            or any(abs(float(np.asarray(o)[k["gozlem"]]) * k["gozlem_boleni"] - int(getattr(d, k["alan"]))) > 1e-2 for k in KAYNAKLAR):
        raise DersHatasi("Kaynakların sırası, üst sınırı veya gözlem kodlaması beklenenden farklı. Sessizce düzeltilmedi.")
    yer = np.asarray(d.player_position)
    if bool((np.asarray(o)[:1323].reshape(7, 9, 21)[..., M.su_blok] > 0).any()) != bool((np.pad(np.asarray(d.map), 9, constant_values=1)[yer[0] + 6:yer[0] + 13, yer[1] + 5:yer[1] + 14] == M.su_blok).any()):
        raise DersHatasi("Suyun 7×9 gözlemdeki kodlaması beklenenden farklı.")
    b = time.monotonic()
    S1, o1 = M.blok(K); jax.block_until_ready(S1)       # 3. dersin güncellemesi: geçmiş izi olmayan özgün çizge
    S2, o2, iz = M.blok_iz(S); jax.block_until_ready(S2)
    R["derleme_sn"] = round(time.monotonic() - b, 1)
    if gpu_sart and not any(q in str(S2["obs"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Güncelleme GPU'da çalışmadı.")
    tam, en = agac_farki(S1, ayir(S2))
    R["ders3_ppo_ile_fark"] = dict(tam_sayilar_ayni=tam, en_buyuk=en, deneme=1)
    if not bool(o1["sonlu"]) or not bool(o2["sonlu"]):
        raise DersHatasi("Ön kontrolde sonlu olmayan değer.")
    if not tam or en > TOL:
        R["ilk_karsilastirma"] = dict(tam_sayilar_ayni=tam, en_buyuk=en if np.isfinite(en) else None)
        # İki ayrı derlemedeki ~1e-6 fark, 8.192 örnekten birinde eylemi değiştirebilir; ondan sonra yörüngeler ayrılır.
        # Rastlantıysa başka bir akışta görülmez. Gerçek bir kod farkı ise yine yakalanır.
        yaz(f"  Not: ilk karşılaştırma ayrıldı (tam sayılar aynı: {tam}, fark {en:.1e}). Başka bir rastgele akışla bir kez daha sınanıyor.")
        Y = dict(K, anahtar=jax.random.fold_in(jax.random.PRNGKey(ANAHTAR["prova"]), 77))
        u, v = M.blok(Y), M.blok_iz(gecmis_ekle(M, Y))
        if not bool(u[1]["sonlu"]) or not bool(v[1]["sonlu"]):
            raise DersHatasi("Tekrar kontrolünde sonlu olmayan değer.")
        tam, en = agac_farki(u[0], ayir(v[0]))
        R["ders3_ppo_ile_fark"] = dict(tam_sayilar_ayni=tam, en_buyuk=en, deneme=2)
    if not tam or en > TOL:
        raise DersHatasi(f"Geçmiş izini izleyen güncelleme 3. dersinkinden ayrıldı (tam sayılar aynı: {tam}, fark {en:.1e}).")
    b = time.monotonic()
    S3, _, _ = M.blok_iz(S2); jax.block_until_ready(S3)
    R["guncelleme_sn"] = round(time.monotonic() - b, 3)
    duz, m, _ = arsiv_ac(arsivle(S2, dict(prova=True), kaynak.tohum, M))
    if agac_ozeti(durumu_yukle(M, duz, True)) != agac_ozeti(S2):
        raise DersHatasi("Kaydet/yükle turu bire bir aynı durumu vermedi.")
    # Avantaj, örnek, hedef ve küçük aktarım: yalnız ayrı prova anahtarlarıyla
    v_uc = np.asarray(M.ag(S["par"], S["bellek"], X.acik, S2["obs"], S2["gecici"])[1])
    g = gae_bagimsiz(jax.device_get({k: iz[k] for k in ("odul", "v", "bitti", "v_son")}), v_uc, M.A["GAMMA"], M.A["LAM"])
    R["avantaj_bagimsiz_hesap_farki"] = float(np.abs(g - np.asarray(iz["av"])).max())
    if not np.isfinite(R["avantaj_bagimsiz_hesap_farki"]) or R["avantaj_bagimsiz_hesap_farki"] > AV_TOL:
        raise DersHatasi(f"Akıştaki avantaj, bağımsız GAE hesabıyla uyuşmuyor ({R['avantaj_bagimsiz_hesap_farki']:.1e}).")
    n = iz["a"].size
    r = np.asarray(X.cikar(S["par"], S["bellek"], X.acik, iz["obs"].reshape(n, 1345), iz["gecici"].reshape(n, 21), iz["m"].reshape(n, -1))["risk"]).reshape(iz["risk"].shape)
    R["risk_eylem_oncesi_fark"] = float(np.abs(r - np.asarray(iz["risk"])).max())
    if not np.isfinite(R["risk_eylem_oncesi_fark"]) or R["risk_eylem_oncesi_fark"] > 1e-2:
        raise DersHatasi("Akıştaki risk tahmini, eylem öncesi gözlemden yeniden hesaplananla aynı değil.")
    R["gecmis_bagimsiz_fark"], son_m = iz_bagimsiz(M, X, S, iz)
    R["gecmis_bagimsiz_fark"] = max(R["gecmis_bagimsiz_fark"], float(np.abs(son_m - np.asarray(S2["gecmis"]["m"])).max()))
    if R["gecmis_bagimsiz_fark"] > 1e-5:
        raise DersHatasi(f"Geçmiş izi bağımsız hesapla uyuşmuyor ({R['gecmis_bagimsiz_fark']:.1e}).")
    # Aynı ana dönüş, dallar, hedefler, ek yol ve küçük aktarım: yalnız ayrı prova anahtarlarıyla
    Dk, tamplan = X.dal, M.PLAN
    try:
        M.PLAN = dict(plan, ORNEK=min(plan["ORNEK"], 2 * plan["MB"]))
        b = time.monotonic()
        t, oz, ham_ = kol_hedefleri(M, X, S, S2, iz, 0, ANAHTAR["prova"])
        R["ilk_dal_sn"] = round(time.monotonic() - b, 1)
        an, _ = ana_don(M, X, S, S2, iz, ham_["sec"])
        b = time.monotonic()
        a2, d2 = dallari_uret(M, X, S["par"], S["bellek"], an, t["L"], t["a"], ham_["sec"], 0, ANAHTAR["prova"])
        R["dal_sn_ornek"] = (time.monotonic() - b) / len(ham_["sec"])
        kucuk = max(1, min(8, len(ham_["sec"])))
        j = jnp.asarray(np.arange(kucuk))
        a3, d3 = dallari_uret(M, X, S["par"], S["bellek"], jax.tree_util.tree_map(lambda x: x[j], an), t["L"][j], t["a"][j], ham_["sec"][:kucuk], 0, ANAHTAR["prova"], grup=kucuk)
    finally:
        M.PLAN = tamplan
    if not np.array_equal(a2, ham_["aday"]) or not np.array_equal(a3, a2[:kucuk]) or any(np.abs(np.asarray(d2[k], float) - np.asarray(ham_[k], float)).max() > TOL for k in d2):
        raise DersHatasi("Dallar aynı anahtarla yeniden üretilemedi.")
    R["grup_boyutu_ayrilan_dal"] = int(((np.abs(d3["G"] - d2["G"][:kucuk]) > TOL) | (np.abs(d3["N"] - d2["N"][:kucuk]) > TOL)).sum())
    if R["grup_boyutu_ayrilan_dal"] > max(1, d3["G"].size // 20):
        raise DersHatasi("Dal sonucu grup boyutuna bağlı çıktı.")
    R["dal_vram"], R["donus"], R["prova_havuzu"], R["ogretmen_lp_farki"], R["prova_olcek"] = vram(jax), oz["donus"], oz["aday"], oz["lp_fark"], [oz["s_oyun"], oz["s_ihtiyac"]]
    R["hedef"] = hedef_sinamalari(M, X, t)
    R["asama1_sn"] = round(time.monotonic() - b0, 1)
    # Aşama I'in 4E yolu: küçük aktarım, geri alma, silme ve maske sınamaları
    genis, k_ = genislet(M, S["par"]), len(t["obs"]) - len(t["obs"]) % plan["MB"]
    ver = {k: {q: x[:k_] for q, x in kol_verisi(t, k).items()} for k in HEDEF_KOL}
    R["yol_gradyan"] = yol_gradyan_sinamasi(M, X, S["par"], ver["E"])
    kollar, b = dict(A=S["par"]), time.monotonic()
    for kol in TANI_KOLLAR:
        kollar[kol], _ = aktar(M, X, genis, kol, ver[kol], n_en=2)
        donuk_denetimi(X, genis, kollar[kol])
        if agirlik_id(kollar[kol]) == agirlik_id(genis):
            raise DersHatasi(f"{kol} aktarımı ağırlıkları değiştirmedi.")
    if agirlik_id(aktar(M, X, genis, "E", ver["E"], lr=0., n_en=2)[0]) != agirlik_id(genis):
        raise DersHatasi("Sıfır öğrenme hızında ağırlık değişti.")
    R["kucuk_aktarim_sn"] = round(time.monotonic() - b, 2)
    n = min(256, len(t["obs"]))
    R["silme"] = silme_sinamalari(M, X, S["par"], S["bellek"], kollar, t["obs"][:n], t["gecici"][:n], t["m"][:n])
    # Aşama II
    b = time.monotonic()
    E2, A1, V = kapili_sinama(M, X, K, R)
    kim = dict(is_="prova", guncelleme=2, adam_bas=int(K["adam"]["t"]))
    eski, M.PLAN = M.PLAN, dict(M.PLAN, PPO_1=max(2, M.PLAN["PPO_1"]))
    try:
        geri, _ = akis_yukle(M, zarf_ac(zarf(arsivle(E2, kim, kaynak.tohum, M))), "E", kim)
    finally:
        M.PLAN = eski
    if agac_ozeti(geri) != agac_ozeti(E2):
        raise DersHatasi("Tam devam kaydı bire bir aynı durumu vermedi.")
    R["asama2_sn"] = round(time.monotonic() - b, 1)
    parti_olc(M, S["par"], S["bellek"], TUM_ACIK, ANAHTAR["prova"], 0)
    olc_ = lambda p, B, m_: panel_denetle(parti_olc(M, p, B, m_, ANAHTAR["prova"], 1)[0], M.A["OLC_N"], "prova")
    olc_(E2["par"], E2["bellek"], kol_maske("E", yeni=1))
    b = time.monotonic()
    olc_(E2["par"], E2["bellek"], kol_maske("E", yeni=1, gecmis=0))
    R["olcum_sn"] = round(time.monotonic() - b, 2)
    b = time.monotonic()
    ic_kullanim(M, X, 1, dict(A=A1["par"], **{k: E2["par"] for k in KAPILI}), dict(A=A1["bellek"], **{k: E2["bellek"] for k in KAPILI}), {k: {str(h): .01 for h in TAHMIN_UFUK} for k in TAHMINLI}, prova=True)
    kayip_gradyanlari(M, X, E2["par"], E2["bellek"], V, "E")
    R["ic_kullanim_ilk_sn"] = round(time.monotonic() - b, 1)
    b = time.monotonic()
    dz = dict(obs=V["obs"][:16, :4], gecici=V["gecici"][:16, :4], bas=jnp.concatenate([jnp.ones((1, 4), bool), V["bitti"][:15, :4]], 0)[:len(V["obs"])])
    pk = dict(A=A1["par"], C=E2["par"], E=E2["par"])
    R["temiz_surec_farki"] = temiz_denetim(M, X, pk, {k: temiz_paket(p, kaynak.tohum, dict(kol=k)) for k, p in pk.items()}, dz, gecici_kok)
    R["temiz_surec_sn"] = round(time.monotonic() - b, 1)
    if agac_ozeti(K) != once:
        raise DersHatasi("Ön kontrol kaynak öğrencinin kopyasını değiştirdi.")
    kaynak.denetle()
    R["vram"], R["ana_bellek"], R["sure_sn"], R["olcum_partisi"] = vram(jax), ana_bellek(), round(time.monotonic() - b0, 1), len(beklenen_olcumler(plan))
    n2, dk = plan["AKIS"] * (plan["PPO_1"] + plan["PPO_2"]), lambda s: round(s / 60 * 1.15, 1)
    R["tahmini_dakika"] = {"Aşama I · ortak PPO, dallar, beş kol, kontroller": dk((plan["ORTAK"] + len(TANI_KOLLAR) * plan["KALICI"] + 1) * R["guncelleme_sn"] + (plan["SON"] + 1) * plan["ORNEK"] * R["dal_sn_ornek"] + 90),
                           "Aşama II · eğitim": dk(n2 * (R["dizi_guncelleme_A_sn"] + len(KAPILI) * R["dizi_guncelleme_sn"]) + plan["AKIS"] * len(KOLLAR) * 2 * 3), "Aşama II · paneller": dk(R["olcum_partisi"] * R["olcum_sn"]),
                           "Aşama II · iç kullanım ve temiz süreç": dk(plan["AKIS"] * (R["ic_kullanim_ilk_sn"] + R["temiz_surec_sn"]))}
    yaz(f"Ön kontrol GEÇTİ · {R['sure_sn']:.0f} sn · 3. ders güncellemesiyle en büyük fark {R['ders3_ppo_ile_fark']['en_buyuk']:.1e} · dizi eğitiminin ilk oran sapması {R['dizi_denkligi']['oran']:.1e} · bağımsız hücre farkı {R['hucre_bagimsiz_fark']:.1e} · temiz süreç farkı {max(R['temiz_surec_farki'].values()):.1e}")
    yaz(f"Ölçülen hız: satır PPO {R['guncelleme_sn']:.2f} sn · dizi PPO {R['dizi_guncelleme_sn']:.2f} sn · 64 dünyalık ölçüm {R['olcum_sn']:.1f} sn · dal {1000 * R['dal_sn_ornek']:.0f} ms/an · VRAM en çok {R['vram']} · ana bellek en çok {R['ana_bellek']}")
    yaz("Tahmini süre: " + " · ".join(f"{k} ≈ {v:.0f} dk" for k, v in R["tahmini_dakika"].items()) + f" · toplam ≈ {sum(R['tahmini_dakika'].values()):.0f} dk")
    return R


def ana_bellek():
    try:
        import resource
        return f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20:.1f} GB"
    except Exception:
        return "ölçülmedi"


def temiz_denetim(M, X, par, paketler, dizi, gecici_kok):
    """Temiz paketler ayrı CPU sürecinde, durum diziden sıfırdan üretilerek ve yuvalar boşken, aynı kararları veriyor mu?"""
    bek = {k: M.dizi_calistir(p, bos_bellek(M), X.maske(k, yeni=1), dizi["obs"], dizi["gecici"], dizi["bas"])["lp"] for k, p in par.items()}
    fark = temiz_surecte_sina(M.A, paketler, dizi, bek, gecici_kok)
    if set(fark) != set(par) or not all(np.isfinite(v) and v <= TEMIZ_TOL for v in fark.values()):
        raise DersHatasi(f"Temiz süreç farklı karar dağılımı verdi: {fark}. Bilimsel sonuç üretilmedi.")
    return fark


def vram(jax):
    try:
        return f"{jax.devices()[0].memory_stats()['peak_bytes_in_use'] / 2**30:.2f} GB"
    except Exception:
        return "ölçülmedi"


def arsivle(S, bilgi, tohum, M):
    return paketle(numpyye(M, S), dict(bilgi, sema=DENEY_SEMA, ogrenci=OGRENCI), tohum)


def arsiv_ac(ham):
    return ac(ham, DENEY_SEMA)


# ═════════════ 17 · Deneyin yürütülmesi ═════════════
class Deney:
    """Biten her iş adıyla kaydedilir. Kesintide yalnız eksik işler yapılır."""
    def __init__(self, klasor, yapi, ortam):
        self.k, self.yapi = klasor, yapi
        self.kirli, self.son_yazma = False, 0.
        v = self._oku()
        if v and v["ortam"] != ortam:
            yaz(f"Yarım deney farklı bir ortamda başlamış ({v['ortam']}). Ortamlar karıştırılmadı; yeni ve tutarlı bir deneme kuruluyor.")
            self.k.json_yaz(f"durum_deneme{v['deneme']}.json", v)
            v = dict(self._bos(ortam), deneme=v["deneme"] + 1)
        self.v = v or self._bos(ortam)
        self.v["oturum_sayisi"] += 1
        self.kaydet(True)

    def _bos(self, ortam):
        return dict(sema=DENEY_SEMA, deney=self.k.yol.name, deneme=1, ortam=ortam, isler={}, ortak=None, sure={}, oturum_sayisi=0, asama="başlangıç", kayit=0)

    def _oku(self):
        ad = "durum.json"
        if not (self.k.yol / ad).is_file():
            return None
        try:
            return self.k.json_oku(ad)
        except BozukKayit:
            ham = (self.k.yol / ad).read_bytes()
            self.k.yaz(f"durum_bozuk_{hashlib.sha256(ham).hexdigest()[:8]}.json", ham)
            if (self.k.yol / "durum_onceki.json").is_file():
                v = self.k.json_oku("durum_onceki.json")
                yaz("Durum dosyası bozuk bulundu, ayrı adla saklandı. Bir önceki doğrulanmış durumdan sürüyor.")
                (self.k.yol / ad).unlink()
                return v
            raise BozukKayit("Durum dosyası bozuk ve doğrulanmış önceki kopya yok. Dosya ayrı adla saklandı, deney durduruldu.") from None

    def kaydet(self, simdi=False):
        if simdi or time.monotonic() - self.son_yazma >= 20:
            self.v["kayit"] += 1
            self.k.json_yaz("durum.json", self.v, yedekle=True)
            self.kirli, self.son_yazma = False, time.monotonic()
        else:
            self.kirli = True

    def asama(self, ad):
        self.v["asama"] = ad
        self.kaydet(True)
        yaz(f"\n▶ {ad}")

    def is_yap(self, ad, f):
        if ad not in self.v["isler"]:
            b = time.monotonic()
            r = json.loads(json.dumps(f(), allow_nan=False))      # bellekteki sonuç diskten okunanla aynı türdedir
            self.v["isler"][ad] = r
            g = ad.split("/")[0]
            self.v["sure"][g] = round(self.v["sure"].get(g, 0.) + time.monotonic() - b, 3)
            self.kaydet()
        return self.v["isler"][ad]

    def tani_sil(self):
        """Aşama I'in ortak örnekleri bire bir yeniden üretilemedi: ona bağlı bütün tanı sonuçları birlikte atılır. Aşama II'ye dokunulmaz."""
        for k in [k for k in self.v["isler"] if k.startswith("tani/")]:
            del self.v["isler"][k]
        self.v["ortak"], self.v["tani_yeniden"] = None, self.v.get("tani_yeniden", 0) + 1
        self.kaydet(True)


def tekrar_denetimi(kaynak, isler):
    """Resmî iki kümede 3. ders sonu ölçümü yeniden üretildi mi?"""
    R = {}
    for kume in OLCUM_SETLERI:
        y, e = isler[f"tekrar/{kume}"], kaynak.meta["ders"]["olcumler"]["son"][kume]
        f = {k: float(np.mean(y[k]) - np.mean(e[k])) for k in ("odul", "uzunluk")}
        R[kume] = dict(odul=round(float(np.mean(y["odul"])), 3), ders3_odul=round(float(np.mean(e["odul"])), 3), yasam=round(float(np.mean(y["uzunluk"])), 2),
                       ders3_yasam=round(float(np.mean(e["uzunluk"])), 2), birebir_ayni_dunya=int(sum(a == b and c == d for a, b, c, d in zip(y["odul"], e["odul"], y["uzunluk"], e["uzunluk"]))))
        if abs(f["odul"]) > 1 or abs(f["uzunluk"]) > 100:
            raise DersHatasi(f"Resmî {kume} kümede 3. ders sonucu yeniden üretilemedi: {R[kume]}. Deney durduruldu; neden araştırılmalı.")
    return R


def deney_yurut(kok, A, plan, kaynak_bek, *, gpu_sart=True, zorla=False, yalniz_prova=False, gecici_kok="/content", kol_sirasi=KOLLAR, kanca=None, motor=None):
    """Bütün akış. kanca(ad): testlerin belirli noktada kesinti üretmesi içindir."""
    kanca = kanca or (lambda ad: None)
    kaynak = Kaynak(kok, kaynak_bek, A)
    yaz(f"Kaynak öğrenci doğrulandı · {OGRENCI} · 3. ders sonu · ağırlık {kaynak.olcu['agirlik'][:16]} · {kaynak.olcu['guncelleme']:,} güncelleme · yalnız okunur")
    deney, yapi = kimlik_kur(A, plan, kaynak_bek)
    klasor = Klasor(kok, deney)
    if (klasor.yol / "TAMAM.json").is_file():
        return bitmis_deney(klasor, kaynak, yapi)
    if gpu_sart:
        import jax
        if jax.default_backend() != "gpu":
            raise DersHatasi("JAX GPU görmüyor. Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU seç ve aynı hücreyi yeniden çalıştır.")
    tohum_a, _ = tohum_oku(kaynak.tohum)
    M = motor or motor_kur(A, tohum_a)
    M.PLAN = plan
    if getattr(M, "_arac_ayar", None) != plan:
        M._arac, M._arac_ayar = arac_kur(M), dict(plan)
    X, jax = M._arac, M.jax
    S0 = durumu_yukle(M, kaynak.duz)
    yaz("▶ Ön kontrol (geçici kopyada; ana kayda ve deneye yazmaz)")
    prova = on_kontrol(M, X, S0, kaynak, tohum_a, gpu_sart, gecici_kok)
    kanca("prova")
    if yalniz_prova:
        yaz("YALNIZ_PROVA açık: gerçek pilot başlatılmadı.")
        return None
    ortam = {k: surum(k) for k in ("jax", "jaxlib", "craftax", "numpy", "flax")}
    ortam.update(python=sys.version.split()[0], aygit=str(jax.devices()[0].device_kind))
    klasor.oturum_ac(zorla)
    try:
        return _pilot(M, X, S0, kaynak, klasor, yapi, ortam, prova, kol_sirasi, kanca, gecici_kok)
    finally:
        klasor.kapat()


def dunyalari_denetle(M, S0, plan):
    """Panellerin, provanın, tanı ve eğitim akışlarının başlangıç dünyaları birbirinden, resmî kümelerden ve önceki derslerin dünyalarından farklı mı?"""
    ak = range(1, plan["AKIS"] + 1)
    g = dict(prova=dunya_ozetleri(M, ANAHTAR["prova"], 2), tani_ppo=dunya_ozetleri(M, ANAHTAR["tani_ppo"], 1, "egitim"), genel=dunya_ozetleri(M, ANAHTAR["genel_dunya"], 1, "egitim"),
             ana_ogrenci=[hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(S0["dunya"].map)])
    for r in ak:
        g[f"panel1_{r}"], g[f"panel2_{r}"] = dunya_ozetleri(M, ANAHTAR[f"panel1_{r}"], plan["PARTI_1"]), dunya_ozetleri(M, ANAHTAR[f"panel2_{r}"], plan["PARTI_2"])
        g.update({f"{ad}_{r}": dunya_ozetleri(M, ANAHTAR[f"{ad}_{r}"], 1, "egitim") for ad in ("egitim", "ortak", "oz")})
    yeni = [k for k in g if k != "ana_ogrenci"]
    g.update({"resmi_" + ad: dunya_ozetleri(M, no, 1, "resmi") for ad, no in OLCUM_SETLERI.items()})
    g.update({f"eski_panel_{no}": dunya_ozetleri(M, no, n) for no, n in ESKI_PANEL.items()})
    g.update({f"eski_egitim_{no}": dunya_ozetleri(M, no, 1, "egitim") for no in ESKI_EGITIM})
    gorulen = {}
    for ad, v in g.items():
        for q in v:
            if q in gorulen:
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gorulen[q]}. Deney durduruldu.")
            gorulen[q] = ad
    return dict(kimlikler={k: g[k] for k in yeni}, ozet={k: dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest()) for k, v in g.items()}, cakisma=0)


ASAMA1_ISLER = ("tani/sinyal", "tani/kollar", "tani/gradyan", "tani/ezber", "tani/basamak")


def beklenen_olcumler(plan):
    return [f"tekrar/{k}" for k in OLCUM_SETLERI] + [f"p1/{r}/{k}/{q}" for r in range(1, plan["AKIS"] + 1) for k in KOLLAR for q in range(plan["PARTI_1"])] + [f"p2/{r}/{d}/{q}" for r in range(1, plan["AKIS"] + 1) for d in DURUMLAR for q in range(plan["PARTI_2"])]


def bekleyen_olcum(plan, isler):
    return sum(k not in isler for k in beklenen_olcumler(plan))


def asama1(M, X, S0, kaynak, klasor, D, kanca):
    """Ortak 32 PPO, 2.048 an ve dallar, beş 4E kolu, ayrılmış 512 an, gradyanlar ve iki kontrol. Örnekler yalnız RAM'dedir; kesintiden sonra aynı başlangıçtan yeniden kurulur ve özetle doğrulanır."""
    plan, I = M.PLAN, D.v["isler"]
    if all(k in I for k in ASAMA1_ISLER):
        return
    ara_no, p, eski, S = plan["ORTAK"] - plan["SON"], klasor.yol / "ortak_ara.npz", D.v["ortak"], None
    if p.is_file():
        duz, m, _ = arsiv_ac(p.read_bytes())
        if m["deneme"] == D.v["deneme"]:
            S, say = durumu_yukle(M, duz, True), m["say"]
    b = time.monotonic()
    if S is None:
        S, say = ortak_ilerlet(M, X, gecmis_ekle(M, S0), 0, ara_no, [], [], kanca=kanca)
        klasor.yaz("ortak_ara.npz", arsivle(S, dict(asama="ortak ara", deneme=D.v["deneme"], guncelleme=ara_no, say=say), kaynak.tohum, M))
    kanca("ortak_ara")
    t, oz, hm = [], [], []
    S, say2 = ortak_ilerlet(M, X, S, ara_no, plan["ORTAK"], t, oz, hm, kanca)
    t, hm = tampon_birlestir(M, t), {k: np.concatenate([x[k] for x in hm]) for k in hm[0]}
    say = {k: (np.array(say.get(k, 0)) + np.array(v)).tolist() for k, v in say2.items()}
    olcek = tuple(float(np.sqrt(np.mean([x[k] ** 2 for x in oz]))) for k in ("s_oyun", "s_ihtiyac"))
    kanca("genelleme")
    g, goz, uygun = genelleme_ornekleri(M, X, S, olcek)
    yeni = dict(durum=durum_ozeti(S), tampon=dict(tampon_ozetleri(t), dallar=agac_ozeti({k: hm[k] for k in ("G", "GV", "N", "adim", "olum", "ara_G", "ara_N")}), ayrilmis=None if g is None else tampon_ozetleri(g)))
    yeni = json.loads(json.dumps(yeni, sort_keys=True))
    if eski is not None and (eski["durum"] != yeni["durum"] or eski["tampon"] != yeni["tampon"]):
        yaz("  Kesintiden sonra ortak aşama bire bir yeniden üretilemedi (GPU kayan nokta farkı). Farklı örnekler birleştirilmeyecek: Aşama I baştan kuruluyor. Aşama II'nin tamamlanan işleri buna bağlı değildir.")
        D.tani_sil()
    if D.v["ortak"] is None:
        D.v["ortak"] = dict(yeni, say=say, sinyal=oz, ornek=len(t["obs"]), hedef=hedef_ozeti(M, X, t), hedef_sinama=hedef_sinamalari(M, X, t), iz_olcegi=iz_olcegi(M, X, S["par"], t), ayrilmis=dict(uygun=uygun, ozet=goz, ornek=0 if g is None else len(g["obs"])), agirlik=agirlik_id(S["par"]), adam_t=int(np.asarray(S["adam"]["t"])), adam_bas=int(np.asarray(S0["adam"]["t"])), olcek=list(olcek), sure_sn=round(time.monotonic() - b, 1))
        D.kaydet(True)
        yaz(f"  Ortak 32 PPO ve {len(t['obs'])} an hazır · dal {int(hm['adim'].sum()):,} simülasyon adımı (öğrenci geçişine eklenmez) · ayrılmış panel: {uygun} uygun an" + ("" if g is not None else ", yetersiz: ölçülemedi"))
    ozet0 = durum_ozeti(S)
    D.is_yap("tani/sinyal", lambda: sinyal_tanisi(hm, plan))
    kanca("tani_sinyal")
    D.is_yap("tani/kollar", lambda: kol_tanisi(M, X, S, t, g, kanca))
    D.kaydet(True)
    kanca("tani_gradyan")
    D.is_yap("tani/gradyan", lambda: gradyan_tanisi(M, X, S, t))
    kanca("tani_ezber")
    D.is_yap("tani/ezber", lambda: ezber_tanisi(M, X, S, t))
    if durum_ozeti(S) != ozet0:
        raise DersHatasi("Aşama I tanısı ortak durumu değiştirdi.")
    D.is_yap("tani/basamak", lambda: basamak_yaz(dict(kollar=I["tani/kollar"], gradyan=I["tani/gradyan"], hedef=D.v["ortak"]["hedef"])))
    D.kaydet(True)
    q = I["tani/basamak"]
    yaz("  Aşama I · kanıtın azaldığı basamak: " + (BASAMAK_ADI[q["kanitin_azaldigi"]] + (" (ölçülemedi)" if q["olculemedi"] else "") if q["kanitin_azaldigi"] else "hiçbiri; altı basamak da sağlandı"))


def _pilot(M, X, S0, kaynak, klasor, yapi, ortam, prova, kol_sirasi, kanca, gecici_kok):
    jax, plan, bos, bas = M.jax, M.PLAN, bos_bellek(M), time.monotonic()
    b = time.monotonic()
    if (klasor.yol / "yapilandirma.json").is_file():
        if klasor.json_oku("yapilandirma.json") != yapi:
            raise Cakisma("Deney klasöründeki yapılandırma bu kodunkiyle aynı değil.")
    else:
        klasor.json_yaz("yapilandirma.json", yapi)      # Hipotez, eşik, kural ve anahtarlar ilk ölçümden önce mühürlenir.
    D = Deney(klasor, yapi, ortam)
    I = D.v["isler"]
    D.v["prova"] = json.loads(json.dumps(dict(prova, drive_yazma_sn=round(time.monotonic() - b, 2))))
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum_sayisi']} · kayıtlı iş {len(I)} · klasör Ders4F/{klasor.yol.name} · Drive yazma ≈ {D.v['prova']['drive_yazma_sn']:.1f} sn")
    sure_olc = []

    def asama(ad):
        kaynak.denetle()
        D.asama(ad)
        kanca("asama/" + ad.split(" ")[0])
        yaz(f"  geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM en çok {vram(jax)}")

    def olc(ad, par, bellek, maske, no, parti):
        def f():
            kanca(ad)
            b, kim = time.monotonic(), agirlik_id(par)
            h, yeni = parti_olc(M, par, bellek, maske, no, parti)
            if agirlik_id(par) != kim:
                raise DersHatasi("Ölçüm sırasında ağırlık değişti.")
            if not np.asarray(bellek["dolu"]).any() and np.abs(yeni).sum() != 0:
                raise DersHatasi("Boş yuvalardan okuma yapıldı. Sonuç geçersiz.")
            panel_denetle(h, M.A["OLC_N"], ad)
            sure_olc.append(time.monotonic() - b)
            return h
        yeni_is = ad not in I
        r = D.is_yap(ad, f)
        if yeni_is:
            yaz(f"  {ad:<24} ödül {np.mean(r['odul']):6.2f} · yaşam {np.mean(r['uzunluk']):6.1f} · kalan ölçüm ≈ {bekleyen_olcum(plan, I) * float(np.mean(sure_olc)) / 60:.0f} dk")
        return r

    asama("1/4 · Kaynak doğrulaması: 3. dersin resmî iki kümesi ve dünya çakışması")
    for kume, no in OLCUM_SETLERI.items():
        olc(f"tekrar/{kume}", S0["par"], S0["bellek"], TUM_ACIK, no, None)
    D.v["tekrar"] = tekrar_denetimi(kaynak, I)
    yaz("  3. ders sonucu yeniden üretildi: " + " · ".join(f"{k} ödül {q['odul']:.2f} (ders 3: {q['ders3_odul']:.2f}), yaşam {q['yasam']:.1f} ({q['ders3_yasam']:.1f}), birebir aynı dünya {q['birebir_ayni_dunya']}" for k, q in D.v["tekrar"].items()))
    D.is_yap("dunyalar", lambda: dunyalari_denetle(M, S0, plan))

    asama("2/4 · Aşama I: 4E'de aktarım nerede kayboluyor? (salt tanı)")
    asama1(M, X, S0, kaynak, klasor, D, kanca)
    I = D.v["isler"]

    # ── Aşama II: akış akış. Aşama I'den hiçbir ağırlık gelmez; başlangıç yine 3. ders sonudur. ──
    for r in range(1, plan["AKIS"] + 1):
        asama(f"3/4 · Aşama II, akış {r}/{plan['AKIS']}: beş kol × {plan['PPO_1']} PPO → panel → {plan['PPO_2']} PPO → panel")
        S = {}
        for donem in (1, 2):
            for kol in kol_sirasi:
                ad = f"egitim/{r}/{kol}/{donem}"
                kanca(ad)
                if ad not in I:
                    q = akis_isi(M, X, S0, kaynak, klasor, D, r, kol, donem, kanca)
                    D.is_yap(ad, lambda: q)
                    D.v["sure"]["egitim"] = round(D.v["sure"].get("egitim", 0.) + q["sure_sn"], 3)
                    D.kaydet(True)
                    yaz(f"  {r}. akış {kol} · {q['guncelleme']} PPO, {q['gecis']:,} geçiş, {q['sure_sn']:.0f} sn · Adam {q['adam_t']}" + (f", yol {q['adam_t_yol']}, tahmin {q['adam_t_yard']}" if kol in KAPILI else "") + f" · dolu yuva {q['dolu_yuva']}")
                S[kol] = {k: v for k, v in akis_dosyasi(M, klasor, D, r, kol, donem).items() if k in ("par", "bellek")}
            if donem == 1 and (len({I[f"egitim/{r}/{k}/1"]["baslangic"] for k in KOLLAR}) != 1 or len({I[f"egitim/{r}/{k}/1"]["yeni_tensor"] for k in KAPILI}) != 1):
                raise DersHatasi("Aynı akışın kolları farklı başlangıçtan geldi.")
            if donem == 1:
                for q in range(plan["PARTI_1"]):
                    for kol in kol_sirasi:
                        olc(f"p1/{r}/{kol}/{q}", S[kol]["par"], S[kol]["bellek"], kol_maske(kol, yeni=1), ANAHTAR[f"panel1_{r}"], q)
                kanca(f"gecis_32_48/{r}")
        for q in range(plan["PARTI_2"]):
            for d, (kol, yol, gec, dolu) in DURUMLAR.items():
                olc(f"p2/{r}/{d}/{q}", S[kol]["par"], S[kol]["bellek"] if dolu else bos, kol_maske(kol, yeni=1, yol=yol, gecmis=gec), ANAHTAR[f"panel2_{r}"], q)
        if f"ic/{r}" not in I or f"temiz/{r}" not in I:
            kanca(f"ic/{r}")
            o, dz = ic_kullanim(M, X, r, {k: v["par"] for k, v in S.items()}, {k: v["bellek"] for k, v in S.items()}, {k: I[f"egitim/{r}/{k}/1"]["taban"] for k in TAHMINLI})
            D.is_yap(f"ic/{r}", lambda: json.loads(json.dumps(o)))
            D.is_yap(f"temiz/{r}", lambda: temiz_denetim(M, X, {k: v["par"] for k, v in S.items()}, {k: temiz_dosyasi(klasor, D, r, k) for k in KOLLAR}, dz, gecici_kok))
            D.kaydet(True)

    if bekleyen_olcum(plan, I):
        raise DersHatasi("Beklenen ölçümlerin tamamı yok. Tamamlandı işareti yazılmadı.")
    kaynak.denetle()
    D.v.update(vram=vram(jax), ana_bellek=ana_bellek(), kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz))
    asama("4/4 · Karar ve rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v, kanca)


def temiz_dosyasi(klasor, D, r, kol):
    ham, y = (klasor.yol / temiz_ad(r, kol)).read_bytes(), D.v["isler"][f"egitim/{r}/{kol}/2"]
    if hashlib.sha256(ham).hexdigest() != y["temiz_sha256"] or temiz_ac(ham)[1]["agirlik"] != y["agirlik"]:
        raise BozukKayit(f"{temiz_ad(r, kol)} kayıtlı özetle eşleşmiyor.")
    return ham


def durum_ozeti(S):
    return {k: agac_ozeti({k: S[k]}) for k in ("par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar", "gecmis")}


def panel_denetle(h, n, ad):
    """Bir ölçümün bütün alanları tam, sonlu ve kendi içinde tutarlı mı?"""
    gerek = set(OLCUM_SAYILARI) | {"odul", "basarim", "basarim_bit", "olum", "sure", "bitmedi", "lav", "uykuda_kesilen", "dunya_no", "maliyet", "uyku_en_uzun"}
    kotu = sorted(gerek - set(h)) or [k for k, v in h.items() if len(v) != n or not np.isfinite(np.asarray(v, float)).all()]
    if not kotu:
        z = np.array(h["olum"]) + np.array(h["sure"]) + np.array(h["bitmedi"])
        kotu = [k for k, m in (("uzunluk", np.array(h["uzunluk"]) >= 1), ("bölüm sonu", z == 1), ("başarım", basarim_matrisi(h).sum(1) == np.array(h["basarim"])),
                                 ("su görünürlük grupları", sum(np.array(h[f"su_adim_{g}"]) for g in SU_GRUP) == np.array(h["uzunluk"])), ("düşük su adımı", sum(np.array(h[f"su_dusuk_{g}"]) for g in SU_GRUP) == np.array(h["dusuk_su"])),
                                 ("kriz sayısı", sum(np.array(h[k]) for k in EK_SAYILAR if k.startswith("kriz_su_")) >= np.array(h["acil_su"])),
                                 ("ilk kriz", sum(np.array(h[k]) for k in EK_SAYILAR if k.startswith("kriz_ilk_")) == (sum(np.array(h[k]) for k in EK_SAYILAR if k.startswith("kriz_su_")) > 0)),
                                 ("krizde içme", sum(np.array(h[f"kriz_icme_{g}"]) for g in SU_GRUP) <= sum(np.array(h[k]) for k in EK_SAYILAR if k.startswith("kriz_su_")))) if not m.all()]
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")
    uyku_ozeti(h)


# ═════════════ 18 · Karar ve rapor: yalnız doğrulanmış durum dosyasından üretilir ═════════════
def olcum_kumesi_denetle(I, plan):
    """Beklenen ölçümler tam olarak bir kez bulunmalı: eksik veya fazla parti varsa hüküm verilmez."""
    var, bek = {k for k in I if k.split("/")[0] in ("tekrar", "p1", "p2")}, set(beklenen_olcumler(plan))
    if var != bek:
        raise BozukKayit(f"Ölçüm kümesi beklenenle aynı değil (eksik: {', '.join(sorted(bek - var)) or 'yok'}; fazla: {', '.join(sorted(var - bek)) or 'yok'}). Hüküm verilmedi.")
    gerek = {"dunyalar", *ASAMA1_ISLER, *(f"{a}/{r}" for a in ("ic", "temiz") for r in range(1, plan["AKIS"] + 1)), *(f"egitim/{r}/{k}/{d}" for r in range(1, plan["AKIS"] + 1) for k in KOLLAR for d in (1, 2))}
    if set(I) - var != gerek:
        raise BozukKayit(f"İş kümesi beklenenle aynı değil: {', '.join(sorted((set(I) - var) ^ gerek))}. Hüküm verilmedi.")


def havuz(I, on, n, dunya):
    """Partileri dünya sırasıyla birleştirir. Yinelenen, yer değiştirmiş, kısa veya bozuk parti varsa hüküm verilmez."""
    for q in range(n):
        panel_denetle(I[f"{on}/{q}"], dunya, f"{on}/{q}")
    h = birlestir(*(I[f"{on}/{q}"] for q in range(n)))
    if h["dunya_no"] != list(range(n * dunya)):
        raise BozukKayit(f"{on} panelinde yinelenen veya yer değiştirmiş dünya var. Hüküm verilmedi.")
    return h


def isaret(f, ar="ar95"):
    return "?" if f is None or f[ar] is None else "+" if f[ar][0] > 0 else "−" if f[ar][1] < 0 else "0"


# ad → (x, y): 48. güncelleme panelinde x − y
KIYAS = {"E−A": ("E", "A"), "E−C": ("E", "C"), "E−D": ("E", "D"), "C−B": ("C", "B"), "D−B": ("D", "B"), "B−A": ("B", "A"), "C−A": ("C", "A"), "D−A": ("D", "A"),
         "E açık−geçmiş kapalı": ("E", "E_gecmissiz"), "E açık−yuvalar boş": ("E", "E_yuvasiz"), "E açık−ikisi kapalı": ("E", "E_ikisiz"), "E açık−ek yol kapalı": ("E", "E_yolsuz"),
         "yuvalar boşken: E geçmiş açık−kapalı": ("E_yuvasiz", "E_ikisiz"), "yuvalar boşken: E−A": ("E_yuvasiz", "A_yuvasiz"), "A açık−yuvalar boş": ("A", "A_yuvasiz")}
ZARAR_OLCU = dict(dusuk_can="düşük can payı", olum_orani="adım başına ölüm", hareketsiz_payi="hareketsizlik", uyku_payi="uyku payı", krizde_gecen="en az bir kaynağı ≤ 3 geçen süre")
EK_ORAN = ("hasar_orani", "dusuk_su", "dusuk_besin", "dusuk_enerji", "su_krizi_toparlanma", "su_krizi_gorulmus_toparlanma")
OKUMA_ESIGI, EZBER_ESIGI, UFUK_ESIGI = .05, .5, .8      # iç durum sondasının karışık etiketi geçme payı; ezberde kalan KL payı; kısa ve 16 adımlık yön uyumu
MIMARI = dict(
    gecersiz="Teknik denetim tam değil: mimari karar verilmez.",
    hedef="Kısa karşılaştırmanın yönü ufka veya ölüm varsayımına duyarlı. Önce hedef tasarımını incele; belleği büyütme. En küçük ayırıcı deney: aynı anlarda 16 ve 32 adımlık dalları ölüm cezalı ve cezasız karşılaştırmak.",
    ezber="Sabit küçük küme bile öğrenilemiyor. Gradyanı, kırpmayı, optimize ediciyi ve katman erişimini denetle. En küçük ayırıcı deney: aynı 128 anda yalnız son katman ile bütün izinli katmanları karşılaştırmak.",
    genelleme="Ezber başarılı, eğitim anlarında kayma var, yeni dünyada gösterilmedi. Temsili, veri çeşitliliğini ve benzer gözlemlerde çelişen hedefleri araştır. En küçük ayırıcı deney: aynı bütçeyi daha çok dünyaya yayılmış anlarla kurmak.",
    geri_alma="Kayma yeni dünyada var, 16 olağan PPO sonrasında gösterilmedi. Yardımcı güncelleme ile ana öğrenmenin girişimini incele. Uyku benzeri seçici pekiştirme ancak bu durumda sonraki adaylardan biridir.",
    okunuyor_etkisiz="Önceki durumdan eski su bilgisi okunuyor, ama geçmişi kapatmanın yaşam etkisi gösterilmedi. Karar yolunu, b → V bağlantısını araştır. En küçük ayırıcı deney: aynı eğitilmiş durum üzerinde yalnız okuma bağlantısını değiştirmek.",
    okunmuyor="Önceki durum, eski su bilgisini karışık etiketten belirgin biçimde iyi taşımıyor. Görüş değişimi, hareket güncellemesi ve göreli mekânsal temsil adaylarını değerlendir. Mutlak dünya konumu verme.",
    birlikte="Geçmişin yararı yalnız 64 yuva açıkken görünüyor. Birlikte kullanım hipotezini ayrıca doğrula; bu, özgül anı konsolidasyonu kanıtı değildir.",
    ongoru_girisimi="D yararlı, E zararlı işaret verdi. Tahmin kaybının davranış öğrenmesiyle girişimini araştır. En küçük ayırıcı deney: tahmin gradyanını kapılardan kesip yalnız başlıkta bırakmak.",
    kapi_maliyeti="C yararlı işaret verdi, E göstermedi. Kapı eklemenin maliyetini tart; geçmişsiz öngörülü yolu ayrı doğrula.",
    etkilesim="(E−D)−(C−B) etkileşimi %99 aralıkta sıfırın üstünde. Tek tek katkılarla birlikte okunmalı; tek başına E'nin üstünlüğünü göstermez.",
    dogrula="Olumlu pilot. Önce farklı bir 3. ders öğrencisinden veya daha çok bağımsız akıştan tekrar et. Mimari büyütme veya terfi önerilmez.",
    belirsiz="Bulgular tek bir mimari kararı ayırmadı. Bu bir başarı sayılmaz. En küçük ayırıcı deney: aynı beş kol ve ölçütle yalnız akış sayısını artırmak.")


def birincil_hukum(u, p1, teknik):
    """Tek birincil sonuç: 48. güncelleme E−A yaşamı. Yuvarlama yoktur; eşikte sıfır pozitif veya negatif sayılmaz."""
    if any(v is not True for v in teknik.values()):
        return "GEÇERSİZ"
    sayi = [u["ortalama"], *u["akis"], *u["ar95"], *u["t95"], p1["ortalama"]]
    if not np.isfinite(np.asarray(sayi, float)).all():
        raise BozukKayit("Birincil sonuçta sonlu olmayan değer var. Hüküm verilmedi.")
    arti, eksi = sum(x > 0 for x in u["akis"]), sum(x < 0 for x in u["akis"])
    if u["ar95"][0] > 0 and u["t95"][0] > 0 and arti >= 3 and p1["ortalama"] > 0:
        return "OLUMLU PİLOT"
    return "OLUMSUZ İŞARET" if u["ar95"][1] < 0 and u["t95"][1] < 0 and eksi >= 3 else "BELİRSİZ"


def sonda_ustunlugu(ic, kol, soru="goruldu_mu", oz="m"):
    """Dört akışta dengeli doğruluk − karışık etiket. Ölçülemeyen akış sayılmaz ve sayısı verilir."""
    x = [ic[r]["sonda"][kol][soru] for r in sorted(ic)]
    y = [q[oz]["dengeli_dogruluk"] - q[oz]["karisik_etiket"] for q in x if not q.get("olculemedi")]
    return dict(akis=len(y), ortalama=float(np.mean(y)) if y else None, akislar=y)


def karar_ver(C):
    P, T, Bs = C["p2"], C["tani"], C["tani"]["basamak"]
    u, p1 = P["E−A"]["uzunluk"], C["p1"]["E−A"]["uzunluk"]
    teknik = [k for k, v in C["teknik"].items() if v is not True]
    hukum = birincil_hukum(u, p1, C["teknik"])
    od = P["E−A"]["odul"]
    odul_korundu = bool(od["ar95"][0] > -ODUL_MARJI)
    dusen = dusen_beceriler(C["beceri"])
    artan = [ad for k, ad in ZARAR_OLCU.items() if (q := C["oran"]["E−A"][k])["ortalama"] is not None and q["ortalama"] > 0]
    uyari = [ad for k, ad in ZARAR_OLCU.items() if isaret(C["oran"]["E−A"][k]) == "+"]
    zarar = bool(uyari or dusen)
    s99 = {k: isaret(q, "ar99") for k, q in C["ikincil"].items()}
    kapa = P["E açık−geçmiş kapalı"]["uzunluk"]
    S, son = T["sinyal"], str(max(C["plan"]["ARA_UFUK"]))
    v_ = lambda q: bool(q is not None and q["ar95"][0] > 0)
    olume = v_(S["GN_eksi_G"][f"G + N@{son}"][son]["N"]) != v_(S["GN_eksi_G"][f"G + N ölümsüz@{son}"][son]["N_olumsuz"])
    ufka = any(q["ayni_yon"] is not None and q["ayni_yon"] < UFUK_ESIGI for k, q in S["ufuk_yonu"].items() if k.startswith("N"))
    ez = T["ezber"]["ihtiyac"]["kalan_kl_orani"]
    oku = {k: sonda_ustunlugu(C["ic"], k) for k in ("D", "E")}
    okunuyor = None if oku["E"]["ortalama"] is None else bool(oku["E"]["ortalama"] >= OKUMA_ESIGI)
    b = Bs["basamak"]
    kural = ["gecersiz"] if teknik else [k for k, x in (
        ("dogrula", hukum == "OLUMLU PİLOT"), ("hedef", olume or ufka), ("ezber", ez is not None and ez > EZBER_ESIGI),
        ("genelleme", ez is not None and ez <= EZBER_ESIGI and b["davranis_degisiyor"]["var"] is True and b["genelleniyor"]["var"] is False),
        ("geri_alma", b["genelleniyor"]["var"] is True and b["korunuyor"]["var"] is False),
        ("okunuyor_etkisiz", okunuyor is True and isaret(kapa) != "+"), ("okunmuyor", okunuyor is False),
        ("birlikte", isaret(kapa) == "+" and isaret(P["yuvalar boşken: E geçmiş açık−kapalı"]["uzunluk"]) != "+"),
        ("ongoru_girisimi", isaret(P["D−A"]["uzunluk"]) == "+" and isaret(u) == "−"), ("kapi_maliyeti", isaret(P["C−A"]["uzunluk"]) == "+" and isaret(u) != "+"), ("etkilesim", s99["(E−D)−(C−B)"] == "+")) if x] or ["belirsiz"]
    y = []
    if teknik:
        y.append("Teknik denetim tam değil: " + ", ".join(teknik) + ". Bilimsel hüküm verilmedi.")
    y.append(f"E−A yaşam farkı {tr(u['ortalama'], 1)} adım; iki aşamalı %95 {ar_(u['ar95'])}, t(3) {ar_(u['t95'])}. Akışlar: " + " / ".join(tr(x, 1) for x in u["akis"]) + f". 32. güncelleme ortalaması {tr(p1['ortalama'], 1)}.")
    if hukum == "BELİRSİZ":
        y.append("Belirsiz sonuç, etki olmadığını veya iki kolun eşdeğer olduğunu göstermez.")
    y.append(f"E−A oyun ödülü {tr(od['ortalama'], 2)} {ar_(od['ar95'], 2)}; kayıtlı marj −0,20. " + ("Ödül bu marj içinde korundu." if odul_korundu else "Korunma gösterilemedi."))
    y.append(("ZARAR UYARISI: " + "; ".join(([f"yerleşik beceride en az 5 puan kayıp: {', '.join(dusen)}"] if dusen else []) + [f"{a} arttı (%95)" for a in uyari]) + ".") if zarar else "Kayıtlı zarar uyarısı yok" + (f"; nokta tahmininde artan ölçüler: {', '.join(artan)}." if artan else "."))
    dur = {"+": "yaşamı kısaltıyor", "−": "yaşamı uzatıyor", "0": "yaşamda belirsiz bir etki yapıyor; karar anında gerekli olduğu söylenemez", "?": "ölçülemedi"}
    k_ = [C["ic"][r]["karar"]["E"]["sifir"] for r in sorted(C["ic"])]
    k_ = [q for q in k_ if q is not None]
    y.append(f"Aynı E ağırlıklarında geçmişi kapatmak {dur[isaret(kapa)]} ({tr(kapa['ortalama'], 1)} {ar_(kapa['ar95'])})." + (f" Aynı gözlemde geçmişi sıfırlayınca en olası eylem %{tr(100 * float(np.mean([q['en_olasi_degisen'] for q in k_])), 2)} satırda değişti, ortalama KL {bil(float(np.mean([q['kl'] for q in k_])))}." if k_ else ""))
    a = Bs["kanitin_azaldigi"]
    y.append("4E tanısı: " + ("altı basamağın hepsi sağlandı; ölçülen kısa ihtiyaç yönü korunmuş görünüyor, yaşam kaybını başka bir şey açıklamalı." if a is None else f"kanıt “{BASAMAK_ADI[a]}” basamağında azaldı" + (" (ölçülemedi)." if Bs["olculemedi"] else ".")))
    ilerle = hukum == "OLUMLU PİLOT" and odul_korundu and not zarar
    return dict(hukum=hukum, isaret_ikincil99=s99, odul_korundu=odul_korundu, zarar=zarar, zarar_uyarilari=uyari, artan_olculer=artan, dusen_beceri=dusen, dusen_beceri_akis=[dusen_beceriler(x) for x in C["beceri_akis"]], hedef_duyarli=dict(olume=bool(olume), ufka=bool(ufka)), durum_okunuyor=okunuyor, sonda=oku, yorum=y, mimari_kural=kural, mimari=[MIMARI[k] for k in kural],
                ilerleme="Ana öğrenciye hiçbir koşulda otomatik aktarım yok. " + ("Bağımsız doğrulama denemesi önerilebilir." if ilerle else "İlerleme önerisi durduruldu: " + ("koruma belirsiz veya zarar uyarısı var." if hukum == "OLUMLU PİLOT" else f"hüküm {hukum}.")))


def ar_(a, n=1):
    return "[ölçülemedi]" if a is None else f"[{tr(a[0], n)}; {tr(a[1], n)}]"


def bil(x):
    """Küçük değerler bilimsel gösterimle."""
    return "ölçülemedi" if x is None else "0" if x == 0 else f"{x:.2e}".replace(".", ",")


def sonuc_kur(v, yapi):
    I, plan, n64 = v["isler"], yapi["plan"], yapi["ayar"]["OLC_N"]
    olcum_kumesi_denetle(I, plan)
    boot, O, ak = plan["BOOT"], v["ortak"], range(1, plan["AKIS"] + 1)
    P1 = {k: [havuz(I, f"p1/{r}/{k}", plan["PARTI_1"], n64) for r in ak] for k in KOLLAR}
    P2 = {d: [havuz(I, f"p2/{r}/{d}", plan["PARTI_2"], n64) for r in ak] for d in DURUMLAR}
    p2 = {ad: panel_farki(P2[x], P2[y], boot, ad == "E−A") for ad, (x, y) in KIYAS.items()}
    p1 = {f"{x}−{y}": panel_farki(P1[x], P1[y], boot, False) for x, y in ("EA", "EC", "ED", "CB", "DB", "BA", "CA", "DA")}
    etk = {}
    for ad, P in (("p1", P1), ("p2", P2)):
        h = lambda k, q: np.array([x[q] for x in P[k]], float)
        etk[ad] = {q: fark_ozeti((h("E", q) - h("D", q)) - (h("C", q) - h("B", q)), boot, 1000 if q == "odul" else 1) for q in ("uzunluk", "odul")}
    ikincil = {"E−C": p2["E−C"]["uzunluk"], "E−D": p2["E−D"]["uzunluk"], "(E−D)−(C−B)": etk["p2"]["uzunluk"], "E açık−geçmiş kapalı": p2["E açık−geçmiş kapalı"]["uzunluk"], "E açık−yuvalar boş": p2["E açık−yuvalar boş"]["uzunluk"]}
    orn = {ad: {k: oran_ozeti(P2[x], P2[y], *ORANLAR[k], boot) for k in (*ZARAR_OLCU, *EK_ORAN)} for ad, (x, y) in KIYAS.items() if ad in ("E−A", "E−C", "E−D", "E açık−geçmiş kapalı")}
    eg, adim = {f"{r}/{k}/{d}": I[f"egitim/{r}/{k}/{d}"] for r in ak for k in KOLLAR for d in (1, 2)}, yapi["ayar"]["MINI"] * yapi["ayar"]["GECIS"]
    D1, D2, gec = plan["PPO_1"], plan["PPO_2"], yapi["ayar"]["N"] * yapi["ayar"]["T"]
    kim = I["dunyalar"]["kimlikler"]
    hepsi, KT = sum((kim[k] for k in kim), []), I["tani/kollar"]
    butce = plan["SON"] * plan["ORNEK"] // plan["MB"] * plan["YGECIS"]
    teknik = dict(
        kaynak_tekrari=set(v["tekrar"]) == set(OLCUM_SETLERI), dunya_cakismasi_yok=I["dunyalar"]["cakisma"] == 0 and len(set(hepsi)) == len(hepsi),
        dunya_sayisi=all(len(set(kim[f"panel1_{r}"])) == plan["PARTI_1"] * n64 and len(set(kim[f"panel2_{r}"])) == plan["PARTI_2"] * n64 for r in ak),
        akis_ici_ortak_baslangic=all(len({eg[f"{r}/{k}/1"]["baslangic"] for k in KOLLAR}) == 1 and len({eg[f"{r}/{k}/1"]["yeni_tensor"] for k in KAPILI}) == 1 for r in ak),
        akislar_ayri=len({eg[f"{r}/A/1"]["baslangic"] for r in ak}) == plan["AKIS"] and len({eg[f"{r}/E/1"]["yeni_tensor"] for r in ak}) == plan["AKIS"],
        donemler_bagli=all(eg[f"{r}/{k}/2"]["ilk_donem_agirlik"] == eg[f"{r}/{k}/1"]["agirlik"] for r in ak for k in KOLLAR),
        guncelleme_ve_gecis=all(eg[f"{r}/{k}/{d}"]["guncelleme"] == n == len(eg[f"{r}/{k}/{d}"]["seri"]) and eg[f"{r}/{k}/{d}"]["gecis"] == n * gec for r in ak for k in KOLLAR for d, n in ((1, D1), (2, D2))),
        adam_sayaclari=all(eg[f"{r}/{k}/{d}"]["adam_t"] == O["adam_bas"] + n * adim and (k == "A" or (eg[f"{r}/{k}/{d}"]["adam_t_yol"] == n * adim and eg[f"{r}/{k}/{d}"]["adam_t_yard"] == D1 * adim)) for r in ak for k in KOLLAR for d, n in ((1, D1), (2, D1 + D2))),
        dizi_denkligi=all(x["en_buyuk_ilk_oran"] <= ORAN_TOL and x["en_buyuk_durum_farki"] <= DURUM_TOL for x in eg.values()), mimari=all(x["mimari"].startswith("mevcut" if k.split("/")[1] == "A" else "kapili") for k, x in eg.items()),
        gecmissiz_kollar_yalitik=all(q is None or q["logit_en_buyuk"] == 0 for r in ak for k in ("B", "C") for q in (I[f"ic/{r}"]["karar"][k]["sifir"], I[f"ic/{r}"]["karar"][k]["baska"])),
        temiz_surec=all(set(I[f"temiz/{r}"]) == set(KOLLAR) and max(I[f"temiz/{r}"].values()) <= TEMIZ_TOL for r in ak),
        tani_ornek=O["ornek"] == plan["SON"] * plan["ORNEK"] == KT["ornek"]["egitim"] == I["tani/sinyal"]["an"] and all(KT["egitim"][k]["guncelleme"] == butce for k in TANI_KOLLAR), tani_ayni_hedefler=O["tampon"]["B"] == O["tampon"]["D"] and O["tampon"]["C"] == O["tampon"]["E"],
        tani_ana_donus=all(x["donus"]["blok_sonu_tam_sayilar_ayni"] and x["donus"]["tek_dunya_tam_sayilar_ayni"] and x["donus"]["olay_ayrilan"] == 0 and x["donus"]["eylem_ayrilan"] <= EYLEM_SAPMA for x in O["sinyal"]))
    C = dict(deney=v["deney"], deneme=v["deneme"], kod=yapi["kod"], ortam=v["ortam"], kaynak=yapi["kaynak"], plan=plan, tekrar=v["tekrar"], prova=v["prova"], teknik=teknik, ortak=O, tani={k.split("/")[1]: I[k] for k in ASAMA1_ISLER}, tani_yeniden=v.get("tani_yeniden", 0),
             egitim=eg, p1=p1, p2=p2, etkilesim=etk, ikincil=ikincil, oran=orn, ic={str(r): I[f"ic/{r}"] for r in ak}, temiz={str(r): I[f"temiz/{r}"] for r in ak},
             ozet=dict(p1={k: olcum_ozeti(birlestir(*P1[k])) for k in KOLLAR}, p2={d: olcum_ozeti(birlestir(*P2[d])) for d in DURUMLAR}, akis={d: [dict(yasam=float(np.mean(h["uzunluk"])), odul=float(np.mean(h["odul"]))) for h in P2[d]] for d in DURUMLAR}),
             kriz={d: kriz_ozeti(birlestir(*P2[d])) for d in DURUMLAR}, uyku={d: uyku_ozeti(birlestir(*P2[d])) for d in DURUMLAR}, beceri=beceri_farki(P2["E"], P2["A"], boot), beceri_akis=[beceri_sayimi(e, a) for e, a in zip(P2["E"], P2["A"])], beceri_sayilari={d: basarim_matrisi(birlestir(*P2[d])).sum(0).tolist() for d in DURUMLAR},
             butce=dict(ogrenci_gecisi=sum(x["gecis"] for x in eg.values()), asama1_ppo_gecisi=(plan["ORTAK"] + 1 + len(TANI_KOLLAR) * plan["KALICI"]) * gec, dal_adimi=sum(x["dal_adim"] for x in O["sinyal"]) + (O["ayrilmis"]["ozet"] or {}).get("dal_adim", 0), test_adimi=int(sum(np.sum(h["uzunluk"]) for q in (P1, P2) for l in q.values() for h in l))),
             sure=v["sure"], vram=v["vram"], ana_bellek=v["ana_bellek"], oturum_sayisi=v["oturum_sayisi"], dunyalar=I["dunyalar"], kaynak_dosyalari=v["kaynak_dosyalari"])
    C["karar"] = karar_ver(C)
    return C


HARFLER = "Kollar (Aşama II): " + " · ".join(f"**{k}** {KOL_ADI[k]}" for k in KOLLAR) + "."
TANI_HARF = "Kollar (Aşama I, yeniden kurulan 4E): " + " · ".join(f"**{k}** {TANI_ADI[k][5:]}" for k in TANI_KOLLAR) + "."


def rapor_yaz(C, yapi):
    k, T, P, ak, plan = C["karar"], C["tani"], C["p2"], sorted(C["ic"]), C["plan"]
    s = []

    def tablo(bas, satir):
        s.extend(["", "| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas), *("| " + " | ".join(str(x) for x in q) + " |" for q in satir), ""])
    ya = lambda f, n=1: f"{tr(f['ortalama'], n)} {ar_(f['ar95'], n)}"
    pp = lambda x: "ölçülemedi" if x is None else f"{tr(100 * x, 3)}"
    A_ = lambda q, a="ar95", n=5: "ölçülemedi" if q is None else f"{tr(q['ortalama'], n)} {ar_(q[a], n)}"
    u, od = P["E−A"]["uzunluk"], P["E−A"]["odul"]
    B = T["basamak"]
    s += ["# Dibekgoz 006B · Ders 4F: Hangi deneyim saklanmalı, gelecek ihtiyaçlar nasıl öğrenilmeli?", "", f"**Hüküm: {k['hukum']}.** {k['ilerleme']}", "", *(f"- {x}" for x in k["yorum"]), "",
          f"Deney `{C['deney']}` · {C['ortam']['aygit']} · **ana öğrenci değişmedi** (SHA-256 başta ve sonda aynı). Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Dört akış aynı öğrenciden gelir; 1.024 dünya 1.024 bağımsız eğitim değildir. Oyun ödülü, fizik ve 17 eylem değişmedi.", "", "## İlk bakış: dört akış", ""]
    tablo(["Akış", "A yaşam", "E yaşam", "E−A yaşam", "Bu akış çıkınca ortalama", "E−A, 32. güncelleme", "E−A ödül"],
          [[r + 1, tr(C["ozet"]["akis"]["A"][r]["yasam"], 1), tr(C["ozet"]["akis"]["E"][r]["yasam"], 1), tr(u["akis"][r], 1), tr(u["birini_cikaran"][r], 1), tr(C["p1"]["E−A"]["uzunluk"]["akis"][r], 1), tr(od["akis"][r], 2)] for r in range(len(u["akis"]))]
          + [["ortalama", tr(np.mean([x["yasam"] for x in C["ozet"]["akis"]["A"]]), 1), tr(np.mean([x["yasam"] for x in C["ozet"]["akis"]["E"]]), 1), f"**{tr(u['ortalama'], 1)}**", "", tr(C["p1"]["E−A"]["uzunluk"]["ortalama"], 1), tr(od["ortalama"], 2)]])
    s += [HARFLER, "", f"E−A yaşam için üç ayrı belirsizlik: iki aşamalı bootstrap %95 {ar_(u['ar95'])} · akışlar sabitken yalnız dünyalar %95 {ar_(u['sabit95'])} · dört akış ortalamasından t(3) %95 {ar_(u['t95'])}. Dört akışla belirsizlik tahmini kırılgandır; hiçbir sonuç kesin doğrulama değildir.", "",
          "**4E'de aktarım kaybının yeri:** " + ("altı basamak da sağlandı." if B["kanitin_azaldigi"] is None else f"“{BASAMAK_ADI[B['kanitin_azaldigi']]}” basamağı" + (" ölçülemedi." if B["olculemedi"] else "nda kanıt azaldı.")), "", "**Öneri:** " + " ".join(k["mimari"]) + " 4G kendiliğinden başlamaz.", "", "## 1 · Aşama I: 4E'de aktarım nerede kayboluyor?", "",
          "Salt tanıdır. Aşama II'nin ayarını, kolunu veya başlangıcını değiştirmedi. Aşama I ağırlıkları Aşama II'ye geçmedi.", ""]
    sb = B["basamak"]
    tablo(["Basamak", "Sağlandı mı", "Ölçü"], [[BASAMAK_ADI[a], {True: "evet", False: "gösterilmedi", None: "ölçülemedi"}[q["var"]], ("KL(ihtiyaçlı, oyun) " + bil(q["olcu"])) if a == "hedef_degisiyor" else ("gradyan farkı normu " + bil(q["olcu"])) if a == "gradyan_olusuyor" else f"ortak orta katmanda E ile D farkı {bil(q['olcu'])}, aktarımdaki toplam değişim {bil(q['aktarimdaki_degisim'])}" if a == "agirlik_degisiyor" else f"anın üç adayında ihtiyaç yönlü E−D kayması {bil(q['ortalama'])} [%95 {' ; '.join(bil(x) for x in q['ar95']) if q['ar95'] else 'yok'}]"] for a, q in ((a, sb[a]) for a in BASAMAK_ADI)])
    s += ["Alternatif açıklamalar: dal çekilişinin gürültüsü, 2.048 anın sınırlı çeşitliliği, dallanan öğretmenin yuvalara erişip öğrencinin erişmemesi ve ek PPO'nun rastlantısı ayrı ayrı dışlanmadı.", "", "### Hedefin kendisi: bir çekilişte seç, ötekinde ölç", ""]
    S = T["sinyal"]
    uf = [str(x) for x in plan["ARA_UFUK"]]
    son = uf[-1]
    satir = []
    for ad in (f"G@{son}", f"N@{son}", f"N ölümsüz@{son}", f"G + N@{son}", f"G + N ölümsüz@{son}", f"N@{uf[0]}"):
        satir += [[ad, h, A_(S["secim"][ad][h]["G"]), A_(S["secim"][ad][h]["N"]), A_(S["secim"][ad][h]["N_olumsuz"]), A_(S["secim"][ad][h]["sag"])] for h in uf]
    tablo(["Seçim ölçüsü@ufuk", "Sonuç ufku", "G", "N", "N, ölüm cezası hariç", "Sağ kalma"], satir)
    s += [f"Değerler, öbür çekilişte seçilen aday eksi üç adayın ortalamasıdır. {S['an']} an, {S['akis']} dünya akışı; aralıklar akış grupludur. G: iskontolu oyun ödülü. N: iskontolu ihtiyaç ölçüsü. Ölümle biten {S['olen_dal']} dal ve onların {S['olumlu_an']} anı örnekte tutuldu; ölümsüz sütun yalnız duyarlılıktır.", ""]
    gn = S["GN_eksi_G"][f"G + N@{son}"]
    tablo(["G + N tercihi eksi yalnız G tercihi", *(f"{h} adım" for h in uf)], [[ad, *(A_(gn[h][a]) for h in uf)] for a, ad in (("G", "G"), ("N", "N toplam"), ("can", "N: can"), ("besin", "N: besin"), ("su", "N: su"), ("enerji", "N: enerji"), ("olum_payi", "N: ölüm cezası"), ("sag", "sağ kalma"))])
    c = S["cift_sayim"]
    s += [f"Tercih anların %{tr(100 * S['tercih_degisen'], 1)} kadarında değişti. Ham ödülün içindeki can payı ile N'nin can parçası: aday içi korelasyon {tr(c['G_can_ile_N_can_korelasyonu'], 2)}, RMS {bil(c['G_ici_can_payi_rms'])} ve {bil(c['N_can_rms'])} (G {bil(c['G_rms'])}, N {bil(c['N_rms'])}). Bu, can kaybının iki kanalda da sayıldığını gösterir; ağırlık buna göre ayarlanmadı.", "",
          "Aday çiftlerinin yönü kısa ufukta ve 16 adımda aynı mı: " + " · ".join(f"{a} {yz(q['ayni_yon'])} ({q['cift']} çift)" for a, q in S["ufuk_yonu"].items()) + ".", "", "### Aynı anlarda kolların izi", "", TANI_HARF, ""]
    K = T["kollar"]
    an_ad = lambda a: ("yardımcı " if a[0] == "y" else "PPO ") + a[1:]
    pn = {"egitim": "eğitim anları", "ayrilmis": "ayrılmış anlar"}
    for p in [q for q in pn if q in K["cift"]]:
        s += [f"**{pn[p].capitalize()}** ({K['ornek'][p]} an)", ""]
        tablo(["Çift", "An", "N +: olasılık farkı (puan)", "N −: (puan)", "Hedefte N + / −", "Hedefe izdüşüm", "Yön uyumu", "KL", "Ortalama logit farkı"],
              [[ad, an_ad(a), pp(q["ihtiyac_yonu"]["pozitif"]), pp(q["ihtiyac_yonu"]["negatif"]), pp(q["hedefte_ihtiyac_yonu"]["pozitif"]) + " / " + pp(q["hedefte_ihtiyac_yonu"]["negatif"]), "hedef aynı" if q["hedefe_izdusum"] is None else bil(q["hedefe_izdusum"]), yz(q["isaret_uyumu"]), bil(q["fark"]["kl"]), bil(q["fark"]["logit"])] for ad, w in ((f"{x}−{y}", K["cift"][p][f"{x}−{y}"]) for x, y in TANI_CIFT) for a, q in ((a, w[a]) for a in K["anlar"]) if a in ("y1", "y8", K["anlar"][len(plan["YARDIMCI_AN"]) - 1], "p1", K["anlar"][-1])])
        tablo(["Kol", "An", "Kendi hedefine KL", "Oyun hedefine KL", "İhtiyaçlı hedefe KL", "Yön uyumu", "Ham logit değişimi", "Geçmiş kapanınca KL"],
              [[x, an_ad(a), bil(q["kendi_hedefine_kl"]), bil(q["oyun_hedefine_kl"]), bil(q["ihtiyac_hedefine_kl"]), yz(q["isaret_uyumu"]), bil(q["ham_logit"]), "yok" if q["gecmis_kapaninca"] is None else bil(q["gecmis_kapaninca"]["kl"])] for x, w in K["kol"][p].items() for a, q in ((a, w[a]) for a in K["anlar"]) if a in ("y0", K["anlar"][len(plan["YARDIMCI_AN"]) - 1], "p1", K["anlar"][-1])])
    if "ayrilmis" not in K["cift"]:
        s += [f"Ayrılmış panel ölçülemedi: 512 uygun an gerekliydi, {C['ortak']['ayrilmis']['uygun']} bulundu.", ""]
    s += ["Yön, büyüklük, hedefe uzaklık ve genelleme ayrı sütunlardır. 'Hedefe izdüşüm' öğrenilen bilginin yüzdesi değildir. En olası hareket aynı kalırken olasılıklar değişebilir.", "", "İlk ve son olağan PPO:", ""]
    tablo(["Kol", "PPO", "İlk oran sapması", "Kırpılan", "Gradyan normu", "Adam ana / yol", "Güncelleme normu", "Yol ağırlığına oranı", "Ortak orta katmana oranı"],
          [[x, q["ppo"], bil(q["ilk_oran_sapmasi"]), yz(q["kirpilan"]), tr(q["gradyan"], 3), f"{q['adam_t']} / {q['adam_t_yol']}", bil(q["guncelleme_normu"]), bil(q["grup"]["yol"]["agirliga_orani"]), bil(q["grup"]["ortak_orta"]["agirliga_orani"])] for x, w in K["ppo"].items() for q in (w["ilk"], w["son"])])
    s += ["### Oyun hedefi ile ihtiyaçlı hedefin gradyanları", ""]
    tablo(["Yardımcı adım", "Parça", "Oyun normu", "İhtiyaçlı normu", "Fark normu", "Kosinüs", "Güncelleme / ağırlık (oyun; ihtiyaçlı)"],
          [[a, g, bil(q["oyun"]), bil(q["ihtiyac"]), bil(q["fark"]), "tanımsız" if q["kosinus"] is None else tr(q["kosinus"], 4), "; ".join("tanımsız" if x is None else bil(x) for x in (q["guncelleme_bolu_agirlik"]["oyun"], q["guncelleme_bolu_agirlik"]["ihtiyac"]))] for a in map(str, plan["GRADYAN_AN"]) for g, q in ((g, T["gradyan"][a][g]) for g in TANI_GRUP)])
    e = T["ezber"]
    s += ["Son çıkış sıfırdan başladığı için ilk adımda yolun önceki katmanlarında gradyan sıfırdır; bu kopuk yol demek değildir.", "",
          f"**Ezberleme kapasitesi** ({e['ihtiyac']['ornek']} sabit an, {e['ihtiyac']['adim']} güncelleme; genelleme ölçüsü değil): ihtiyaçlı hedefte kalan KL oranı {tr(e['ihtiyac']['kalan_kl_orani'], 3)}; ihtiyaç bileşeni adaylar arasında döndürülmüş kontrolde {tr(e['dondurulmus']['kalan_kl_orani'], 3)}.", "", "## 2 · Aşama II: seçici geçmiş ve öngörü", "", HARFLER, ""]
    tablo(["Durum (48. güncelleme)", "Yaşam", "Akışlar", "Ödül", "Başarım", "Bin adımda ölüm", "Su krizi toparlanma"],
          [[DURUM_ADI[d], tr(C["ozet"]["p2"][d]["yasam_ort"], 1), " / ".join(tr(x["yasam"], 1) for x in C["ozet"]["akis"][d]), tr(C["ozet"]["p2"][d]["odul_ort"], 2), tr(C["ozet"]["p2"][d]["basarim_ort"], 2), tr(C["ozet"]["p2"][d]["bin_geciste_olum"], 2), f"{C['kriz'][d]['su']['basari']}/{C['kriz'][d]['su']['degerlendirilen']}"] for d in DURUMLAR])
    s += ["### Önceden kayıtlı ikincil aile (ayrı %99 aralıklar)", ""]
    tablo(["Kıyas", "Yaşam farkı", "%99", "%95", "Akışlar", "İşaret (%99)"], [[ad, tr(q["ortalama"], 1), ar_(q["ar99"]), ar_(q["ar95"]), " / ".join(tr(x, 1) for x in q["akis"]), {"+": "pozitif", "−": "negatif", "0": "belirsiz", "?": "ölçülemedi"}[k["isaret_ikincil99"][ad]]] for ad, q in ((ad, C["ikincil"][ad]) for ad in IKINCIL_AILE)])
    s += ["(E−D)−(C−B): öngörünün katkısı geçmiş varken farklı mı. Pozitif olması tek başına E'nin daha iyi olduğunu göstermez. Parametre sayısı eşitliği, B ve C'nin geçmiş kullanamadığı gerçeğini değiştirmez.", "", "### Keşifsel yaşam farkları", ""]
    tablo(["Kıyas", "48. güncelleme [%95]", "Akışlar", "Ödül [%95]"], [[ad, ya(q["uzunluk"]), " / ".join(tr(x, 1) for x in q["uzunluk"]["akis"]), ya(q["odul"], 2)] for ad, q in ((ad, P[ad]) for ad in KIYAS) if ad not in ("E−A", "E−C", "E−D", "E açık−geçmiş kapalı", "E açık−yuvalar boş")])
    tablo(["Kıyas", "32. güncelleme [%95]", "Akışlar", "Ödül [%95]"], [[ad, ya(q["uzunluk"]), " / ".join(tr(x, 1) for x in q["uzunluk"]["akis"]), ya(q["odul"], 2)] for ad, q in ((ad, C["p1"][ad]) for ad in KIYAS if ad in C["p1"])])
    s += ["### Koruma ve zarar (E−A, 48. güncelleme)", ""]
    ad_ = dict(ZARAR_OLCU, hasar_orani="adım başına can kaybı", dusuk_su="düşük su payı", dusuk_besin="düşük besin payı", dusuk_enerji="düşük enerji payı", su_krizi_toparlanma="su krizinden toparlanma", su_krizi_gorulmus_toparlanma="su görüşten çıktıktan sonraki krizlerde toparlanma")
    tablo(["Ölçü", "E", "A", "Fark (puan) [%95]"], [[ad_[a], *(f"{tr(x['pay'], 0)}/{tr(x['payda'], 0)}" for x in q["ham"]), "ölçülemedi" if q["ortalama"] is None else f"{tr(100 * q['ortalama'], 3)} {ar_(None if q['ar95'] is None else [100 * x for x in q['ar95']], 3)}"] for a, q in ((a, C["oran"]["E−A"][a]) for a in ad_)])
    s += ["Yerleşik beceride en az 5 puan kayıp: " + (", ".join(k["dusen_beceri"]) or "yok") + ". Akış akış: " + " / ".join(", ".join(x) or "yok" for x in k["dusen_beceri_akis"]) + ".", ""]
    tablo(["Başarım", "E", "A", "Fark (puan) [%95]"], [[b["beceri"], f"{b['x_sayi']}/{b['n']}", f"{b['y_sayi']}/{b['n']}", f"{tr(100 * b['fark']['ortalama'], 1)} {ar_([100 * x for x in b['fark']['ar95']])}"] for b in C["beceri"]])
    tablo(["Bölüm başına, E−A", "Fark [%95]"], [[dict(basarim="başarım", yeme="yeme", icme="içme", hasar="can kaybı", demir="demir", arac="araç", zombi="yenilen zombi", iskelet="yenilen iskelet", uyku_en_uzun="en uzun uyku", uyanma_dinc="dinlenip uyanma", uyanma_bolunme="uykudan bölünerek uyanma")[a], ya(P["E−A"][a], 2)] for a in IKINCIL])
    s += ["Kaynak sıfırken ölmek, ölüm nedeninin o kaynak olduğunu göstermez.", ""]
    tablo(["Durum", "Uykuya giren dünya", "Dinlenip uyanan", "Sağ uyanan", "Uykuda ölüm", "Süre sınırı", "Ölümde su 0 / besin 0 / enerji 0"], [[DURUM_ADI[d], f"{C['uyku'][d]['giren']}/{C['uyku'][d]['dunya']}", C["uyku"][d]["dinc_uyanan"], C["uyku"][d]["sag_uyanan"], C["uyku"][d]["toplam"]["uykuda_olum"], C["ozet"]["p2"][d]["sure_dolumu"], " / ".join(yz(C["ozet"]["p2"][d][q]) for q in ("olumde_su0", "olumde_besin0", "olumde_enerji0"))] for d in DURUMLAR])
    s += ["## 3 · Hangi bilgi gerçekten kullanılıyor?", "", "### Aynı gözlemde önceki durumu değiştirmek", "", "Donuk A'nın 64 yeni dünyadaki 128 adımlık ortak dizisi; yalnız uyanık ve bölümünün ilk adımında olmayan satırlar.", ""]
    q_ = lambda q: ["ölçülemedi"] * 5 if q is None else [bil(q["logit"]), bil(q["kl"]), bil(q["toplam_degisim"]), f"%{tr(100 * q['en_olasi_degisen'], 2)}", tr(q["pay_ortanca"], 3)]
    tablo(["Akış", "Kol", "Önceki durum", "Ortalama logit farkı", "KL", "Toplam değişim", "En olası eylem değişen", "Karar payı (ortanca)", "Eşleşmeyen satır"],
          [[r, x, ad, *q_(q[a]), q["eslesmeyen"] if a == "baska" else "—"] for r in ak for x, q in [*C["ic"][r]["karar"].items(), ("E, kendi oyunu", C["ic"][r]["karar_kendi"])] for a, ad in (("sifir", "sıfır"), ("baska", "aynı andaki başka dünya"))])
    s += ["Eylemin aynı kalması 'hiç etki yok' demek değildir. B ve C'de sıfır fark beklenir ve denetlenir.", "", "### Önceki durum eski su bilgisini taşıyor mu?", "", "Su görünmezken doğrusal sonda. Dengeli doğruluk (parantezde 20 etiket karıştırmasının ortalaması). Bilginin okunabilmesi, ajanın onu kararda kullandığını göstermez.", ""]
    def sn(q, oz):
        return "ölçülemedi" if q.get("olculemedi") else f"{yz(q[oz]['dengeli_dogruluk'])} ({yz(q[oz]['karisik_etiket'])})"
    tablo(["Akış", "Kol", "Soru", "x + kısa bağlam", "yalnız m", "x + kısa + m", "Sınıf sayıları (eğitim/sınama)", "Uyarı"],
          [[r, x, ad, *(sn(q[so], oz) for oz in ("x+kısa", "m", "x+kısa+m")), ", ".join(f"{(q['yon_adlari'][int(z)] if so == 'son_yon' else ('hayır', 'evet')[int(z)])} {w['egitim']}/{w['sinama']}" for z, w in q[so]["sinif"].items()), "EKSİK SINIF" if q[so]["eksik_sinif"] else ""] for r in ak for x, q in C["ic"][r]["sonda"].items() for so, ad in (("goruldu_mu", "son 32 adımda görüldü mü"), ("son_yon", "en son hangi yönde"))])
    s += ["### Beden öngörüsü", "", "Kare hata: normalize kaynak değişiminde. 'Değişmez': değişim yok varsayımı. Sabit Brier: o kolun ilk 32 güncellemesindeki ölüm sıklığı.", ""]
    satir = []
    for r in ak:
        for yer, ad in (("beden_kendi", "kendi oyunu"), ("beden_ortak", "ortak A dizisi")):
            for x, w in C["ic"][r][yer].items():
                for h, q in ((str(h), w[str(h)]) for h in TAHMIN_UFUK):
                    f_ = lambda z: "ölçülemedi" if z is None else bil(z["hepsi"])
                    satir.append([r, x, ad, h, f_(q["kare_hata"]), f_(q["degismez_hatasi"]), bil(q["brier"]), bil(q["sabit_brier"]), f"{q['olum']}/{q['olum_payda']}", q["bilinmeyen"]])
    tablo(["Akış", "Kol", "Nerede", "Ufuk", "Kare hata", "Değişmez", "Brier", "Sabit Brier", "Ölüm / payda", "Bilinmeyen"], satir)
    s += ["Ortak dizide C ve E, A'nın politikası altındaki geleceği tahmin eder; dağılım farklıdır. Yanlış politika altında iyi tahmin oyun becerisi kanıtı değildir.", "", "### Davranış ve tahmin kaybının gradyanları (32. güncelleme, aynı salt okunur minibatch)", ""]
    tablo(["Akış", "Kol", "Parça", "Davranış normu", "Tahmin normu", "Kosinüs"], [[r, x, g, bil(q["davranis"]), bil(q["tahmin"]), "tanımsız" if q["kosinus"] is None else tr(q["kosinus"], 3)] for r in ak for x in KAPILI for g, q in ((g, C["egitim"][f"{r}/{x}/1"]["kayip_gradyan"][g]) for g in ("kapilar", "V", "P", "ana_ag"))])
    s += ["### Su krizleri", ""]
    tablo(["Durum", "Kriz türü", "Kriz", "Toparlanma / değerlendirilen", "İçilen kriz", "Ölüm", "Pencere doldu", "Sansür", "Krizsiz dünya"],
          [[DURUM_ADI[d], ad, q["kriz"], f"{q['basari']}/{q['degerlendirilen']} ({yz(q['toparlanma_orani'])})", q.get("icilen_kriz", "—"), q["olum"], q["doldu"], q["sansur"], q["krizsiz_dunya"]] for d in ("A", "C", "D", "E", "E_gecmissiz", "E_yuvasiz") for ad, q in (("bütün krizler", C["kriz"][d]["su"]), ("ilk kriz", C["kriz"][d]["su_ilk"]))])
    g_ad = {"gorunur": "su görünür", "1_8": "1–8 adım önce", "9_32": "9–32 adım önce", "33": "33+ adım önce", "hic": "hiç görülmedi"}
    tablo(["Kriz başlarken su", *(DURUM_ADI[d].split(",")[0] if d in KOLLAR else DURUM_ADI[d] for d in ("A", "E", "E_gecmissiz"))], [[g_ad[g], *(f"{C['kriz'][d]['su_grup'][g]['basari']}/{C['kriz'][d]['su_grup'][g]['degerlendirilen']} · ilk {C['kriz'][d]['su_ilk_grup'][g]['basari']}/{C['kriz'][d]['su_ilk_grup'][g]['degerlendirilen']}" for d in ("A", "E", "E_gecmissiz"))] for g in SU_GRUP])
    tablo(["Durum", "Düşük kaynakla geçen adım: can / besin / su / enerji", "En az biri düşük", "Toplam adım"], [[DURUM_ADI[d], " / ".join(str(C["kriz"][d]["adim"]["dusuk"][x]) for x in KAYNAK_ADI), C["kriz"][d]["adim"]["herhangi"], C["kriz"][d]["adim"]["toplam"]] for d in DURUMLAR])
    s += ["Kolların yarattığı kriz örnekleri farklıdır; koşullu toparlanma oranı tek başına nedensel yarar göstermez.", "", "## 4 · Öğrenmenin iç ölçüleri", ""]
    ort = lambda e, a, b=None: "—" if a not in e["seri"][0] else bil(float(np.mean([x[a] for x in e["seri"]])))
    tablo(["Akış/kol/dönem", "Gradyan", "Eski ağ", "Yol", "Tahmin başlığı", "Kırpma ölçeği (gerçek; yalnız eski ağ olsaydı)", "Kapı z", "Okuma o", "Doygun z / o", "Yol / temel logit RMS", "Dolu yuva", "Yazma", "Silme", "Tazeleme", "Etkin yuva"],
          [[a, ort(e, "gradyan"), ort(e, "gr_eski"), ort(e, "gr_yol"), ort(e, "gr_yard"), ort(e, "olcek") + "; " + ort(e, "olcek_eski"), ort(e, "kapi_z"), ort(e, "kapi_o"), ort(e, "z_doygun") + " / " + ort(e, "o_doygun"), ort(e, "katki_rms") + " / " + ort(e, "temel_rms"), e["dolu_yuva"], e["say"]["yazma"], e["say"]["silme"], e["say"]["tazeleme"], ort(e, "etkin_yuva")] for a, e in C["egitim"].items()])
    tablo(["Akış/kol", "Ufuk", "Durum hedefi", "Ölüm hedefi", "Ölüm", "Bilinmeyen", "Boş terim", "Kare hata ilk → son", "BCE ilk → son"], [[a, h, e["say"][f"ufuk{h}_durum"], e["say"][f"ufuk{h}_olum_payda"], e["say"][f"ufuk{h}_olum"], e["say"][f"ufuk{h}_bilinmeyen"], bil(float(sum(x[f"bos_terim{h}"] for x in e["seri"]))), f"{bil(e['seri'][0][f'kare{h}'])} → {bil(e['seri'][-1][f'kare{h}'])}", f"{bil(e['seri'][0][f'bce{h}'])} → {bil(e['seri'][-1][f'bce{h}'])}"] for a, e in C["egitim"].items() if a.endswith("/1") and "/A/" not in a for h in TAHMIN_UFUK])
    f = C["prova"]["A_dizi_satir_farki"]
    b = C["butce"]
    s += [f"A'nın dizi minibatch'i ile 3. dersin satır karıştıran PPO'su, aynı başlangıçtan bir güncelleme sonra: güncelleme normları {bil(f['dizi_guncelleme'])} ve {bil(f['satir_guncelleme'])}, farkları {bil(f['fark'])}, kosinüs {tr(f['kosinus'], 3)}, karar KL {bil(f['karar']['kl'])}.", "",
          "## 5 · Bütçe, denetim ve sınırlar", "", f"Öğrenci geçişi {b['ogrenci_gecisi']:,} · Aşama I PPO geçişi {b['asama1_ppo_gecisi']:,} · dal simülasyonu {b['dal_adimi']:,} · test adımı {b['test_adimi']:,}. Dal ve test adımları öğrenci geçişi değildir.".replace(",", "."), "",
          "Teknik denetimler: " + " · ".join(f"{a} {'✓' if q is True else '✗'}" for a, q in C["teknik"].items()) + ".", "",
          f"Ortam: {', '.join(f'{a} {q}' for a, q in C['ortam'].items())}. VRAM en çok {C['vram']}, ana bellek en çok {C['ana_bellek']}, oturum {C['oturum_sayisi']}. Süre (sn): " + ", ".join(f"{a} {tr(q, 0)}" for a, q in C["sure"].items()) + ".", "",
          "Resmî kümelerde 3. ders: " + " · ".join(f"{a}: ödül {tr(q['odul'])} (kayıt {tr(q['ders3_odul'])}), yaşam {tr(q['yasam'], 1)} ({tr(q['ders3_yasam'], 1)}), birebir aynı dünya {q['birebir_ayni_dunya']}" for a, q in C["tekrar"].items()) + ".", "",
          "- 4F ile 4E arasında birden çok fark var; 4F−4E tarihsel farkına nedensellik yüklenmez.", "- Tahmin, izlenen politikanın geleceğidir; seçilmemiş eylemlerin geleceği değildir.", "- Kapılı yol, tahmin hedefleri ve ihtiyaç ölçüsü araştırmacı tasarımıdır. Bilinç, içgüdü veya beyin eşdeğerliği iddiası yoktur.", "- Bağımsız bir unutma kapısı yoktur: yazma ile tutma tek kapıya bağlıdır.", "- Pilot bütçesi kalıcı bir kapasite sınırı değildir.", ""]
    return "\n".join(s)


def readme_taslak(C):
    u = C["p2"]["E−A"]["uzunluk"]
    return "\n".join(["## Ders 4F · Seçici çalışma belleği ve beden öngörüsü (taslak)", "", f"Deney `{C['deney']}`, {C['ortam']['aygit']}. Hüküm: **{C['karar']['hukum']}**.", "", f"E−A yaşam farkı {tr(u['ortalama'], 1)} adım, iki aşamalı %95 {ar_(u['ar95'])}, t(3) {ar_(u['t95'])}. Dört akış aynı öğrenciden gelir.", "", f"{C['karar']['ilerleme']}", "", "Bu taslak otomatik yayımlanmaz.", ""])


RAPOR_DOSYALARI = ("Ders4F.json", "Ders4F.md", "README_Ders4F_taslak.md")


def duzgun(x):
    """JSON gösterimi için 10 ondalık. Kararlar bundan önce, yuvarlanmamış değerlerle verilir; bu adım yalnız dosyayı bire bir yeniden üretilebilir kılar."""
    if isinstance(x, dict):
        return {k: duzgun(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [duzgun(v) for v in x]
    return round(x, 10) if isinstance(x, float) and abs(x) > 1e-4 else x


def rapor_uret(v, yapi):
    C = sonuc_kur(v, yapi)
    return C, {"Ders4F.json": json.dumps(duzgun(C), ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode(),
               "Ders4F.md": rapor_yaz(C, yapi).encode(), "README_Ders4F_taslak.md": readme_taslak(C).encode()}


def veri_dosyalari(plan):
    ak = [(r, k) for r in range(1, plan["AKIS"] + 1) for k in KOLLAR]
    return ["yapilandirma.json", "durum.json", "ortak_ara.npz"] + [akis_ad(r, k, d) for r, k in ak for d in (1, 2)] + [temiz_ad(r, k) for r, k in ak]


def raporu_bitir(klasor, kaynak, yapi, v, kanca=lambda ad: None):
    v, yapi = json.loads(json.dumps(v, sort_keys=True)), json.loads(json.dumps(yapi, sort_keys=True))     # Rapor, diskten okunan kayıtla aynı sırada üretilir.
    # Önce veri: bütün arşivler ölçümde kullanılan özetleriyle karşılaştırılır. Rapor ancak sonra yazılır.
    eksik = [a for a in veri_dosyalari(yapi["plan"]) if not (klasor.yol / a).is_file()]
    if eksik:
        raise DersHatasi("Beklenen dosyalar eksik; tamamlandı işareti yazılmadı: " + ", ".join(eksik))
    if klasor.json_oku("durum.json")["isler"] != v["isler"]:
        raise BozukKayit("Durum dosyası bellekteki sonuçla aynı değil.")
    for r in range(1, yapi["plan"]["AKIS"] + 1):
        for k in KOLLAR:
            for d in (1, 2):
                if ozet_dosya(klasor.yol / akis_ad(r, k, d)) != v["isler"][f"egitim/{r}/{k}/{d}"]["dosya_sha256"]:
                    raise BozukKayit(f"{akis_ad(r, k, d)} ölçümden sonra değişti.")
            temiz_dosyasi(klasor, SimpleNamespace(v=v), r, k)
    kanca("son_arsiv")
    C, dos = rapor_uret(v, yapi)
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    try:
        klasor.yaz("Dibekgoz_006B_Ders4F_T4.py", kendi_kodu().encode())
    except DersHatasi:
        pass
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(yapi["plan"]), *RAPOR_DOSYALARI]}, kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz)))
    goster(C, klasor)
    return C


def goster(C, klasor):
    m = (klasor.yol / "Ders4F.md").read_text("utf-8").split("\n## 1 · Aşama I")[0]
    yaz("\n" + m + f"\n… Raporun tamamı: Dibekgoz/006B/Ders4F/{klasor.yol.name}/Ders4F.md")
    yaz(f"\n✔ TAMAMLANDI · hüküm: {C['karar']['hukum']}{' · ZARAR UYARISI' if C['karar']['zarar'] else ''} · ana öğrenci ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · 4G başlatılmadı · GitHub'a gönderim yok")


def bitmis_deney(klasor, kaynak, yapi):
    """Eğitim yapmadan doğrular ve raporu gösterir. Eksik rapor sağlam veriden yeniden üretilir."""
    t = klasor.json_oku("TAMAM.json")
    kotu = [a for a, h in t["dosyalar"].items() if not (klasor.yol / a).is_file() or ozet_dosya(klasor.yol / a) != h]
    veri = [a for a in kotu if a not in RAPOR_DOSYALARI]
    if veri:
        raise BozukKayit("Bitmiş deneyin veri dosyaları eksik veya değişmiş: " + ", ".join(veri) + ". Hiçbir dosyanın üzerine yazılmadı.")
    C, dos = rapor_uret(klasor.json_oku("durum.json"), klasor.json_oku("yapilandirma.json"))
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
        yaz("Eksik veya bozuk rapor dosyaları sağlam durum kaydından yeniden üretildi: " + ", ".join(kotu))
    kaynak.denetle()
    yaz("Bu deney daha önce tamamlanmış. Bütün dosyalar doğrulandı, eğitim tekrarlanmadı.")
    goster(C, klasor)
    return C


# ═════════════ 19 · Giriş ═════════════
def basla():
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4F · hangi deneyim saklanmalı, gelecek ihtiyaçlar nasıl öğrenilmeli?")
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. Önceki derslerin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    deney, _ = kimlik_kur(AYAR, PLAN, KAYNAK)
    if not (kok / "Ders4F" / deney / "TAMAM.json").is_file():
        kurulum()
    try:
        deney_yurut(kok, AYAR, PLAN, KAYNAK, zorla=ZORLA_DEVAM, yalniz_prova=YALNIZ_PROVA)
    except KeyboardInterrupt:
        yaz("Durduruldu. Tamamlanan işler kayıtlı; aynı hücreyi çalıştırınca yalnız eksikler yapılır.")
    except DersHatasi:
        raise
    except Exception as h:
        if "RESOURCE_EXHAUSTED" in str(h):
            raise DersHatasi("GPU belleği yetmedi. Hiçbir kol küçültülmedi. Oturumu yeniden başlatıp aynı hücreyi çalıştır.") from None
        raise
    finally:
        try:
            gdrive.flush_and_unmount()
        except Exception as h:
            yaz(f"Uyarı: Drive eşitlemesi kapanışta doğrulanamadı ({type(h).__name__}).")


if __name__ == "__main__":
    try:
        temiz_surec() if os.environ.get("DIBEKGOZ_4F_TEMIZ") else basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None