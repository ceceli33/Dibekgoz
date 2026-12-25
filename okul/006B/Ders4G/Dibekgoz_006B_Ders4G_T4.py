# AkbasCore · Dibekgoz 006B · Ders 4G · Geçmişin içeriği kararı ve suya dönüşü etkiliyor mu? · Tek hücre
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.
# T4 GPU seç ve bir kez çalıştır. Kısa ön kontrol geçerse gerçek pilot aynı çalıştırmada başlar. Bu ders tanıdır: hiçbir ağırlık öğrenmez.

# ───────────── İSTEĞE BAĞLI AYARLAR (dokunmak gerekmez) ─────────────
YALNIZ_PROVA = False     # True: yalnız ön kontrolü yapar, deneyi başlatmaz.
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.
# ────────────────────────────────────────────────────────────────────

import dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import subprocess, sys, time, uuid
from pathlib import Path
from types import SimpleNamespace
import numpy as np

KOD_SURUMU = "006B-Ders4G-1.0"
KOD_OZETI = "b034c43bccf97778"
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
# 4E izi: yalnız 4F'nin ortak ileri geçişi bu adları ister; kapılı kollarda kullanılmaz.
GECMIS_KALAN, GECMIS_YENI, GECMIS_KAT = .9375, .0625, .5
# Yalnız ölçümde kullanılan su takibi ve 32 adımlık kriz penceresi. Ağa, ödüle veya örnek seçimine girmez.
KRITIK, KRIZ_PENCERE = 3, 32
SU_GRUP = ("gorunur", "1_8", "9_32", "33", "hic")
KRIZ_SONUC = ("basari", "olum", "doldu", "sansur")
KRIZ_DIGER = tuple((i, ad) for i, ad in enumerate(KAYNAK_ADI) if ad != "su")
EK_SAYILAR = (*(f"su_adim_{g}" for g in SU_GRUP), *(f"su_dusuk_{g}" for g in SU_GRUP), *(f"dusuk_{ad}" for ad in KAYNAK_ADI), "dusuk_herhangi", "dusuk_coklu", "dusuk_su_besin", "dusuk_su_enerji", "hareketsiz", "bekle", "uyanik",
              *(f"kriz_su_{g}_{s}" for g in SU_GRUP for s in KRIZ_SONUC), *(f"kriz_{ad}_{s}" for _, ad in KRIZ_DIGER for s in KRIZ_SONUC),
              *(f"kriz_ilk_{g}_{s}" for g in SU_GRUP for s in KRIZ_SONUC), *(f"kriz_icme_{g}" for g in SU_GRUP))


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


# ═════════════ 2 · Kayıt biçimi: yalnız okuma ═════════════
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


# ═════════════ 4 · 4F'nin oyunu ve ağı (JAX): yalnız ileri geçiş ve ölçüm, öğrenme işlevi yok ═════════════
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

    def dizi_calistir(p, B, maske, obs, gecici, bas):
        """Kayıtlı bir gözlem dizisini durum sıfırdan başlayarak yürütür. bas: bölümün ilk kararı."""
        bitti = jnp.concatenate([bas[1:], jnp.zeros((1, bas.shape[1]), bool)], 0)
        c = dizi_ileri(p, B, maske, obs, gecici, jnp.zeros((bas.shape[1], DURUM), jnp.float32), bitti)
        return dict(c, lp=jax.nn.log_softmax(c["logit"]))

    def tek_karar(p, B, maske, o, gc, m):
        """Aynı gözlemde, verilen önceki durumla bir karar."""
        (l, v, risk, w), ic = ag_yol(p, B, maske, o, gc, m)
        return dict(logit=l, lp=jax.nn.log_softmax(l), deger=v, risk=risk, w=w, m=ic["m"], b=ic["b"], tahmin=ic["tahmin"])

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


    ilk_par_no = 6006
    par0 = jax.tree_util.tree_map(jnp.asarray, ilk_par(ilk_par_no))
    return SimpleNamespace(
        jax=jax, jnp=jnp, env=env, P=P, A=A, eski_oku=eski_oku, oyna_k=oyna_k, guclu=guclu, doluluk=doluluk, kriz_adim=kriz_adim, kriz_bos=kriz_bos, su_yasi=su_yasi, su_blok=int(BlockType.WATER.value),
        dogur=dogur, par0=par0, sablon=lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no)), ag_tam=ag_tam, ag_yol=ag_yol, ileri=ileri, hucre=hucre, durum_bos=durum_bos, sec=sec, gecici_yap=gecici_yap,
        olc=jax.jit(olc), dizi_calistir=jax.jit(dizi_calistir), tek_karar=jax.jit(tek_karar))


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


# ═════════════ 5 · Ders 4G yapılandırması: ölçümden önce kaydedilir ═════════════
DERS = "Ders4G"
DENEY_SEMA = "dibekgoz-006b-4F-arastirma/1"               # yalnız OKUNAN 4F kayıtlarının şeması
SONUC_SEMA = "dibekgoz-006b-4G-tani/1"
ESKI_DERSLER = ("Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E", "Ders4F")     # yalnız okunur
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
DERS4F = dict(
    deney="289be4a5378d", tamam="1bd791698539d975d00fac9eb987a5a0c5ef2f5885f131155bdb4dfa51656777", json="ac1863170574f19c3ac66efbf855141c737597d59ee95c6ad85131a3788ffdcd",
    md="f3d05109a37be7fcbef26337256e82fc8b669f36019d116b288e8715bd9000cb", kod="e0b671eee9d005065665a8b32c7872446d16f7e465ecb3d4274a6c39dba9ea80",
    plan=dict(PPO_1=32, PPO_2=16), guncelleme=48, donem=2, tekrar=dict(is_="p2/1/E/0", akis=1, kol="E", parti=0),
    # 4F raporundaki başlangıç bulgusu: (satır, en olası eylemi değişen satır). Ders4F.json'dan yeniden hesaplanır.
    bulgu=dict(ortak=dict(satir=29024, sifir=157, baska=3), kendi=dict(satir=61045, sifir=604, baska=5)),
    ortam=dict(jax="0.11.1", jaxlib="0.11.1", flax="0.11.2", craftax="1.7.0", aygit="Tesla T4"))
KOLLAR = ("E", "D")                                       # E birincil, D ikincil; C yalnız yalıtım denetimidir
KOL_ADI = dict(E="kapılı geçmiş + tahmin kaybıyla öğrenmiş kopya (birincil)", D="kapılı geçmiş, tahmin kaybı olmadan öğrenmiş kopya (karşılaştırma)", C="geçmişi okumayan kol (negatif kontrol)")
KAPILI, ZAMANSAL, TAHMINLI = ("B", "C", "D", "E"), ("D", "E", "F"), ("C", "E")      # 4F tanımları
PLAN = dict(
    AKIS=4, KAL_DUNYA=256, BLOK=16, BLOK_DUNYA=128, ALICI=64, C_DUNYA=128,         # akış başına kalibrasyon dünyası; blok; blok başına dünya (ilk 64 alıcı, son 64 verici); C dünyası
    PARTI=128,                                            # sabit şekilli toplu işlem boyutu
    VERICI_KAYIT=4, VERICI_KULLANIM=4,                    # verici bölümünden en çok dört kriz; bir blokta en çok dört eşleşme
    TEKRAR=4, DAL_UFUK=32, DAL_GRUP=16,                   # çatal başına bağımsız tekrar, adım; bir GPU grubundaki alıcı
    TOK_SU=6, TOK_EN_AZ=16,                               # susuz olmayan ikincil grup: en az su; akış başına bundan az eşleşme "yetersiz" yazılır
    SONDA_C=1., SONDA_EN_AZ=10, SONDA_KARISIK=20, SONDA_GRADYAN=1e-3,
    BOOT=20000, GECERSIZ=.01, EN_AZ_ESLESME=64, EN_AZ_BLOK=8, EN_AZ_YON=5, SMD=.20)
# 4F'nin anahtarları: yalnız kayıtlı partiyi yeniden üretmek, şablon şekli ve çakışma denetimi için. 4G dünyaları bunlardan türemez.
ANAHTAR = dict({f"{ad}_{r}": 9046100 + 10 * r + i for r in range(1, 5) for i, ad in enumerate(("egitim", "yol", "panel1", "panel2", "ortak", "oz", "sonda"), 1)})
OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
ESKI_PANEL = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2, 9042011: 8, 9042012: 4, 9042029: 2, 9043011: 8, 9043012: 4, 9043029: 2, 9044011: 8, 9044021: 4, 9044022: 4, 9044023: 4, 9044049: 2,
              9045011: 8, 9045021: 4, 9045022: 4, 9045023: 4, 9045049: 2, 9046049: 2, **{ANAHTAR[f"panel1_{r}"]: 2 for r in range(1, 5)}, **{ANAHTAR[f"panel2_{r}"]: 4 for r in range(1, 5)}}
ESKI_EGITIM = (904201, 904301, 9042013, 9042014, 9043013, 9043014, 9044013, 9044031, 9044032, 9044033, 9045013, 9045031, 9045032, 9045033, 9046031, 9046032,
               *(ANAHTAR[f"{ad}_{r}"] for r in range(1, 5) for ad in ("egitim", "ortak", "oz")))
ANAHTAR_SURUMU, ANALIZ_TOHUMU = "4G-v1", 9047047
TURLER = ("dunya", "eylem", "cevre", "dal-eylem", "dal-cevre")

YONLER, YON_EYLEM = ("sol", "sağ", "yukarı", "aşağı"), (1, 2, 3, 4)      # yön numarası ^ 1 = karşıt yön; eylem = yön + 1
ESLEME_OLCUSU = ("gecikme", "yas", "can", "besin", "enerji", "uzaklik")   # maliyete giren altı skaler; su düzeyi ve gecikme dilimi zorunlu olarak aynıdır
DENGE_OLCUSU = ESLEME_OLCUSU + ("su", "gozlem_uzakligi")
OLCU_ADI = dict(gecikme="gecikme", yas="bölüm yaşı", can="can", besin="besin", enerji="enerji", uzaklik="hedef uzaklığı", su="su", gozlem_uzakligi="alıcıya gözlem uzaklığı")
KOSUL = ("K", "U", "T", "S", "O")
KOSUL_ADI = dict(K="kendi geçmişi", U="yönü uyumlu yabancı geçmiş", T="yönü ters yabancı geçmiş", S="tam sıfır", O="kalibrasyon ortalaması")
DAL_KOSUL = ("K", "U", "T", "S")
CIFTLER = (("U", "T"), ("K", "T"), ("K", "U"), ("K", "S"), ("K", "O"))
OYUN_CIFT = (("K", "T"), ("U", "T"), ("K", "U"), ("K", "S"))
# Her kriz tam olarak bir sınıfa girer; sıra önceliktir.
KRIZ_SINIF = ("gecis_olum", "gecis_sure", "uyku", "su_gorunur", "hic_gorulmedi", "eski_33", "kalan_sure", "sifir_vektor", "uygun")
SINIF_ADI = dict(gecis_olum="krizi başlatan geçişte ölüm", gecis_sure="krizi başlatan geçişte bölüm sonu", uyku="karar anında uykuda", su_gorunur="su o anda görünüyor", hic_gorulmedi="su bu bölümde hiç görülmedi",
                 eski_33="su en son 33 veya daha çok adım önce görüldü", kalan_sure="bölüm sınırına 32 adımdan az kaldı", sifir_vektor="göreli vektör sıfır", uygun="uygun")
DAL_ALAN = ("basari", "basari_adim", "olum", "olum_adim", "sonra_olum", "icti", "ilk_icme", "su_gordu", "son_hucre_gordu", "ayni_icti", "baska_icti", "belirsiz_icme", "hasar", "son_su")
SONDA_GIRDI = ("m", "temsil", "temsil+m")
MASKE_SIRASI = ("eski alarm", "eski izler", "yeni bellek", "ek yol", "önceki durum")


def kol_maske(kol, yeni=0., yol=1., gecmis=None):
    """Beş bağımsız anahtar. Geçmiş kapatılınca yol açık kalır ve şu anki girdiyi okumayı sürdürür."""
    return (1., 1., float(yeni), float(yol), float(kol in ZAMANSAL) if gecmis is None else float(gecmis))


# Toleranslar ölçümden önce sabittir ve 4F'ninkilerdir. Aynı derlenmiş çizgede aynı girdiyle fark tam sıfır olmalıdır; ayrı derlemelerde XLA'nın işlem sırası ~1e-6 fark üretir.
TOL = 1e-4          # GPU'da aynı işlemin iki derlenişi arasında (logit, m, bağımsız NumPy hesabı)
LP_TOL = 1e-3       # log olasılık: oyundaki değer ile yeniden hesap, dizi ile tek adım arasında
DURUM_TOL = 1e-3    # taşınan m: oyundaki ile yeniden hesaplanan arasında ([−1, 1] ölçeğinde)
EYLEM_SAPMA = 2     # ayrı derlenmiş bir yolun kayıtlı 64 dünyalık partiden ayrılabileceği en çok dünya (tek bir örneklenen eylem değişince o dünyanın devamı ayrılır)
SIFIR = 1e-12       # aralık sınırının sıfırdan farklı sayılması için kayan nokta payı
T3_95, T3_975 = 3.182446305284263, 4.176534846104503      # t(3), iki taraflı %95 ve %97,5

KURAL = dict(
    soru="Susuzken artık göremediği suya dönerken öğrenci geçmişinin yön içeriğinden yararlanıyor mu?",
    tani="Oyun içi tanı deneyi. PPO, yardımcı kayıp, taklit, ödül değişikliği ve yeni sinir yolu yok. Yalnız ölçüm için ayrı istatistiksel okuyucular kurulur; ajana bağlanmaz. Ağırlık, Adam ve 64 yuva değişmez.",
    kopyalar="Her akış ve kol için 4F'nin 48. güncelleme kaydı (akis{r}_{kol}_48.npz), kendi ağırlıkları, kendi 64 yuvası ve 4F'nin geç değerlendirme maskesiyle. Her bölüm kısa bağlam ve m sıfırken başlar; eğitim dünyası sürdürülmez.",
    anahtar="Kök = SHA-256('4G-v1|amaç|akis=r|blok=b|tür')'nin ilk 64 biti. Dünya, tekrar ve adım bu köke sırayla fold_in ile katılır. Kol ve müdahale koşulu anahtara girmez: aynı akışta E ve D aynı başlangıç haritalarını ve gürültüyü kullanır, davranış ayrılınca yolları ayrılır.",
    eylem="Serbest oyunda ve çatallarda 4F'nin örneklemesi: categorical(logit). En olası eylem yalnız tanıdır.",
    olay="Su > 3 iken ≤ 3'e indiren geçişten sonraki ilk karar. Uyanık, su görünmüyor, aynı bölümde en son 1–32 karar önce görünmüş, bölüm sınırına en az 32 adım var, göreli vektör sıfır değil. Alıcıdan ilk uygun karar, vericiden ilk dört uygun kriz. Seçim geleceğe bakmaz.",
    kriz_grubu="4F grubu, krizi başlatan geçişten SONRAKİ karede hesaplanır; bu, karar anının karesidir. Kriz başlamadan önceki karenin grubu ayrıca saklanır.",
    yon="Suyun son göründüğü karede Manhattan'a göre en yakın su hücresi; eşitlikte önce satır sonra sütun. Hücre yalnız ölçüm tarafında tutulur; bugünkü vektör = hücre − gerçek konum, bu yüzden engele çarpan hamle ilerleme sayılmaz. |sütun| ≥ |satır| ise yatay yön, değilse düşey. Karakterin baktığı yön kullanılmaz. En iyi rota olmayabilir.",
    esleme="Alıcı sırası sabit (dünya numarası). Vericiler aynı gecikme dilimi (1–8 / 9–32) ve aynı su düzeyinde. Maliyet = altı skalerin |fark| / kalibrasyon standart sapması ortalaması + gövde temsili h'nin kosinüs uzaklığı. Sapması sıfır olan skaler atlanır; iki sıfır normun uzaklığı 0, tek sıfır normun 1. Uyumlu ve karşıt verici iki ayrı dünyadan, toplam maliyeti en düşük çift olarak birlikte seçilir; eşitlikte dünya ve olay sırası. Bir verici dünyası blokta en çok dört eşleşmede. Eşleme sonuçlardan önce özetle kilitlenir.",
    temsil="Eşlemedeki gözlem temsili 4F gövdesi h'dir: yalnız o anki gözlemin işlevi. x kısa bağlamı ve 64 yuvanın katkısını da içerdiğinden eşlemede kullanılmaz.",
    mudahale="Yalnız ilk karara giren m_once değişir, bir kez. Harita, canlılar, beden, zaman, gözlem, kısa bağlam, 64 yuva, ağırlık ve rastgele sayılar aynıdır. Sonraki m kendiliğinden gelişir.",
    Y="Y = p(d) − p(karşı d), d alıcının son su yönü. Başlıca mekanizma ölçüsü E'de Y(U) − Y(T), yüzde puan.",
    dal="Dört tekrar × 32 adım. Aynı tekrarda bütün koşullar adım bazında aynı çevre anahtarını ve aynı eylem gürültüsünü alır. Başarı: 32 adım içinde ölmeden su > 3; aynı geçişte ölüm önceliklidir ve o geçişteki içme sayılmaz. Toparlanmadan sonraki ölüm ayrı sayılır. Ölünce dal durur.",
    hucre="Son görülen hücreden içme, içme olayının baktığı hücre gerçekten su ve o hücreyse sayılır. Doğrulanamayan içme ayrı yazılır.",
    tok="İkincil grup: su ≥ 6, uyanık, su görünmüyor, 1–32 karar önce görünmüş ilk an. Aynı eşleme, yalnız Y. Fark gözlemseldir.",
    sonda="Yalnız kalibrasyon olaylarında çok sınıflı lojistik regresyon; L2, C = 1, sınıf dengeli, sabit terim cezasız, sabit standardizasyon. Girdiler: m; temsil = 4F hücresinin m dışındaki girdisi [x, kısa bağlam]; temsil + m. Bir yönde 10'dan az örnek varsa okuyucu eksiktir. Karşılaştırma: dünya düzeyinde karıştırılmış 20 etiketin ortalaması ve %25.",
    istatistik="Tekrarlar önce olay içinde ortalanır; akış içinde eşleşmiş alıcı ortalaması; dört akış eşit ağırlıkta. 20.000 bootstrap: önce akışlar, sonra seçilen akışta bütün bloklar, geri koyarak. Boş bloklar saklanır. Paydası sıfır çekiliş geçersizdir, sayılır ve geçerli 20.000'e tamamlanır; %1'den fazlası hükmü belirsiz yapar.",
    denge="|SMD| = |ort(U) − ort(T)| / √((var U + var T)/2), akış başına, eşleşmiş alıcılarda. 0,20'yi aşan ölçü yön özgüllüğü yorumunu sınırlar ve asgari kaliteyi bozar.",
    acik="64 yuva ve kısa bağlam bütün koşullarda açıktır; sonuç bütün hipokampüs benzeri bellek hakkında hüküm değildir.",
    maske=list(MASKE_SIRASI))
HIPOTEZLER = dict(
    birincil=["E'de yön duyarlılığı: Y(U) − Y(T)", "E'de gerçek geçmişin oyun yararı: toparlanma K − T"],
    destek="Bonferroni %97,5 bootstrap ve t(3) %97,5 aralıkları aynı tarafta sıfırı dışlar ve her tek akış çıkarmasında yön korunur. Ters yöndeki güvenilir etki ayrıca işaretlenir.",
    kalite="Her E akışında ≥ 64 tam eşleşme, ≥ 8 dolu blok, her yönde ≥ 5 alıcı ve |SMD| ≤ 0,20. Sağlanmazsa ölçüler yazılır, ana hüküm BELİRSİZ. Eşik gevşetilmez; asgari kalite güç garantisi değildir.",
    yorum=["Y pozitif, oyun belirsiz: yalnız yön duyarlılığı.", "Oyun pozitif, Y belirsiz: özgül yön mekanizması açık.", "İkisi pozitif: U−T toparlanma ve K−U'ya bakılır; U−T desteği yoksa ortak mekanizma ileri sürülmez.", "İkincil ölçüler ana hükmü kurtaramaz.", "Sıfırı kapsayan aralık yokluk kanıtı değildir."],
    D_E="D ile E doğal olarak farklı krizlere girer. Koşullu oran farkından tahmin kaybının nedensel etkisi çıkarılmaz.",
    sinir="Dört akış aynı ana öğrenciden türedi. Hiçbir sonuç otomatik terfi, konsolidasyon, yeni mimari veya 4H başlatmaz.")


def kok_ozeti(amac, akis, blok, tur):
    """Kararlı metin kodlaması → 64 bit. Python'un hash() işlevi kullanılmaz."""
    if tur not in TURLER or "|" in amac:
        raise DersHatasi("Bilinmeyen anahtar türü.")
    return hashlib.sha256(f"{ANAHTAR_SURUMU}|{amac}|akis={int(akis)}|blok={int(blok)}|{tur}".encode()).digest()[:8]


def isler_listesi(plan):
    """(amaç, akış, blok, dünya sayısı). Kol anahtara girmez."""
    y = [("deneme", 0, 0, plan["BLOK_DUNYA"])]
    for r in range(1, plan["AKIS"] + 1):
        y += [("kalibrasyon", r, 0, plan["KAL_DUNYA"]), ("yalitim", r, 0, plan["C_DUNYA"])] + [("blok", r, b, plan["BLOK_DUNYA"]) for b in range(plan["BLOK"])]
    return y


def anahtar_plani(plan):
    """Bütün kök anahtarlar; ikisi aynıysa veya eski derslerin PRNGKey(tohum) biçimine düşerse deney başlamaz."""
    y = {}
    for amac, r, b, _ in isler_listesi(plan):
        for tur in TURLER:
            h = kok_ozeti(amac, r, b, tur).hex()
            if h in y or h.startswith("00000000"):
                raise DersHatasi(f"Anahtar çakışması: {amac}/{r}/{b}/{tur} ile {y.get(h, 'eski tohum alanı')}.")
            y[h] = f"{amac}/{r}/{b}/{tur}"
    return y


def kimlik_kur(A, plan, kaynak, ders4f):
    y = dict(sema=SONUC_SEMA, kaynak=kaynak, ders4f=ders4f, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, kural=KURAL, hipotezler=HIPOTEZLER, kollar=KOL_ADI,
             anahtar=dict(surum=ANAHTAR_SURUMU, turler=list(TURLER), analiz=ANALIZ_TOHUMU, plan_sha256=hashlib.sha256(json.dumps(anahtar_plani(plan), sort_keys=True).encode()).hexdigest()),
             eski_paneller={str(k): v for k, v in ESKI_PANEL.items()}, eski_egitim=list(ESKI_EGITIM), kosul=KOSUL_ADI, ciftler=[list(c) for c in CIFTLER], oyun_ciftleri=[list(c) for c in OYUN_CIFT], esleme=list(ESLEME_OLCUSU), denge=list(DENGE_OLCUSU), sinif=list(KRIZ_SINIF),
             yonler=dict(zip(YONLER, YON_EYLEM)), dal_alan=list(DAL_ALAN), esikler=dict(KRITIK=KRITIK, KRIZ_PENCERE=KRIZ_PENCERE, TOL=TOL, LP_TOL=LP_TOL, DURUM_TOL=DURUM_TOL, EYLEM_SAPMA=EYLEM_SAPMA, SIFIR=SIFIR, T3=[T3_95, T3_975]))
    y = json.loads(json.dumps(y, sort_keys=True, ensure_ascii=False))
    return hashlib.sha256(json.dumps(y, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12], y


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
        self.yol4f = self.kok / "Ders4F" / ders4f["deney"]
        self.iz, self.eski_iz = self.izle(), self.eski_izle()
        self.ana_ogrenci(kaynak, A)
        self.ders4f_dogrula()

    def _oku(self, yol, beklenen, ne):
        yol = Path(yol)
        if not yol.is_file():
            raise BozukKayit(f"{yol} bulunamadı ({ne}). Doğru Drive hesabını bağla. Rastgele başlangıç veya yeniden eğitim yapılmadı.")
        ham = yol.read_bytes()
        if hashlib.sha256(ham).hexdigest() != beklenen:
            raise BozukKayit(f"{yol.name} beklenen SHA-256 değerini taşımıyor ({ne}). Deney başlatılmadı, dosyaya dokunulmadı.")
        return ham

    def ana_ogrenci(self, kaynak, A):
        ham = self._oku(self.kok / "ders_0003.npz", kaynak["npz"], "3. ders sonu öğrencisi")
        self._oku(self.kok / "son.npz", kaynak["npz"], "ana kayıt; farklıysa yeni veya çelişen bir öğrenci olabilir")
        duz, m, self.tohum = ac(ham)
        D = m["ders"]
        kim = agirlik_id({k[4:]: v for k, v in duz.items() if k.startswith("par/")})
        olcu = dict(ders=D["no"], durum=D["durum"], agirlik=kim, meta_agirlik=m["son_agirlik"], guncelleme=m["toplam"]["guncelleme"], gecis=m["toplam"]["gecis"], adam=int(duz["adam/t"]),
                    parametre=int(sum(v.size for k, v in duz.items() if k.startswith("par/"))))
        bek = dict(ders=kaynak["ders"], durum="bitti", agirlik=kaynak["agirlik"], meta_agirlik=kaynak["agirlik"], guncelleme=kaynak["guncelleme"], gecis=kaynak["gecis"], adam=kaynak["adam"], parametre=kaynak["parametre"])
        yanlis = [k for k in bek if olcu[k] != bek[k]] + ([] if m["ayar"] == A else ["ayar"]) + [k for k, v in duz.items() if v.dtype.kind == "f" and not np.isfinite(v).all()]
        if yanlis:
            raise BozukKayit("Kaynak öğrenci beklenen 3. ders sonu değil: " + ", ".join(yanlis) + ". Deney başlatılmadı.")
        self.olcu = olcu

    def ders4f_dogrula(self):
        b, d = self.bek4f, self.yol4f
        z = json.loads(self._oku(d / "TAMAM.json", b["tamam"], "4F tamamlandı kaydı").decode("utf-8"))
        if hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"]:
            raise BozukKayit("4F TAMAM.json iç zarfının sağlama toplamı uyuşmuyor.")
        self.dosyalar = z["veri"]["dosyalar"]
        if z["veri"]["deney"] != b["deney"] or self.dosyalar.get("Ders4F.json") != b["json"] or self.dosyalar.get("Ders4F.md") != b["md"]:
            raise BozukKayit("4F TAMAM.json beklenen deneye ait değil.")
        self.rapor = json.loads(self._oku(d / "Ders4F.json", b["json"], "4F sonuç dosyası").decode("utf-8"))
        self._oku(d / "Ders4F.md", b["md"], "4F raporu")
        self._oku(d / "Dibekgoz_006B_Ders4F_T4.py", b["kod"], "4F'nin yürüyen kaynağı; teslim edilen dosyayla aynı olmalı")
        z = json.loads(self._oku(d / "durum.json", self.dosyalar.get("durum.json"), "4F ölçüm kayıtları").decode("utf-8"))
        if hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"]:
            raise BozukKayit("4F durum.json iç zarfının sağlama toplamı uyuşmuyor.")
        self.durum4f = z["veri"]
        self.bulgu = baslangic_bulgusu(self.rapor)
        if self.bulgu != b["bulgu"]:
            raise BozukKayit(f"4F başlangıç bulgusu Ders4F.json'dan yeniden üretilemedi: {self.bulgu}")

    def kopya(self, M, r, kol):
        """4F'nin 48. güncelleme kaydı. Yalnız ağırlık ve 64 yuva döner; eğitim dünyası, kısa bağlam ve m kullanılmaz."""
        ad, b = f"akis{r}_{kol}_{self.bek4f['guncelleme']}.npz", self.bek4f
        if ad not in self.dosyalar:
            raise BozukKayit(f"{ad} 4F TAMAM.json listesinde yok: {r}. akışın {kol} kopyası yüklenemedi. Rastgele başlangıç yapılmadı.")
        ham, y = self._oku(self.yol4f / ad, self.dosyalar[ad], f"{r}. akışın {kol} kopyası"), self.durum4f["isler"][f"egitim/{r}/{kol}/{b['donem']}"]
        S, m = akis_yukle(M, ham, kol, dict(is_=f"{r}/{kol}/{b['donem']}", deneme=self.durum4f["deneme"], deney=b["deney"], guncelleme=b["guncelleme"]))
        kim = agirlik_id(S["par"])
        if kim != y["agirlik"] or int(np.asarray(S["bellek"]["dolu"]).sum()) != y["dolu_yuva"] or (kol in KAPILI) != (KAPI_ISARET in S["par"]):
            raise BozukKayit(f"{ad} içeriği 4F kaydıyla aynı değil.")
        return dict(par=S["par"], bellek=S["bellek"], agirlik=kim, bellek_ozeti=agac_ozeti(S["bellek"]), dolu_yuva=int(y["dolu_yuva"]), dosya=ad, kol=kol, akis=r)

    def izle(self):
        return {p.name: ozet_dosya(p) for p in sorted(self.kok.glob("*")) if p.is_file() and p.suffix in (".npz", ".json") and p.name.startswith(("son", "onceki", "ders_"))}

    def eski_izle(self):
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in ESKI_DERSLER for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self):
        if self.izle() != self.iz or self.eski_izle() != self.eski_iz:
            raise Cakisma("Drive'daki ana kayıt, ders arşivleri veya 4A–4F klasörleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


def baslangic_bulgusu(rapor):
    """Ders4F.json · ic → akış → karar → E ve karar_kendi: n ve round(n × en_olasi_degisen) toplamları."""
    def topla_(oku):
        q = {m: [oku(rapor["ic"][r])[m] for r in sorted(rapor["ic"])] for m in ("sifir", "baska")}
        n = {m: sum(x["n"] for x in v) for m, v in q.items()}
        if n["sifir"] != n["baska"]:
            raise BozukKayit("4F karar testinin satır sayıları beklenenden farklı.")
        return dict(satir=n["sifir"], **{m: sum(round(x["n"] * x["en_olasi_degisen"]) for x in v) for m, v in q.items()})
    return dict(ortak=topla_(lambda x: x["karar"]["E"]), kendi=topla_(lambda x: x["karar_kendi"]))


def arsiv_ac(ham):
    return ac(ham, DENEY_SEMA)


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


# ═════════════ 7 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900


class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4G/<deney>/ altına gider."""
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


# ═════════════ 8 · 4F'nin ölçümü: kayıtlı sonucu yeniden üretmek için ═════════════
OLCUM_SAYILARI = (
    "uzunluk", "yeme", "icme", "hasar", "dinlenme", "hasar_ihtiyac", "hasar_yaratik", "hasar_uykuda", "uyku", "susuz", "ac", "yorgun",
    "su_kritik_gorunur", "su_kritik_gorulmus", "su_kritik_hic", "besin_kritik_gorunur", "besin_kritik_gorulmus", "besin_kritik_hic",
    "acil_su", "acil_su_cozulen", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "iskelet",
    "olum_susuz", "olum_ac", "olum_yorgun", "olum_son_ihtiyac", "olum_son_yaratik", "olum_son_ikisi", "olum_su_gorulmus",
    "uyku_firsati", "uykuya_giris", "uykuda_olum", "uyanma_dinc", "uyanma_bolunme") + EK_SAYILAR


log_yumusak = lambda x: x - x.max(-1, keepdims=True) - np.log(np.exp(x - x.max(-1, keepdims=True)).sum(-1, keepdims=True))
merkezli = lambda x: x - x.mean(-1, keepdims=True)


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


# ═════════════ 9 · 4G ölçüm araçları: olay toplama, ilk karar, çatal (JAX) ═════════════
SATIR_KOLON = np.stack(np.meshgrid(np.arange(7) - 3, np.arange(9) - 4, indexing="ij"), -1).reshape(63, 2).astype(np.int32)       # oyuncu 7×9 görüşün ortasında
SU_SIRASI = (np.abs(SATIR_KOLON).sum(1) * 1000 + np.arange(63)).astype(np.int32)                                                 # Manhattan, sonra satır, sonra sütun


def arac_kur(M):
    """Hepsi yalnız okur: p, B ve verilen durum değişmez. Oyun adımı ve ağ 4F'nin işlevleridir."""
    from craftax.craftax_classic.constants import Action, DIRECTIONS, BlockType
    from craftax.craftax_classic.game_logic import is_position_in_bounds_not_in_wall_not_in_mob_not_in_lava as yurunur
    jax, jnp, A, PL = M.jax, M.jnp, M.A, M.PLAN
    lax, sec, H, KS = jax.lax, M.sec, PL["DAL_UFUK"], PL["VERICI_KAYIT"]
    if [Action.LEFT.value, Action.RIGHT.value, Action.UP.value, Action.DOWN.value] != list(YON_EYLEM) or np.asarray(DIRECTIONS)[list(YON_EYLEM)].tolist() != [[0, -1], [0, 1], [-1, 0], [1, 0]]:
        raise DersHatasi("Craftax'ın yön eylemleri beklenenden farklı.")
    ADIM_VEK, izgara, sira = jnp.asarray(np.array([[0, 0], [0, -1], [0, 1], [-1, 0], [1, 0]], np.int32)), jnp.asarray(SATIR_KOLON), jnp.asarray(SU_SIRASI)
    f32, i32 = jnp.float32, jnp.int32
    maske = lambda kol, **k: jnp.array(kol_maske(kol, yeni=1, **k), f32)
    kok = lambda amac, r, b, tur: jnp.asarray(np.frombuffer(kok_ozeti(amac, r, b, tur), ">u4").astype(np.uint32))
    kat = lambda k, no: jax.vmap(lambda n: jax.random.fold_in(k, n))(no)                     # tek kök, çok numara
    kat2 = lambda ks, no: jax.vmap(jax.random.fold_in)(ks, no)                               # anahtar başına bir numara

    def su_gor(o):
        """Gözlemde su var mı ve en yakın su hücresinin oyuncuya göre (satır, sütun) sapması."""
        su = o[:, :1323].reshape(-1, 63, 21)[..., M.su_blok] > 0
        return su.any(1), izgara[(-jnp.where(su, sira[None], 10 ** 9)).argmax(1)]

    def yon_bul(v):
        """0 sol, 1 sağ, 2 yukarı, 3 aşağı, −1 sıfır vektör. Eşit eksende yatay."""
        r, c = v[:, 0], v[:, 1]
        yatay = jnp.abs(c) >= jnp.abs(r)
        return jnp.where((r == 0) & (c == 0), -1, jnp.where(yatay, jnp.where(c < 0, 0, 1), jnp.where(r < 0, 2, 3)))

    def olay_sinifi(uyku, grup, kalan, yon):
        """KRIZ_SINIF sırası; ilk uyan geçerlidir. Karar anında bilinen değerlerdir."""
        s = KRIZ_SINIF.index
        return jnp.where(uyku, s("uyku"), jnp.where(grup == 0, s("su_gorunur"), jnp.where(grup == 4, s("hic_gorulmedi"), jnp.where(grup == 3, s("eski_33"),
               jnp.where(kalan < H, s("kalan_sure"), jnp.where(yon < 0, s("sifir_vektor"), s("uygun")))))))

    def takip_bos(n):
        z = jnp.zeros(n, i32)
        return dict(yas=z - 1, hucre=jnp.zeros((n, 2), i32))

    def takip(q, o, d):
        """Yalnız ölçüm tarafı: suyun son görüldüğü kare, hücresi ve bugünkü gerçek göreli vektör. Ağa girmez."""
        gor, sap = su_gor(o)
        yas, grup = M.su_yasi(q["yas"], gor)
        hucre = jnp.where(gor[:, None], d.player_position + sap, q["hucre"])
        vek = hucre - d.player_position
        return dict(yas=yas, hucre=hucre), dict(gor=gor, yas=yas, grup=grup, hucre=hucre, vek=vek, yon=yon_bul(vek))

    def adim(p, B, mk, d, o, gc, m, ka, kc):
        """Bir karar ve bir gerçek geçiş. ka, kc: dünya başına eylem ve çevre anahtarı."""
        cik, ic, m1 = M.ileri(p, B, mk, o, gc, m)
        a = jax.vmap(jax.random.categorical)(ka, cik[0]).astype(i32)
        o2, d2, x = M.oyna_k(kc, d, o, a, a.shape[0])
        return a, cik[0], o2, d2, x, M.gecici_yap(a, x["fark"]), m1

    AN_ALAN = ("t", "yas", "grup_once", "yon", "can", "besin", "su", "enerji")

    def an_bos(n, k, taban):
        z = lambda *b, t=f32: jnp.zeros((n, k) + b, t)
        return dict(obs=z(1345), gecici=z(21), m=z(*taban.shape[1:]), logit=z(17), hucre=z(2, t=i32), vek=z(2, t=i32), **{q: z(t=i32) for q in AN_ALAN})

    def an_yaz(k, yer, x):
        """yer[n, K]: hangi dünyanın hangi yuvasına yazılacağı."""
        return {q: jnp.where(yer.reshape(yer.shape + (1,) * (k[q].ndim - 2)), x[q][:, None], k[q]) for q in k}

    def topla_(p, B, mk, o, d, cek):
        """Donuk kopyanın yeni dünyalarda tek bölümü. Her krizin ilk karar anı sınıflandırılır; uygun olanların eylemden ÖNCEKİ hâli saklanır.
        cek(t, logit) → (eylem, çevre anahtarları). Seçim yalnız o ana kadarki bilgiyi kullanır."""
        n = o.shape[0]
        m0 = M.durum_bos(p, n)
        sf = jnp.zeros(n, i32)
        c0 = dict(t=jnp.zeros((), i32), d=d, o=o, gc=jnp.zeros((n, 21), f32), m=m0, canli=jnp.ones(n, bool), q=takip_bos(n), taze=jnp.zeros(n, bool), grup_once=sf, grup4f=sf,
                  sinif=jnp.zeros((n, len(KRIZ_SINIF)), i32), grup_say=jnp.zeros((n, len(SU_GRUP)), i32), uygun=sf, ayrik=sf, olay=an_bos(n, KS, m0), durum=d, tok=an_bos(n, 1, m0), tok_var=jnp.zeros(n, bool),
                  uzunluk=sf, olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), odul=jnp.zeros(n, f32), icme=sf)

        def don(c):
            t, d, o, canli = c["t"], c["d"], c["o"], c["canli"]
            q, k = takip(c["q"], o, d)
            cik, ic, m1 = M.ileri(p, B, mk, o, c["gc"], c["m"])
            taze = c["taze"] & canli
            sinif = olay_sinifi(d.is_sleeping, k["grup"], A["OLC_T"] - t, k["yon"])
            uygun = taze & (sinif == KRIZ_SINIF.index("uygun"))
            an = dict(obs=o, gecici=c["gc"], m=c["m"], logit=cik[0], hucre=k["hucre"], vek=k["vek"], t=jnp.full(n, t, i32), yas=k["yas"], grup_once=c["grup_once"], yon=k["yon"],
                      can=d.player_health, besin=d.player_food, su=d.player_drink, enerji=d.player_energy)
            tok = canli & ~c["tok_var"] & ~d.is_sleeping & (d.player_drink >= PL["TOK_SU"]) & ((k["grup"] == 1) | (k["grup"] == 2)) & (k["yon"] >= 0)
            a, kc = cek(t, cik[0])
            o2, d2, x = M.oyna_k(kc, d, o, a, n)
            bas = canli & (d.player_drink > KRITIK) & (d2.player_drink <= KRITIK)
            g4 = M.su_yasi(k["yas"], su_gor(o2)[0])[1]                       # 4F'nin kriz grubu: geçişten sonraki kare
            tek = lambda i, v: jax.nn.one_hot(i, v, dtype=i32)
            say = c["sinif"] + tek(sinif, len(KRIZ_SINIF)) * taze[:, None] + tek(sf, len(KRIZ_SINIF)) * (bas & x["olum"])[:, None] + tek(sf + 1, len(KRIZ_SINIF)) * (bas & x["bitti"] & ~x["olum"])[:, None]
            ck = canli.astype(i32)
            gc2 = M.gecici_yap(a, x["fark"])
            o3, d3, gc3, m3 = sec(canli, (o2, d2, gc2, m1), (o, d, c["gc"], c["m"]))
            return dict(t=t + 1, d=d3, o=o3, gc=gc3, m=m3, canli=canli & ~x["bitti"], q=sec(canli, q, c["q"]), taze=bas & ~x["bitti"], grup_once=jnp.where(canli, k["grup"], c["grup_once"]), grup4f=jnp.where(canli, g4, c["grup4f"]),
                        sinif=say, grup_say=c["grup_say"] + tek(g4, len(SU_GRUP)) * bas[:, None], uygun=c["uygun"] + uygun, ayrik=c["ayrik"] + (taze & (c["grup4f"] != k["grup"])),
                        olay=an_yaz(c["olay"], uygun[:, None] & (c["uygun"][:, None] == jnp.arange(KS)[None]), an), durum=sec(uygun & (c["uygun"] == 0), d, c["durum"]),
                        tok=an_yaz(c["tok"], tok[:, None], an), tok_var=c["tok_var"] | tok, uzunluk=c["uzunluk"] + ck, olum=c["olum"] | (canli & x["olum"]), sure=c["sure"] | (canli & x["sure"]),
                        odul=c["odul"] + x["odul"] * ck, icme=c["icme"] + x["icme"] * ck)
        c = lax.while_loop(lambda c: (c["t"] < A["OLC_T"]) & c["canli"].any(), don, c0)
        acik = c["taze"] & c["canli"]                                      # son geçişte başlayan krizin karar anı bölüm sınırının dışındadır
        c["sinif"] = c["sinif"] + jax.nn.one_hot(jnp.full(n, KRIZ_SINIF.index("kalan_sure")), len(KRIZ_SINIF), dtype=i32) * acik[:, None]
        return dict({k: c[k] for k in ("sinif", "grup_say", "uygun", "ayrik", "olay", "durum", "tok", "tok_var", "uzunluk", "olum", "sure", "odul", "icme")}, bitmedi=c["canli"])

    def baslat(kd, no):
        o, s = jax.vmap(M.env.reset, in_axes=(0, None))(kat(kd, no), M.P)
        return o, M.guclu(s)

    def topla(p, B, mk, o, d, ke, kc, no):
        """4G anahtarları: kök → dünya → adım."""
        de, dc = kat(ke, no), kat(kc, no)

        def cek(t, logit):
            tt = jnp.full(no.shape[0], t, i32)
            return jax.vmap(jax.random.categorical)(kat2(de, tt), logit).astype(i32), kat2(dc, tt)
        return topla_(p, B, mk, o, d, cek)

    def topla_4f(p, B, mk, anahtar):
        """Aynı toplayıcı, 4F ölçümünün kendi dünya ve eylem anahtar sırasıyla: kayıtlı partiyi yeniden üretmek içindir."""
        kd, ka = jax.random.split(anahtar)
        o, d = M.dogur(kd, A["OLC_N"])

        def cek(t, logit):
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))
            return jax.random.categorical(k1, logit).astype(i32), jax.random.split(k2, A["OLC_N"])
        return topla_(p, B, mk, o, d, cek)

    def iz(p, B, mk, o, d, ke, kc, no, adimlar):
        """Ölçüm döngüsündeki ilk adımların girdileri ve kararları: yol denkliği denetimi için, yalnız RAM."""
        de, dc, n = kat(ke, no), kat(kc, no), no.shape[0]

        def f(c, t):
            d, o, gc, m, canli = c
            tt = jnp.full(n, t, i32)
            a, l, o2, d2, x, gc2, m2 = adim(p, B, mk, d, o, gc, m, kat2(de, tt), kat2(dc, tt))
            y = dict(obs=o, gecici=gc, m=m, logit=l, m2=m2, a=a, canli=canli)
            return sec(canli, (d2, o2, gc2, m2), (d, o, gc, m)) + (canli & ~x["bitti"],), y
        return lax.scan(f, (d, o, jnp.zeros((n, 21), f32), M.durum_bos(p, n), jnp.ones(n, bool)), adimlar)[1]

    def dallan(p, B, mk, d, o, gc, ms, hucre, no, ke, kc):
        """Aynı andan çatal. ms[G, C, ·]: ilk karara giren m. Koşul anahtara girmez; aynı tekrarda bütün koşullar aynı çevre anahtarını ve eylem gürültüsünü alır.
        Dönüş: DAL_ALAN alanları [G, C, R], ilk kararın logitleri ve ilk m güncellemesi."""
        G, C, R = ms.shape[0], ms.shape[1], PL["TEKRAR"]
        n = G * C * R
        yay = lambda x: jnp.broadcast_to(x[:, None], (G, C * R) + x.shape[1:]).reshape((n,) + x.shape[1:])
        tek = lambda k: jax.vmap(lambda a: jax.vmap(lambda r: jax.random.fold_in(a, r))(jnp.arange(R, dtype=i32)))(kat(k, no))        # [G, R, 2]
        kes = lambda k: jnp.broadcast_to(tek(k)[:, None], (G, C, R, 2)).reshape(n, 2)
        de, dc, hc, sat = kes(ke), kes(kc), yay(hucre), jnp.arange(n)
        m0 = jnp.broadcast_to(ms[:, :, None], (G, C, R) + ms.shape[2:]).reshape((n,) + ms.shape[2:])
        z, h = jnp.zeros(n, i32), jnp.zeros(n, bool)
        e0 = dict(basari=h, basari_adim=z - 1, olum=h, olum_adim=z - 1, sonra_olum=h, icti=h, ilk_icme=z - 1, su_gordu=h, son_hucre_gordu=h, ayni_icti=h, baska_icti=h, belirsiz_icme=h, hasar=z, son_su=z)

        def f(c, t):
            d, o, gc, m, canli, e = c
            tt = jnp.full(n, t, i32)
            a, l, o2, d2, x, gc2, m2 = adim(p, B, mk, d, o, gc, m, kat2(de, tt), kat2(dc, tt))
            ol = canli & x["olum"]
            sag = canli & ~x["bitti"]
            kurtul = sag & (d2.player_drink > KRITIK) & ~e["basari"]
            icti = sag & x["icme"]
            hedef = d.player_position + ADIM_VEK[d.player_direction]
            suda = (a == Action.DO.value) & ~d.is_sleeping & (d.map[sat, hedef[:, 0], hedef[:, 1]] == BlockType.WATER.value)
            ayni = (hedef == hc).all(1)
            uz = jnp.abs(hc - d2.player_position)
            yakin = (uz[:, 0] <= 3) & (uz[:, 1] <= 4) & (d2.map[sat, hc[:, 0], hc[:, 1]] == BlockType.WATER.value)
            ilk = lambda once, olay: jnp.where((once < 0) & olay, t + 1, once)
            e = dict(basari=e["basari"] | kurtul, basari_adim=ilk(e["basari_adim"], kurtul), olum=e["olum"] | ol, olum_adim=ilk(e["olum_adim"], ol), sonra_olum=e["sonra_olum"] | (ol & e["basari"]),
                     icti=e["icti"] | icti, ilk_icme=ilk(e["ilk_icme"], icti), su_gordu=e["su_gordu"] | (sag & su_gor(o2)[0]), son_hucre_gordu=e["son_hucre_gordu"] | (sag & yakin),
                     ayni_icti=e["ayni_icti"] | (icti & suda & ayni), baska_icti=e["baska_icti"] | (icti & suda & ~ayni), belirsiz_icme=e["belirsiz_icme"] | (icti & ~suda),
                     hasar=e["hasar"] + (x["hasar"] * canli).astype(i32), son_su=jnp.where(canli, d2.player_drink, e["son_su"]))
            return sec(canli, (d2, o2, gc2, m2), (d, o, gc, m)) + (sag, e), (l, m2, a, canli)
        (_, _, _, _, _, e), (l, m1, a, canli) = lax.scan(f, (jax.tree_util.tree_map(yay, d), yay(o), yay(gc), m0, jnp.ones(n, bool), e0), jnp.arange(H, dtype=i32))
        sekil = lambda x: x.reshape((G, C, R) + x.shape[1:])
        return dict({k: sekil(v) for k, v in e.items()}, ilk_logit=sekil(l[0]), ilk_m=sekil(m1[0]), eylem=sekil(a.transpose(1, 0)), canli=sekil(canli.transpose(1, 0)))

    def temsil(p, B, mk, o, gc):
        """h: gövde, yalnız o anki gözlemin işlevi. x: orta temsil; gözlem, kısa bağlam, eski okumalar ve 64 yuvanın katkısını birlikte taşır, m'yi görmez."""
        ic = M.ag_tam(p, B, mk, o, gc)[1]
        return dict(h=ic["h"], x=ic["x"])

    def kapilar(p, B, mk, o, gc, m):
        """Kapılı hücrenin içi: yazma z, sıfırlama r, okuma k ve politikaya logit katkısı."""
        (l, _, _, _), ic = M.ag_yol(p, B, mk, o, gc, m)
        u = jnp.concatenate([ic["x"], gc, mk[4] * m], -1)
        return dict(z=ic["z"], r=jax.nn.sigmoid(u @ p["yr_w"] + p["yr_b"]), k=ic["k"], katki=ic["katki"], temel=ic["temel"], logit=l)

    def yurunebilir(d):
        """Dört komşu hücre şu anda yürünebilir mi? Yalnız ölçüm."""
        return jax.vmap(lambda s: jnp.stack([yurunur(s, s.player_position + ADIM_VEK[i]) for i in YON_EYLEM]))(d)

    return SimpleNamespace(maske=maske, kok=kok, baslat=jax.jit(baslat), topla=jax.jit(topla), topla_4f=jax.jit(topla_4f), iz=jax.jit(iz), dallan=jax.jit(dallan), temsil=jax.jit(temsil), kapilar=jax.jit(kapilar),
                           yurunebilir=jax.jit(yurunebilir), su_gor=jax.jit(su_gor), yon_bul=jax.jit(yon_bul), olay_sinifi=jax.jit(olay_sinifi), takip=jax.jit(takip), takip_bos=takip_bos, H=H)


# ═════════════ 10 · Eşleştirme: sonuçlardan önce, yalnız karar anı bilgisiyle ═════════════
def dilim(gecikme):
    """0: 1–8, 1: 9–32. 4F'nin iki sınırı."""
    return (np.asarray(gecikme) > 8).astype(int)


def olay_tablosu(K, var, dunya):
    """K: an_bos biçiminde [n, yuva, …] ana bellekte. var[n, yuva]: dolu mu? Dönüş: satır satır olaylar; sıra dünya, sonra olay numarası."""
    i, j = np.nonzero(var)
    y = {k: np.asarray(v)[i, j] for k, v in K.items()}
    return dict({k: y[k] for k in ("obs", "gecici", "m", "logit", "hucre", "vek")}, dunya=np.asarray(dunya)[i], yuva=i, sira=j, yon=y["yon"], su=y["su"], gecikme=y["yas"], yas=y["t"], can=y["can"], besin=y["besin"], enerji=y["enerji"],
                uzaklik=np.abs(y["vek"]).sum(1), grup_once=y["grup_once"])


def al_satir(T, i):
    return {k: v[i] for k, v in T.items()}


def olcek_kur(T):
    """Kalibrasyon olaylarından altı skalerin standart sapması. İkiden az olay veya sabit değişken: 0, yani maliyette atlanır."""
    return {k: float(np.std(T[k].astype(np.float64), ddof=1)) if len(T[k]) > 1 and np.std(T[k].astype(np.float64)) > 1e-8 else 0. for k in ESLEME_OLCUSU}


def kosinus_uzakligi(a, B):
    """1 − cos. İki sıfır norm: 0; yalnız biri sıfır: 1."""
    a, B = np.asarray(a, np.float64), np.asarray(B, np.float64)
    na, nb = np.sqrt((a * a).sum()), np.sqrt((B * B).sum(1))
    ic = B @ a
    with np.errstate(divide="ignore", invalid="ignore"):
        c = np.where((na > 0) & (nb > 0), 1 - ic / (na * nb), np.where((na == 0) & (nb == 0), 0., 1.))
    return np.maximum(c, 0.)


def esleme_maliyeti(A_, i, V, olcek):
    k = [q for q in ESLEME_OLCUSU if olcek[q] > 0]
    d = np.mean([np.abs(V[q].astype(np.float64) - float(A_[q][i])) / olcek[q] for q in k], 0) if k else np.zeros(len(V["yon"]))
    u = kosinus_uzakligi(A_["h"][i], V["h"])
    return d + u, u


def esle(A_, V, olcek, sinir):
    """Alıcılar dünya sırasında. Uyumlu (aynı yön) ve ters (yön ^ 1) verici, iki ayrı dünyadan, toplam maliyeti en düşük çift olarak; eşitlikte küçük dünya ve olay numarası.
    Bir verici dünyası blokta en çok `sinir` eşleşmede kullanılır. Dönüş yalnız sıra numaraları, maliyetler ve nedenlerdir; hiçbir sonuç görülmez."""
    kullanim, cift, neden = {}, [], []
    sira = np.lexsort((V["sira"], V["dunya"])) if len(V["yon"]) else np.zeros(0, int)
    for i in range(len(A_["yon"])):
        zorunlu = (dilim(V["gecikme"]) == dilim(A_["gecikme"][i])) & (V["su"] == A_["su"][i]) & (V["dunya"] != A_["dunya"][i])
        bos = np.array([kullanim.get(int(w), 0) < sinir for w in V["dunya"]], bool)
        aday = {q: [j for j in sira if zorunlu[j] and V["yon"][j] == y] for q, y in (("U", A_["yon"][i]), ("T", A_["yon"][i] ^ 1))}
        acik = {q: [j for j in v if bos[j]] for q, v in aday.items()}
        mal, uz = esleme_maliyeti(A_, i, V, olcek) if len(V["yon"]) else (None, None)
        en = None
        for a, u in enumerate(acik["U"]):
            for b, t in enumerate(acik["T"]):
                if V["dunya"][u] != V["dunya"][t]:
                    s = (float(mal[u] + mal[t]), a, b)
                    if en is None or s < en[0]:
                        en = (s, u, t)
        if en is None:
            eksik = [q for q in "UT" if not aday[q]]
            neden.append("uyumlu ve ters yok" if len(eksik) == 2 else "uyumlu yok" if eksik == ["U"] else "ters yok" if eksik == ["T"] else "verici sınırı" if not acik["U"] or not acik["T"] else "iki ayrı dünya yok")
            cift.append(None)
            continue
        _, u, t = en
        for j in (u, t):
            w = int(V["dunya"][j])
            kullanim[w] = kullanim.get(w, 0) + 1
        neden.append("eşleşti")
        cift.append(dict(U=int(u), T=int(t), maliyet_U=float(mal[u]), maliyet_T=float(mal[t]), uzaklik_U=float(uz[u]), uzaklik_T=float(uz[t])))
    return cift, neden


def esleme_ozeti(A_, V, cift):
    """Eşlemenin kilidi: kimin kiminle eşleştiği, yönler ve verici anılarının baytları. Sonuçlardan önce ve sonra aynı olmalıdır."""
    h = hashlib.sha256()
    for i, c in enumerate(cift):
        h.update(json.dumps([int(A_["dunya"][i]), int(A_["yon"][i])] + ([] if c is None else [int(V["dunya"][c["U"]]), int(V["sira"][c["U"]]), int(V["dunya"][c["T"]]), int(V["sira"][c["T"]])])).encode())
    for T in (A_, V):
        for k in ("m", "obs", "gecici"):
            h.update(ozet256(T[k]).encode())
    return h.hexdigest()


def smd(u, t):
    """Standartlaştırılmış ortalama farkı. İki grup da sabitse: ortalamalar aynıysa 0, değilse sonsuz yerine None (ölçülemez, denge bozuk sayılır)."""
    u, t = np.asarray(u, np.float64), np.asarray(t, np.float64)
    if len(u) < 2 or len(t) < 2:
        return None
    s = np.sqrt((u.var(ddof=1) + t.var(ddof=1)) / 2)
    return float((u.mean() - t.mean()) / s) if s > 1e-12 else 0. if abs(u.mean() - t.mean()) <= 1e-12 else None


# ═════════════ 11 · İstatistiksel yön okuyucuları: ajana bağlı değildir ═════════════
def lojistik(X, y, C, gradyan_siniri):
    """Çok sınıflı lojistik regresyon: ½‖W‖² + C · Σ ağırlık · çapraz entropi. Sınıf ağırlığı n / (4 · n_c); sabit terim cezasız. Dışbükeydir; yakınsama gradyanla denetlenir."""
    from scipy.optimize import minimize
    n, k = X.shape
    s = np.bincount(y, minlength=4)
    a, Y = (n / (4 * s))[y] * C, np.eye(4)[y]

    def f(w):
        w = w.reshape(k + 1, 4)
        lp = log_yumusak(X @ w[:-1] + w[-1])
        g = (np.exp(lp) - Y) * a[:, None]
        return .5 * (w[:-1] ** 2).sum() - (a * lp[np.arange(n), y]).sum(), np.concatenate([X.T @ g + w[:-1], g.sum(0)[None]]).ravel()
    r = minimize(f, np.zeros((k + 1) * 4), jac=True, method="L-BFGS-B", options=dict(maxiter=20000, maxfun=40000, ftol=1e-14, gtol=1e-6, maxcor=30))
    g = float(np.abs(f(r.x)[1]).max())
    if not np.isfinite(r.fun) or g > gradyan_siniri:
        raise DersHatasi(f"Yön okuyucusu yakınsamadı (gradyan {g:.1e} > {gradyan_siniri:.0e}).")
    return r.x.reshape(k + 1, 4), g


def sonda_girdisi(T, ad):
    """temsil = 4F hücresinin m dışındaki girdisi [x (128), kısa bağlam (21)]. x zaten kısa bağlamı ve yuva katkısını karışık taşır; hiçbir sütun iki kez verilmez."""
    y = dict(m=lambda: T["m"], temsil=lambda: np.concatenate([T["x"], T["gecici"]], 1))
    return np.concatenate([y[q]() for q in ad.split("+")], 1).astype(np.float64)


def sonda_kur(T, plan, akis, kol):
    """Kalibrasyon olaylarıyla üç okuyucu ve dünya düzeyinde karıştırılmış etiketlerle 20'şer kontrol. Yalnız katsayı ve ölçek döner."""
    y, w = T["yon"].astype(int), T["dunya"]
    say = np.bincount(y, minlength=4) if len(y) else np.zeros(4, int)
    r = dict(sayi=[int(v) for v in say], olay=int(len(y)), dunya=int(len(np.unique(w))), okuyucu={})
    if say.min() < plan["SONDA_EN_AZ"]:
        return dict(r, eksik=f"her yönde en az {plan['SONDA_EN_AZ']} kalibrasyon örneği yok")
    dun = np.unique(w)
    kar = []
    for i in range(plan["SONDA_KARISIK"]):                   # bütün bir dünyanın etiketleri birlikte yer değiştirir
        p = np.random.default_rng([ANALIZ_TOHUMU, 11, akis, "DE".index(kol), i]).permutation(dun)
        z = np.concatenate([y[w == q] for q in p])
        kar.append(z)
    f6 = lambda a: [[float(f"{v:.6g}") for v in q] for q in a]
    for ad in SONDA_GIRDI:
        X = sonda_girdisi(T, ad)
        o, s = X.mean(0), X.std(0)
        tut = s > 1e-8
        tek = np.unique(((X - o) / np.where(tut, s, 1.)).round(12), axis=1, return_index=True)[1]
        kul = np.zeros(len(s), bool); kul[tek] = True
        kul &= tut                                            # sabit ve birebir yinelenen sütun okuyucuya girmez
        Z = (X[:, kul] - o[kul]) / s[kul]
        K, g = lojistik(Z, y, plan["SONDA_C"], plan["SONDA_GRADYAN"])
        r["okuyucu"][ad] = dict(sutun=[int(q) for q in np.flatnonzero(kul)], ort=[float(q) for q in o[kul]], sapma=[float(q) for q in s[kul]], W=f6(K), gradyan=g, atilan=int((~kul).sum()),
                                karisik=[f6(lojistik(Z, z, plan["SONDA_C"], plan["SONDA_GRADYAN"])[0]) if np.bincount(z, minlength=4).min() > 0 else None for z in kar])
    return r


def sonda_oku(kal, T):
    """Her satır için okuyucu başına: seçilen yön, doğru yönün log olasılığı ve karıştırılmış okuyucuların doğru sayısı ile ortalama log olasılığı."""
    if "eksik" in kal or not len(T["yon"]):
        return None
    y, i, r = T["yon"].astype(int), np.arange(len(T["yon"])), {}
    for ad, k in kal["okuyucu"].items():
        Z = (sonda_girdisi(T, ad)[:, k["sutun"]] - np.array(k["ort"])) / np.array(k["sapma"])
        lp = lambda W: log_yumusak(Z @ np.array(W)[:-1] + np.array(W)[-1])
        a, kr = lp(k["W"]), [lp(W) for W in k["karisik"] if W is not None]
        r[ad] = dict(sec=a.argmax(1), lp=a[i, y], kar_dogru=np.mean([q.argmax(1) == y for q in kr], 0), kar_lp=np.mean([q[i, y] for q in kr], 0))
    return r


# ═════════════ 12 · Kalibrasyon, ölçüm bloğu ve C yalıtımı ═════════════
def parti_parti(M, f, boy, *x):
    """Sabit şekilli GPU çağrısı: satırlar `boy`luk gruplara sıfır dolguyla tamamlanır; dolgu satırları sonuca girmez."""
    n, y = len(x[0]), []
    for i in range(0, max(n, 1), boy):
        q = [np.concatenate([v[i:i + boy], np.zeros((boy - len(v[i:i + boy]),) + v.shape[1:], v.dtype)]) for v in x]
        c = M.jax.device_get(f(*[M.jnp.asarray(v) for v in q]))
        y.append({k: np.asarray(v)[:max(0, min(boy, n - i))] for k, v in c.items()})
    return {k: np.concatenate([q[k] for q in y]) for k in y[0]}


def dunya_kimlikleri(harita):
    return [hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(harita)]


def oyun_topla(M, G, P, amac, r, b, no):
    """Numaraları verilen yeni dünyalarda birer bölüm. Dönüş: ana bellekte olay alanları, aygıtta ilk uygun anın tam oyun durumu, dünya kimlikleri."""
    no_ = M.jnp.asarray(np.asarray(no, np.int32))
    k = {t: G.kok(amac, r, b, t) for t in TURLER[:3]}
    o, d = G.baslat(k["dunya"], no_)
    kim = dunya_kimlikleri(d.map)
    R = dict(G.topla(P["par"], P["bellek"], G.maske(P["kol"]), o, d, k["eylem"], k["cevre"], no_))
    durum = R.pop("durum")
    H = M.jax.device_get(R)
    if not np.array_equal(H["olum"].astype(int) + H["sure"] + H["bitmedi"], np.ones(len(no), int)) or (H["uzunluk"] < 1).any() or not np.isfinite(H["odul"]).all():
        raise DersHatasi("Bölüm sonu sayaçları tutarsız.")
    if H["ayrik"].any() or not np.array_equal(H["sinif"].sum(1), H["grup_say"].sum(1)):
        raise DersHatasi("4F kriz grubu ile karar anının grubu ayrıldı veya bir kriz birden çok sınıfa girdi.")
    if not np.array_equal(H["sinif"][:, KRIZ_SINIF.index("uygun")], H["uygun"]):
        raise DersHatasi("Uygun olay sayısı sınıf sayacıyla uyuşmuyor.")
    return H, durum, kim


def olaylar(M, G, P, H, no):
    """Uygun krizler (dünya başına en çok dört) ve susuz olmayan ilk an; gövde ve orta temsilleriyle."""
    kay = np.arange(H["olay"]["t"].shape[1])[None] < H["uygun"][:, None]
    y = []
    for K, var in ((H["olay"], kay), (H["tok"], H["tok_var"][:, None])):
        T = olay_tablosu(K, var, no)
        T.update(parti_parti(M, lambda o, g: G.temsil(P["par"], P["bellek"], G.maske(P["kol"]), o, g), M.PLAN["PARTI"], T["obs"], T["gecici"]))
        y.append(T)
    return y


def oyun_ozeti(H, i):
    """Bir rol grubunun küçük sayaçları."""
    return dict(dunya=int(len(i)), adim=int(H["uzunluk"][i].sum()), olum=int(H["olum"][i].sum()), bitmedi=int(H["bitmedi"][i].sum()), odul=float(H["odul"][i].astype(np.float64).sum()), icme=int(H["icme"][i].sum()),
                sinif={k: int(v) for k, v in zip(KRIZ_SINIF, H["sinif"][i].sum(0))}, grup4f={k: int(v) for k, v in zip(SU_GRUP, H["grup_say"][i].sum(0))},
                uygun_dunya=int((H["uygun"][i] > 0).sum()), sonraki_uygun=int(np.maximum(H["uygun"][i] - 1, 0).sum()), yuva_disi=int(np.maximum(H["uygun"][i] - H["olay"]["t"].shape[1], 0).sum()), tok=int(H["tok_var"][i].sum()))


def kopya_denetle(P):
    if agirlik_id(P["par"]) != P["agirlik"] or agac_ozeti(P["bellek"]) != P["bellek_ozeti"]:
        raise DersHatasi("Ölçüm sırasında kopyanın ağırlığı veya 64 yuvası değişti.")


def kalibrasyon_isi(M, G, P, r, kol):
    """Yalnız ölçekler, ortalama m ve okuyucu katsayıları saklanır; ham anılar RAM'de kalır."""
    pl, T, oz = M.PLAN, [], []
    for i in range(0, pl["KAL_DUNYA"], pl["PARTI"]):
        no = np.arange(i, min(i + pl["PARTI"], pl["KAL_DUNYA"]))
        H, _, kim = oyun_topla(M, G, P, "kalibrasyon", r, 0, no)
        T.append(olaylar(M, G, P, H, no)[0])
        oz.append((oyun_ozeti(H, np.arange(len(no))), kim))
    T = {k: np.concatenate([t[k] for t in T]) for k in T[0]}
    kopya_denetle(P)
    m = T["m"].astype(np.float64)
    top = {k: (sum(o[k] for o, _ in oz) if not isinstance(oz[0][0][k], dict) else {q: sum(o[k][q] for o, _ in oz) for q in oz[0][0][k]}) for k in oz[0][0]}
    return dict(kopya=P["dosya"], agirlik=P["agirlik"], oyun=top, dunya_ozeti=hashlib.sha256("".join(q for _, k in oz for q in k).encode()).hexdigest(), olay=int(len(m)), olcek=olcek_kur(T),
                ortalama_m=[float(v) for v in T["m"].mean(0).astype(np.float32)] if len(m) else None, m_varyans=[float(v) for v in m.var(0)] if len(m) > 1 else None, sonda=sonda_kur(T, pl, r, kol))


def politika(logit):
    lp = log_yumusak(np.asarray(logit, np.float64))
    return lp, np.exp(lp)


def yon_tercihi(p, yon):
    """Y = p(d) − p(karşı d). yon 0–3; eylem = yön + 1."""
    i, y = np.arange(len(p)), np.asarray(yon, int)
    return p[i, y + 1] - p[i, (y ^ 1) + 1]


def cift_farki(La, Lb, yon):
    """Aynı gözlemde iki koşulun 17 eylemlik dağılımı. Ya − Yb, toplam değişim, KL(a‖b), merkezlenmiş logit farkı, en olası eylem ve ilk iki eylem farkı."""
    (la, a), (lb, b) = politika(La), politika(Lb)
    s = lambda q: np.diff(np.sort(q, 1)[:, -2:], axis=1)[:, 0]
    return dict(Y=yon_tercihi(a, yon) - yon_tercihi(b, yon), tv=.5 * np.abs(a - b).sum(1), kl=np.maximum((a * (la - lb)).sum(1), 0.), logit=np.abs(merkezli(np.asarray(La, np.float64)) - merkezli(np.asarray(Lb, np.float64))).mean(1),
                en_olasi=(a.argmax(1) != b.argmax(1)).astype(float), pay=s(a) - s(b))


def ilk_karar(M, G, P, obs, gc, ms, gecmis=None):
    """Koşul başına ayrı çağrı: her alıcı bütün koşullarda aynı satırdadır, bu yüzden aynı m aynı bitleri verir."""
    mk = G.maske(P["kol"], gecmis=gecmis)
    f = lambda o, g, m: {k: v for k, v in M.tek_karar(P["par"], P["bellek"], mk, o, g, m).items() if k in ("logit", "m")}
    return {k: parti_parti(M, f, M.PLAN["PARTI"], obs, gc, m) for k, m in ms.items()}


def en_buyuk(a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape or not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise DersHatasi("Karşılaştırılan iki çıktı aynı şekilde değil veya sonlu değil.")
    return float(np.abs(a - b).max()) if a.size else 0.


def yol_denetimi(M, G, P, A_, ms, L):
    """Sahte müdahale (K'nın bit kopyası), oyundaki karar ile yeniden hesap ve yalnız m yolunu kapatan eşdeğer kontrol. 64 yuva ve kısa bağlam açıktır."""
    if not len(A_["yon"]):
        return dict(satir=0)
    sahte = ilk_karar(M, G, P, A_["obs"], A_["gecici"], dict(K=ms["K"].copy()))["K"]
    kap = ilk_karar(M, G, P, A_["obs"], A_["gecici"], {k: ms[k] for k in ("K", "U", "T") if k in ms}, gecmis=0.)
    q = dict(satir=int(len(A_["yon"])), sahte=max(en_buyuk(sahte["logit"], L["K"]["logit"]), en_buyuk(sahte["m"], L["K"]["m"])), oyun_ile_lp=en_buyuk(politika(A_["logit"])[0], politika(L["K"]["logit"])[0]),
             kapali_yolda_m_etkisi=max(en_buyuk(v["logit"], kap["K"]["logit"]) for v in kap.values()), kapali_ile_sifir=en_buyuk(kap["K"]["logit"], L["S"]["logit"]))
    if q["sahte"] > TOL or q["kapali_yolda_m_etkisi"] != 0 or q["kapali_ile_sifir"] != 0 or q["oyun_ile_lp"] > LP_TOL:
        raise DersHatasi(f"Müdahale yolu denetimi geçmedi: {q}")
    return q


def dal_grubu(M, G, P, durum, A_, i, ms, r, b, amac):
    """Sabit boyda bir alıcı grubu. durum: aygıttaki tam oyun durumları; yuva A_['yuva']."""
    jnp, g = M.jnp, M.PLAN["DAL_GRUP"]
    j = np.concatenate([i, np.full(g - len(i), i[0], int)])
    yer = jnp.asarray(A_["yuva"][j].astype(np.int32))
    d = M.jax.tree_util.tree_map(lambda x: x[yer], durum)
    y = G.dallan(P["par"], P["bellek"], G.maske(P["kol"]), d, jnp.asarray(A_["obs"][j]), jnp.asarray(A_["gecici"][j]), jnp.asarray(ms[j]), jnp.asarray(A_["hucre"][j]), jnp.asarray(A_["dunya"][j].astype(np.int32)),
                 G.kok(amac, r, b, "dal-eylem"), G.kok(amac, r, b, "dal-cevre"))
    return {k: np.asarray(v)[:len(i)] for k, v in M.jax.device_get(y).items()}


def dallari_oyna(M, G, P, durum, A_, ms, L, r, b, amac):
    """Eşleşmiş bütün alıcılar için K, U, T, S × 4 tekrar × 32 adım. Her blokta ilk grup, K'nın bit kopyasıyla yeniden oynanır."""
    n, g, y = len(A_["yon"]), M.PLAN["DAL_GRUP"], []
    if not n:
        return None, dict(alici=0)
    q = np.stack([ms[k] for k in DAL_KOSUL], 1)
    for i in range(0, n, g):
        y.append(dal_grubu(M, G, P, durum, A_, np.arange(i, min(i + g, n)), q, r, b, amac))
    sahte = dal_grubu(M, G, P, durum, A_, np.arange(min(g, n)), np.stack([ms["K"].copy()] * len(DAL_KOSUL), 1), r, b, amac)
    ayni = [k for k in (*DAL_ALAN, "eylem", "canli") if not np.array_equal(sahte[k][:, 0], y[0][k][:, 0])]          # ayrık her şey tam eşleşir
    sf = max(en_buyuk(sahte[k][:, 0], y[0][k][:, 0]) for k in ("ilk_logit", "ilk_m"))
    if ayni or sf > TOL:
        raise DersHatasi(f"K ile bit kopyası aynı oyunu üretmedi: {ayni}, ilk karar farkı {sf:.1e}")
    y = {k: np.concatenate([v[k] for v in y]) for k in y[0]}
    konum = int(sum(np.any([(sahte[k] != sahte[k][:, :1]).any(1) for k in DAL_ALAN], 0).ravel()))
    lp = max(en_buyuk(politika(y["ilk_logit"][:, c].reshape(-1, 17))[0], politika(np.repeat(L[k]["logit"], M.PLAN["TEKRAR"], 0))[0]) for c, k in enumerate(DAL_KOSUL))
    dm = max(en_buyuk(y["ilk_m"][:, c].reshape(n * M.PLAN["TEKRAR"], -1), np.repeat(L[k]["m"], M.PLAN["TEKRAR"], 0)) for c, k in enumerate(DAL_KOSUL))
    if lp > LP_TOL or dm > DURUM_TOL:
        raise DersHatasi(f"Çatalın ilk kararı tek adım hesabıyla uyuşmuyor (log olasılık {lp:.1e}, m {dm:.1e}).")
    if (y["basari"] & y["olum"] & (y["basari_adim"] >= y["olum_adim"])).any() or (y["basari"] & ~y["icti"]).any() or (y["sonra_olum"] != (y["basari"] & y["olum"])).any():
        raise DersHatasi("Çatal sonuçları kendi içinde tutarsız.")
    return y, dict(alici=n, grup=-(-n // g), sahte_oyun=0, sahte_ilk=sf, konumla_ayrilan=konum, konum_paydasi=int(min(g, n) * M.PLAN["TEKRAR"]), ilk_karar_lp=lp, ilk_m=dm)


def m_ozeti(M, G, P, A_, ort):
    """Kendi m'sinin ve kapıların karar anındaki ölçüleri; satır başına sayılar ve bileşen toplamları. Ham m saklanmaz."""
    m = A_["m"].astype(np.float64)
    if not len(m):
        return [], dict(n=0, toplam=[0.] * DURUM, kare=[0.] * DURUM)
    k = parti_parti(M, lambda o, g, q: G.kapilar(P["par"], P["bellek"], G.maske(P["kol"]), o, g, q), M.PLAN["PARTI"], A_["obs"], A_["gecici"], A_["m"])
    pa, pt = politika(k["logit"])[1], politika(k["temel"])[1]
    s = np.sort(pa, 1)
    doy = {q: ((k[q] < .05) | (k[q] > .95)).mean(1) for q in "zrk"}
    rms = lambda x: np.sqrt(np.square(merkezli(x.astype(np.float64))).mean(1))
    y = dict(norm=np.sqrt((m * m).sum(1)), ortalamadan=np.sqrt(np.square(m - ort).sum(1)) if ort is not None else np.full(len(m), np.nan), en_yuksek=s[:, -1], ilk_iki=s[:, -1] - s[:, -2], katki_rms=rms(k["katki"]), temel_rms=rms(k["temel"]), yol_tv=.5 * np.abs(pa - pt).sum(1),
             **{f"doygun_{q}": doy[q] for q in "zrk"}, **{f"ort_{q}": k[q].astype(np.float64).mean(1) for q in "zrk"})
    satir = [{q: (None if not np.isfinite(v[i]) else float(v[i])) for q, v in y.items()} for i in range(len(m))]
    return satir, dict(n=int(len(m)), toplam=[float(v) for v in m.sum(0)], kare=[float(v) for v in (m * m).sum(0)])


def blok_isi(M, G, P, kal, r, kol, b, amac="blok", kanca=lambda ad: None):
    """Bir bağımsız blok: 64 alıcı + 64 verici dünya → eşleme (kilitli) → ilk karar → çatallar. Dönen kayıt küçüktür; harita, gözlem ve m içermez."""
    pl = M.PLAN
    no = np.arange(pl["BLOK_DUNYA"])
    H, durum, kim = oyun_topla(M, G, P, amac, r, b, no)
    kriz, tok = olaylar(M, G, P, H, no)
    alici, verici = no[:pl["ALICI"]], no[pl["ALICI"]:]
    A_ = al_satir(kriz, (kriz["dunya"] < pl["ALICI"]) & (kriz["sira"] == 0))
    V = al_satir(kriz, kriz["dunya"] >= pl["ALICI"])
    kanca("esleme")
    cift, neden = esle(A_, V, kal["olcek"], pl["VERICI_KULLANIM"])
    kilit = esleme_ozeti(A_, V, cift)                                        # bundan sonra ilk kez sonuç hesaplanır
    tut = np.array([i for i, c in enumerate(cift) if c], int)
    E, C = al_satir(A_, tut), [cift[i] for i in tut]
    iu, it = np.array([c["U"] for c in C], int), np.array([c["T"] for c in C], int)
    ort = None if kal["ortalama_m"] is None else np.array(kal["ortalama_m"], np.float32)
    ms = dict(K=E["m"], U=V["m"][iu], T=V["m"][it], S=np.zeros_like(E["m"]))
    if ort is not None:
        ms["O"] = np.repeat(ort[None], len(tut), 0)
    L = ilk_karar(M, G, P, E["obs"], E["gecici"], ms)
    denetim = dict(yol=yol_denetimi(M, G, P, E, ms, L))
    yur = np.asarray(G.yurunebilir(durum))[E["yuva"]] if len(tut) else np.zeros((0, 4), bool)
    kanca("dal")
    dal, denetim["dal"] = dallari_oyna(M, G, P, durum, E, ms, L, r, b, amac)
    if esleme_ozeti(A_, V, cift) != kilit:
        raise DersHatasi("Eşleme veya verici anıları sonuç hesabı sırasında değişti.")
    # Satırlar: bütün uygun alıcılar; eşleşenlerde müdahale ve oyun sonuçları
    son, (mst, mt) = sonda_oku(kal["sonda"], A_), m_ozeti(M, G, P, A_, None if ort is None else ort.astype(np.float64))
    satir = [dict(dunya=int(A_["dunya"][i]), yon=int(A_["yon"][i]), neden=neden[i], m=mst[i], grup_once=SU_GRUP[int(A_["grup_once"][i])], **{k: int(A_[k][i]) for k in ESLEME_OLCUSU + ("su",)},
                  sonda=None if son is None else {k: [int(q["sec"][i]), float(q["lp"][i]), float(q["kar_dogru"][i]), float(q["kar_lp"][i])] for k, q in son.items()}) for i in range(len(cift))]
    pol = {k: politika(v["logit"])[1] for k, v in L.items()}
    Y = {k: yon_tercihi(p, E["yon"]) for k, p in pol.items()}
    fark = {f"{a}-{c}": cift_farki(L[a]["logit"], L[c]["logit"], E["yon"]) for a, c in CIFTLER if a in L and c in L}
    uz = lambda a, c: np.sqrt(np.square(ms[a].astype(np.float64) - ms[c]).sum(1))
    muz = {f"{a}-{c}": uz(a, c) for a, c in (("U", "K"), ("T", "K"), ("U", "T"))}
    for j, i in enumerate(tut):
        q, c = satir[i], cift[i]
        q["es"] = {h: dict(dunya=int(V["dunya"][c[h]]), sira=int(V["sira"][c[h]]), maliyet=c["maliyet_" + h], gozlem_uzakligi=c["uzaklik_" + h], **{k: int(V[k][c[h]]) for k in ESLEME_OLCUSU + ("su", "yon")}) for h in "UT"}
        q["Y"], q["fark"], q["m_uzaklik"] = {k: float(v[j]) for k, v in Y.items()}, {k: {a: float(v[a][j]) for a in v} for k, v in fark.items()}, {k: float(v[j]) for k, v in muz.items()}
        q["yurunur"] = bool(yur[j, E["yon"][j]] and yur[j, E["yon"][j] ^ 1])
        q["yurunur_d"], q["yurunur_karsi"] = bool(yur[j, E["yon"][j]]), bool(yur[j, E["yon"][j] ^ 1])
        q["dal"] = {k: {a: [int(v) for v in dal[a][j, c_]] for a in DAL_ALAN} for c_, k in enumerate(DAL_KOSUL)}
    # Susuz olmayan ikincil grup: aynı eşleme, yalnız Y
    TA_, TV = al_satir(tok, tok["dunya"] < pl["ALICI"]), al_satir(tok, tok["dunya"] >= pl["ALICI"])
    tc, tn = esle(TA_, TV, kal["olcek"], pl["VERICI_KULLANIM"])
    tut2 = np.array([i for i, c in enumerate(tc) if c], int)
    TE = al_satir(TA_, tut2)
    tm = dict(K=TE["m"], U=TV["m"][[tc[i]["U"] for i in tut2]] if len(tut2) else TE["m"], T=TV["m"][[tc[i]["T"] for i in tut2]] if len(tut2) else TE["m"], S=np.zeros_like(TE["m"]))
    TL = ilk_karar(M, G, P, TE["obs"], TE["gecici"], tm)
    TY = {k: yon_tercihi(politika(v["logit"])[1], TE["yon"]) for k, v in TL.items()}
    tsat = [dict(dunya=int(TE["dunya"][j]), yon=int(TE["yon"][j]), su=int(TE["su"][j]), Y={k: float(v[j]) for k, v in TY.items()}) for j in range(len(tut2))]
    kopya_denetle(P)
    yon_say = lambda T: [int(v) for v in np.bincount(T["yon"].astype(int), minlength=4)] if len(T["yon"]) else [0] * 4
    kul = np.unique(np.concatenate([V["dunya"][iu], V["dunya"][it]]), return_counts=True)[1] if len(tut) else np.zeros(0, int)
    return dict(akis=r, kol=kol, blok=b, kopya=P["dosya"], agirlik=P["agirlik"], dunya_ozeti=hashlib.sha256("".join(kim).encode()).hexdigest(), oyun=dict(alici=oyun_ozeti(H, alici), verici=oyun_ozeti(H, verici)),
                alici=satir, m_toplam=mt, tok=dict(alici=int(len(TA_["yon"])), verici=int(len(TV["yon"])), neden={k: tn.count(k) for k in sorted(set(tn))}, satir=tsat), verici=dict(olay=int(len(V["yon"])), yon=yon_say(V), benzersiz_dunya=int(len(kul)), en_cok_kullanim=int(kul.max()) if len(kul) else 0),
                esleme=dict(uygun=int(len(cift)), eslesen=int(len(tut)), yon_uygun=yon_say(A_), yon_eslesen=yon_say(E), kilit=kilit, neden={k: neden.count(k) for k in sorted(set(neden))}), denetim=denetim)


def yalitim_isi(M, G, P, r):
    """C geçmişi okumaz: aynı gözlemde kendi, sıfır, başka ve çok büyük sonlu m aynı logitleri bit düzeyinde vermelidir."""
    pl = M.PLAN
    y, kim, say = [], [], []
    for i in range(0, pl["C_DUNYA"], pl["PARTI"]):
        no = np.arange(i, min(i + pl["PARTI"], pl["C_DUNYA"]))
        H, _, k = oyun_topla(M, G, P, "yalitim", r, 0, no)
        o, _ = G.baslat(G.kok("yalitim", r, 0, "dunya"), M.jnp.asarray(no.astype(np.int32)))
        y += [dict(obs=t["obs"], gecici=t["gecici"], m=t["m"]) for t in olaylar(M, G, P, H, no)] + [dict(obs=np.asarray(o), gecici=np.zeros((len(no), 21), np.float32), m=np.zeros((len(no), DURUM), np.float32))]
        kim += k; say.append(oyun_ozeti(H, np.arange(len(no))))
    T = {k: np.concatenate([q[k] for q in y]) for k in y[0]}
    n, rg = len(T["m"]), np.random.default_rng([ANALIZ_TOHUMU, 21, r])
    baska = rg.normal(size=T["m"].shape).astype(np.float32)
    ms = dict(kendi=T["m"], sifir=np.zeros_like(baska), baska=T["m"][rg.permutation(n)] + baska, buyuk=baska * np.float32(1e3) + np.float32(7e2))
    L = ilk_karar(M, G, P, T["obs"], T["gecici"], ms)
    f = {k: en_buyuk(v["logit"], L["sifir"]["logit"]) for k, v in L.items()}
    acik = ilk_karar(M, G, P, T["obs"], T["gecici"], dict(a=ms["sifir"], b=ms["buyuk"]), gecmis=1.)          # sınama duyarlı mı? Kapı zorla açılırsa m etki etmelidir
    q = dict(satir=n, olay=int(sum(s["uygun_dunya"] + s["sonraki_uygun"] for s in say)), dunya=len(kim), dunya_ozeti=hashlib.sha256("".join(kim).encode()).hexdigest(), en_buyuk_logit_farki=max(f.values()), farklar=f, kapi_zorla_acilinca=en_buyuk(acik["a"]["logit"], acik["b"]["logit"]), agirlik=P["agirlik"], kopya=P["dosya"])
    kopya_denetle(P)
    if q["en_buyuk_logit_farki"] != 0 or q["kapi_zorla_acilinca"] == 0:
        raise DersHatasi(f"C kolunda geçmiş yalıtımı doğrulanamadı: {q}")
    return q


# ═════════════ 13 · İstatistik: akış → blok bootstrap ═════════════
def cekilisler(r, b, boot):
    """Sonsuz ama kararlı çekiliş paketleri. Önce r akış, sonra her seçilen konum için o akışın b bloğu geri koyarak. Bütün ölçüler aynı paketleri aynı sırada kullanır."""
    i = 0
    while True:
        if (r, b, boot, i) not in cekilisler.depo:
            if len(cekilisler.depo) > 6:
                cekilisler.depo.clear()
            g = np.random.default_rng([ANALIZ_TOHUMU, 1, r, b, i])
            cekilisler.depo[r, b, boot, i] = (g.integers(r, size=(boot, r)), g.integers(b, size=(boot, r, b)))
        yield cekilisler.depo[r, b, boot, i]
        i += 1


cekilisler.depo = {}


def yeniden_ornekle(T, ist, boot, en_cok=20):
    """T[akış, blok, bileşen]: blok toplamları. ist(toplam[n, akış, bileşen]) → (değer[n], geçerli[n]). Geçersiz çekiliş sayılır ve yerine yenisi çekilir."""
    T = np.asarray(T, np.float64)
    r, b, _ = T.shape
    iyi, gecersiz, n = [], 0, 0
    for tur, (a, d) in enumerate(cekilisler(r, b, boot)):
        for i in range(0, boot, 2000):
            top = T[a[i:i + 2000, :, None], d[i:i + 2000]].sum(2)
            with np.errstate(divide="ignore", invalid="ignore"):
                v, g = ist(top)
            g = g & np.isfinite(v)
            eksik = boot - n
            if g.sum() >= eksik:
                son = np.flatnonzero(g)[eksik - 1] + 1 if eksik else 0
                iyi.append(v[:son][g[:son]]); gecersiz += int((~g[:son]).sum()); n += eksik
                return np.concatenate(iyi), gecersiz
            iyi.append(v[g]); n += int(g.sum()); gecersiz += int((~g).sum())
        if tur + 1 >= en_cok:
            return None, gecersiz


def aralik_ozeti(T, ist, boot):
    """Nokta tahmini, akış değerleri, tek akış çıkarmaları, bootstrap %95 ve %97,5, t(3) %95 ve %97,5. ist, akış değerlerinin eşit ağırlıklı ortalamasını verir."""
    T = np.asarray(T, np.float64)
    r = len(T)
    if not np.isfinite(T).all():
        raise BozukKayit("Blok toplamları sonlu değil. Hüküm verilmedi.")
    with np.errstate(divide="ignore", invalid="ignore"):
        tek = [ist(T[i:i + 1].sum(1)[None]) for i in range(r)]
    akis = [float(v[0]) if g[0] and np.isfinite(v[0]) else None for v, g in tek]
    if any(v is None for v in akis):
        return dict(ortalama=None, akis=akis, birini_cikaran=None, ar95=None, ar975=None, t95=None, t975=None, gecersiz=None, gecersiz_payi=None)
    ort, s = float(np.mean(akis)), float(np.std(akis, ddof=1) / np.sqrt(r)) if r > 1 else None
    o, kotu = yeniden_ornekle(T, ist, boot)
    q = lambda a: None if o is None else [float(v) for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])]
    t = lambda k: [ort - k * s, ort + k * s] if r == 4 else None
    return dict(ortalama=ort, akis=akis, birini_cikaran=[float((sum(akis) - v) / (r - 1)) for v in akis] if r > 1 else [], ar95=q(.05), ar975=q(.025), t95=t(T3_95), t975=t(T3_975), gecersiz=kotu, gecersiz_payi=kotu / (kotu + (0 if o is None else len(o))) if kotu or o is not None else None)


def oran_ist(top):
    """Bileşenler [pay, payda]: akış başına pay / payda, dört akışın ortalaması. Aynı akış birden çok seçilirse çekilişleri ayrıdır."""
    return (top[:, :, 0] / top[:, :, 1]).mean(1), (top[:, :, 1] > 0).all(1)


def oran_farki_ist(top):
    """Bileşenler [pay1, payda1, pay2, payda2]: iki oranın akış içi farkı."""
    return (top[:, :, 0] / top[:, :, 1] - top[:, :, 2] / top[:, :, 3]).mean(1), (top[:, :, 1] > 0).all(1) & (top[:, :, 3] > 0).all(1)


def dengeli_ist(top):
    """Bileşenler [doğru_0..3, sayı_0..3]: dört yönün duyarlılık ortalaması."""
    return (top[:, :, :4] / top[:, :, 4:8]).mean(2).mean(1), (top[:, :, 4:8] > 0).all((1, 2))


def dengeli_fark_ist(top):
    return ((top[:, :, :4] - top[:, :, 8:12]) / top[:, :, 4:8]).mean(2).mean(1), (top[:, :, 4:8] > 0).all((1, 2))


def tablo_kur(bloklar, f, k):
    """bloklar[akış][blok] → [akış, blok, k] toplamları. f(satır) → k sayı veya None (satır ölçüye girmez)."""
    y = np.zeros((len(bloklar), len(bloklar[0]), k))
    for i, a in enumerate(bloklar):
        for j, satirlar in enumerate(a):
            for q in satirlar:
                v = f(q)
                if v is not None:
                    y[i, j] += v
    return y


def ort_olcu(bloklar, f, boot):
    """Satır değerlerinin akış içi ortalaması. f(satır) → sayı veya None."""
    g = lambda q: None if (v := f(q)) is None else (v, 1.)
    T = tablo_kur(bloklar, g, 2)
    return dict(aralik_ozeti(T, oran_ist, boot), n=int(T[..., 1].sum()), n_akis=[int(v) for v in T[..., 1].sum(1)])


def yon_destegi(o, seviye="975"):
    """+1 / −1: iki aralık da aynı tarafta sıfırı dışlar ve her tek akış çıkarmasında yön korunur. Aksi hâlde 0."""
    a, t = o["ar" + seviye], o["t" + seviye]
    if a is None or t is None or not o["birini_cikaran"]:
        return 0
    if min(a[0], t[0]) > SIFIR and min(o["birini_cikaran"]) > SIFIR:
        return 1
    return -1 if max(a[1], t[1]) < -SIFIR and max(o["birini_cikaran"]) < -SIFIR else 0


# ═════════════ 14 · Sonuç özeti ve karar sözleşmesi ═════════════
def dal_ort(q, k, alan):
    return float(np.mean(q["dal"][k][alan]))


def ilk_icme_sinirli(q, k):
    """İlk içişe kadar geçen adım; 32 adımda içmeyen veya ölen 32 sayılır."""
    return float(np.mean([v if v > 0 else KRIZ_PENCERE for v in q["dal"][k]["ilk_icme"]]))


def denge_ozeti(es):
    """Bir akışın eşleşmiş alıcılarında U ve T vericilerinin standartlaştırılmış farkları ve alıcıya gözlem uzaklıkları."""
    y = {}
    for k in DENGE_OLCUSU:
        u, t = [[q["es"][h][k] for q in es] for h in "UT"]
        y[k] = dict(U=float(np.mean(u)) if u else None, T=float(np.mean(t)) if t else None, smd=smd(u, t))
    return y


def kapsama_ozeti(B, plan):
    """Akış başına uygun, eşleşmiş ve dışlanan olaylar; nedenler; verici kullanımı ve denge."""
    y = []
    for a in B:
        al = [q for b in a for q in b["alici"]]
        es = [q for q in al if "es" in q]
        top = lambda f: {k: int(sum(f(b).get(k, 0) for b in a)) for k in sorted({k for b in a for k in f(b)})}
        den = denge_ozeti(es)
        yon = [sum(q["yon"] == i for q in es) for i in range(4)]
        kotu = [k for k, v in den.items() if v["smd"] is None or abs(v["smd"]) > plan["SMD"]]
        dolu = sum(b["esleme"]["eslesen"] > 0 for b in a)
        eksik = ([f"tam eşleşme {len(es)} < {plan['EN_AZ_ESLESME']}"] if len(es) < plan["EN_AZ_ESLESME"] else []) + ([f"dolu blok {dolu} < {plan['EN_AZ_BLOK']}"] if dolu < plan["EN_AZ_BLOK"] else []) \
            + [f"{YONLER[i]} yönünde {v} < {plan['EN_AZ_YON']} alıcı" for i, v in enumerate(yon) if v < plan["EN_AZ_YON"]] + [f"eşleme dengesi: {OLCU_ADI[k]} ({'ölçülemedi' if den[k]['smd'] is None else tr(den[k]['smd'])})" for k in kotu]
        y.append(dict(alici_dunya=sum(b["oyun"]["alici"]["dunya"] for b in a), uygun=len(al), eslesen=len(es), dolu_blok=dolu, yon_uygun=[sum(q["yon"] == i for q in al) for i in range(4)], yon_eslesen=yon, neden=top(lambda b: b["esleme"]["neden"]),
                      sinif_alici=top(lambda b: b["oyun"]["alici"]["sinif"]), sinif_verici=top(lambda b: b["oyun"]["verici"]["sinif"]), grup4f=top(lambda b: {k: b["oyun"]["alici"]["grup4f"][k] + b["oyun"]["verici"]["grup4f"][k] for k in SU_GRUP}),
                      grup_once={g: sum(q["grup_once"] == g for q in al) for g in SU_GRUP}, sonraki_uygun=sum(b["oyun"]["alici"]["sonraki_uygun"] for b in a), verici_olay=sum(b["verici"]["olay"] for b in a), yuva_disi=sum(b["oyun"]["verici"]["yuva_disi"] for b in a),
                      benzersiz_verici_dunya=sum(b["verici"]["benzersiz_dunya"] for b in a), en_cok_kullanim=max(b["verici"]["en_cok_kullanim"] for b in a), maliyet={h: float(np.mean([q["es"][h]["maliyet"] for q in es])) if es else None for h in "UT"},
                      yurunur=sum(q["yurunur"] for q in es), denge=den, dengesiz=kotu, eksik=eksik, kalite=not eksik,
                      blok=[dict(uygun=b["esleme"]["uygun"], eslesen=b["esleme"]["eslesen"], yon=b["esleme"]["yon_eslesen"], benzersiz_verici=b["verici"]["benzersiz_dunya"], en_cok_kullanim=b["verici"]["en_cok_kullanim"],
                                 maliyet=float(np.mean([q["es"][h]["maliyet"] for q in b["alici"] if "es" in q for h in "UT"])) if b["esleme"]["eslesen"] else None, smd={k: v["smd"] for k, v in denge_ozeti([q for q in b["alici"] if "es" in q]).items()}) for b in a]))
    return y


def karar_olculeri(S, boot):
    """İlk adım: her koşul çifti için dağılım ölçüleri. S[akış][blok]: eşleşmiş satırlar."""
    al = lambda c, a: (lambda q: q["fark"][c][a] if c in q["fark"] else None)
    y = {}
    for a, b in CIFTLER:
        c = f"{a}-{b}"
        y[c] = {o: ort_olcu(S, al(c, o), boot) for o in ("Y", "tv", "kl", "logit", "en_olasi", "pay")}
        y[c]["Y_iki_yon_yurunur"] = ort_olcu(S, lambda q: q["fark"][c]["Y"] if c in q["fark"] and q["yurunur"] else None, boot)
    return dict(ciftler=y, Y={k: ort_olcu(S, lambda q: q["Y"].get(k), boot) for k in KOSUL})


OYUN_OLCUSU = dict(toparlanma=lambda q, k: dal_ort(q, k, "basari"), olum=lambda q, k: dal_ort(q, k, "olum"), toparlanma_sonrasi_olum=lambda q, k: dal_ort(q, k, "sonra_olum"), icme=lambda q, k: dal_ort(q, k, "icti"), su_gorme=lambda q, k: dal_ort(q, k, "su_gordu"),
                   son_hucreyi_gorme=lambda q, k: dal_ort(q, k, "son_hucre_gordu"), son_hucreden_icme=lambda q, k: dal_ort(q, k, "ayni_icti"), baska_sudan_icme=lambda q, k: dal_ort(q, k, "baska_icti"), ilk_icise_adim=ilk_icme_sinirli, hasar=lambda q, k: dal_ort(q, k, "hasar"))
OYUN_ADI = dict(toparlanma="toparlanma (su > 3, ölmeden)", olum="32 adımda ölüm", toparlanma_sonrasi_olum="toparlanıp sonra ölme", icme="en az bir kez içme", su_gorme="suyu yeniden görme", son_hucreyi_gorme="son görülen hücreyi yeniden görme",
                son_hucreden_icme="son görülen hücreden içme", baska_sudan_icme="başka sudan içme", ilk_icise_adim="ilk içişe adım (içmeyen 32)", hasar="can kaybı")


def oyun_olculeri(S, boot):
    duz = [q for a in S for b in a for q in b]
    y = dict(kosul={k: {o: ort_olcu(S, lambda q, f=f: f(q, k), boot) for o, f in OYUN_OLCUSU.items()} for k in DAL_KOSUL}, cift={f"{a}-{b}": {o: ort_olcu(S, lambda q, f=f: f(q, a) - f(q, b), boot) for o, f in OYUN_OLCUSU.items()} for a, b in OYUN_CIFT})
    y["ham"] = {k: dict(olay=len(duz), dal=int(sum(len(q["dal"][k]["basari"]) for q in duz)), **{a: int(sum(sum(q["dal"][k][a]) for q in duz)) for a in ("basari", "olum", "sonra_olum", "icti", "su_gordu", "son_hucre_gordu", "ayni_icti", "baska_icti", "belirsiz_icme", "hasar")},
                        en_az_bir_dalda=int(sum(any(q["dal"][k]["basari"]) for q in duz)), icenlerde_ilk_icme_ortanca=float(np.median(w)) if (w := [v for q in duz for v in q["dal"][k]["ilk_icme"] if v > 0]) else None) for k in DAL_KOSUL}
    return y


def sonda_ozeti(B, kal, boot):
    """Okuyucular: bütün uygun alıcılarda ve eşleşmiş alt kümede. Bir sınıf eksikse dört yön sonucu üretilmez."""
    eksik = [f"akış {r + 1}: {k['sonda']['eksik']}" for r, k in enumerate(kal) if "eksik" in k["sonda"]]
    y = dict(kalibrasyon=[k["sonda"]["sayi"] for k in kal], eksik=eksik)
    if eksik:
        return y
    for ad, sec in (("hepsi", lambda q: True), ("eslesen", lambda q: "es" in q)):
        S = [[[q for q in b["alici"] if sec(q)] for b in a] for a in B]
        say = [[sum(q["yon"] == i for b in a for q in b) for i in range(4)] for a in S]
        y[ad] = dict(sayi=say)
        if min(min(v) for v in say) == 0:
            y[ad]["eksik_sinif"] = True
            continue
        bir = lambda q, d: np.concatenate([np.eye(4)[q["yon"]] * d, np.eye(4)[q["yon"]]])
        for g in SONDA_GIRDI:
            dg = lambda q, g=g: float(q["sonda"][g][0] == q["yon"])
            y[ad][g] = dict(dogruluk=aralik_ozeti(tablo_kur(S, lambda q: bir(q, dg(q)), 8), dengeli_ist, boot), karisik=aralik_ozeti(tablo_kur(S, lambda q: bir(q, q["sonda"][g][2]), 8), dengeli_ist, boot),
                            capraz_entropi=ort_olcu(S, lambda q: -q["sonda"][g][1], boot), karisik_ce=ort_olcu(S, lambda q: -q["sonda"][g][3], boot))
        fark = lambda a, b: aralik_ozeti(tablo_kur(S, lambda q: np.concatenate([bir(q, a(q)), np.eye(4)[q["yon"]] * b(q)]), 12), dengeli_fark_ist, boot)
        d = lambda g: (lambda q: float(q["sonda"][g][0] == q["yon"]))
        y[ad]["m_ek_bilgi"], y[ad]["m_karisiktan"] = fark(d("temsil+m"), d("temsil")), fark(d("m"), lambda q: q["sonda"]["m"][2])
    return y


def m_istatistigi(B, kal, boot):
    """m'nin çeşitliliği, doygunluğu ve politika çıkışına katkısı; değerlendirme bloklarındaki bütün uygun alıcılardan."""
    al = [[b["alici"] for b in a] for a in B]
    es = [[[q for q in b if "es" in q] for b in a] for a in al]
    y = dict(satir={k: ort_olcu(al, lambda q: q["m"][k], boot) for k in ("norm", "ortalamadan", "en_yuksek", "ilk_iki", "katki_rms", "temel_rms", "yol_tv", "doygun_z", "doygun_r", "doygun_k", "ort_z", "ort_r", "ort_k")}, uzaklik={k: ort_olcu(es, lambda q: q["m_uzaklik"][k], boot) for k in ("U-K", "T-K", "U-T")}, akis=[])
    for a in B:
        n = sum(b["m_toplam"]["n"] for b in a)
        t, k = [np.sum([b["m_toplam"][q] for b in a], 0) for q in ("toplam", "kare")]
        v = k / n - np.square(t / n) if n else None
        y["akis"].append(dict(n=n, varyans=None if v is None else [float(x) for x in np.maximum(v, 0)], varyans_toplam=None if v is None else float(np.maximum(v, 0).sum()), ortalama_normu=None if v is None else float(np.sqrt(np.square(t / n).sum()))))
    y["yuzdelik"] = {k: [float(v) for v in np.percentile(w, [10, 50, 90])] if (w := [q["m"][k] for a in al for b in a for q in b if q["m"][k] is not None]) else None for k in ("en_yuksek", "ilk_iki", "katki_rms", "yol_tv", "ortalamadan")}
    return y


def tok_ozeti(B, S, boot, en_az):
    """Susuz olmayan ikincil grup ve susuz grupla gözlemsel farkı."""
    Z = [[b["tok"]["satir"] for b in a] for a in B]
    y = dict(alici=[sum(b["tok"]["alici"] for b in a) for a in B], eslesen=[sum(len(b) for b in a) for a in Z], cift={f"{a}-{b}": ort_olcu(Z, lambda q: q["Y"][a] - q["Y"][b], boot) for a, b in (("U", "T"), ("K", "T"), ("K", "S"))})
    y["yeterli"] = min(y["eslesen"]) >= en_az
    T = np.concatenate([tablo_kur(S, lambda q: (q["fark"]["U-T"]["Y"], 1.), 2), tablo_kur(Z, lambda q: (q["Y"]["U"] - q["Y"]["T"], 1.), 2)], 2)
    y["susuz_eksi_tok"] = aralik_ozeti(T, oran_farki_ist, boot)
    return y


def karar_ver(kol, kapsama, plan):
    """Önceden kayıtlı sözleşme. kol: E'nin ölçüleri. İkincil ölçüler hükmü yükseltemez."""
    Y, O = kol["karar"]["ciftler"]["U-T"]["Y"], kol["oyun"]["cift"]["K-T"]["toparlanma"]
    neden = [f"akış {r + 1}: {x}" for r, k in enumerate(kapsama) for x in k["eksik"]]
    for ad, o in (("yön duyarlılığı", Y), ("toparlanma", O)):
        if o["ortalama"] is None or o["ar975"] is None:
            neden.append(f"{ad}: en az bir akışta ölçülemedi")
        elif o["gecersiz_payi"] > plan["GECERSIZ"]:
            neden.append(f"{ad}: geçersiz yeniden örnekleme payı {yz(o['gecersiz_payi'])}")
    ham = [0 if o["ortalama"] is None else yon_destegi(o) for o in (Y, O)]       # kalite kapısı olmadan aralıkların işareti: yalnız bilgi, hükme girmez
    y_, o_ = ham if not neden else (0, 0)
    ut, ku, uty = kol["oyun"]["cift"]["U-T"]["toparlanma"], kol["oyun"]["cift"]["K-U"]["toparlanma"], None
    if neden:
        h = "BELİRSİZ"
    elif y_ > 0 and o_ > 0:
        uty = yon_destegi(ut, "95") > 0
        h = "YÖN DUYARLILIĞI VE OYUN YARARI DESTEKLENDİ" + ("" if uty else " (ortak mekanizma gösterilmedi)")
    elif y_ > 0:
        h = "YALNIZ YÖN DUYARLILIĞI DESTEKLENDİ"
    elif o_ > 0:
        h = "OYUN YARARI DESTEKLENDİ, YÖN MEKANİZMASI AÇIK"
    else:
        h = "BELİRSİZ"
    ters = [ad for ad, v in (("yön duyarlılığı", y_), ("toparlanma", o_)) if v < 0]
    if ters and h == "BELİRSİZ":
        h = "TERS YÖNDE ETKİ"
    return dict(hukum=h, yon=y_, oyun=o_, aralik_isareti=dict(yon=ham[0], oyun=ham[1]), ters=ters, kalite=not any(k["eksik"] for k in kapsama), neden=neden, ut_toparlanma_destegi=uty, ku_toparlanma=ku["ortalama"], yon_ozgullugu_sinirli=any(k["dengesiz"] for k in kapsama))


# ═════════════ 15 · Ön kontrol: yalnız ayrı deneme anahtarları, bilimsel sayı yazılmaz ═════════════
def surumler(M=None):
    y = {k: surum(k) for k in ("jax", "jaxlib", "flax", "craftax", "numpy", "scipy")}
    y.update(python=sys.version.split()[0])
    if M is not None:
        a = M.jax.devices()[0]
        y.update(aygit=str(a.device_kind), arka_uc=str(M.jax.default_backend()), cuda=str(getattr(getattr(a, "client", None), "platform_version", "bilinmiyor")).replace("\n", " ")[:120])
    return y


def kayit_farki(a, b):
    """İki kaydın (ayrık her şey aynı mı, en büyük ondalık farkı)."""
    if isinstance(a, dict) and isinstance(b, dict):
        y = [kayit_farki(a[k], b[k]) for k in a] if set(a) == set(b) else [(False, 0.)]
    elif isinstance(a, list) and isinstance(b, list):
        y = [kayit_farki(p, q) for p, q in zip(a, b)] if len(a) == len(b) else [(False, 0.)]
    elif type(a) is float and type(b) is float:
        return True, abs(a - b)
    else:
        return type(a) is type(b) and a == b, 0.
    return all(t for t, _ in y), max((f for _, f in y), default=0.)


class Sina:
    """Gerçek çekirdekte çalışan küçük sınamalar. Biri geçmezse deney başlamaz."""
    def __init__(self):
        self.gecen = []

    def __call__(self, ad, dogru):
        if not bool(dogru):
            raise DersHatasi(f"Çekirdek sınaması geçmedi: {ad}. Bilimsel sonuç üretilmedi.")
        self.gecen.append(ad)


def cekirdek_sinamalari(M, G, K, T):
    """Yön, uygunluk, takip, çatal ve yalıtımın kurulu gerçek JAX ve Craftax ile sınanması. K: E kopyası. T: tohum dizileri."""
    jax, jnp, s = M.jax, M.jnp, Sina()
    i32 = lambda *x: jnp.asarray(np.array(x, np.int32))
    s("eski tehlike okuması 256 durumda referansla aynı", np.abs(np.asarray(M.eski_oku(jnp.asarray(TUM_BIT, jnp.float32))) - eski_referans(T, TUM_BIT)).max() <= 1e-5)
    s("dört ana yön, eksen eşitliğinde yatay, sıfır vektör", np.asarray(G.yon_bul(i32([0, -5], [1, 3], [-4, 1], [6, -2], [3, 3], [-2, -2], [2, -2], [0, 0]))).tolist() == [0, 1, 2, 3, 1, 0, 0, -1])
    k, c = KRIZ_SINIF.index, []
    for yas in (0, 1, 8, 9, 32, 33):                      # su_yasi bir önceki karedeki yaşa bakar
        c.append(int(np.asarray(M.su_yasi(i32(yas - 1), jnp.asarray(np.array([yas == 0])))[1])[0]))
    s("gecikme sınırları 0/1/8/9/32/33", c == [0, 1, 1, 2, 2, 3])
    f = lambda u, g, kl, y: int(np.asarray(G.olay_sinifi(jnp.asarray(np.array([u])), i32(g), i32(kl), i32(y)))[0])
    s("uygunluk sınıfları ve önceliği", [f(False, 1, 32, 0), f(False, 2, 99, 3), f(True, 0, 1, -1), f(False, 0, 99, 1), f(False, 4, 99, 1), f(False, 3, 99, 1), f(False, 1, 31, 1), f(False, 1, 32, -1)]
      == [k("uygun"), k("uygun"), k("uyku"), k("su_gorunur"), k("hic_gorulmedi"), k("eski_33"), k("kalan_sure"), k("sifir_vektor")])
    # Yapay görüş: iki su hücresi; en yakını satır, sonra sütun sırasıyla
    o = np.zeros((3, 1345), np.float32); g = o[:, :1323].reshape(3, 7, 9, 21)
    g[0, 1, 4, M.su_blok] = g[0, 3, 6, M.su_blok] = g[1, 3, 2, M.su_blok] = g[1, 5, 4, M.su_blok] = 1
    var, sap = G.su_gor(jnp.asarray(o))
    s("görünen en yakın su: Manhattan, sonra satır, sonra sütun", np.asarray(var).tolist() == [True, True, False] and np.asarray(sap)[:2].tolist() == [[-2, 0], [0, -2]])
    # Gerçek oyunda dört yön: açık çimde bir adım, kayaya çarpınca sıfır yer değiştirme; ölçüm vektörü gerçek harekete uyar
    kd = G.kok("deneme", 0, 0, "dunya")
    o0, d0 = G.baslat(kd, jnp.arange(8, dtype=jnp.int32))
    from craftax.craftax_classic.constants import BlockType
    cim, tas = np.full((8, 64, 64), BlockType.GRASS.value, np.int32), BlockType.STONE.value
    for i, (r, q) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
        cim[4 + i, 32 + r, 32 + q] = tas
    cim[:, 32, 60] = M.su_blok
    bosalt = lambda m: m.replace(mask=jnp.zeros_like(m.mask))
    d = M.guclu(d0.replace(map=jnp.asarray(cim), player_position=jnp.asarray(np.full((8, 2), 32, np.int32)), zombies=bosalt(d0.zombies), cows=bosalt(d0.cows), skeletons=bosalt(d0.skeletons), arrows=bosalt(d0.arrows)))
    a = i32(1, 2, 3, 4, 1, 2, 3, 4)
    o1, d1, x = jax.jit(lambda k, d, o, a: M.oyna_k(jax.random.split(k, 8), d, o, a, 8))(G.kok("deneme", 0, 0, "cevre"), d, o0, a)
    s("dört hareket ve engele çarpma", (np.asarray(d1.player_position) - 32).tolist() == [[0, -1], [0, 1], [-1, 0], [1, 0], [0, 0], [0, 0], [0, 0], [0, 0]])
    s("yürünebilirlik", np.asarray(G.yurunebilir(d)).tolist() == [[True] * 4] * 4 + [[i != j for j in range(4)] for i in range(4)])
    q = dict(yas=jnp.full(8, 4, jnp.int32), hucre=jnp.asarray(np.tile(np.array([[32, 60]], np.int32), (8, 1))))
    q2, kk = G.takip(q, o1, d1)
    s("takip: görünmeyen suda yaş artar, vektör gerçek konumdan", np.asarray(kk["yas"]).tolist() == [5] * 8 and np.asarray(kk["vek"]).tolist() == [[0, 29], [0, 27], [1, 28], [-1, 28]] + [[0, 28]] * 4)
    # Gerçek su gözlemi: su görüşün kenarında görünür, bir adım ötede görünmez
    cim2 = cim.copy(); cim2[:, 32, 60] = BlockType.GRASS.value; cim2[:4, 32, 36] = M.su_blok; cim2[4:, 32, 37] = M.su_blok
    o2 = np.asarray(jax.jit(jax.vmap(M.env.get_obs))(d.replace(map=jnp.asarray(cim2))))
    var, sap = G.su_gor(jnp.asarray(o2, jnp.float32))
    s("görüş sınırı: 4 sütun ötede görünür, 5 sütun ötede görünmez", np.asarray(var).tolist() == [True] * 4 + [False] * 4 and np.asarray(sap)[0].tolist() == [0, 4])
    # Çatal: bitişik suya bakan, susuz kopyalar. Aynı koşul aynı sonucu verir; müdahale yalnız ilk m'yi değiştirir; verilen durum değişmez.
    R, B = M.PLAN["DAL_GRUP"], K["bellek"]
    al = lambda x: x[jnp.asarray(np.arange(R) % 4)]
    e0 = jax.tree_util.tree_map(al, d.replace(map=jnp.asarray(cim2), player_drink=jnp.full(8, 3, jnp.int32), player_direction=jnp.full(8, 2, jnp.int32)))
    oo = jax.jit(jax.vmap(M.env.get_obs))(e0).astype(jnp.float32)
    r = np.random.default_rng(4)
    ms = np.repeat(np.tanh(r.normal(size=(R, 1, DURUM))).astype(np.float32), 4, 1); ms[:, 1] = -ms[:, 1]
    once = agac_ozeti(dict(e=e0, o=oo))
    ver = (jnp.zeros((R, 21), jnp.float32), jnp.asarray(ms), jnp.asarray(np.tile(np.array([[32, 36]], np.int32), (R, 1))), jnp.arange(R, dtype=jnp.int32), G.kok("deneme", 0, 0, "dal-eylem"), G.kok("deneme", 0, 0, "dal-cevre"))
    y1, y2 = [{k: np.asarray(v) for k, v in jax.device_get(G.dallan(K["par"], B, G.maske("E"), e0, oo, *ver)).items()} for _ in range(2)]
    s("aynı çatal iki kez aynı oyunu verir ve kaynak durumu değiştirmez", all(np.array_equal(y1[k], y2[k]) for k in y1) and agac_ozeti(dict(e=e0, o=oo)) == once)
    sm = M.jax.device_get(M.tek_karar(K["par"], B, G.maske("E"), oo, ver[0], jnp.asarray(ms[:, 1])))
    s("müdahale ilk karara bir kez girer: m₁ = hücre(m_verilen)", en_buyuk(y1["ilk_m"][:, 1, 0], sm["m"]) <= DURUM_TOL and en_buyuk(politika(y1["ilk_logit"][:, 1, 0])[0], sm["lp"]) <= LP_TOL)
    s("çatal sonuçları tutarlı: toparlanan içmiştir, ölen dal durur", not (y1["basari"] & ~y1["icti"]).any() and (y1["canli"].sum(-1) == np.where(y1["olum"], y1["olum_adim"], M.PLAN["DAL_UFUK"])).all())
    return s.gecen


def kayitli_parti_denetimi(M, G, K, kaynak):
    """4F'nin saklı E partisi iki yoldan: (1) 4F'nin kendi ölçümü, aynı dünya ve eylem anahtarlarıyla; kayıtlı bütün tam sayılar aynı olmalı. (2) 4G toplayıcısı, aynı anahtarlarla."""
    t = kaynak.bek4f["tekrar"]
    e = kaynak.durum4f["isler"][t["is_"]]
    no = ANAHTAR[f"panel2_{t['akis']}"]
    y, _ = parti_olc(M, K["par"], K["bellek"], kol_maske(t["kol"], yeni=1), no, t["parti"])
    tam = [k for k in e if k not in ("odul", "maliyet")]
    n = len(e["uzunluk"])
    ayni = np.array([all(y[k][i] == e[k][i] for k in tam) for i in range(n)])
    f = {k: float(np.abs(np.array(y[k]) - np.array(e[k])).max()) for k in ("odul", "maliyet")}
    if set(y) != set(e) or not ayni.all() or f["odul"] > LP_TOL or f["maliyet"] > 1e-2:
        raise DersHatasi(f"4F'nin kayıtlı partisi ({t['is_']}) yeniden üretilemedi: {int(ayni.sum())}/{n} dünya aynı, ödül farkı {f['odul']:.1e}. Ortam: {surumler(M)}. Tolerans büyütülmedi.")
    R = dict(G.topla_4f(K["par"], K["bellek"], G.maske(t["kol"]), M.jax.random.fold_in(M.jax.random.PRNGKey(no), t["parti"])))
    R.pop("durum")
    H = M.jax.device_get(R)
    kriz = np.stack([sum(np.array(e[f"kriz_su_{g}_{q}"]) for q in KRIZ_SONUC) for g in SU_GRUP], 1)
    es = (H["uzunluk"] == np.array(e["uzunluk"])) & (H["olum"] == np.array(e["olum"])) & (H["icme"] == np.array(e["icme"])) & (H["grup_say"] == kriz).all(1)
    if int((~es).sum()) > EYLEM_SAPMA or H["ayrik"].any():
        raise DersHatasi(f"4G toplayıcısı 4F partisini yeniden üretemedi: {int(es.sum())}/{n} dünyada ömür, ölüm, içme ve kriz grubu aynı (izin verilen ayrılma {EYLEM_SAPMA}).")
    return dict(parti=t["is_"], dunya=n, alan=len(tam), birebir_dunya=int(ayni.sum()), odul_farki=f["odul"], maliyet_farki=f["maliyet"], toplayici_ayni_dunya=int(es.sum()), kriz=int(kriz.sum()))


def yol_denkligi(M, G, K, adim=48, n=16):
    """Aynı girdide 4G oyun döngüsü, 4F'nin tek kararı, 4F'nin dizi yürütmesi ve bağımsız NumPy hücresi."""
    jnp, jax = M.jnp, M.jax
    no = jnp.arange(n, dtype=jnp.int32)
    mk = G.maske("E")
    o, d = G.baslat(G.kok("deneme", 0, 0, "dunya"), no)
    z = G.iz(K["par"], K["bellek"], mk, o, d, G.kok("deneme", 0, 0, "eylem"), G.kok("deneme", 0, 0, "cevre"), no, jnp.arange(adim, dtype=jnp.int32))
    canli = np.asarray(z["canli"])
    duz = lambda x: x.reshape((adim * n,) + x.shape[2:])
    t = M.tek_karar(K["par"], K["bellek"], mk, duz(z["obs"]), duz(z["gecici"]), duz(z["m"]))
    bas = jnp.asarray(np.arange(adim)[:, None] == np.zeros((1, n)))
    q = M.dizi_calistir(K["par"], K["bellek"], mk, z["obs"], z["gecici"], bas)
    s = canli.ravel()
    al = lambda x: np.asarray(x).reshape((adim * n,) + np.asarray(x).shape[2:] if np.asarray(x).ndim > 2 else (adim * n, -1))[s]
    lp = politika(al(duz(z["logit"])))[0]
    x = np.asarray(G.temsil(K["par"], K["bellek"], mk, duz(z["obs"]), duz(z["gecici"]))["x"]).reshape(adim, n, -1)
    mb, kb, _ = hucre_bagimsiz(K["par"], x, np.asarray(z["gecici"]), np.zeros((adim, n), bool), np.zeros((n, DURUM)), 1.)
    y = dict(satir=int(s.sum()), tek_logit=en_buyuk(al(duz(z["logit"])), np.asarray(t["logit"])[s]), tek_lp=en_buyuk(lp, np.asarray(t["lp"])[s]), tek_m=en_buyuk(al(duz(z["m2"])), np.asarray(t["m"])[s]), dizi_lp=en_buyuk(lp, np.asarray(q["lp"])[s]), dizi_m=en_buyuk(al(duz(z["m"])), np.asarray(q["m_once"])[s]),
             bagimsiz_m=en_buyuk(al(duz(z["m"])), mb.reshape(adim * n, -1)[s]), bagimsiz_logit=en_buyuk(np.asarray(t["logit"])[s] - np.asarray(G.kapilar(K["par"], K["bellek"], mk, duz(z["obs"]), duz(z["gecici"]), duz(z["m"]))["temel"])[s], kb.reshape(adim * n, -1)[s]))
    if max(y["tek_lp"], y["dizi_lp"]) > LP_TOL or max(y["tek_m"], y["dizi_m"], y["bagimsiz_m"]) > DURUM_TOL or y["tek_logit"] > LP_TOL or y["bagimsiz_logit"] > LP_TOL:
        raise DersHatasi(f"4F ve 4G değerlendirme yolları aynı girdide ayrıldı: {y}")
    # Gövde temsili h yalnız gözlemin işlevi mi?
    h = lambda gc, B: np.asarray(G.temsil(K["par"], B, mk, duz(z["obs"]), gc)["h"])
    bos = {k: jnp.zeros_like(v) for k, v in K["bellek"].items()}
    y["h_gecmisten_bagimsiz"] = max(en_buyuk(h(duz(z["gecici"]), K["bellek"]), h(jnp.zeros_like(duz(z["gecici"])), K["bellek"])), en_buyuk(h(duz(z["gecici"]), K["bellek"]), h(duz(z["gecici"]), bos)))
    if y["h_gecmisten_bagimsiz"] != 0:
        raise DersHatasi("Eşlemede kullanılan gözlem temsili kısa bağlama veya yuvalara bağlı çıktı.")
    return y


def dunyalari_denetle(M, G, plan, kanca=lambda ad: None):
    """4G'nin bütün başlangıç haritaları kendi içinde ve 4F ile erişilebilir eski listelerin haritalarından ayrık mı? Kol anahtara girmediğinden her harita bir kez sayılır."""
    jax, jnp, g, gorulen = M.jax, M.jnp, {}, {}

    def ekle_(ad, v, eski):
        for q in v:
            if q in gorulen and not (eski and gorulen[q][1]):
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gorulen[q][0]}. Deney durduruldu.")
            gorulen.setdefault(q, (ad, eski))
        g[ad] = dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest())
    for amac, r, b, n in isler_listesi(plan):
        k = []
        for i in range(0, n, plan["PARTI"]):
            k += dunya_kimlikleri(G.baslat(G.kok(amac, r, b, "dunya"), jnp.arange(i, min(i + plan["PARTI"], n), dtype=jnp.int32))[1].map)
        ekle_(f"{amac}/{r}/{b}", k, False)
    kanca("dunya")
    harita = {n: jax.jit(lambda k, n=n: M.dogur(k, n)[1].map) for n in {M.A["N"], M.A["OLC_N"]}}
    for ad, no in OLCUM_SETLERI.items():
        ekle_(f"resmi_{ad}", dunya_kimlikleri(harita[M.A["OLC_N"]](jax.random.split(jax.random.PRNGKey(no))[0])), True)
    for no, n in ESKI_PANEL.items():
        ekle_(f"eski_panel_{no}", sum((dunya_kimlikleri(harita[M.A["OLC_N"]](jax.random.split(jax.random.fold_in(jax.random.PRNGKey(no), q))[0])) for q in range(n)), []), True)
    for no in ESKI_EGITIM:
        ekle_(f"eski_egitim_{no}", dunya_kimlikleri(harita[M.A["N"]](jax.random.split(jax.random.PRNGKey(no))[0])), True)
    yeni = sum(v["n"] for k, v in g.items() if not k.startswith(("eski", "resmi")))
    return dict(ozet=g, yeni_dunya=yeni, eski_dunya=sum(v["n"] for v in g.values()) - yeni, cakisma=0)


def on_kontrol(M, G, kaynak, gpu_sart):
    """Deney klasörüne ve kaynağa yazmaz. Bilimsel sayı döndürmez: yalnız farklar, süreler ve bellek."""
    R, b0, pl = {}, time.monotonic(), M.PLAN
    K = kaynak.kopya(M, 1, "E")
    if gpu_sart and not any(q in str(K["par"]["orta_w"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Ağırlıklar GPU'da değil. CPU'ya sessizce geçilmedi.")
    R["cekirdek"] = cekirdek_sinamalari(M, G, K, tohum_oku(kaynak.tohum)[0])
    yaz(f"  Gerçek JAX + Craftax çekirdek sınamaları: {len(R['cekirdek'])} geçti")
    R["parti"] = kayitli_parti_denetimi(M, G, K, kaynak)
    yaz(f"  4F'nin kayıtlı E partisi yeniden üretildi: {R['parti']['birebir_dunya']}/{R['parti']['dunya']} dünya, {R['parti']['alan']} alan birebir; 4G toplayıcısı {R['parti']['toplayici_ayni_dunya']}/{R['parti']['dunya']}")
    R["yol"] = yol_denkligi(M, G, K)
    # Tam boy bir blok, ayrı deneme anahtarları. Birinci çalışma derlemeyi içerir; ikincisi hızı verir ve aynı kaydı üretmelidir.
    kal = dict(olcek={k: 1. for k in ESLEME_OLCUSU}, ortalama_m=[0.] * DURUM, sonda=dict(eksik="deneme"))
    sure, kayit = [], []
    for _ in range(2):
        b = time.monotonic()
        kayit.append(json.loads(json.dumps(blok_isi(M, G, K, kal, 0, "E", 0, "deneme"))))
        sure.append(time.monotonic() - b)
    tam, fark = kayit_farki(*kayit)
    if not tam or fark > LP_TOL:
        raise DersHatasi(f"Aynı deneme bloğu iki çalışmada aynı kaydı vermedi (ayrık alanlar aynı: {tam}, ondalık fark {fark:.1e}). Sonuçlar yeniden üretilebilir değil.")
    q, R["yineleme_farki"] = kayit[0]["esleme"], fark
    kopya_denetle(K)
    blok = len(KOLLAR) * pl["AKIS"] * pl["BLOK"]
    kal_p = len(KOLLAR) * pl["AKIS"] * -(-pl["KAL_DUNYA"] // pl["PARTI"]) + pl["AKIS"] * -(-pl["C_DUNYA"] // pl["PARTI"])
    dk = lambda s: round(s / 60 * 1.15, 1)
    R.update(blok_ilk_sn=round(sure[0], 1), blok_sn=round(sure[1], 2), derleme_sn=round(sure[0] - sure[1], 1), deneme_boyu=dict(uygun=q["uygun"], eslesen=q["eslesen"]), vram=vram(M.jax), ana_bellek=ana_bellek(), sure_sn=round(time.monotonic() - b0, 1),
             is_sayisi=dict(kalibrasyon=len(KOLLAR) * pl["AKIS"], blok=blok, yalitim=pl["AKIS"], oyun_partisi=blok + kal_p), tahmini_dakika=dict(oyun_ve_catal=dk(blok * sure[1] + kal_p * sure[1]), okuyucular_dunya_denetimi_ve_rapor=3.))
    kaynak.denetle()
    yaz(f"Ön kontrol GEÇTİ · {R['sure_sn']:.0f} sn · derleme ≈ {R['derleme_sn']:.0f} sn · tam boy blok {R['blok_sn']:.1f} sn · VRAM en çok {R['vram']}")
    yaz(f"İş sayısı: {R['is_sayisi']} · tahmini süre ≈ {sum(R['tahmini_dakika'].values()):.0f} dk")
    return R


# ═════════════ 16 · Deneyin yürütülmesi: iş başına bir doğrulanmış küçük kayıt ═════════════
RAPOR_DOSYALARI = (f"{DERS}.json", f"{DERS}.md", f"README_{DERS}_taslak.md")
KOD_DOSYASI = "Dibekgoz_006B_Ders4G_T4.py"


def isler_sirasi(plan):
    """Beklenen bütün işler. E ve D akış içinde art arda; bloklar arasında öğrenme yoktur."""
    y = ["dunyalar"]
    for r in range(1, plan["AKIS"] + 1):
        for kol in KOLLAR:
            y += [f"kalibrasyon_{kol}_{r}"] + [f"blok_{kol}_{r}_{b:02d}" for b in range(plan["BLOK"])]
        y.append(f"yalitim_C_{r}")
    return y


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
            d = [q for q in (self._ham(p.name) for p in sorted(klasor.yol.glob("*.json")) if p.name.startswith(("dunyalar", "kalibrasyon_", "blok_", "yalitim_"))) if q]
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


def deney_yurut(kok, A, plan, kaynak_bek, ders4f, *, gpu_sart=True, zorla=False, yalniz_prova=False, kanca=None, motor=None):
    """Bütün akış. kanca(ad): testlerin belirli noktada kesinti üretmesi içindir."""
    kanca = kanca or (lambda ad: None)
    kaynak = Kaynak(kok, kaynak_bek, ders4f, A)
    q = kaynak.bulgu
    yaz(f"Kaynaklar doğrulandı · {OGRENCI} · 4F koşusu {ders4f['deney']} · {len(kaynak.iz) + len(kaynak.eski_iz)} dosya izleniyor · yalnız okunur")
    yaz(f"4F başlangıç bulgusu yeniden hesaplandı: ortak gözlemlerde {q['ortak']['satir']} satırda sıfırlama {q['ortak']['sifir']}, başka dünya {q['ortak']['baska']}; kendi oyununda {q['kendi']['satir']} satırda {q['kendi']['sifir']} ve {q['kendi']['baska']}")
    deney, yapi = kimlik_kur(A, plan, kaynak_bek, ders4f)
    klasor = Klasor(kok, deney)
    if (klasor.yol / "TAMAM.json").is_file():
        return bitmis_deney(klasor, kaynak, yapi)
    if gpu_sart:
        import jax
        if jax.default_backend() != "gpu":
            raise DersHatasi("JAX GPU görmüyor. Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU seç ve aynı hücreyi yeniden çalıştır. CPU'da başlatılmadı.")
    M = motor or motor_kur(A, tohum_oku(kaynak.tohum)[0])
    M.PLAN = dict(plan, **ders4f["plan"])                      # PPO_1, PPO_2 yalnız 4F kaydının Adam sayaçlarını doğrulamak içindir
    G = arac_kur(M)
    ortam = surumler(M)
    yaz("Ortam: " + " · ".join(f"{k} {v}" for k, v in ortam.items()))
    ayri = {k: (ortam.get(k), v) for k, v in ders4f["ortam"].items() if ortam.get(k) != v}
    if ayri:
        yaz(f"Not: ortam 4F'den farklı ({ayri}). Kurulum değiştirilmedi; kayıtlı 4F partisi birebir çıkmazsa deney başlamaz.")
    yaz("▶ Ön kontrol (deney klasörüne ve kaynağa yazmaz)")
    prova = dict(on_kontrol(M, G, kaynak, gpu_sart), ortam=ortam)
    kanca("prova")
    if yalniz_prova:
        yaz("YALNIZ_PROVA açık: gerçek pilot başlatılmadı.")
        return None
    klasor.oturum_ac(zorla)
    D = None
    try:
        if (klasor.yol / "yapilandirma.json").is_file():
            if klasor.json_oku("yapilandirma.json") != yapi:
                raise Cakisma("Deney klasöründeki protokol bu kodunkiyle aynı değil.")
        else:
            klasor.json_yaz("yapilandirma.json", yapi)         # Hipotez, eşik, kural ve anahtar planı ilk ölçümden önce mühürlenir.
        D = Isler(klasor, ortam)
        if not (klasor.yol / D.dosya("on_kontrol")).is_file():
            klasor.json_yaz(D.dosya("on_kontrol"), json.loads(json.dumps(prova)))
        return _pilot(M, G, kaynak, klasor, yapi, D, kanca)
    except Exception as h:                                     # kesinti (KeyboardInterrupt) teknik hata sayılmaz
        durdu_yaz(klasor, D, h)
        raise
    finally:
        klasor.kapat()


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


def _pilot(M, G, kaynak, klasor, yapi, D, kanca):
    plan, bas = yapi["plan"], time.monotonic()
    sira = isler_sirasi(plan)
    var = sum((klasor.yol / D.dosya(a)).is_file() for a in sira)
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum']} · kayıtlı iş {var}/{len(sira)} · klasör {DERS}/{klasor.yol.name}")
    dun = D.yap("dunyalar", lambda: dunyalari_denetle(M, G, plan, kanca))
    yaz(f"  Dünya çakışması yok: {dun['yeni_dunya']} yeni, {dun['eski_dunya']} eski harita")
    sure = []

    def is_(ad, f):
        yeni = not (klasor.yol / D.dosya(ad)).is_file()
        kanca(ad)
        b = time.monotonic()
        y = D.yap(ad, f)
        if yeni:
            sure.append(time.monotonic() - b)
            kalan = sum(not (klasor.yol / D.dosya(a)).is_file() for a in sira)
            if ad.startswith("blok"):
                yaz(f"  {ad} · uygun {y['esleme']['uygun']}, eşleşen {y['esleme']['eslesen']} · kalan {kalan} iş ≈ {kalan * float(np.median(sure)) / 60:.0f} dk")
        return y
    for r in range(1, plan["AKIS"] + 1):
        kaynak.denetle()
        yaz(f"\n▶ Akış {r}/{plan['AKIS']} · geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM en çok {vram(M.jax)}")
        for kol in KOLLAR:
            P = kaynak.kopya(M, r, kol)
            kal = is_(f"kalibrasyon_{kol}_{r}", lambda: kalibrasyon_isi(M, G, P, r, kol))
            if kal["agirlik"] != P["agirlik"]:
                raise DersHatasi("Kalibrasyon başka bir kopyaya ait.")
            yaz(f"  {kol} · kalibrasyon: {kal['olay']} uygun olay, yönler {kal['sonda']['sayi']}" + (f" · okuyucu eksik: {kal['sonda']['eksik']}" if "eksik" in kal["sonda"] else ""))
            for b in range(plan["BLOK"]):
                ad = f"blok_{kol}_{r}_{b:02d}"
                is_(ad, lambda: blok_isi(M, G, P, kal, r, kol, b, kanca=lambda q: kanca(f"{q}/{ad}")))
                kanca(f"yazildi/{ad}")
        P = kaynak.kopya(M, r, "C")
        is_(f"yalitim_C_{r}", lambda: yalitim_isi(M, G, P, r))
    kaynak.denetle()
    D.v.update(vram=vram(M.jax), ana_bellek=ana_bellek())
    D.kaydet()
    yaz("\n▶ Karar ve rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v["deneme"], kanca)


def kayitlari_topla(klasor, yapi, deneme):
    """Rapor yalnız diskteki doğrulanmış kayıtlardan üretilir. Eksik, fazla, çift, yer değiştirmiş veya başka kopyaya ait kayıt hükmü durdurur."""
    plan, ek = yapi["plan"], "" if deneme == 1 else f".deneme{deneme}"
    sira = isler_sirasi(plan)
    bek = {f"{a}{ek}.json" for a in sira}
    var = {p.name for p in klasor.yol.glob("*.json") if p.name.startswith(("dunyalar", "kalibrasyon_", "blok_", "yalitim_")) and (".deneme" in p.name) == (deneme != 1) and (deneme == 1 or p.name.endswith(f"{ek}.json"))}
    if var != bek:
        raise BozukKayit(f"İş kayıtları beklenenle aynı değil. Eksik: {sorted(bek - var)[:5]} · fazla: {sorted(var - bek)[:5]}. Hüküm verilmedi.")
    y, ortam = {}, None
    for a in sira:
        q = klasor.json_oku(f"{a}{ek}.json")
        if q["is_"] != a or q["deney"] != klasor.yol.name or q["deneme"] != deneme or (ortam not in (None, q["ortam"])):
            raise BozukKayit(f"{a} kaydı başka bir işe, denemeye veya ortama ait. Hüküm verilmedi.")
        ortam, y[a] = q["ortam"], q["veri"]
    for r in range(1, plan["AKIS"] + 1):
        for kol in KOLLAR:
            k = y[f"kalibrasyon_{kol}_{r}"]
            for b in range(plan["BLOK"]):
                q = y[f"blok_{kol}_{r}_{b:02d}"]
                if (q["akis"], q["kol"], q["blok"], q["agirlik"]) != (r, kol, b, k["agirlik"]) or q["dunya_ozeti"] != y["dunyalar"]["ozet"][f"blok/{r}/{b}"]["sha256"]:
                    raise BozukKayit(f"blok_{kol}_{r}_{b:02d} beklenen dünya veya kopyaya ait değil. Hüküm verilmedi.")
                blok_denetle(q, plan, f"blok_{kol}_{r}_{b:02d}")
            if k["dunya_ozeti"] != y["dunyalar"]["ozet"][f"kalibrasyon/{r}/0"]["sha256"]:
                raise BozukKayit("Kalibrasyon dünyaları plandakiyle aynı değil.")
        if y[f"yalitim_C_{r}"]["dunya_ozeti"] != y["dunyalar"]["ozet"][f"yalitim/{r}/0"]["sha256"]:
            raise BozukKayit("Yalıtım dünyaları plandakiyle aynı değil.")
    return y, ortam


def blok_denetle(q, plan, ad):
    """Bir blok kaydının iç tutarlılığı: roller, tekil alıcılar, sayaçlar, karşıt yönler, verici sınırı, tekrar sayısı ve sonluluk."""
    al, kul = q["alici"], {}
    es = [x for x in al if "es" in x]
    kotu = []
    if len({x["dunya"] for x in al}) != len(al) or any(not 0 <= x["dunya"] < plan["ALICI"] for x in al):
        kotu.append("alıcı dünyaları")
    if len(al) != q["esleme"]["uygun"] or len(es) != q["esleme"]["eslesen"] or sum(q["esleme"]["neden"].values()) != len(al) or q["oyun"]["alici"]["uygun_dunya"] != len(al):
        kotu.append("sayaçlar")
    if q["oyun"]["alici"]["dunya"] != plan["ALICI"] or q["oyun"]["verici"]["dunya"] != plan["BLOK_DUNYA"] - plan["ALICI"]:
        kotu.append("rol sayıları")
    for o in ("alici", "verici"):
        if sum(q["oyun"][o]["sinif"].values()) != sum(q["oyun"][o]["grup4f"].values()):
            kotu.append("kriz sınıfları")
    for x in es:
        U, T = x["es"]["U"], x["es"]["T"]
        for h in (U, T):
            kul[h["dunya"]] = kul.get(h["dunya"], 0) + 1
        if U["yon"] != x["yon"] or T["yon"] != x["yon"] ^ 1 or U["dunya"] == T["dunya"] or min(U["dunya"], T["dunya"]) < plan["ALICI"] or len({U["su"], T["su"], x["su"]}) != 1 or len({int(dilim(h["gecikme"])) for h in (U, T, x)}) != 1:
            kotu.append("eşleme kuralı")
        if set(x["dal"]) != set(DAL_KOSUL) or any(len(x["dal"][k][a]) != plan["TEKRAR"] for k in DAL_KOSUL for a in DAL_ALAN):
            kotu.append("çatal tekrarları")
        if not np.isfinite([*x["Y"].values(), *(v for f in x["fark"].values() for v in f.values())]).all():
            kotu.append("sonlu olmayan sayı")
    if kul and max(kul.values()) > plan["VERICI_KULLANIM"]:
        kotu.append("verici kullanım sınırı")
    if kotu:
        raise BozukKayit(f"{ad} kaydı tutarsız ({', '.join(sorted(set(kotu)))}). Hüküm verilmedi.")


def veri_dosyalari(klasor, yapi, deneme):
    ek = "" if deneme == 1 else f".deneme{deneme}"
    return ["yapilandirma.json"] + [f"{a}{ek}.json" for a in ("on_kontrol", *isler_sirasi(yapi["plan"]))]


def raporu_bitir(klasor, kaynak, yapi, deneme, kanca=lambda ad: None):
    C, dos = rapor_uret(klasor, yapi, deneme)
    kanca("rapor_hazir")
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    ek = []
    try:
        klasor.yaz(KOD_DOSYASI, kendi_kodu().encode()); ek = [KOD_DOSYASI]
    except DersHatasi as h:
        yaz(f"Uyarı: {h}")
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, deneme=deneme, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(klasor, yapi, deneme), *RAPOR_DOSYALARI, *ek]}, kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz)))
    goster(C, klasor)
    return C


def kendi_kodu():
    """Yürüyen hücrenin kendisi; koşu klasörüne kopyası konur."""
    try:
        k = get_ipython().user_ns["In"][-1]
        if KOD_OZETI in k and "def blok_isi(" in k:
            return k
    except Exception:
        pass
    try:
        return Path(__file__).read_text("utf-8")
    except (NameError, OSError):
        raise DersHatasi("Hücrenin kendi kodu okunamadı; koşu klasörüne kopyalanamadı. Kod özeti yapılandırmada kayıtlı.") from None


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


# ═════════════ 17 · Rapor: yalnız diskteki doğrulanmış kayıtlardan ═════════════
def denetim_ozeti(B):
    """Blok denetimlerinin en kötü değerleri. Hepsi blok anında sınandı; burada yalnız özetlenir."""
    d = [b["denetim"] for a in B for b in a]
    yol, dal = [q["yol"] for q in d if q["yol"]["satir"]], [q["dal"] for q in d if q["dal"]["alici"]]
    en = lambda L, k: max((q[k] for q in L), default=None)
    return dict(satir=sum(q["satir"] for q in yol), sahte_karar=max((v for v in (en(yol, "sahte"), en(dal, "sahte_ilk")) if v is not None), default=None), kapali_yolda_m_etkisi=en(yol, "kapali_yolda_m_etkisi"), kapali_ile_sifir=en(yol, "kapali_ile_sifir"), oyun_ile_lp=en(yol, "oyun_ile_lp"), dal_ilk_karar_lp=en(dal, "ilk_karar_lp"), dal_ilk_m=en(dal, "ilk_m"),
                sahte_oyun_ayrilan=sum(q["sahte_oyun"] for q in dal), konumla_ayrilan=sum(q["konumla_ayrilan"] for q in dal), konum_paydasi=sum(q["konum_paydasi"] for q in dal))


def sonuc_kur(klasor, yapi, deneme):
    I, ortam = kayitlari_topla(klasor, yapi, deneme)
    plan, boot = yapi["plan"], yapi["plan"]["BOOT"]
    ak = range(1, plan["AKIS"] + 1)
    C = dict(sema=SONUC_SEMA, deney=klasor.yol.name, deneme=deneme, ortam=ortam, kod=yapi["kod"], plan=plan, bulgu4f=yapi["ders4f"]["bulgu"], kapsama={}, kollar={}, denetim={}, dunyalar=I["dunyalar"], yalitim=[I[f"yalitim_C_{r}"] for r in ak])
    for kol in KOLLAR:
        B = [[I[f"blok_{kol}_{r}_{b:02d}"] for b in range(plan["BLOK"])] for r in ak]
        kal = [I[f"kalibrasyon_{kol}_{r}"] for r in ak]
        S = [[[q for q in b["alici"] if "es" in q] for b in a] for a in B]
        C["kapsama"][kol] = kapsama_ozeti(B, plan)
        C["kollar"][kol] = dict(karar=karar_olculeri(S, boot), oyun=oyun_olculeri(S, boot), tok=tok_ozeti(B, S, boot, plan["TOK_EN_AZ"]), sonda=sonda_ozeti(B, kal, boot), m=m_istatistigi(B, kal, boot),
                                kalibrasyon=[dict({k: q[k] for k in ("olay", "olcek", "oyun", "agirlik", "kopya")}, yon=q["sonda"]["sayi"], ortalama_m_normu=None if q["ortalama_m"] is None else float(np.sqrt(np.square(q["ortalama_m"]).sum())), m_varyans=q["m_varyans"]) for q in kal])
        C["denetim"][kol] = denetim_ozeti(B)
    C["karar"] = karar_ver(C["kollar"]["E"], C["kapsama"]["E"], plan)
    C["karar"]["yorum"] = yorumla(C)
    C["calisma"] = klasor.json_oku("on_kontrol.json" if deneme == 1 else f"on_kontrol.deneme{deneme}.json")
    return C


def pu(x, n=2):
    """Oran → yüzde puan."""
    return "ölçülemedi" if x is None else tr(100 * x, n)


def pa(a, n=2):
    return "[ölçülemedi]" if a is None else f"[{pu(a[0], n)}; {pu(a[1], n)}]"


def uyum(o, ne):
    """Aralığın hangi büyüklükteki etkilerle uyumlu olduğu, sade Türkçe."""
    a = o["ar95"]
    if a is None:
        return f"{ne} için aralık ölçülemedi."
    f = lambda v: f"{pu(abs(v))} puan {'azalma' if v < 0 else 'artış'}"
    return f"{ne}: %95 aralık {f(a[0])} ile {f(a[1])} arasındaki gerçek etkilerle uyumlu" + (". Sıfırı kapsaması etki olmadığını göstermez." if a[0] <= 0 <= a[1] else ".")


def yorumla(C):
    """Önceden kayıtlı yorum kuralları. Cümleler ölçülen sayılardan seçilir."""
    k, E, y = C["karar"], C["kollar"]["E"], []
    c, o = E["karar"]["ciftler"], E["oyun"]["cift"]
    es, isr = sum(q["eslesen"] for q in C["kapsama"]["E"]), {1: "pozitif", 0: "belirsiz", -1: "negatif"}
    if k["neden"]:
        y.append("Asgari veri kalitesi veya geçerlilik koşulu sağlanmadı; ana hüküm bu yüzden BELİRSİZ: " + "; ".join(k["neden"][:6]) + (f" ve {len(k['neden']) - 6} neden daha" if len(k["neden"]) > 6 else "") + f". Bu bir teknik hata değildir; ölçüler yine de aşağıdadır. Kalite kapısı sayılmadan aralıkların işareti (hükme girmez): yön duyarlılığı {isr[k['aralik_isareti']['yon']]}, toparlanma {isr[k['aralik_isareti']['oyun']]}.")
    if k["yon"] > 0 and k["oyun"] <= 0:
        y.append("Yalnız yön duyarlılığı desteklendi: yönü uyumlu geçmiş, ters geçmişe göre alıcının yön tercihini artırıyor. Gerçek geçmişin oyunda toparlanmaya yardımı gösterilmedi.")
    if k["oyun"] > 0 and k["yon"] <= 0:
        y.append("Gerçek geçmiş oyunda ters geçmişten iyi, ama ilk kararda yön duyarlılığı gösterilmedi. Yabancı durum genel olarak bozucu olabilir; özgül yön mekanizması açık.")
    if k["yon"] > 0 and k["oyun"] > 0:
        y.append("İki birincil ölçü de pozitif. " + ("U−T toparlanma farkı da destekleniyor; bu, yön içeriğinin oyuna yansımasıyla uyumlu." if k["ut_toparlanma_destegi"] else "U−T toparlanma farkı desteklenmediği için iki bulgunun aynı mekanizmadan geldiği ileri sürülmüyor.") + f" K−U toparlanma farkı {pu(o['K-U']['toparlanma']['ortalama'])} puan.")
    if k["ters"]:
        y.append("Güvenilir TERS etki: " + ", ".join(k["ters"]) + ". Beklenen yönün aksine.")
    if k["yon_ozgullugu_sinirli"]:
        y.append("Eşleme dengesi en az bir akışta sağlanmadı (|SMD| > 0,20 veya ölçülemedi): " + "; ".join(f"akış {r + 1}: {', '.join(OLCU_ADI[x] for x in q['dengesiz'])}" for r, q in enumerate(C["kapsama"]["E"]) if q["dengesiz"]) + ". Yön özgüllüğü yorumu sınırlı; U ile T yön dışında da farklılaşıyor olabilir.")
    KS, KO, UT = [yon_destegi(c[q]["Y"], "95") if c[q]["Y"]["ortalama"] is not None else 0 for q in ("K-S", "K-O", "U-T")]
    if KS and not KO and not UT:
        y.append("K−S ayrışıyor, K−O ve U−T ayrışmıyor: sıfırlamanın etkisi yön içeriğinden çok genel etkinleşme düzeyinden geliyor olabilir.")
    s = E["sonda"].get("hepsi", {})
    if s.get("m_ek_bilgi") and s["m_ek_bilgi"]["ortalama"] is not None:
        ek, tek = yon_destegi(s["m_ek_bilgi"], "95") > 0, yon_destegi(s["m_karisiktan"], "95") > 0
        if (ek or tek) and k["yon"] <= 0:
            y.append(("Doğrusal okuyucu m'den, m dışındaki temsilde bulunmayan yön bilgisi okuyor" if ek else "Doğrusal okuyucu m'den yönü şansın üstünde okuyor, ama öteki temsile göre ek bilgi göstermedi") + "; yön duyarlılığı ise gösterilmedi. " + ("Bilginin karar yoluna bağlanması" if ek else "Bilginin öteki girdide de bulunması") + " olası açıklama. Okunabilmesi ağın kullandığını ispatlamaz.")
        elif not ek and not tek:
            y.append("Doğrusal okuyucu m'den yön bilgisini şansın üstünde okuyamadı. Bu, temsil sorununa işaret edebilir; doğrusal olmayan bilgiyi dışlamaz.")
    elif E["sonda"].get("eksik"):
        y.append("Yön okuyucusu eksik: " + "; ".join(E["sonda"]["eksik"]) + ".")
    if es:
        y.append(uyum(c["U-T"]["Y"], "Yön tercihi (U−T)"))
        y.append(uyum(o["K-T"]["toparlanma"], "Toparlanma (K−T)"))
    return y


def rapor_yaz(C):
    k, plan, s = C["karar"], C["plan"], []
    E, KE = C["kollar"]["E"], C["kapsama"]["E"]

    def tablo(bas, satir):
        s.extend(["", "| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas), *("| " + " | ".join(str(x) for x in q) + " |" for q in satir), ""])
    P = lambda o, n=2: f"{pu(o['ortalama'], n)} {pa(o['ar95'], n)}"
    N = lambda o, n=2: f"{tr(o['ortalama'], n)} {ar_(o['ar95'], n)}"
    bol = lambda a, b: "ölçülemedi" if a["ortalama"] is None or not b["ortalama"] else yz(a["ortalama"] / b["ortalama"])
    yuz = lambda v: "ölçülemedi" if v is None else " / ".join(pu(x, 1) for x in v)
    c, o, ham = E["karar"]["ciftler"], E["oyun"]["cift"], E["oyun"]["ham"]
    es, uy = [q["eslesen"] for q in KE], [q["uygun"] for q in KE]
    Y, O = c["U-T"]["Y"], o["K-T"]["toparlanma"]
    s += ["# Dibekgoz 006B · Ders 4G: Geçmişin içeriği kararı ve suya dönüşü etkiliyor mu?", "", f"**Hüküm: {k['hukum']}.**" + (f" Ters yönde güvenilir etki: {', '.join(k['ters'])}." if k["ters"] else ""), "",
          *([] if sum(es) else ["- **Uygun ve tam eşleşmiş E olayı oluşmadı.** Karar ve oyun ölçüleri bu yüzden ölçülemedi; aşağıdaki sayılar yalnız kapsamadır."]),
          f"- **Karar.** Susuz ve suyu göremeyen {sum(es)} eşleşmiş E anında, yönü uyumlu yabancı geçmiş ters geçmişe göre suya doğru hareket tercihini {pu(Y['ortalama'])} puan değiştirdi; %95 {pa(Y['ar95'])}, iki birincil soru için düzeltilmiş %97,5 {pa(Y['ar975'])}, t(3) {pa(Y['t975'])}.",
          f"- **En olası eylem** U ile T arasında anların %{pu(c['U-T']['en_olasi']['ortalama'])} kadarında, kendi geçmişi sıfırlanınca %{pu(c['K-S']['en_olasi']['ortalama'])} kadarında değişti. Ortalama olasılık kayması (toplam değişim) U−T {pu(c['U-T']['tv']['ortalama'])}, K−S {pu(c['K-S']['tv']['ortalama'])} puan.",
          f"- **Oyun.** 32 adımda su > 3'e ölmeden dönen dallar: " + ", ".join(f"{q} {ham[q]['basari']}/{ham[q]['dal']}" for q in DAL_KOSUL) + f". K−T farkı {pu(O['ortalama'])} puan; %95 {pa(O['ar95'])}, %97,5 {pa(O['ar975'])}, t(3) {pa(O['t975'])}. Kendi geçmişiyle en az bir dalda toparlanan olay {ham['K']['en_az_bir_dalda']}/{ham['K']['olay']}.",
          *(f"- {x}" for x in k["yorum"]),
          "- **Bilinmeyenler.** 64 yuva ve kısa bağlam bütün koşullarda açıktı; bütün bellek sisteminin yararı ölçülmedi. Suyun yönü en iyi rota olmayabilir. Dört akış aynı ana öğrenciden türedi; yeni eğitimlere genellenip genellenmediği bilinmiyor.", "",
          f"Deney `{C['deney']}` · {C['ortam'].get('aygit')} · hiçbir ağırlık öğrenmedi · ana öğrenci, 4F kopyaları ve eski dersler değişmedi (SHA-256 başta ve sonda aynı). 4H, terfi, konsolidasyon veya yeni mimari başlatılmadı.", "",
          "## 1 · İki birincil ölçü, E", "", "Y = p(suya doğru hareket) − p(tam karşıt hareket), ilk kararda. Hareketler engelli olabilir. Değerler yüzde puandır.", ""]
    tablo(["Ölçü", "Ortalama", "%95", "%97,5 (düzeltilmiş)", "t(3) %97,5", *(f"Akış {r + 1}" for r in range(plan["AKIS"])), "Tek akış çıkarınca", "Geçersiz çekiliş"],
          [[ad, f"**{pu(q['ortalama'])}**", pa(q["ar95"]), pa(q["ar975"]), pa(q["t975"]), *(pu(v) for v in q["akis"]), " / ".join(pu(v) for v in q["birini_cikaran"] or []), "ölçülemedi" if q["gecersiz"] is None else q["gecersiz"]] for ad, q in (("Yön duyarlılığı Y(U) − Y(T)", Y), ("Toparlanma K − T", O))])
    s += ["Bootstrap önce dört akışı, sonra her seçilen akışta 16 dünya bloğunu geri koyarak çeker (20.000). Tekrarlar olay içinde ortalanır. Dört akış ortalamasına dayanan aralıklar kırılgandır.", "", "## 2 · Kapsama ve eşleştirme", ""]
    for kol in KOLLAR:
        Q = C["kapsama"][kol]
        s += [f"### {kol} · {KOL_ADI[kol]}", ""]
        tablo(["Akış", "Alıcı dünyası", "Uygun alıcı", "Tam eşleşme", "Dolu blok", "Yönler (sol/sağ/yukarı/aşağı)", "Verici olayı", "Farklı verici", "En çok kullanım", "Maliyet U / T", "Kalite"],
              [[r + 1, q["alici_dunya"], q["uygun"], q["eslesen"], f"{q['dolu_blok']}/{plan['BLOK']}", "/".join(map(str, q["yon_eslesen"])), q["verici_olay"], q["benzersiz_verici_dunya"], q["en_cok_kullanim"], f"{tr(q['maliyet']['U'])} / {tr(q['maliyet']['T'])}", "yeterli" if q["kalite"] else "yetersiz: " + "; ".join(q["eksik"])] for r, q in enumerate(Q)])
        s += ["U ile T vericilerinin standartlaştırılmış farkı (sınır 0,20):"]
        tablo(["Akış", *(OLCU_ADI[d] for d in DENGE_OLCUSU)], [[r + 1, *("ölçülemedi" if q["denge"][d]["smd"] is None else ("**" + tr(q["denge"][d]["smd"]) + "**" if abs(q["denge"][d]["smd"]) > plan["SMD"] else tr(q["denge"][d]["smd"])) for d in DENGE_OLCUSU)] for r, q in enumerate(Q)])
        top = lambda f: {x: sum(f(q).get(x, 0) for q in Q) for x in sorted({x for q in Q for x in f(q)})}
        n1, n2, sv = top(lambda q: q["sinif_alici"]), top(lambda q: q["sinif_verici"]), top(lambda q: q["neden"])
        tablo(["Su krizinin karar anı", "Alıcı", "Verici"], [[SINIF_ADI[x], n1.get(x, 0), n2.get(x, 0)] for x in KRIZ_SINIF])
        g0, g1 = top(lambda q: q["grup_once"]), top(lambda q: q["grup4f"])
        s += [f"Eşleme sonucu: {', '.join(f'{a} {b}' for a, b in sv.items()) or 'uygun alıcı yok'}. İlk uygun andan sonraki {sum(q['sonraki_uygun'] for q in Q)} alıcı krizi kural gereği kullanılmadı. Kriz öncesi karede su grubu (uygun alıcılar): {', '.join(f'{a} {b}' for a, b in g0.items())}. 4F tanımıyla bütün krizler: {', '.join(f'{a} {g1.get(a, 0)}' for a in SU_GRUP)}. 4F'nin grubu geçişten sonraki karede hesaplandığından karar anının grubuyla aynıdır; sınandı.", ""]
    s += ["Eşleşmeme veri kaybı değildir, kapsama sınırıdır; teknik hata olsaydı koşu dururdu. Vericiler yön dışında arazi ve tehlike bakımından farklılaşabilir. Bu işlem m'nin tek bir boyutunu yalıtmaz.", "", "## 3 · İlk karar: hangi geçmiş neyi değiştirdi?", "", f"K {KOSUL_ADI['K']} · U {KOSUL_ADI['U']} · T {KOSUL_ADI['T']} · S {KOSUL_ADI['S']} · O {KOSUL_ADI['O']}. Yalnız ilk karara giren m değişir.", ""]
    for kol in KOLLAR:
        q = C["kollar"][kol]["karar"]
        s += [f"### {kol}", "", "Y düzeyi, yüzde puan: " + " · ".join(f"{x} " + ("ölçülemedi" if q["Y"][x]["ortalama"] is None else P(q["Y"][x])) for x in KOSUL)]
        tablo(["Çift", "Y farkı (puan)", "İki yön de yürünebilirken", "Toplam değişim (puan)", "KL", "Merkezli logit farkı", "En olası eylem değişen (%)", "İlk iki eylem farkı (puan)"],
              [[f"{a}−{b}", P(v["Y"]), f"{P(v['Y_iki_yon_yurunur'])} (n = {v['Y_iki_yon_yurunur']['n']})", P(v["tv"]), "ölçülemedi" if v["kl"]["ortalama"] is None else f"{bil(v['kl']['ortalama'])} [{bil(v['kl']['ar95'][0])}; {bil(v['kl']['ar95'][1])}]" if v["kl"]["ar95"] else bil(v["kl"]["ortalama"]), N(v["logit"], 3), P(v["en_olasi"]), P(v["pay"])] for a, b in CIFTLER for v in (q["ciftler"][f"{a}-{b}"],)])
    s += ["## 4 · Aynı andan 32 adım", "", "Dört tekrar, bütün koşullarda aynı çevre anahtarı ve eylem gürültüsü. Bu, tek müdahalenin sonraki m üzerinden süren toplam etkisidir; ilk adımın Y etkisiyle karıştırılmaz.", ""]
    for kol in KOLLAR:
        q = C["kollar"][kol]["oyun"]
        s += [f"### {kol}", ""]
        F = lambda ad, v: N(v) if ad in ("ilk_icise_adim", "hasar") else P(v)
        tablo(["Ölçü", *(f"{x}" for x in DAL_KOSUL), *(f"{a}−{b}" for a, b in OYUN_CIFT)], [[OYUN_ADI[ad], *(pu(q["kosul"][x][ad]["ortalama"]) if ad not in ("ilk_icise_adim", "hasar") else tr(q["kosul"][x][ad]["ortalama"]) for x in DAL_KOSUL), *(F(ad, q["cift"][f"{a}-{b}"][ad]) for a, b in OYUN_CIFT)] for ad in OYUN_OLCUSU])
        tablo(["Ham sayım", *DAL_KOSUL], [[ad, *("yok" if q["ham"][x][a] is None else tr(q["ham"][x][a], 1) if isinstance(q["ham"][x][a], float) else q["ham"][x][a] for x in DAL_KOSUL)] for ad, a in (("eşleşmiş olay", "olay"), ("dal", "dal"), ("toparlanan dal", "basari"), ("ölen dal", "olum"), ("toparlanıp sonra ölen", "sonra_olum"), ("içen dal", "icti"), ("son hücreden içen", "ayni_icti"), ("başka sudan içen", "baska_icti"), ("hücresi doğrulanamayan içme", "belirsiz_icme"), ("içenlerde ilk içişe ortanca adım", "icenlerde_ilk_icme_ortanca"))])
    s += ["Oranlar ve farkları yüzde puan, can kaybı ve adım kendi birimindedir. K−T tek başına yön etkisi değildir: yabancı durum genel olarak bozabilir. D ile E doğal olarak farklı krizlere girer; koşullu oran farklarından tahmin kaybının nedensel etkisi çıkarılmaz.", "", "## 5 · Bilgi var mı, karar ağı kullanıyor mu?", ""]
    for kol in KOLLAR:
        q, mm = C["kollar"][kol]["sonda"], C["kollar"][kol]["m"]
        s += [f"### {kol} · yön okuyucusu", "", "Kalibrasyon örnekleri (sol/sağ/yukarı/aşağı): " + " · ".join("/".join(map(str, v)) for v in q["kalibrasyon"]) + ". Şans referansı %25."]
        if q["eksik"]:
            s += ["", "Okuyucu eksik: " + "; ".join(q["eksik"]) + ".", ""]
        else:
            satir = []
            for ad, et in (("hepsi", "bütün uygun alıcılar"), ("eslesen", "eşleşmiş alıcılar")):
                if q[ad].get("eksik_sinif"):
                    satir.append([et, "en az bir akışta sınıf eksik, dört yön sonucu üretilmedi", "", "", "", ""])
                    continue
                for g, a in (("m", "m tek başına"), ("temsil", "x + kısa bağlam"), ("temsil+m", "x + kısa bağlam + m")):
                    v = q[ad][g]
                    satir.append([et, a, P(v["dogruluk"], 1), P(v["karisik"], 1), N(v["capraz_entropi"]), N(v["karisik_ce"])])
                satir.append([et, "m'nin eklediği doğruluk", P(q[ad]["m_ek_bilgi"], 1), "", "", ""])
            tablo(["Alıcılar", "Girdi", "Dengeli doğruluk (%)", "Karışık etiket (%)", "Çapraz entropi", "Karışık etikette"], satir)
            s += ["Sınama sayıları: " + " · ".join(f"{et} " + ", ".join("/".join(map(str, v)) for v in q[ad]["sayi"]) for ad, et in (("hepsi", "bütün"), ("eslesen", "eşleşmiş"))) + ".", ""]
        r = mm["satir"]
        s += [f"**{kol} · m.** Norm {N(r['norm'])}; kalibrasyon ortalamasından uzaklık {N(r['ortalamadan'])}; U'nun K'ya uzaklığı {N(mm['uzaklik']['U-K'])}, T'nin {N(mm['uzaklik']['T-K'])}, U ile T arası {N(mm['uzaklik']['U-T'])}. Akış başına ortalama vektör normu " + " / ".join(tr(a["ortalama_normu"]) for a in mm["akis"]) + ", bileşen varyansı toplamı " + " / ".join(tr(a["varyans_toplam"], 3) for a in mm["akis"]) + ".", "",
              f"**{kol} · kapılar ve çıkış.** Doygun (< 0,05 veya > 0,95) bileşen payı: yazma {P(r['doygun_z'], 1)}, sıfırlama {P(r['doygun_r'], 1)}, okuma {P(r['doygun_k'], 1)} %. Ortalama okuma kapısı {tr(r['ort_k']['ortalama'])}. Ek yolun merkezli logit katkısı {N(r['katki_rms'], 3)}, temel ağınki {N(r['temel_rms'], 3)}; yol kapanınca olasılık kayması {P(r['yol_tv'])} puan. En olası eylemin olasılığı {P(r['en_yuksek'], 1)} %.", "",
              f"**{kol} · üç ayrı açıklama.** Durumlar birbirine mi benziyor: U ile T'nin uzaklığı kendi m normunun {bol(mm['uzaklik']['U-T'], r['norm'])} kadarı. Okuma mı etkisiz: yolu tümüyle kapatmak {pu(r['yol_tv']['ortalama'])} puan, yalnız m'yi sıfırlamak {pu(C['kollar'][kol]['karar']['ciftler']['K-S']['tv']['ortalama'])} puan olasılık kaydırıyor. Mevcut eylem mi baskın: en olası eylemin olasılığı %10–50–90 dilimlerinde {yuz(mm['yuzdelik']['en_yuksek'])}, ilk iki eylem farkı {yuz(mm['yuzdelik']['ilk_iki'])}. Bu ölçüler olasılıkları ayırır, tek bir nedeni ispatlamaz.", ""]
    s += ["x, 4F'nin orta temsilidir: gövde, kısa bağlam, eski alarm okumaları ve 64 yuvanın katkısını birlikte taşır; m'yi görmez. Kısa bağlam ayrıca hücrenin girdisidir. Okuyucular ajana bağlı değildir. Okuyabilmeleri kullanımı, okuyamamaları yokluğu ispatlamaz.", "", "## 6 · Susuz değilken aynı yön etkisi (ikincil, gözlemsel)", ""]
    tablo(["Kol", "Eşleşen (akışlar)", "Y(U) − Y(T)", "Y(K) − Y(T)", "Y(K) − Y(S)", "Susuz − susuz değil, U−T"], [[kol, "/".join(map(str, q["eslesen"])) + ("" if q["yeterli"] else " (örnek yetersiz)"), P(q["cift"]["U-T"]), P(q["cift"]["K-T"]), P(q["cift"]["K-S"]), P(q["susuz_eksi_tok"])] for kol in KOLLAR for q in (C["kollar"][kol]["tok"],)])
    s += ["Su ≥ 6, uyanık, suyu 1–32 karar önce görmüş ilk an. İki grubun farkı rastgele atanmadı.", "", "## 7 · Denetimler", ""]
    tablo(["Kol", "Sahte müdahale: karar farkı", "Sahte müdahale: ayrılan dal", "m yolu kapalıyken m etkisi", "Kapalı yol ile sıfır m", "Oyun ile yeniden hesap (log olasılık)", "Grup konumuyla ayrılan dal"], [[kol, bil(d["sahte_karar"]), d["sahte_oyun_ayrilan"], bil(d["kapali_yolda_m_etkisi"]), bil(d["kapali_ile_sifir"]), bil(d["oyun_ile_lp"]), f"{d['konumla_ayrilan']}/{d['konum_paydasi']}"] for kol in KOLLAR for d in (C["denetim"][kol],)])
    z, t = C["yalitim"], C["calisma"]["parti"]
    b = C["bulgu4f"]
    s += [f"C kolunda sıfır, başka ve çok büyük m değerleri {sum(q['satir'] for q in z)} gözlemde logitleri değiştirmedi (en büyük fark {bil(max(q['en_buyuk_logit_farki'] for q in z))}). 64 yuva ve kısa bağlam bu denetimlerde de açıktı.", "",
          f"4F'nin kayıtlı `{t['parti']}` partisi aynı anahtarlarla yeniden oynandı: {t['birebir_dunya']}/{t['dunya']} dünya bütün tam sayı alanlarında aynı. 4G toplayıcısı aynı partide {t['toplayici_ayni_dunya']}/{t['dunya']} dünyada ömür, ölüm, içme ve kriz gruplarını aynı buldu.", "",
          f"Başlangıç bulgusu Ders4F.json'dan yeniden hesaplandı: ortak gözlemlerde {b['ortak']['satir']} satırda m'yi sıfırlamak {b['ortak']['sifir']}, başka dünyanın m'si {b['ortak']['baska']} satırda en olası eylemi değiştirdi; E'nin kendi oyununda {b['kendi']['satir']} satırda {b['kendi']['sifir']} ve {b['kendi']['baska']}. O sınamada başka dünyanın su yönü farklı olmak zorunda değildi.", "",
          f"Dünyalar: {C['dunyalar']['yeni_dunya']} yeni başlangıç haritası, {C['dunyalar']['eski_dunya']} eski haritayla ve birbiriyle çakışma yok.", "", "## 8 · Akış ve blok kapsaması, E", ""]
    tablo(["Akış", "Blok başına eşleşen / uygun alıcı"], [[r + 1, " · ".join(f"{x['eslesen']}/{x['uygun']}" for x in q["blok"])] for r, q in enumerate(KE)])
    s += ["Blok başına yön, verici kullanımı, maliyet ve denge Ders4G.json'dadır.", "", "## 9 · Ortam ve sınırlar", "", "Ortam: " + ", ".join(f"{a} {v}" for a, v in sorted(C["ortam"].items())) + ".", "", f"Ön kontrol: {len(C['calisma']['cekirdek'])} gerçek çekirdek sınaması, tam boy deneme bloğu {tr(C['calisma']['blok_sn'], 1)} sn, tepe VRAM {C['calisma']['vram']}.", "",
          "Bu ders tanıdır. Sonuç, zekânın evrimsel kökeni veya bütün bellek sistemi hakkında hüküm değildir. Birincil iki ölçü dışındaki her sayı ikincildir ve ana hükmü değiştirmez.", ""]
    return "\n".join(s)


def readme_taslak(C):
    k, E = C["karar"], C["kollar"]["E"]
    Y, O = E["karar"]["ciftler"]["U-T"]["Y"], E["oyun"]["cift"]["K-T"]["toparlanma"]
    return "\n".join(["## Ders 4G · Geçmişin içeriği kararı ve suya dönüşü etkiliyor mu? (tanı)", "", f"**{k['hukum']}.** Yön duyarlılığı Y(U)−Y(T) {pu(Y['ortalama'])} puan {pa(Y['ar975'])}; toparlanma K−T {pu(O['ortalama'])} puan {pa(O['ar975'])} (düzeltilmiş %97,5). Eşleşmiş E olayı: {sum(q['eslesen'] for q in C['kapsama']['E'])}. Hiçbir ağırlık öğrenmedi, ana öğrenci değişmedi.", ""])


def rapor_uret(klasor, yapi, deneme):
    C = sonuc_kur(klasor, yapi, deneme)
    return C, {f"{DERS}.json": json.dumps(duzgun(C), ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode(), f"{DERS}.md": rapor_yaz(C).encode(), f"README_{DERS}_taslak.md": readme_taslak(C).encode()}


def goster(C, klasor):
    yaz("\n" + (klasor.yol / f"{DERS}.md").read_text("utf-8").split("\n## 2 · ")[0] + f"\n… Raporun tamamı: Dibekgoz/006B/{DERS}/{klasor.yol.name}/{DERS}.md")
    yaz(f"\n✔ TAMAMLANDI · hüküm: {C['karar']['hukum']} · ana öğrenci, 4F kopyaları ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · 4H başlatılmadı · GitHub'a gönderim yok")


# ═════════════ 18 · Giriş ═════════════
def basla():
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4G · geçmişin içeriği kararı ve suya dönüşü etkiliyor mu?")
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
        yaz("Durduruldu. Tamamlanan işler kayıtlı; aynı hücreyi çalıştırınca yalnız eksikler yapılır.")
    except DersHatasi:
        raise
    except Exception as h:
        if "RESOURCE_EXHAUSTED" in str(h):
            raise DersHatasi("GPU belleği yetmedi. Ölçüm küçültülmedi. Oturumu yeniden başlatıp aynı hücreyi çalıştır.") from None
        raise
    finally:
        try:
            gdrive.flush_and_unmount()
        except Exception as h:
            yaz(f"Uyarı: Drive eşitlemesi kapanışta doğrulanamadı ({type(h).__name__}).")


if __name__ == "__main__":
    try:
        basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None
