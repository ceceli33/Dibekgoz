# AkbasCore · Dibekgoz 006B · Ders 4I · Öğrenirken yaşam neden kısalıyor?
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.
# T4 GPU gerekir. Ön kontrol geçerse seçilen kip aynı çalıştırmada başlar.

# Kısa başlatıcı (Baslat_Ders4I.py) kipi seçer; doğrudan çalıştırılırsa kip 'pilot'tur.
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.

import dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import csv, gc, math, shutil, zipfile, subprocess, sys, tempfile, time, uuid, weakref
from pathlib import Path
from types import SimpleNamespace
import numpy as np

KOD_SURUMU = "006B-Ders4I-1.0"
KOD_OZETI = "4a746a521d08016d"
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
# Aşağıdaki adları yalnız 4F'den bayt bayt alınan ortak işlevler ister. Bu derste kapılı yol, ek yol veya geçmiş izi yoktur.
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

    # ── Ders 4I ──
    from craftax.craftax_classic.constants import DIRECTIONS

    def dogur_i(k, n, su):
        """Gerçek reset. su < 9 ise yalnız su stoku değişir, türü korunur ve ilk gözlem değişen durumdan yeniden üretilir. su = 9: reset aynen. 4H'nin B ortamı su = 3'tür."""
        o, s = dogur(k, n)
        s2 = s.replace(player_drink=jnp.where(su < 9, su.astype(s.player_drink.dtype), s.player_drink))
        return jnp.where(su < 9, jax.vmap(env.get_obs)(s2).astype(o.dtype), o), s2

    def iyilik(o):
        """w = en düşük ihtiyaç / 9; can, besin, su ve enerjinin en kötüsü. Yalnız öğrencinin kendi gözleminden okunur."""
        return jnp.round(o[..., IHTIYAC].astype(jnp.float32) * 10.).min(-1) / 9.

    def bakilan_su(d):
        """Oyuncunun baktığı blok su mu? Yalnız ölçümdür; ağa veya eğitim sinyaline girmez."""
        h = jnp.clip(d.player_position + jnp.asarray(DIRECTIONS)[d.player_direction], 0, 63)
        return d.map[jnp.arange(h.shape[0]), h[:, 0], h[:, 1]] == BlockType.WATER.value

    def icme_firsati(d, a, icme, t):
        f, u, az = bakilan_su(d) & ~d.is_sleeping, a == Action.DO.value, d.player_drink <= FIRSAT_SU
        return dict(firsat_az=f & az, kullan_az=f & az & u, firsat_cok=f & ~az, kullan_cok=f & ~az & u, icme_128=icme & (t < PENCERE))

    def eski_kayip(p, B, x):
        """Maskeli örneklerde ortalama KL(q ‖ güncel dağılım). q sabittir. Değer ve risk başlığına gradyan gitmez. Hiç örnek yoksa 0."""
        lp = jax.nn.log_softmax(ag(p, B, ACIK, x["obs"], x["gecici"])[0])
        k = (lax.stop_gradient(x["q"]) * (lax.stop_gradient(x["lq"]) - lp)).sum(-1)
        return (k * x["maske"]).sum() / jnp.maximum(x["maske"].sum(), 1.)

    def norm_(t):
        return jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(t)))

    def blok_i(S, E, ay):
        """blok_iz'in aynısı, dört ekle. ay: su (bölüm başı suyu), yaz (64 yuvaya yazma), kat/sira/maske (eski karar kaybı), pay ve sabit (ek eğitim sinyali), lr (Adam adımının çarpanı).
        Ek sinyal: yaşayan geçişte pay·w(s′) + sabit; ölümde 0; süre kesiminde yaşayan durum olduğu için ödenir. Yalnız GAE'ye girer; ham ödül ayrı tutulur ve değerlendirmede ek sinyal yoktur."""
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
            bf, canli = b.astype(jnp.float32), (~e["olum"]).astype(jnp.float32)
            iy = iyilik(o2) * canli
            ek = ay["pay"] * iy + ay["sabit"] * canli
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")}, obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0), ek=ek, iyilik=iy)
            say = dict(gecis=jnp.int32(N), bolum=b.sum(), olum=e["olum"].sum(), sure=e["sure"].sum(), yeme=e["yeme"].sum(), icme=e["icme"].sum(), hasar=e["hasar"].sum().astype(jnp.int32), bolum_uzunluk=(uz * b).sum())
            kes = dict(odul=e["odul"].sum(), bolum_odul=(od * bf).sum(), ek=ek.sum(), iyilik=iy.sum())
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur_i(k3, N, ay["su"]), (o2, d2)), lambda: (o2, d2))
            bol = dict(uzunluk=jnp.where(b, 0, uz), odul=jnp.where(b, 0., od))
            return (d3, o3, gc2 * (1 - bf)[:, None], bol), (cik, {x: y.astype(jnp.int32) for x, y in say.items()}, kes)

        (d, o, gc, bol), (R, say, kes) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"]), jax.random.split(kr, T))
        v_uc = ag(p, B, ACIK, o, gc)[1]
        av = gae(dict(R, odul=R["odul"] + R["ek"]), v_uc)
        sonuc, y, gecerli, bilinen = sonuclar(R)
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli)
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            p, ad = c
            j, e, ma = i
            (_, b), g = jax.value_and_grad(kayip, has_aux=True)(p, B, jax.tree_util.tree_map(lambda x: x[j], veri), ACIK)
            ke, ge = jax.value_and_grad(eski_kayip)(p, B, dict({q: E[q][e] for q in ("obs", "gecici", "q", "lq")}, maske=ma))
            n1, n2, ic = norm_(g), norm_(ge), sum((g[q] * ge[q]).sum() for q in g)
            p2, ad, norm = adam(p, ad, {q: g[q] + ay["kat"] * ge[q] for q in g})        # tek birleşik gradyan, tek global kırpma, tek Adam adımı
            p = {q: jnp.where(ay["lr"] == 1., p2[q], p[q] + ay["lr"] * (p2[q] - p[q])) for q in p}
            return (p, ad), dict(b, gradyan=norm, eski_kl=ke, gr_ppo=n1, gr_eski=n2, gr_ic=ic, kirpildi=(norm > A["GRAD"]).astype(jnp.float32))
        sira = jnp.concatenate([jax.random.permutation(q, N * T).reshape(A["MINI"], -1) for q in jax.random.split(kp, A["GECIS"])], 0)
        (p2, ad), og = lax.scan(mini, (p, S["adam"]), (sira, ay["sira"], ay["maske"]))
        B2, _ = bellek_yaz(B, R, sonuc, y, bilinen)
        B2 = jax.tree_util.tree_map(lambda q, r: jnp.where(ay["yaz"], q, r), B2, B)
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves((p2, ad))]).all()
        topla = lambda t: jax.tree_util.tree_map(lambda x: x.sum(0), t)
        olcu = dict(say=topla(say), kes=topla(kes), adim=og, guncelleme_normu=norm_({q: p2[q] - p[q] for q in p}), av_std=av.std(), sonlu=sonlu)
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k), olcu, dict({x: R[x] for x in ("obs", "gecici", "a", "lp", "v", "v_son", "odul", "ek", "iyilik", "bitti", "olum", "icme")}, av=av, v_uc=v_uc)

    kat_ = lambda k, no: jax.vmap(lambda n: jax.random.fold_in(k, n))(no)
    kat2_ = lambda ks, no: jax.vmap(jax.random.fold_in)(ks, no)

    def eski_oyna(p, B, kd, ke, kc, no, W):
        """Donuk başlangıç öğrencisi, no'daki her normal A dünyasında tek bölüm; dünya başına anahtar. İlk W adımın tam kararı tutulur, avantaj bütün yörüngeden hesaplanır. Bölüm sınırında yaşayan dünyada son değer önyüklenir."""
        n = no.shape[0]
        W = min(W, A["OLC_T"])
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
            return sec(canli, (d2, o2, gc2), (d, o, gc)) + (canli & ~e["bitti"],), r, dict(obs=o, gecici=gc, logit=logit, a=a, aday=canli & ~d.is_sleeping, firsat=bakilan_su(d))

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
        """Eski kayıtlarda özgün dağılımdan uzaklaşma. Yalnız okur."""
        l0, l1 = jax.nn.log_softmax(E["logit"]), jax.nn.log_softmax(ag(p, B, ACIK, E["obs"], E["gecici"])[0])
        kl = (jnp.exp(l0) * (l0 - l1)).sum(-1)
        return dict(kl=kl.mean(), kl_en=kl.max(), en_olasi=(l0.argmax(-1) != l1.argmax(-1)).astype(jnp.float32).mean())

    def karar(p, B, o, gc):
        l, v, risk, _ = ag(p, B, ACIK, o, gc)
        return dict(logit=l, lp=jax.nn.log_softmax(l), v=v, risk=risk)

    # ── İlk içişten sonra dallanma: yalnız teşhis, eğitim verisine veya başarı puanına girmez ──
    def ilk_icis(p, B, anahtar, su):
        """p politikası bölümü baştan oynar. Oyunun su içme başarımı ilk kez açıldığı geçişin SONUNDAKİ tam durum kopyalanır: dünya durumu, gözlem ve kısa bağlam. İçmeden ölen dünya var=0 kalır."""
        n = A["OLC_N"]
        kd, ka = jax.random.split(anahtar)
        o, d = dogur_i(kd, n, su)

        def adim(c):
            t, d, o, gc, canli, kopya, an = c
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))
            a = jax.random.categorical(k1, ag(p, B, ACIK, o, gc)[0]).astype(jnp.int32)
            o2, d2, x = oyna(k2, d, o, a, n)
            gc2 = gecici_yap(a, x["fark"])
            yeni = canli & (an < 0) & d2.achievements[:, Achievement.COLLECT_DRINK.value] & ~x["bitti"]
            kopya, an = sec(yeni, (d2, o2, gc2), kopya), jnp.where(yeni, t + 1, an)
            d, o, gc = sec(canli, (d2, o2, gc2), (d, o, gc))
            return t + 1, d, o, gc, canli & ~x["bitti"] & (an < 0), kopya, an
        gc = jnp.zeros((n, 21), jnp.float32)
        c = lax.while_loop(lambda c: (c[0] < A["OLC_T"]) & c[4].any(), adim, (jnp.zeros((), jnp.int32), d, o, gc, jnp.ones(n, bool), (d, o, gc), jnp.full(n, -1, jnp.int32)))
        return c[5], c[6]

    def dal(p, B, kopya, var, anahtar, zorla):
        """Kopyalanan durumdan p politikasıyla devam. Adım t'nin çevre ve eylem anahtarı bütün politikalarda aynıdır. zorla > 0: ilk 'zorla' adımda eylem DO yapılır (yalnız fizik kontrolü)."""
        n, D_ = A["OLC_N"], min(DAL_T, A["OLC_T"])
        n0 = jnp.zeros(n, jnp.int32)
        e0 = dict(yasam=n0, icme=n0, gecerli_icme=n0, firsat=n0, getiri=jnp.zeros(n, jnp.float32), odul=jnp.zeros(n, jnp.float32), kriz_disi=jnp.full(n, -1, jnp.int32), yeni_kriz=jnp.full(n, -1, jnp.int32), hasar=jnp.zeros(n, jnp.float32), olum=jnp.zeros(n, bool), su_topla=n0)

        def adim(c, t):
            d, o, gc, canli, e = c
            k1, k2 = jax.random.split(jax.random.fold_in(anahtar, t))
            l, v, _, _ = ag(p, B, ACIK, o, gc)
            a = jnp.where(t < zorla, Action.DO.value, jax.random.categorical(k1, l)).astype(jnp.int32)
            o2, d2, x = oyna(k2, d, o, a, n)
            f, ck = bakilan_su(d) & ~d.is_sleeping, canli.astype(jnp.int32)
            ilk = lambda once, olay: jnp.where((once < 0) & olay & canli, t + 1, once)
            e = dict(yasam=e["yasam"] + ck, icme=e["icme"] + x["icme"] * ck, gecerli_icme=e["gecerli_icme"] + (f & (a == Action.DO.value)) * ck, firsat=e["firsat"] + f * ck, getiri=e["getiri"] + x["odul"] * ck * A["GAMMA"] ** t.astype(jnp.float32), odul=e["odul"] + x["odul"] * ck,
                     kriz_disi=ilk(e["kriz_disi"], ~x["olum"] & (d2.player_drink > KRITIK)), yeni_kriz=ilk(e["yeni_kriz"], (d.player_drink > KRITIK) & (d2.player_drink <= KRITIK)), hasar=e["hasar"] + x["hasar"] * ck, olum=e["olum"] | (canli & x["olum"]), su_topla=e["su_topla"] + d2.player_drink * ck)
            iz = dict(canli=canli, su=d.player_drink, susama=d.player_thirst, can=d.player_health, besin=d.player_food, enerji=d.player_energy, a=a, firsat=f, gorunur=o[:, :1323].reshape(n, 63, 21)[..., BlockType.WATER.value].any(1), ilk_basarim=d.achievements[:, Achievement.COLLECT_DRINK.value], su2=d2.player_drink, odul=x["odul"], v=v, olum=x["olum"], sure=x["sure"])
            d, o, gc = sec(canli, (d2, o2, gecici_yap(a, x["fark"])), (d, o, gc))
            return (d, o, gc, canli & ~x["bitti"], e), iz
        W = min(DAL_IZ, D_)
        c, iz = lax.scan(adim, (*kopya, var, e0), jnp.arange(W, dtype=jnp.int32))
        _, c = lax.while_loop(lambda x: (x[0] < D_) & x[1][3].any(), lambda x: (x[0] + 1, adim(x[1], x[0])[0]), (jnp.asarray(W, jnp.int32), c))
        return dict(c[4], acik=c[3]), iz

    def olc_i(p, B, maske, anahtar, su):
        """4F'nin ölçümü, dört ekle: bölüm verilen suyla açılır (9: gerçek reset); ilk kez ölmeden su > 3 olan geçiş (top_ilk); oyunun kendi su içme başarımının ilk geçişi (icme_oyun); ilk karedeki su."""
        n = A["OLC_N"]
        kd, ka = jax.random.split(anahtar)
        o, d = dogur_i(kd, n, su)
        i0 = lambda x=0: jnp.full(n, x, jnp.int32)
        e0 = dict({k: i0() for k in OLCUM_SAYILARI}, odul=jnp.zeros(n, jnp.float32), ilk_yeme=i0(-1), ilk_icme=i0(-1),
                  olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), lav=jnp.zeros(n, bool))
        g0 = dict(su=jnp.zeros(n, bool), besin=jnp.zeros(n, bool), acil=jnp.zeros(n, bool), su_yas=i0(-1), uyku_seri=i0(), kriz=kriz_bos(n))
        e0.update(maliyet=jnp.zeros(n, jnp.float32), uyku_en_uzun=i0(), top_ilk=i0(-1), icme_oyun=i0(-1), ilk_su=d.player_drink, getiri=jnp.zeros(n, jnp.float32), iyilik=jnp.zeros(n, jnp.float32), **{q: i0() for q in OLCUM_YENI})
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
                     ilk_yeme=ilk(e["ilk_yeme"], x["yeme"]), ilk_icme=ilk(e["ilk_icme"], x["icme"]), top_ilk=ilk(e["top_ilk"], ~ol & (d2.player_drink > KRITIK)), icme_oyun=ilk(e["icme_oyun"], d2.achievements[:, Achievement.COLLECT_DRINK.value]), ilk_su=e["ilk_su"], getiri=e["getiri"] + x["odul"] * ck * A["GAMMA"] ** t.astype(jnp.float32), iyilik=e["iyilik"] + iyilik(o2) * ck * ~ol, **{q: e[q] + (v * ck).astype(jnp.int32) for q, v in icme_firsati(d, a, x["icme"], t).items()},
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
        jax=jax, jnp=jnp, env=env, P=P, A=A, eski_oku=eski_oku, oyna=oyna, oyna_k=oyna_k, guclu=guclu, sec=sec, gae=gae, eski_kayip=eski_kayip, adam=adam, su_blok=int(BlockType.WATER.value), icme_no=int(Achievement.COLLECT_DRINK.value), do_no=int(Action.DO.value),
        par0=par0, sablon=lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no)), ilk=lambda: jax.jit(ilk_durum)(par0, jax.random.PRNGKey(ilk_par_no)),
        dogur=dogur, dogur_ham=dogur_i, dogur_i=jax.jit(dogur_i, static_argnums=1), kat=kat_, iyilik=iyilik, bakilan_su=bakilan_su, blok_iz=jax.jit(blok_iz), blok_i=jax.jit(blok_i), eski_oyna=jax.jit(eski_oyna, static_argnums=6), eski_olc=jax.jit(eski_olc), karar=jax.jit(karar),
        ilk_icis=jax.jit(ilk_icis), dal=jax.jit(dal), olc=jax.jit(olc), olc_i=jax.jit(olc_i))


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


# ═════════════ 5 · Ders 4I yapılandırması: sonuçtan önce kaydedilir ═════════════
DERS = "Ders4I"
KIP = os.environ.get("DIBEKGOZ_4I_KIP", "pilot")                                             # "prova": yalnız ön kontrol, deney klasörüne yazmaz · "pilot": kısa koşu (varsayılan) · "dogrulama": yeni akışlar ve dünyalarla bir kez açılan doğrulama
EK_KOLLAR = tuple(k for k in os.environ.get("DIBEKGOZ_4I_EK", "").split(",") if k)                                            # aşağıdaki KOL_TANIM'dan ek kollar, ör. ("K", "KT"). Değişirse deney kimliği de değişir.
SONUC_SEMA, DEVAM_SEMA, AG_SEMA = "dibekgoz-006b-4I/1", "dibekgoz-006b-4I-devam/1", "dibekgoz-006b-4H-ag/1"     # ağırlık paketi biçimi 4H ile aynıdır: 4H kopyaları da okunur
ESKI_DERSLER = ("Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E", "Ders4F", "Ders4H")     # yalnız okunur; 4G beklemededir, okunmaz ve yazılmaz
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
DERS4H = dict(deney="fdb34532aa44", tamam="bc5d7284b623905fb6609e6cadcab3ad7f1fe305ef0c57c749600ae3220a0333", kod_ozeti="a8ae6a8e4b405908", akis=4, parti=4, dunya=64, kollar=["F", "P", "K", "S", "T"],
              ortam=dict(jax="0.11.1", jaxlib="0.11.1", flax="0.11.2", craftax="1.7.0", aygit="Tesla T4"))
PENCERE, HAVUZ, FIRSAT_SU, DAL_T, DAL_IZ = 128, 512, 5, 1024, 64      # toparlanma ve eski karar penceresi; tabakalı seçimin uzun penceresi; 'su az' sınırı (fırsat sayımı); dallanma uzunluğu ve ayrıntılı iz uzunluğu
ORTAMLAR, ORTAM_SU = ("A", "B"), dict(A=9, B=3)
ORTAM_ADI = dict(A="normal Craftax Classic", B="her bölüm su 3 ile başlar")


def kol(ad, su=3, sinyal=None, eski=None, sunum=8, kat=0., lr=1., plan=None):
    return dict(ad=ad, su=su, sinyal=sinyal, eski=eski, sunum=sunum, kat=kat, lr=lr, plan=plan)


KOL_TANIM = dict(
    N=kol("normal başlangıçta olağan PPO (eğitim sürmesinin kontrolü)", su=9),
    P=kol("B'de olağan PPO"),
    Y=kol("B'de PPO + sabit yaşam payı (H'nin en yakın kontrolü)", sinyal="sabit"),
    H=kol("B'de PPO + ihtiyaç payı (aday)", sinyal="ihtiyac"),
    # Aşağıdakiler varsayılan olarak kapalıdır; EK_KOLLAR ile tek tek açılır.
    L=kol("P, öğrenme adımı × 0,25", lr=.25),
    K=kol("4H'nin K'sı: ilk 128 adımdan rastgele 96 eski karar", eski="ilk128", kat=.05),
    KR=kol("eski kararlar 512 adımlık havuzdan rastgele", eski="havuz", kat=.05),
    KT=kol("aynı havuzdan tabakalı eski kararlar", eski="tabakali", kat=.05),
    KY=kol("KT, kendine eşleşmesiz yanlış hedefle", eski="tabakali_yanlis", kat=.05),
    K2=kol("K, güncelleme başına 2 sunum, aynı katsayı", eski="ilk128", sunum=2, kat=.05),
    K2E=kol("K, 2 sunum, toplam ağırlık K ile eşit", eski="ilk128", sunum=2, kat=.2),
    K16=kol("K, 16 sunum: Adam adımı başına iki örneğin ortalaması, toplam ağırlık K ile eşit", eski="ilk128", sunum=16, kat=.05),
    KC=kol("K, katsayı × 2", eski="ilk128", kat=.1),
    SK=kol("kademeli başlangıç suyu 9 → 7 → 5 → 3", plan="kademeli"),
    SM=kol("aynı başlangıç suları karışık sırada", plan="karisik"),
    HK=kol("H ve K birlikte", sinyal="ihtiyac", eski="ilk128", kat=.05))
TEMEL_KOLLAR = ("N", "P", "Y", "H")
ADAY, YAKIN = "H", "Y"
PLANLAR = dict(
    pilot=dict(AKIS=2, NOKTALAR=[8, 16, 32, 64], PARTI=1, DAL_AKIS=2, KOPYA_AKIS=4),
    dogrulama=dict(AKIS=8, NOKTALAR=[64], PARTI=4, DAL_AKIS=0, KOPYA_AKIS=0))
ORTAK_PLAN = dict(GUNCELLEME=64, KAYIT=8, ESKI=96, ESKI_EN_COK=192, SONDA=256, BOOT=20000,
                  C=2.,                                   # ek sinyalin ölçeği: Φ = C·w, w = en düşük ihtiyaç / 9. Sonuçtan önce seçildi, ayarlanmaz.
                  ZORLA=4)                                # fizik kontrolünde ilk içişten sonra zorlanan DO sayısı


def plan_kur(kip=None, ek=None):
    kip, ek = kip or KIP, EK_KOLLAR if ek is None else ek
    if kip not in ("prova", *PLANLAR):
        raise DersHatasi("KIP yalnız 'prova', 'pilot' veya 'dogrulama' olabilir.")
    if [k for k in ek if k not in KOL_TANIM or k in TEMEL_KOLLAR] or len(set(ek)) != len(ek):
        raise DersHatasi("EK_KOLLAR yalnız KOL_TANIM'daki ek kolları, birer kez içerebilir.")
    return dict(ORTAK_PLAN, **PLANLAR["pilot" if kip == "prova" else kip], KIP=kip, KOLLAR=[*TEMEL_KOLLAR, *ek])


OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
# Önceki derslerde kullanılmış dünya anahtarları: yalnız çakışma denetimi içindir.
ESKI_PANEL = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2, 9042011: 8, 9042012: 4, 9042029: 2, 9043011: 8, 9043012: 4, 9043029: 2, 9044011: 8, 9044021: 4, 9044022: 4, 9044023: 4, 9044049: 2,
              9045011: 8, 9045021: 4, 9045022: 4, 9045023: 4, 9045049: 2, 9046049: 2, **{9046100 + 10 * r + 3: 2 for r in range(1, 5)}, **{9046100 + 10 * r + 4: 4 for r in range(1, 5)}}
ANAHTAR_SURUMU, ANALIZ_TOHUMU = "4I-v1", 9049049
AMACLAR = ("egitim", "panel-A", "panel-B", "kopya-A", "kopya-B", "dal-kaynak", "dal-devam", "sabit", "eski-dunya", "eski-eylem", "eski-cevre", "eski-secim", "deste", "yanlis-es", "su-sirasi", "prova-ppo", "prova-B", "prova-eski")
TUM_ACIK = (1., 1., 1., 1., 0.)

# Toleranslar ölçümden önce sabittir (4F ve 4H'ninkiler).
TOL, LP_TOL, AV_TOL = 1e-4, 1e-3, 1e-3
EYLEM_SAPMA = 2
RESMI_ODUL, RESMI_YASAM = 1., 100.
SIFIR = 1e-12
# Doğrulamanın dört iddiası; her biri iki taraflı %98,75 aralıkla (dört iddiaya Bonferroni) sınanır. Bir iddianın bütün koşulları birlikte gerekir.
IDDIALAR = dict(
    UYUM=[dict(ortam="B", olcu="toparlanma", X="H", Y="F", marj=0., nokta=.03)],
    KORUMA=[dict(ortam="A", olcu="odul", X="H", Y="F", marj=-.20, nokta=None), dict(ortam="A", olcu="uzunluk", X="H", Y="F", marj=-20., nokta=None), dict(ortam="B", olcu="uzunluk", X="H", Y="F", marj=-20., nokta=None)],
    AZ_KAYIP=[dict(ortam="B", olcu="uzunluk", X="H", Y="P", marj=0., nokta=None)],
    ICERIK=[dict(ortam="B", olcu="uzunluk", X="H", Y="Y", marj=0., nokta=None)])
IDDIA_ADI = dict(UYUM="yeni uyum: B'de toparlanma F'nin üstünde", KORUMA="koruma: A ödülü, A yaşamı ve B yaşamı F'nin sınırları içinde", AZ_KAYIP="kısmi iyileşme: B yaşamı olağan PPO'nun üstünde", ICERIK="mekanizma: ihtiyaç payı, aynı büyüklükte sabit yaşam payından iyi")
DUZEY = 1 - .05 / len(IDDIALAR)
ZARAR_YASAM = -20.
CIFTLER = (("H", "F"), ("H", "P"), ("H", "Y"), ("P", "F"), ("P", "N"), ("N", "F"), ("Y", "F"), ("Y", "P"))
KURAL = dict(
    soru="Su bulup içebilen öğrenci, su 3 ile başlayan bölümlerde öğrenirken neden daha kısa yaşıyor ve bunu düzelten en küçük değişiklik nedir?",
    tahmin="Eğitim hedefi (indirimli oyun ödülü) ilk içişi +1 ile ödüllendirir, sonraki içişlere ödül vermez. Susuzluğun ölümle ödenen bedeli yaklaşık 200 adım sonra geldiğinden 0,99 indirimle küçülür. PPO, unutmadan da yaşamı kısaltan bir politikaya gidebilir.",
    sinyal="Φ(s) = 2·w(s), w = en düşük ihtiyaç / 9 (can, besin, su, enerji), ölümde Φ = 0. Ham ihtiyaç farkı Φ(s′) − Φ(s), iskonto uyumlu γΦ(s′) − Φ(s) ile (1 − γ)Φ(s′) toplamıdır. İlk parça en iyi politikayı değiştirmez ve değer başlangıcı kaydırılınca PPO avantajını da değiştirmez (CPU testinde sınanır). Bu yüzden eğitime yalnız ikinci parça, geçiş başına 0,02·w(s′), eklenir. Sınırlıdır: indirimli toplamı en çok 2'dir. İçme sayısına, yere, yola veya eyleme ödül verilmez. Değerlendirmede kapalıdır.",
    sabit="Y kolu, yaşanan her geçişte F'nin B'deki ortalama w'siyle çarpılmış aynı payı alır. Değer eğitimden önce ayrı dünyalarda ölçülür. H ile Y'nin farkı yalnız payın ihtiyaca bağlı olmasıdır.",
    akis="Bütün akışlar aynı 3. ders öğrencisinden başlar; ayrı köken değildir. Ağırlık, Adam ve 64 yuva kaynaktandır, yuvalar salt okunurdur. Kollar aynı akışta aynı başlangıç dünyasını ve anahtar şemasını alır (N'de yalnız başlangıç suyu 9'dur).",
    ppo="3. dersin PPO çekirdeği ve bütün katsayıları. 64 dünya × 128 adım, 8 Adam adımı.",
    anahtar="Kök = SHA-256('4I-v1|kip|amaç|akis=r'). Pilot ve doğrulama ayrı alandadır; doğrulama dünyaları ve akışları pilotta görülmez.",
    olcum="Değerlendirme yalnız oyunun kendi ödülüyle. Toparlanma: ilk 128 geçişte, ölmeden su > 3. İlk içme oyunun başarım kaydından, fiziki su artışı ayrıca. Paydada bütün dünyalar vardır.",
    dal="İlk içişin bittiği andaki tam durum kopyalanır: dünya durumu (harita, yön, sayaçlar, yaratıklar, oyunun rastgele durumu), gözlem ve kısa bağlam (önceki eylem ve ihtiyaç farkı). Bunlar oyundan türer, politikaya özgü değildir; 64 yuva ortaktır. F, P ve K aynı çevre ve eylem anahtarlarıyla sürdürür. F, P ve K kaynaklı durumlar ayrı gösterilir. Zorlanan içmeler yalnız fizik kontrolüdür.",
    sinir="4H'nin sonuçları tanı içindir, 4I'ye eşli kontrol değildir ve 4H kararı değişmez.")
HIPOTEZLER = dict(
    iddialar=IDDIALAR, duzey=DUZEY,
    destek="Bootstrap ve t aralığının alt sınırları marjın üstünde ve her tek akış çıkarmasında ortalama marjın üstünde; varsa nokta koşulu sağlanır.",
    zarar="A veya B'de H−F yaşam farkının %95 üst sınırı (bootstrap veya t) −20'nin altındaysa ZARAR UYARISI. Uyarı yokluğu koruma kanıtı değildir.",
    tani=["Amaç uyuşmazlığı güçlenir: 4H'nin P kopyaları B'de F'den kısa yaşarken indirimli oyun getirisi F'den düşük değilse.", "Amaç uyuşmazlığı çürür: P'nin indirimli getirisi F'ninkinden açıkça düşükse (dört akışın dördünde ve dünya %95 aralığı sıfırın altında).",
          "Zorlanan içme yaşamı uzatıp indirimli getiriyi artırmıyorsa, ödül sonraki içişi öğretmiyor demektir."],
    pilot="Pilot hüküm vermez. Doğrulama önerilir: iki akışta da 64. güncellemede B yaşamı H > P ve A ödülünde H−F ≥ −0,5. Aday sonuçlara göre değiştirilmez.",
    gecersiz="H, B'de P'den uzun yaşamazsa veya Y'den ayrılmazsa ihtiyaç payı açıklaması desteklenmez. N de P kadar kısalırsa sorun B değil, eğitimin sürmesidir.",
    sinir="Hiçbir sonuçta ana öğrenciye aktarım yoktur; sonraki ders başlatılmaz.")


def kok_ozeti(amac, akis, kip=None):
    if amac not in AMACLAR:
        raise DersHatasi("Bilinmeyen anahtar amacı.")
    return hashlib.sha256(f"{ANAHTAR_SURUMU}|{kip or ETKIN_KIP[0]}|{amac}|akis={int(akis)}".encode()).digest()[:8]


ETKIN_KIP = ["pilot"]                                     # deney_yurut planın kipini yazar; prova, pilotun anahtar alanını yalnız 'prova-' amaçlarıyla kullanır


def anahtar_plani(plan):
    y = {}
    for amac in AMACLAR:
        for r in ((0,) if amac.startswith("prova") or amac == "sabit" else range(1, max(plan["AKIS"], plan["DAL_AKIS"], plan["KOPYA_AKIS"]) + 1)):
            h = kok_ozeti(amac, r, "pilot" if plan["KIP"] == "prova" else plan["KIP"]).hex()
            if h in y or h.startswith("00000000"):
                raise DersHatasi(f"Anahtar çakışması: {amac}/{r}.")
            y[h] = f"{amac}/{r}"
    return y


def ham_anahtar(M, b):
    return M.jnp.asarray(np.frombuffer(b, ">u4").astype(np.uint32))


def anahtar(M, amac, akis):
    return ham_anahtar(M, kok_ozeti(amac, akis))


def anahtar_4h(M, amac, akis):
    """4H'nin kök anahtarı: yalnız 4H dünyalarını tanımak ve kayıtlı bir partiyi yeniden üretmek için."""
    return ham_anahtar(M, hashlib.sha256(f"4H-v1|{amac}|akis={int(akis)}".encode()).digest()[:8])


def tohumlu(amac, akis):
    return np.random.default_rng(int.from_bytes(kok_ozeti(amac, akis), "big"))


def kimlik_kur(A, plan, kaynak, ders4h):
    y = dict(sema=SONUC_SEMA, kaynak=kaynak, ders4h=ders4h, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, kural=KURAL, hipotezler=HIPOTEZLER, kollar={k: KOL_TANIM[k] for k in plan["KOLLAR"]}, ortam_su=ORTAM_SU, ciftler=[list(c) for c in CIFTLER],
             anahtar=dict(surum=ANAHTAR_SURUMU, amaclar=list(AMACLAR), analiz=ANALIZ_TOHUMU, kokler=anahtar_plani(plan)), eski_paneller={str(k): v for k, v in ESKI_PANEL.items()}, resmi=OLCUM_SETLERI, maske=list(TUM_ACIK),
             esikler=dict(PENCERE=PENCERE, HAVUZ=HAVUZ, FIRSAT_SU=FIRSAT_SU, DAL=[DAL_T, DAL_IZ], KRITIK=KRITIK, KRIZ_PENCERE=KRIZ_PENCERE, TOL=TOL, LP_TOL=LP_TOL, AV_TOL=AV_TOL, EYLEM_SAPMA=EYLEM_SAPMA, RESMI=[RESMI_ODUL, RESMI_YASAM], ZARAR_YASAM=ZARAR_YASAM, SIFIR=SIFIR))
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
    """Ana öğrenci, eski dersler ve gerçek 4H koşusu. Hiçbirine yazılmaz; hepsi başta ve sonda SHA-256 ile karşılaştırılır."""
    def __init__(self, kok, kaynak, ders4h, A):
        self.kok, self.bek = Path(kok), ders4h
        self.iz, self.eski_iz = self.izle(), self.eski_izle()
        ham = self._oku(self.kok / "ders_0003.npz", kaynak["npz"], "3. ders sonu öğrencisi")
        self._oku(self.kok / "son.npz", kaynak["npz"], "ana kayıt; farklıysa yeni veya çelişen bir öğrenci olabilir")
        self.duz, m, self.tohum = ac(ham)
        D = m["ders"]
        olcu = dict(ders=D["no"], durum=D["durum"], agirlik=agirlik_id({k[4:]: v for k, v in self.duz.items() if k.startswith("par/")}), meta_agirlik=m["son_agirlik"], guncelleme=m["toplam"]["guncelleme"], gecis=m["toplam"]["gecis"], adam=int(self.duz["adam/t"]),
                    parametre=int(sum(v.size for k, v in self.duz.items() if k.startswith("par/"))))
        bek = dict(ders=kaynak["ders"], durum="bitti", agirlik=kaynak["agirlik"], meta_agirlik=kaynak["agirlik"], guncelleme=kaynak["guncelleme"], gecis=kaynak["gecis"], adam=kaynak["adam"], parametre=kaynak["parametre"])
        yanlis = [k for k in bek if olcu[k] != bek[k]] + ([] if m["ayar"] == A else ["ayar"]) + [k for k, v in self.duz.items() if v.dtype.kind == "f" and not np.isfinite(v).all()]
        if yanlis:
            raise BozukKayit("Kaynak öğrenci beklenen 3. ders sonu değil: " + ", ".join(yanlis) + ". Deney başlatılmadı.")
        self.olcu, self.resmi = olcu, D["olcumler"]["son"]
        self.d4 = self.kok / "Ders4H" / ders4h["deney"]
        z = json.loads(self._oku(self.d4 / "TAMAM.json", ders4h["tamam"], "4H tamamlandı kaydı").decode("utf-8"))
        if hashlib.sha256(json.dumps(z["veri"], ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"] or z["veri"]["deney"] != ders4h["deney"]:
            raise BozukKayit("4H TAMAM.json iç zarfı veya deney kimliği uyuşmuyor.")
        self.ozet4h, self.hukum4h = z["veri"]["dosyalar"], z["veri"]["hukum"]

    def _oku(self, yol, beklenen, ne):
        yol = Path(yol)
        if not yol.is_file():
            raise BozukKayit(f"{yol} bulunamadı ({ne}). Doğru Drive hesabını bağla. Rastgele başlangıç veya yeniden eğitim yapılmadı.")
        ham = yol.read_bytes()
        if hashlib.sha256(ham).hexdigest() != beklenen:
            raise BozukKayit(f"{yol.name} beklenen SHA-256 değerini taşımıyor ({ne}). Deney başlatılmadı, dosyaya dokunulmadı.")
        return ham

    def dosya4h(self, ad):
        """4H'nin TAMAM listesindeki bir dosya; özeti tutmazsa durur."""
        if ad not in self.ozet4h:
            raise BozukKayit(f"4H kaydında {ad} yok.")
        return self._oku(self.d4 / ad, self.ozet4h[ad], "4H kaydı")

    def is4h(self, ad):
        """4H iş kaydının verisi: dış özet, iç zarf, deney kimliği ve iş adı birlikte doğrulanır."""
        z = json.loads(self.dosya4h(f"{ad}.json").decode("utf-8"))
        v = z["veri"]
        if hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()).hexdigest() != z["sha256"] or v["deney"] != self.bek["deney"] or v["is_"] != ad:
            raise BozukKayit(f"4H'nin {ad} kaydı başka bir işe veya deneye ait.")
        return v["veri"]

    def ogrenci(self, M):
        """Tam öğrenci kaydı. Alan, şekil ve tür uyuşmazsa sıfırlama yapılmaz."""
        s = M.sablon()
        b = duzle(s)
        if set(b) != set(self.duz) or any(tuple(v.shape) != self.duz[k].shape or np.dtype(v.dtype) != self.duz[k].dtype for k, v in b.items()):
            raise BozukKayit("Kaynak kaydın alanları bu ağınkiyle uyuşmuyor. Sıfırlama yapılmadı.")
        K = topla(s, self.duz, M.jnp.asarray)
        if agirlik_id(K["par"]) != self.olcu["agirlik"] or int(K["adam"]["t"]) != self.olcu["adam"]:
            raise BozukKayit("Kaynak öğrenci cihaza taşınırken değişti.")
        return K

    def kopya4h(self, M, kol, r):
        """4H'nin öğrenmiş kopyası: yalnız ağırlık. Kimliği 4H eğitim kaydıyla aynı olmalıdır."""
        par, m = ag_ac(self.dosya4h(f"ag_{kol}_{r}.npz"), M.par0)
        if m["agirlik"] != self.is4h(f"egitim_{kol}_{r}")["agirlik"]:
            raise BozukKayit(f"4H {kol}/{r} ağırlığı eğitim kaydıyla aynı değil.")
        return {k: M.jnp.asarray(v) for k, v in par.items()}

    def izle(self):
        return {p.name: ozet_dosya(p) for p in sorted(self.kok.glob("*")) if p.is_file() and p.suffix in (".npz", ".json") and p.name.startswith(("son", "onceki", "ders_"))}

    def eski_izle(self):
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in ESKI_DERSLER for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py", ".csv") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self):
        if self.izle() != self.iz or self.eski_izle() != self.eski_iz:
            raise Cakisma("Drive'daki ana kayıt, ders arşivleri veya 4A–4F ve 4H klasörleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


# ═════════════ 7 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900


class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4I/<deney>/ altına gider."""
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


# ═════════════ 8 · Ölçüm yardımcıları: 4H'den aynen ═════════════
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


def yanlis_es(n, r):
    """Sabit noktası olmayan permütasyon; akış boyunca değişmez."""
    if n < 2:
        raise DersHatasi("Kendine eşleşmesiz permütasyon için en az iki kayıt gerekir.")
    g = tohumlu("yanlis-es", r)
    while True:
        p = g.permutation(n)
        if (p != np.arange(n)).all():
            return p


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


def durum_ozeti(S, alan=("par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar")):
    return {k: agac_ozeti({k: S[k]}) for k in alan}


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


def dunya_kimlikleri(harita):
    return [hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(harita)]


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


def ayni_durum(kararli, x, y):
    """Aynı program, aynı girdi. Aygıt aynı çağrıyı birebir yineliyorsa (kararli) tam eşitlik istenir. Yinelemiyorsa, ölçümden önce konmuş kural: tam sayılar birebir, ondalıklar TOL içinde."""
    tam, fark = agac_farki(x, y)
    return bool(tam and (fark == 0 if kararli else fark <= TOL))


def ihtiyaclar(o):
    return np.rint(np.asarray(o, np.float32)[..., IHTIYAC] * 10).astype(int)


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


# ═════════════ 9 · Eski kararlar (yalnız K türü kollarda): 96 kayıt, yalnız RAM'de ═════════════
TABAKALAR = ("az_su_firsat", "az_su_toparlanan", "toparlanma_sonrasi", "rakip_ihtiyac", "normal")
ESKI_ALAN = ("obs", "gecici", "logit", "a", "v", "av")


def tabaka_bul(su, besin, enerji, firsat, aday, yasayan):
    """Bir dünyanın adımlarını gruplar [adım]. −1: aday değil; −2: su ≤ 3 olup 32 adımda toparlanamayan karar (hedef yapılmaz, yalnız sayılır)."""
    T = len(su)
    y = np.full(T, -1)
    ust = (su > KRITIK) & yasayan
    for t in np.flatnonzero(aday):
        if su[t] <= KRITIK:
            y[t] = (0 if firsat[t] else 1) if ust[t + 1:t + 33].any() else -2
        elif ((su[max(0, t - 16):t] <= KRITIK) & yasayan[max(0, t - 16):t]).any():
            y[t] = 2
        else:
            y[t] = 3 if min(besin[t], enerji[t]) <= KRITIK else 4
    return y


def eski_topla(M, K, r, plan, tur="ilk128", oyna=None):
    """96 ayrı normal A dünyası, dünya başına bir karar. ilk128: 4H kuralı. havuz: ilk 512 adımdan rastgele. tabakali: aynı havuzdan, en az temsil edilen tabakadan. Döner: kayıtlar (RAM) ve ham anı içermeyen özet."""
    jnp, n = M.jnp, plan["ESKI"]
    W = min(PENCERE if tur == "ilk128" else HAVUZ, M.A["OLC_T"])
    kok = [anahtar(M, a, r) for a in ("eski-dunya", "eski-eylem", "eski-cevre")]
    al, secim, bakilan, gecis, gae_fark, sayi, havuz, hav_av = {k: [] for k in ESKI_ALAN}, [], 0, 0, 0., dict.fromkeys(TABAKALAR, 0), dict.fromkeys((*TABAKALAR, "az_su_basarisiz"), 0), []
    for bas in range(0, plan["ESKI_EN_COK"], n):
        no = np.arange(bas, bas + n)
        D, R = M.jax.device_get((oyna or M.eski_oyna)(K["par"], K["bellek"], *kok, jnp.asarray(no.astype(np.int32)), W))
        D, R = {k: np.asarray(v) for k, v in D.items()}, {k: np.asarray(v) for k, v in R.items()}
        gae_fark = max(gae_fark, float(np.abs(gae_bagimsiz(R, R["v_uc"], M.A["GAMMA"], M.A["LAM"])[:len(D["av"])] - D["av"]).max()))
        gecis += int(D["uzunluk"].sum())
        iht, yas = ihtiyaclar(D["obs"]), np.arange(W)[:, None] < D["uzunluk"][None]
        for i, w in enumerate(no):
            if len(secim) == n:
                break
            bakilan += 1
            tb = tabaka_bul(iht[:, i, SU_NO], iht[:, i, 1], iht[:, i, 3], D["firsat"][:, i], D["aday"][:, i], yas[:, i])
            for j, a in enumerate(TABAKALAR):
                havuz[a] += int((tb == j).sum())
            havuz["az_su_basarisiz"] += int((tb == -2).sum())
            aday = D["aday"][:, i]
            hav_av.append(D["av"][aday, i])
            if tur.startswith("tabakali"):
                var = [j for j in range(len(TABAKALAR)) if (tb == j).any()]
                if not var:
                    continue
                aday = tb == min(var, key=lambda j: (sayi[TABAKALAR[j]], j))
            t = eski_adim_sec(aday, kok_ozeti("eski-secim", r), w)
            if t is None:
                continue
            sayi[TABAKALAR[tb[t]] if tb[t] >= 0 else "az_su_basarisiz"] = sayi.get(TABAKALAR[tb[t]] if tb[t] >= 0 else "az_su_basarisiz", 0) + 1
            secim.append((int(w), t))
            for k in ESKI_ALAN:
                al[k].append(D[k][t, i].copy())
        del D, R
        if len(secim) == n:
            break
    if len(secim) != n:
        raise DersHatasi(f"{r}. akışta {plan['ESKI_EN_COK']} dünyada yalnız {len(secim)} uygun eski karar bulundu.")
    if gae_fark > AV_TOL:
        raise DersHatasi(f"Eski kayıtların avantajı bağımsız GAE hesabıyla uyuşmadı (fark {gae_fark:.1e}).")
    E = {k: np.stack(v) for k, v in al.items()}
    E = dict(E, obs=E["obs"].astype(np.float32), a=E["a"].astype(np.int32), secim=np.array(secim, np.int32))
    y = np.asarray(M.karar(K["par"], K["bellek"], jnp.asarray(E["obs"]), jnp.asarray(E["gecici"]))["logit"])
    fark = float(np.abs(y - E["logit"]).max())
    if fark > LP_TOL or not all(np.isfinite(v).all() for v in E.values()):
        raise DersHatasi(f"Eski kararların özgün dağılımı yeniden kurulamadı (fark {fark:.1e}).")
    hav = np.concatenate(hav_av)
    return E, dict(tur=tur, kayit=n, bakilan_dunya=bakilan, yedek_dunya=max(0, bakilan - n), oynanan_gecis=gecis, gae_farki=gae_fark, tabaka=sayi, havuz=havuz, ayrik_ozet=agac_ozeti({k: E[k] for k in ("obs", "a", "secim", "gecici")}),
                   sayisal=[float(v) for v in E["logit"].mean(0)] + [float(E["av"].mean())], avantaj=dict(secilen=float(E["av"].mean()), havuz=float(hav.mean()), havuz_std=float(hav.std())), su_en_cok_3=int((ihtiyaclar(E["obs"])[:, SU_NO] <= KRITIK).sum()))


def eski_ayni_mi(a, b):
    return a["ayrik_ozet"] == b["ayrik_ozet"] and bool(np.abs(np.array(a["sayisal"]) - np.array(b["sayisal"])).max() <= LP_TOL)


def cihaza(M, E, lq):
    lq = np.asarray(lq, np.float32)
    return dict(obs=M.jnp.asarray(E["obs"]), gecici=M.jnp.asarray(E["gecici"]), lq=M.jnp.asarray(lq), q=M.jnp.asarray(np.exp(lq)))


def bos_eski(M, plan):
    """Eski karar kullanmayan kollar: maske sıfırdır, katsayı sıfırdır."""
    z = lambda k: M.jnp.zeros((plan["ESKI"], k), M.jnp.float32)
    return dict(obs=z(1345), gecici=z(21), lq=z(17), q=z(17))


def sunum_dizisi(deste, sunum):
    """[güncelleme, 8 Adam adımı, 2] kayıt numarası ve maske. 8: adım başına bir. 16: adım başına iki örneğin ortalaması. 2: yalnız 1. ve 5. adımda bir. Adam adımı sayısı hep 8'dir."""
    g = len(deste)
    s, m = np.zeros((g, 8, 2), np.int32), np.zeros((g, 8, 2), np.float32)
    if sunum == 8:
        s[:, :, 0], m[:, :, 0] = deste, 1
    elif sunum == 16:
        s[:], m[:] = deste.reshape(g, 8, 2), 1
    elif sunum == 2:
        s[:, [0, 4], 0], m[:, [0, 4], 0] = deste, 1
    else:
        raise DersHatasi("Sunum yalnız 2, 8 veya 16 olabilir.")
    return s, m


# ═════════════ 10 · Eğitim ═════════════
def su_plani(t, r, plan):
    """Güncelleme başına bölüm başlangıç suyu. karisik, kademeli ile aynı sayıda güncellemeyi her düzeyde geçirir."""
    g = plan["GUNCELLEME"]
    if t["plan"] is None:
        return np.full(g, t["su"], np.int32)
    s = np.repeat(np.array([9, 7, 5, 3], np.int32), -(-g // 4))[:g]
    return s if t["plan"] == "kademeli" else tohumlu("su-sirasi", r).permutation(s).astype(np.int32)


def akis_baslat(M, K, r, su, amac="egitim"):
    """Kaynağın ağırlık, Adam ve 64 yuvası; yeni dünyalar, sıfır kısa bağlam ve bölüm sayaçları."""
    jax, jnp, n = M.jax, M.jnp, M.A["N"]
    k0, k1 = jax.random.split(anahtar(M, amac, r))
    o, d = M.dogur_i(k0, n, jnp.asarray(int(su), jnp.int32))
    return dict(par=K["par"], adam=K["adam"], bellek=K["bellek"], dunya=d, obs=o, gecici=jnp.zeros((n, 21), jnp.float32), bol=dict(uzunluk=jnp.zeros(n, jnp.int32), odul=jnp.zeros(n, jnp.float32)), anahtar=k1)


def egitim_ayi(M, su=3, pay=0., sabit=0., kat=0., lr=1., sira=None, maske=None, yaz_=0):
    j, sf = M.jnp, (M.A["MINI"] * M.A["GECIS"], 2)
    return dict(su=j.asarray(int(su), j.int32), yaz=j.asarray(bool(yaz_)), pay=j.asarray(pay, j.float32), sabit=j.asarray(sabit, j.float32), kat=j.asarray(kat, j.float32), lr=j.asarray(lr, j.float32),
                sira=j.asarray(np.zeros(sf, np.int32) if sira is None else np.asarray(sira, np.int32)), maske=j.asarray(np.zeros(sf, np.float32) if maske is None else np.asarray(maske, np.float32)))


def sinyal_paylari(t, A, plan, w_ort):
    """(ihtiyaç payı, sabit pay). İkisi de geçiş başına (1 − γ)·C ölçeğindedir; sabit pay F'nin ortalama w'siyle çarpılır."""
    b = (1 - A["GAMMA"]) * plan["C"]
    return (b, 0.) if t["sinyal"] == "ihtiyac" else (0., b * w_ort) if t["sinyal"] == "sabit" else (0., 0.)


SERI = ("politika", "deger", "entropi", "risk", "kl", "kirpilan", "gradyan", "kirpildi", "eski_kl", "gr_ppo", "gr_eski")


def seri_satiri(o):
    a = {k: np.asarray(v, float) for k, v in o["adim"].items()}
    carp = a["gr_ppo"] * a["gr_eski"]
    var = carp > 0
    y = {k: float(a[k].mean()) for k in SERI}
    y.update(kosinus=float((a["gr_ic"][var] / carp[var]).mean()) if var.any() else None, guncelleme_normu=float(o["guncelleme_normu"]), av_std=float(o["av_std"]))
    if not all(np.isfinite(v) for v in y.values() if v is not None):
        raise DersHatasi("Sonlu olmayan eğitim ölçüsü.")
    return y


def devam_paketi(M, S, bilgi):
    """Araştırma kopyasının devam durumu. 64 yuva ve eski kayıtlar yazılmaz; yalnız özetleri vardır."""
    duz = {"S/" + k: np.asarray(v) for k, v in duzle(numpyye(M, {k: v for k, v in S.items() if k != "bellek"})).items()}
    if any(v.dtype.kind not in "biuf" or (v.dtype.kind == "f" and not np.isfinite(v).all()) for v in duz.values()):
        raise BozukKayit("Kaydedilemez veya sonlu olmayan devam durumu.")
    m = dict(bilgi, sema=DEVAM_SEMA, manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(m, ensure_ascii=False, sort_keys=True, allow_nan=False)), **duz)
    return f.getvalue()


def devam_ac(M, ham, K, bilgi):
    duz, m = dizi_paketi_ac(ham, DEVAM_SEMA)
    if any(m.get(k) != v for k, v in bilgi.items()):
        raise BozukKayit("Devam kaydı başka bir işe, denemeye veya ayara ait.")
    s = {k: v for k, v in M.sablon().items() if k != "bellek"}
    b, duz = duzle(s), {k[2:]: v for k, v in duz.items()}
    if set(b) != set(duz) or any(tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype for k, v in b.items()):
        raise BozukKayit("Devam kaydının alanları uyuşmuyor. Sıfırlama yapılmadı.")
    S = dict(topla(s, duz, M.jnp.asarray), bellek=K["bellek"])
    if int(S["adam"]["t"]) != m["adam_bas"] + m["guncelleme"] * M.A["MINI"] * M.A["GECIS"] or len(m["seri"]) != m["guncelleme"]:
        raise BozukKayit("Devam kaydının Adam sayacı güncelleme sayısıyla uyuşmuyor.")
    return S, m


def devam_bul(M, klasor, K, adlar, bilgi):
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


def uzaklik_olc(M, par, bellek, KUME, n):
    """F'nin kararından KL: eğitimde kullanılmayan A ve B gözlemleri (ve varsa 96 eski karar)."""
    return dict(guncelleme=n, **{a: {k: float(v) for k, v in M.jax.device_get(M.eski_olc(par, bellek, x)).items()} for a, x in KUME.items()})


def kol_egit(M, K, klasor, r, ad, w_ort, eski, sonda, bilgi, D, kanca=lambda ad: None):
    """Bir kolun bütün güncellemeleri. Her KAYIT güncellemede devam kaydı, NOKTALAR'da ağırlık paketi. eski: None veya (kayıtlar, hedef logları, özet)."""
    plan, t, adim = M.PLAN, KOL_TANIM[ad], M.A["MINI"] * M.A["GECIS"]
    if eski is None:
        X, deste, sira = bos_eski(M, plan), None, np.zeros((plan["GUNCELLEME"], 8, 2), np.int32)
        maske = np.zeros(sira.shape, np.float32)
    else:
        X = cihaza(M, eski[0], eski[1])
        deste = sunum_destesi(plan["ESKI"], r, dict(plan, SUNUM=t["sunum"]))
        sira, maske = sunum_dizisi(deste, t["sunum"])
    KUME = dict(sonda)
    if eski is not None:
        KUME["eski96"] = dict(obs=X["obs"], gecici=X["gecici"], logit=M.jnp.asarray(eski[0]["logit"]))
    su, (pay, sabit) = su_plani(t, r, plan), sinyal_paylari(t, M.A, plan, w_ort)
    bilgi = dict(bilgi, is_=f"{r}/{ad}", kol=json.loads(json.dumps(t)), eski=None if eski is None else eski[2]["ayrik_ozet"], deste=None if deste is None else ozet256(deste), pay=[pay, sabit], kaynak=agirlik_id(K["par"]))
    adlar = [D.dosya(f"devam_{ad}_{r}_{i}").replace(".json", ".npz") for i in range(2)]
    dev, adam_bas = devam_bul(M, klasor, K, adlar, bilgi), int(K["adam"]["t"])
    if dev is None:
        S = akis_baslat(M, K, r, su[0])
        durum = dict(guncelleme=0, seri=[], say={}, kes={}, uzaklik=[uzaklik_olc(M, S["par"], K["bellek"], KUME, 0)], baslangic=durum_ozeti(S, ("par", "adam", "bellek", "gecici", "bol", "anahtar")), sure=[])
    else:
        S, m = dev
        durum = {k: m[k] for k in ("guncelleme", "seri", "say", "kes", "uzaklik", "baslangic", "sure")}
        yaz(f"  {ad} · {durum['guncelleme']}. güncellemeden sürüyor")
    while durum["guncelleme"] < plan["GUNCELLEME"]:
        i, b = durum["guncelleme"], time.monotonic()
        S, o, _ = M.blok_i(S, X, egitim_ayi(M, su[i], pay, sabit, t["kat"], t["lr"], sira[i], maske[i]))
        o = M.jax.device_get({k: o[k] for k in o})
        durum["sure"].append(round(time.monotonic() - b, 3))
        if not bool(o["sonlu"]):
            raise DersHatasi(f"{r}. akış {ad} kolunda {i + 1}. güncelleme sonlu olmayan sayı üretti.")
        durum["seri"].append(seri_satiri(o))
        for a in ("say", "kes"):
            for k, v in o[a].items():
                durum[a][k] = durum[a].get(k, 0) + (int(v) if a == "say" else float(v))
        durum["guncelleme"] = i + 1
        if (i + 1) % plan["KAYIT"] == 0 or i + 1 in plan["NOKTALAR"] or i + 1 == plan["GUNCELLEME"]:
            durum["uzaklik"].append(uzaklik_olc(M, S["par"], K["bellek"], KUME, i + 1))
            if i + 1 in plan["NOKTALAR"]:                 # ağırlık paketi devam kaydından önce yazılır: devam kaydı varsa paket de vardır
                klasor.yaz(ag_dosyasi(D, ad, r, i + 1), ag_paketi(numpyye(M, S["par"]), dict(kol=ad, akis=r, guncelleme=i + 1)))
            klasor.yaz(adlar[durum["guncelleme"] // plan["KAYIT"] % 2], devam_paketi(M, S, dict(bilgi, **durum, adam_bas=adam_bas)))
            kanca(f"guncelleme/{r}/{ad}/{i + 1}")
    if agac_ozeti(S["bellek"]) != agac_ozeti(K["bellek"]):
        raise DersHatasi("Salt okunur 64 yuva eğitimde değişti.")
    if int(S["adam"]["t"]) != adam_bas + plan["GUNCELLEME"] * adim or durum["say"]["gecis"] != M.A["N"] * M.A["T"] * plan["GUNCELLEME"]:
        raise DersHatasi("Adam veya geçiş sayacı plandakiyle uyuşmuyor.")
    par = numpyye(M, S["par"])
    ag = {str(g): ag_ac((klasor.yol / ag_dosyasi(D, ad, r, g)).read_bytes(), M.par0)[1]["agirlik"] for g in plan["NOKTALAR"]}
    if ag[str(plan["GUNCELLEME"])] != agirlik_id(par):
        raise BozukKayit("Son ağırlık paketi eğitim sonu ağırlığıyla aynı değil.")
    return dict(akis=r, kol=ad, guncelleme=durum["guncelleme"], adam=int(S["adam"]["t"]), adam_adimi=plan["GUNCELLEME"] * adim, say=durum["say"], kes=durum["kes"], seri=durum["seri"], uzaklik=durum["uzaklik"], baslangic=durum["baslangic"], pay=[pay, sabit], su=np.bincount(su, minlength=10).tolist(),
                deste=bilgi["deste"], sunum=0 if deste is None else int(deste.size), agirlik=ag, yuva_ozeti=agac_ozeti(K["bellek"]), parametre_farki=float(np.sqrt(sum(np.square(par[k].astype(float) - np.asarray(K["par"][k], float)).sum() for k in par))), guncelleme_sn=float(np.median(durum["sure"])), toplam_sn=round(sum(durum["sure"]), 1))


def ag_dosyasi(D, ad, r, g):
    return D.dosya(f"ag_{ad}_{r}_{g}").replace(".json", ".npz")


# ═════════════ 11 · Değerlendirme: öğrenme yok, ek sinyal yok ═════════════
OLCUM_YENI = ("firsat_az", "kullan_az", "firsat_cok", "kullan_cok", "icme_128")
OLCUM_EK = ("top_ilk", "icme_oyun", "ilk_su", "getiri", "iyilik", *OLCUM_YENI)
ONDALIK = dict(odul=3, maliyet=5, getiri=5, iyilik=4)


def panel_anahtari(M, x):
    if "resmi" in x:
        return M.jax.random.PRNGKey(x["resmi"])
    k = anahtar_4h(M, x["amac"], x["akis"]) if x.get("ders") == "4H" else anahtar(M, x["amac"], x["akis"])
    return M.jax.random.fold_in(k, x["parti"])


def panel_haritasi(M, x):
    if not hasattr(M, "_harita"):
        M._harita = M.jax.jit(lambda k: M.dogur(k, M.A["OLC_N"])[1].map)
    return dunya_kimlikleri(M._harita(M.jax.random.split(panel_anahtari(M, x))[0]))


def parti_i(M, par, bellek, x):
    """64 dünyalık bir parti; dünya başına bir bölüm. Yalnız oyunun kendi ödülü sayılır."""
    jnp = M.jnp
    e, _ = M.jax.device_get(M.olc_i(par, bellek, jnp.array(TUM_ACIK, jnp.float32), panel_anahtari(M, x), jnp.asarray(ORTAM_SU[x["ortam"]], jnp.int32)))
    ham = {q: (np.round(np.asarray(v, float), ONDALIK[q]) if q in ONDALIK else np.asarray(v).astype(int)).tolist() for q, v in e.items() if q != "basarim"}
    n = len(ham["uzunluk"])
    ham["dunya_no"] = [(x.get("parti") or 0) * n + i for i in range(n)]
    b = np.asarray(e["basarim"])
    ham["basarim"], ham["basarim_bit"] = b.sum(1).astype(int).tolist(), (b.astype(np.int64) << np.arange(b.shape[1])).sum(1).tolist()
    ham["dunya"] = panel_haritasi(M, x)
    return ham


def panel_isleri(ad, r, g, plan):
    """g: güncelleme sayısı. F için 0."""
    return [dict(ad=f"olcum_{ad}_{g}_{r}_{o}_{q}", amac=f"panel-{o}", akis=r, parti=q, ortam=o) for o in ORTAMLAR for q in range(plan["PARTI"])]


def panel_denetle(h, n, ad, ortam, parti):
    """Bütün alanlar tam, sonlu ve kendi içinde tutarlı mı?"""
    gerek = set(OLCUM_SAYILARI) | {"odul", "basarim", "basarim_bit", "olum", "sure", "bitmedi", "lav", "uykuda_kesilen", "dunya_no", "maliyet", "uyku_en_uzun", "ilk_yeme", "ilk_icme", "dunya", *OLCUM_EK}
    kotu = sorted(gerek ^ set(h)) or [k for k, v in h.items() if len(v) != n or (k != "dunya" and not np.isfinite(np.asarray(v, float)).all())]
    if not kotu:
        d = {k: np.array(h[k]) for k in ("olum", "sure", "bitmedi", "uzunluk", "top_ilk", "icme_oyun", "ilk_su", "dunya_no", "icme", "ilk_icme", *OLCUM_YENI)}
        kotu = [k for k, m in (("uzunluk", d["uzunluk"] >= 1), ("bölüm sonu", d["olum"] + d["sure"] + d["bitmedi"] == 1), ("başarım", basarim_matrisi(h).sum(1) == np.array(h["basarim"])), ("başlangıç suyu", d["ilk_su"] == ORTAM_SU[ortam]),
                               ("dünya sırası", d["dunya_no"] == np.arange(parti * n, (parti + 1) * n)), ("içme başarımı", (d["icme_oyun"] > 0) == (basarim_matrisi(h)[:, BASARIMLAR.index("su içme")] == 1)),
                               ("olay zamanı", (d["top_ilk"] <= d["uzunluk"]) & (d["icme_oyun"] <= d["uzunluk"]) & (d["top_ilk"] != 0) & (d["icme_oyun"] != 0)),
                               ("fiziki artış oyunun içmesinden önce olamaz", (d["ilk_icme"] < 0) | ((d["icme_oyun"] > 0) & (d["icme_oyun"] <= d["ilk_icme"]))),
                               ("toparlanma içmesiz olmaz", (ortam == "A") | (d["top_ilk"] < 0) | ((d["icme_oyun"] > 0) & (d["icme_oyun"] <= d["top_ilk"]))),
                               ("ölüm geçişi toparlanma sayılmaz", ~((d["olum"] == 1) & (d["top_ilk"] == d["uzunluk"]))), ("fırsat", (d["kullan_az"] <= d["firsat_az"]) & (d["kullan_cok"] <= d["firsat_cok"]) & (d["icme_128"] <= d["icme"])),
                               ("w", (np.array(h["iyilik"]) >= 0) & (np.array(h["iyilik"]) <= d["uzunluk"] + 1e-3))) if not np.all(m)]
        if len(set(h["dunya"])) != n:
            kotu.append("yinelenen dünya")
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")


def birlestir(*h):
    return {k: sum((list(x[k]) for x in h), []) for k in h[0]}


OLCU_ADI = dict(toparlanma="128 geçişte toparlanma", odul="bölüm ödülü", getiri="indirimli oyun getirisi (γ = 0,99)", uzunluk="yaşam (adım)", icme128="128 geçişte ilk içme (oyun kaydı)", fiziki128="128 geçişte ilk su artışı (fiziki)", ilk_icme_sinirli="ilk içme süresi (128 ile sınırlı)", erken_olum="ilk 128 geçişte ölüm",
                icme="içme (su artışı)", dusuk_su_payi="su ≤ 3 adım payı", susuz_payi="su = 0 adım payı", dusuk_besin_payi="besin ≤ 3 adım payı", dusuk_enerji_payi="enerji ≤ 3 adım payı", w_ort="ortalama w (en düşük ihtiyaç / 9)", olum_susuz="su = 0 iken ölüm", hasar_ihtiyac="ihtiyaç hasarı", hasar_yaratik="yaratık hasarı",
                yeme="yeme", uyku="uyku adımı", basarim="başarım sayısı", top8="ilk içişten sonra 8 adımda su > 3", top16="ilk içişten sonra 16 adımda su > 3", top32="ilk içişten sonra 32 adımda su > 3", yeni_kriz="su krizine giriş")
YUZDE = ("toparlanma", "icme128", "fiziki128", "erken_olum", "dusuk_su_payi", "susuz_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "olum_susuz", "top8", "top16", "top32")


def olculer(h, ortam, tam=True):
    """Dünya başına ölçüler; paydada bütün dünyalar vardır. tam=False: 4H kayıtlarında bulunmayan alanlar atlanır."""
    d = {k: np.asarray(h[k], np.float64) for k in ("odul", "uzunluk", "yeme", "icme", "uyku", "basarim", "hasar_yaratik", "hasar_ihtiyac", "olum_susuz")}
    t, f, w = (np.asarray(h[k]) for k in ("icme_oyun", "ilk_icme", "top_ilk"))
    ic = (t >= 1) & (t <= PENCERE)
    d.update(icme128=ic * 1., fiziki128=((f >= 1) & (f <= PENCERE)) * 1., ilk_icme_sinirli=np.where(ic, t, PENCERE) * 1., erken_olum=((np.asarray(h["olum"]) == 1) & (d["uzunluk"] <= PENCERE)) * 1., susuz_payi=np.asarray(h["susuz"]) / d["uzunluk"], yeni_kriz=np.asarray(h["acil_su"]) - (ortam == "B") * 1.)
    d.update({f"dusuk_{a}_payi": np.asarray(h[f"dusuk_{a}"], np.float64) / d["uzunluk"] for a in ("su", "besin", "enerji")})
    if tam:
        d.update(getiri=np.asarray(h["getiri"], np.float64), w_ort=np.asarray(h["iyilik"], np.float64) / d["uzunluk"])
    if ortam == "B":
        d.update(toparlanma=((w >= 1) & (w <= PENCERE)) * 1., **{f"top{k}": ((t >= 1) & (w >= 1) & (w - t <= k)) * 1. for k in (8, 16, 32)})
    b = basarim_matrisi(h)
    d.update({f"beceri/{ad}": b[:, i] * 1. for i, ad in enumerate(BASARIMLAR)})
    return d


# ═════════════ 12 · Teşhis: yeni eğitim yok ═════════════
DILIMLER = ((1, 32), (33, 64), (65, 96), (97, 128), (129, 10 ** 6), (-1, -1))
DILIM_ADI = ("1–32", "33–64", "65–96", "97–128", "128 sonrası", "içmedi")


def pay(a, b):
    return dict(pay=int(a), payda=int(b), oran=float(a / b) if b else None)


def ort_(x):
    return float(np.mean(x)) if len(x) else None


def dilim_tablosu(h):
    """İlk içiş zamanına göre bölümler. Süresi olmayan sıfır yazılmaz; oranların pay ve paydası açıktır. Koşullu gruplar eğitimden sonra oluşur; nedensellik göstermez."""
    d = {k: np.array(h[k], float) for k in ("icme_oyun", "top_ilk", "uzunluk", "olum", "sure", "bitmedi", "dusuk_su", "susuz", "icme", "hasar_yaratik", "hasar_ihtiyac", "odul", "olum_susuz")}
    y = {}
    for ad, (a, b) in zip(DILIM_ADI, DILIMLER):
        m = (d["icme_oyun"] >= a) & (d["icme_oyun"] <= b)
        q = {k: v[m] for k, v in d.items()}
        n, u, ic = int(m.sum()), q["uzunluk"].sum(), a > 0
        son = q["uzunluk"] - q["icme_oyun"] if ic else None
        top = q["top_ilk"] > 0
        y[ad] = dict(n=n, yasam=ort_(q["uzunluk"]), odul=ort_(q["odul"]), olum_128=pay(((q["olum"] == 1) & (q["uzunluk"] <= PENCERE)).sum(), n), olum=int(q["olum"].sum()), sure=int(q["sure"].sum() + q["bitmedi"].sum()), su_dusuk=pay(q["dusuk_su"].sum(), u), su_sifir=pay(q["susuz"].sum(), u), susuz_olum=pay(q["olum_susuz"].sum(), n),
                     yaratik_hasari_100=float(q["hasar_yaratik"].sum() / u * 100) if n else None, ihtiyac_hasari_100=float(q["hasar_ihtiyac"].sum() / u * 100) if n else None)
        if ic:
            y[ad].update(toparlanan=pay(top.sum(), n), sure_ort=ort_((q["top_ilk"] - q["icme_oyun"])[top]), **{f"top{k}": pay((top & (q["top_ilk"] - q["icme_oyun"] <= k)).sum(), n) for k in (8, 16, 32)}, gec=int((q["top_ilk"] > PENCERE).sum()), hic=int((q["top_ilk"] == -1).sum()),
                         sonra_yasam=ort_(son), sonra_icme_100=float((q["icme"].sum() - n) / son.sum() * 100) if n and son.sum() else None)
    return y


def ayristir(f, k):
    """Aynı dünyalarda yaşam ve ödül farkının, 128 geçişte kimin toparlandığına göre betimleyici ayrışımı. Katkıların toplamı genel farktır."""
    t = [(np.array(h["top_ilk"]) >= 1) & (np.array(h["top_ilk"]) <= PENCERE) for h in (f, k)]
    dy, do, n = np.array(k["uzunluk"], float) - np.array(f["uzunluk"], float), np.array(k["odul"], float) - np.array(f["odul"], float), len(t[0])
    return {ad: dict(n=int(m.sum()), yasam=ort_(dy[m]), odul=ort_(do[m]), yasam_katki=float(dy[m].sum() / n)) for ad, m in (("ikisi", t[0] & t[1]), ("yalniz_F", t[0] & ~t[1]), ("yalniz_kol", ~t[0] & t[1]), ("hicbiri", ~t[0] & ~t[1]))}


def kayit_teshisi(kaynak):
    """160 gerçek 4H partisi. Dış SHA-256, iç zarf, deney kimliği, iş adı ve kollar arası dünya eşliği doğrulanır; A ve B dünyaları birbirine eşlenmez."""
    b, P, dosya = kaynak.bek, {}, 0
    for o in ORTAMLAR:
        for kol_ in b["kollar"]:
            q = [[kaynak.is4h(f"olcum_{kol_}_{r}_{o}_{i}")["panel"] for i in range(b["parti"])] for r in range(1, b["akis"] + 1)]
            dosya += sum(map(len, q))
            P[o, kol_] = birlestir(*(birlestir(*x) for x in q))
        F = P[o, "F"]
        if len(set(F["dunya"])) != b["akis"] * b["parti"] * b["dunya"] or any(P[o, k]["dunya"] != F["dunya"] for k in b["kollar"]):
            raise BozukKayit("4H kayıtlarında kollar aynı dünyaları taşımıyor. Teşhis üretilmedi.")
    if set(P["A", "F"]["dunya"]) & set(P["B", "F"]["dunya"]):
        raise BozukKayit("4H'de A ve B aynı dünyayı taşıyor.")
    y = dict(dosya=dosya, bolum=sum(len(h["dunya"]) for h in P.values()), hukum=kaynak.hukum4h, tablo={}, dilim={}, ayrisma={}, uyusmayan={}, ortalama={}, ortak={})
    for (o, k), h in P.items():
        t, w, i, f = (np.array(h[x]) for x in ("icme_oyun", "top_ilk", "icme", "ilk_icme"))
        D_, R_ = (t >= 1) & (t <= PENCERE), (w >= 1) & (w <= PENCERE)
        g, hic = D_ & ~R_, D_ & (w == -1)
        y["uyusmayan"][f"{o}/{k}"] = dict(farkli=int((t != f).sum()), oyun_128=int(D_.sum()), fiziki_128=int(((f >= 1) & (f <= PENCERE)).sum()), fiziki_hic=int(((t > 0) & (f < 0)).sum()), fiziki_gec=int(((t > 0) & (f > t)).sum()))
        y["ortalama"][f"{o}/{k}"] = {a: float(np.mean(v)) for a, v in olculer(h, o, False).items() if not a.startswith("beceri/")}
        if o == "B":
            y["tablo"][k] = dict(yasam=float(np.mean(h["uzunluk"])), icti=int(D_.sum()), toparlandi=int(R_.sum()), icti_yetismedi=int(g.sum()), gec=int((g & (w > PENCERE)).sum()), hic=int(hic.sum()), hic_iki_artis=int((hic & (i >= 2)).sum()), hic_erken_icen=int((hic & (t <= 96)).sum()))
            y["dilim"][k] = dilim_tablosu(h)
            if k != "F":
                f_ = P["B", "F"]
                y["ayrisma"][k] = ayristir(f_, h)
                fD, fR = [(np.array(f_[a]) >= 1) & (np.array(f_[a]) <= PENCERE) for a in ("icme_oyun", "top_ilk")]
                y["ortak"][k] = dict(ikisi_icti=int((D_ & fD).sum()), F_toparlandi=int((D_ & fD & fR).sum()), kol_toparlandi=int((D_ & fD & R_).sum()), yalniz_F=int((fR & ~R_).sum()), yalniz_kol=int((R_ & ~fR).sum()))
    return y


def icme_fizigi(M, K):
    """Kurulu gerçek oyunda aynı dünyada tek DO: su 3 / 8 / 9 ve başarım kapalı / açık. Ölçülen: ham ödül, su değişimi, başarım, susama sayacı."""
    jnp, n = M.jnp, 6
    o, d = M.dogur_ham(M.jax.random.fold_in(anahtar(M, "prova-B", 0), 7), n, jnp.asarray(9, jnp.int32))
    h = np.array(d.map); p = np.asarray(d.player_position); yon = np.asarray(d.player_direction)
    from craftax.craftax_classic.constants import DIRECTIONS
    on = p + np.asarray(DIRECTIONS)[yon]
    h[np.arange(n), on[:, 0], on[:, 1]] = M.su_blok
    su, bas = np.array([3, 8, 9] * 2), np.arange(n) >= 3
    bs = np.array(d.achievements); bs[:, M.icme_no] = bas
    bos = lambda m: m.replace(mask=jnp.zeros_like(m.mask))
    d = d.replace(map=jnp.asarray(h.astype(np.asarray(d.map).dtype)), player_drink=jnp.asarray(su.astype(np.asarray(d.player_drink).dtype)), player_thirst=jnp.full(n, 7., d.player_thirst.dtype), achievements=jnp.asarray(bs), **{k: bos(getattr(d, k)) for k in ("zombies", "cows", "skeletons", "arrows")})
    o = M.jax.vmap(M.env.get_obs)(d).astype(o.dtype)
    _, d2, x = M.oyna(M.jax.random.PRNGKey(3), d, o, jnp.full(n, M.do_no, jnp.int32), n)
    return [dict(su=int(su[i]), basarim_onceden=bool(bas[i]), odul=round(float(x["odul"][i]), 4), su_artisi=int(d2.player_drink[i]) - int(su[i]), basarim_sonra=bool(d2.achievements[i, M.icme_no]), fiziki_kayit=bool(x["icme"][i]), susama=float(d2.player_thirst[i])) for i in range(n)]


def kopya_isleri(plan):
    """F ve 4H'nin P, K kopyaları, 4H'de hiç kullanılmamış yeni dünyalarda."""
    return [dict(ad=f"kopya_{k}_{r}_{o}", kol=k, amac=f"kopya-{o}", akis=r, parti=0, ortam=o) for r in range(1, plan["KOPYA_AKIS"] + 1) for k in ("F", "P", "K") for o in ORTAMLAR]


def dal_isi(M, K, kaynak, r, plan):
    """Üç politikanın kendi ilk içişinden sonra dallanma: her kaynak durumdan F, P ve K; her biri doğal ve ilk ZORLA adımı DO'ya zorlanmış."""
    jnp, jax = M.jnp, M.jax
    pol = dict(F=K["par"], P=kaynak.kopya4h(M, "P", r), K=kaynak.kopya4h(M, "K", r))
    y, iz = {}, []
    for ka, p0 in pol.items():
        kopya, t = M.ilk_icis(p0, K["bellek"], anahtar(M, "dal-kaynak", r), jnp.asarray(3, jnp.int32))
        t, var = np.asarray(t), np.asarray(t) > 0
        d = kopya[0]
        y[ka] = dict(icen=int(var.sum()), dunya=len(var), ilk_icis=t.tolist(), su=np.asarray(d.player_drink).astype(int).tolist(), durum=agac_ozeti(dict(d=d, o=kopya[1], g=kopya[2])), dal={})
        for ko, p in pol.items():
            for z in (0, plan["ZORLA"]):
                s, i = jax.device_get(M.dal(p, K["bellek"], kopya, jnp.asarray(var), anahtar(M, "dal-devam", r), jnp.asarray(z, jnp.int32)))
                y[ka]["dal"][f"{ko}/{z}"] = {k: np.round(np.asarray(v, float), 5).tolist() if np.asarray(v).dtype.kind == "f" else np.asarray(v).astype(int).tolist() for k, v in s.items()}
                i = {k: np.asarray(v) for k, v in i.items()}
                for w in np.flatnonzero(var)[:4]:
                    for a in range(len(i["a"])):
                        if i["canli"][a, w]:
                            iz.append([r, int(w), ka, ko, z, a, *(int(i[k][a, w]) for k in ("su", "su2")), round(float(i["susama"][a, w]), 1), *(int(i[k][a, w]) for k in ("can", "besin", "enerji", "a", "firsat", "gorunur", "ilk_basarim")), round(float(i["odul"][a, w]), 3), round(float(i["v"][a, w]), 4), int(i["olum"][a, w]), int(i["sure"][a, w])])
    return dict(kaynak=y, iz=iz)


IZ_BASLIK = ("akis", "dunya", "kaynak_durum", "surduren", "zorlanan_adim", "adim", "su_once", "su_sonra", "susama_sayaci", "can", "aclik_stoku", "enerji", "eylem", "gecerli_icme_firsati", "su_gorunuyor", "ilk_icme_basarimi", "ortam_odulu", "deger", "olum", "zaman_kesimi")


def eslik_ozeti(L):
    """L: akış başına eşli dünya farkları. Akış ortalamaları ve akışlar sabitken yalnız dünya belirsizliği (%95). Az akışta bu aralık eğitim belirsizliğini içermez."""
    L = [np.asarray(x, float) for x in L if len(x)]
    if not L:
        return None
    m, v = [float(x.mean()) for x in L], [float(x.var(ddof=1) / len(x)) if len(x) > 1 else 0. for x in L]
    s = float(np.sqrt(sum(v)) / len(L))
    return dict(ortalama=float(np.mean(m)), akis=m, n=[len(x) for x in L], dunya95=[float(np.mean(m)) - 1.96 * s, float(np.mean(m)) + 1.96 * s])


def dal_ozeti(kay):
    """Her kaynak durum ayrı. Kollar aynı durumlardan sürdüğü için eşlidir. Ortalama: içen dünyalar."""
    y = {}
    al = lambda k, ka, d, a: np.array(k["kaynak"][ka]["dal"][d][a], float)[np.array(k["kaynak"][ka]["ilk_icis"]) > 0]
    for ka in ("F", "P", "K"):
        olc = ("yasam", "getiri", "odul", "icme", "gecerli_icme", "firsat")
        t = dict(icen=[k["kaynak"][ka]["icen"] for k in kay], kollar={}, zorla={})
        y[ka] = t
        if not sum(t["icen"]):                                 # hiçbir dünyada içilmedi: ortalama yoktur, sıfır yazılmaz
            continue
        for ko in ("F", "P", "K"):
            dg = [[al(k, ka, f"{ko}/0", a) for k in kay] for a in olc]
            t["kollar"][ko] = dict({a: float(np.concatenate(v).mean()) for a, v in zip(olc, dg)}, icme_100=float(100 * np.concatenate(dg[3]).sum() / np.concatenate(dg[0]).sum()), **{f"kriz_{n}": pay(sum(((al(k, ka, f"{ko}/0", "yeni_kriz") > 0) & (al(k, ka, f"{ko}/0", "yeni_kriz") <= n)).sum() for k in kay), sum(len(x) for x in dg[0])) for n in (32, 64, 128)})
            if ko != "F":
                t["kollar"][ko]["fark_F"] = {a: eslik_ozeti([al(k, ka, f"{ko}/0", a) - al(k, ka, "F/0", a) for k in kay]) for a in ("yasam", "getiri", "icme")}
            z = [d for d in kay[0]["kaynak"][ka]["dal"] if d.startswith(ko + "/") and d != f"{ko}/0"][0]
            t["zorla"][ko] = {a: eslik_ozeti([al(k, ka, z, a) - al(k, ka, f"{ko}/0", a) for k in kay]) for a in ("yasam", "getiri", "odul", "icme")}
    return y


def kopya_ozeti(P):
    """P[ortam][kol] = akış başına panel. Yeni dünyalarda 4H kopyaları: F'den eşli farklar."""
    y = {}
    for o in ORTAMLAR:
        O = {k: [olculer(h, o) for h in P[o][k]] for k in ("F", "P", "K")}
        a = [q for q in OLCU_ADI if q in O["F"][0]]
        y[o] = dict(ortalama={k: {q: float(np.mean([x[q].mean() for x in v])) for q in a} for k, v in O.items()}, fark={k: {q: eslik_ozeti([x[q] - f[q] for x, f in zip(O[k], O["F"])]) for q in a} for k in ("P", "K")},
                    firsat={k: {b: pay(sum(np.sum(h[f"kullan_{b}"]) for h in P[o][k]), sum(np.sum(h[f"firsat_{b}"]) for h in P[o][k])) for b in ("az", "cok")} for k in P[o]})
    return y


def tani_hukmu(KO):
    """Önceden yazılmış kural: amaç uyuşmazlığı açıklaması güçlendi mi, çürüdü mü?"""
    g, u = KO["B"]["fark"]["P"]["getiri"], KO["B"]["fark"]["P"]["uzunluk"]
    if all(v < 0 for v in g["akis"]) and g["dunya95"][1] < 0:
        return "ÇÜRÜDÜ: P'nin indirimli getirisi de F'den düşük; PPO kendi hedefinde de geriledi. Yaşam kaybı ödülün ufkuyla açıklanamaz."
    if u["dunya95"][1] < 0 and g["ortalama"] >= 0:
        return "GÜÇLENDİ: P daha kısa yaşıyor ama eğitildiği indirimli getiride F'den geri değil. Yaşam kaybı, unutmadan çok hedefin yaşamı görmemesiyle uyumlu."
    return "BELİRSİZ: indirimli getiri farkı bu açıklamayı ne güçlendiriyor ne çürütüyor."


# ═════════════ 13 · İstatistik ve karar sözleşmesi ═════════════
_BOOT = {}


def t_kritik(sd, p):
    """Student t'nin iki taraflı p düzeyindeki eşiği. Yoğunluk Simpson kuralıyla toplanır, eşik ikiye bölerek bulunur (dış kitaplık gerekmez)."""
    c = math.exp(math.lgamma((sd + 1) / 2) - math.lgamma(sd / 2)) / math.sqrt(sd * math.pi)

    def orta(b):                                          # P(|T| < b); x = tan(u) dönüşümüyle ağır kuyruk da doğru toplanır
        u = np.linspace(0, math.atan(b / math.sqrt(sd)), 4001)
        f = c * math.sqrt(sd) * np.cos(u) ** (sd - 1)
        return 2 * float((u[1] - u[0]) / 3 * (f[0] + f[-1] + 4 * f[1:-1:2].sum() + 2 * f[2:-1:2].sum()))
    a, b = 0., 1e4
    for _ in range(80):
        o = (a + b) / 2
        a, b = (o, b) if orta(o) < p else (a, o)
    return (a + b) / 2


def fark_tablosu(F, boot, duzey=DUZEY):
    """F: ölçü → eşli dünya farkı [akış, dünya]. Akışlar eşit ağırlıktadır. İki aşamalı yeniden örnekleme: önce akış, sonra eşli dünyalar."""
    ad = list(F)
    D = np.stack([np.asarray(F[k], np.float64) for k in ad], -1)
    if D.ndim != 3 or not D.size or not np.isfinite(D).all():
        raise BozukKayit("Eşli fark boş, eksik veya sonlu değil. Hüküm verilmedi.")
    r, n, _ = D.shape
    W, duz = cekilis_agirligi(r, n, boot), D.reshape(r * n, -1)
    O = np.concatenate([W[i:i + 2000].astype(np.float64) @ duz for i in range(0, boot, 2000)]) / (r * n)
    k = 50 * (1 - duzey)
    q = np.percentile(O, [2.5, 97.5, k, 100 - k], axis=0)
    t95, tk = (t_kritik(r - 1, .95), t_kritik(r - 1, duzey)) if r > 2 else (None, None)      # iki akışla t aralığı anlamlı değildir
    y = {}
    for i, a in enumerate(ad):
        tek = D[..., i].sum(1) / n
        ort, s = float(tek.sum() / r), float(np.std(tek, ddof=1) / np.sqrt(r)) if r > 1 else None
        y[a] = dict(n=r * n, ortalama=ort, akis=[float(v) for v in tek], birini_cikaran=[float((tek.sum() - v) / (r - 1)) for v in tek] if r > 1 else [], ar95=[float(q[0, i]), float(q[1, i])], ark=[float(q[2, i]), float(q[3, i])],
                    t95=None if t95 is None else [ort - t95 * s, ort + t95 * s], tk=None if tk is None else [ort - tk * s, ort + tk * s])
    return y


def kosul_hukmu(o, marj, nokta):
    if o["tk"] is None:
        return dict(saglandi=False, ters=False, eksik=["akış sayısı yetersiz"])
    k = dict(bootstrap=o["ark"][0] > marj + SIFIR, t=o["tk"][0] > marj + SIFIR, tek_akis=min(o["birini_cikaran"]) > marj + SIFIR)
    if nokta is not None:
        k["nokta"] = o["ortalama"] >= nokta - SIFIR
    return dict(saglandi=bool(all(k.values())), ters=bool(max(o["ark"][1], o["tk"][1]) < marj - SIFIR), eksik=[a for a, v in k.items() if not v])


def dusen_beceriler(X, Y):
    """F'de ≥ %80 olan ve en az 5 yüzde puan düşen beceriler. X, Y: beceri → (sayı, n)."""
    return [a for a in BASARIMLAR if 5 * Y[a][0] >= 4 * Y[a][1] and 20 * (Y[a][0] - X[a][0]) >= Y[a][1]]


def zarar_uyarisi(T):
    return [f"{o}: H−F yaşam" for o in ORTAMLAR if min(q[1] for q in (T[o]["H−F"]["uzunluk"]["ar95"], T[o]["H−F"]["uzunluk"]["t95"]) if q is not None) < ZARAR_YASAM - SIFIR]


def karar_ver(T, dusen):
    """Doğrulama hükmü. Son soru burada ayrılır: F'yi geçmek yeni öğrenmedir; yalnız P'yi geçmek daha az kayıptır."""
    I = {ad: [dict(k, sonuc=T[k["ortam"]][f"{k['X']}−{k['Y']}"][k["olcu"]], **kosul_hukmu(T[k["ortam"]][f"{k['X']}−{k['Y']}"][k["olcu"]], k["marj"], k["nokta"])) for k in L] for ad, L in IDDIALAR.items()}
    g, zarar, y = {ad: all(k["saglandi"] for k in L) for ad, L in I.items()}, zarar_uyarisi(T), []
    if zarar:
        h = "ZARAR UYARISI"
        y.append("ZARAR UYARISI: " + ", ".join(zarar) + " farkının %95 üst sınırı −20 adımın altında. Olumlu öneri durduruldu.")
    elif g["UYUM"] and g["KORUMA"]:
        h = "İHTİYACINI DAHA İYİ YÖNETMEYİ ÖĞRENDİ"
        y.append("H, su 3 ile başlayan bölümlerde donmuş öğrenciden daha çok toparlandı ve eski başarı sınırların içinde kaldı.")
    elif g["UYUM"]:
        h = "YENİ UYUM VAR, KORUMA GÖSTERİLEMEDİ"
        y.append("H, B'de toparlanmada donmuş öğrenciyi geçti; eski becerinin korunduğu gösterilemedi.")
    elif g["AZ_KAYIP"]:
        h = "YALNIZ DAHA AZ KAYBETTİ"
        y.append("H, olağan PPO'dan uzun yaşadı ama donmuş öğrenciyi geçtiği gösterilemedi. Bu yeni bir beceri değil, kısmi iyileşmedir.")
    elif g["KORUMA"]:
        h = "KORUDU, YENİ UYUM GÖSTERİLEMEDİ"
        y.append("Eski başarı sınırların içinde kaldı; yeni uyum gösterilemedi.")
    else:
        h = "BELİRSİZ"
        y.append("Hiçbir iddianın koşulları sağlanmadı. Belirsizlik, etki yok veya eşitlik demek değildir.")
    y.append("İhtiyaç payı, aynı büyüklükteki sabit yaşam payını geçti; etki payın ihtiyaca bağlı olmasından geliyor olabilir." if g["ICERIK"] else "İhtiyaç payının sabit yaşam payından iyi olduğu gösterilemedi; olumlu bir etki varsa ihtiyaç içeriğine bağlanamaz.")
    if any(dusen.values()):
        y.append("H'de F'ye göre en az 5 puan düşen yerleşik beceriler: " + "; ".join(f"{o}: {', '.join(v)}" for o, v in dusen.items() if v) + ".")
    y.append("Zarar uyarısı olmaması koruma kanıtı değildir.")
    return dict(hukum=h, iddialar=I, saglanan=[a for a, v in g.items() if v], zarar=zarar, yorum=y, ilerleme="Ana öğrenciye aktarım yoktur; sonraki ders başlatılmaz.")


def pilot_yonu(T, son):
    """Pilot hüküm vermez; yalnız doğrulamanın açılmaya değip değmediğini önceden yazılmış kuralla söyler. T: son noktadaki farklar."""
    hp, ha, hy, n = T["B"]["H−P"]["uzunluk"], T["A"]["H−F"]["odul"], T["B"]["H−Y"]["uzunluk"], T["B"]["P−N"]["uzunluk"]
    ok = min(hp["akis"]) > 0 and ha["ortalama"] >= -.5
    y = [f"{son}. güncellemede B yaşamı H−P: {' / '.join(tr(v, 1) for v in hp['akis'])} adım (akışlar); A ödülü H−F: {tr(ha['ortalama'])}.",
         "Önceden yazılan koşul sağlandı: doğrulama açılabilir (KIP = \"dogrulama\")." if ok else "Önceden yazılan koşul sağlanmadı: doğrulama önerilmez. Bu, etkinin olmadığını göstermez.",
         f"İhtiyaç payı ile sabit pay arasındaki B yaşam farkı (H−Y): {' / '.join(tr(v, 1) for v in hy['akis'])}. P−N: {' / '.join(tr(v, 1) for v in n['akis'])}.",
         "İki akış yalnız maliyet ve yön içindir; hiçbir üstünlük, koruma veya zarar yokluğu ilan edilmez."]
    z = zarar_uyarisi(T)
    if z:
        y.append("Pilotta da H−F yaşam farkının %95 üst sınırı −20'nin altında: " + ", ".join(z) + ".")
    return dict(hukum="PİLOT · HÜKÜM YOK", dogrulama_onerisi=bool(ok), zarar=z, yorum=y, ilerleme="Ana öğrenciye aktarım yoktur; sonraki ders başlatılmaz.")


# ═════════════ 14 · Ön kontrol: ayrı deneme anahtarları; hiçbir klasöre yazmaz ═════════════
def olayli_baslangic(M, K, su):
    """Prova dünyalarının ilk sekizde birinde ilk geçişte ölüm, ikinci sekizde birinde ilk geçişte süre sınırı kurulur."""
    jnp, n = M.jnp, M.A["N"]
    S, q = akis_baslat(M, K, 0, su, "prova-B"), max(1, n // 8)
    d, i = S["dunya"], np.arange(n)
    ol, sn = jnp.asarray(i < q), jnp.asarray((i >= q) & (i < 2 * q))
    koy = lambda k, v, x: jnp.where(k, jnp.asarray(v, x.dtype), x)
    return dict(S, dunya=d.replace(player_health=koy(ol, 1, d.player_health), player_food=koy(ol, 0, d.player_food), player_recover=koy(ol, -15, d.player_recover), timestep=koy(sn, int(M.P.max_timesteps) - 1, d.timestep))), np.asarray(ol), np.asarray(sn)


def potansiyel_ozdesligi(R, w0, w_uc, C, g, lam):
    """Ham ihtiyaç farkı Φ(s′) − Φ(s) ile, değer başlangıcı Φ kadar kaydırılmış eğitim; bizim (1 − γ)Φ(s′) payımızla aynı avantajı verir. Dönen: en büyük fark. w0[t]: karar anındaki w; R["iyilik"]: geçiş sonundaki w (ölümde 0)."""
    f0, f1 = C * w0, C * R["iyilik"]
    ham = dict(R, odul=R["odul"] + f1 - f0, v=R["v"] - f0, v_son=R["v_son"] - f1 * (R["bitti"] & ~R["olum"]))
    biz = dict(R, odul=R["odul"] + (1 - g) * f1)
    return float(np.abs(gae_bagimsiz(ham, R["v_uc"] - C * w_uc, g, lam) - gae_bagimsiz(biz, R["v_uc"], g, lam)).max())


def cekirdek_sinamalari(M, K, s):
    """Başlangıç, bölüm sınırı, ek sinyal, GAE, kayıp ve yuva kuralları; kurulu gerçek JAX ve Craftax ile."""
    jnp, n, A_ = M.jnp, M.A["N"], M.A
    np_ = lambda t: {k: np.asarray(v) for k, v in duzle(M.jax.device_get(t)).items()}
    k = anahtar(M, "prova-B", 0)
    x = M.jax.jit(lambda k: [M.dogur_ham(k, n, jnp.asarray(q, jnp.int32)) for q in (9, 3)] + [M.dogur(k, n)])(k)
    a, b, h = [np_(dict(o=q[0], d=q[1])) for q in x]
    s("su 9 başlangıcı gerçek reset ile birebir aynı", all(np.array_equal(a[q], h[q]) and a[q].dtype == h[q].dtype for q in a))
    s("su 3 başlangıcında tek fark su; türler aynı; ilk gözlem değişen durumdan", sorted(q for q in a if not np.array_equal(a[q], b[q])) == ["d/player_drink", "o"] and all(a[q].dtype == b[q].dtype for q in a) and (ihtiyaclar(b["o"]) == [9, 9, 3, 9]).all() and np.flatnonzero((a["o"] != b["o"]).any(0)).tolist() == [IHTIYAC.start + SU_NO])
    pay_, X, sonda = (1 - A_["GAMMA"]) * M.PLAN["C"], bos_eski(M, M.PLAN), {}
    for ad, su in ORTAM_SU.items():
        S, ol, sn = olayli_baslangic(M, K, su)
        S2, o, R_ = M.blok_i(S, X, egitim_ayi(M, su, pay=pay_))
        r = {q: np.asarray(v) for q, v in M.jax.device_get(R_).items()}
        ham = {q: np.asarray(v) for q, v in M.jax.device_get(M.blok_i(S, X, egitim_ayi(M, su))[2]).items()}
        s(f"{ad}: ölüm ve süre kesimi ayrı; yeniden doğuş aynı kuralda, kısa bağlam sıfır", r["olum"][0, ol].all() and r["bitti"][0, ol | sn].all() and not r["olum"][0, sn].any() and (ihtiyaclar(r["obs"][1, ol | sn]) == [9, 9, su, 9]).all() and not r["gecici"][1, ol | sn].any())
        w1 = np.asarray(M.iyilik(jnp.asarray(r["obs"])))
        son = np.concatenate([w1[1:], np.asarray(M.iyilik(S2["obs"]))[None]])
        ara_ = ~r["bitti"]
        s(f"{ad}: ihtiyaç payı ölümde 0, kesimde ödenir, başka her yerde sonraki gözlemin w'si; ham ödül değişmez", not r["ek"][r["olum"]].any() and (r["ek"][0, sn] > 0).all() and np.abs(r["iyilik"] - son)[ara_].max() <= 1e-6 and np.abs(r["ek"] - pay_ * r["iyilik"]).max() <= 1e-7 and np.array_equal(r["odul"], ham["odul"]) and np.array_equal(r["a"], ham["a"]) and not ham["ek"].any())
        gt = gae_bagimsiz(dict(r, odul=r["odul"] + r["ek"]), r["v_uc"], A_["GAMMA"], A_["LAM"])
        s(f"{ad}: değer önyüklemesi yalnız kesimde; GAE bağımsız hesapla aynı", not r["v_son"][0, ol].any() and (r["v_son"][0, sn] != 0).all() and np.abs(gt - r["av"]).max() <= AV_TOL)
        s(f"{ad}: ham ihtiyaç farkı + kaydırılmış değer = bizim pay (potansiyel özdeşliği)", potansiyel_ozdesligi(r, w1, np.asarray(M.iyilik(S2["obs"])), M.PLAN["C"], A_["GAMMA"], A_["LAM"]) <= AV_TOL)
        s(f"{ad}: 64 yuva değişmedi, Adam sayacı 8 arttı", agac_ozeti(S2["bellek"]) == agac_ozeti(K["bellek"]) and int(S2["adam"]["t"]) == int(K["adam"]["t"]) + A_["MINI"] * A_["GECIS"])
        d_, i = r["obs"].reshape(-1, 1345), np.linspace(0, r["obs"].shape[0] * n - 1, M.PLAN["SONDA"]).astype(int)
        g_ = r["gecici"].reshape(-1, 21)[i]
        x_ = dict(obs=jnp.asarray(d_[i].astype(np.float32)), gecici=jnp.asarray(g_.astype(np.float32)))
        sonda[f"gorulmemis_{ad}"] = dict(x_, logit=M.karar(K["par"], K["bellek"], x_["obs"], x_["gecici"])["logit"])
    S = akis_baslat(M, K, 0, 3, "prova-B")
    E = dict(obs=sonda["gorulmemis_A"]["obs"][:M.PLAN["ESKI"]], gecici=sonda["gorulmemis_A"]["gecici"][:M.PLAN["ESKI"]])
    lq = logsoftmax(np.asarray(sonda["gorulmemis_A"]["logit"])[:M.PLAN["ESKI"]][::-1].copy()).astype(np.float32)
    E.update(lq=jnp.asarray(lq), q=jnp.asarray(np.exp(lq)))
    tek = np.stack([np.arange(8) % len(lq), np.zeros(8, int)], 1), np.stack([np.ones(8), np.zeros(8)], 1)
    ag_ = lambda v: numpyye(M, v[0]["par"])
    p1, p2 = M.blok_i(S, X, egitim_ayi(M)), M.blok_i(S, X, egitim_ayi(M))
    M.KARARLI = agirlik_id(ag_(p1)) == agirlik_id(ag_(p2))
    s("sıfır katsayıda sonuç eski kaydın içeriğinden bağımsız", ayni_durum(M.KARARLI, ag_(M.blok_i(S, E, egitim_ayi(M, sira=tek[0], maske=tek[1]))), ag_(p1)))
    T = M.blok_i(S, E, egitim_ayi(M, kat=.05, sira=tek[0], maske=tek[1]))
    a = {q: np.asarray(v, float) for q, v in M.jax.device_get(T[1]["adim"]).items()}
    s("birleşik gradyan = PPO + 0,05 · eski", np.abs(np.sqrt(np.square(a["gr_ppo"]) + .1 * a["gr_ic"] + .0025 * np.square(a["gr_eski"])) / a["gradyan"] - 1).max() <= 1e-3 and a["eski_kl"].min() > 0)
    H, Y = M.blok_i(S, X, egitim_ayi(M, pay=pay_)), M.blok_i(S, X, egitim_ayi(M, sabit=pay_ * .5))
    s("N, P, Y ve H farklı ağırlığa gider; P, Y ve H aynı ilk oyunu oynar", len({agirlik_id(ag_(v)) for v in (p1, H, Y, T)}) == 4 and len({ozet256(np.asarray(v[2]["a"])) for v in (p1, H, Y)}) == 1)
    b = dict(is_="prova")
    S1b, _ = devam_ac(M, devam_paketi(M, H[0], dict(b, guncelleme=1, seri=[0], adam_bas=int(K["adam"]["t"]))), K, b)
    x, y = [M.blok_i(q, X, egitim_ayi(M, pay=pay_))[0] for q in (H[0], S1b)]
    s("devam kaydından sürdürme aynı sonucu verir", ayni_durum(M.KARARLI, numpyye(M, x), numpyye(M, y)))
    return sonda


def ozgun_cekirdek_denetimi(M, K):
    """3. dersin kendi oyun durumunda tek gerçek PPO güncellemesi: değişmemiş özgün çekirdek ile bütün ekleri sıfır blok_i. Ayrı derlendikleri için ağırlıkta TOL geçerlidir. Üç anahtar önceden bellidir."""
    y, X = [], bos_eski(M, M.PLAN)
    for i in range(3):
        S = dict(K, anahtar=M.jax.random.fold_in(anahtar(M, "prova-ppo", 0), i))
        S1, _, R1 = M.blok_iz(S)
        S2, _, R2 = M.blok_i(S, X, egitim_ayi(M, 9, yaz_=1))
        ayri = int((np.asarray(R1["a"]) != np.asarray(R2["a"])).any(0).sum())
        if ayri > EYLEM_SAPMA:
            raise DersHatasi(f"Özgün çekirdek ile sıfır ekli güncelleme {ayri} dünyada farklı eylem seçti. Tolerans büyütülmedi.")
        if ayri:
            y.append(dict(anahtar=i, ayrilan_dunya=ayri)); continue
        tam, fark = agac_farki(numpyye(M, S1), numpyye(M, S2))
        if not tam or fark > TOL:
            raise DersHatasi(f"Sıfır ekli güncelleme, özgün PPO güncellemesiyle aynı değil (ayrık durum aynı: {tam}, en büyük fark {fark:.1e}).")
        return y + [dict(anahtar=i, ayrilan_dunya=0, en_buyuk_fark=fark)]
    raise DersHatasi("Üç anahtarda da en az bir eylem ayrıldı; özgün çekirdekle karşılaştırma yapılamadı.")


def tekrar_4h(M, K, kaynak):
    """4H'nin kayıtlı bir partisi (akış 1, B, parti 0) F ve P kopyasıyla yeniden ölçülür. Aynı çıkarsa kopyaların 4H'dekiler olduğu oyunla da görülmüş olur; çıkmazsa yalnız bildirilir."""
    y = {}
    for k in ("F", "P"):
        e = kaynak.is4h(f"olcum_{k}_1_B_0")["panel"]
        h = parti_i(M, K["par"] if k == "F" else kaynak.kopya4h(M, k, 1), K["bellek"], dict(ders="4H", amac="panel-B", akis=1, parti=0, ortam="B"))
        alan = [a for a in e if a in h]
        y[k] = dict(alan=len(alan), dunya=len(e["dunya"]), ayni=int(sum(all(h[a][i] == e[a][i] for a in alan) for i in range(len(e["dunya"])))), yasam=[float(np.mean(e["uzunluk"])), float(np.mean(h["uzunluk"]))])
    return y


def on_kontrol(M, K, kaynak, gpu):
    R, b0, plan, s = {}, time.monotonic(), M.PLAN, Sina()
    if gpu and not any(q in str(K["par"]["orta_w"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Ağırlıklar GPU'da değil. CPU'ya sessizce geçilmedi.")
    R["resmi"], Y = resmi_tekrar(M, K, kaynak)
    yaz("  3. ders resmî dünyaları: " + " · ".join(f"{k} ödül {tr(v['odul'])}, yaşam {tr(v['yasam'], 1)}, {v['odul_yasam_ayni']}/{v['dunya']} dünya aynı" for k, v in R["resmi"].items()))
    b = time.monotonic()
    h = parti_i(M, K["par"], K["bellek"], dict(resmi=OLCUM_SETLERI["eski"], ortam="A"))
    e, derleme_olcum = Y["eski"], time.monotonic() - b
    ayni = int(sum(all(h[a][i] == e[a][i] for a in e if a != "maliyet") for i in range(len(e["odul"]))))
    if len(e["odul"]) - ayni > EYLEM_SAPMA:
        raise DersHatasi(f"4I ölçümü özgün ölçümü yeniden üretemedi: {ayni}/{len(e['odul'])} dünya. Ek sayaçlar oyunu değiştirmiş olabilir.")
    R["olcum_esligi"] = dict(ayni=ayni, dunya=len(e["odul"]), alan=len(e))
    R["tekrar_4h"] = tekrar_4h(M, K, kaynak)
    yaz("  4H'nin kayıtlı partisi: " + " · ".join(f"{k} {v['ayni']}/{v['dunya']} dünya birebir ({v['alan']} alan)" for k, v in R["tekrar_4h"].items()))
    b = time.monotonic()
    R["ozgun"] = ozgun_cekirdek_denetimi(M, K)
    sonda = cekirdek_sinamalari(M, K, s)
    R["ppo_sn"] = round(time.monotonic() - b, 1)
    R["icme_fizigi"] = f = icme_fizigi(M, K)
    s("ilk içme ham ödülü sonraki içmeden tam 1 fazla", all(abs(f[i]["odul"] - f[i + 3]["odul"] - 1) < 1e-4 for i in range(3)))
    s("su 9 iken içme başarıma sayılır ama su artışı yoktur", f[2]["basarim_sonra"] and f[2]["su_artisi"] == 0 and not f[2]["fiziki_kayit"])
    yaz(f"  İçme fiziği (gerçek oyun): su 3'te ilk içme ödülü {tr(f[0]['odul'])}, sonraki {tr(f[3]['odul'])}; ikisinde de su +{f[0]['su_artisi']}. Su 9'da ilk içme: ödül {tr(f[2]['odul'])}, su artışı {f[2]['su_artisi']}")
    S, sure, X = akis_baslat(M, K, 0, 3, "prova-B"), [], bos_eski(M, plan)
    for _ in range(3):
        b = time.monotonic(); S, q, _r = M.blok_i(S, X, egitim_ayi(M, pay=.02)); M.jax.device_get(q["sonlu"]); sure.append(time.monotonic() - b)
    b = time.monotonic(); parti_i(M, K["par"], K["bellek"], dict(resmi=OLCUM_SETLERI["yeni"], ortam="A")); parti = time.monotonic() - b
    gu, k, a = float(np.median(sure)), len(plan["KOLLAR"]), plan["AKIS"]
    olcum = a * 2 * plan["PARTI"] * (1 + k * len(plan["NOKTALAR"]))
    R.update(sinamalar=s.gecen, aygit_birebir_yineliyor=bool(M.KARARLI), guncelleme_sn=round(gu, 3), parti_sn=round(parti, 2), derleme_olcum_sn=round(derleme_olcum, 1), vram=vram(M.jax), ana_bellek=ana_bellek(), sure_sn=round(time.monotonic() - b0, 1),
             tahmini_dakika=dict(egitim=round(a * k * plan["GUNCELLEME"] * gu * 1.1 / 60, 1), degerlendirme=round(olcum * parti * 1.1 / 60, 1), teshis=round((plan["KOPYA_AKIS"] * 6 * parti + plan["DAL_AKIS"] * 21 * parti + (60 if plan["DAL_AKIS"] else 0)) / 60, 1), dunya_ve_rapor=round(2 + 2 * plan["PARTI"] / 4, 1)),
             tahmini_depolama_mb=round((a * k * (len(plan["NOKTALAR"]) * .37 + 2 * 1.2) + olcum * .036 + 1), 0))
    kaynak.denetle()
    yaz(f"Ön kontrol GEÇTİ · {len(s.gecen)} çekirdek sınaması · {R['sure_sn']:.0f} sn (derleme dahil) · güncelleme {gu:.2f} sn · 64 dünya {parti:.1f} sn · VRAM {R['vram']}")
    yaz(f"Tahmini kalan süre ≈ {sum(R['tahmini_dakika'].values()):.0f} dk {R['tahmini_dakika']} · depolama ≈ {R['tahmini_depolama_mb']:.0f} MB")
    return R, sonda


# ═════════════ 15 · Yürütme: iş başına bir doğrulanmış kayıt ═════════════
RAPOR_DOSYALARI = (f"{DERS}.json", f"{DERS}.md", "ortam.json", "akis_tablosu.csv", "dunya_kayitlari.csv", "kritik_izler.csv")
KOD_DOSYASI = "Dibekgoz_006B_Ders4I_T4.py"
IS_ON = ("kayit4h", "dunyalar", "sabit", "kopya_", "dal_", "eski_", "egitim_", "olcum_")


def eski_turler(plan):
    return sorted({t.replace("_yanlis", "") for t in (KOL_TANIM[k]["eski"] for k in plan["KOLLAR"]) if t})


def isler_sirasi(plan):
    ak = range(1, plan["AKIS"] + 1)
    y = ["kayit4h", "dunyalar"] + [x["ad"] for x in kopya_isleri(plan)] + [f"dal_{r}" for r in range(1, plan["DAL_AKIS"] + 1)] + ["sabit"]
    for r in ak:
        y += [x["ad"] for x in panel_isleri("F", r, 0, plan)] + [f"eski_{t}_{r}" for t in eski_turler(plan)]
        for k in plan["KOLLAR"]:
            y += [f"egitim_{k}_{r}"] + [x["ad"] for g in plan["NOKTALAR"] for x in panel_isleri(k, r, g, plan)]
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
    """Yeni panel, teşhis, eğitim başlangıcı ve eski karar dünyaları; 4H'nin ve önceki derslerin erişilebilir listeleriyle ve birbirleriyle ayrık mı? Eğitimde sonradan doğan dünyalar listede yoktur; ayrı kök anahtardan türerler."""
    jax, jnp, g, gor = M.jax, M.jnp, {}, {}

    def ekle_(ad, v, eski=False):
        for q in v:
            if q in gor and not (eski and gor[q][1]):
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gor[q][0]}. Deney durduruldu.")
            gor.setdefault(q, (ad, eski))
        g[ad] = dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest())
    dogum = jax.jit(lambda k: M.dogur(k, M.A["N"])[1].map)
    ayri = jax.jit(lambda k, no: jax.vmap(M.env.reset, in_axes=(0, None))(M.kat(k, no), M.P)[1].map)
    har = lambda k: dunya_kimlikleri(M._harita(jax.random.split(k)[0]))
    for r in range(1, plan["AKIS"] + 1):
        for x in panel_isleri("F", r, 0, plan):
            ekle_(f"panel/{r}/{x['ortam']}/{x['parti']}", panel_haritasi(M, x))
        ekle_(f"egitim/{r}", dunya_kimlikleri(dogum(jax.random.split(anahtar(M, "egitim", r))[0])))
        if eski_turler(plan):
            ekle_(f"eski/{r}", sum((dunya_kimlikleri(ayri(anahtar(M, "eski-dunya", r), jnp.arange(b, b + plan["ESKI"], dtype=jnp.int32))) for b in range(0, plan["ESKI_EN_COK"], plan["ESKI"])), []))
    for x in kopya_isleri(plan):
        if x["kol"] == "F":
            ekle_(f"kopya/{x['akis']}/{x['ortam']}", panel_haritasi(M, x))
    for r in range(1, plan["DAL_AKIS"] + 1):
        ekle_(f"dal/{r}", har(anahtar(M, "dal-kaynak", r)))
    ekle_("sabit", panel_haritasi(M, dict(amac="sabit", akis=0, parti=0)))
    ekle_("prova", dunya_kimlikleri(dogum(jax.random.split(anahtar(M, "prova-B", 0))[0])))
    yeni = sum(v["n"] for v in g.values())
    for ad, no in OLCUM_SETLERI.items():
        ekle_(f"resmi/{ad}", panel_haritasi(M, dict(resmi=no)), True)
    for r in range(1, DERS4H["akis"] + 1):
        for o in ORTAMLAR:
            for q in range(DERS4H["parti"]):
                ekle_(f"4H/{r}/{o}/{q}", panel_haritasi(M, dict(ders="4H", amac=f"panel-{o}", akis=r, parti=q)), True)
        ekle_(f"4H/egitim/{r}", dunya_kimlikleri(dogum(jax.random.split(anahtar_4h(M, "egitim", r))[0])), True)
    for no, n in ESKI_PANEL.items():
        ekle_(f"eski_panel/{no}", sum((har(jax.random.fold_in(jax.random.PRNGKey(no), q)) for q in range(n)), []), True)
    return dict(ozet=g, yeni_dunya=yeni, eski_dunya=sum(v["n"] for v in g.values()) - yeni, cakisma=0)


def deney_yurut(kok, A, plan, kaynak_bek, ders4h, *, yaz_kok=None, gpu_sart=True, zorla=False, kanca=None, motor=None, oyna=None):
    """Bütün akış. kok: kaynakların klasörü (salt okunur). yaz_kok: Ders4I klasörünün açılacağı yer. kanca, motor ve oyna yalnız testlerde verilir."""
    kanca = kanca or (lambda ad: None)
    ETKIN_KIP[0] = "pilot" if plan["KIP"] == "prova" else plan["KIP"]
    kaynak = Kaynak(kok, kaynak_bek, ders4h, A)
    yaz(f"Kaynaklar doğrulandı · {OGRENCI} · Adam {kaynak.olcu['adam']} · 4H {ders4h['deney']} ({kaynak.hukum4h}) · {len(kaynak.iz) + len(kaynak.eski_iz)} dosya izleniyor · yalnız okunur")
    deney, yapi = kimlik_kur(A, plan, kaynak_bek, ders4h)
    klasor = Klasor(yaz_kok or kok, deney)
    if (klasor.yol / "TAMAM.json").is_file():
        return bitmis_deney(klasor, kaynak, yapi)
    if gpu_sart:
        import jax
        if jax.default_backend() != "gpu":
            raise DersHatasi("JAX GPU görmüyor. Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU seç ve aynı hücreyi yeniden çalıştır. CPU'da başlatılmadı.")
    D = None
    try:
        M = motor or motor_kur(A, tohum_oku(kaynak.tohum)[0])
        M.PLAN = plan
        K, ortam = kaynak.ogrenci(M), surumler(M)
        yaz("Ortam: " + " · ".join(f"{k} {v}" for k, v in ortam.items()))
        ayri = {k: (ortam.get(k), v) for k, v in ders4h["ortam"].items() if ortam.get(k) != v}
        if ayri:
            yaz(f"Not: ortam 4H'den farklı ({ayri}). Kurulum değiştirilmedi; 3. ders dünyaları yeniden üretilemezse deney başlamaz.")
        yaz(f"▶ Ön kontrol · kip: {plan['KIP']} · kollar: F, {', '.join(plan['KOLLAR'])}")
        prova, sonda = on_kontrol(M, K, kaynak, gpu_sart)
        kanca("prova")
        if plan["KIP"] == "prova":
            yaz("Kip 'prova': hiçbir klasöre yazılmadı, eğitim başlatılmadı.")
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
        return _kosu(M, K, kaynak, klasor, yapi, D, sonda, kanca, oyna)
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


def ag_oku(M, klasor, D, k, r, g):
    """Kayıtlı ağırlık; eğitim kaydındaki kimlikle aynı olmalıdır."""
    y, p = D.oku(f"egitim_{k}_{r}"), klasor.yol / ag_dosyasi(D, k, r, g)
    if y is None or not p.is_file():
        return None
    try:
        par, m = ag_ac(p.read_bytes(), M.par0)
        return (par, m["agirlik"]) if m["agirlik"] == y["agirlik"][str(g)] else None
    except BozukKayit:
        return None


def _kosu(M, K, kaynak, klasor, yapi, D, sonda, kanca, oyna):
    plan, bas, jnp = yapi["plan"], time.monotonic(), M.jnp
    sira = isler_sirasi(plan)
    var = sum((klasor.yol / D.dosya(a)).is_file() for a in sira)
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum']} · kayıtlı iş {var}/{len(sira)}")

    def olc_(x, par, kim):
        def f():
            h = parti_i(M, par, K["bellek"], x)
            panel_denetle(h, M.A["OLC_N"], x["ad"], x["ortam"], x["parti"])
            kanca(f"olcum/{x['ad']}")
            return dict(agirlik=kim, panel=h)
        return D.yap(x["ad"], f)
    t = D.yap("kayit4h", lambda: kayit_teshisi(kaynak))
    yaz(f"  4H kayıtları: {t['dosya']} dosya, {t['bolum']} bölüm doğrulandı. B'de P−F yaşam farkı {tr(t['ortalama']['B/P']['uzunluk'] - t['ortalama']['B/F']['uzunluk'], 1)} adım; bunun {tr(t['ayrisma']['P']['ikisi']['yasam_katki'], 1)} adımı ikisinin de zamanında toparlandığı dünyalardan")
    d = D.yap("dunyalar", lambda: dunyalari_denetle(M, plan))
    yaz(f"  Dünya çakışması yok: {d['yeni_dunya']} yeni, {d['eski_dunya']} eski harita")
    L = kopya_isleri(plan)
    if any(D.oku(x["ad"]) is None for x in L):
        yaz("▶ Teşhis: 4H kopyaları yeni dünyalarda (eğitim yok)")
        for x in L:
            olc_(x, K["par"] if x["kol"] == "F" else kaynak.kopya4h(M, x["kol"], x["akis"]), yapi["kaynak"]["agirlik"] if x["kol"] == "F" else kaynak.is4h(f"egitim_{x['kol']}_{x['akis']}")["agirlik"])
    if L:
        q = kopya_ozeti({o: {k: [D.oku(f"kopya_{k}_{r}_{o}")["panel"] for r in range(1, plan["KOPYA_AKIS"] + 1)] for k in ("F", "P", "K")} for o in ORTAMLAR})
        yaz(f"  B'de P−F: yaşam {tr(q['B']['fark']['P']['uzunluk']['ortalama'], 1)} adım, indirimli getiri {tr(q['B']['fark']['P']['getiri']['ortalama'])} · {tani_hukmu(q)}")
    for r in range(1, plan["DAL_AKIS"] + 1):
        if D.oku(f"dal_{r}") is None:
            yaz(f"▶ Teşhis: ilk içişten sonra dallanma, akış {r}")
        D.yap(f"dal_{r}", lambda: dal_isi(M, K, kaynak, r, plan))
        kanca(f"dal/{r}")

    def sabit_():
        h = parti_i(M, K["par"], K["bellek"], dict(amac="sabit", akis=0, parti=0, ortam="B"))
        return dict(w_ort=round(float(np.sum(h["iyilik"]) / (np.sum(h["uzunluk"]) - np.sum(h["olum"]))), 6), dunya=len(h["uzunluk"]))
    w_ort = D.yap("sabit", sabit_)["w_ort"]
    yaz(f"  Y kolunun sabit payı: geçiş başına {(1 - M.A['GAMMA']) * plan['C'] * w_ort:.5f} (F'nin B'deki ortalama w'si {tr(w_ort)})")
    for r in range(1, plan["AKIS"] + 1):
        kaynak.denetle()
        yaz(f"\n▶ Akış {r}/{plan['AKIS']} · geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM {vram(M.jax)}")
        for x in panel_isleri("F", r, 0, plan):
            olc_(x, K["par"], yapi["kaynak"]["agirlik"])
        eksik = [k for k in plan["KOLLAR"] if any(ag_oku(M, klasor, D, k, r, g) is None for g in plan["NOKTALAR"])]
        havuz = {}
        for tur in eski_turler(plan):
            if D.oku(f"eski_{tur}_{r}") is None or any((KOL_TANIM[k]["eski"] or "").replace("_yanlis", "") == tur for k in eksik):
                E, oz = eski_topla(M, K, r, plan, tur, oyna)
                v = D.oku(f"eski_{tur}_{r}")
                if v is not None and not eski_ayni_mi(v, oz):
                    raise BozukKayit(f"{r}. akışın eski kararları ({tur}) donmuş kaynaktan aynı biçimde yeniden üretilemedi. Eğitim sürdürülmedi.")
                havuz[tur] = E, D.yap(f"eski_{tur}_{r}", lambda: oz)
                yaz(f"  Eski kararlar ({tur}): {oz['tabaka']} · su ≤ 3 olan {oz['su_en_cok_3']}/{oz['kayit']}")
        for k in plan["KOLLAR"]:
            if k in eksik:
                tur, eski = KOL_TANIM[k]["eski"], None
                if tur:
                    E, oz = havuz[tur.replace("_yanlis", "")]
                    lq = logsoftmax(E["logit"])
                    eski = E, lq[yanlis_es(len(lq), r)] if tur.endswith("_yanlis") else lq, oz
                y = kol_egit(M, K, klasor, r, k, w_ort, eski, sonda, dict(deney=klasor.yol.name, deneme=D.v["deneme"]), D, kanca)
                v = D.oku(f"egitim_{k}_{r}")
                if v is not None and v["agirlik"] != y["agirlik"]:
                    raise BozukKayit(f"egitim_{k}_{r}: yeniden kurulan ağırlık kayıtla aynı değil.")
                D.yap(f"egitim_{k}_{r}", lambda: y)
                kanca(f"egitildi/{k}/{r}")
            son = {}
            for g in plan["NOKTALAR"]:
                par, kim = ag_oku(M, klasor, D, k, r, g)
                par = {a: jnp.asarray(v) for a, v in par.items()}
                son[g] = {o: birlestir(*(olc_(x, par, kim)["panel"] for x in panel_isleri(k, r, g, plan) if x["ortam"] == o)) for o in ORTAMLAR}
            f = {o: birlestir(*(D.oku(x["ad"])["panel"] for x in panel_isleri("F", r, 0, plan) if x["ortam"] == o)) for o in ORTAMLAR}
            fk = lambda g, o, a: np.mean(son[g][o][a]) - np.mean(f[o][a])
            yaz(f"  {k} · B yaşam−F: " + ", ".join(f"{g}: {fk(g, 'B', 'uzunluk'):+.0f}" for g in son) + f" · A yaşam−F: {fk(g, 'A', 'uzunluk'):+.0f} · A ödül−F: {fk(g, 'A', 'odul'):+.2f}")
        del havuz
    kaynak.denetle()
    D.v.update(vram=vram(M.jax), ana_bellek=ana_bellek(), kosu_sn=round(D.v.get("kosu_sn", 0) + time.monotonic() - bas, 1))
    D.kaydet()
    yaz("\n▶ Karar ve rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v["deneme"], kanca)


def kayitlari_topla(klasor, yapi, deneme):
    """Rapor yalnız diskteki doğrulanmış kayıtlardan üretilir. Eksik, fazla, yinelenen veya başka ağırlığa ait kayıt hükmü durdurur."""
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
    A, plan, kay = yapi["ayar"], yapi["plan"], yapi["kaynak"]
    for r in range(1, plan["AKIS"] + 1):
        for k in ("F", *plan["KOLLAR"]):
            for g in ([0] if k == "F" else plan["NOKTALAR"]):
                kim = kay["agirlik"] if k == "F" else y[f"egitim_{k}_{r}"]["agirlik"][str(g)]
                for x in panel_isleri(k, r, g, plan):
                    q = y[x["ad"]]
                    panel_denetle(q["panel"], A["OLC_N"], x["ad"], x["ortam"], x["parti"])
                    if q["agirlik"] != kim or hashlib.sha256("".join(q["panel"]["dunya"]).encode()).hexdigest() != y["dunyalar"]["ozet"][f"panel/{r}/{x['ortam']}/{x['parti']}"]["sha256"]:
                        raise BozukKayit(f"{x['ad']} beklenen dünyalara veya ağırlığa ait değil. Hüküm verilmedi.")
        E = {k: y[f"egitim_{k}_{r}"] for k in plan["KOLLAR"]}
        for k, e in E.items():
            ad = plan["GUNCELLEME"] * A["MINI"] * A["GECIS"]
            if (e["akis"], e["kol"], e["guncelleme"], e["adam"], e["say"]["gecis"], len(e["seri"])) != (r, k, plan["GUNCELLEME"], kay["adam"] + ad, A["N"] * A["T"] * plan["GUNCELLEME"], plan["GUNCELLEME"]):
                raise BozukKayit(f"egitim_{k}_{r} sayaçları plandakiyle aynı değil. Hüküm verilmedi.")
        if len({json.dumps(e["baslangic"], sort_keys=True) for e in E.values()}) != 1 or len({e["yuva_ozeti"] for e in E.values()}) != 1:
            raise BozukKayit(f"{r}. akışın kolları aynı ağırlık, Adam, yuva ve anahtarla başlamamış. Hüküm verilmedi.")


def veri_dosyalari(yapi, deneme):
    ek, p = "" if deneme == 1 else f".deneme{deneme}", yapi["plan"]
    return ["yapilandirma.json"] + [f"{a}{ek}.json" for a in ("on_kontrol", *isler_sirasi(p))] + [f"ag_{k}_{r}_{g}{ek}.npz" for r in range(1, p["AKIS"] + 1) for k in p["KOLLAR"] for g in p["NOKTALAR"]]


def raporu_bitir(klasor, kaynak, yapi, deneme, kanca=lambda ad: None):
    C, dos = rapor_uret(klasor, yapi, deneme)
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    klasor.yaz(KOD_DOSYASI, kendi_kodu().encode())
    if (klasor.yol / "DURDU.json").is_file():               # eski durma kaydı kalır, ama çözüldüğü yazılır
        klasor.json_yaz("DURDU.json", dict(klasor.json_oku("DURDU.json"), sonradan_tamamlandi=True))
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, deneme=deneme, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(yapi, deneme), *RAPOR_DOSYALARI, KOD_DOSYASI]}, kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz)))
    goster(C, klasor)
    return C


def kendi_kodu():
    """Yürüyen kodun kendisi: koşu klasörüne kopyası konur."""
    try:
        s = Path(__file__).read_text("utf-8")
        if KOD_OZETI in s:
            return s
    except (NameError, OSError):
        pass
    try:
        s = get_ipython().user_ns["In"][-1]
        if KOD_OZETI in s and "def kayit_teshisi(" in s:
            return s
    except Exception:
        pass
    raise DersHatasi("Yürüyen kodun metni okunamadı.")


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


# ═════════════ 16 · Rapor: yalnız doğrulanmış kayıtlardan ═════════════
KISA_OLCU = {"B": ("toparlanma", "uzunluk", "odul", "getiri", "icme", "icme128", "top8", "top16", "top32", "yeni_kriz", "dusuk_su_payi", "susuz_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "w_ort", "olum_susuz", "erken_olum", "hasar_ihtiyac", "hasar_yaratik", "yeme", "uyku", "basarim"),
             "A": ("odul", "uzunluk", "getiri", "icme", "icme128", "fiziki128", "dusuk_su_payi", "susuz_payi", "dusuk_besin_payi", "dusuk_enerji_payi", "w_ort", "olum_susuz", "hasar_ihtiyac", "hasar_yaratik", "yeme", "uyku", "basarim")}


def egitim_ozeti(E):
    n = len(E[0]["seri"])
    y = {k: [float(np.mean([q[k] for q in e["seri"] if q[k] is not None])) if any(q[k] is not None for q in e["seri"]) else None for e in E] for k in (*SERI, "kosinus", "guncelleme_normu", "av_std")}
    y.update(uzaklik=[dict(guncelleme=u["guncelleme"], **{a: float(np.mean([e["uzaklik"][i][a]["kl"] for e in E])) for a in u if a != "guncelleme"}) for i, u in enumerate(E[0]["uzaklik"])], parametre_farki=[e["parametre_farki"] for e in E], say={k: int(sum(e["say"][k] for e in E)) for k in E[0]["say"]}, kes={k: float(sum(e["kes"][k] for e in E)) for k in E[0]["kes"]},
             adam_adimi=sum(e["adam_adimi"] for e in E), sunum=sum(e["sunum"] for e in E), pay=E[0]["pay"], su=E[0]["su"], guncelleme=n, guncelleme_sn=[e["guncelleme_sn"] for e in E], sure_sn=[e["toplam_sn"] for e in E])
    return y


def sonuc_kur(y, ortam, yapi, deneme, prova):
    plan = yapi["plan"]
    ak, kollar, nok = range(1, plan["AKIS"] + 1), plan["KOLLAR"], plan["NOKTALAR"]
    son, P = nok[-1], {}
    for o in ORTAMLAR:
        for k in ("F", *kollar):
            for g in ([0] if k == "F" else nok):
                P[o, k, g] = [birlestir(*(y[f"olcum_{k}_{g}_{r}_{o}_{q}"]["panel"] for q in range(plan["PARTI"]))) for r in ak]
        if any(P[o, k, g][i]["dunya"] != P[o, "F", 0][i]["dunya"] for (o2, k, g) in P if o2 == o for i in range(plan["AKIS"])):
            raise BozukKayit("Kollar aynı dünyalarda ölçülmemiş. Hüküm verilmedi.")
    O = {a: [olculer(h, a[0]) for h in v] for a, v in P.items()}
    al = lambda o, k: O[o, k, 0 if k == "F" else son]
    cift = [c for c in CIFTLER if set(c) <= {"F", *kollar}] + [(k, "F") for k in kollar if k not in TEMEL_KOLLAR] + [(k, "P") for k in kollar if k not in TEMEL_KOLLAR]
    T = {o: {f"{a}−{b}": fark_tablosu({m: np.stack([p[m] - q[m] for p, q in zip(al(o, a), al(o, b))]) for m in al(o, "F")[0]}, plan["BOOT"]) for a, b in cift} for o in ORTAMLAR}
    egri = {o: {k: {str(g): {m: dict(akis=[float((x[m] - f[m]).mean()) for x, f in zip(O[o, k, g], O[o, "F", 0])]) for m in ("uzunluk", "odul", "getiri", "icme", *(("toparlanma",) if o == "B" else ("icme128",)))} for g in nok} for k in kollar} for o in ORTAMLAR}
    ham = {o: {k: {m: dict(akis=[float(x[m].mean()) for x in al(o, k)], toplam=float(sum(x[m].sum() for x in al(o, k))), n=int(sum(len(x[m]) for x in al(o, k)))) for m in al(o, k)[0]} for k in ("F", *kollar)} for o in ORTAMLAR}
    bec = {o: {k: {b: (int(ham[o][k][f"beceri/{b}"]["toplam"]), ham[o][k][f"beceri/{b}"]["n"]) for b in BASARIMLAR} for k in ham[o]} for o in ORTAMLAR}
    dusen = {o: {k: dusen_beceriler(bec[o][k], bec[o]["F"]) for k in kollar} for o in ORTAMLAR}
    fir = {o: {k: {b: pay(sum(np.sum(h[f"kullan_{b}"]) for h in P[o, k, 0 if k == "F" else son]), sum(np.sum(h[f"firsat_{b}"]) for h in P[o, k, 0 if k == "F" else son])) for b in ("az", "cok")} for k in ham[o]} for o in ORTAMLAR}
    egt = {k: egitim_ozeti([y[f"egitim_{k}_{r}"] for r in ak]) for k in kollar}
    KO = kopya_ozeti({o: {k: [y[f"kopya_{k}_{r}_{o}"]["panel"] for r in range(1, plan["KOPYA_AKIS"] + 1)] for k in ("F", "P", "K")} for o in ORTAMLAR}) if plan["KOPYA_AKIS"] else None
    DA = dal_ozeti([y[f"dal_{r}"] for r in range(1, plan["DAL_AKIS"] + 1)]) if plan["DAL_AKIS"] else None
    C = dict(sema=SONUC_SEMA, ders=DERS, kip=plan["KIP"], ogrenci=OGRENCI, kod=[KOD_SURUMU, KOD_OZETI], deneme=deneme, ortam=ortam, on_kontrol=prova, kaynak=yapi["kaynak"], plan=plan, kollar=yapi["kollar"], kayit4h=y["kayit4h"], kopya=KO, tani=None if KO is None else tani_hukmu(KO), dal=DA, w_ort=y["sabit"]["w_ort"],
             ham=ham, fark=T, egri=egri, beceri=bec, dusen_beceri=dusen, firsat=fir, egitim=egt, eski={a: y[a] for a in y if a.startswith("eski_")}, dunyalar={k: v for k, v in y["dunyalar"].items() if k != "ozet"},
             sayac=dict(yeni_gecis=sum(e["say"]["gecis"] for e in egt.values()), yeniden_sunum=sum(e["sunum"] for e in egt.values()), adam_adimi=sum(e["adam_adimi"] for e in egt.values()), degerlendirme=int(sum(np.sum(h["uzunluk"]) for v in P.values() for h in v))))
    C["karar"] = pilot_yonu(T, son) if plan["KIP"] == "pilot" else karar_ver(T, {o: dusen[o][ADAY] for o in ORTAMLAR})
    return C, P


def oc(k):
    return 100. if k in YUZDE else 1.


def deg(k, v):
    return "yok" if v is None else tr(oc(k) * v, 1 if k in YUZDE or k in ("uzunluk", "uyku", "ilk_icme_sinirli", "icme", "yasam") else 2)


def far(k, q):
    return "yok" if q is None else f"{deg(k, q[0])} … {deg(k, q[1])}"


def po(q):
    return "yok" if q["oran"] is None else f"{q['pay']}/{q['payda']} (%{tr(100 * q['oran'], 1)})"


def rapor_yaz(C):
    s, k, plan, F = [], C["karar"], C["plan"], C["fark"]
    birim = lambda a: OLCU_ADI[a] + (" (%)" if a in YUZDE else "")
    kol_ = ["F", *plan["KOLLAR"]]

    def tablo(bas, satir):
        s.extend(["| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas)] + ["| " + " | ".join(map(str, x)) + " |" for x in satir] + [""])
    s += ["# Dibekgoz 006B · Ders 4I · Öğrenirken yaşam neden kısalıyor?", "", f"Kip: {C['kip']} · kod {C['kod'][0]} ({C['kod'][1]}) · {plan['AKIS']} akış, akış ve ortam başına {C['ham']['A']['F']['odul']['n'] // plan['AKIS']} eşli dünya", "", "## 1 · Karar", "", f"**{k['hukum']}**", ""] + [f"- {x}" for x in k["yorum"]] + [f"- {k['ilerleme']}", ""]
    if C["tani"]:
        s += [f"Tanı (4H kopyaları, yeni dünyalar): **{C['tani']}**", ""]
    if "iddialar" in k:
        yz_ = tr(100 * DUZEY, 2)
        tablo(["İddia", "Kıyas", "Marj", "Ortalama", f"Bootstrap %{yz_}", f"t %{yz_}", "Tek akış çıkarınca en düşük", "Sağlandı"], [[IDDIA_ADI[ad], f"{q['ortam']}: {q['X']}−{q['Y']} {birim(q['olcu'])}", "> " + deg(q["olcu"], q["marj"]) + (f", ort. ≥ +{deg(q['olcu'], q['nokta'])}" if q["nokta"] is not None else ""), deg(q["olcu"], q["sonuc"]["ortalama"]), far(q["olcu"], q["sonuc"]["ark"]), far(q["olcu"], q["sonuc"]["tk"]), deg(q["olcu"], min(q["sonuc"]["birini_cikaran"])), "evet" if q["saglandi"] else "hayır: " + ", ".join(q["eksik"])] for ad, L in k["iddialar"].items() for q in L])
    s += ["F: donmuş öğrenci. " + " ".join(f"{a}: {C['kollar'][a]['ad']}." for a in plan["KOLLAR"]) + " A: normal oyun. B: her bölüm su 3 ile başlar. Değerlendirmede ek sinyal yoktur.", "", "## 2 · Son nokta", ""]
    for o in ("B", "A"):
        tablo([f"{o} · ölçü", *kol_], [[birim(a), *(deg(a, float(np.mean(C["ham"][o][q][a]["akis"]))) for q in kol_)] for a in KISA_OLCU[o]])
        on = (("toparlanma",) if o == "B" else ()) + ("uzunluk", "odul", "getiri", "icme", "susuz_payi", "dusuk_enerji_payi", "dusuk_besin_payi")
        tablo([f"{o} · fark (parantez: bootstrap %95)", *(birim(a) for a in on)], [[c, *(f"{deg(a, q[a]['ortalama'])} ({far(a, q[a]['ar95'])})" for a in on)] for c, q in F[o].items()])
        tablo([f"{o} · yaşam farkı, akış akış", *(f"akış {i + 1}" for i in range(plan["AKIS"])), "t %95"], [[c, *(deg("uzunluk", v) for v in q["uzunluk"]["akis"]), far("uzunluk", q["uzunluk"]["t95"])] for c, q in F[o].items()])
    if plan["AKIS"] < 3:
        s += ["İki akışla akışlar arası belirsizlik hesaplanamaz; bootstrap aralıkları burada sahte kesinlik verir.", ""]
    s += ["F'de en az %80 olup en az 5 puan düşen beceriler: " + " · ".join(f"{o}/{a}: {', '.join(v) or 'yok'}" for o in ORTAMLAR for a, v in C["dusen_beceri"][o].items()) + ".", "", "Suya bakarken içme eyleminin seçilme payı (su ≤ 5 ve su > 5):", ""]
    tablo(["Ortam/kol", "Su ≤ 5", "Su > 5"], [[f"{o}/{q}", po(v["az"]), po(v["cok"])] for o in ("B", "A") for q, v in C["firsat"][o].items()])
    if len(plan["NOKTALAR"]) > 1:
        s += ["## 3 · Kayıp ne zaman başlıyor? (F'den fark, akış ortalaması)", ""]
        for o, a in (("B", "uzunluk"), ("B", "toparlanma"), ("B", "getiri"), ("A", "uzunluk"), ("A", "odul")):
            tablo([f"{o} · {birim(a)}", *plan["NOKTALAR"]], [[q, *(deg(a, float(np.mean(v[str(g)][a]["akis"]))) for g in plan["NOKTALAR"])] for q, v in C["egri"][o].items()])
    t = C["kayit4h"]
    s += ["## 4 · Gerçek 4H kayıtları (yalnız tanı)", "", f"{t['dosya']} dosya, {t['bolum']} bölüm doğrulandı. 4H hükmü değişmedi: {t['hukum']}.", ""]
    ad4 = list(t["tablo"])
    tablo(["B ortamı", *ad4], [[b, *(tr(t["tablo"][q][a], 2) if a == "yasam" else t["tablo"][q][a] for q in ad4)] for a, b in (("yasam", "ortalama yaşam"), ("icti", "ilk 128'de içti"), ("toparlandi", "ilk 128'de toparlandı"), ("icti_yetismedi", "içti, 128'e yetişmedi"), ("gec", "bunların geç toparlananları"), ("hic", "bunların hiç toparlanamayanları"), ("hic_iki_artis", "hiç toparlanamayanlardan ≥ 2 su artışı"), ("hic_erken_icen", "hiç toparlanamayanlardan ilk içişi ≤ 96"))])
    tablo(["B · yaşam farkı nereden geliyor? (F'ye göre)", "İkisi de 128'de toparlandı", "Yalnız F", "Yalnız kol", "Hiçbiri"], [[q, *(f"{v[g]['n']} dünya, fark {deg('yasam', v[g]['yasam'])}, katkı {deg('yasam', v[g]['yasam_katki'])}, ödül {tr(v[g]['odul'])}" for g in ("ikisi", "yalniz_F", "yalniz_kol", "hicbiri"))] for q, v in t["ayrisma"].items()])
    tablo(["B · ilk içiş", "Kol", "n", "Toparlanan", "16 adımda", "Sonraki yaşam", "Sonraki içme / 100 adım", "Su = 0 payı", "Su = 0 ölümü", "İhtiyaç / yaratık hasarı, 100 adımda", "Ödül"],
          [[g, q, v["n"], po(v["toparlanan"]) if "toparlanan" in v else "yok", po(v["top16"]) if "top16" in v else "yok", deg("yasam", v.get("sonra_yasam")), tr(v["sonra_icme_100"], 2) if v.get("sonra_icme_100") is not None else "yok", po(v["su_sifir"]), po(v["susuz_olum"]), f"{tr(v['ihtiyac_hasari_100'])} / {tr(v['yaratik_hasari_100'])}" if v["n"] else "yok", tr(v["odul"]) if v["n"] else "yok"] for g in DILIM_ADI for q in ("F", "P", "K") if q in t["dilim"] for v in [t["dilim"][q][g]]])
    s += ["Gruplar eğitimden sonra oluşur ve aynı harita aynı yol demek değildir; bu tablolar betimleyicidir. Geç içenlerin gözlem süresi daha kısadır.", "", "A'da oyunun ilk içme kaydı ile fiziki su artışı: " + " · ".join(f"{a[2:]} {v['farkli']} bölümde farklı ({v['oyun_128']} ve {v['fiziki_128']})" for a, v in t["uyusmayan"].items() if a.startswith("A/")) + ".", ""]
    if C["kopya"]:
        s += ["## 5 · 4H kopyaları, 4H'de kullanılmamış dünyalarda (yeni eğitim yok)", ""]
        for o in ("B", "A"):
            K_ = C["kopya"][o]
            tablo([f"{o} · ölçü", "F", "P", "K", "P−F (yalnız dünya %95)", "K−F (yalnız dünya %95)"], [[birim(a), *(deg(a, K_["ortalama"][q][a]) for q in "FPK"), *(f"{deg(a, K_['fark'][q][a]['ortalama'])} ({far(a, K_['fark'][q][a]['dunya95'])})" for q in "PK")] for a in ("uzunluk", "odul", "getiri", "icme", "icme128", "susuz_payi", "w_ort") if a in K_["ortalama"]["F"]])
    if C["dal"]:
        s += ["## 6 · İlk içişten sonra dallanma", "", "Aynı durumdan, aynı çevre ve eylem anahtarlarıyla. Aralıklar yalnız dünya belirsizliğidir.", ""]
        tablo(["Durumun kaynağı", "Sürdüren", "İçen dünya", "Yaşam", "İndirimli getiri", "İçme / 100 adım", "64 adımda yeni kriz", "F'den yaşam farkı", "F'den getiri farkı"], [[a, q, sum(v["icen"]), deg("yasam", w["yasam"]), tr(w["getiri"]), tr(w["icme_100"]), po(w["kriz_64"]), *((f"{deg(m, w['fark_F'][m]['ortalama'])} ({far(m, w['fark_F'][m]['dunya95'])})" for m in ("yasam", "getiri")) if q != "F" else ("", ""))] for a, v in C["dal"].items() for q, w in v["kollar"].items()])
        tablo([f"Fizik kontrolü: ilk {plan['ZORLA']} adımda zorla içme", "Sürdüren", "Yaşam değişimi", "İndirimli getiri değişimi", "Toplam ödül değişimi"], [[a, q, *("yok" if w[m] is None else f"{deg(m, w[m]['ortalama'])} ({far(m, w[m]['dunya95'])})" for m in ("yasam", "getiri", "odul"))] for a, v in C["dal"].items() for q, w in v["zorla"].items()])
        s += [f"Kaynak {a}: hiçbir dünyada ilk içiş olmadı; dallanma yapılamadı." for a, v in C["dal"].items() if not v["kollar"]] + ["Zorlanan adımlar hiçbir eğitim verisine veya başarı puanına girmedi.", ""]
    E = C["egitim"]
    s += ["## 7 · Eğitim", ""]
    L = lambda v: " / ".join("yok" if x is None else bil(x) for x in v)
    tablo(["Kol", "Yeni geçiş", "Adam adımı", "Eski sunum", "Ek sinyal / ham ödül toplamı", "Geçiş başına w", "Parametre farkı", "Kırpılan adım", "Entropi", "Bölüm ödülü", "Bölüm uzunluğu"], [[q, v["say"]["gecis"], v["adam_adimi"], v["sunum"], f"{tr(v['kes']['ek'], 0)} / {tr(v['kes']['odul'], 0)}", tr(v["kes"]["iyilik"] / v["say"]["gecis"]), L(v["parametre_farki"]), f"%{tr(100 * float(np.mean(v['kirpildi'])), 0)}", L(v["entropi"]), tr(v["kes"]["bolum_odul"] / v["say"]["bolum"]) if v["say"]["bolum"] else "yok", tr(v["say"]["bolum_uzunluk"] / v["say"]["bolum"], 0) if v["say"]["bolum"] else "yok"] for q, v in E.items()])
    tablo(["F'nin kararından KL (eğitimde kullanılmayan A / B gözlemleri)", *(u["guncelleme"] for u in E[plan["KOLLAR"][0]]["uzaklik"])], [[q, *(f"{bil(u['gorulmemis_A'])} / {bil(u['gorulmemis_B'])}" for u in v["uzaklik"])] for q, v in E.items()])
    if C["eski"]:
        tablo(["Eski kararlar", "Tabakalar", "Su ≤ 3", "Seçilen / havuz ortalama avantajı"], [[a, " · ".join(f"{x}: {n}" for x, n in v["tabaka"].items()), f"{v['su_en_cok_3']}/{v['kayit']}", f"{tr(v['avantaj']['secilen'], 3)} / {tr(v['avantaj']['havuz'], 3)}"] for a, v in C["eski"].items()])
        tablo(["K türü kollar", "Eski norm", "PPO normu", "Kosinüs", "96 eski kararda KL, son"], [[q, L(v["gr_eski"]), L(v["gr_ppo"]), L(v["kosinus"]), bil(v["uzaklik"][-1]["eski96"]) if "eski96" in v["uzaklik"][-1] else "yok"] for q, v in E.items() if v["sunum"]])
    y, o = C["sayac"], C["on_kontrol"]
    s += ["## 8 · Denetimler ve sınırlar", "", f"- Yeni öğrenme geçişi {y['yeni_gecis']}, Adam adımı {y['adam_adimi']}, eski karar sunumu {y['yeniden_sunum']}, öğrenmesiz değerlendirme {y['degerlendirme']} geçiş.",
          f"- Dünyalar: {C['dunyalar']['yeni_dunya']} yeni başlangıç haritası; {C['dunyalar']['eski_dunya']} eski haritayla ve birbiriyle çakışma yok.",
          "- 3. ders resmî dünyaları: " + " · ".join(f"{q} {v['odul_yasam_ayni']}/{v['dunya']} aynı" for q, v in o["resmi"].items()) + ". 4H'nin kayıtlı partisi: " + " · ".join(f"{q} {v['ayni']}/{v['dunya']} birebir" for q, v in o["tekrar_4h"].items()) + ".",
          f"- Ek sayaçlar oyunu değiştirmedi: özgün ölçümle {o['olcum_esligi']['ayni']}/{o['olcum_esligi']['dunya']} dünya aynı.",
          "- İçme fiziği: " + " · ".join(f"su {f['su']}, {'sonraki' if f['basarim_onceden'] else 'ilk'} içme: ödül {tr(f['odul'])}, su +{f['su_artisi']}" for f in o["icme_fizigi"]) + ".",
          "- Akışlar aynı öğrenciden türedi; bölüm sayısı bağımsız eğitim sayısı değildir. B yapay bir başlangıçtır.", "- 4H'nin eski dünyaları yalnız tanı içindir; 4I'nin kolları kendi yeni dünyalarında birbirine eşlidir.", "- Yeni ağ, bellek büyümesi veya ana öğrenciye aktarım yoktur. Ana öğrenci değişmedi.", "",
          "Ortam: " + ", ".join(f"{q} {v}" for q, v in sorted(C["ortam"].items())) + ".", ""]
    return "\n".join(s)


def csv_(satir):
    f = io.StringIO()
    csv.writer(f, delimiter=";", lineterminator="\n").writerows(satir)
    return f.getvalue().encode("utf-8")


def rapor_uret(klasor, yapi, deneme):
    y, ortam = kayitlari_topla(klasor, yapi, deneme)
    C, P = sonuc_kur(y, ortam, yapi, deneme, klasor.json_oku("on_kontrol.json" if deneme == 1 else f"on_kontrol.deneme{deneme}.json"))
    C = duzgun(C)
    n = yapi["plan"]["AKIS"]
    akis = [["ortam", "kol", "olcu", *(f"akis{i + 1}" for i in range(n)), "toplam", "n"]] + [[o, k, a, *q["akis"], q["toplam"], q["n"]] for o in ORTAMLAR for k in C["ham"][o] for a, q in C["ham"][o][k].items()]
    alan = ("dunya", "odul", "getiri", "uzunluk", "olum", "sure", "bitmedi", "icme_oyun", "ilk_icme", "top_ilk", "icme", "icme_128", "acil_su", "dusuk_su", "susuz", "dusuk_besin", "dusuk_enerji", "hasar_ihtiyac", "hasar_yaratik", "iyilik", "firsat_az", "kullan_az", "firsat_cok", "kullan_cok", "basarim_bit")
    dunya = [["ortam", "kol", "guncelleme", "akis", *alan]] + [[o, k, g, r + 1, *z] for (o, k, g), v in P.items() for r, h in enumerate(v) for z in zip(*(h[a] for a in alan))]
    iz = [list(IZ_BASLIK)] + [q for a, v in y.items() if a.startswith("dal_") for q in v["iz"]]
    js = lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode()
    return C, {f"{DERS}.json": js(C), f"{DERS}.md": rapor_yaz(C).encode(), "ortam.json": js(ortam), "akis_tablosu.csv": csv_(akis), "dunya_kayitlari.csv": csv_(dunya), "kritik_izler.csv": csv_(iz)}


def goster(C, klasor):
    m = (klasor.yol / f"{DERS}.md").read_text("utf-8")
    yaz("\n" + m.split("\n## 4 · ")[0] + f"\n… Raporun tamamı: {klasor.yol}/{DERS}.md")
    yaz(f"\n✔ TAMAMLANDI · kip {C['kip']} · {C['karar']['hukum']} · ana öğrenci, ders arşivleri ve 4H değişmedi (SHA-256 baştaki ile aynı) · sonraki ders başlatılmadı")


# ═════════════ 17 · Giriş ═════════════
def kayit_sor(sor=input):
    """E: yalnız yeni Ders4I klasörüne yazılır. H veya boş: Drive'a hiçbir şey yazılmaz."""
    for _ in range(3):
        c = sor("Drive’a kaydedilsin mi? (E/H) [boş = H]: ").strip().casefold()
        if c in ("e", "evet"):
            return True
        if c in ("", "h", "hayır", "hayir"):
            return False
        yaz("Yalnız E veya H yaz.")
    raise DersHatasi("Kayıt sorusu yanıtlanmadı. Hiçbir şey başlatılmadı.")


def yerel_teslim(yol, hedef):
    """H seçiminde sonuç klasörü ZIP olarak indirilir. Devam kayıtları (büyük) ZIP'e girmez, oturum sürdükçe yerelde kalır."""
    p = Path(hedef) / f"Dibekgoz_{DERS}_{yol.name}.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(yol.iterdir()):
            if f.is_file() and not f.name.startswith(("devam_", ".", "oturum")):
                z.write(f, f"{yol.name}/{f.name}")
    yaz(f"ZIP hazır: {p}")
    try:
        from google.colab import files
        files.download(str(p))
    except Exception as h:
        yaz(f"Tarayıcı indirmesi başlatılamadı ({type(h).__name__}). Dosyayı sol taraftaki Dosyalar bölümünden indir.")
    return p


def basla(sor=input, yerel="/content"):
    plan = plan_kur()
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4I · öğrenirken yaşam neden kısalıyor? · kip {plan['KIP']}")
    drive = kayit_sor(sor)
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. Önceki derslerin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    yaz_kok = kok if drive else Path(yerel) / "Dibekgoz_yerel"
    if not drive:
        yaz_kok.mkdir(parents=True, exist_ok=True)
        yaz("Drive yalnız kaynak okumak için bağlandı; sonuçlar bu oturumun diskinde kalır ve ZIP olarak indirilir. Oturum silinirse yarım koşu da silinir.")
    deney, _ = kimlik_kur(AYAR, plan, KAYNAK, DERS4H)
    if not (yaz_kok / DERS / deney / "TAMAM.json").is_file():
        kurulum()
    try:
        C = deney_yurut(kok, AYAR, plan, KAYNAK, DERS4H, yaz_kok=yaz_kok, zorla=ZORLA_DEVAM)
        if C is not None and not drive:
            yerel_teslim(yaz_kok / DERS / deney, yerel)
    except KeyboardInterrupt:
        yaz("Durduruldu. Tamamlanan işler ve her sekiz güncelleme kayıtlı; aynı hücreyi ve aynı E/H yanıtını kullanınca kaldığı yerden sürer.")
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
        basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None
