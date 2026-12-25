# AkbasCore · Dibekgoz 006B · Ders 4B · Hangi deneyim kalıcı öğrenmeye değer? · Tek hücre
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

KOD_SURUMU = "006B-Ders4B-1.1"
KOD_OZETI = "d948a30d330365b4"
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
SECIM_ALANLARI = ("risk", "odul", "hasar", "olum", "yeme", "icme", "bitti", "sure")   # yalnız örnek seçimi ve denetim için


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

    def ag_tam(p, B, maske, o, gecici, ek=None):
        """maske = [eski alarm, eski anılar, yeni bellek]. Eğitimde hepsi 1; ölçümde tek tek kapatılabilir."""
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
        cik = (x @ p["eylem_w"] + p["eylem_b"], (x @ p["deger_w"] + p["deger_b"])[:, 0], x @ p["risk_w"] + p["risk_b"], w)
        return cik, dict(h=h, x=x, eski=eski, yeni=yeni)

    def ag(p, B, maske, o, gecici):
        return ag_tam(p, B, maske, o, gecici)[0]

    ACIK = jnp.ones(3, jnp.float32)

    # ── Oyun ──
    def dogur(k, n):
        o, s = jax.vmap(env.reset, in_axes=(0, None))(jax.random.split(k, n), P)
        return o, guclu(s)

    def oyna(k, d, o, a, n):
        """Bir gerçek env.step. Dönen gözlem ve durum sıfırlama ÖNCESİNE aittir; sonraki doğum olaylara karışmaz."""
        o2, d2, odul, bitti, _ = jax.vmap(env.step, in_axes=(0, 0, 0, None))(jax.random.split(k, n), d, a, P)
        d2 = guclu(d2)
        fark = jnp.round((o2[:, IHTIYAC] - o[:, IHTIYAC]) * 10.)
        konum = d2.player_position
        olum = d2.player_health <= 0
        return o2, d2, dict(
            odul=odul.astype(jnp.float32), bitti=bitti, olum=olum, sure=bitti & ~olum,
            lav=d2.map[jnp.arange(n), konum[:, 0], konum[:, 1]] == BlockType.LAVA.value,
            hasar=jnp.maximum(-fark[:, 0], 0.), yeme=fark[:, 1] > 0, icme=fark[:, 2] > 0, dinlenme=fark[:, 3] > 0,
            fark=fark)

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
    def kayip(p, B, x):
        logit, v, risk, _ = ag(p, B, ACIK, x["obs"], x["gecici"])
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
        """3. dersin güncellemesi aynen; ek olarak eylem öncesi gözlem, bağlam ve risk tahmini ile gerçekleşen olaylar döner. Bunlar öğrenci girdisi değildir."""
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
            # Süre dolumu ölüm değildir: kesilen bölümün değeri, son gerçek gözlemden tamamlanır.
            v_son = lax.cond(e["sure"].any(), lambda: ag(p, B, ACIK, o2, gc2)[1], lambda: jnp.zeros(N, jnp.float32))
            uz, od = bol["uzunluk"] + 1, bol["odul"] + e["odul"]
            b = e["bitti"]
            bf = b.astype(jnp.float32)
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme", "sure")},
                       obs=o, gecici=gc, a=a, lp=lp, v=v, risk=risk, v_son=v_son * e["sure"], w=w.sum(0))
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
            return (d3, o3, gc2 * (1 - bf)[:, None], bol), (cik, say, kes)

        (d, o, gc, bol), (R, say, kes) = lax.scan(adim, (S["dunya"], S["obs"], S["gecici"], S["bol"]), jax.random.split(kr, T))
        av = gae(R, ag(p, B, ACIK, o, gc)[1])
        sonuc, y, gecerli, bilinen = sonuclar(R)
        veri = dict({x: R[x] for x in ("obs", "gecici", "a", "lp")}, av=av, getiri=av + R["v"], y=y, gecerli=gecerli)
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            p, ad = c
            (_, b), g = jax.value_and_grad(kayip, has_aux=True)(p, B, jax.tree_util.tree_map(lambda x: x[i], veri))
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
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k), olcu, {x: R[x] for x in ("obs", "gecici", "a", *SECIM_ALANLARI)}

    def blok(S):
        return blok_iz(S)[:2]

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
        g0 = dict(su=jnp.zeros(n, bool), besin=jnp.zeros(n, bool), acil=jnp.zeros(n, bool))
        ort0 = dict(eski=jnp.zeros(3, jnp.float32), yeni=jnp.zeros(21, jnp.float32))

        def adim(c):
            t, d, o, gc, canli, e, gor, ort = c
            k1, k2 = jax.random.split(jax.random.fold_in(ka, t))      # Kollar arasında aynı rastgele akış.
            cik, ic = ag_tam(p, B, maske, o, gc)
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
            u0, u1 = d.is_sleeping, d2.is_sleeping                      # Uyku: 'uyu' eylemi, enerji < 9 iken başlar; uykuda eylem yok sayılır.
            ek.update(uyku_firsati=~u0 & (d.player_energy < 9), uykuya_giris=~u0 & u1, uykuda_olum=ol & (u0 | u1),
                      uyanma_dinc=u0 & ~u1 & ~ol & (d2.player_energy >= 9), uyanma_bolunme=u0 & ~u1 & ~ol & (d2.player_energy < 9))
            ck = canli.astype(jnp.int32)
            ilk = lambda once, olay: jnp.where((once < 0) & olay & canli, t + 1, once)
            e = dict({k: e[k] + (ek[k] * ck).astype(jnp.int32) for k in OLCUM_SAYILARI}, odul=e["odul"] + x["odul"] * ck,
                     ilk_yeme=ilk(e["ilk_yeme"], x["yeme"]), ilk_icme=ilk(e["ilk_icme"], x["icme"]),
                     olum=e["olum"] | (canli & ol), sure=e["sure"] | (canli & x["sure"]), lav=e["lav"] | (canli & x["lav"]))
            ort = {k: ort[k] + (ic[k] * ck[:, None]).sum(0) for k in ort}
            o2, d2, gc2 = sec(canli, (o2, d2, gecici_yap(a, x["fark"])), (o, d, gc))
            return t + 1, d2, o2, gc2, canli & ~x["bitti"], e, gor, ort
        c = lax.while_loop(lambda c: (c[0] < A["OLC_T"]) & c[4].any(), adim,
                           (jnp.zeros((), jnp.int32), d, o, jnp.zeros((n, 21), jnp.float32), jnp.ones(n, bool), e0, g0, ort0))
        gec = c[5]["uzunluk"].sum()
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
        jax=jax, jnp=jnp, env=env, P=P, A=A, ag=ag, kayip=kayip, eski_oku=eski_oku, bellek_yaz=bellek_yaz, sonuclar=sonuclar, oyna=oyna, gae=gae,
        dogur=dogur, par0=par0, ilk=lambda: jax.jit(ilk_durum)(par0, jax.random.PRNGKey(ilk_par_no)),
        sablon=lambda: jax.eval_shape(ilk_durum, par0, jax.random.PRNGKey(ilk_par_no)),
        blok=jax.jit(blok), blok_iz=jax.jit(blok_iz), olc=jax.jit(olc), etki=jax.jit(etki), yokla=jax.jit(yokla), gozle=jax.jit(gozle),
        bellek_fark=jax.jit(bellek_fark), ag_tam=ag_tam, hasar_ayir=hasar_ayir, adam=adam, sec=sec, gecici_yap=gecici_yap)


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


def durumu_yukle(M, duz):
    if not hasattr(M, "_sekil"):
        M._sekil = M.sablon()
    beklenen = duzle(M._sekil)
    if set(beklenen) != set(duz):
        raise BozukKayit("Kayıttaki alanlar bu kod sürümüyle uyuşmuyor. Sıfırlama yapılmadı.")
    for k, v in beklenen.items():
        if tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype:
            raise BozukKayit(f"Kayıttaki {k} dizisinin boyutu veya türü farklı. Sıfırlama yapılmadı.")
    return topla(M._sekil, duz, M.jnp.asarray)


# ═════════════ 5 · 3. dersin ölçüm özetleri ═════════════
OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
OLCUM_SAYILARI = (
    "uzunluk", "yeme", "icme", "hasar", "dinlenme", "hasar_ihtiyac", "hasar_yaratik", "hasar_uykuda", "uyku", "susuz", "ac", "yorgun",
    "su_kritik_gorunur", "su_kritik_gorulmus", "su_kritik_hic", "besin_kritik_gorunur", "besin_kritik_gorulmus", "besin_kritik_hic",
    "acil_su", "acil_su_cozulen", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "iskelet",
    "olum_susuz", "olum_ac", "olum_yorgun", "olum_son_ihtiyac", "olum_son_yaratik", "olum_son_ikisi", "olum_su_gorulmus",
    "uyku_firsati", "uykuya_giris", "uykuda_olum", "uyanma_dinc", "uyanma_bolunme")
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


# ═════════════ 6 · Ders 4B yapılandırması: ölçümden önce kaydedilir ═════════════
DENEY_SEMA = "dibekgoz-006b-4B-arastirma/1"      # Ana kayıt şemasından bilerek farklı: ana kayıt sanılamaz.
TEMIZ_SEMA = "dibekgoz-006b-4B-temiz-agirlik/1"
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
PLAN = dict(
    ORTAK=32, SON=4, ORNEK=512,                  # ortak PPO; örnek alınan son güncelleme; güncelleme başına kol başına örnek
    TABAN=.1,                                    # seçim ağırlığı = 0,1 + puan
    MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5,        # yardımcı aktarım: 2.048 örnek / 128 × 2 = 32 güncelleme
    KALICI=16,                                   # silmeden sonra kol başına olağan PPO güncellemesi
    PARTI=8, GEC_PARTI=4,                        # 64'lük parti: ana panel 512, gecikmeli panel 256 dünya
    PANEL_ADIM=512, PANEL_DUNYA=4,               # ortak gözlem paneli: 2.048 gözlem
    BOOT=20000)
ANAHTAR = dict(ana=9042011, gecikmeli=9042012, gozlem=9042013, kalici_egitim=9042014,
               ornek=9042021, ornek_B=9042022, sira=9042023, tani=9042024, bootstrap=9042025, prova=9042029)
# 4A'da kullanılmış dünya anahtarları: yalnız çakışma denetimi içindir, ölçümde kullanılmaz.
ESKI_4A = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2}
KOLLAR = ("A", "B", "C", "D", "E", "F")
KOL_ADI = dict(A="ek güncelleme yok", B="bütün adımlardan rastgele (4A yöntemi)", C="sonuç önemine göre", D="risk tahmini hatasına göre",
               E="önem ve hata birlikte (birincil aday)", F="aynı geçerli havuzdan rastgele (birincil kontrol)")
KIYAS = (("E", "F"), ("E", "A"), ("E", "B"))
KESIF = (("E", "C"), ("E", "D"), ("C", "F"), ("D", "F"))
EGITILEN = ("orta_w", "orta_b", "eylem_w", "eylem_b")    # orta_w içinde yeni okumaya ait son 21 satır donuktur
TUM_ACIK, YENI_KAPALI = (1., 1., 1.), (1., 1., 0.)       # maske = [eski alarm, eski izler, yeni bellek]
SECIM_KURALI = dict(
    S="0,5·min(1; toplam hasar/9 + ölüm) + 0,5·(su içme veya beslenme oldu)", H="iki risk başlığının eylem öncesi tahmininin ortalama karesel hatası (hasar; yeme/içme)",
    pencere="en çok 8 adım; doğal ölüm pencereyi tamamlar; blok sonu ve erken süre sınırı havuzdan çıkarılır", puan="geçerli havuzda 0–1 yüzdelik sıra, bağlarda ortalama sıra",
    C="S sırası", D="H sırası", E="iki sıranın aritmetik ortalaması", F="hepsi eşit", agirlik="0,1 + puan; geri koymadan; C/D/E/F ortak rastgele sayılarla", B="8.192 adımın hepsinden eşit olasılıkla, ayrı anahtar",
    not_="İnsan tasarımı seçim kuralıdır. Öğrenilmiş önem politikası değildir. Puanlar ödüle eklenmez.")
HIPOTEZLER = dict(
    birincil="Geçici izler silindikten sonra E kolunun bölüm başına Craftax ödülü F, A ve B kollarından yüksektir. Birincil aday E'dir; sonuç görülünce değiştirilmez.",
    olumlu_pilot="Ana panelde E−F, E−A ve E−B farklarının üçünde de Bonferroni düzeltmeli %98,33 aralığın yuvarlanmamış alt sınırı > 0; gecikmeli panelde üç farkın ortalaması > 0; bütün teknik denetimler tam.",
    olumsuz_isaret="Ana panelde üç farktan birinin düzeltilmiş üst sınırı < 0.",
    belirsiz="Kalan durumlar. 'Fark yok' veya 'korundu' diye yazılmaz.",
    zarar_uyarisi="E−A yaşam ortalaması ana veya gecikmeli panelde < 0, ya da A'da ≥ %80 olan bir beceride panellerden birinde ≥ 5 yüzde puan kayıp.",
    kesifsel="E−C, E−D, C−F, D−F hükme girmez. Sonradan en iyi görünen kol kazanan ilan edilmez.",
    mudahale_gucu="E ve F ortak çekiliş kullanır. B ve F bağımsız çekilir ve aday havuzları farklı olabilir. KL sıralaması müdahale gücünü belirlemez. Örnek bileşimi ayrıca puanları karıştırılmış tanı seçimiyle karşılaştırılır.",
    uyku_firsati="Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir.",
    duyarlik="4A'daki yayılıma göre 512 dünyada %98,33 yarı genişlik yaklaşık 0,25, 256 dünyada %95 yarı genişlik yaklaşık 0,28 beklenir; daha küçük etkiler büyük olasılıkla belirsiz kalır.",
    tekrar_esigi="Resmî iki kümede ortalama ödül 1,0'dan veya yaşam 100 adımdan çok saparsa deney durur.")


def kimlik_kur(A, plan, kaynak):
    y = dict(kaynak=kaynak, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, anahtarlar=ANAHTAR, eski_4a_anahtarlari={str(k): v for k, v in ESKI_4A.items()}, secim=SECIM_KURALI,
             hipotezler=HIPOTEZLER, kollar=KOL_ADI, kiyas=[list(k) for k in KIYAS], kesif=[list(k) for k in KESIF])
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
        self.iz = self.izle()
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

    def denetle(self):
        if self.izle() != self.iz:
            raise Cakisma("Drive'daki ana kayıt veya ders arşivleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


def ozet_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ═════════════ 8 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900
class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4B/<deney>/ altına gider."""
    def __init__(self, kok, deney, makine=None):
        self.ust = Path(kok).resolve() / "Ders4B"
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


# ── Temiz değerlendirme paketi: yalnız ağırlıklar ve 006A tohumu (eski alarm + iki eski iz) ──
def temiz_paket(par, tohum, bilgi):
    duz = {"par/" + k: np.asarray(v) for k, v in par.items()}
    if any(v.dtype.kind == "f" and not np.isfinite(v).all() for v in duz.values()):
        raise BozukKayit("Sonlu olmayan ağırlık paketlenmedi.")
    m = dict(bilgi, sema=TEMIZ_SEMA, ogrenci=OGRENCI, agirlik=agirlik_id(par), manifest={k: [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()})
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
                 and all(m["manifest"][k] == [v.dtype.str, list(v.shape), ozet256(v)] for k, v in duz.items()) and agirlik_id(par) == m["agirlik"])
    except Exception as h:
        raise BozukKayit(f"Temiz ağırlık paketi açılamadı ({type(h).__name__}).") from None
    if not tamam:
        raise BozukKayit("Temiz ağırlık paketi beklenen içerikte değil.")
    tohum_oku(tohum)
    return par, m, tohum


# ═════════════ 9 · Hangi deneyim yeniden işlenecek? Seçim kuralları ═════════════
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


def yuzdelik(x):
    """0–1 sıra puanı. Bağlarda ortalama sıra; bütün değerler aynıysa herkese 0,5."""
    x = np.asarray(x, float)
    if len(x) < 2:
        return np.full(len(x), .5)
    _, ters, say = np.unique(x, return_inverse=True, return_counts=True)
    return ((np.cumsum(say) - (say + 1) / 2)[ters]) / (len(x) - 1)


def onem_ve_hata(R, P):
    """S: gerçekleşen sonucun önemi. H: eylemden önceki risk tahmininin karesel hatası (sıra: hasar, yeme/içme)."""
    S = .5 * np.minimum(1., P["hasar"] / 9. + P["olum"]) + .5 * P["kazanc"]
    p = 1 / (1 + np.exp(-np.asarray(R["risk"], float)))
    y = np.stack([P["hasar"] > 0, P["kazanc"]], -1).astype(float)
    return S, np.square(p - y).mean(-1)


def agirlikli_sec(puan, u, k, taban):
    """Ağırlık = taban + puan; geri koymadan. Ortak u sayılarıyla kollar eşlenir (Efraimidis–Spirakis)."""
    return np.argsort(-(np.log(u) / (taban + np.asarray(puan, float))), kind="stable")[:k]


def ornek_sec(R, no, plan, ufuk, anahtar=None):
    """C, D, E ve F aynı geçerli havuzdan, aynı rastgele sayılarla seçer. Dönüş: düz sıra numarası t·N + dünya."""
    anahtar = ANAHTAR["ornek"] if anahtar is None else anahtar
    P = pencere(R, ufuk)
    S, H = onem_ve_hata(R, P)
    aday = np.flatnonzero(P["gecerli"].ravel())
    if len(aday) < plan["ORNEK"]:
        raise DersHatasi(f"{no}. güncellemede yalnız {len(aday)} geçerli aday var; {plan['ORNEK']} gerekli. Örnek tekrarlanmadı, deney durduruldu.")
    s, h = yuzdelik(S.ravel()[aday]), yuzdelik(H.ravel()[aday])
    puan = dict(C=s, D=h, E=(s + h) / 2, F=np.zeros(len(aday)))
    u = 1. - np.random.default_rng([anahtar, no]).random(S.size)[aday]        # (0, 1]
    sec = {k: aday[agirlikli_sec(v, u, plan["ORNEK"], plan["TABAN"])] for k, v in puan.items()}
    kar = np.random.default_rng([ANAHTAR["tani"], no]).permutation(len(aday))
    sec["tani"] = aday[agirlikli_sec(puan["E"][kar], u, plan["ORNEK"], plan["TABAN"])]        # yalnız tanı: puanı karıştırılmış E
    return sec, dict(P=P, S=S, H=H, aday=aday)


def olay_kumesi(R, sec, N, H):
    """Seçilen örneklerin pencerelerindeki gerçek olaylar: (tür, dünya, an) → kaç örnek kapsıyor."""
    d, T = {}, R["bitti"].shape[0]
    teh, kaz = (np.asarray(R["hasar"]) > 0) | np.asarray(R["olum"], bool), np.asarray(R["yeme"], bool) | np.asarray(R["icme"], bool)
    for i in np.asarray(sec):
        t, n = divmod(int(i), N)
        for q in range(t, min(t + H, T)):
            for tur, olay in ((0, teh), (1, kaz)):
                if olay[q, n]:
                    d[tur, n, q] = d.get((tur, n, q), 0) + 1
            if R["bitti"][q, n]:
                break
    return d


def secim_ozeti(R, sec, X, uyuyor, N, H):
    """Diske yalnız bu özet gider; örnekler, hedefler ve olay listesi gitmez."""
    P, g = X["P"], X["P"]["gecerli"].ravel()
    teh, ol, kaz = [P[k].ravel() for k in ("hasar", "olum", "kazanc")]
    def bir(i):
        i = np.asarray(i); q = i[g[i]]
        o = olay_kumesi(R, q, N, H)
        kat = np.array(list(o.values()) or [0])
        return dict(ornek=len(i), gecerli=len(q), tehlike=int((teh[q] > 0).sum()), olum=int(ol[q].sum()), kazanc=int(kaz[q].sum()), olaysiz=int(((teh[q] == 0) & ~ol[q] & ~kaz[q]).sum()),
                    uykuda=int(uyuyor.ravel()[i].sum()), dunya=len(set((i % N).tolist())), benzersiz_tehlike=sum(k[0] == 0 for k in o), benzersiz_kazanc=sum(k[0] == 1 for k in o),
                    kapsama=int(kat.sum()), en_cok_kapsama=int(kat.max()), tekrarli_olay=int((kat > 1).sum()), ardisik=len(np.intersect1d(i, i + N)), S=float(X["S"].ravel()[q].sum()), H=float(X["H"].ravel()[q].sum()))
    a = sorted(sec)
    return dict(kol={k: bir(sec[k]) for k in a}, havuz=bir(X["aday"]), ortusme={f"{p}{q}": len(np.intersect1d(sec[p], sec[q])) for n, p in enumerate(a) for q in a[n + 1:] if "tani" not in (p, q)})


def secim_topla(L):
    """Son dört güncellemenin özetlerini birleştirir. Olaylar güncellemeler arasında ayrı akış parçalarıdır, çakışmaz."""
    def b(x):
        t = {k: sum(q[k] for q in x) for k in x[0]}
        t["en_cok_kapsama"], t["dunya_ort"] = max(q["en_cok_kapsama"] for q in x), round(sum(q["dunya"] for q in x) / len(x), 2)
        t.pop("dunya")
        n, o = max(t["gecerli"], 1), t["benzersiz_tehlike"] + t["benzersiz_kazanc"]
        t.update({f"{k}_orani": round(t[k] / n, 4) for k in ("tehlike", "olum", "kazanc", "olaysiz")}, uykuda_orani=round(t["uykuda"] / t["ornek"], 4),
                 S=round(t["S"] / n, 5), H=round(t["H"] / n, 5), olay_basina_ornek=round(t["kapsama"] / o, 3) if o else None)
        return t
    return dict(kol={k: b([x["kol"][k] for x in L]) for k in L[0]["kol"]}, havuz=b([x["havuz"] for x in L]),
                ortusme={k: sum(x["ortusme"][k] for x in L) for k in L[0]["ortusme"]}, havuz_boyutlari=[x["havuz"]["ornek"] for x in L])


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
    acik, kapali = jnp.array(TUM_ACIK, jnp.float32), jnp.array(YENI_KAPALI, jnp.float32)

    def cikar(p, B, maske, o, gc):
        (l, v, r, w), ic = M.ag_tam(p, B, maske, o, gc)
        return dict(lp=jax.nn.log_softmax(l), deger=v, risk=r, yeni=ic["yeni"], w=w)

    def yardimci(p, ad, bos, x, lr):
        """KL(öğretmen || öğrenci). Öğrenci yeni belleği göremez; hedef sabittir, gradyan taşımaz."""
        t = lax.stop_gradient(x["hedef"])

        def kayip(alt):
            lp = cikar(dict(p, **alt), bos, kapali, x["obs"], x["gecici"])["lp"]
            return (jnp.exp(t) * (t - lp)).sum(-1).mean(), dict(uyum=(t.argmax(-1) == lp.argmax(-1)).astype(jnp.float32).mean())
        tm = jax.tree_util.tree_map
        (kl, b), g = jax.value_and_grad(kayip, has_aux=True)({k: p[k] for k in EGITILEN})
        g = dict(g, orta_w=g["orta_w"] * satir)
        norm = jnp.sqrt(sum((q * q).sum() for q in jax.tree_util.tree_leaves(g)))
        olcek = jnp.minimum(1., M.PLAN["YGRAD"] / (norm + 1e-8))
        n = ad["t"] + 1
        m = tm(lambda a, q: .9 * a + .1 * olcek * q, ad["m"], g)
        v = tm(lambda a, q: .999 * a + .001 * jnp.square(olcek * q), ad["v"], g)
        c1, c2 = 1 - .9 ** n.astype(jnp.float32), 1 - .999 ** n.astype(jnp.float32)
        alt = tm(lambda q, a, c: q - lr * (a / c1) / (jnp.sqrt(c / c2) + 1e-5), {k: p[k] for k in EGITILEN}, m, v)
        sonlu = jnp.stack([jnp.isfinite(q).all() for q in jax.tree_util.tree_leaves((alt, m, v, kl, norm))]).all()
        return dict(p, **alt), dict(m=m, v=v, t=n), dict(kl=kl, gradyan=norm, sonlu=sonlu, uyum=b["uyum"])

    def yard_adam(p):
        z = {k: jnp.zeros_like(p[k]) for k in EGITILEN}
        return dict(m=z, v=z, t=jnp.zeros((), jnp.int32))

    def gozlem_topla(p, B, k):
        """Eğitimde kullanılmayan yeni dünyalardan ortak gözlem paneli. Öğrenme yok."""
        k0, ks = jax.random.split(k)
        o, d = M.dogur(k0, N)

        def adim(c, k):
            d, o, gc = c
            k1, k2, k3, k4 = jax.random.split(k, 4)
            a = jax.random.categorical(k1, M.ag(p, B, acik, o, gc)[0]).astype(jnp.int32)
            i = jax.random.permutation(k4, N)[:M.PLAN["PANEL_DUNYA"]]
            o2, d2, e = M.oyna(k2, d, o, a, N)
            b = e["bitti"]
            o3, d3 = lax.cond(b.any(), lambda: M.sec(b, M.dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            return (d3, o3, M.gecici_yap(a, e["fark"]) * (1 - b.astype(jnp.float32))[:, None]), (o[i], gc[i])
        _, (go, gg) = lax.scan(adim, (d, o, jnp.zeros((N, 21), jnp.float32)), jax.random.split(ks, M.PLAN["PANEL_ADIM"]))
        return go.reshape(-1, 1345), gg.reshape(-1, 21)

    return SimpleNamespace(cikar=jax.jit(cikar), yardimci=jax.jit(yardimci), yard_adam=yard_adam,
                           gozlem_topla=jax.jit(gozlem_topla), acik=acik, kapali=kapali, donuk=donuk)


def ortak_ilerlet(M, X, S, bas, son, tampon, ozetler):
    """[bas, son) PPO güncellemeleri. Son SON güncellemede kolların örnekleri ve tek ortak öğretmenin hedefleri yalnız RAM'e alınır."""
    jax, plan, say = M.jax, M.PLAN, {}
    for i in range(bas, son):
        p, B = S["par"], S["bellek"]                    # Bu güncellemedeki bütün kararlar bu p ve B ile verildi.
        S2, o, R = M.blok_iz(S)
        jax.block_until_ready(S2)
        o = jax.device_get(o)
        if not bool(o["sonlu"]):
            raise DersHatasi("Ortak aşamada sonlu olmayan parametre oluştu. Deney durduruldu.")
        ekle(say, o)
        if i >= plan["ORTAK"] - plan["SON"]:
            sec, h, ob, gc = kol_ornekleri(M, X, p, B, R, i)
            tampon.append({k: dict(obs=ob[j], gecici=gc[j], hedef=h[j]) for k, j in sec["jnp"].items()})
            ozetler.append(sec["ozet"])
        S = S2
    return S, say


def kol_ornekleri(M, X, p, B, R, no, anahtar=None, anahtar_B=None):
    """Bir güncellemenin akışından beş kolun örneklerini seçer. Öğretmen dağılımı bütün akış için bir kez hesaplanır; aynı örnek her kolda aynı hedefi taşır."""
    jax, plan, n = M.jax, M.PLAN, R["a"].size
    r = {k: np.asarray(v) for k, v in jax.device_get({k: R[k] for k in SECIM_ALANLARI}).items()}
    if not np.isfinite(r["risk"]).all() or not np.isfinite(r["odul"]).all():
        raise DersHatasi("Akışta sonlu olmayan risk tahmini veya ödül var.")
    sec, Q = ornek_sec(r, no, plan, M.A["UFUK"], anahtar)
    k = jax.random.fold_in(jax.random.PRNGKey(ANAHTAR["ornek_B"] if anahtar_B is None else anahtar_B), no)
    sec["B"] = np.asarray(jax.random.permutation(k, n)[:plan["ORNEK"]])      # 4A'daki yöntem: bütün adımlar, eşit olasılık
    ob, gc = R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21)
    uyuyor = np.asarray(ob[:, 1344]).reshape(r["bitti"].shape) > .5
    ozet = secim_ozeti(r, sec, Q, uyuyor, M.A["N"], M.A["UFUK"])
    h = X.cikar(p, B, X.acik, ob, gc)["lp"]
    return dict(jnp={k: M.jnp.asarray(sec[k]) for k in "BCDEF"}, ozet=ozet, np=sec), h, ob, gc


def tampon_birlestir(M, t):
    b = {kol: {k: M.jnp.concatenate([x[kol][k] for x in t], 0) for k in ("obs", "gecici", "hedef")} for kol in t[0]}
    n = M.PLAN["SON"] * M.PLAN["ORNEK"]
    if any(len(v) != n or not np.isfinite(np.asarray(v)).all() for x in b.values() for v in x.values()):
        raise DersHatasi("Geçici örnek tamponu beklenen boyutta veya sonlu değil.")
    return b


def aktar(M, X, par, kol, tampon, lr=None, n_en=None, ara=None, kayit=None):
    """Bir kolun yardımcı güncellemeleri. Bütün kollar aynı minibatch sırası ve sıfır yardımcı Adam ile başlar; ana Adam'a dokunulmaz."""
    jax, jnp, plan = M.jax, M.jnp, M.PLAN
    lr = plan["YLR"] if lr is None else lr
    n, bos, p, ad, seri = len(tampon["obs"]), bos_bellek(M), par, X.yard_adam(par), []
    sira = np.concatenate([np.random.default_rng([ANAHTAR["sira"], g]).permutation(n) for g in range(plan["YGECIS"])]).reshape(-1, plan["MB"])
    # Tek dönüşümlü dosya. Örnekler ve öğretmen dağılımları RAM dışına çıkmaz.
    if kayit:
        depo, bag, tohum = kayit
        yol = depo.hedef("yardimci_ara.bin")
        if yol.exists() and yol.read_bytes()!=b"kapandi":
            ham = yol.read_bytes()
            if hashlib.sha256(ham[32:]).digest() != ham[:32]:
                raise BozukKayit("Yardımcı ara kayıt bozuk.")
            duz, bilgi, _ = arsiv_ac(ham[32:])
            if bilgi["bag"] == bag:
                taslak = dict(par={k:p[k] for k in EGITILEN}, adam=ad)
                alan = duzle(taslak)
                if set(alan)!=set(duz) or any(duz[k].shape!=v.shape or duz[k].dtype!=v.dtype for k,v in alan.items()):
                    raise BozukKayit("Yardımcı durum biçimi farklı.")
                z = topla(taslak, duz, jnp.asarray)
                p, ad, seri = dict(p, **z["par"]), z["adam"], bilgi["seri"]
                if int(ad["t"]) != len(seri) or not 0 < len(seri) <= len(sira):
                    raise BozukKayit("Yardımcı güncelleme sayacı farklı.")
                yaz(f"  {bag['kol']} · {len(seri)} yardımcı güncelleme geri yüklendi.")
    for i, s in enumerate(sira[:n_en]):
        if i < len(seri):
            continue
        x = dict(obs=tampon["obs"][jnp.asarray(s)], gecici=tampon["gecici"][jnp.asarray(s)], hedef=tampon["hedef"][jnp.asarray(s)])
        p, ad, o = X.yardimci(p, ad, bos, x, jnp.float32(lr))
        o = {k: float(v) for k, v in jax.device_get(o).items()}
        if not o["sonlu"]:
            raise DersHatasi(f"{kol} kolunun aktarımında sonlu olmayan sayı oluştu.")
        seri.append(o)
        if kayit:
            ham = arsivle(dict(par={k:p[k] for k in EGITILEN}, adam=ad), dict(bag=bag, seri=seri), tohum, M)
            depo.yaz("yardimci_ara.bin", hashlib.sha256(ham).digest()+ham)
        if ara:
            ara(kol, i + 1)
    return p, dict(guncelleme=len(seri), ilk_kl=round(seri[0]["kl"], 7), son_kl=round(seri[-1]["kl"], 7), en_buyuk_gradyan=round(max(q["gradyan"] for q in seri), 5),
                   kl_serisi=[round(q["kl"], 7) for q in seri])


def donuk_denetimi(X, once, sonra):
    """Yalnız izinli parametreler değişmiş mi?"""
    d = X.donuk
    kotu = [k for k in once if k not in EGITILEN and not np.array_equal(np.asarray(once[k]), np.asarray(sonra[k]))]
    if not np.array_equal(np.asarray(once["orta_w"])[d:], np.asarray(sonra["orta_w"])[d:]):
        kotu.append("orta_w yeni okuma satırları")
    if kotu:
        raise DersHatasi("Dondurulması gereken parametre değişti: " + ", ".join(kotu))


# ═════════════ 11 · Ölçüm ve istatistik ═════════════
def parti_olc(M, par, bellek, maske, no, parti):
    """64 dünyalık bir parti. no=None: 3. dersin resmî anahtarı aynen kullanılır."""
    jax, jnp = M.jax, M.jnp
    k = jax.random.PRNGKey(no) if parti is None else jax.random.fold_in(jax.random.PRNGKey(no), parti)
    e, ort = jax.device_get(M.olc(par, bellek, jnp.array(maske, jnp.float32), k))
    ham = {q: (np.round(np.asarray(v, float), 3) if q == "odul" else np.asarray(v).astype(int)).tolist() for q, v in e.items() if q != "basarim"}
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


def aralik(f, boot, olcek=1):
    """Eşli dünya farkı: ortalama, %95 ve üç kıyas için Bonferroni düzeltmeli %98,33 aralık. Tam sayıyla toplanır ve YUVARLANMAZ:
    sıfıra eşit bir sınır kayan nokta gürültüsüyle pozitif görünmez. Yuvarlama yalnız gösterimdedir."""
    f = np.asarray(f, float) * olcek
    if not len(f) or not np.isfinite(f).all():
        raise BozukKayit("Eşli fark boş veya sonlu değil. Hüküm verilmedi.")
    t, n = np.rint(f).astype(np.int64), len(f)
    if np.abs(f - t).max() > 1e-3:
        raise BozukKayit("Ölçüm beklenen hassasiyette değil.")
    if (n, boot) not in _BOOT:
        _BOOT.clear()
        _BOOT[n, boot] = np.random.default_rng(ANAHTAR["bootstrap"]).integers(n, size=(boot, n), dtype=np.int32)
    j = _BOOT[n, boot]
    o = np.concatenate([t[j[i:i + 2000]].sum(1) for i in range(0, boot, 2000)])
    q = lambda a: [float(v) / (n * olcek) for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])]
    return dict(n=n, ortalama=int(t.sum()) / (n * olcek), ar95=q(.05), ar9833=q(.05 / 3))


IKINCIL = ("uzunluk", "basarim", "yeme", "icme", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "hasar_ihtiyac", "hasar_yaratik", "acil_su_cozulen", "olum_susuz", "uyku")


def panel_farki(x, y, boot):
    f = lambda k: aralik(np.array(x[k], float) - np.array(y[k], float), boot, 1000 if k == "odul" else 1)
    return {k: f(k) for k in ("odul",) + IKINCIL}


def beceri_farki(x, y, boot):
    a, b = basarim_matrisi(x), basarim_matrisi(y)
    return [dict(beceri=ad, n=len(a), x_sayi=int(a[:, i].sum()), y_sayi=int(b[:, i].sum()), fark=aralik(a[:, i] - b[:, i], boot)) for i, ad in enumerate(BASARIMLAR)]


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


# ═════════════ 12 · Temiz süreç: yalnız ağırlık dosyasıyla çıkarım ═════════════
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
    """Ayrı süreç. Elinde yalnız ağırlık paketleri ve sabit gözlemler vardır; örnek tamponuna veya ana kayda yol verilmez."""
    g = json.loads(os.environ["DIBEKGOZ_4B_TEMIZ"])
    with np.load(g["gozlem"], allow_pickle=False) as f:
        o, gc = f["obs"], f["gecici"]
    cik = {}
    for ad, yol in g["paketler"].items():
        par, m, tohum = temiz_ac(Path(yol).read_bytes())
        M = temiz_surec.M = getattr(temiz_surec, "M", None) or motor_kur(g["ayar"], tohum_oku(tohum)[0])
        jnp = M.jnp
        if set(par) != set(M.par0) or any(par[k].shape != M.par0[k].shape for k in par):
            raise BozukKayit("Paket temiz şablona uymuyor.")
        cik[ad] = np.asarray(M.jax.nn.log_softmax(M.ag({k: jnp.asarray(v) for k, v in par.items()}, bos_bellek(M), jnp.array(YENI_KAPALI, jnp.float32), jnp.asarray(o), jnp.asarray(gc))[0]))
    np.savez(g["cikti"], **cik)


def temiz_surecte_sina(A, paketler, obs, gecici, beklenen, gecici_kok):
    """Paketleri CPU'da çalışan yeni bir Python sürecinde yükler ve ana süreçteki çıktıyla karşılaştırır."""
    d = Path(gecici_kok) / f"dibekgoz4b_{uuid.uuid4().hex[:8]}"
    d.mkdir(parents=True)
    try:
        (d / "ders4b.py").write_text(kendi_kodu(), encoding="utf-8")
        np.savez(d / "gozlem.npz", obs=np.asarray(obs), gecici=np.asarray(gecici))
        yol = {}
        for k, h in paketler.items():
            (d / f"{k}.npz").write_bytes(h); yol[k] = str(d / f"{k}.npz")
        c = dict(os.environ, JAX_PLATFORMS="cpu", DIBEKGOZ_4B_TEMIZ=json.dumps(dict(ayar=A, paketler=yol, gozlem=str(d / "gozlem.npz"), cikti=str(d / "cikti.npz"))))
        c.pop("DIBEKGOZ_TOKEN", None)
        r = subprocess.run([sys.executable, str(d / "ders4b.py")], env=c, capture_output=True, text=True, timeout=900, cwd=str(d))
        if r.returncode or not (d / "cikti.npz").is_file():
            raise DersHatasi("Temiz süreç çalışmadı:\n" + (r.stderr or r.stdout)[-1200:])
        with np.load(d / "cikti.npz", allow_pickle=False) as f:
            return {k: float(np.abs(f[k] - np.asarray(beklenen[k])).max()) for k in paketler}
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ═════════════ 13 · Ön kontrol: yalnız geçici kopyada ═════════════
TOL = 1e-4          # GPU'da aynı işlemin iki derlenişi arasında kabul edilen en büyük kayan nokta farkı
TEMIZ_TOL = 2e-3    # GPU ile CPU'daki temiz süreç arasında log-olasılık farkı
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


def silme_sinamalari(M, X, ortak_par, bellek, kollar, o, gc):
    """Silme, maske, geri alma ve sızıntı sınamaları. Her biri geçmek zorundadır."""
    jnp, bos, s = M.jnp, bos_bellek(M), {}
    lp = lambda p, B, m: np.asarray(X.cikar(p, B, m, o, gc)["lp"])
    baska = dict(bellek, obs=bellek["obs"][::-1], sonuc=bellek["sonuc"][::-1] + 1., eylem=(bellek["eylem"] + 3) % 17)
    f = lambda a, b: float(np.abs(a - b).max())
    s["maske_ile_fiziksel_silme_farki"] = max(f(lp(p, bellek, X.kapali), lp(p, bos, X.acik)) for p in kollar.values())
    s["silinmisken_icerik_degisince_fark"] = max(f(lp(p, bellek, X.kapali), lp(p, baska, X.kapali)) for p in kollar.values())
    s["bos_bellekte_okuma_agirligi"] = max(float(np.abs(np.asarray(X.cikar(p, bos, X.acik, o, gc)["w"])).sum()) for p in kollar.values())
    s["geri_alininca_A_farki"], s["geri_alininca_agirlik_A_ile_ayni"] = {}, True
    a = lp(kollar["A"], bos, X.kapali)
    for k, p in kollar.items():
        if k != "A":
            geri = dict(p, **{q: ortak_par[q] for q in EGITILEN})
            s["geri_alininca_A_farki"][k] = f(lp(geri, bos, X.kapali), a)
            s["geri_alininca_agirlik_A_ile_ayni"] &= agirlik_id(geri) == agirlik_id(kollar["A"]) == agirlik_id(ortak_par)
    olc = {k: (max(v.values()) if isinstance(v, dict) else v) for k, v in s.items()}
    kotu = [k for k, v in olc.items() if (v is False) or (not isinstance(v, bool) and (not np.isfinite(v) or v > (1e-5 if k != "bos_bellekte_okuma_agirligi" else 0)))]
    if kotu:
        raise DersHatasi("Silme sınaması geçmedi, bilimsel sonuç üretilmedi: " + ", ".join(f"{k}={s[k]}" for k in kotu))
    return s


def on_kontrol(M, X, S, kaynak, tohum_a, gpu_sart, gecici_kok):
    """Kaynağa ve deney klasörüne yazmaz. Başarısız olursa gerçek pilot başlamaz."""
    jax, jnp, plan, R = M.jax, M.jnp, M.PLAN, {}
    b0 = time.monotonic()
    once = agac_ozeti(S)
    R["eski_256_farki"] = float(np.abs(np.asarray(M.eski_oku(jnp.asarray(TUM_BIT, jnp.float32))) - eski_referans(tohum_a, TUM_BIT)).max())
    o, d = M.env.reset(jax.random.PRNGKey(601), M.P)
    bek = np.array([d.player_health, d.player_food, d.player_drink, d.player_energy], float) / 10
    if R["eski_256_farki"] > 1e-5 or o.shape != (1345,) or np.abs(np.asarray(o)[IHTIYAC] - bek).max() > 1e-3 or float(o[1344]) != float(d.is_sleeping):
        raise DersHatasi("Eski alarm okuması veya Craftax gözlem düzeni beklenenden farklı.")
    b = time.monotonic()
    S1, o1 = M.blok(S); jax.block_until_ready(S1)       # 3. dersin güncellemesi, ek alan döndürmeden
    S2, o2, iz = M.blok_iz(S); jax.block_until_ready(S2)
    R["derleme_sn"] = round(time.monotonic() - b, 1)
    if gpu_sart and not any(q in str(S2["obs"].devices()).lower() for q in ("cuda", "gpu")):
        raise DersHatasi("Güncelleme GPU'da çalışmadı.")
    tam, en = agac_farki(S1, S2)
    R["ders3_ppo_ile_fark"] = dict(tam_sayilar_ayni=tam, en_buyuk=en, deneme=1)
    if not bool(o1["sonlu"]) or not bool(o2["sonlu"]):
        raise DersHatasi("Ön kontrolde sonlu olmayan değer.")
    if not tam or en > TOL:
        R["ilk_karsilastirma"] = dict(tam_sayilar_ayni=tam, en_buyuk=en if np.isfinite(en) else None)
        # İki ayrı derlemedeki ~1e-6 fark, 8.192 örnekten birinde eylemi değiştirebilir; ondan sonra yörüngeler ayrılır.
        # Rastlantıysa başka bir akışta görülmez. Gerçek bir kod farkı ise yine yakalanır.
        yaz(f"  Not: ilk karşılaştırma ayrıldı (tam sayılar aynı: {tam}, fark {en:.1e}). Başka bir rastgele akışla bir kez daha sınanıyor.")
        Y = dict(S, anahtar=jax.random.fold_in(jax.random.PRNGKey(ANAHTAR["prova"]), 77))
        u, v = M.blok(Y), M.blok_iz(Y)
        if not bool(u[1]["sonlu"]) or not bool(v[1]["sonlu"]):
            raise DersHatasi("Tekrar kontrolünde sonlu olmayan değer.")
        tam, en = agac_farki(u[0], v[0])
        R["ders3_ppo_ile_fark"] = dict(tam_sayilar_ayni=tam, en_buyuk=en, deneme=2)
    if not tam or en > TOL:
        raise DersHatasi(f"4B'nin olağan güncellemesi 3. dersinkinden ayrıldı (tam sayılar aynı: {tam}, fark {en:.1e}).")
    b = time.monotonic()
    S3, _, _ = M.blok_iz(S2); jax.block_until_ready(S3)
    R["guncelleme_sn"] = round(time.monotonic() - b, 3)
    duz, m, _ = arsiv_ac(arsivle(S2, dict(prova=True), kaynak.tohum, M))
    if agac_ozeti(durumu_yukle(M, duz)) != agac_ozeti(S2):
        raise DersHatasi("Kaydet/yükle turu bire bir aynı durumu vermedi.")
    # Seçim yalnız ayrı prova anahtarlarıyla; küçük aktarım, dondurma, sıfır hız, silme ve geri alma
    sec, h, ob, gc = kol_ornekleri(M, X, S["par"], S["bellek"], iz, 0, ANAHTAR["prova"], ANAHTAR["prova"])
    r = np.asarray(X.cikar(S["par"], S["bellek"], X.acik, ob, gc)["risk"]).reshape(iz["risk"].shape)
    R["risk_eylem_oncesi_fark"] = float(np.abs(r - np.asarray(iz["risk"])).max())
    if not np.isfinite(R["risk_eylem_oncesi_fark"]) or R["risk_eylem_oncesi_fark"] > 1e-2:
        raise DersHatasi("Akıştaki risk tahmini, eylem öncesi gözlemden yeniden hesaplananla aynı değil.")
    R["prova_havuzu"] = sec["ozet"]["havuz"]["ornek"]
    kollar, k_ = dict(A=S["par"]), min(plan["MB"] * 2, plan["ORNEK"])
    k_ -= k_ % plan["MB"]
    t = {k: dict(obs=ob[j[:k_]], gecici=gc[j[:k_]], hedef=h[j[:k_]]) for k, j in sec["jnp"].items()}
    b = time.monotonic()
    for kol in "BCDEF":
        kollar[kol], q = aktar(M, X, S["par"], kol, t[kol], n_en=2)
        donuk_denetimi(X, S["par"], kollar[kol])
        if agirlik_id(kollar[kol]) == agirlik_id(S["par"]):
            raise DersHatasi(f"{kol} aktarımı ağırlıkları değiştirmedi.")
    if agirlik_id(aktar(M, X, S["par"], "E", t["E"], lr=0., n_en=2)[0]) != agirlik_id(S["par"]):
        raise DersHatasi("Sıfır öğrenme hızında ağırlık değişti.")
    R["kucuk_aktarim_sn"] = round(time.monotonic() - b, 2)
    n = min(256, len(ob))
    R["silme"] = silme_sinamalari(M, X, S["par"], S["bellek"], kollar, ob[:n], gc[:n])
    parti_olc(M, S["par"], S["bellek"], TUM_ACIK, ANAHTAR["prova"], 0)
    b = time.monotonic()
    uyku_ozeti(parti_olc(M, S["par"], S["bellek"], YENI_KAPALI, ANAHTAR["prova"], 1)[0])
    R["olcum_sn"] = round(time.monotonic() - b, 2)
    b = time.monotonic()
    bek = {"E": X.cikar(kollar["E"], bos_bellek(M), X.kapali, ob[:32], gc[:32])["lp"]}
    R["temiz_surec_farki"] = temiz_surecte_sina(M.A, {"E": temiz_paket(kollar["E"], kaynak.tohum, dict(kol="prova"))}, ob[:32], gc[:32], bek, gecici_kok)["E"]
    R["temiz_surec_sn"] = round(time.monotonic() - b, 1)
    if not np.isfinite(R["temiz_surec_farki"]) or R["temiz_surec_farki"] > TEMIZ_TOL:
        raise DersHatasi(f"Temiz süreç farklı karar dağılımı verdi ({R['temiz_surec_farki']:.1e}).")
    if agac_ozeti(S) != once:
        raise DersHatasi("Ön kontrol kaynak öğrencinin kopyasını değiştirdi.")
    kaynak.denetle()
    R["vram"], R["sure_sn"], R["olcum_partisi"] = vram(jax), round(time.monotonic() - b0, 1), len(beklenen_olcumler(plan))
    R["tahmini_dakika"] = round((R["olcum_partisi"] * R["olcum_sn"] + (plan["ORTAK"] + len(KOLLAR) * plan["KALICI"]) * R["guncelleme_sn"] + R["temiz_surec_sn"] * 3 + 60) / 60 * 1.15, 1)
    yaz(f"Ön kontrol GEÇTİ · {R['sure_sn']:.0f} sn · 3. ders güncellemesiyle en büyük fark {en:.1e} · seçim, silme, geri alma, dondurma ve temiz süreç sınamaları tamam")
    yaz(f"Kaynak tahmini: {R['olcum_partisi']} ölçüm partisi × {M.A['OLC_N']} dünya × ≈{R['olcum_sn']:.1f} sn · {plan['ORTAK'] + len(KOLLAR) * plan['KALICI']} PPO güncellemesi · VRAM en çok {R['vram']}"
        f" · gerçek pilot ≈ {R['tahmini_dakika']:.0f} dk")
    return R


def vram(jax):
    try:
        return f"{jax.devices()[0].memory_stats()['peak_bytes_in_use'] / 2**30:.2f} GB"
    except Exception:
        return "ölçülmedi"


def arsivle(S, bilgi, tohum, M):
    return paketle(numpyye(M, S), dict(bilgi, sema=DENEY_SEMA, ogrenci=OGRENCI), tohum)


def arsiv_ac(ham):
    return ac(ham, DENEY_SEMA)


# ═════════════ 14 · Deneyin yürütülmesi ═════════════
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
            r = f()
            self.v["isler"][ad] = r
            g = ad.split("/")[0]
            self.v["sure"][g] = round(self.v["sure"].get(g, 0.) + time.monotonic() - b, 3)
            self.kaydet()
        return self.v["isler"][ad]

    def ortagi_sil(self):
        """Ortak aşama bire bir yeniden üretilemedi: ona bağlı bütün kol sonuçları birlikte atılır."""
        self.k.json_yaz(f"durum_deneme{self.v['deneme']}.json", self.v)
        self.v["isler"] = {k: r for k, r in self.v["isler"].items() if k.split("/")[0] in ("tekrar", "dunyalar")}
        self.v["ortak"], self.v["deneme"] = None, self.v["deneme"] + 1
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
    """Panellerin, provanın, ortak ve kalıcılık eğitiminin başlangıç dünyaları birbirinden ve 4A dünyalarından farklı mı?"""
    g = dict(ana=dunya_ozetleri(M, ANAHTAR["ana"], plan["PARTI"]), gecikmeli=dunya_ozetleri(M, ANAHTAR["gecikmeli"], plan["GEC_PARTI"]), prova=dunya_ozetleri(M, ANAHTAR["prova"], 2),
             gozlem=dunya_ozetleri(M, ANAHTAR["gozlem"], 1, "egitim"), kalici_egitim=dunya_ozetleri(M, ANAHTAR["kalici_egitim"], 1, "egitim"),
             ortak_egitim=[hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(S0["dunya"].map)])
    g.update({"resmi_" + ad: dunya_ozetleri(M, no, 1, "resmi") for ad, no in OLCUM_SETLERI.items()})
    g.update({f"ders4a_{no}": dunya_ozetleri(M, no, n) for no, n in ESKI_4A.items()})
    gorulen = {}
    for ad, v in g.items():
        for q in v:
            if q in gorulen:
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gorulen[q]}. Deney durduruldu.")
            gorulen[q] = ad
    return dict(kimlikler={k: g[k] for k in ("ana", "gecikmeli", "kalici_egitim")}, ozet={k: dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest()) for k, v in g.items()}, cakisma=0)


def _pilot(M, X, S0, kaynak, klasor, yapi, ortam, prova, kol_sirasi, kanca, gecici_kok):
    jax, plan, bos = M.jax, M.PLAN, bos_bellek(M)
    y = klasor.yol / "yapilandirma.json"
    if y.is_file():
        if klasor.json_oku("yapilandirma.json") != json.loads(json.dumps(yapi)):
            raise Cakisma("Deney klasöründeki yapılandırma bu kodunkiyle aynı değil.")
    else:
        klasor.json_yaz("yapilandirma.json", yapi)      # Hipotez, eşik, seçim kuralı ve anahtarlar ilk ölçümden önce mühürlenir.
    D = Deney(klasor, yapi, ortam)
    I = D.v["isler"]
    D.v["prova"] = prova
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum_sayisi']} · kayıtlı iş {len(I)} · klasör Ders4B/{klasor.yol.name}")
    sure_olc = []

    def olc(ad, par, bellek, maske, no, parti, silinmis=False):
        def f():
            kanca(ad)
            b, kim = time.monotonic(), agirlik_id(par)
            h, yeni = parti_olc(M, par, bellek, maske, no, parti)
            if agirlik_id(par) != kim:
                raise DersHatasi("Ölçüm sırasında ağırlık değişti.")
            if silinmis and np.abs(yeni).sum() != 0:
                raise DersHatasi("Silinmiş bellekten okuma yapıldı. Sonuç geçersiz.")
            panel_denetle(h, M.A["OLC_N"], ad)
            sure_olc.append(time.monotonic() - b)
            return h
        yeni_is = ad not in I
        r = D.is_yap(ad, f)
        if yeni_is:
            kal = bekleyen_olcum(plan, D.v["isler"]) * float(np.mean(sure_olc)) / 60
            yaz(f"  {ad:<28} ödül {np.mean(r['odul']):6.2f} · yaşam {np.mean(r['uzunluk']):6.1f} · kalan ölçüm ≈ {kal:.0f} dk")
        return r

    # ── A. Kaynak ──
    D.asama("1/6 · Kaynak doğrulaması: 3. dersin resmî iki kümesi ve dünya çakışması")
    for kume, no in OLCUM_SETLERI.items():
        olc(f"tekrar/{kume}", S0["par"], S0["bellek"], TUM_ACIK, no, None)
    D.v["tekrar"] = tekrar_denetimi(kaynak, I)
    yaz("  3. ders sonucu yeniden üretildi: " + " · ".join(f"{k} ödül {q['odul']:.2f} (ders 3: {q['ders3_odul']:.2f}), yaşam {q['yasam']:.1f} ({q['ders3_yasam']:.1f}), birebir aynı dünya {q['birebir_ayni_dunya']}" for k, q in D.v["tekrar"].items()))
    D.is_yap("dunyalar", lambda: dunyalari_denetle(M, S0, plan))
    kaynak.denetle()

    # ── B. Ortak öğrenme, seçim ve altı kol ──
    D.asama("2/6 · Ortak öğrenme, örnek seçimi ve aktarım")
    eksik = [k for k in KOLLAR if f"aktarim/{k}" not in I]
    tampon = None
    if D.v["ortak"] is None or eksik:
        S, tampon = ortak_kur(M, X, S0, kaynak, klasor, D, kanca)
        I = D.v["isler"]
        eksik = [k for k in KOLLAR if f"aktarim/{k}" not in I]
    else:
        ham = (klasor.yol / "ortak.npz").read_bytes()
        S = durumu_yukle(M, arsiv_ac(ham)[0])
        if hashlib.sha256(ham).hexdigest() != D.v["ortak"]["dosya_sha256"] or durum_ozeti(S) != D.v["ortak"]["durum"]:
            raise BozukKayit("ortak.npz kayıtlı özetle eşleşmiyor. Deney durduruldu.")
    for kol in [k for k in kol_sirasi if k in eksik]:
        if durum_ozeti(S) != D.v["ortak"]["durum"]:
            raise DersHatasi("Kol başlangıcı ortak durumdan farklı.")
        b = time.monotonic()
        # A kolunda B'nin örnekleriyle aynı işlem atıl kopyada çalışır; yalnız maliyet ölçülür, sonucu atılır.
        v = "B" if kol == "A" else kol
        p, q = aktar(M, X, S["par"], kol, tampon[v], ara=lambda k_, i: kanca(f"yardimci/{k_}/{i}"),
                     kayit=(klasor, dict(kol=kol, deney=klasor.yol.name, deneme=D.v["deneme"], tampon=D.v["ortak"]["tampon"][v], agirlik=agirlik_id(S["par"])), kaynak.tohum))
        q["sure_sn"] = round(time.monotonic() - b, 2)
        if kol == "A":
            p, q = S["par"], dict(guncelleme=0, atil_kopya_sure_sn=q["sure_sn"])
        donuk_denetimi(X, S["par"], p)
        ham = temiz_paket(p, kaynak.tohum, dict(kol=kol, asama="silme sonrası", deney=klasor.yol.name, deneme=D.v["deneme"]))
        klasor.yaz(f"kol_{kol}_temiz.npz", ham)
        D.is_yap(f"aktarim/{kol}", lambda: dict(q, agirlik=agirlik_id(p), dosya_sha256=hashlib.sha256(ham).hexdigest()))
        D.kaydet(True)
        yaz(f"  {kol} · {KOL_ADI[kol]} · yardımcı güncelleme {q['guncelleme']}" + (f" · KL {q['ilk_kl']:.5f} → {q['son_kl']:.5f}" if kol != "A" else " · atıl kopyada maliyet ölçüldü"))
    if klasor.hedef("yardimci_ara.bin").exists():
        klasor.yaz("yardimci_ara.bin", b"kapandi")
        klasor.hedef("yardimci_ara.bin").unlink()
    tampon = None                                       # Örnekler, öğretmen hedefleri ve yardımcı Adam buradan sonra yok.
    par = {kol: paket_yukle(M, klasor, f"kol_{kol}_temiz.npz", I[f"aktarim/{kol}"]) for kol in KOLLAR}
    kaynak.denetle()

    # ── C. Silme ve davranış ──
    D.asama("3/6 · Silme, geri alma ve temiz süreç sınamaları")
    if "davranis" not in I or "sinama" not in I:
        go, gg = X.gozlem_topla(S["par"], S["bellek"], jax.random.PRNGKey(ANAHTAR["gozlem"]))
        def sina():
            r = silme_sinamalari(M, X, S["par"], S["bellek"], par, go, gg)
            bek = {k: X.cikar(p, bos, X.kapali, go[:64], gg[:64])["lp"] for k, p in par.items()}
            r["temiz_surec_farki"] = temiz_surecte_sina(M.A, {k: (klasor.yol / f"kol_{k}_temiz.npz").read_bytes() for k in KOLLAR}, go[:64], gg[:64], bek, gecici_kok)
            if not all(np.isfinite(v) and v <= TEMIZ_TOL for v in r["temiz_surec_farki"].values()):
                raise DersHatasi("Temiz süreç farklı karar dağılımı verdi. Bilimsel sonuç üretilmedi.")
            return r
        D.is_yap("sinama", sina)
        D.is_yap("davranis", lambda: davranis(M, X, S, par, go, gg))
        D.kaydet(True)
    yaz("  Bütün sınamalar geçti.")

    D.asama("4/6 · Ana panel: silme sonrası ve bellekli, yeni dünyalar")
    for q in range(plan["PARTI"]):
        for kol in kol_sirasi:
            olc(f"ana/{kol}/silinmis/{q}", par[kol], bos, YENI_KAPALI, ANAHTAR["ana"], q, True)
    kaynak.denetle()
    for q in range(plan["PARTI"]):
        for kol in kol_sirasi:
            olc(f"ana/{kol}/bellekli/{q}", par[kol], S["bellek"], TUM_ACIK, ANAHTAR["ana"], q)
    kaynak.denetle()

    D.asama("5/6 · Kısa dayanıklılık: silme sonrası olağan öğrenme, sonra gecikmeli panel")
    gec = {}
    for kol in kol_sirasi:
        ad = f"kalici/{kol}"
        if ad not in I:
            kanca(ad)
            Z, q = kalici_egit(M, S, par[kol], bos)
            klasor.yaz(f"kol_{kol}_son.npz", arsivle(Z, dict(kol=kol, asama="gecikmeli", deney=klasor.yol.name, uyari="Araştırma kopyası. Ana öğrenci değildir."), kaynak.tohum, M))
            ham = temiz_paket(Z["par"], kaynak.tohum, dict(kol=kol, asama="gecikmeli", deney=klasor.yol.name, deneme=D.v["deneme"]))
            klasor.yaz(f"kol_{kol}_gecikmeli_temiz.npz", ham)
            D.is_yap(ad, lambda: dict(q, agirlik=agirlik_id(Z["par"]), dosya_sha256=hashlib.sha256(ham).hexdigest(), son_sha256=ozet_dosya(klasor.yol / f"kol_{kol}_son.npz")))
            D.kaydet(True)
            yaz(f"  {kol} · {q['guncelleme']} PPO güncellemesi, {q['gecis']:,} geçiş · yeni bellek her güncellemede yeniden boşaltıldı")
        gec[kol] = paket_yukle(M, klasor, f"kol_{kol}_gecikmeli_temiz.npz", I[ad])
    if len({I[f"kalici/{k}"]["baslangic"] for k in KOLLAR}) != 1:
        raise DersHatasi("Kalıcılık eğitiminin ortak başlangıçları kollar arasında farklı.")
    def gecikmeli_sina():
        o, gc = S0["obs"][:32], S0["gecici"][:32]
        paket = {k: (klasor.yol / f"kol_{k}_gecikmeli_temiz.npz").read_bytes() for k in KOLLAR}
        fark = temiz_surecte_sina(M.A, paket, o, gc, {k: X.cikar(p, bos, X.kapali, o, gc)["lp"] for k, p in gec.items()}, gecici_kok)
        if not all(np.isfinite(v) and v <= TEMIZ_TOL for v in fark.values()):
            raise DersHatasi("Gecikmeli temiz süreç farkı yüksek.")
        return fark
    D.is_yap("gecikmeli_kontrol", gecikmeli_sina)
    D.kaydet(True)
    for q in range(plan["GEC_PARTI"]):
        for kol in kol_sirasi:
            olc(f"gecikmeli/{kol}/silinmis/{q}", gec[kol], bos, YENI_KAPALI, ANAHTAR["gecikmeli"], q, True)

    if bekleyen_olcum(plan, I):
        raise DersHatasi("Beklenen ölçümlerin tamamı yok. Tamamlandı işareti yazılmadı.")
    kaynak.denetle()
    D.v.update(vram=vram(jax), kaynak_dosyalari=kaynak.iz)
    D.asama("6/6 · Rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v, kanca)


def durum_ozeti(S):
    return {k: agac_ozeti({k: S[k]}) for k in ("par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar")}


def dagilim_farki(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return dict(kl=round(float((np.exp(a) * (a - b)).sum(-1).mean()), 7), en_olasi_eylem_uyusmasi=round(float((a.argmax(-1) == b.argmax(-1)).mean()), 5),
                ort_log_olasilik_farki=round(float(np.abs(a - b).mean()), 6), toplam_degisim=round(float(.5 * np.abs(np.exp(a) - np.exp(b)).sum(-1).mean()), 6))


def ortak_kur(M, X, S0, kaynak, klasor, D, kanca):
    """Ortak 32 PPO ve RAM'deki örnekler. Kesintiden sonra örnekler yeniden üretilir ve özetle doğrulanır."""
    plan = M.PLAN
    ara_no, p = plan["ORTAK"] - plan["SON"], klasor.yol / "ortak_ara.npz"
    eski, S = D.v["ortak"], None
    if p.is_file():
        duz, m, _ = arsiv_ac(p.read_bytes())
        if m["deneme"] == D.v["deneme"]:
            S, say = durumu_yukle(M, duz), m["say"]
    b = time.monotonic()
    if S is None:
        S, say = ortak_ilerlet(M, X, S0, 0, ara_no, [], [])
        klasor.yaz("ortak_ara.npz", arsivle(S, dict(asama="ortak ara", deneme=D.v["deneme"], guncelleme=ara_no, say=say), kaynak.tohum, M))
    kanca("ortak_ara")
    t, oz = [], []
    S, say2 = ortak_ilerlet(M, X, S, ara_no, plan["ORTAK"], t, oz)
    t = tampon_birlestir(M, t)
    say = {k: (np.array(say.get(k, 0)) + np.array(v)).tolist() for k, v in say2.items()}
    yeni = dict(durum=durum_ozeti(S), tampon={k: agac_ozeti(v) for k, v in t.items()})
    if eski is not None and (eski["durum"] != yeni["durum"] or eski["tampon"] != yeni["tampon"]):
        yaz("  Kesintiden sonra ortak aşama bire bir yeniden üretilemedi (GPU kayan nokta farkı). Farklı örnekler kıyaslanmayacak:"
            " ortak aşama ve bütün kollar yeni bir deneme olarak birlikte yeniden kuruluyor.")
        D.ortagi_sil()
    kanca("ortak_son")
    if D.v["ortak"] is None:
        yk = M.jax.device_get(M.yokla(S["par"], S["bellek"], S["obs"], S["gecici"]))
        ham = arsivle(S, dict(asama="ortak son", deneme=D.v["deneme"], guncelleme=plan["ORTAK"], say=say), kaynak.tohum, M)
        klasor.yaz("ortak.npz", ham)
        D.v["ortak"] = dict(yeni, dosya_sha256=hashlib.sha256(ham).hexdigest(), say=say, secim=secim_topla(oz), ornek={k: len(v["obs"]) for k, v in t.items()}, agirlik=agirlik_id(S["par"]),
                            sure_sn=round(time.monotonic() - b, 1), adam_t=int(np.asarray(S["adam"]["t"])), dolu=int(np.asarray(S["bellek"]["dolu"]).sum()),
                            bellek_okuma={k: round(float(yk[k]), 5) for k in ("bos", "etkin_yuva", "en_buyuk", "kl", "eylem_degisimi")})
        D.kaydet(True)
        q = D.v["ortak"]["secim"]
        yaz(f"  Ortak öğrenme · {plan['ORTAK']} güncelleme, {say['gecis']:,} geçiş · kol başına {len(t['E']['obs'])} örnek yalnız RAM'de · geçerli havuz {q['havuz_boyutlari']}")
        yaz("  Tehlike / kazanç payı: " + " · ".join(f"{k} {yz(q['kol'][k]['tehlike_orani'])} / {yz(q['kol'][k]['kazanc_orani'])}" for k in "BCDEF"))
    return S, t


def paket_yukle(M, klasor, ad, bilgi):
    p = klasor.yol / ad
    if not p.is_file():
        raise BozukKayit(f"{ad} bulunamadı. Deney durduruldu.")
    ham = p.read_bytes()
    par, m, _ = temiz_ac(ham)
    if hashlib.sha256(ham).hexdigest() != bilgi["dosya_sha256"] or m["agirlik"] != bilgi["agirlik"]:
        raise BozukKayit(f"{ad} kayıtlı özetle eşleşmiyor. Üzerine yazılmadı, deney durduruldu.")
    if set(par) != set(M.par0) or any(par[k].shape != M.par0[k].shape or par[k].dtype != np.dtype(M.par0[k].dtype) for k in par):
        raise BozukKayit(f"{ad} temiz şablona uymuyor.")
    return {k: M.jnp.asarray(v) for k, v in par.items()}


def kalici_egit(M, S, par, bos):
    """Silmeden sonra olağan PPO. Dünya, rastgele akış ve ana optimize edici bütün kollarda aynı başlar; yeni bellek her güncellemede boştur."""
    jax, jnp = M.jax, M.jnp
    k0, k1 = jax.random.split(jax.random.PRNGKey(ANAHTAR["kalici_egitim"]))
    o, d = M.dogur(k0, M.A["N"])
    Z = dict(par=par, adam=S["adam"], bellek=bos, dunya=d, obs=o, gecici=jnp.zeros_like(S["gecici"]),
             bol=jax.tree_util.tree_map(jnp.zeros_like, S["bol"]), anahtar=k1)
    ilk = hashlib.sha256(json.dumps({k: v for k, v in durum_ozeti(Z).items() if k != "par"}, sort_keys=True).encode()).hexdigest()
    say, b = {}, time.monotonic()
    for _ in range(M.PLAN["KALICI"]):
        Z, q, _ = M.blok_iz(Z)
        jax.block_until_ready(Z)
        q = jax.device_get(q)
        if not bool(q["sonlu"]) or q["say"]["bellek_okuma"] != 0:
            raise DersHatasi("Kalıcılık eğitiminde sonlu olmayan sayı veya silinmiş bellekten okuma var.")
        ekle(say, q)
        Z = dict(Z, bellek=bos)
    return Z, dict(guncelleme=M.PLAN["KALICI"], gecis=int(say["gecis"]), olusup_silinen_yazma=int(say["yazma"]), sure_sn=round(time.monotonic() - b, 2),
                   baslangic=ilk, adam_t=int(np.asarray(Z["adam"]["t"])))


def davranis(M, X, S, par, o, gc):
    """Ortak gözlem panelinde, serbest oyundan ayrı davranış aktarımı ölçüsü. Uykuda eylem ortamca yok sayıldığından uyanık KL ayrıca verilir."""
    bos, acik = bos_bellek(M), X.cikar(S["par"], S["bellek"], X.acik, o, gc)
    sig = lambda x: 1 / (1 + np.exp(-np.asarray(x, float)))
    a = X.cikar(par["A"], bos, X.kapali, o, gc)
    u = np.asarray(o[:, 1344]) < .5
    r = dict(gozlem=len(o), uyanik_gozlem=int(u.sum()), kol={})
    lp = {k: X.cikar(p, bos, X.kapali, o, gc)["lp"] for k, p in par.items()}
    r["kollar_arasi"] = {f"{a}−{b}": dagilim_farki(lp[a], lp[b]) for a, b in KIYAS + KESIF + (("B", "F"),)}
    for k, p in par.items():
        q = X.cikar(p, bos, X.kapali, o, gc)
        r["kol"][k] = dict(tam_ogretmene=dagilim_farki(acik["lp"], q["lp"]), uyanik_tam_ogretmene=dagilim_farki(np.asarray(acik["lp"])[u], np.asarray(q["lp"])[u]) if u.any() else None,
                           A_dan_uzaklik=dagilim_farki(a["lp"], q["lp"]),
                           deger_sapmasi=round(float(np.abs(np.asarray(q["deger"]) - np.asarray(a["deger"])).mean()), 6),
                           risk_sapmasi=round(float(np.abs(sig(q["risk"]) - sig(a["risk"])).mean()), 6),
                           deger_sapmasi_ogretmenden=round(float(np.abs(np.asarray(q["deger"]) - np.asarray(acik["deger"])).mean()), 6),
                           risk_sapmasi_ogretmenden=round(float(np.abs(sig(q["risk"]) - sig(acik["risk"])).mean()), 6))
    return r


def beklenen_olcumler(plan):
    return [f"tekrar/{k}" for k in OLCUM_SETLERI] + [f"ana/{k}/{d}/{q}" for d in ("silinmis", "bellekli") for k in KOLLAR for q in range(plan["PARTI"])] + \
           [f"gecikmeli/{k}/silinmis/{q}" for k in KOLLAR for q in range(plan["GEC_PARTI"])]


def bekleyen_olcum(plan, isler):
    return sum(k not in isler for k in beklenen_olcumler(plan))


def panel_denetle(h, n, ad):
    """Bir ölçümün bütün alanları tam, sonlu ve kendi içinde tutarlı mı?"""
    gerek = set(OLCUM_SAYILARI) | {"odul", "basarim", "basarim_bit", "olum", "sure", "bitmedi", "lav", "uykuda_kesilen"}
    kotu = sorted(gerek - set(h)) or [k for k, v in h.items() if len(v) != n or not np.isfinite(np.asarray(v, float)).all()]
    if not kotu:
        z = np.array(h["olum"]) + np.array(h["sure"]) + np.array(h["bitmedi"])
        kotu = [k for k, m in (("uzunluk", np.array(h["uzunluk"]) >= 1), ("bölüm sonu", z == 1), ("başarım", basarim_matrisi(h).sum(1) == np.array(h["basarim"]))) if not m.all()]
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")
    uyku_ozeti(h)

# ═════════════ 15 · Karar ve rapor: yalnız doğrulanmış durum dosyasından üretilir ═════════════
def havuz(I, on, n, dunya):
    """Eksik, kısa veya bozuk parti varsa hüküm verilmez."""
    eksik = [f"{on}/{q}" for q in range(n) if f"{on}/{q}" not in I]
    if eksik:
        raise BozukKayit("Ölçüm eksik: " + ", ".join(eksik) + ". Hüküm verilmedi.")
    for q in range(n):
        panel_denetle(I[f"{on}/{q}"], dunya, f"{on}/{q}")
    return birlestir(*(I[f"{on}/{q}"] for q in range(n)))


def isaret(f, ar="ar9833"):
    return "+" if f[ar][0] > 0 else "−" if f[ar][1] < 0 else "0"


def karar_ver(C):
    """Önceden kaydedilmiş kurallar. Bütün karşılaştırmalar yuvarlanmamış değerlerle yapılır."""
    ana, gec = C["ana"], C["gecikmeli"]
    ad = [f"{a}−{b}" for a, b in KIYAS]
    sayi = [v for p in (ana, gec) for k in ad for v in (p[k]["odul"]["ortalama"], *p[k]["odul"]["ar95"], *p[k]["odul"]["ar9833"])]
    if not np.isfinite(np.asarray(sayi, float)).all():
        raise BozukKayit("Birincil aralıklarda sonlu olmayan değer var. Hüküm verilmedi.")
    teknik = [k for k, v in C["teknik"].items() if v is not True]
    s = {k: isaret(ana[k]["odul"]) for k in ad}
    ust, gec_poz = all(v == "+" for v in s.values()), all(gec[k]["odul"]["ortalama"] > 0 for k in ad)
    asagi = [k for k in ad if s[k] == "−"]
    dusen = {p: dusen_beceriler(C["beceri"][p]) for p in ("ana", "gecikmeli")}
    yasam = [p for p, x in (("ana", ana), ("gecikmeli", gec)) if x["E−A"]["uzunluk"]["ortalama"] < 0]
    zarar = bool(yasam or dusen["ana"] or dusen["gecikmeli"])
    hukum = "GEÇERSİZ" if teknik else "OLUMLU PİLOT" if ust and gec_poz else "OLUMSUZ İŞARET" if asagi else "BELİRSİZ"
    pan = dict(ana="ana panel", gecikmeli="gecikmeli panel")
    y = []
    if teknik:
        y.append("Teknik denetim tam değil: " + ", ".join(teknik) + ". Bilimsel hüküm verilmedi.")
    if hukum == "OLUMLU PİLOT":
        y.append("E, ana panelde F, A ve B'yi düzeltilmiş eşikte geçti; gecikmeli panelin ortalamaları aynı yönde. Tek eğitim akışıdır; bağımsız eğitim başlangıçlarıyla tekrar gerekir.")
    if ust and not gec_poz:
        y.append("Ana panelde kazanç var, gecikmeli panel aynı yönü desteklemedi. Kısa dayanıklılık gösterilmedi.")
    if s["E−F"] != "+":
        y.append("E, F'yi düzeltilmiş eşikte geçemedi: seçimin faydası gösterilmedi.")
    if s["E−A"] == "+" and s["E−F"] != "+" and s["E−B"] != "+":
        y.append("E yalnız A'yı geçti: kazanç, neyin seçildiğinden değil ek güncellemenin kendisinden gelebilir.")
    if asagi:
        y.append("E şu kıyaslarda daha düşük ödül aldı: " + ", ".join(asagi) + ".")
    if hukum == "BELİRSİZ" and not ust:
        y.append("En az bir düzeltilmiş aralık sıfırı kapsıyor. Bu, fark olmadığını veya becerilerin korunduğunu göstermez; pilot küçük bir etkiyi ayıramamış olabilir.")
    bil = {k: isaret(ana[k]["odul"], "ar95") for k in ("E−C", "E−D", "C−F", "D−F")}
    if not (bil["E−C"] == bil["E−D"] == "+"):
        y.append("E'nin hem C'yi hem D'yi geçtiği gösterilmedi: önem ile hatayı birleştirmenin üstün olduğu söylenemez.")
    aday = [k[0] for k in ("C−F", "D−F") if bil[k] == "+"]
    if aday:
        y.append(f"Keşifsel: {' ve '.join(aday)}, F'ye göre %95 aralıkta umut verdi. Kazanan ilan edilmez; önceden kayıtlı ayrı bir doğrulama gerekir.")
    if zarar:
        y.append("ZARAR UYARISI (ihtiyat amaçlı): " + "; ".join([f"E−A yaşam ortalaması {pan[p]}de düştü" for p in yasam] +
                 [f"{pan[p]}de yerleşik beceride en az 5 puan kayıp: {', '.join(v)}" for p, v in dusen.items() if v]) + ". 22 beceri ve iki panel birlikte bakıldığı için rastlantı payı vardır.")
    kl = {k: v["tam_ogretmene"]["kl"] for k, v in C["davranis"]["kol"].items()}
    if kl["E"] == min(kl.values()) and s["E−F"] != "+":
        y.append("E'nin öğretmene ortalama KL uzaklığı en küçük, ama ödül kazancı gösterilmedi. KL sıralaması tek başına başarı değildir.")
    yarar = isaret(C["bellek_yarari"]["A"]["odul"], "ar95")
    y.append({"+": "Yeni bellek açıkken ödül daha yüksek (A kolu, ana panel, %95).", "−": "Yeni bellek açıkken ödül daha düşük (A kolu, ana panel, %95): öğretmen, ödül açısından yararlı bir kaynak sayılamaz.",
              "0": "Yeni belleğin ödüle katkısı bu panelde belirsiz. Aktarımın başarısızlığı da konsolidasyon fikrine genellenemez."}[yarar])
    ara, or_ = C["davranis"]["kollar_arasi"], C["ortak"]["secim"]["ortusme"]["EF"] / C["ortak"]["ornek"]["E"]
    y.append(f"E ile F örneklerinin {yz(or_)} kadarı ortak. KL farkları E−F için {tr(ara['E−F']['kl'], 6)}, B−F için {tr(ara['B−F']['kl'], 6)}. E ve F aynı rastgele sayıları kullanır. B bağımsız çekilir ve tüm adımları kullanır. Bu sıralama seçimin gücünü ölçmez.")
    if s["E−F"] == "0":
        y.append("E−F'nin belirsiz çıkması, seçimin önemsiz olduğunu göstermez.")
    if C["ortak"]["secim"]["havuz_esit"]:
        y.append("Geçerli havuz bütün adımlarla aynı çıktı: B ve F ayrı mekanizma değil, iki bağımsız rastgele örnekleme tekrarıdır.")
    if hukum == "OLUMLU PİLOT":
        yol = "Aynı kuralı bağımsız eğitim başlangıçlarında, bu eşikleri değiştirmeden tekrarla."
    elif aday:
        yol = f"{' ve '.join(aday)} için önceden kayıtlı, bağımsız eğitim başlangıçlı ayrı bir doğrulama kur."
    elif yarar == "+":
        yol = "Bellek açıkken yarar var ama seçim kolları ayrışmadı: öğretmenin kendi hatasını düzelten hedefi veya bağlama duyarlı geri çağırmayı sına."
    else:
        yol = "Bulgular tek bir adayı ayırmadı. Önce öğretmen hedefinin gerçekten yararlı olduğu durumları ölç; örnek seçimini büyütme."
    return dict(hukum=hukum, mudahale_zayif=None, EF_ortak_ornek=or_, isaret=s, kesif_isaret95=bil, zarar_uyarisi=zarar, dusen_beceri=dusen, yasami_dusen_panel=yasam, bellek_yarari=yarar, kl_en_kucuk=min(kl, key=kl.get), yorum=y, ders4c=yol,
                terfi="Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz." + ("" if hukum == "OLUMLU PİLOT" and not zarar else " Geçiş önerilmez."))


def sonuc_kur(v, yapi):
    I, plan, n64 = v["isler"], yapi["plan"], yapi["ayar"]["OLC_N"]
    boot = plan["BOOT"]
    al = {p: {k: havuz(I, f"{p}/{k}/silinmis", n, n64) for k in KOLLAR} for p, n in (("ana", plan["PARTI"]), ("gecikmeli", plan["GEC_PARTI"]))}
    acik = {k: havuz(I, f"ana/{k}/bellekli", plan["PARTI"], n64) for k in KOLLAR}
    f = {p: {f"{a}−{b}": panel_farki(al[p][a], al[p][b], boot) for a, b in KIYAS + KESIF} for p in al}
    s, pr = I["sinama"], v["prova"]
    sec = dict(v["ortak"]["secim"], havuz_esit=all(q == yapi["ayar"]["N"] * yapi["ayar"]["T"] for q in v["ortak"]["secim"]["havuz_boyutlari"]))
    teknik = dict(kaynak_tekrari=set(v["tekrar"]) == set(OLCUM_SETLERI), dunya_cakismasi_yok=I["dunyalar"]["cakisma"] == 0,
                  geri_alma=bool(s["geri_alininca_agirlik_A_ile_ayni"]) and set(s["geri_alininca_A_farki"]) == set(KOLLAR) - {"A"}, bos_okuma_sifir=s["bos_bellekte_okuma_agirligi"] == 0,
                  temiz_surec=set(s["temiz_surec_farki"]) == set(I["gecikmeli_kontrol"]) == set(KOLLAR), ortak_baslangic=len({I[f"kalici/{k}"]["baslangic"] for k in KOLLAR}) == 1,
                  yardimci_butce=all(I[f"aktarim/{k}"]["guncelleme"] == plan["SON"] * plan["ORNEK"] // plan["MB"] * plan["YGECIS"] for k in KOLLAR if k != "A") and I["aktarim/A"]["guncelleme"] == 0,
                  kalici_butce=all(I[f"kalici/{k}"]["guncelleme"] == plan["KALICI"] for k in KOLLAR), esit_ornek=len(set(v["ortak"]["ornek"].values())) == 1)
    C = dict(deney=v["deney"], deneme=v["deneme"], kod=yapi["kod"], ortam=v["ortam"], kaynak=yapi["kaynak"], tekrar=v["tekrar"], prova=pr, ortak=dict(v["ortak"], secim=sec), sinama=s, gecikmeli_kontrol=I["gecikmeli_kontrol"],
             teknik=teknik, aktarim={k: I[f"aktarim/{k}"] for k in KOLLAR}, kalici={k: I[f"kalici/{k}"] for k in KOLLAR}, davranis=I["davranis"], ana=f["ana"], gecikmeli=f["gecikmeli"],
             ozet=dict(silinmis={p: {k: olcum_ozeti(al[p][k]) for k in KOLLAR} for p in al}, bellekli={k: olcum_ozeti(acik[k]) for k in KOLLAR}),
             bellek_yarari={k: panel_farki(acik[k], al["ana"][k], boot) for k in KOLLAR},
             beceri={p: beceri_farki(al[p]["E"], al[p]["A"], boot) for p in al}, beceri_sayilari={p: {k: basarim_matrisi(al[p][k]).sum(0).tolist() for k in KOLLAR} for p in al},
             uyku={**{p: {k: uyku_ozeti(al[p][k]) for k in KOLLAR} for p in al}, "ana_bellekli": {k: uyku_ozeti(acik[k]) for k in KOLLAR}},
             sure=v["sure"], vram=v["vram"], oturum_sayisi=v["oturum_sayisi"], dunyalar=I["dunyalar"], kaynak_dosyalari=v["kaynak_dosyalari"])
    C["karar"] = karar_ver(C)
    return C


def rapor4_yaz(C, yapi):
    T = []
    z = T.append
    def tablo(bas, satir):
        z("| " + " | ".join(bas) + " |"); z("|" + "---|" * len(bas))
        for q in satir:
            z("| " + " | ".join(str(x) for x in q) + " |")
        z("")
    ar = lambda a, n: f"[{a[0]:+.{n}f}; {a[1]:+.{n}f}]".replace(".", ",")
    f2 = lambda x, n=2: f"{x['ortalama']:+.{n}f} ".replace(".", ",") + ar(x["ar95"], n)
    f3 = lambda x, n=2: ar(x["ar9833"], n)
    es = lambda x: f"{x:.1e}"
    pay = lambda a, b: f"{a}/{b}" + (f" ({yz(a / b)})" if b else "")
    K, plan, n64 = C["karar"], yapi["plan"], yapi["ayar"]["OLC_N"]
    n, ng = plan["PARTI"] * n64, plan["GEC_PARTI"] * n64
    z("# Dibekgoz 006B · Ders 4B: Hangi deneyim kalıcı öğrenmeye değer?\n")
    z(f"**Hüküm: {K['hukum']}.** {K['terfi']}\n")
    for q in K["yorum"]:
        z("- " + q)
    z(f"\nDeney `{C['deney']}` · {C['ortam']['aygit']} · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Bu pilotta bütün geçici izler kontrol amacıyla silindi; seçici budama veya özerk seçim sınanmadı.\n")
    z("## Birincil sonuç: izler silindikten sonra bölüm başına ödül\n")
    z("Eşli dünya farkı, ortalama [%95 aralık]. Kararlar yuvarlanmamış değerlerle verildi; tablo iki basamağa yuvarlıdır.\n")
    sat = lambda ks: [[f"{a}−{b}", f2(C["ana"][f"{a}−{b}"]["odul"]), f3(C["ana"][f"{a}−{b}"]["odul"]), f2(C["gecikmeli"][f"{a}−{b}"]["odul"])] for a, b in ks]
    tablo(["Birincil kıyas", f"Ana panel ({n} dünya)", "Düzeltilmiş %98,33", f"Gecikmeli panel ({ng} dünya)"], sat(KIYAS))
    tablo(["Keşifsel kıyas (hükme girmez)", "Ana panel", "%98,33", "Gecikmeli panel"], sat(KESIF))
    o = C["ozet"]["silinmis"]
    tablo(["Kol", "Ödül: ana, silinmiş", "Ödül: ana, bellekli", "Ödül: gecikmeli", "Yaşam: ana", "Yaşam: gecikmeli", "Ölüm/1.000 geçiş: ana"],
          [[f"{k} · {KOL_ADI[k]}", tr(o["ana"][k]["odul_ort"]), tr(C["ozet"]["bellekli"][k]["odul_ort"]), tr(o["gecikmeli"][k]["odul_ort"]), tr(o["ana"][k]["yasam_ort"], 1), tr(o["gecikmeli"][k]["yasam_ort"], 1),
            tr(o["ana"][k]["bin_geciste_olum"], 3)] for k in KOLLAR])
    z("## Hangi örnekler seçildi?\n")
    q = C["ortak"]["secim"]
    z(f"Seçim kuralı insan tasarımıdır; öğrenilmiş bir önem politikası değildir. Son {plan['SON']} güncellemenin her birinde kol başına {plan['ORNEK']} örnek. Geçerli havuz: {', '.join(map(str, q['havuz_boyutlari']))} / {yapi['ayar']['N'] * yapi['ayar']['T']} adım.\n")
    satir = lambda ad, x: [ad, yz(x["tehlike_orani"]), yz(x["olum_orani"]), yz(x["kazanc_orani"]), yz(x["olaysiz_orani"]), tr(x["dunya_ort"], 1), x["benzersiz_tehlike"], x["benzersiz_kazanc"], tr(x["olay_basina_ornek"]), x["en_cok_kapsama"], x["ardisik"], yz(x["uykuda_orani"])]
    tablo(["Kol", "Tehlike", "Ölüm", "Kazanç", "Olaysız", "Kaynak dünya", "Benzersiz tehlike olayı", "Benzersiz kazanç olayı", "Olay başına örnek", "Aynı olayda en çok", "Ardışık örnek çifti", "Uykuda"],
          [satir("Geçerli havuz", q["havuz"])] + [satir(k, q["kol"][k]) for k in "BCDEF"] + [satir("Tanı: E'nin puanı karıştırılmış", q["kol"]["tani"])])
    z("Paylar, 8 adımlık penceresinde olay bulunan örneklerin oranıdır; bir örnek hem tehlike hem kazanç taşıyabilir. Aynı olay birçok ardışık pencerede görünür: örnek sayısı bağımsız olay sayısı değildir. Tanı satırı eğitilmedi; havuza benzerliği tek başına nedensel kanıt sağlamaz. Uykuda seçilen eylem ortamca yok sayılır.\n")
    top = plan["SON"] * plan["ORNEK"]
    tablo(["Örnek örtüşmesi", *"CDEF"], [[a, *(yz(q["ortusme"][a + b] / top) if a < b else "" for b in "CDEF")] for a in "BCDE"])
    z("### Örnek bileşimi")
    z("Tanı seçimi, aynı havuzda aynı çekilişle E puanlarını örnekler arasında karıştırır. Bu tek karıştırma yalnız örnek bileşimini betimler. Tanı için ayrı öğrenci eğitilmez.")
    tablo(["Seçim", "Ortalama önem", "Ortalama tahmin hatası", "Olay içeren pencere"], [[ad, tr(q["kol"][k]["S"], 5), tr(q["kol"][k]["H"], 5), yz(1-q["kol"][k]["olaysiz_orani"])] for k,ad in (("E","E"),("F","F"),("tani","Puanı karıştırılmış E"))])
    z("## Yaşam ve beceriler\n")
    tablo(["E − A", "Ana", "Gecikmeli"], [[ad, *(f2(C[p]["E−A"][k], 1) for p in ("ana", "gecikmeli"))] for ad, k in (("Yaşam (adım)", "uzunluk"), ("Başarım", "basarim"), ("Su içme", "icme"), ("Beslenme", "yeme"),
          ("Demir", "demir"), ("Araç", "arac"), ("Yaratık hasarı", "hasar_yaratik"), ("Kritik susuzluğu giderme", "acil_su_cozulen"), ("Uykuda adım", "uyku"))])
    bs = C["beceri_sayilari"]
    for p, ad, m in (("ana", "Ana panel", n), ("gecikmeli", "Gecikmeli panel", ng)):
        tablo([f"Beceri · {ad}, silinmiş", *KOLLAR, "E − A"], [[b["beceri"], *(yz(bs[p][k][i] / m) for k in KOLLAR), f"{100 * b['fark']['ortalama']:+.1f} [{100 * b['fark']['ar95'][0]:+.1f}; {100 * b['fark']['ar95'][1]:+.1f}] puan".replace(".", ",")] for i, b in enumerate(C["beceri"][p])])
    du = K["dusen_beceri"]
    z(("Yerleşik becerilerde (A'da ≥ %80) en az 5 puanlık kayıp: " + "; ".join(f"{p}: {', '.join(v)}" for p, v in du.items() if v) if any(du.values()) else "Yerleşik becerilerde 5 puana ulaşan kayıp görülmedi. Bu, korunma kanıtı değildir")
      + ". Aralıklar 22 beceri için çoklu ölçüm düzeltmesi taşımaz. Craftax Classic zırh sunmaz.\n")
    z("## Uyku ve uyanma\n")
    z("Uyku fırsatı: " + HIPOTEZLER["uyku_firsati"] + " Resmî uyanma başarımı sağ uyanmayla aynı şey değildir: ortam, uyuyan öğrenciye zombi vurunca da, vuruş öldürücü olsa bile başarımı verir. Bu nedenle ikisi ayrı sayıldı.\n")
    for p, ad in (("ana", "Ana panel, silinmiş"), ("gecikmeli", "Gecikmeli panel, silinmiş")):
        u = C["uyku"][p]
        tablo([ad, *KOLLAR], [["Uyku fırsatı olan dünya", *(pay(u[k]["firsat_olan"], u[k]["dunya"]) for k in KOLLAR)], ["Uykuya giren", *(pay(u[k]["giren"], u[k]["dunya"]) for k in KOLLAR)],
              ["Uykuya hiç girmeyen", *(u[k]["hic_girmeyen"] for k in KOLLAR)], ["Resmî uyanma başarımı, bütün dünyalar", *(pay(u[k]["resmi"], u[k]["dunya"]) for k in KOLLAR)],
              ["Resmî uyanma, uykuya girenlerde", *(pay(u[k]["resmi"], u[k]["giren"]) for k in KOLLAR)], ["En az bir kez sağ uyanan, girenlerde", *(pay(u[k]["sag_uyanan"], u[k]["giren"]) for k in KOLLAR)],
              ["Sağ uyanmadan uykuda ölen", *(u[k]["giren_uyanmadan_uykuda_olen"] for k in KOLLAR)], ["Sağ uyanmadan süre sınırına gelen", *(u[k]["giren_uyanmadan_kesilen"] for k in KOLLAR)],
              ["Resmî başarımı var ama sağ uyanmamış", *(u[k]["resmi_ama_sag_uyanmamis"] for k in KOLLAR)],
              ["Uyku sayısı → dinç / bölünerek uyanma / ölüm / kesilme", *("{uykuya_giris} → {uyanma_dinc} / {uyanma_bolunme} / {uykuda_olum} / {uykuda_kesilen}".format(**u[k]["toplam"]) for k in KOLLAR)]])
    ea = {p: (C["uyku"][p]["E"], C["uyku"][p]["A"]) for p in ("ana", "gecikmeli")}
    fark = lambda a, b: "ölçülmedi" if a is None or b is None else f"{100 * (a - b):+.1f} puan".replace(".", ",")
    z("E − A: " + "; ".join(f"{ad} panelde uykuya giren oranı {fark(e['giren'] / e['dunya'], a['giren'] / a['dunya'])}, resmî başarım {fark(e['resmi_oran'], a['resmi_oran'])}, girenlerde sağ uyanma {fark(e['sag_giren_orani'], a['sag_giren_orani'])}"
      for ad, (e, a) in (("ana", ea["ana"]), ("gecikmeli", ea["gecikmeli"]))) + ". Uykuya girme, ölüm veya fırsat değişimi tek başına unutma diye yorumlanamaz.\n")
    z("## Davranış aktarımı (serbest oyundan ayrı)\n")
    d = C["davranis"]
    tablo(["Kol, bellek silinmiş", "Tam öğretmene KL", "Yalnız uyanık KL", "Aynı en olası eylem", "Değer sapması (A'dan)", "Risk sapması (A'dan)", "Değer sapması (öğretmenden)", "Risk sapması (öğretmenden)"],
          [[k, tr(q["tam_ogretmene"]["kl"], 5), tr((q["uyanik_tam_ogretmene"] or {}).get("kl"), 5), yz(q["tam_ogretmene"]["en_olasi_eylem_uyusmasi"]), tr(q["deger_sapmasi"], 4), tr(q["risk_sapmasi"], 4), tr(q["deger_sapmasi_ogretmenden"], 4),
            tr(q["risk_sapmasi_ogretmenden"], 4)] for k, q in d["kol"].items()])
    ara = KIYAS + KESIF + (("B", "F"),)
    tablo(["Kolların politikaları arasındaki KL", *(f"{a}−{b}" for a, b in ara)], [["Ortak gözlem", *(tr(d["kollar_arasi"][f"{a}−{b}"]["kl"], 5) for a, b in ara)]])
    z("B−F yalnız betimleyici bir kıyastır. Aday havuzu ve ortak rastgele sayı kullanımı E−F ile aynı koşullarda değildir.\n")
    z("KL küçüldü diye beceri veya özgül anı aktarıldı denemez. Öğretmen öğrencinin kendi politikasıdır; yanlış kararları da taklit edilir.\n")
    z("## Yeni bellek açıkken\n")
    tablo(["Kol", "Açık − silinmiş ödül, ana panel", "Açık − silinmiş yaşam"], [[k, f2(x["odul"]), f2(x["uzunluk"], 1)] for k, x in C["bellek_yarari"].items()])
    z("## Bütünlük\n")
    s, p = C["sinama"], C["prova"]
    tablo(["Sınama", "Sonuç"], [["Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark", es(p["ders3_ppo_ile_fark"]["en_buyuk"])],
          ["Risk tahmini eylemden önceki gözlemden yeniden hesaplanınca fark", es(p["risk_eylem_oncesi_fark"])],
          ["Resmî iki kümede ödül (ders 3)", " · ".join(f"{q['odul']:.2f} ({q['ders3_odul']:.2f})".replace(".", ",") for q in C["tekrar"].values())],
          ["Maskeyle kapatma ile fiziksel silme farkı", es(s["maske_ile_fiziksel_silme_farki"])], ["Silinmişken içerik değişince fark", es(s["silinmisken_icerik_degisince_fark"])],
          ["Boş bellekte okuma ağırlığı", es(s["bos_bellekte_okuma_agirligi"])], ["Beş kolun ağırlıkları geri alınınca A'dan en büyük fark", es(max(s["geri_alininca_A_farki"].values()))],
          ["Temiz CPU sürecinde en büyük fark (aktarım sonrası / gecikmeli)", es(max(s["temiz_surec_farki"].values())) + " / " + es(max(C["gecikmeli_kontrol"].values()))],
          ["Panel, eğitim ve 4A dünyaları", f"{sum(x['n'] for x in C['dunyalar']['ozet'].values())} başlangıç, çakışma yok"],
          ["Teknik denetimler", "hepsi tam" if all(v is True for v in C["teknik"].values()) else "EKSİK"], ["Ana kayıt ve ders arşivleri", "başta ve sonda aynı SHA-256"]])
    z("## Maliyet\n")
    q, a4 = C["ortak"], C["aktarim"]
    tablo(["Aşama", "Süre", "Ayrıntı"], [["Ortak öğrenme ve seçim", f"{q['sure_sn']:.0f} sn", f"{plan['ORTAK']} PPO, {q['say']['gecis']} geçiş, {q['say']['yazma']} bellek yazma"],
          *[[f"Aktarım {k}", f"{a4[k].get('sure_sn', a4[k].get('atil_kopya_sure_sn'))} sn", "atıl kopya, ağırlık değişmedi" if k == "A" else f"{a4[k]['guncelleme']} yardımcı güncelleme, KL {a4[k]['ilk_kl']:.5f} → {a4[k]['son_kl']:.5f}"] for k in KOLLAR],
          ["Kısa dayanıklılık eğitimi", f"{sum(x['sure_sn'] for x in C['kalici'].values()):.0f} sn", f"kol başına {plan['KALICI']} PPO, {C['kalici']['A']['gecis']} geçiş"],
          ["Ölçümler", f"{sum(C['sure'].get(k, 0) for k in ('tekrar', 'ana', 'gecikmeli')):.0f} sn", f"en yüksek VRAM {C['vram']} · oturum {C['oturum_sayisi']}"]])
    z("## Sınırlar\n")
    for x in ("Tek eğitim akışı ve tek örnekleme çekilişi var. Aralıklar yalnız test dünyası çeşitliliğini kapsar; eğitim ve seçim rastlantısını kapsamaz.",
              "Seçim kuralı sabit ve insan tasarımıdır. Önem puanı bir eylemin doğru olduğunu söylemez.",
              "Öğretmen, kayıp ve bütçe bütün kollarda aynıdır. Öğretmenin kendi hatasını düzeltmesi bu derste sınanmadı; Ders 4C hipotezidir.",
              f"Gecikmeli panel yalnız {plan['KALICI']} ek PPO güncellemesi sonrasını ölçer: kısa dayanıklılıktır, uzun süreli kalıcılık değildir.",
              f"{n} ve {ng} dünya küçük ödül farklarını kesin ayırmayı garanti etmez."):
        z("- " + x)
    z(f"\n## Ders 4C önerisi\n\n{K['ders4c']}\n\nDers 4C kendiliğinden başlamaz.\n")
    z(f"Kod `{C['kod'][0]}` (`{C['kod'][1]}`) · JAX {C['ortam']['jax']} · Craftax {C['ortam']['craftax']} · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.")
    return "\n".join(T) + "\n"


def readme4_taslak(C):
    K = C["karar"]
    f2 = lambda x: f"{x['ortalama']:+.2f} [{x['ar95'][0]:+.2f}; {x['ar95'][1]:+.2f}]".replace(".", ",")
    return "\n".join(["<!-- Yayımlanmadı. Mustafa Akbaş onaylarsa README'ye eklenecek taslak. -->",
        f"| Ders 4B | Yeniden işlenecek deneyimin seçimi altı eşlenmiş kopyada sınandı. Hüküm: {K['hukum']}. Silme sonrası ödül farkı E−F {f2(C['ana']['E−F']['odul'])}, E−A {f2(C['ana']['E−A']['odul'])}, E−B {f2(C['ana']['E−B']['odul'])}.{' Zarar uyarısı var.' if K['zarar_uyarisi'] else ''} |",
        "| Araştırma öğrencisi | Değişmedi. 3. ders sonu öğrencisi korunuyor. |", f"| Sıradaki iş | Ders 4C önerisi · {K['ders4c']} |", ""])


RAPOR_DOSYALARI = ("Ders4B.json", "Ders4B.md", "README_Ders4B_taslak.md")


def duzgun(x):
    """JSON gösterimi için 10 ondalık. Kararlar bundan önce, yuvarlanmamış değerlerle verilir; bu adım yalnız dosyayı bire bir yeniden üretilebilir kılar."""
    if isinstance(x, dict):
        return {k: duzgun(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [duzgun(v) for v in x]
    return round(x, 10) if isinstance(x, float) and abs(x) > 1e-4 else x


def rapor_uret(v, yapi):
    C = sonuc_kur(v, yapi)
    return C, {"Ders4B.json": json.dumps(duzgun(C), ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode(),
               "Ders4B.md": rapor4_yaz(C, yapi).encode(), "README_Ders4B_taslak.md": readme4_taslak(C).encode()}


def veri_dosyalari():
    return ["yapilandirma.json", "durum.json", "ortak.npz"] + [f"kol_{k}_{s}.npz" for k in KOLLAR for s in ("temiz", "gecikmeli_temiz", "son")]


def raporu_bitir(klasor, kaynak, yapi, v, kanca=lambda ad: None):
    v, yapi = json.loads(json.dumps(v, sort_keys=True)), json.loads(json.dumps(yapi, sort_keys=True))     # Rapor, diskten okunan kayıtla aynı sırada üretilir.
    # Önce veri: bütün arşivler ölçümde kullanılan özetleriyle karşılaştırılır. Rapor ancak sonra yazılır.
    eksik = [a for a in veri_dosyalari() if not (klasor.yol / a).is_file()]
    if eksik:
        raise DersHatasi("Beklenen dosyalar eksik; tamamlandı işareti yazılmadı: " + ", ".join(eksik))
    if klasor.json_oku("durum.json")["isler"] != v["isler"]:
        raise BozukKayit("Durum dosyası bellekteki sonuçla aynı değil.")
    for k in KOLLAR:
        for tur, isad in (("temiz", "aktarim"), ("gecikmeli_temiz", "kalici")):
            ham, bilgi = (klasor.yol / f"kol_{k}_{tur}.npz").read_bytes(), v["isler"][f"{isad}/{k}"]
            if hashlib.sha256(ham).hexdigest() != bilgi["dosya_sha256"] or temiz_ac(ham)[1]["agirlik"] != bilgi["agirlik"]:
                raise BozukKayit(f"kol_{k}_{tur}.npz ölçümden sonra değişti.")
        ham, bilgi = (klasor.yol / f"kol_{k}_son.npz").read_bytes(), v["isler"][f"kalici/{k}"]
        if hashlib.sha256(ham).hexdigest() != bilgi["son_sha256"]:
            raise BozukKayit(f"kol_{k}_son.npz kayıtlı özetle aynı değil.")
        d, m, _ = arsiv_ac(ham)
        if m["kol"] != k or m["deney"] != klasor.yol.name or any(d[q].any() for q in d if q.startswith("bellek/")) or agirlik_id({ad[4:]: x for ad, x in d.items() if ad.startswith("par/")}) != bilgi["agirlik"]:
            raise BozukKayit(f"kol_{k}_son.npz temiz paketle uyuşmuyor veya belleği boş değil.")
    if ozet_dosya(klasor.yol / "ortak.npz") != v["ortak"]["dosya_sha256"]:
        raise BozukKayit("ortak.npz kayıtlı özetle aynı değil.")
    kanca("son_arsiv")
    C, dos = rapor_uret(v, yapi)
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    try:
        klasor.yaz("Dibekgoz_006B_Ders4B_T4.py", kendi_kodu().encode())
    except DersHatasi:
        pass
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(), *RAPOR_DOSYALARI]}, kaynak_dosyalari=kaynak.iz))
    goster(C, klasor)
    return C


def goster(C, klasor):
    m = (klasor.yol / "Ders4B.md").read_text("utf-8").split("\n## Yaşam ve beceriler")[0]
    yaz("\n" + m + f"\n… Raporun tamamı: Dibekgoz/006B/Ders4B/{klasor.yol.name}/Ders4B.md")
    yaz(f"\n✔ TAMAMLANDI · hüküm: {C['karar']['hukum']}{' · ZARAR UYARISI' if C['karar']['zarar_uyarisi'] else ''} · ana öğrenci ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · Ders 4C başlatılmadı · GitHub'a gönderim yok")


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


# ═════════════ 16 · Giriş ═════════════
def basla():
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4B · hangi deneyim kalıcı öğrenmeye değer?")
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. Önceki derslerin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    deney, _ = kimlik_kur(AYAR, PLAN, KAYNAK)
    if not (kok / "Ders4B" / deney / "TAMAM.json").is_file():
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
        temiz_surec() if os.environ.get("DIBEKGOZ_4B_TEMIZ") else basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None