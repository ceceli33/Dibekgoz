# AkbasCore · Dibekgoz 006B · Ders 4J_REV2_1 · Neye ihtiyacı olduğunu öğrenci bulabilir mi?
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.
# T4 GPU gerekir. Ön kontrol geçerse seçilen kip aynı çalıştırmada başlar. Ana öğrenci salt okunur; eğitim yalnız kopyalarda.

# Tek hücre. İki görünür kareden hareket denetimi. Bağımsız kayıt alanı.
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.

import dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import csv, gc, math, shutil, zipfile, subprocess, sys, tempfile, time, uuid, weakref
from pathlib import Path
from types import SimpleNamespace
import numpy as np

KOD_SURUMU = "006B-Ders4J_REV2_1-1.1"
KOD_OZETI = "19f6ec0b0e8c0466"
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
    KANAL_G=64, KANAL_HIZ=4., OLC_P=512,      # REV2: bir kanalın gizli genişliği ve öğrenme hızı çarpanı; ölçüm partisi (dünya)
)
EK_AYAR = ("KANAL_G", "KANAL_HIZ", "OLC_P")      # 3. dersin kaydında olmayan, yalnız REV2'ye ait ayarlar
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
# Aşağıdaki adları yalnız önceki derslerden bayt bayt alınan özgün çekirdek (blok_iz, olc) ister. Bu çekirdek REV2'de yalnız kimlik denetiminde çalışır.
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

    # ── Ders 4J_REV2_1: hatırlanan yerler, açılıp kapanabilen kanallar ve ihtiyaç paylı güncelleme ──
    from craftax.craftax_classic.constants import DIRECTIONS, SOLID_BLOCKS
    KN, EN, KS, GN = KENAR, 64 + 2 * KENAR, len(KANALLAR), A["KANAL_G"]
    TURLER = jnp.asarray(np.array([k[1] for k in KANALLAR], np.uint8))
    GECILMEZ = jnp.zeros(17, bool).at[jnp.asarray(SOLID_BLOCKS)].set(True).at[BlockType.OUT_OF_BOUNDS.value].set(True)

    def dogur_v(k, n, su):
        """Gerçek reset. su [n]: 9 ise reset aynen; küçükse yalnız su stoku değişir ve ilk gözlem değişen durumdan yeniden üretilir."""
        o, s = dogur(k, n)
        s2 = s.replace(player_drink=jnp.where(su < 9, su.astype(s.player_drink.dtype), s.player_drink))
        return jnp.where((su < 9)[:, None], jax.vmap(env.get_obs)(s2).astype(o.dtype), o), s2

    def iyilik(o):
        """w = en düşük ihtiyaç / 9. Yalnız öğrencinin kendi gözleminden okunur."""
        return jnp.round(o[..., IHTIYAC].astype(jnp.float32) * 10.).min(-1) / 9.

    def harita_bos(n):
        """Boş zihin haritası. Doğum noktası her zaman (32, 32) sayılır; oyunun gerçek konumu okunmaz. k: 64 × 64 tuval, dört yanında 4 hücre boşluk."""
        return dict(k=jnp.zeros((n, EN, EN), jnp.uint8), xy=jnp.full((n, 2), 32, jnp.int32))

    def goz(o):
        h = o[:, :1323].reshape(-1, 63, 21)
        return h[..., :17].argmax(-1).astype(jnp.int32), (h[..., 17:20] > .5).any(-1)          # blok türü; hücrede yaratık (zombi, inek, iskelet)

    def adim_at(xy, a, o, o2=None):
        """Öğrencinin kendi adım sayması: önceki kare + seçilen eylem → yeni göreli konum. Uykuda, engelde ve yaratık önünde yer değişmez."""
        n = a.shape[0]
        y = jnp.asarray(DIRECTIONS)[jnp.where((a >= 1) & (a <= 4), a, 0)]
        blok, dolu = goz(o)
        c = (3 + y[:, 0]) * 9 + 4 + y[:, 1]
        q = jnp.arange(n)
        olur = (a >= 1) & (a <= 4) & (o[:, 1344] < .5) & ~GECILMEZ[blok[q, c]] & ~dolu[q, c]
        # Lav, Craftax move_player içinde geçiş kontrolünün son istisnasıdır.
        etkin = (a >= 1) & (a <= 4) & (o[:, 1344] < .5)
        olur = olur | (etkin & (blok[q, c] == 14))
        if o2 is not None:
            # Sadece gözlenen 7x9 bloklar. Hareket ve duruş hipotezlerini
            # örtüşen hücrelerde karşılaştır. Canlılar ve oklar kanıt sayılmaz.
            son, _ = goz(o2)
            j = jnp.arange(63, dtype=jnp.int32)[None, :]
            x1 = j // 9 + y[:, :1]
            y1 = j % 9 + y[:, 1:]
            ortak = (x1 >= 0) & (x1 < 7) & (y1 >= 0) & (y1 < 9)
            eski = blok[q[:, None], jnp.clip(9*x1 + y1, 0, 62)]
            def uyusur(v):
                # Bitki olgunlaşabilir, ok masa/fırını yola çevirebilir.
                return (v == son) | ((v == 15) & (son == 16)) | (((v == 11) | (v == 12)) & (son == 7))
            kaydi = (uyusur(eski) | ~ortak).all(1)
            durdu = uyusur(blok).all(1)
            # Yalnız tek bir tutarlı hipotez olduğunda düzelt.
            # Belirsizlikte klasik adım kuralı ve bağımsız konum denetimi kalır.
            olur = etkin & jnp.where(kaydi != durdu, kaydi, olur)
        return xy + y * olur[:, None].astype(jnp.int32)

    def harita_yaz(h, o):
        """Görülen 7 × 9 kareyi tuvale yazar. Dünya dışı hücre yazılmaz."""
        n = o.shape[0]
        blok, _ = goz(o)
        blok = blok.reshape(n, 7, 9)
        x, y = h["xy"][:, 0] + KN - 3, h["xy"][:, 1] + KN - 4
        q, i, j = jnp.arange(n)[:, None, None], x[:, None, None] + jnp.arange(7)[None, :, None], y[:, None, None] + jnp.arange(9)[None, None, :]
        eski = h["k"][q, i, j]
        return dict(h, k=h["k"].at[q, i, j].set(jnp.where(blok == BlockType.OUT_OF_BOUNDS.value, eski, blok.astype(jnp.uint8))))

    def yakin(h):
        """Her blok türünün hatırlanan en yakın örneği → [n, kanal, 5]: var mı, yön (2), yakınlık, uzaklık. Hiç görülmemişse sıfır."""
        n = h["k"].shape[0]
        e = jnp.arange(EN) - KN
        d = (jnp.abs(e[None] - h["xy"][:, :1])[:, :, None] + jnp.abs(e[None] - h["xy"][:, 1:])[:, None, :]).reshape(n, 1, -1)
        d = jnp.where(h["k"].reshape(n, 1, -1) == TURLER[None, :, None], d, 999)
        i, en = d.argmin(-1).astype(jnp.int32), d.min(-1)
        u = en.astype(jnp.float32)
        dx, dy = (i // EN - KN - h["xy"][:, :1]).astype(jnp.float32), (i % EN - KN - h["xy"][:, 1:]).astype(jnp.float32)
        F = jnp.stack([jnp.ones_like(u), dx / (u + 1), dy / (u + 1), jnp.exp(-u / 8), u / 32], -1)
        return jnp.where((en < 999)[..., None], F, 0.)

    def ek_yol(p, F, kapi):
        """Açık kanalların orta katmana katkısı. kapi [n, kanal] ∈ {0, 1}; 0 ise katkı tam sıfırdır."""
        z = jnp.tanh(F.transpose(1, 0, 2) @ p["yer_u"] + p["yer_b"][:, None, :])
        return ((z * kapi.T[:, :, None]) @ p["yer_v"]).sum(0)

    def ag_r(p, B, o, gc, F, kapi):
        return ag_tam(p, B, ACIK, o, gc, ek=ek_yol(p, F, kapi))

    def kapilar(acik, deneme, mas):
        """Kabul edilmiş kanal hep açık; denemedeki kanal yalnız yazı-turası gelen yaşamlarda açık."""
        return acik[None] * (1 - deneme[None] * (1 - mas.astype(jnp.float32))[:, None])

    def kayip_r(p, B, x):
        """kayip ile aynı PPO kaybı; tek fark orta katmandaki ek yoldur."""
        (logit, v, risk, _), _ = ag_r(p, B, x["obs"], x["gecici"], x["F"], x["kapi"])
        lp = jax.nn.log_softmax(logit)
        yeni = jnp.take_along_axis(lp, x["a"][:, None], 1)[:, 0]
        oran = jnp.exp(yeni - x["lp"])
        av = (x["av"] - x["av"].mean()) / (x["av"].std() + 1e-8)
        pol = -jnp.minimum(oran * av, jnp.clip(oran, 1 - A["KIRP"], 1 + A["KIRP"]) * av).mean()
        deger = .5 * jnp.square(v - x["getiri"]).mean()
        ent = -(jnp.exp(lp) * lp).sum(-1).mean()
        y, g = x["y"].astype(jnp.float32), x["gecerli"].astype(jnp.float32)
        bce = ((jax.nn.softplus(risk) - y * risk) * g).sum() / jnp.maximum(g.sum(), 1.)
        lr = yeni - x["lp"]
        return pol + A["DEGER"] * deger - A["ENT"] * ent + A["RISK"] * bce, dict(politika=pol, deger=deger, entropi=ent, risk=bce, kl=(jnp.exp(lr) - 1 - lr).mean(), kirpilan=(jnp.abs(oran - 1) > A["KIRP"]).astype(jnp.float32).mean())

    def adam_r(p, ad, g):
        """3. dersin Adam'ı. Kanal ağırlıklarında sapma düzeltmesi kanalın kendi yaşıyla yapılır (tj: açıldığı adım) ve adım KANAL_HIZ kat büyüktür: genç bağlantı daha çabuk öğrenir."""
        norm = jnp.sqrt(sum((x * x).sum() for x in jax.tree_util.tree_leaves(g)))
        olcek = jnp.minimum(1., A["GRAD"] / (norm + 1e-8))
        t = ad["t"] + 1
        m = {k: .9 * ad["m"][k] + .1 * olcek * g[k] for k in p}
        v = {k: .999 * ad["v"][k] + .001 * jnp.square(olcek * g[k]) for k in p}
        c1, c2 = 1 - .9 ** t.astype(jnp.float32), 1 - .999 ** t.astype(jnp.float32)
        yas = (t - ad["tj"]).astype(jnp.float32)
        y1, y2 = 1 - .9 ** yas, 1 - .999 ** yas
        b = lambda k, c, y: y.reshape((-1,) + (1,) * (p[k].ndim - 1)) if k in YER_PAR else c
        hiz = lambda k: A["KANAL_HIZ"] if k in YER_PAR else 1.
        p = {k: p[k] - A["LR"] * hiz(k) * (m[k] / b(k, c1, y1)) / (jnp.sqrt(v[k] / b(k, c2, y2)) + 1e-5) for k in p}
        return p, dict(m=m, v=v, t=t, tj=ad["tj"]), norm

    def gae_r(R, v_uc, gama):
        def geri(c, x):
            av, v2 = c
            sur = 1 - x["bitti"].astype(jnp.float32)
            delta = x["odul"] + gama * (v2 * sur + x["v_son"]) - x["v"]
            av = delta + gama * A["LAM"] * sur * av
            return (av, x["v"]), av
        return lax.scan(geri, (jnp.zeros_like(v_uc), v_uc), {x: R[x] for x in ("bitti", "odul", "v_son", "v")}, reverse=True)[1]

    def norm_(t):
        return jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(t)))

    def blok_r(S, ay):
        """Bir güncelleme: 64 dünya × 128 adım, 8 Adam adımı. ay: gama, pay (geçiş başına pay·w(s′)), karma (doğumda su 9 veya 3, yazı-tura) ya da su, yaz (64 yuvaya yazma; yalnız özgün çekirdek denetiminde).
        Ek sinyal yalnız GAE'ye girer; ham ödül ayrı tutulur. Bütün kanallar kapalı, pay 0, gama 0,99, su 9 iken 3. dersin güncellemesidir."""
        p, B = S["par"], S["bellek"]
        k, kr, kp = jax.random.split(S["anahtar"], 3)

        def adim(c, k):
            d, o, gc, bol, h, mas = c
            k1, k2, k3 = jax.random.split(k, 3)
            F, kapi = yakin(h), kapilar(S["acik"], S["deneme"], mas)
            (logit, v, risk, w), ic = ag_r(p, B, o, gc, F, kapi)
            a = jax.random.categorical(k1, logit).astype(jnp.int32)
            lp = jnp.take_along_axis(jax.nn.log_softmax(logit), a[:, None], 1)[:, 0]
            o2, d2, e = oyna(k2, d, o, a, N)
            gc2 = gecici_yap(a, e["fark"])
            h2 = harita_yaz(dict(h, xy=adim_at(h["xy"], a, o, o2)), o2)
            v_son = lax.cond(e["sure"].any(), lambda: ag_r(p, B, o2, gc2, yakin(h2), kapi)[0][1], lambda: jnp.zeros(N, jnp.float32))
            uz, od, b = bol["uzunluk"] + 1, bol["odul"] + e["odul"], e["bitti"]
            bf = b.astype(jnp.float32)
            iy = iyilik(o2) * (~e["olum"]).astype(jnp.float32)
            ek = ay["pay"] * iy
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")}, obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0), ek=ek, iyilik=iy, F=F, kapi=kapi,
                       x=ic["x"], h=ic["h"], iht=jnp.round(o2[:, IHTIYAC] * 10.).astype(jnp.int32))
            eski_xy = adim_at(h["xy"], a, o)
            # Aşağıdaki gözlemci yalnız denetim içindir, politika ve eğitime girmez.
            cik["iz_konum"] = jnp.stack([a, (eski_xy != h["xy"]).any(1), (h2["xy"] != h["xy"]).any(1),
                (d2.player_position != d.player_position).any(1), (h2["xy"] != d2.player_position).any(1),
                e["olum"], e["lav"], e["sure"]], 1).astype(jnp.int32)
            say = dict(gorsel_duzeltme=(eski_xy != h2["xy"]).any(1).sum(), gecis=jnp.int32(N), bolum=b.sum(), olum=e["olum"].sum(), sure=e["sure"].sum(), yeme=e["yeme"].sum(), icme=e["icme"].sum(), hasar=e["hasar"].sum().astype(jnp.int32), bolum_uzunluk=(uz * b).sum(), konum_hatasi=(h2["xy"] != d2.player_position).any(1).sum())
            kes = dict(odul=e["odul"].sum(), bolum_odul=(od * bf).sum(), ek=ek.sum(), iyilik=iy.sum())
            ks, kg = jax.random.split(jax.random.fold_in(k3, 7))
            su = jnp.where(ay["karma"], jnp.where(jax.random.uniform(ks, (N,)) < .5, 9, 3), ay["su"]).astype(jnp.int32)
            o3, d3 = lax.cond(b.any(), lambda: sec(b, dogur_v(k3, N, su), (o2, d2)), lambda: (o2, d2))
            h3 = sec(b, harita_yaz(harita_bos(N), o3), h2)
            mas = jnp.where(b, (S["deneme"].sum() == 0) | (jax.random.uniform(kg, (N,)) < .5), mas)
            bol = dict(uzunluk=jnp.where(b, 0, uz), odul=jnp.where(b, 0., od))
            return (d3, o3, gc2 * (1 - bf)[:, None], bol, h3, mas), (cik, {x: y.astype(jnp.int32) for x, y in say.items()}, kes)

        (d, o, gc, bol, h, mas), (R, say, kes) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"], S["harita"], S["mas"]), jax.random.split(kr, T))
        v_uc = ag_r(p, B, o, gc, yakin(h), kapilar(S["acik"], S["deneme"], mas))[0][1]
        av = gae_r(dict(R, odul=R["odul"] + R["ek"]), v_uc, ay["gama"])
        sonuc, y, gecerli, bilinen = sonuclar(R)
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp", "F", "kapi")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli)
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            p, ad = c
            (_, b), g = jax.value_and_grad(kayip_r, has_aux=True)(p, B, jax.tree_util.tree_map(lambda x: x[i], veri))
            p, ad, norm = adam_r(p, ad, g)
            return (p, ad), dict(b, gradyan=norm, kirpildi=(norm > A["GRAD"]).astype(jnp.float32))
        sira = jnp.concatenate([jax.random.permutation(q, N * T).reshape(A["MINI"], -1) for q in jax.random.split(kp, A["GECIS"])], 0)
        (p2, ad), og = lax.scan(mini, (p, S["adam"]), sira)
        B2, _ = bellek_yaz(B, R, sonuc, y, bilinen)
        B2 = jax.tree_util.tree_map(lambda q, r: jnp.where(ay["yaz"], q, r), B2, B)
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves((p2, ad))]).all()
        topla = lambda t: jax.tree_util.tree_map(lambda x: x.sum(0), t)
        olcu = dict(say=topla(say), kes=topla(kes), adim=jax.tree_util.tree_map(lambda x: x.mean(0), og), guncelleme_normu=norm_({q: p2[q] - p[q] for q in p}), av_std=av.std(), kapali_yasam=(1 - mas.astype(jnp.float32)).sum(), sonlu=sonlu)
        S2 = dict(S, par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, harita=h, mas=mas, anahtar=k)
        olcu["iz_konum"] = R["iz_konum"]
        return S2, olcu, dict({x: R[x] for x in ("obs", "gecici", "a", "lp", "v", "v_son", "odul", "ek", "iyilik", "bitti", "olum", "icme", "F", "kapi", "x", "h", "iht")}, av=av, v_uc=v_uc)

    def olc_r(p, B, acik, anahtar, su, kaydir):
        """Öğrenmesiz ölçüm: dünya başına bir bölüm, yalnız oyunun ödülü. Aynı anahtarda doğumlar ve çevre anahtarları bütün kollarda aynıdır.
        acik [kanal]: açık kanallar. kaydir: hatırlanan yerler komşu dünyanınkiyle değiştirilir (yalnız çürütme ölçümü)."""
        n = A["OLC_P"]
        kd, ka = jax.random.split(anahtar)
        o, d = dogur_v(kd, n, jnp.full(n, su, jnp.int32))
        i0, f0, b0 = (lambda x=0: jnp.full(n, x, jnp.int32)), jnp.zeros(n, jnp.float32), jnp.zeros(n, bool)
        e0 = dict(uzunluk=i0(), odul=f0, getiri=f0, iyilik=f0, icme=i0(), yeme=i0(), ilk_icme=i0(-1), icme_oyun=i0(-1), top_ilk=i0(-1), yeni_kriz=i0(-1), dusuk_su=i0(), susuz=i0(), dusuk_besin=i0(), dusuk_enerji=i0(), hasar=f0, olum=b0, sure=b0, lav=b0, olum_susuz=b0, konum_hatasi=i0())
        kapi = jnp.ones((n, 1), jnp.float32) * acik[None]

        def adim(c):
            t, d, o, gc, canli, h, e = c
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))
            F = yakin(h)
            F = jnp.where(kaydir, jnp.concatenate([F[1:], F[:1]], 0), F)
            a = jax.random.categorical(k1, ag_r(p, B, o, gc, F, kapi)[0][0]).astype(jnp.int32)
            o2, d2, x = oyna(k2, d, o, a, n)
            h2 = harita_yaz(dict(h, xy=adim_at(h["xy"], a, o, o2)), o2)
            ck, ol = canli.astype(jnp.int32), x["olum"]
            cf = canli.astype(jnp.float32)
            ilk = lambda once, olay: jnp.where((once < 0) & olay & canli, t + 1, once)
            top = ilk(e["top_ilk"], ~ol & (d2.player_drink > KRITIK))
            e = dict(uzunluk=e["uzunluk"] + ck, odul=e["odul"] + x["odul"] * cf, getiri=e["getiri"] + x["odul"] * cf * A["GAMMA"] ** t.astype(jnp.float32), iyilik=e["iyilik"] + iyilik(o2) * cf * (~ol).astype(jnp.float32),
                     icme=e["icme"] + x["icme"] * ck, yeme=e["yeme"] + x["yeme"] * ck, ilk_icme=ilk(e["ilk_icme"], x["icme"]), icme_oyun=ilk(e["icme_oyun"], d2.achievements[:, Achievement.COLLECT_DRINK.value]), top_ilk=top,
                     yeni_kriz=ilk(e["yeni_kriz"], (e["top_ilk"] > 0) & (d.player_drink > KRITIK) & (d2.player_drink <= KRITIK)), dusuk_su=e["dusuk_su"] + (d2.player_drink <= KRITIK) * ck, susuz=e["susuz"] + (d2.player_drink <= 0) * ck,
                     dusuk_besin=e["dusuk_besin"] + (d2.player_food <= KRITIK) * ck, dusuk_enerji=e["dusuk_enerji"] + (d2.player_energy <= KRITIK) * ck, hasar=e["hasar"] + x["hasar"] * cf, olum=e["olum"] | (canli & ol), sure=e["sure"] | (canli & x["sure"]), lav=e["lav"] | (canli & x["lav"]),
                     olum_susuz=e["olum_susuz"] | (canli & ol & (d2.player_drink <= 0)), konum_hatasi=e["konum_hatasi"] + (h2["xy"] != d2.player_position).any(1) * ck)
            d, o, gc, h = sec(canli, (d2, o2, gecici_yap(a, x["fark"]), h2), (d, o, gc, h))
            return t + 1, d, o, gc, canli & ~x["bitti"], h, e
        c = lax.while_loop(lambda c: (c[0] < A["OLC_T"]) & c[4].any(), adim, (jnp.zeros((), jnp.int32), d, o, jnp.zeros((n, 21), jnp.float32), jnp.ones(n, bool), harita_yaz(harita_bos(n), o), e0))
        return dict(c[6], bitmedi=c[4], basarim=c[1].achievements)

    def karar(p, B, o, gc, F, kapi):
        (l, v, risk, _), _ = ag_r(p, B, o, gc, F, kapi)
        return dict(logit=l, v=v, risk=risk)

    def dogum_haritasi(k, n):
        return dogur(k, n)[1].map

    def harita_izle(p, B, k, adet):
        """Yalnız ön kontrol: F oynarken zihin haritası oyunun gerçek konumu ve gerçek haritasıyla karşılaştırılır. Gerçek konum ağa verilmez."""
        k0, k1 = jax.random.split(k)
        o, d = dogur(k0, N)
        def adim(c, t):
            d, o, gc, h, canli = c
            k1_, k2_ = jax.random.split(jax.random.fold_in(k1, t))
            a = jax.random.categorical(k1_, ag(p, B, ACIK, o, gc)[0]).astype(jnp.int32)
            o2, d2, e = oyna(k2_, d, o, a, N)
            h2 = harita_yaz(dict(h, xy=adim_at(h["xy"], a, o, o2)), o2)
            ic = h2["k"][:, KN:KN + 64, KN:KN + 64].astype(jnp.int32)
            gor = jnp.zeros((N, 64, 64), bool) | ((jnp.abs(jnp.arange(64)[None] - d2.player_position[:, :1]) <= 3)[:, :, None] & (jnp.abs(jnp.arange(64)[None] - d2.player_position[:, 1:]) <= 4)[:, None, :])
            iz = dict(konum=((h2["xy"] != d2.player_position).any(1) & canli).sum(), gorus=((ic != d2.map.astype(jnp.int32)) & gor).any((1, 2)).astype(jnp.int32) @ canli.astype(jnp.int32), adim=canli.sum(), yer=((h2["xy"] != h["xy"]).any(1) & canli).sum())
            return sec(canli, (d2, o2, gecici_yap(a, e["fark"]), h2), (d, o, gc, h)) + (canli & ~e["bitti"],), iz
        c, iz = lax.scan(adim, (d, o, jnp.zeros((N, 21), jnp.float32), harita_yaz(harita_bos(N), o), jnp.ones(N, bool)), jnp.arange(adet, dtype=jnp.int32))
        return {q: v.sum(0) for q, v in iz.items()}, yakin(c[3])

    def kur_r(K, k, karma, su):
        """Kaynağın ağırlık, Adam ve 64 yuvası + kapalı kanallar. Yeni dünyalar, sıfır kısa bağlam, boş harita."""
        k0, k1, ks = jax.random.split(k, 3)
        su = jnp.where(karma, jnp.where(jax.random.uniform(ks, (N,)) < .5, 9, 3), su).astype(jnp.int32)
        o, d = dogur_v(k0, N, su)
        yer = dict(yer_u=jnp.zeros((KS, 5, GN), jnp.float32), yer_b=jnp.zeros((KS, GN), jnp.float32), yer_v=jnp.zeros((KS, GN, A["GIZLI"]), jnp.float32))
        par, sifir = dict(K["par"], **yer), {q: jnp.zeros_like(v) for q, v in yer.items()}
        return dict(par=par, adam=dict(m=dict(K["adam"]["m"], **sifir), v=dict(K["adam"]["v"], **sifir), t=K["adam"]["t"], tj=jnp.zeros(KS, jnp.int32)), bellek=K["bellek"], dunya=d, obs=o, gecici=jnp.zeros((N, 21), jnp.float32),
                    bol=dict(uzunluk=jnp.zeros(N, jnp.int32), odul=jnp.zeros(N, jnp.float32)), harita=harita_yaz(harita_bos(N), o), mas=jnp.ones(N, bool), acik=jnp.zeros(KS, jnp.float32), deneme=jnp.zeros(KS, jnp.float32), anahtar=k1)

    ilk_par_no = 6006
    par0 = jax.tree_util.tree_map(jnp.asarray, ilk_par(ilk_par_no))
    sablon = lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no))
    return SimpleNamespace(
        jax=jax, jnp=jnp, env=env, P=P, A=A, sec=sec, guclu=guclu, oyna=oyna, par0=par0, sablon=sablon, dogur=dogur, dogur_v=jax.jit(dogur_v, static_argnums=1), iyilik=iyilik, harita_bos=harita_bos, harita_yaz=jax.jit(harita_yaz), adim_at=jax.jit(adim_at), yakin=jax.jit(yakin),
        sablon_r=lambda: jax.eval_shape(lambda K, k: kur_r(K, k, jnp.asarray(True), jnp.asarray(9)), sablon(), jax.random.PRNGKey(0)), kur_r=jax.jit(kur_r), blok_iz=jax.jit(blok_iz), blok_r=jax.jit(blok_r), olc=jax.jit(olc), olc_r=jax.jit(olc_r), karar=jax.jit(karar), gae_r=gae_r, kapilar=kapilar,
        dogum_haritasi=jax.jit(dogum_haritasi, static_argnums=1), harita_izle=jax.jit(harita_izle, static_argnums=3), kayip=kayip, kayip_r=kayip_r)


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


# ═════════════ 5 · Ders 4J_REV2_1 yapılandırması: sonuçtan önce mühürlenir ═════════════
DERS = "Ders4J_REV2_1"
KIP = os.environ.get("DIBEKGOZ_4J21_KIP", "pilot")          # "prova": yalnız ön kontrol, deney klasörüne yazmaz · "pilot": önerilen tek koşu · "dogrulama": ayrı akış ve dünya alanında uzun koşu
EK_KOLLAR = tuple(k for k in os.environ.get("DIBEKGOZ_4J21_EK", "").split(",") if k)      # KOL_TANIM'daki isteğe bağlı kollar; değişirse deney kimliği de değişir
SONUC_SEMA, DEVAM_SEMA, AG_SEMA = "dibekgoz-006b-4J-REV2/1", "dibekgoz-006b-4J-REV2-devam/1", "dibekgoz-006b-4J-REV2-ag/1"
IZLENEN_DERSLER = ("Ders4A", "Ders4B", "Ders4C", "Ders4D", "Ders4E", "Ders4F", "Ders4H")     # bitmiş arşivler. 4I ve 4J izlenmez: başka oturumda yazılıyor olabilirler; bu kod onlara da yazmaz
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
ORTAMLAR, ORTAM_SU = ("A", "B"), dict(A=9, B=3)
ORTAM_ADI = dict(A="normal Craftax Classic", B="her bölüm su 3 ile başlar")
PENCERE, KENAR = 128, 4
# Zihin haritasından okunabilecek 11 yer türü (ad, oyundaki blok numarası). Listeyi ve okuma biçimini araştırmacı yazdı; hangisinin, ne zaman açılacağını O kolunda öğrenci seçer.
KANALLAR = (("su", 3), ("ağaç", 5), ("taş", 4), ("kömür", 8), ("demir", 9), ("elmas", 10), ("masa", 11), ("fırın", 12), ("lav", 14), ("olgun bitki", 16), ("çimen", 2))
KANAL_ADI = tuple(k[0] for k in KANALLAR)
YER_PAR = ("yer_u", "yer_b", "yer_v")
KANAL_PARAMETRE = 6 * AYAR["KANAL_G"] + AYAR["KANAL_G"] * AYAR["GIZLI"]        # bir kanal açılınca öğrenen sayı


def kol(ad, karma=True, su=9, pay=.02, gama=.99, buyume=None):
    return dict(ad=ad, karma=karma, su=su, pay=pay, gama=gama, buyume=buyume)


KOL_TANIM = dict(
    U=kol("yalın güçlü rakip: ihtiyaç payı + iki tür yaşam (doğumda su 9 veya 3); yapı değişmez"),
    S=kol("sabit çözüm: U + su haritası ilk güncellemeden açık (araştırmacının seçimi)", buyume="sabit"),
    O=kol("öz büyüme: U + öğrencinin kendi teşhisi, denemesi ve sınavı", buyume="oz"),
    E=kol("eş kontrol: O'nun takvimi, yanlış içerik; yalnız tur numarası kalır", buyume="es"),
    # İsteğe bağlı kollar; varsayılan kapalı.
    M=kol("U'dan ihtiyaç sinyali çıkarılmış", pay=0.),
    G=kol("U'da uzun ufuk 0,997 (eski beceriye bedeli ölçülür)", gama=.997),
    H=kol("4I ve 4J'nin H'si: yalnız B, aynı ihtiyaç payı", karma=False, su=3),
    N=kol("4I ve 4J'nin N'si: yalnız A, olağan PPO", karma=False, pay=0.),
    T=kol("U + 11 kanalın hepsi baştan açık", buyume="hepsi"))
TEMEL_KOLLAR = ("U", "S", "O", "E")
PLANLAR = dict(pilot=dict(AKIS=2), dogrulama=dict(AKIS=8))
ORTAK_PLAN = dict(GUNCELLEME=512, KAYIT=8, NOKTALAR=[256, 384, 448, 512], SONUC=[384, 448, 512], PARTI=2, BOOT=20000)
# Öğrencinin büyüme kuralı. Biçimi ve sayıları elle yazılmıştır; hangi kanal, ne zaman, tut / geri al kararını kendi deneyiminden çıkan sayılar verir.
BUYUME = dict(TESHIS=16, UFUK=48, ORNEK=.35, SIRT=30., ESIK=3., DENEME=128, TUT=3., UZATMA=64, EN_COK_UZATMA=2, SINAV_PARTI=4, MOLA=16, EN_COK=3)


def plan_kur(kip=None, ek=None):
    kip, ek = kip or KIP, EK_KOLLAR if ek is None else ek
    if kip not in ("prova", *PLANLAR):
        raise DersHatasi("KIP yalnız 'prova', 'pilot' veya 'dogrulama' olabilir.")
    if [k for k in ek if k not in KOL_TANIM or k in TEMEL_KOLLAR] or len(set(ek)) != len(ek):
        raise DersHatasi("EK_KOLLAR yalnız KOL_TANIM'daki isteğe bağlı kolları, birer kez içerebilir.")
    return dict(ORTAK_PLAN, **PLANLAR["pilot" if kip == "prova" else kip], KIP=kip, KOLLAR=[*TEMEL_KOLLAR, *ek], BUYUME=dict(BUYUME))


OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
ANAHTAR_SURUMU, ANALIZ_TOHUMU = "4J-REV2-v1", 9049052
AMACLAR = ("egitim", "panel-A", "panel-B", "sinav-A", "sinav-B", "teshis", "kanal", "es", "karistir", "prova-ppo", "prova", "prova-harita")
TUM_ACIK = (1., 1., 1., 1., 0.)
TOL, LP_TOL, AV_TOL = 1e-4, 1e-3, 1e-3                       # 4F, 4H ve 4I'ninkiler; hata görünce büyütülmez
EYLEM_SAPMA, RESMI_ODUL, RESMI_YASAM = 2, 1., 100.
# Karar sözleşmesi. Sınırlar T4 sonucundan önce yazılmıştır; gerekçeleri Ders4J_REV2_1_Karar_Sozlesmesi.md'dedir.
IDDIALAR = dict(
    IHTIYAC=("U", "F", "ihtiyaç payı ve iki tür yaşamla öğrenmek, donmuş öğrenciden uzun yaşatır"),
    TEMSIL=("S", "U", "hatırlanan su yeri, aynı eğitimde yaşamı uzatır"),
    OZ_KAZANC=("O", "U", "öğrencinin kendi büyüme kararı, yapısı değişmeyen eşinden iyidir"),
    OZ_ICERIK=("O", "E", "kazanç kararın içeriğinden gelir; aynı takvimde yanlış kanal aynı işi görmez"))
SINIRLAR = dict(odul_A=("A", "odul", -.5), yasam_A=("A", "uzunluk", -20.), yasam_B=("B", "uzunluk", -20.), toparlanma_B=("B", "toparlanma", -.03))
BECERI_TABAN, BECERI_DUSUS = 20, 5          # F'de en az %20 olan her beceride yüzde puan. Önceki derslerin %80 tabanı, F'de %58 olan demir kazma kaybını göstermiyordu.
SOZLESME = dict(
    soru="İhtiyaçlarına göre öğrenirken normal oyunu kaybeden öğrencinin eksiği eğitim miktarı mı, öğrenme amacı mı, yoksa temsil edemediği bir durum mu? Eksik temsilse öğrenci bunu kendi deneyiminden bulup düzeltebilir mi?",
    iddialar={k: list(v) for k, v in IDDIALAR.items()}, birincil="yaşam (adım). A ve B ayrı ayrı; bir iddia için ikisi de gerekir. Dünya başına değer, SONUC'taki ölçüm noktalarının ortalamasıdır; tek uç noktanın eğitim dalgalanması böyle azaltılır.",
    pilot="OLUMLU YÖN: her akışta ortalama fark > 0 ve dünya %95 alt sınırı (akışlar sabit) > 0. OLUMSUZ YÖN: tersi. ÇELİŞKİLİ: en az iki akış ters yönde ve ikisinin de kendi %95 aralığı sıfırı dışlıyor. Kalanı BELİRSİZ. Pilot hüküm değil yön verir.",
    dogrulama="DESTEK: iki düzeyli bootstrap ve akış t aralığının (dört iddiaya Bonferroni, %98,75) alt sınırları > 0 ve her akış çıkarıldığında ortalama > 0.",
    zarar={k: list(v) for k, v in SINIRLAR.items()}, zarar_kurali="U, S ve O'nun F'den farkı. İki düzeyli %95 aralığın tamamı sınırın üstündeyse 'sınır içinde', tamamı altındaysa 'ZARAR', arada ise 'belirsiz', veri yoksa 'ölçülmedi'. Boş alan zarar yokluğu değildir.",
    beceri=f"F'de en az %{BECERI_TABAN} olup en az {BECERI_DUSUS} yüzde puan düşen her beceri adıyla yazılır.",
    ozerklik="O hiç kanal açmazsa veya açtığını geri alırsa OZ iddiaları 'karar yok' olur; başarı sayılmaz. İlk kopan halka yazılır: teşhis → deneme → sınav → yaşam.",
    es="E, O'nun takvimini aynı güncellemelerde ve aynı sayıda müdahaleyle, O'nun seçmediği rastgele kanalla oynar.",
    sinir="Hiçbir sonuçta ana öğrenciye aktarım, kalıcılık veya genelleme ilanı yoktur; sonraki ders başlatılmaz.")

def kok_ozeti(amac, akis, kip=None):
    if amac not in AMACLAR:
        raise DersHatasi("Bilinmeyen anahtar amacı.")
    return hashlib.sha256(f"{ANAHTAR_SURUMU}|{kip or ETKIN_KIP[0]}|{amac}|akis={int(akis)}".encode()).digest()[:8]


ETKIN_KIP = ["pilot"]


def anahtar_plani(plan):
    y = {}
    for amac in AMACLAR:
        for r in ((0,) if amac.startswith("prova") else range(1, plan["AKIS"] + 1)):
            h = kok_ozeti(amac, r, "pilot" if plan["KIP"] == "prova" else plan["KIP"]).hex()
            if h in y or h.startswith("00000000"):
                raise DersHatasi(f"Anahtar çakışması: {amac}/{r}.")
            y[h] = f"{amac}/{r}"
    return y


def anahtar(M, amac, akis):
    return M.jnp.asarray(np.frombuffer(kok_ozeti(amac, akis), ">u4").astype(np.uint32))


def tohumlu(amac, akis, *ek):
    return np.random.default_rng([int.from_bytes(kok_ozeti(amac, akis), "big"), *map(int, ek)])


def kimlik_kur(A, plan, kaynak):
    y = dict(sema=SONUC_SEMA, kaynak=kaynak, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, sozlesme=SOZLESME, kollar={k: KOL_TANIM[k] for k in plan["KOLLAR"]}, kanallar=[list(k) for k in KANALLAR], ortam_su=ORTAM_SU,
             anahtar=dict(surum=ANAHTAR_SURUMU, amaclar=list(AMACLAR), analiz=ANALIZ_TOHUMU, kokler=anahtar_plani(plan)), resmi=OLCUM_SETLERI,
             esikler=dict(PENCERE=PENCERE, KRITIK=KRITIK, TOL=TOL, LP_TOL=LP_TOL, AV_TOL=AV_TOL, EYLEM_SAPMA=EYLEM_SAPMA, RESMI=[RESMI_ODUL, RESMI_YASAM]))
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


# ═════════════ 6 · Kaynak: yalnız okunur ═════════════
class Kaynak:
    """3. ders sonu öğrencisi. Hiçbir kaynağa yazılmaz; ana kayıtlar ve bitmiş ders arşivleri başta, her akışta ve sonda SHA-256 ile karşılaştırılır."""
    def __init__(self, kok, kaynak, A):
        self.kok = Path(kok)
        self.iz, self.eski_iz = self.izle(), self.eski_izle()
        ham = self._oku(self.kok / "ders_0003.npz", kaynak["npz"], "3. ders sonu öğrencisi")
        self._oku(self.kok / "son.npz", kaynak["npz"], "ana kayıt; farklıysa yeni veya çelişen bir öğrenci olabilir")
        self.duz, m, self.tohum = ac(ham)
        D = m["ders"]
        cek = {k: v for k, v in A.items() if k not in EK_AYAR}
        olcu = dict(ders=D["no"], durum=D["durum"], agirlik=agirlik_id({k[4:]: v for k, v in self.duz.items() if k.startswith("par/")}), meta_agirlik=m["son_agirlik"], guncelleme=m["toplam"]["guncelleme"], gecis=m["toplam"]["gecis"], adam=int(self.duz["adam/t"]),
                    parametre=int(sum(v.size for k, v in self.duz.items() if k.startswith("par/"))))
        bek = dict(ders=kaynak["ders"], durum="bitti", agirlik=kaynak["agirlik"], meta_agirlik=kaynak["agirlik"], guncelleme=kaynak["guncelleme"], gecis=kaynak["gecis"], adam=kaynak["adam"], parametre=kaynak["parametre"])
        yanlis = [k for k in bek if olcu[k] != bek[k]] + ([] if m["ayar"] == cek else ["ayar"]) + [k for k, v in self.duz.items() if v.dtype.kind == "f" and not np.isfinite(v).all()]
        if yanlis:
            raise BozukKayit("Kaynak öğrenci beklenen 3. ders sonu değil: " + ", ".join(yanlis) + ". Deney başlatılmadı.")
        self.olcu, self.resmi = olcu, D["olcumler"]["son"]

    def _oku(self, yol, beklenen, ne):
        yol = Path(yol)
        if not yol.is_file():
            raise BozukKayit(f"{yol} bulunamadı ({ne}). Doğru Drive hesabını bağla. Rastgele başlangıç veya yeniden eğitim yapılmadı.")
        ham = yol.read_bytes()
        if hashlib.sha256(ham).hexdigest() != beklenen:
            raise BozukKayit(f"{yol.name} beklenen SHA-256 değerini taşımıyor ({ne}). Deney başlatılmadı, dosyaya dokunulmadı.")
        return ham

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

    def izle(self):
        return {p.name: ozet_dosya(p) for p in sorted(self.kok.glob("*")) if p.is_file() and p.suffix in (".npz", ".json") and p.name.startswith(("son", "onceki", "ders_"))}

    def eski_izle(self):
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in IZLENEN_DERSLER for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py", ".csv") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self):
        if self.izle() != self.iz or self.eski_izle() != self.eski_iz:
            raise Cakisma("Drive'daki ana kayıt veya bitmiş ders arşivleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


# ═════════════ 7 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900


class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4J_REV2_1/<deney>/ altına gider."""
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


# ═════════════ 8 · Yardımcılar: önceki derslerden aynen ═════════════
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


def tr(x, n=2):
    return "ölçülmedi" if x is None else f"{x:.{n}f}".replace(".", ",")


def bil(x):
    """Küçük değerler bilimsel gösterimle."""
    return "ölçülemedi" if x is None else "0" if x == 0 else f"{x:.2e}".replace(".", ",")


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


# ═════════════ 9 · Öz büyüme: öğrencinin kendi teşhisi, denemesi, sınavı ve kararı ═════════════
def kanal_baslangici(r, j, G):
    """Yeni kanalın giriş ağırlıkları. Çıkış ağırlığı sıfırdır: açıldığı anda davranış değişmez."""
    q, _ = np.linalg.qr(tohumlu("kanal", r, j).normal(size=(G, 5)))
    return (1.4 * q.T).astype(np.float32)


def _kanal_yaz(M, S, j, u, acik, t0):
    jnp = M.jnp
    par, ad = dict(S["par"]), dict(S["adam"])
    ad["m"], ad["v"] = dict(ad["m"]), dict(ad["v"])
    for k in YER_PAR:
        sifir = jnp.zeros(par[k].shape[1:], jnp.float32)
        par[k] = par[k].at[j].set(jnp.asarray(u) if k == "yer_u" and u is not None else sifir)
        ad["m"][k], ad["v"][k] = ad["m"][k].at[j].set(sifir), ad["v"][k].at[j].set(sifir)
    ad["tj"] = ad["tj"].at[j].set(jnp.asarray(t0, jnp.int32))
    return dict(S, par=par, adam=ad, acik=S["acik"].at[j].set(float(acik)))


def kanal_ac(M, S, r, j, dene):
    """dene: her yaşam için yazı-tura; bu kanal yaşamların yarısında kapalı kalır."""
    if float(S["acik"][j]):
        raise DersHatasi(f"{KANAL_ADI[j]} zaten açık.")
    S = _kanal_yaz(M, S, j, kanal_baslangici(r, j, M.A["KANAL_G"]), 1., int(S["adam"]["t"]))
    if dene:
        S = dict(S, deneme=S["deneme"].at[j].set(1.), mas=M.jnp.asarray(tohumlu("kanal", r, j, 1).random(M.A["N"]) < .5))
    return S


def deneme_bitir(M, S, j, tut):
    """Tut: kanal bütün yaşamlarda açılır. Geri al: ağırlıkları, momentleri ve kapısı sıfırlanır; ağ kanalsız yapıya döner."""
    S = dict(S, deneme=M.jnp.zeros_like(S["deneme"]), mas=M.jnp.ones_like(S["mas"]))
    return S if tut else _kanal_yaz(M, S, j, None, 0., 0)


def yakin_gelecek(iht, bitti, olum, H):
    """y[t] = sonraki H adımda en sıkışık ihtiyacın (0–1) ortalaması; ölümden sonrası 0. Yalnız H adımı tam görülen kararlar geçerlidir.
    Öğrencinin kendi yaşadığı sonuçtur; oyunun gizli durumu okunmaz."""
    T, N = bitti.shape
    w = np.where(olum, 0., np.asarray(iht, float).min(-1) / 9.)
    b, y, var = np.asarray(bitti, int), np.zeros((T, N)), np.zeros((T, N), bool)
    for t in range(T - H):
        c = (np.cumsum(b[t:t + H], 0) - b[t:t + H]) == 0
        y[t], var[t] = (w[t:t + H] * c).sum(0) / H, True
    return y, var


def teshis_satirlari(R, r, u, B):
    """Bir güncellemenin yaşanmış adımlarından rastgele satırlar. Girdi: öğrencinin son katmanı, gövdesi ve çıplak durumu; hatırlanan yerler ayrı tutulur."""
    y, var = yakin_gelecek(R["iht"], R["bitti"], R["olum"], B["UFUK"])
    T, N = y.shape
    d = R["obs"].reshape(T * N, -1)[:, 1323:]
    v = np.flatnonzero(var.reshape(-1) & (d[:, 21] < .5) & (tohumlu("teshis", r, u).random(T * N) < B["ORNEK"]))
    g = lambda k: R[k].reshape((T * N,) + R[k].shape[2:])[v]
    return dict(X=np.concatenate([g("x"), g("h")], 1).astype(np.float16), d=d[v].astype(np.float32), F=g("F").astype(np.float32), y=y.reshape(-1)[v].astype(np.float32), W=(v % N).astype(np.int32))


def teshis_coz(L, B, N, karistir=None):
    """Soru: 'Son katmanım sabitken, hatırladığım bu yer, en sıkışık ihtiyacımın yakın geleceğini görmediğim dünyalarda daha iyi öngörüyor mu?'
    İki katlı çapraz sınama: çift numaralı dünyalarda sırt bağlanımı öğrenilir, tek numaralılarda sınanır; sonra tersi. Dönüş: kanal → (hata azalması %, dünyalar arası z).
    karistir: yalnız çürütme; hatırlanan yerlerin satırları verilen üreteçle karıştırılır."""
    X = np.concatenate([np.concatenate([q["X"].astype(np.float64), q["d"].astype(np.float64)], 1) for q in L])
    F, y, W = (np.concatenate([q[k] for q in L]) for k in ("F", "y", "W"))
    if len(set(W.tolist())) < N:
        raise DersHatasi("Teşhis için her dünyadan satır gerekir.")
    F, y, iht = F.astype(np.float64), y.astype(np.float64), 1 - X[:, 256 + 12:256 + 16] * 10 / 9
    if karistir is not None:
        F = F[karistir.permutation(len(F))]
    duz = lambda Z: (Z - Z.mean(0)) / (Z.std(0) + 1e-6)
    X, q0, kat = np.column_stack([duz(X), np.ones(len(X))]), np.column_stack([np.ones(len(X)), iht]), W % 2

    def hata(Z):
        e = np.zeros(len(y))
        for f in (0, 1):
            a = kat == f
            b = np.linalg.solve(Z[a].T @ Z[a] + B["SIRT"] * np.eye(Z.shape[1]), Z[a].T @ y[a])
            e[~a] = np.square(y[~a] - Z[~a] @ b)
        return np.bincount(W, e, N)
    e0, s = hata(X), {}
    for j in range(F.shape[1]):
        G = (F[:, j, :, None] * q0[:, None, :]).reshape(len(y), -1)
        if not np.abs(F[:, j]).any():
            s[j] = (0., 0.)
            continue
        d = (e0 - hata(np.column_stack([X, duz(G)]))) / e0.mean()
        s[j] = (100 * float(d.mean()), float(d.mean() / (d.std(ddof=1) / np.sqrt(N) + 1e-12)))
    return s


def sinav_hukmu(acik, kapali):
    """Aynı doğumlarda kanal açık ve kapalı yaşamlar (listeler: [ortam/parti][dünya]). z: log yaşam farkının dünyalar arası oranı."""
    a, b = np.concatenate([np.asarray(q, float) for q in acik]), np.concatenate([np.asarray(q, float) for q in kapali])
    if a.shape != b.shape or not len(a) or a.min() < 1 or b.min() < 1:
        raise BozukKayit("Sınav yaşamları eşleşmiyor.")
    d = np.log(a + 1) - np.log(b + 1)
    return dict(fark=float(d.mean()), z=float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)) + 1e-12)), yasam_acik=float(a.mean()), yasam_kapali=float(b.mean()), n=len(d))


class Buyume:
    """Kararın kendisi. Girdi yalnız öğrencinin kendi yaşantısından çıkan sayılardır: teşhis z'leri ve sınav z'si. Durum JSON'a yazılabilir."""
    def __init__(self, B, durum=None):
        self.B = B
        self.d = durum or dict(acik=[], kapali=[], deneme=None, d0=None, uzatma=0, sonraki=0, gunluk=[])

    def topluyor(self, u):
        return self.d["deneme"] is None and u >= self.d["sonraki"] and len(self.d["acik"]) < self.B["EN_COK"] and u + self.B["DENEME"] <= self.B["SON"]

    def teshis(self, u, s):
        """Aday listesinde z'si en büyük kanal; eşiği geçerse denemeye alınır, geçmezse mola."""
        ad = [j for j in sorted(s) if j not in self.d["acik"] and j not in self.d["kapali"]]
        if not ad:
            self.d["sonraki"] = 10 ** 9
            return None
        j = max(ad, key=lambda q: s[q][1])
        ac = bool(s[j][1] >= self.B["ESIK"])
        self.d["gunluk"].append(dict(u=u, karar="teşhis", kanal=int(j), kazanc=round(s[j][0], 3), z=round(s[j][1], 2), butun={KANAL_ADI[q]: round(s[q][1], 2) for q in ad}, sonuc="dene" if ac else "bekle"))
        if ac:
            self.d.update(deneme=int(j), d0=u)
            return int(j)
        self.d["sonraki"] = u + self.B["MOLA"]
        return None

    def sinav_zamani(self, u):
        return self.d["deneme"] is not None and u == self.d["d0"] + self.B["DENEME"] + self.d["uzatma"] * self.B["UZATMA"]

    def sinav(self, u, h):
        """z ≥ TUT: tut. 0 ≤ z < TUT: kanıt yetersiz, denemeyi uzat (en çok EN_COK_UZATMA kez). z < 0 veya uzatma bitti: geri al. Dönüş: (kanal, True / False / None)."""
        j, tut = self.d["deneme"], bool(h["z"] >= self.B["TUT"])
        uzat = not tut and h["z"] >= 0 and self.d["uzatma"] < self.B["EN_COK_UZATMA"] and u + self.B["UZATMA"] <= self.B["SON"]
        self.d["gunluk"].append(dict(u=u, karar="sınav", kanal=j, sonuc="tut" if tut else "uzat" if uzat else "geri al", **{k: round(v, 3) for k, v in h.items()}))
        if uzat:
            self.d["uzatma"] += 1
            return j, None
        self.d["acik" if tut else "kapali"].append(j)
        self.d.update(deneme=None, d0=None, uzatma=0, sonraki=u + self.B["MOLA"])
        return j, tut


def takvim_cikar(gunluk):
    """O kolunun yapısal müdahaleleri: [güncelleme, iş, kanal]."""
    y = []
    for g in gunluk:
        if g["karar"] == "teşhis" and g["sonuc"] == "dene":
            y.append([g["u"], "aç", g["kanal"]])
        if g["karar"] == "sınav" and g["sonuc"] != "uzat":
            y.append([g["u"], "tut" if g["sonuc"] == "tut" else "geri al", g["kanal"]])
    return y


def es_takvim(takvim, r):
    """Aynı güncellemeler, aynı sayıda ve türde müdahale; kanal kimliği öğrencinin seçtiklerinden hiçbiri değildir. Öğrencinin ihtiyaç geçmişi silinmiş, yalnız tur numarası kalmıştır."""
    secilen, g, es = {k for _, _, k in takvim}, tohumlu("es", r), {}
    bos = [j for j in range(len(KANALLAR)) if j not in secilen]
    for _, _, k in takvim:
        if k not in es:
            es[k] = int(bos.pop(int(g.integers(len(bos)))))
    return [[u, i, es[k]] for u, i, k in takvim]


# ═════════════ 10 · Eğitim ═════════════
SERI = ("politika", "deger", "entropi", "risk", "kl", "kirpilan", "gradyan", "kirpildi")


def egitim_ayi(M, t, yaz_=False):
    j = M.jnp
    return dict(gama=j.asarray(t["gama"], j.float32), pay=j.asarray(t["pay"], j.float32), karma=j.asarray(bool(t["karma"])), su=j.asarray(int(t["su"]), j.int32), yaz=j.asarray(bool(yaz_)))


def akis_baslat(M, K, r, t, amac="egitim"):
    return M.kur_r(K, anahtar(M, amac, r), M.jnp.asarray(bool(t["karma"])), M.jnp.asarray(int(t["su"]), M.jnp.int32))


def seri_satiri(o):
    y = {k: float(o["adim"][k]) for k in SERI}
    y.update(guncelleme_normu=float(o["guncelleme_normu"]), av_std=float(o["av_std"]))
    if not all(np.isfinite(v) for v in y.values()):
        raise DersHatasi("Sonlu olmayan eğitim ölçüsü.")
    return y


def teshis_paketle(L):
    return {f"T/{i}/{k}": v for i, q in enumerate(L) for k, v in q.items()}


def devam_paketi(M, S, L, bilgi):
    """Araştırma kopyasının tam devam durumu: ağırlık, Adam, dünyalar, zihin haritaları, kanal kapıları, büyüme günlüğü ve biriken teşhis satırları. 64 yuva yazılmaz."""
    duz = {"S/" + k: np.asarray(v) for k, v in duzle(numpyye(M, {k: v for k, v in S.items() if k != "bellek"})).items()}
    duz.update(teshis_paketle(L))
    if any(v.dtype.kind not in "biuf" or (v.dtype.kind == "f" and not np.isfinite(v).all()) for v in duz.values()):
        raise BozukKayit("Kaydedilemez veya sonlu olmayan devam durumu.")
    m = dict(bilgi, sema=DEVAM_SEMA, teshis=len(L), manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
    f = io.BytesIO()
    np.savez_compressed(f, meta=np.array(json.dumps(m, ensure_ascii=False, sort_keys=True, allow_nan=False)), **duz)
    return f.getvalue()


def devam_ac(M, ham, K, bilgi):
    duz, m = dizi_paketi_ac(ham, DEVAM_SEMA)
    if any(m.get(k) != v for k, v in bilgi.items()):
        raise BozukKayit("Devam kaydı başka bir işe, denemeye veya ayara ait.")
    s = {k: v for k, v in M.sablon_r().items() if k != "bellek"}
    b, d2 = duzle(s), {k[2:]: v for k, v in duz.items() if k.startswith("S/")}
    if set(b) != set(d2) or any(tuple(v.shape) != d2[k].shape or np.dtype(v.dtype) != d2[k].dtype for k, v in b.items()):
        raise BozukKayit("Devam kaydının alanları uyuşmuyor. Sıfırlama yapılmadı.")
    L = [{k: duz[f"T/{i}/{k}"] for k in ("X", "d", "F", "y", "W")} for i in range(m["teshis"])]
    S = dict(topla(s, d2, M.jnp.asarray), bellek=K["bellek"])
    if int(S["adam"]["t"]) != m["adam_bas"] + m["guncelleme"] * M.A["MINI"] * M.A["GECIS"] or len(m["seri"]) != m["guncelleme"]:
        raise BozukKayit("Devam kaydının Adam sayacı güncelleme sayısıyla uyuşmuyor.")
    return S, L, m


def devam_bul(M, klasor, K, adlar, bilgi):
    en, bozuk = None, []
    for ad in adlar:
        p = klasor.yol / ad
        if p.is_file():
            try:
                y = devam_ac(M, p.read_bytes(), K, bilgi)
                if en is None or y[2]["guncelleme"] > en[2]["guncelleme"]:
                    en = y
            except BozukKayit as h:
                bozuk.append(ad); yaz(f"  UYARI · {ad} kullanılmadı: {h}")
    if en is None and bozuk:
        raise BozukKayit("Bütün devam kayıtları bozuk: " + ", ".join(bozuk) + ". Sessizce baştan başlanmadı. Dosyaları inceleyip başka yere taşırsan bu kol baştan eğitilir.")
    return en


def yapi_ozeti(S):
    a = np.flatnonzero(np.asarray(S["acik"]))
    return dict(acik=[int(j) for j in a], denemede=[int(j) for j in np.flatnonzero(np.asarray(S["deneme"]))], parametre=KAYNAK["parametre"] + len(a) * KANAL_PARAMETRE)


def ag_paketi_r(M, S, bilgi):
    y = yapi_ozeti(S)
    return ag_paketi(numpyye(M, S["par"]), dict(bilgi, acik=y["acik"], denemede=y["denemede"], parametre=y["parametre"]))


def oz_sinav(M, S, r, u, j, B):
    """Donmuş ağırlık, aynı doğumlar ve çevre anahtarları: aday kanal açık / kapalı. Ayrı anahtar alanı; hiçbir adımı eğitime veya ölçüm paneline girmez."""
    kapali, L, gecis, b = S["acik"].at[j].set(0.), ([], []), 0, time.monotonic()
    for o in ORTAMLAR:
        for q in range(B["SINAV_PARTI"]):
            k = M.jax.random.fold_in(M.jax.random.fold_in(anahtar(M, f"sinav-{o}", r), u), q)
            for y, a in zip(L, (S["acik"], kapali)):
                e = M.jax.device_get(M.olc_r(S["par"], S["bellek"], a, k, M.jnp.asarray(ORTAM_SU[o], M.jnp.int32), M.jnp.asarray(False)))
                if int(np.sum(e["konum_hatasi"])):
                    raise DersHatasi(f"Kanal sınavında konum ayrıştı. Akış {r}, güncelleme {u}, kanal {j}, ortam {o}, parti {q}. Karar alınmadı.")
                y.append(np.asarray(e["uzunluk"]).astype(int).tolist()); gecis += int(np.sum(e["uzunluk"]))
    return dict(sinav_hukmu(*L), gecis=gecis, sn=round(time.monotonic() - b, 1))


def kol_egit(M, K, klasor, r, ad, takvim, bilgi, D, kanca=lambda ad: None):
    """Bir kolun bütün güncellemeleri ve yapı kararları. Her KAYIT güncellemede doğrulanmış devam kaydı. takvim: yalnız E kolunda, O'nunkinden türetilmiş yapay takvim."""
    plan, t, adim = M.PLAN, KOL_TANIM[ad], M.A["MINI"] * M.A["GECIS"]
    B, ay = dict(plan["BUYUME"], SON=plan["GUNCELLEME"]), egitim_ayi(M, t)
    bilgi = dict(bilgi, is_=f"{r}/{ad}", kol=json.loads(json.dumps(t)), takvim=takvim, kaynak=agirlik_id(K["par"]))
    adlar = [D.dosya(f"devam_{ad}_{r}_{i}").replace(".json", ".npz") for i in range(2)]
    dev, adam_bas = devam_bul(M, klasor, K, adlar, bilgi), int(K["adam"]["t"])
    if dev is None:
        S, L = akis_baslat(M, K, r, t), []
        oz = durum_ozeti(S, ("bellek", "gecici", "bol", "anahtar"))
        durum = dict(guncelleme=0, seri=[], say={}, kes={}, baslangic=dict(oz, par=agirlik_id({k: v for k, v in S["par"].items() if k not in YER_PAR}), dunya=agac_ozeti({"d": S["dunya"]})), sure=[], buyume=None, islem=[], sinav=dict(gecis=0, sn=0.), teshis_sn=0., kapali_yasam=0)
        for j in {"sabit": (0,), "hepsi": range(len(KANALLAR))}.get(t["buyume"], ()):
            S = kanal_ac(M, S, r, j, False); durum["islem"].append([0, "aç", j])
    else:
        S, L, m = dev
        durum = {k: m[k] for k in ("guncelleme", "seri", "say", "kes", "baslangic", "sure", "buyume", "islem", "sinav", "teshis_sn", "kapali_yasam")}
        yaz(f"  {ad} · {durum['guncelleme']}. güncellemeden sürüyor")
    Z = Buyume(B, durum["buyume"]) if t["buyume"] == "oz" else None
    while durum["guncelleme"] < plan["GUNCELLEME"]:
        i, b = durum["guncelleme"], time.monotonic()
        S, o, R = M.blok_r(S, ay)
        o = M.jax.device_get({k: o[k] for k in o})
        durum["sure"].append(round(time.monotonic() - b, 3))
        if not bool(o["sonlu"]):
            raise DersHatasi(f"{r}. akış {ad} kolunda {i + 1}. güncelleme sonlu olmayan sayı üretti.")
        iz = o.pop("iz_konum")
        if int(o["say"]["konum_hatasi"]):
            ti, ni = np.argwhere(iz[:,:,4] != 0)[0]
            raise DersHatasi(f"Konum ayrıştı. Akış {r}, kol {ad}, güncelleme {i+1}, adım {ti+1}, dünya sırası {ni}. Eylem, ilk tahmin, görsel tahmin, gerçek hareket, ayrışma, ölüm, lav, süre: {iz[ti,ni].tolist()}. Bu güncelleme kaydedilmedi.")
        if int(o["say"]["gorsel_duzeltme"]) and not durum["say"].get("gorsel_duzeltme",0):
            ti, ni = np.argwhere(iz[:,:,1] != iz[:,:,2])[0]
            yaz(f"İlk görsel düzeltme · akış {r}, kol {ad}, güncelleme {i+1}, adım {ti+1}, dünya sırası {ni}. Eylem, ilk tahmin, görsel tahmin, gerçek hareket, ayrışma, ölüm, lav, süre: {iz[ti,ni].tolist()}")
        durum["seri"].append(seri_satiri(o))
        durum["kapali_yasam"] += int(o["kapali_yasam"])
        for a in ("say", "kes"):
            for k, v in o[a].items():
                durum[a][k] = durum[a].get(k, 0) + (int(v) if a == "say" else float(v))
        u = durum["guncelleme"] = i + 1
        if Z is not None:
            if Z.topluyor(u):
                b = time.monotonic()
                L.append(teshis_satirlari(M.jax.device_get({k: R[k] for k in ("obs", "x", "h", "F", "iht", "bitti", "olum")}), r, u, B))
                if len(L) == B["TESHIS"]:
                    s, L = teshis_coz(L, B, M.A["N"]), []
                    j = Z.teshis(u, s)
                    g = Z.d["gunluk"][-1] if Z.d["gunluk"] else None
                    if g and g["u"] == u:
                        yaz(f"    {u}: teşhis · en güçlü eksik bilgi '{KANAL_ADI[g['kanal']]}' (z {tr(g['z'], 1)}) → {g['sonuc']}")
                    if j is not None:
                        S = kanal_ac(M, S, r, j, True); durum["islem"].append([u, "aç", j])
                durum["teshis_sn"] = round(durum["teshis_sn"] + time.monotonic() - b, 2)
            elif Z.sinav_zamani(u):
                h = oz_sinav(M, S, r, u, Z.d["deneme"], B)
                durum["sinav"] = dict(gecis=durum["sinav"]["gecis"] + h.pop("gecis"), sn=round(durum["sinav"]["sn"] + h.pop("sn"), 1))
                j, tut = Z.sinav(u, h)
                if tut is not None:
                    S = deneme_bitir(M, S, j, tut); durum["islem"].append([u, "tut" if tut else "geri al", j])
                yaz(f"    {u}: sınav · '{KANAL_ADI[j]}' açık {h['yasam_acik']:.0f}, kapalı {h['yasam_kapali']:.0f} adım (z {tr(h['z'], 1)}) → {Z.d['gunluk'][-1]['sonuc']}")
            durum["buyume"] = Z.d
        for g_, is_, j in takvim or ():
            if g_ == u:
                S = kanal_ac(M, S, r, j, True) if is_ == "aç" else deneme_bitir(M, S, j, is_ == "tut")
                durum["islem"].append([u, is_, j])
        if u in plan["NOKTALAR"]:                             # ağırlık paketi devam kaydından önce yazılır: devam kaydı varsa paket de vardır
            klasor.yaz(ag_dosyasi(D, ad, r, u), ag_paketi_r(M, S, dict(kol=ad, akis=r, guncelleme=u)))
        if u % plan["KAYIT"] == 0 or u == plan["GUNCELLEME"]:
            klasor.yaz(adlar[u // plan["KAYIT"] % 2], devam_paketi(M, S, L, dict(bilgi, **durum, adam_bas=adam_bas)))
            kanca(f"guncelleme/{r}/{ad}/{u}")
    if agac_ozeti(S["bellek"]) != agac_ozeti(K["bellek"]):
        raise DersHatasi("Salt okunur 64 yuva eğitimde değişti.")
    if int(S["adam"]["t"]) != adam_bas + plan["GUNCELLEME"] * adim or durum["say"]["gecis"] != M.A["N"] * M.A["T"] * plan["GUNCELLEME"]:
        raise DersHatasi("Adam veya geçiş sayacı plandakiyle uyuşmuyor.")
    par = numpyye(M, S["par"])
    ag = {}
    for g in plan["NOKTALAR"]:
        m = ag_ac((klasor.yol / ag_dosyasi(D, ad, r, g)).read_bytes(), S["par"])[1]
        ag[str(g)] = dict(agirlik=m["agirlik"], acik=m["acik"], denemede=m["denemede"], parametre=m["parametre"])
    if ag[str(plan["GUNCELLEME"])]["agirlik"] != agirlik_id(par):
        raise BozukKayit("Son ağırlık paketi eğitim sonu ağırlığıyla aynı değil.")
    return dict(akis=r, kol=ad, guncelleme=durum["guncelleme"], adam=int(S["adam"]["t"]), say=durum["say"], kes=durum["kes"], seri=durum["seri"], baslangic=durum["baslangic"], islem=durum["islem"], buyume=durum["buyume"], takvim=takvim, sinav=durum["sinav"], teshis_sn=durum["teshis_sn"], kapali_yasam=durum["kapali_yasam"], agirlik=ag, yapi=yapi_ozeti(S),
                yuva_ozeti=agac_ozeti(K["bellek"]), eski_fark=float(np.sqrt(sum(np.square(par[k].astype(float) - np.asarray(K["par"][k], float)).sum() for k in K["par"]))), kanal_normu={KANAL_ADI[j]: float(np.sqrt(np.square(par["yer_v"][j].astype(float)).sum())) for j in range(len(KANALLAR)) if np.asarray(S["acik"])[j]},
                guncelleme_sn=float(np.median(durum["sure"])), toplam_sn=round(sum(durum["sure"]), 1))


def ag_dosyasi(D, ad, r, g):
    return D.dosya(f"ag_{ad}_{r}_{g}").replace(".json", ".npz")


# ═════════════ 11 · Değerlendirme: öğrenme yok, ek sinyal yok ═════════════
PANEL_ALAN = ("uzunluk", "odul", "getiri", "iyilik", "icme", "yeme", "ilk_icme", "icme_oyun", "top_ilk", "yeni_kriz", "dusuk_su", "susuz", "dusuk_besin", "dusuk_enerji", "hasar", "olum", "sure", "lav", "olum_susuz", "bitmedi")
ONDALIK = dict(odul=3, getiri=5, iyilik=4, hasar=4)
CURUTME = ("Okapali", "Okarisik")          # O'nun son hâli: açık kanalları kapalı / komşu dünyanın hatırasıyla


def panel_anahtari(M, x):
    return M.jax.random.fold_in(anahtar(M, x["amac"], x["akis"]), x["parti"])


def parti_r(M, par, bellek, acik, x):
    e = M.jax.device_get(M.olc_r(par, bellek, M.jnp.asarray(np.isin(np.arange(len(KANALLAR)), acik).astype(np.float32)), panel_anahtari(M, x), M.jnp.asarray(ORTAM_SU[x["ortam"]], M.jnp.int32), M.jnp.asarray(bool(x.get("kaydir")))))
    ham = {q: (np.round(np.asarray(e[q], float), ONDALIK[q]) if q in ONDALIK else np.asarray(e[q]).astype(int)).tolist() for q in PANEL_ALAN}
    n = len(ham["uzunluk"])
    ham["dunya_no"] = [x["parti"] * n + i for i in range(n)]
    b = np.asarray(e["basarim"])
    ham["basarim_bit"] = (b.astype(np.int64) << np.arange(b.shape[1])).sum(1).tolist()
    if int(np.sum(e["konum_hatasi"])):
        raise DersHatasi(f"Ölçümde konum ayrıştı. Panel {x}, ilk sıra {np.flatnonzero(e['konum_hatasi'])[0]}.")
    return ham


def panel_isleri(ad, r, g, plan):
    """g: güncelleme sayısı; F için 0. Aynı akışta bütün kollar ve F aynı dünyaları oynar."""
    return [dict(ad=f"olcum_{ad}_{g}_{r}_{o}_{q}", amac=f"panel-{o}", akis=r, parti=q, ortam=o, kaydir=ad == "Okarisik") for o in ORTAMLAR for q in range(plan["PARTI"])]


def panel_denetle(h, n, ad, ortam, parti):
    kotu = sorted({*PANEL_ALAN, "dunya_no", "basarim_bit"} ^ set(h)) or [k for k, v in h.items() if len(v) != n or not np.isfinite(np.asarray(v, float)).all()]
    if not kotu:
        d = {k: np.array(v) for k, v in h.items()}
        kotu = [k for k, m in (("uzunluk", d["uzunluk"] >= 1), ("bölüm sonu", d["olum"] + d["sure"] + d["bitmedi"] == 1), ("dünya sırası", d["dunya_no"] == np.arange(parti * n, (parti + 1) * n)),
                               ("içme başarımı", (d["icme_oyun"] > 0) == ((d["basarim_bit"] >> BASARIMLAR.index("su içme")) & 1 == 1)), ("olay zamanı", (d["top_ilk"] <= d["uzunluk"]) & (d["ilk_icme"] <= d["uzunluk"]) & (d["top_ilk"] != 0) & (d["ilk_icme"] != 0)),
                               ("toparlanma içmesiz olmaz", (ortam == "A") | (d["top_ilk"] < 0) | ((d["ilk_icme"] > 0) & (d["ilk_icme"] <= d["top_ilk"]))), ("ölüm geçişi toparlanma sayılmaz", ~((d["olum"] == 1) & (d["top_ilk"] == d["uzunluk"]))),
                               ("yeni kriz toparlanmadan sonra", (d["yeni_kriz"] < 0) | ((d["top_ilk"] > 0) & (d["yeni_kriz"] > d["top_ilk"]))), ("w", (d["iyilik"] >= 0) & (d["iyilik"] <= d["uzunluk"] + 1e-3))) if not np.all(m)]
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")


def birlestir(*h):
    return {k: sum((list(x[k]) for x in h), []) for k in h[0]}


# ═════════════ 12 · Ön kontrol: gerçek çekirdekte ═════════════
def ozgun_cekirdek_denetimi(M, K):
    """3. dersin kendi oyun durumunda tek gerçek güncelleme: değişmemiş özgün çekirdek (blok_iz) ile bütün ekleri kapalı blok_r. Ayrı derlendikleri için ağırlıkta TOL geçerlidir."""
    y, t = [], dict(gama=M.A["GAMMA"], pay=0., karma=False, su=9)
    for i in range(3):
        k = M.jax.random.fold_in(anahtar(M, "prova-ppo", 0), i)
        S0 = dict(K, anahtar=k)
        bos = akis_baslat(M, K, 0, t, "prova")
        S1, _, R1 = M.blok_iz(S0)
        S2, _, R2 = M.blok_r(dict(bos, dunya=K["dunya"], obs=K["obs"], gecici=K["gecici"], bol=K["bol"], anahtar=k), egitim_ayi(M, t, True))
        ayri = int((np.asarray(R1["a"]) != np.asarray(R2["a"])).any(0).sum())
        if ayri > EYLEM_SAPMA:
            raise DersHatasi(f"Özgün çekirdek ile ekleri kapalı güncelleme {ayri} dünyada farklı eylem seçti. Tolerans büyütülmedi.")
        if ayri:
            y.append(dict(anahtar=i, ayrilan_dunya=ayri)); continue
        sade = lambda S: dict(par={q: S["par"][q] for q in K["par"]}, m={q: S["adam"]["m"][q] for q in K["par"]}, v={q: S["adam"]["v"][q] for q in K["par"]}, t=S["adam"]["t"], **{q: S[q] for q in ("bellek", "dunya", "obs", "gecici", "bol", "anahtar")})
        tam, fark = agac_farki(numpyye(M, sade(S1)), numpyye(M, sade(S2)))
        if not tam or fark > TOL or any(np.asarray(S2["par"][q]).any() for q in YER_PAR):
            raise DersHatasi(f"Ekleri kapalı güncelleme, özgün PPO güncellemesiyle aynı değil (ayrık durum aynı: {tam}, en büyük fark {fark:.1e}).")
        return y + [dict(anahtar=i, ayrilan_dunya=0, en_buyuk_fark=fark)]
    raise DersHatasi("Üç anahtarda da en az bir eylem ayrıldı; özgün çekirdekle karşılaştırma yapılamadı.")


def yapi_sinamalari(M, K, s):
    """Zihin haritası, açılış, geri alma, kapı, ödeme ve GAE kuralları; kurulu gerçek JAX ve Craftax ile."""
    jnp, n, T_ = M.jnp, M.A["N"], M.A["T"]
    iz, F = M.jax.device_get(M.harita_izle(K["par"], K["bellek"], anahtar(M, "prova-harita", 0), 4 * T_))
    s(f"kendi adım sayması: {int(iz['adim'])} adımda konum hatası 0, görülen karelerde harita hatası 0", int(iz["konum"]) == 0 and int(iz["gorus"]) == 0 and int(iz["yer"]) > 0)
    s("hatırlanan yerler sonlu ve boş kanal sıfır", np.isfinite(F).all() and not F[..., 0][F[..., 0] < .5].any() and np.abs(F[..., 1:3]).max() < 1)
    t = KOL_TANIM["O"]
    S, ay = akis_baslat(M, K, 0, t, "prova"), egitim_ayi(M, t)
    su = np.rint(np.asarray(S["obs"])[:, IHTIYAC.start + 2] * 10).astype(int)
    s("karma doğum: su yalnız 9 veya 3; öteki ihtiyaçlar 9", set(su.tolist()) <= {3, 9} and (ihtiyaclar(S["obs"])[:, [0, 1, 3]] == 9).all())
    S1, o1, R1 = M.blok_r(S, ay)
    M.KARARLI = agirlik_id(numpyye(M, S1["par"])) == agirlik_id(numpyye(M, M.blok_r(S, ay)[0]["par"]))
    r = {k: np.asarray(v) for k, v in M.jax.device_get(R1).items()}
    s("ihtiyaç payı = 0,02·w(s′), ölümde 0; ham ödül ayrı", np.abs(r["ek"] - t["pay"] * r["iyilik"]).max() <= 1e-7 and not r["ek"][r["olum"]].any() and np.abs(r["iht"].min(-1) / 9. * ~r["olum"] - r["iyilik"]).max() <= 1e-6)
    s("GAE bağımsız hesapla aynı", np.abs(gae_bagimsiz(dict(r, odul=r["odul"] + r["ek"]), r["v_uc"], t["gama"], M.A["LAM"]) - r["av"]).max() <= AV_TOL)
    A_ = kanal_ac(M, S1, 0, 0, True)
    o, gc, F, bir = S1["obs"], S1["gecici"], M.yakin(S1["harita"]), jnp.ones((n, len(KANALLAR)), jnp.float32)
    l0, l1 = [np.asarray(M.karar(q["par"], K["bellek"], o, gc, F, bir * q["acik"][None])["logit"]) for q in (S1, A_)]
    s("kanal açılışı davranışı birebir korur (logit farkı 0)", np.array_equal(l0, l1) and float(A_["acik"].sum()) == 1)
    S2, _, _ = M.blok_r(A_, ay)
    F2, kp = M.yakin(S2["harita"]), M.kapilar(S2["acik"], S2["deneme"], S2["mas"])
    l2, l3 = [np.asarray(M.karar(S2["par"], K["bellek"], S2["obs"], S2["gecici"], F2, q)["logit"]) for q in (kp, bir * 0)]
    m = np.asarray(S2["mas"]); gorulen = np.asarray(F2)[:, 0, 0] > 0
    s("yazı-turası gelmeyen yaşamda kanal tam kapalı", np.array_equal(l2[~m], l3[~m]) and ((l2 != l3).any(1)[m & gorulen].all()))
    G = deneme_bitir(M, S2, 0, False)
    l4 = np.asarray(M.karar(G["par"], K["bellek"], S2["obs"], S2["gecici"], F2, bir * G["acik"][None])["logit"])
    s("geri alma: ağ kanalsız yapıya tam döner", np.array_equal(l3, l4) and not any(np.asarray(x[k]).any() for k in YER_PAR for x in (G["par"], G["adam"]["m"], G["adam"]["v"])) and not float(G["acik"].sum() + G["deneme"].sum()))
    b = dict(is_="prova")
    B = dict(M.PLAN["BUYUME"], UFUK=min(M.PLAN["BUYUME"]["UFUK"], T_ // 2))
    L = [teshis_satirlari(r, 0, 1, B)]
    Sb, Lb, _ = devam_ac(M, devam_paketi(M, S2, L, dict(b, guncelleme=2, seri=[0, 0], adam_bas=int(K["adam"]["t"]))), K, b)
    x, y = [M.blok_r(q, ay)[0] for q in (S2, Sb)]
    s("devam kaydından sürdürme aynı sonucu verir", ayni_durum(M.KARARLI, numpyye(M, x), numpyye(M, y)) and all(np.array_equal(L[0][k], Lb[0][k]) for k in L[0]))
    s("64 yuva değişmedi, Adam sayacı 8 arttı", agac_ozeti(S1["bellek"]) == agac_ozeti(K["bellek"]) and int(S1["adam"]["t"]) == int(K["adam"]["t"]) + M.A["MINI"] * M.A["GECIS"])
    return S2, ay


def on_kontrol(M, K, kaynak, gpu):
    R, b0, plan, s = {}, time.monotonic(), M.PLAN, Sina()
    if gpu and not any(q in str(K["par"]["orta_w"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Ağırlıklar GPU'da değil. CPU'ya sessizce geçilmedi.")
    R["resmi"], _ = resmi_tekrar(M, K, kaynak)
    yaz("  3. ders resmî dünyaları: " + " · ".join(f"{k} ödül {tr(v['odul'])}, yaşam {tr(v['yasam'], 1)}, {v['odul_yasam_ayni']}/{v['dunya']} dünya aynı" for k, v in R["resmi"].items()))
    b = time.monotonic()
    R["ozgun"] = ozgun_cekirdek_denetimi(M, K)
    S, ay = yapi_sinamalari(M, K, s)
    R["ppo_sn"], sure = round(time.monotonic() - b, 1), []
    for _ in range(3):
        b = time.monotonic(); S, q, _r = M.blok_r(S, ay); M.jax.device_get(q["sonlu"]); sure.append(time.monotonic() - b)
    x = dict(amac="prova", akis=0, parti=1, ortam="A")
    b = time.monotonic(); parti_r(M, S["par"], K["bellek"], [], x); derleme = time.monotonic() - b
    b = time.monotonic(); parti_r(M, S["par"], K["bellek"], [], dict(x, parti=2)); parti = time.monotonic() - b
    gu, k, a = float(np.median(sure)), len(plan["KOLLAR"]), plan["AKIS"]
    olcum = a * 2 * plan["PARTI"] * (1 + k * len(plan["NOKTALAR"]) + len(CURUTME) * len(plan["SONUC"]))
    R.update(sinamalar=s.gecen, aygit_birebir_yineliyor=bool(M.KARARLI), guncelleme_sn=round(gu, 3), parti_sn=round(parti, 2), derleme_olcum_sn=round(derleme, 1), vram=vram(M.jax), ana_bellek=ana_bellek(), sure_sn=round(time.monotonic() - b0, 1),
             gecis=dict(egitim=a * k * plan["GUNCELLEME"] * M.A["N"] * M.A["T"], olcum_bolumu=olcum * M.A["OLC_P"]),
             tahmini_dakika=dict(egitim=round(a * k * plan["GUNCELLEME"] * gu * 1.1 / 60, 1), degerlendirme=round(olcum * parti * 1.4 / 60, 1), teshis_ve_sinav=round(a * (8 * plan["BUYUME"]["SINAV_PARTI"] / 2 * parti * 1.4 + 60) / 60, 1), rapor=2),
             tahmini_depolama_mb=round(a * k * (len(plan["NOKTALAR"]) * .45 + 2 * 1.6) + a * 40 + olcum * M.A["OLC_P"] * 1.3e-4 + 3, 0))
    kaynak.denetle()
    yaz(f"Ön kontrol GEÇTİ · {len(s.gecen)} çekirdek sınaması · {R['sure_sn']:.0f} sn (derleme dahil) · güncelleme {gu:.2f} sn · {M.A['OLC_P']} dünya {parti:.1f} sn · VRAM {R['vram']}")
    yaz(f"Tahmini kalan süre ≈ {sum(R['tahmini_dakika'].values()):.0f} dk {R['tahmini_dakika']} · eğitim geçişi {R['gecis']['egitim']:,} · depolama ≈ {R['tahmini_depolama_mb']:.0f} MB")
    return R


# ═════════════ 13 · Yürütme: iş başına bir doğrulanmış kayıt ═════════════
RAPOR_DOSYALARI = (f"{DERS}.json", f"{DERS}.md", "ortam.json", "akis_tablosu.csv", "dunya_kayitlari.csv", "karar_gunlugu.csv")
KOD_DOSYASI = "Dibekgoz_006B_Ders4J_REV2_1_T4.py"
IS_ON = ("dunyalar", "egitim_", "olcum_")


def isler_sirasi(plan):
    y = ["dunyalar"]
    for r in range(1, plan["AKIS"] + 1):
        y += [x["ad"] for x in panel_isleri("F", r, 0, plan)]
        for k in plan["KOLLAR"]:
            y += [f"egitim_{k}_{r}"] + [x["ad"] for g in plan["NOKTALAR"] for x in panel_isleri(k, r, g, plan)]
            if k == "O":
                y += [x["ad"] for g in plan["SONUC"] for c in CURUTME for x in panel_isleri(c, r, g, plan)]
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
    """Ölçüm panelleri, sınav, eğitim başlangıcı, ön kontrol ve 3. dersin resmî dünyaları birbirinden ayrık mı? Eğitimde sonradan doğanlar ayrı kök anahtardan türer; listede yoktur."""
    jax, g, gor, n = M.jax, {}, {}, M.A["OLC_P"]

    def ekle_(ad, v):
        for q in v:
            if q in gor:
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gor[q]}. Deney durduruldu.")
            gor[q] = ad
        g[ad] = dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest())
    har = lambda k, n: dunya_kimlikleri(M.dogum_haritasi(k, n))
    for r in range(1, plan["AKIS"] + 1):
        for x in panel_isleri("F", r, 0, plan):
            ekle_(f"panel/{r}/{x['ortam']}/{x['parti']}", har(jax.random.split(panel_anahtari(M, x))[0], n))
        for o in ORTAMLAR:                                     # ilk olası sınavın doğumları
            u = plan["BUYUME"]["TESHIS"] + plan["BUYUME"]["DENEME"]
            for q in range(plan["BUYUME"]["SINAV_PARTI"]):
                ekle_(f"sınav/{r}/{o}/{u}/{q}", har(jax.random.split(jax.random.fold_in(jax.random.fold_in(anahtar(M, f"sinav-{o}", r), u), q))[0], n))
        ekle_(f"egitim/{r}", har(jax.random.split(anahtar(M, "egitim", r), 3)[0], M.A["N"]))
    for ad, no in OLCUM_SETLERI.items():
        ekle_(f"resmi/{ad}", har(jax.random.split(jax.random.PRNGKey(no))[0], M.A["OLC_N"]))
    return dict(ozet=g, dunya=sum(v["n"] for v in g.values()), cakisma=0)


def deney_yurut(kok, A, plan, kaynak_bek, *, yaz_kok=None, gpu_sart=True, zorla=False, kanca=None, motor=None):
    """Bütün akış. kok: kaynakların klasörü (salt okunur). yaz_kok: Ders4J_REV2_1 klasörünün açılacağı yer. kanca ve motor yalnız testlerde verilir."""
    kanca = kanca or (lambda ad: None)
    ETKIN_KIP[0] = "pilot" if plan["KIP"] == "prova" else plan["KIP"]
    kaynak = Kaynak(kok, kaynak_bek, A)
    yaz(f"Kaynak doğrulandı · {OGRENCI} · Adam {kaynak.olcu['adam']} · {len(kaynak.iz) + len(kaynak.eski_iz)} dosya izleniyor · yalnız okunur")
    deney, yapi = kimlik_kur(A, plan, kaynak_bek)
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
        yaz(f"▶ Ön kontrol · kip: {plan['KIP']} · kollar: F, {', '.join(plan['KOLLAR'])}")
        prova = on_kontrol(M, K, kaynak, gpu_sart)
        kanca("prova")
        if plan["KIP"] == "prova":
            yaz("Kip 'prova': hiçbir klasöre yazılmadı, eğitim başlatılmadı.")
            return None
        klasor.oturum_ac(zorla)
        if (klasor.yol / "yapilandirma.json").is_file():
            if klasor.json_oku("yapilandirma.json") != yapi:
                raise Cakisma("Deney klasöründeki protokol bu kodunkiyle aynı değil.")
        else:
            klasor.json_yaz("yapilandirma.json", yapi)         # Karar sözleşmesi, eşikler ve anahtarlar ilk sonuçtan önce mühürlenir.
        D = Isler(klasor, ortam)
        if not (klasor.yol / D.dosya("on_kontrol")).is_file():
            klasor.json_yaz(D.dosya("on_kontrol"), json.loads(json.dumps(dict(prova, ortam=ortam))))
        return _kosu(M, K, kaynak, klasor, yapi, D, kanca)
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
    """Kayıtlı ağırlık ve yapı; eğitim kaydındaki kimlikle aynı olmalıdır."""
    y, p = D.oku(f"egitim_{k}_{r}"), klasor.yol / ag_dosyasi(D, k, r, g)
    if y is None or not p.is_file():
        return None
    try:
        par, m = ag_ac(p.read_bytes(), {q: v for q, v in M.sablon_r()["par"].items()})
        return (par, m["agirlik"], m["acik"]) if m["agirlik"] == y["agirlik"][str(g)]["agirlik"] and m["acik"] == y["agirlik"][str(g)]["acik"] else None
    except BozukKayit:
        return None


def _kosu(M, K, kaynak, klasor, yapi, D, kanca):
    plan, bas, jnp = yapi["plan"], time.monotonic(), M.jnp
    sira = isler_sirasi(plan)
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum']} · kayıtlı iş {sum((klasor.yol / D.dosya(a)).is_file() for a in sira)}/{len(sira)}")

    def olc_(x, par, acik, kim):
        def f():
            h = parti_r(M, par, K["bellek"], acik, x)
            panel_denetle(h, M.A["OLC_P"], x["ad"], x["ortam"], x["parti"])
            kanca(f"olcum/{x['ad']}")
            return dict(agirlik=kim, acik=list(acik), panel=h)
        return D.yap(x["ad"], f)
    d = D.yap("dunyalar", lambda: dunyalari_denetle(M, plan))
    yaz(f"  Dünya çakışması yok: {d['dunya']} harita")
    Fp = dict(K["par"], **{q: M.sablon_r()["par"][q] for q in YER_PAR})
    Fp = {q: (v if q not in YER_PAR else jnp.zeros(v.shape, jnp.float32)) for q, v in Fp.items()}
    for r in range(1, plan["AKIS"] + 1):
        kaynak.denetle()
        yaz(f"\n▶ Akış {r}/{plan['AKIS']} · geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM {vram(M.jax)}")
        f = {o: birlestir(*(olc_(x, Fp, [], yapi["kaynak"]["agirlik"])["panel"] for x in panel_isleri("F", r, 0, plan) if x["ortam"] == o)) for o in ORTAMLAR}
        for k in plan["KOLLAR"]:
            takvim = es_takvim(takvim_cikar(D.oku(f"egitim_O_{r}")["buyume"]["gunluk"]), r) if KOL_TANIM[k]["buyume"] == "es" else None
            if any(ag_oku(M, klasor, D, k, r, g) is None for g in plan["NOKTALAR"]):
                yaz(f"  {k} · {KOL_TANIM[k]['ad']}")
                y = kol_egit(M, K, klasor, r, k, takvim, dict(deney=klasor.yol.name, deneme=D.v["deneme"]), D, kanca)
                v = D.oku(f"egitim_{k}_{r}")
                if v is not None and v["agirlik"] != y["agirlik"]:
                    raise BozukKayit(f"egitim_{k}_{r}: yeniden kurulan ağırlık kayıtla aynı değil.")
                D.yap(f"egitim_{k}_{r}", lambda: y)
                kanca(f"egitildi/{k}/{r}")
            son = {}
            for g in plan["NOKTALAR"]:
                par, kim, acik = ag_oku(M, klasor, D, k, r, g)
                par = {a: jnp.asarray(v) for a, v in par.items()}
                son[g] = {o: birlestir(*(olc_(x, par, acik, kim)["panel"] for x in panel_isleri(k, r, g, plan) if x["ortam"] == o)) for o in ORTAMLAR}
                if k == "O" and g in plan["SONUC"]:
                    for c in CURUTME:
                        for x in panel_isleri(c, r, g, plan):
                            olc_(x, par, [] if c == "Okapali" else acik, kim)
            fk = lambda g, o, a: np.mean(son[g][o][a]) - np.mean(f[o][a])
            yaz(f"  {k} · yaşam−F: " + ", ".join(f"{g}: A {fk(g, 'A', 'uzunluk'):+.0f} B {fk(g, 'B', 'uzunluk'):+.0f}" for g in son) + f" · A ödül−F: {fk(max(son), 'A', 'odul'):+.2f}")
    kaynak.denetle()
    D.v.update(vram=vram(M.jax), ana_bellek=ana_bellek(), kosu_sn=round(D.v.get("kosu_sn", 0) + time.monotonic() - bas, 1))
    D.kaydet()
    yaz("\n▶ Karar ve rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v["deneme"], kanca)


# ═════════════ 14 · İstatistik ve karar ═════════════
OLCU_ADI = dict(uzunluk="yaşam (adım)", odul="oyun ödülü", getiri="indirimli ödül (0,99)", w_ort="ortalama en düşük ihtiyaç", icme="su içme", toparlanma="128 adımda toparlanma", icme128="128 adımda ilk içiş", susuz_payi="susuz geçen adım", olum_susuz="susuzken ölüm")
YUZDE = ("toparlanma", "icme128", "susuz_payi", "olum_susuz")


def olculer(h):
    """Dünya başına değerler. İçmeyen ve toparlanamayan dünyalar paydada 0 olarak kalır."""
    d = {k: np.array(v, float) for k, v in h.items()}
    y = dict(uzunluk=d["uzunluk"], odul=d["odul"], getiri=d["getiri"], w_ort=d["iyilik"] / d["uzunluk"], icme=d["icme"], toparlanma=((d["top_ilk"] > 0) & (d["top_ilk"] <= PENCERE)).astype(float), icme128=((d["icme_oyun"] > 0) & (d["icme_oyun"] <= PENCERE)).astype(float), susuz_payi=d["susuz"] / d["uzunluk"], olum_susuz=d["olum_susuz"])
    b = (np.array(h["basarim_bit"])[:, None] >> np.arange(BASARIM_SAYISI)) & 1
    return dict(y, **{f"beceri/{a}": b[:, i].astype(float) for i, a in enumerate(BASARIMLAR)})


def fark_ozeti(D, boot, duzey=1 - .05 / len(IDDIALAR)):
    """D: eşli dünya farkı [akış, dünya]. Dünya belirsizliği (akışlar sabit) ile akış + dünya belirsizliği ayrı verilir."""
    D = np.asarray(D, np.float64)
    if D.ndim != 2 or not D.size or not np.isfinite(D).all():
        raise BozukKayit("Eşli fark boş, eksik veya sonlu değil. Hüküm verilmedi.")
    r, n = D.shape
    tek, sh = D.mean(1), D.std(1, ddof=1) / np.sqrt(n) if n > 1 else np.zeros(r)
    ort, g = float(tek.mean()), np.random.default_rng([ANALIZ_TOHUMU, r, n])
    O = np.empty(boot)
    for i in range(boot):
        a = g.integers(r, size=r)
        O[i] = np.mean([D[q][g.integers(n, size=n)].mean() for q in a])
    dun, k = 1.959964 * float(np.sqrt(np.square(sh).sum())) / r, 50 * (1 - duzey)
    y = dict(akis_sayisi=r, n=r * n, ortalama=ort, akis=[float(v) for v in tek], akis95=[[float(v - 1.959964 * s), float(v + 1.959964 * s)] for v, s in zip(tek, sh)], dunya95=[ort - dun, ort + dun], iki95=[float(v) for v in np.percentile(O, [2.5, 97.5])], ikik=[float(v) for v in np.percentile(O, [k, 100 - k])], tk=None, biri_cikinca=[])
    if r > 2:
        s, t = float(np.std(tek, ddof=1) / np.sqrt(r)), t_kritik(r - 1, duzey)
        y.update(tk=[ort - t * s, ort + t * s], biri_cikinca=[float((tek.sum() - v) / (r - 1)) for v in tek])
    return y


def yon(o):
    """Pilot: bir ortamdaki yön."""
    a, b = o["akis"], o["akis95"]
    if any(q[0] > 0 for q in b) and any(q[1] < 0 for q in b):
        return "ÇELİŞKİLİ"
    if min(a) > 0 and o["dunya95"][0] > 0:
        return "OLUMLU YÖN"
    if max(a) < 0 and o["dunya95"][1] < 0:
        return "OLUMSUZ YÖN"
    return "BELİRSİZ"


def destek(o):
    """Doğrulama: bir ortamdaki hüküm."""
    if o["tk"] is None:
        return "BELİRSİZ"
    if o["ikik"][0] > 0 and o["tk"][0] > 0 and min(o["biri_cikinca"]) > 0:
        return "DESTEK"
    return "TERS" if o["ikik"][1] < 0 and o["tk"][1] < 0 else "BELİRSİZ"


def birles(v):
    """Bir iddia için iki ortam birlikte gerekir."""
    v = list(v)
    return v[0] if len(set(v)) == 1 else "ÇELİŞKİLİ" if "ÇELİŞKİLİ" in v or {"OLUMLU YÖN", "OLUMSUZ YÖN"} <= set(v) or {"DESTEK", "TERS"} <= set(v) else "BELİRSİZ"


def zarar_durumu(o, sinir):
    """Boş alan ile ölçülmüş zarar yokluğu ayrıdır."""
    if o is None:
        return "ölçülmedi"
    return "sınır içinde" if o["iki95"][0] > sinir else "ZARAR" if o["iki95"][1] < sinir else "belirsiz"


def dusen_beceriler(X, F):
    """X, F: beceri → (sayı, n). F'de ≥ BECERI_TABAN olup en az BECERI_DUSUS puan düşenler. Tam sayı hesabı: eşik eşitliği sayılır."""
    return [a for a in F if 100 * F[a][0] >= BECERI_TABAN * F[a][1] and 100 * (F[a][0] * X[a][1] - X[a][0] * F[a][1]) >= BECERI_DUSUS * F[a][1] * X[a][1]]


def dort_hucre(x, f):
    """B'de 128 adımda toparlanma: aynı dünyalarda F ve aday."""
    a, b = np.asarray(x) > 0, np.asarray(f) > 0
    return dict(ikisi=int((a & b).sum()), yalniz_F=int((~a & b).sum()), yalniz_aday=int((a & ~b).sum()), hicbiri=int((~a & ~b).sum()))


def bolum_sonu(h):
    d = {k: np.array(v) for k, v in h.items()}
    ic, top = d["ilk_icme"] > 0, d["top_ilk"] > 0
    k64 = top & (d["yeni_kriz"] > 0) & (d["yeni_kriz"] - d["top_ilk"] <= 64)
    return dict(n=len(ic), icen=int(ic.sum()), hic_icmeyen=int((~ic).sum()), icip_toparlanan=int((ic & top).sum()), icip_toparlanamayan=int((ic & ~top).sum()), yeni_kriz=int((d["yeni_kriz"] > 0).sum()), yeni_kriz_64=int(k64.sum()), olum=int(d["olum"].sum()), sure_dolumu=int(d["sure"].sum()), olcum_siniri=int(d["bitmedi"].sum()), susuz_olum=int(d["olum_susuz"].sum()), lav=int(d["lav"].sum()))


def ilk_kopan(buyume, E):
    """Öz büyüme zincirinde ilk kopan halka; yoksa None."""
    G = [b["gunluk"] for b in buyume]
    if not all(any(g["karar"] == "teşhis" and g["sonuc"] == "dene" for g in v) for v in G):
        return "teşhis: en az bir akışta hiçbir kanal eşiği geçmedi"
    if not all(any(g["karar"] == "sınav" for g in v) for v in G):
        return "deneme: en az bir akışta sınav yapılamadı"
    if not all(b["acik"] for b in buyume):
        return "sınav: en az bir akışta açılan kanal geri alındı"
    return None if E in ("OLUMLU YÖN", "DESTEK") else "yaşam: kanal tutuldu ama yaşam kazancı eş kontrolden ayrılmadı"


def karar_kur(T, dusen, buyume, kip):
    """T[ortam]['X−Y'][ölçü] → fark özeti. Yöntem üstünlüğü, zarar ve özerklik ayrı alanlardır."""
    f = yon if kip != "dogrulama" else destek
    y = {k: {o: f(T[o][f"{a}−{b}"]["uzunluk"]) for o in ORTAMLAR} for k, (a, b, _) in IDDIALAR.items()}
    top = {k: birles(v.values()) for k, v in y.items()}
    secti = bool(buyume) and all(b["acik"] for b in buyume)
    if not secti:
        top["OZ_KAZANC"] = top["OZ_ICERIK"] = "KARAR YOK"
    zarar = {k: {s: zarar_durumu(T[o].get(f"{k}−F", {}).get(m), v) for s, (o, m, v) in SINIRLAR.items()} for k in ("U", "S", "O")}
    iyi = ("OLUMLU YÖN", "DESTEK")
    oz = top["OZ_KAZANC"] in iyi and top["OZ_ICERIK"] in iyi
    z = [s for s, v in zarar["O"].items() if v != "sınır içinde"]
    h = ("ÖZ BÜYÜME: " + ("KARAR YOK" if not secti else "OLUMLU" if oz else "GÖSTERİLEMEDİ")) + (" · F'ye göre zarar ölçüldü" if "ZARAR" in zarar["O"].values() else " · F'ye göre zarar belirsiz: " + ", ".join(z) if z else " · F'ye göre sınırlar içinde") + (" · düşen beceri var" if any(dusen[o]["O"] for o in ORTAMLAR) else "")
    return dict(hukum=h, iddia=top, ortam=y, zarar=zarar, ilk_kopan=ilk_kopan(buyume, top["OZ_ICERIK"]), tur="yön (pilot)" if kip != "dogrulama" else "hüküm (doğrulama)")


# ═════════════ 15 · Kayıtların denetimi ve rapor ═════════════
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
        for x in panel_isleri("F", r, 0, plan):
            panel_denetle(y[x["ad"]]["panel"], A["OLC_P"], x["ad"], x["ortam"], x["parti"])
            if y[x["ad"]]["agirlik"] != kay["agirlik"] or y[x["ad"]]["acik"]:
                raise BozukKayit(f"{x['ad']} donmuş kaynağa ait değil. Hüküm verilmedi.")
        E = {k: y[f"egitim_{k}_{r}"] for k in plan["KOLLAR"]}
        for k, e in E.items():
            if (e["akis"], e["kol"], e["guncelleme"], e["adam"], e["say"]["gecis"], len(e["seri"])) != (r, k, plan["GUNCELLEME"], kay["adam"] + plan["GUNCELLEME"] * A["MINI"] * A["GECIS"], A["N"] * A["T"] * plan["GUNCELLEME"], plan["GUNCELLEME"]):
                raise BozukKayit(f"egitim_{k}_{r} sayaçları plandakiyle aynı değil. Hüküm verilmedi.")
            for ad, g in [(k, g) for g in plan["NOKTALAR"]] + [(c, g) for c in CURUTME for g in plan["SONUC"] if k == "O"]:
                for x in panel_isleri(ad, r, g, plan):
                    q, m = y[x["ad"]], e["agirlik"][str(g)]
                    panel_denetle(q["panel"], A["OLC_P"], x["ad"], x["ortam"], x["parti"])
                    if q["agirlik"] != m["agirlik"] or q["acik"] != ([] if ad == "Okapali" else m["acik"]):
                        raise BozukKayit(f"{x['ad']} beklenen ağırlığa veya yapıya ait değil. Hüküm verilmedi.")
        ayni = [json.dumps(E[k]["baslangic"], sort_keys=True) for k in plan["KOLLAR"] if KOL_TANIM[k]["karma"]]
        if len(set(ayni)) != 1 or len({e["yuva_ozeti"] for e in E.values()}) != 1:
            raise BozukKayit(f"{r}. akışın kolları aynı ağırlık, dünya, yuva ve anahtarla başlamamış. Hüküm verilmedi.")
        o, e = takvim_cikar(E["O"]["buyume"]["gunluk"]), E["E"]
        if e["islem"] != es_takvim(o, r) or E["O"]["islem"] != o or {k for _, _, k in e["islem"]} & {k for _, _, k in o} or [q[:2] for q in e["islem"]] != [q[:2] for q in o]:
            raise BozukKayit(f"{r}. akışta eş kontrolün takvimi O'nunkine bağlı değil. Hüküm verilmedi.")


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
        if KOD_OZETI in s and "def teshis_coz(" in s:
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


def sonuc_kur(y, ortam, yapi, deneme, prova):
    plan = yapi["plan"]
    ak, kollar, nok, son = range(1, plan["AKIS"] + 1), plan["KOLLAR"], plan["NOKTALAR"], plan["SONUC"]
    P = {(o, k, g): [birlestir(*(y[f"olcum_{k}_{g}_{r}_{o}_{q}"]["panel"] for q in range(plan["PARTI"]))) for r in ak]
         for o in ORTAMLAR for k in ("F", *kollar, *CURUTME) for g in ([0] if k == "F" else son if k in CURUTME else nok)}
    O = {a: [olculer(h) for h in v] for a, v in P.items()}

    def orta(o, k):                                              # dünya başına, SONUC noktalarının ortalaması
        return [O[o, k, 0][i] if k == "F" else {m: np.mean([O[o, k, g][i][m] for g in son], 0) for m in O[o, k, son[0]][i]} for i in range(plan["AKIS"])]
    Q = {(o, k): orta(o, k) for o in ORTAMLAR for k in ("F", *kollar, *CURUTME)}
    cift = list(dict.fromkeys([(a, b) for a, b, _ in IDDIALAR.values()] + [(k, "F") for k in kollar] + [("O", "S"), ("E", "U"), ("O", "Okapali"), ("O", "Okarisik")] + [(k, "U") for k in kollar if k not in TEMEL_KOLLAR]))
    T = {o: {f"{a}−{b}": {m: fark_ozeti(np.stack([p[m] - q[m] for p, q in zip(Q[o, a], Q[o, b])]), plan["BOOT"] if m in ("uzunluk", "odul", "toparlanma") else 400) for m in OLCU_ADI} for a, b in cift} for o in ORTAMLAR}
    ham = {o: {k: {m: dict(akis=[float(x[m].mean()) for x in Q[o, k]], ortalama=float(np.mean([x[m].mean() for x in Q[o, k]]))) for m in OLCU_ADI} for k in ("F", *kollar, *CURUTME)} for o in ORTAMLAR}
    say = lambda o, k: {b: (int(sum(O[o, k, g][i][f"beceri/{b}"].sum() for g in ([0] if k == "F" else son) for i in range(plan["AKIS"]))), sum(len(O[o, k, g][i]["odul"]) for g in ([0] if k == "F" else son) for i in range(plan["AKIS"]))) for b in BASARIMLAR}
    bec = {o: {k: say(o, k) for k in ("F", *kollar)} for o in ORTAMLAR}
    dusen = {o: {k: dusen_beceriler(bec[o][k], bec[o]["F"]) for k in kollar} for o in ORTAMLAR}
    egri = {o: {k: {str(g): {m: [float((a[m] - f[m]).mean()) for a, f in zip(O[o, k, g], O[o, "F", 0])] for m in ("uzunluk", "odul", "toparlanma")} for g in nok} for k in kollar} for o in ORTAMLAR}
    z = son[-1]
    hucre = {k: [dort_hucre(a["toparlanma"], f["toparlanma"]) for a, f in zip(O["B", k, z], O["B", "F", 0])] for k in kollar}
    sonu = {o: {k: bolum_sonu(birlestir(*P[o, k, 0 if k == "F" else z])) for k in ("F", *kollar)} for o in ORTAMLAR}
    E = {k: [y[f"egitim_{k}_{r}"] for r in ak] for k in kollar}
    egt = {k: dict(gecis=sum(e["say"]["gecis"] for e in v), sinav_gecis=sum(e["sinav"]["gecis"] for e in v), sinav_sn=sum(e["sinav"]["sn"] for e in v), teshis_sn=round(sum(e["teshis_sn"] for e in v), 1), dakika=round(sum(e["toplam_sn"] for e in v) / 60, 1), parametre=[e["yapi"]["parametre"] for e in v], acik=[[KANAL_ADI[j] for j in e["yapi"]["acik"]] for e in v], islem=[[[u, i, KANAL_ADI[j]] for u, i, j in e["islem"]] for e in v], bolum=sum(e["say"]["bolum"] for e in v), kapali_yasam=sum(e["kapali_yasam"] for e in v),
                    kl=float(np.mean([s["kl"] for e in v for s in e["seri"]])), entropi=[float(np.mean([s["entropi"] for s in e["seri"][-32:]])) for e in v], eski_fark=[e["eski_fark"] for e in v], kanal_normu=[e["kanal_normu"] for e in v]) for k, v in E.items()}
    buy = [e["buyume"] for e in E["O"]]
    gun = [dict(q, akis=e["akis"], kanal=KANAL_ADI[q["kanal"]]) for e in E["O"] for q in e["buyume"]["gunluk"]]
    C = dict(sema=SONUC_SEMA, ders=DERS, kip=plan["KIP"], ogrenci=OGRENCI, kod=[KOD_SURUMU, KOD_OZETI], deneme=deneme, ortam=ortam, on_kontrol=prova, kaynak=yapi["kaynak"], plan=plan, kollar=yapi["kollar"], sozlesme=yapi["sozlesme"], ham=ham, fark=T, egri=egri, beceri=bec, dusen_beceri=dusen, dort_hucre=hucre, bolum_sonu=sonu, egitim=egt, gunluk=gun, dunyalar={k: v for k, v in y["dunyalar"].items() if k != "ozet"},
             sayac=dict(egitim=sum(v["gecis"] for v in egt.values()), sinav=sum(v["sinav_gecis"] for v in egt.values()), olcum=int(sum(np.sum(h["uzunluk"]) for v in P.values() for h in v))))
    C["karar"] = karar_kur(T, dusen, buy, plan["KIP"])
    return C, P


deg = lambda m, v: tr(100 * v, 1) if m in YUZDE else tr(v, 1 if m == "uzunluk" else 2)
aral = lambda m, q: "—" if q is None else f"{deg(m, q[0])} … {deg(m, q[1])}"


def rapor_yaz(C):
    s, k, plan, T = [], C["karar"], C["plan"], C["fark"]
    kol_ = ["F", *plan["KOLLAR"]]
    birim = lambda a: OLCU_ADI[a] + (" (%)" if a in YUZDE else "")

    def tablo(bas, satir):
        s.extend(["| " + " | ".join(map(str, bas)) + " |", "|" + "---|" * len(bas)] + ["| " + " | ".join(map(str, x)) + " |" for x in satir] + [""])
    n = C["dunyalar"] and plan["PARTI"] * AYAR["OLC_P"]
    s += ["# Dibekgoz 006B · Ders 4J_REV2_1 · Neye ihtiyacı olduğunu öğrenci bulabilir mi?", "", f"Kip: {C['kip']} · kod {C['kod'][0]} ({C['kod'][1]}) · {plan['AKIS']} akış · akış ve ortam başına {n} eşli dünya · ölçüm noktaları {plan['SONUC']} ortalaması", "", "## 1 · Karar", "", f"**{k['hukum']}** ({k['tur']})", ""]
    tablo(["İddia", "Kıyas", "Sonuç", "A yaşam farkı, akış akış", "A dünya %95", "B yaşam farkı, akış akış", "B dünya %95"], [[t, f"{a}−{b}", k["iddia"][i], *(z for o in ORTAMLAR for z in (" / ".join(deg("uzunluk", v) for v in T[o][f"{a}−{b}"]["uzunluk"]["akis"]), aral("uzunluk", T[o][f"{a}−{b}"]["uzunluk"]["dunya95"])))] for i, (a, b, t) in IDDIALAR.items()])
    tablo(["F'ye göre zarar", *SINIRLAR], [[q, *v.values()] for q, v in k["zarar"].items()])
    s += ["Düşen beceriler (F'de ≥ %20, en az 5 puan): " + " · ".join(f"{o}/{a}: {', '.join(v) or 'yok'}" for o in ORTAMLAR for a, v in C["dusen_beceri"][o].items()) + ".", "", "Öz büyümede ilk kopan halka: " + (k["ilk_kopan"] or "yok") + ".", ""]
    s += ["## 2 · Öğrencinin kendi kararları (O)", ""]
    tablo(["Akış", "Güncelleme", "Karar", "Kanal", "z", "Sonuç"], [[g["akis"], g["u"], g["karar"], g["kanal"], tr(g["z"], 1), g["sonuc"] + (f" ({g['yasam_acik']:.0f} / {g['yasam_kapali']:.0f} adım)" if g["karar"] == "sınav" else "")] for g in C["gunluk"]])
    tablo(["Kol", "Yapısal işlemler", "Son yapı", "Öğrenen sayı"], [[q, " · ".join(", ".join(f"{u}: {i} {j}" for u, i, j in v) or "yok" for v in C["egitim"][q]["islem"]), " · ".join(", ".join(v) or "kanalsız" for v in C["egitim"][q]["acik"]), " · ".join(map(str, C["egitim"][q]["parametre"]))] for q in plan["KOLLAR"]])
    s += ["Teşhis biçimi, kanal listesi ve eşikler elle yazıldı. Öğrencinin verdiği karar: hangi kanal, hangi güncellemede, tut ya da geri al. İhtiyaç payını, ufku ve doğum karmasını araştırmacı seçti.", "", "## 3 · Ölçüler", ""]
    for o in ORTAMLAR:
        tablo([f"{o} · {ORTAM_ADI[o]}", *kol_, *CURUTME], [[birim(a), *(deg(a, C["ham"][o][q][a]["ortalama"]) for q in (*kol_, *CURUTME))] for a in OLCU_ADI])
        tablo([f"{o} · fark", "Yaşam", "akış akış", "akış + dünya %95", "t (akış)", "Ödül", "Ödül akış + dünya %95", *(("Toparlanma", "Toparlanma %95") if o == "B" else ())],
              [[c, deg("uzunluk", q["uzunluk"]["ortalama"]), " / ".join(deg("uzunluk", v) for v in q["uzunluk"]["akis"]), aral("uzunluk", q["uzunluk"]["iki95"]), aral("uzunluk", q["uzunluk"]["tk"]), deg("odul", q["odul"]["ortalama"]), aral("odul", q["odul"]["iki95"]), *((deg("toparlanma", q["toparlanma"]["ortalama"]), aral("toparlanma", q["toparlanma"]["iki95"])) if o == "B" else ())] for c, q in T[o].items()])
    if plan["AKIS"] < 3:
        s += [f"{plan['AKIS']} akışla akışlar arası belirsizlik güvenle hesaplanamaz. Aynı öğrenciden türeyen dünyalar bağımsız eğitim kökeni değildir.", ""]
    s += ["Okapali: O'nun son ağı, açık kanalları kapatılarak. Okarisik: aynı ağ, başka dünyanın hatırasıyla. İkisi de yeniden eğitilmedi; ağın kanala ne kadar yaslandığını gösterir, kanalın eğitim boyunca sağladığı faydayı O−U gösterir.", "", "## 4 · Öğrenme eğrisi (F'den fark, akış ortalaması)", ""]
    for o, a in (("A", "uzunluk"), ("A", "odul"), ("B", "uzunluk"), ("B", "toparlanma")):
        tablo([f"{o} · {birim(a)}", *plan["NOKTALAR"]], [[q, *(deg(a, float(np.mean(v[str(g)][a]))) for g in plan["NOKTALAR"])] for q, v in C["egri"][o].items()])
    tablo(["A · beceri (%)", *kol_], [[b, *(tr(100 * C["beceri"]["A"][q][b][0] / C["beceri"]["A"][q][b][1], 1) for q in kol_)] for b in BASARIMLAR])
    s += [f"## 5 · B'de aynı dünyada kim toparlandı? ({plan['SONUC'][-1]}. güncelleme, akış akış)", ""]
    tablo(["Kol", "İkisi de", "Yalnız F", "Yalnız kol", "Hiçbiri"], [[q, *(" / ".join(str(h[a]) for h in v) for a in ("ikisi", "yalniz_F", "yalniz_aday", "hicbiri"))] for q, v in C["dort_hucre"].items()])
    ad = dict(n="bölüm", icen="içen", hic_icmeyen="hiç içmeyen", icip_toparlanan="içip toparlanan", icip_toparlanamayan="içip toparlanamayan", yeni_kriz="yeniden krize giren", yeni_kriz_64="64 adımda yeniden krize giren", olum="ölüm", sure_dolumu="oyun süresi doldu", olcum_siniri="ölçüm sınırında yaşıyor", susuz_olum="susuzken ölüm", lav="lavda ölüm")
    for o in ("B", "A"):
        tablo([f"{o} · bölüm sayıları", *kol_], [[b, *(C["bolum_sonu"][o][q][a] for q in kol_)] for a, b in ad.items()])
    y, p = C["sayac"], C["on_kontrol"]
    s += ["## 6 · Bütçe ve denetim", ""]
    tablo(["Kol", "Eğitim geçişi", "Sınav geçişi", "Eğitim dk", "Teşhis sn", "Denemede kanalsız başlayan yaşam (güncelleme sonu sayımı)", "Ortalama KL", "Son entropi"], [[q, v["gecis"], v["sinav_gecis"], v["dakika"], v["teshis_sn"], v["kapali_yasam"], bil(v["kl"]), " / ".join(tr(x) for x in v["entropi"])] for q, v in C["egitim"].items()])
    s += [f"- Eğitim {y['egitim']}, öğrencinin öz sınavları {y['sinav']}, ölçüm {y['olcum']} geçiş. Sınav geçişleri eğitime girmez; O'nun çevre bütçesi bu kadar fazladır.", f"- {C['dunyalar']['dunya']} başlangıç haritasında çakışma yok. Ön kontrolde {len(p['sinamalar'])} çekirdek sınaması geçti.",
          "- 3. ders resmî dünyaları: " + " · ".join(f"{q} {v['odul_yasam_ayni']}/{v['dunya']} aynı" for q, v in p["resmi"].items()) + f". Ekleri kapalı güncelleme özgün çekirdekle aynı (en büyük fark {bil(p['ozgun'][-1]['en_buyuk_fark'])}).", "- Akışlar aynı öğrenciden türedi. B yapay bir başlangıçtır. Ana öğrenci değişmedi; aktarım yoktur.", "",
          "Ortam: " + ", ".join(f"{q} {v}" for q, v in sorted(C["ortam"].items())) + ".", ""]
    return "\n".join(s)


def csv_(satir):
    f = io.StringIO()
    csv.writer(f, delimiter=";", lineterminator="\n").writerows(satir)
    return f.getvalue().encode("utf-8")


def rapor_uret(klasor, yapi, deneme):
    y, ortam = kayitlari_topla(klasor, yapi, deneme)
    C, P = sonuc_kur(y, ortam, yapi, deneme, klasor.json_oku("on_kontrol.json" if deneme == 1 else f"on_kontrol.deneme{deneme}.json"))
    C, n = duzgun(C), yapi["plan"]["AKIS"]
    akis = [["ortam", "kol", "olcu", *(f"akis{i + 1}" for i in range(n)), "ortalama"]] + [[o, k, a, *q["akis"], q["ortalama"]] for o in ORTAMLAR for k in C["ham"][o] for a, q in C["ham"][o][k].items()]
    alan = ("dunya_no", *PANEL_ALAN, "basarim_bit")
    dunya = [["ortam", "kol", "guncelleme", "akis", *alan]] + [[o, k, g, r + 1, *z] for (o, k, g), v in P.items() for r, h in enumerate(v) for z in zip(*(h[a] for a in alan))]
    gun = [["akis", "guncelleme", "karar", "kanal", "z", "sonuc", "ayrinti"]] + [[g["akis"], g["u"], g["karar"], g["kanal"], g["z"], g["sonuc"], json.dumps({k: v for k, v in g.items() if k not in ("akis", "u", "karar", "kanal", "z", "sonuc")}, ensure_ascii=False, sort_keys=True)] for g in C["gunluk"]]
    js = lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode()
    return C, {f"{DERS}.json": js(C), f"{DERS}.md": rapor_yaz(C).encode(), "ortam.json": js(ortam), "akis_tablosu.csv": csv_(akis), "dunya_kayitlari.csv": csv_(dunya), "karar_gunlugu.csv": csv_(gun)}


def goster(C, klasor):
    m = (klasor.yol / f"{DERS}.md").read_text("utf-8")
    yaz("\n" + m.split("\n## 4 · ")[0] + f"\n… Raporun tamamı: {klasor.yol}/{DERS}.md")
    yaz(f"\n✔ TAMAMLANDI · kip {C['kip']} · {C['karar']['hukum']} · ana öğrenci ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · sonraki ders başlatılmadı")


# ═════════════ 16 · Giriş ═════════════
def kayit_sor(sor=input):
    """E: yalnız yeni Ders4J_REV2_1 klasörüne yazılır. H veya boş: Drive'a hiçbir şey yazılmaz."""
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
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4J_REV2_1 · neye ihtiyacı olduğunu öğrenci bulabilir mi? · kip {plan['KIP']}")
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
    deney, _ = kimlik_kur(AYAR, plan, KAYNAK)
    if not (yaz_kok / DERS / deney / "TAMAM.json").is_file():
        kurulum()
    try:
        C = deney_yurut(kok, AYAR, plan, KAYNAK, yaz_kok=yaz_kok, zorla=ZORLA_DEVAM)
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