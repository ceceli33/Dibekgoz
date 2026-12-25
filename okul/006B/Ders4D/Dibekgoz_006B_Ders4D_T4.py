# AkbasCore · Dibekgoz 006B · Ders 4D · Aynı andan karşılaştırmalı öğrenme ve ek sinir yolu · Tek hücre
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

KOD_SURUMU = "006B-Ders4D-1.1"
KOD_OZETI = "3c3bfac6b2975531"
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
        logit = x @ p["eylem_w"] + p["eylem_b"]
        if "yol_u" in p:            # Ek sinir yolu yalnız x'i görür: gizli dünya bilgisi, etiket veya yeni depolama girmez. maske[3] = 0 yolu kapatır.
            y = jnp.tanh(x @ p["yol_u"] + p["yol_b"])
            logit = logit + (maske[3] if maske.shape[0] > 3 else 1.) * (y @ p["yol_v"])
        cik = (logit, (x @ p["deger_w"] + p["deger_b"])[:, 0], x @ p["risk_w"] + p["risk_b"], w)
        return cik, dict(h=h, x=x, eski=eski, yeni=yeni)

    def ag(p, B, maske, o, gecici):
        return ag_tam(p, B, maske, o, gecici)[0]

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
        """3. dersin güncellemesi aynen; ek olarak eylem öncesi gözlem, bağlam ve risk tahmini, gerçekleşen olaylar ve ham avantaj döner. Bunlar öğrenci girdisi değildir."""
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
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k), olcu, dict({x: R[x] for x in ("obs", "gecici", "a", *IZ_ALANLARI)}, av=av)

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
        jax=jax, jnp=jnp, env=env, P=P, A=A, ag=ag, kayip=kayip, eski_oku=eski_oku, bellek_yaz=bellek_yaz, sonuclar=sonuclar, oyna=oyna, oyna_k=oyna_k, guclu=guclu, gae=gae,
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


# ═════════════ 6 · Ders 4D yapılandırması: ölçümden önce kaydedilir ═════════════
DENEY_SEMA = "dibekgoz-006b-4D-arastirma/1"      # Ana kayıt şemasından bilerek farklı: ana kayıt sanılamaz.
TEMIZ_SEMA = "dibekgoz-006b-4D-temiz-agirlik/1"
KAYNAK = dict(
    npz="4bd0ab17eeee92693938dba39293a6a0fa8fa1f776911394bc4fdf48fb170445",
    agirlik="24da26067c7eb7b70bff09863da66149fda59a1ba8f601a471b2277aae8989d4",
    guncelleme=34994, gecis=286670848, adam=279952, ders=3, parametre=97618)
PLAN = dict(
    ORTAK=32, SON=4, ORNEK=512,                  # ortak PPO; örnek alınan son güncelleme; güncelleme başına ortak örnek
    ADAY=3, DAL_TEKRAR=2, DAL_UFUK=16,           # karşılaştırmalı prova: 3 ilk eylem × 2 bağımsız tekrar × 16 adım
    DAL_GRUP=64,                                 # aynı anda dallanan an sayısı; anahtarlar örneğe bağlı olduğundan örnekleri değiştirmez
    BETA=.5, KIRP_Z=2., RMS_ALT=1e-8,            # hedef düzeltmesi
    YOL=16,                                      # ek sinir yolunun genişliği: 128×16 + 16 + 16×17 = 2.336 parametre
    MB=128, YGECIS=2, YLR=1e-4, YGRAD=.5,        # yardımcı aktarım: 2.048 örnek / 128 × 2 = 32 güncelleme
    TEKRAR=3, KALICI=16,                         # ek öğrenme tekrarı; tekrar başına kol başına olağan PPO güncellemesi
    PARTI=8, GEC_PARTI=4,                        # 64'lük parti: ana panel 512, tekrar başına gecikmeli panel 256 dünya
    PANEL_ADIM=512, PANEL_DUNYA=4,               # ortak gözlem paneli: 2.048 gözlem
    BENZER=.99, KOMSU=16,                        # geçmiş tanısı: temsil benzerliği eşiği ve dışlanan zaman komşuluğu
    BOOT=20000)
ANAHTAR = dict(ana=9044011, gecikmeli_1=9044021, gecikmeli_2=9044022, gecikmeli_3=9044023, kalici_1=9044031, kalici_2=9044032, kalici_3=9044033, gozlem=9044013,
               ornek=9044041, aday=9044042, dal=9044043, karistirma=9044044, sira=9044045, yol=9044046, bootstrap=9044047, prova=9044049)
# 4A, 4B ve 4C'de kullanılmış dünya anahtarları: yalnız çakışma denetimi içindir, ölçümde kullanılmaz.
ESKI_PANEL = {904001: 2, 904101: 2, 904102: 2, 904103: 16, 904901: 2, 9042011: 8, 9042012: 4, 9042029: 2, 9043011: 8, 9043012: 4, 9043029: 2}
ESKI_EGITIM = (904201, 904301, 9042013, 9042014, 9043013, 9043014)
KOLLAR = ("A", "B", "C", "D", "E", "F", "G")
KOL_ADI = dict(A="mevcut ağ, ek aktarım yok", B="mevcut ağ + GAE düzeltmesi", C="mevcut ağ + karşılaştırmalı hedef", D="genişletilmiş ağ + GAE düzeltmesi",
               E="genişletilmiş ağ + karşılaştırmalı hedef (birincil aday)", F="genişletilmiş ağ + karıştırılmış karşılaştırma", G="genişletilmiş ağ + düzeltmesiz öğretmen")
GENIS = ("D", "E", "F", "G")
HEDEF_KOL = dict(B="gae", C="kar", D="gae", E="kar", F="ters", G="duz")       # B ile D ve C ile E bire bir aynı hedefi kullanır
BELLEKLI_KOL = ("A", "C", "E")
KIYAS = (("E", "A"), ("E", "C"), ("E", "D"), ("E", "F"))
KESIF = (("C", "B"), ("D", "B"), ("E", "G"))
EGITILEN = ("orta_w", "orta_b", "eylem_w", "eylem_b")    # orta_w içinde yeni okumaya ait son 21 satır donuktur
YOL_PAR = ("yol_u", "yol_b", "yol_v")                    # y = tanh(x @ yol_u + yol_b); logits += y @ yol_v
TUM_ACIK, YENI_KAPALI, YOL_KAPALI = (1., 1., 1.), (1., 1., 0.), (1., 1., 0., 0.)       # maske = [eski alarm, eski izler, yeni bellek(, ek yol)]
KURAL = dict(
    havuz="4C ile aynı: 8 adımlık penceresi tam ve eylemden önce uyanık adımlar. Seçim alternatif sonuçlara bakmaz.",
    an="Aynı blok başlangıcından salt okunur ikinci geçiş, ilk geçişin anahtar bölme sırasıyla. Eylem öncesi tam dünya durumu yalnız RAM'de tutulur.",
    aday="Gerçek eylem + o andaki bellekli politikanın kalan 16 eyleminden Gumbel ile geri koymadan 2 eylem.",
    dal="Her aday 2 bağımsız tekrarda, ilk eylem dahil en çok 16 adım. Aynı tekrarda üç dal aynı çevre ve politika rastgele sayılarını kullanır. Politika, bellek ve ağırlıklar donuktur; belleğe yazma yoktur.",
    getiri="Yalnız ortam ödüllerinin gamma=0,99 ile iskontolu toplamı. Ölümde durur; süre sınırında üç dalın ufku birlikte kısalır. Değer eklenmiş getiri yalnız tanıdır.",
    kar="delta = tekrar ortalaması − üç adayın ortalaması; s = 512'lik blokta kök(ortalama(delta²)); z = kırp(delta / s, ±2); s ≤ 1e−8 ise z = 0; diğer 14 eylemde 0; hedef = log_softmax(L + 0,5 · z17).",
    gae="4C formülü: z = kırp(ham GAE / uygun havuzun RMS'i, ±2), yalnız gerçek eylemde.",
    ters="E'nin üç z değeri örnek başına sabit anahtarla 1 veya 2 konum döndürülür; eylemler ve L aynı kalır.", duz="L, düzeltmesiz.",
    yol="U ortogonal (sabit tohum), b ve V sıfır: başlangıç davranışı aynıdır. D, E, F ve G aynı U ile başlar. Yolun ana Adam momentleri sıfırdan, kendi sayacıyla başlar.",
    not_="Dallanma, araştırma sırasında simülatör kullanan bir eğitim provasıdır. Öğrencinin öğrenilmiş dünya modeli yoktur; serbest oyunda dallanamaz. Ek yolu araştırmacı ekledi.")
YAKIN_KL = 1.24e-4            # 4B'de E−F politika uzaklığı: bu kadar yakın iki kopya 16 PPO sonra 0,51 ödül ayrılmıştı
UYUM_PAYI = .05
HIPOTEZLER = dict(
    yakin_politika="Aktarım sonunda, ortak gözlemlerde bir birincil çiftin politikaları arasındaki KL 4B'nin E−F değerinden (0,000124) küçükse 'neredeyse aynı' uyarısı yazılır. Uyarı hükmü değiştirmez; KL müdahale gücünün tam ölçüsü değildir.",
    uyum_esigi="'E eğitim örneklerine C'den daha iyi uydu' yalnız karşılaştırmalı hedefe kalan KL en az %5 daha küçükse yazılır.",
    birincil="Üç ek öğrenme tekrarının (16 olağan PPO) sonunda, yeni bellek silinmişken E kolunun bölüm ödülü A, C, D ve F kollarından yüksektir. Birincil aday E'dir; sonuç görülünce değiştirilmez.",
    ozet_kurali="Genel fark, üç tekrar ortalamasının eşit ağırlıklı ortalamasıdır. Bootstrap her tekrar içinde dünya çiftlerini örnekler; aralıklar gerçekleşen üç tekrara koşulludur.",
    olumlu_pilot="Dört gecikmeli farkın Bonferroni düzeltmeli %98,75 yuvarlanmamış alt sınırı > 0; her kıyasta üç tekrarın en az ikisi > 0; ana silinmiş panelde dört ortalama > 0; teknik denetimler tam; hedef ayrışmış.",
    olumsuz_isaret="Dört gecikmeli farktan birinin düzeltilmiş üst sınırı < 0.",
    gecersiz="Teknik denetimlerden biri tam değilse. Eksik, fazla, yinelenen veya sonlu olmayan ölçümde hüküm üretilmez.",
    ayrismadi="Karşılaştırma sinyali tümüyle sıfırsa veya E ile F hedefleri tamamen aynıysa.",
    belirsiz="Kalan durumlar. 'Fark yok' veya 'eşdeğer' diye yazılmaz.",
    ihtiyat="E−A veya E−C yaşam ortalaması ana veya gecikmeli panelde < 0, ya da A'da ≥ %80 olan bir beceride E'nin ≥ 5 yüzde puan kaybı. Tekrar bazında da gösterilir. Hükümden bağımsızdır.",
    kesifsel="C−B, D−B, E−G, (E−D)−(C−B) etkileşimi ve yol açma/kapama hükme girmez.",
    bilgi_esigi="Mimari öneri kuralı: üç adayın eşit getirdiği örnek payı > %50 ise, iki tekrarda da tek en iyi aday bulunan örneklerde uyuşma < %50 ise veya çapraz doğrulanmış kazancın %95 alt sınırı ≤ 0 ise 'öğrenme sinyali zayıf' yazılır ve kapasite sonucu çıkarılmaz.",
    uyku_firsati="Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir.",
    egitim_rastlantisi="Üç tekrar yalnız ek öğrenmenin rastlantısını çeşitlendirir. Ortak öğrenci, dal hedefleri ve aktarım paylaşılır; üç bağımsız tam eğitim değildir ve eğitim değişkenliğini güvenilir biçimde ölçmez.",
    ortak_baslangic="Ortak 32 güncelleme, 3. ders öğrencisinin 4A, 4B ve 4C ile aynı deterministik devamıdır; yeni bir bağımsız eğitim değildir.",
    tekrar_esigi="Resmî iki kümede ortalama ödül 1,0'dan veya yaşam 100 adımdan çok saparsa deney durur.",
    eylem_bagi="İkinci geçiş ilk geçişte kaydedilen eylemlerle yürür ve dünya bire bir aynı çıkmalıdır. Eylemin yeniden örneklenmesi blok başına en çok 2/8.192 adımda ayrılabilir: iki GPU derlemesi arasında ~1e−6 logit farkı böyle bir bağı değiştirebilir. Fazlası deneyi durdurur.")


def kimlik_kur(A, plan, kaynak):
    y = dict(kaynak=kaynak, kod=[KOD_SURUMU, KOD_OZETI], ayar=A, plan=plan, anahtarlar=ANAHTAR, eski_panel_anahtarlari={str(k): v for k, v in ESKI_PANEL.items()}, eski_egitim_anahtarlari=list(ESKI_EGITIM),
             kural=KURAL, hipotezler=HIPOTEZLER, kollar=KOL_ADI, genis=list(GENIS), hedef_kol=HEDEF_KOL, kiyas=[list(k) for k in KIYAS], kesif=[list(k) for k in KESIF],
             esikler=dict(TOL=TOL, TEMIZ_TOL=TEMIZ_TOL, LP_TOL=LP_TOL, AV_TOL=AV_TOL, EYLEM_SAPMA=EYLEM_SAPMA, YAKIN_KL=YAKIN_KL, UYUM_PAYI=UYUM_PAYI))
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
        """4A, 4B ve 4C deney klasörleri de yalnız okunur; bütün dosyaları özetle izlenir."""
        return {str(p.relative_to(self.kok)): ozet_dosya(p) for d in ("Ders4A", "Ders4B", "Ders4C") for p in sorted((self.kok / d).rglob("*"))
                if p.is_file() and p.suffix in (".npz", ".json", ".md", ".py") and p.name != "oturum.json" and not p.name.startswith(".")}

    def denetle(self):
        if self.izle() != self.iz or self.eski_izle() != self.eski_iz:
            raise Cakisma("Drive'daki ana kayıt, ders arşivleri veya 4A/4B/4C klasörleri deney sırasında değişti. Bu kod onlara yazmaz. Deney durduruldu.")


def ozet_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ═════════════ 8 · Deney klasörü: tek yazma kapısı ═════════════
OTURUM_SINIRI = 900
class Klasor:
    """Bütün yazmalar buradan geçer ve yalnız Ders4D/<deney>/ altına gider."""
    def __init__(self, kok, deney, makine=None):
        self.ust = Path(kok).resolve() / "Ders4D"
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


# ── Mimari: eski 97.618 parametre veya eski + 2.336 parametrelik ek yol ──
def genis_mi(par):
    return any(k in par for k in YOL_PAR)


def mimari_adi(par):
    return f"{'genis' if genis_mi(par) else 'mevcut'}-{int(sum(np.size(v) for v in par.values()))}"


def egitilen(par):
    return EGITILEN + (YOL_PAR if genis_mi(par) else ())


def yol_baslangici(M):
    """Dört geniş kolun ortak başlangıcı. V sıfır olduğundan ilk ileri geçiş eski ağla aynıdır; U sıfır olmadığından V öğrenebilir."""
    G, Y = M.A["GIZLI"], M.PLAN["YOL"]
    q, _ = np.linalg.qr(np.random.default_rng(ANAHTAR["yol"]).normal(size=(G, Y)))
    return dict(yol_u=M.jnp.asarray(q.astype(np.float32)), yol_b=M.jnp.zeros(Y, M.jnp.float32), yol_v=M.jnp.zeros((Y, 17), M.jnp.float32))


def genislet(M, par):
    return dict(par, **yol_baslangici(M))


def daralt(par):
    return {k: v for k, v in par.items() if k not in YOL_PAR}


def adam_genislet(M, ad, par):
    """Eski momentler ve sayaç bire bir korunur. Yolun momentleri sıfırdır ve kendi sayacıyla (t_yol) düzeltilir."""
    z = {k: M.jnp.zeros_like(par[k]) for k in YOL_PAR}
    return dict(m=dict(ad["m"], **z), v=dict(ad["v"], **z), t=ad["t"], t_yol=M.jnp.zeros((), M.jnp.int32))


def sablon_par(M, genis):
    y = dict(M.par0)
    return genislet(M, y) if genis else y


def sablona_uyar(M, par):
    b = sablon_par(M, genis_mi(par))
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
    """F kolu: her örneğin üç düzeltmesi 1 veya 2 konum döner. Hiçbir aday kendi değerini almaz; eşit değerler eşit kalabilir."""
    k = np.random.default_rng([ANAHTAR["karistirma"] if anahtar is None else anahtar, no]).integers(1, z.shape[1], size=len(z))
    return z[np.arange(len(z))[:, None], (np.arange(z.shape[1])[None] + k[:, None]) % z.shape[1]]


def dal_kur(M):
    """Salt okunur JAX işlemleri: aynı ana dönüş, tek dünyayı yeniden oynatma, aday çekme ve karşılaştırmalı dallar."""
    jax, jnp, A, plan = M.jax, M.jnp, M.A, M.PLAN
    lax, N, T, tm = jax.lax, A["N"], A["T"], jax.tree_util.tree_map
    ACIK = jnp.array(TUM_ACIK, jnp.float32)
    J, R, H, SINIR = plan["ADAY"], plan["DAL_TEKRAR"], plan["DAL_UFUK"], int(M.P.max_timesteps)

    def geri_don(S, iz, ts, ns):
        """Blok başından ikinci geçiş. PPO yok, sayaç yok, bellek yazımı yok. Yalnız seçilen anların eylem öncesi ve sonrası durumu saklanır."""
        p, B = S["par"], S["bellek"]
        _, kr, _ = jax.random.split(S["anahtar"], 3)

        def al(d, o, gc, o2, d2, e, k2):
            return dict(once=dict(dunya=tm(lambda x: x[ns], d), obs=o[ns], gecici=gc[ns]), sonra=dict(dunya=tm(lambda x: x[ns], d2), obs=o2[ns], odul=e["odul"][ns], bitti=e["bitti"][ns], olum=e["olum"][ns], sure=e["sure"][ns], fark=e["fark"][ns]),
                        anahtar=jax.random.split(k2, N)[ns])

        def adim(c, x):
            d, o, gc, kap = c
            t, k, z = x
            k1, k2, k3 = jax.random.split(k, 3)
            ay = jax.random.categorical(k1, M.ag(p, B, ACIK, o, gc)[0]).astype(jnp.int32)
            o2, d2, e = M.oyna(k2, d, o, z["a"], N)
            m = ts == t
            kap = tm(lambda y, q: jnp.where(m.reshape((-1,) + (1,) * (y.ndim - 1)), y, q), al(d, o, gc, o2, d2, e, k2), kap)
            ayri = sum((e[q] != z[q]).sum() for q in ("bitti", "olum", "sure", "yeme", "icme"))
            fark = jnp.stack([jnp.abs(o - z["obs"]).max(), jnp.abs(gc - z["gecici"]).max(), jnp.abs(e["odul"] - z["odul"]).max(), jnp.abs(e["hasar"] - z["hasar"]).max()])
            b = e["bitti"]
            o3, d3 = lax.cond(b.any(), lambda: M.sec(b, M.dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            return (d3, o3, M.gecici_yap(z["a"], e["fark"]) * (1 - b.astype(jnp.float32))[:, None], kap), dict(eylem=(ay != z["a"]).sum().astype(jnp.int32), ayri=ayri.astype(jnp.int32), fark=fark)
        d0, o0, g0 = S["dunya"], S["obs"], S["gecici"]
        k0 = jax.random.split(kr, T)
        o1, d1, e1 = M.oyna(k0[0], d0, o0, iz["a"][0], N)
        bos = tm(jnp.zeros_like, al(d0, o0, g0, o1, d1, e1, k0[0]))
        (d, o, gc, kap), s = lax.scan(adim, (d0, o0, g0, bos), (jnp.arange(T), k0, iz))
        return kap, dict(dunya=d, obs=o, gecici=gc), dict(eylem=s["eylem"].sum(), ayri=s["ayri"].sum(), fark=s["fark"].max(0))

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
        c0 = (d0, o0, g0, jnp.ones(n, bool), dict(G=sifir, adim=isl, olum=jnp.zeros(n, bool), sure=jnp.zeros(n, bool), hasar=sifir, yeme=isl, icme=isl))
        kup = lambda x: x.reshape((g, J, R) + x.shape[1:])

        def adim(c, s):
            d, o, gc, canli, t = c
            k = jax.vmap(lambda q: jax.random.split(jax.random.fold_in(q, s)))(kt)
            a = jnp.where(s == 0, a0, jax.vmap(jax.random.categorical)(k[:, 1], M.ag(p, B, ACIK, o, gc)[0]).astype(jnp.int32))
            m = canli & (s < ufuk)
            mf, mi = m.astype(jnp.float32), m.astype(jnp.int32)
            o2, d2, e = M.oyna_k(k[:, 0], d, o, a, n)
            t = dict(G=t["G"] + jnp.float32(A["GAMMA"]) ** s.astype(jnp.float32) * e["odul"] * mf, adim=t["adim"] + mi, olum=t["olum"] | (m & e["olum"]), sure=t["sure"] | (m & e["sure"]),
                     hasar=t["hasar"] + e["hasar"] * mf, yeme=t["yeme"] + e["yeme"] * mi, icme=t["icme"] + e["icme"] * mi)
            # İlk eylemler gerçekten farklı bir sonraki gözleme veya duruma götürdü mü? (aday çiftleri)
            es = lambda x: jnp.stack([(kup(x)[:, u] == kup(x)[:, v]).reshape(g, R, -1).all(-1) for u, v in CIFT3], 1)
            ayni = dict(obs=es(o2), durum=jnp.stack([es(q) for q in jax.tree_util.tree_leaves(d2)]).all(0))
            d, o, gc = M.sec(m, (d2, o2, M.gecici_yap(a, e["fark"])), (d, o, gc))
            return (d, o, gc, m & ~e["bitti"], t), ayni
        (d, o, gc, _, t), ayni = lax.scan(adim, c0, jnp.arange(H))
        V = M.ag(p, B, ACIK, o, gc)[1] * (1 - t["olum"].astype(jnp.float32))
        son = dict(t, GV=t["G"] + jnp.float32(A["GAMMA"]) ** t["adim"].astype(jnp.float32) * V, ufuk=ufuk, can=d.player_health, besin=d.player_food, su=d.player_drink, enerji=d.player_energy,
                   basarim=d.achievements.sum(1).astype(jnp.int32) - d0.achievements.sum(1).astype(jnp.int32))
        return dict({k: kup(v) for k, v in son.items()}, ayni_obs=ayni["obs"][0], ayni_durum=ayni["durum"][0])
    return SimpleNamespace(geri_don=jax.jit(geri_don), tek_oyna=jax.jit(tek_oyna), ornek_anahtari=ornek_anahtari, aday_cek=jax.jit(aday_cek), dallan=jax.jit(dallan))


CIFT3 = ((0, 1), (0, 2), (1, 2))
IZ_DONUS = ("a", "obs", "gecici", "odul", "hasar", "bitti", "olum", "sure", "yeme", "icme")


def ana_don(M, X, S, S2, R, sec):
    """Seçilen anların tam dünya durumunu yeniden kurar ve üç bağımsız yoldan doğrular. Uyuşmazlıkta deney durur."""
    jax, jnp, N = M.jax, M.jnp, M.A["N"]
    ts, ns = np.asarray(sec) // N, np.asarray(sec) % N
    kap, uc, s = X.dal.geri_don(S, {k: R[k] for k in IZ_DONUS}, jnp.asarray(ts), jnp.asarray(ns))
    s = {k: np.asarray(v) for k, v in s.items()}
    tam, en = agac_farki(uc, {k: S2[k] for k in ("dunya", "obs", "gecici")})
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
    if not all(np.isfinite(d[k]).all() for k in ("G", "GV", "hasar")):
        raise DersHatasi("Dallarda sonlu olmayan getiri var. Deney durduruldu.")
    aday = np.asarray(aday)
    if (np.sort(aday, 1)[:, 1:] == np.sort(aday, 1)[:, :-1]).any() or not np.array_equal(aday[:, 0], np.asarray(a)):
        raise DersHatasi("Aday eylemler farklı değil veya ilki gerçek eylem değil.")
    return aday, d


def karsilastir(G, plan):
    """G[örnek, aday, tekrar] → z[örnek, aday]. Eşit getirili adaylar eşit z alır; üçü eşitse z tam sıfırdır."""
    m = np.asarray(G, np.float64).mean(2)
    delta = m - m.mean(1, keepdims=True)
    delta[(m == m[:, :1]).all(1)] = 0.
    s = float(np.sqrt(np.mean(np.square(delta))))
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

    def duzelt(L, a, z, beta):
        """hedef = log_softmax(L + beta · z · birim(a)). Diğer eylemlerin birbirine oranı değişmez; hedef sabittir."""
        return lax.stop_gradient(jax.nn.log_softmax(L + beta * z[:, None] * jax.nn.one_hot(a, L.shape[-1])))

    def duzelt17(L, z17, beta):
        """Aynı kural, birden çok eylemde: hedef = log_softmax(L + beta · z17)."""
        return lax.stop_gradient(jax.nn.log_softmax(L + beta * z17))

    def temsil(p, B, maske, o, gc):
        return M.ag_tam(p, B, maske, o, gc)[1]["x"]

    def yol_oku(p, B, maske, o, gc):
        y = jnp.tanh(temsil(p, B, maske, o, gc) @ p["yol_u"] + p["yol_b"])
        return y, y @ p["yol_v"]

    def yard_adam(p):
        z = {k: jnp.zeros_like(p[k]) for k in egitilen(p)}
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

    return SimpleNamespace(cikar=jax.jit(cikar), duzelt=jax.jit(duzelt), duzelt17=jax.jit(duzelt17), temsil=jax.jit(temsil), yol_oku=jax.jit(yol_oku), dal=dal_kur(M), yol_kapali=jnp.array(YOL_KAPALI, jnp.float32), yardimci=jax.jit(yardimci), yard_adam=yard_adam,
                           gozlem_topla=jax.jit(gozlem_topla), acik=acik, kapali=kapali, donuk=donuk)


def ortak_ilerlet(M, X, S, bas, son, tampon, ozetler, hamlar=None, kanca=lambda ad: None):
    """[bas, son) PPO güncellemeleri. Son SON güncellemede ortak örnekler, dallar ve dört hedef yalnız RAM'e alınır."""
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
    return S, say


def kol_hedefleri(M, X, S, S2, R, no, prova=None, kanca=lambda ad: None):
    """Bir bloğun ortak örneklerini, dallarını ve dört hedefini kurar. Öğretmen, eylemi üreten blok başı ağırlık ve bellektir.
    Sonuçlar yalnız hedefe girer; öğrenci girdisine girmez."""
    jax, jnp, plan, n, p, B = M.jax, M.jnp, M.PLAN, R["a"].size, S["par"], S["bellek"]
    r = {k: np.asarray(v) for k, v in jax.device_get({k: R[k] for k in (*SECIM_ALANLARI, "a")}).items()}
    if not all(np.isfinite(r[k]).all() for k in ("risk", "odul", "av", "lp", "v")):
        raise DersHatasi("Akışta sonlu olmayan risk, ödül, avantaj, değer veya log olasılık var.")
    ob, gc = R["obs"].reshape(n, 1345), R["gecici"].reshape(n, 21)
    uyuyor = np.asarray(ob[:, 1344]).reshape(r["bitti"].shape) > .5
    sec, havuz_, P = ornek_sec(r, uyuyor, no, plan, M.A["UFUK"], prova)
    z_hep, rms, oran_ = sinyal(r["av"], havuz_, plan)
    a, zg, j = r["a"].ravel()[sec].astype(np.int32), z_hep[sec].astype(np.float32), jnp.asarray(sec)
    o, g, ja = ob[j], gc[j], jnp.asarray(a)
    L = X.cikar(p, B, X.acik, o, g)["lp"]
    lp_fark = float(np.abs(np.asarray(L)[np.arange(len(a)), a] - r["lp"].ravel()[sec]).max())
    if not np.isfinite(lp_fark) or lp_fark > LP_TOL:
        raise DersHatasi(f"Seçilen eylemin öğretmen log olasılığı akıştakiyle uyuşmuyor ({lp_fark:.1e}). Deney durduruldu.")
    an, donus = ana_don(M, X, S, S2, R, sec)
    b = time.monotonic()
    aday, D = dallari_uret(M, X, p, B, an, L, ja, sec, no, prova)
    sure = time.monotonic() - b
    kanca(f"dal/{no}")
    z, delta, s = karsilastir(D["G"], plan)
    zt = dondur(z, no, prova)
    beta = jnp.float32(plan["BETA"])
    duz17 = lambda q: X.duzelt17(L, jnp.asarray(q), beta)
    t = dict(obs=o, gecici=g, a=ja, aday=jnp.asarray(aday), z=jnp.asarray(z), z_ters=jnp.asarray(zt), z_gae=jnp.asarray(zg), L=L,
             duz=duz17(np.zeros((len(z), 17), np.float32)), gae=X.duzelt(L, ja, jnp.asarray(zg), beta), kar=duz17(z17_kur(aday, z)), ters=duz17(z17_kur(aday, zt)))
    w = np.asarray(P["gecerli"]).ravel()
    av = r["av"].ravel()
    ozet = dict(no=no, adim=n, gecerli_pencere=int(w.sum()), uyku_dislanan=int((w & uyuyor.ravel()).sum()), aday=len(havuz_), ornek=len(sec), rms=rms, gae_sinyal_yok=bool(rms <= plan["RMS_ALT"]), kar_s=s, kar_sinyal_yok=bool(s <= plan["RMS_ALT"]),
                gae_isaret=isaret_say(zg), kar_isaret=isaret_say(z.ravel()), gercek_kar_isaret=isaret_say(z[:, 0]), gae_kirpilan=int((np.abs(oran_[sec]) > plan["KIRP_Z"]).sum()), kar_kirpilan=int((np.abs(z) >= plan["KIRP_Z"]).sum()),
                av_en_buyuk=float(np.abs(av[havuz_]).max()), ornek_eylem=np.bincount(a, minlength=17).tolist(), aday_eylem=np.bincount(aday[:, 1:].ravel(), minlength=17).tolist(), dunya=len(set((sec % M.A["N"]).tolist())),
                lp_fark=lp_fark, donus=donus, dal_sn=round(sure, 3), dal_adim=int(D["adim"].sum()), dal_adim_ust=int(np.prod(D["adim"].shape) * plan["DAL_UFUK"]), kisa_ufuk=int((D["ufuk"][:, 0, 0] < plan["DAL_UFUK"]).sum()))
    ham = dict(D, delta=delta, aday=aday, z=z, z_ters=zt, z_gae=zg, sec=sec, blok=np.full(len(sec), no))
    return t, ozet, ham


def tampon_birlestir(M, t):
    b = {k: M.jnp.concatenate([x[k] for x in t], 0) for k in t[0]}
    n = M.PLAN["SON"] * M.PLAN["ORNEK"]
    if any(len(v) != n or not np.isfinite(np.asarray(v)).all() for v in b.values()):
        raise DersHatasi("Geçici örnek tamponu beklenen boyutta veya sonlu değil.")
    for k in ("gae", "kar", "ters", "duz"):
        if np.abs(np.exp(np.asarray(b[k], np.float64)).sum(-1) - 1).max() > 1e-4:
            raise DersHatasi(f"{k} hedefi olasılık dağılımı değil.")
    return b


def kol_verisi(t, kol):
    """Aktarıma yalnız bunlar girer: aynı gözlem ve bağlam, kolun hedefi. Eylem, getiri, dünya durumu ve gelecek bilgisi öğrenciye verilmez."""
    return dict(obs=t["obs"], gecici=t["gecici"], hedef=t[HEDEF_KOL[kol]])


def tampon_ozetleri(t):
    r = {k: agac_ozeti(kol_verisi(t, k)) for k in HEDEF_KOL}
    if r["B"] != r["D"] or r["C"] != r["E"]:
        raise DersHatasi("B/D veya C/E hedefleri bire bir aynı değil.")
    return dict(r, sinyal=agac_ozeti({k: t[k] for k in ("a", "aday", "z", "z_ters", "z_gae", "L")}))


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


def hedef_ozeti(M, X, t):
    """Hedefler gerçekten değişti mi ve ne kadar? Yalnız sayısal özet; hedefler diske yazılmaz."""
    ad, a = np.asarray(t["aday"]), np.asarray(t["a"])
    z, zt, zg = [np.asarray(t[k], np.float64) for k in ("z", "z_ters", "z_gae")]
    P = {k: aday_olasilik(t[k], ad) for k in ("duz", "gae", "kar", "ters")}
    yuz = lambda x: dict(ort=float(x.mean()), **{f"y{q}": float(np.percentile(x, q)) for q in (50, 90, 99)})
    # Tanı: karşılaştırmalı bilgiyi yalnız gerçek eyleme uygulayan hedef. Eğitimde kullanılmaz.
    tani = X.duzelt(t["L"], t["a"], t["z"][:, 0], M.jnp.float32(M.PLAN["BETA"]))
    r = dict(n=len(z), kar_hepsi_sifir=not z.any(), EF_ayni=bool(np.array_equal(np.asarray(t["kar"]), np.asarray(t["ters"]))), F_deger_degisen=float((z != zt).mean()), F_ornek_degisen=float((z != zt).any(1).mean()),
             F_coklu_kume_korundu=bool(np.array_equal(np.sort(z, 1), np.sort(zt, 1))), norm=dict(gae=float(np.sqrt(np.square(zg).mean())), kar=float(np.sqrt(np.square(z).sum(1).mean())), kar_yalniz_gercek=float(np.sqrt(np.square(z[:, 0]).mean()))),
             etkin_ornek=dict(gae=float((zg != 0).mean()), kar=float((z != 0).any(1).mean()), kar_gercek_eylemde=float((z[:, 0] != 0).mean())), hedef={}, uzaklik={})
    for k, q in (("gae", None), ("kar", z), ("ters", zt)):
        e = P[k] - P["duz"]
        r["hedef"][k] = dict(oz_kl=yuz(kl_ornek(t[k], t["duz"])), en_olasi_degisen=float((np.asarray(t[k]).argmax(-1) != np.asarray(t["duz"]).argmax(-1)).mean()),
                             kar_z=grup_ort(e, z), gae_z=grup_ort(e[:, 0], zg), kendi_z=grup_ort(e[:, 0], zg) if q is None else grup_ort(e, q))
    r["hedef"]["kar_yalniz_gercek_tani"] = dict(oz_kl=yuz(kl_ornek(tani, t["duz"])), en_olasi_degisen=float((np.asarray(tani).argmax(-1) != np.asarray(t["duz"]).argmax(-1)).mean()), kar_z=grup_ort(aday_olasilik(tani, ad)[:, 0] - P["duz"][:, 0], z[:, 0]))
    for x, y in (("kar", "gae"), ("kar", "ters"), ("kar", "duz"), ("gae", "duz")):
        r["uzaklik"][f"{x}−{y}"] = kl_ort(t[x], t[y])
    return r


# ── Bilgi değeri: alternatifler öğrenmeye değer bir şey söylüyor mu? ──
def en_iyi(g):
    """Her örnekte en yüksek getirili adayların tamamı. Bağda rastgele birini seçip sahte doğru cevap üretmez."""
    return g == g.max(1, keepdims=True)


def capraz(G):
    """Bir tekrarda seçilen en iyi aday(lar), öbür tekrarda gerçek eyleme karşı ölçülür; iki yön örnek düzeyinde birleşir."""
    y = []
    for r, q in ((0, 1), (1, 0)):
        m = en_iyi(G[:, :, r])
        y.append((G[:, :, q] * m).sum(1) / m.sum(1) - G[:, 0, q])
    return (y[0] + y[1]) / 2


def bilgi_degeri(H, plan):
    G, GV = np.asarray(H["G"], np.float64), np.asarray(H["GV"], np.float64)
    n, ort = len(G), G.mean(2)
    esit3 = (ort == ort[:, :1]).all(1)
    m1, m2 = en_iyi(G[:, :, 0]), en_iyi(G[:, :, 1])
    tek1, tek2 = m1.sum(1) == 1, m2.sum(1) == 1
    ikisi = tek1 & tek2
    ayni = (m1 == m2).all(1)
    c = capraz(G)
    j = np.random.default_rng([ANAHTAR["bootstrap"], 77]).integers(n, size=(4000, n))
    cb = np.concatenate([c[j[i:i + 500]].mean(1) for i in range(0, 4000, 500)])
    sg, sd = np.sign(H["z_gae"]).astype(int), np.sign(H["delta"][:, 0]).astype(int)
    cift = [(u, v) for u, v in CIFT3]
    kisa = np.stack([np.sign(ort[:, u] - ort[:, v]) for u, v in cift], 1)
    uzun = np.stack([np.sign(GV.mean(2)[:, u] - GV.mean(2)[:, v]) for u, v in cift], 1)
    yan = {k: np.asarray(H[k], np.float64) for k in ("adim", "hasar", "can", "besin", "su", "enerji", "basarim", "olum", "yeme", "icme")}
    ayri = {k: (v != v[:, :1]).any((1, 2)) for k, v in yan.items()}
    esit_hep = (G == G[:, :1]).all((1, 2))
    p = lambda m: float(np.mean(m))
    return dict(ornek=n, uc_aday_esit=p(esit3), tekrarda_uc_aday_esit=[p((G[:, :, r] == G[:, :1, r]).all(1)) for r in range(G.shape[2])], en_iyi_bagli=p(en_iyi(ort).sum(1) > 1),
                iki_tekrarda_tek_en_iyi=int(ikisi.sum()), tek_en_iyi_uyusma=p(ayni[ikisi]) if ikisi.any() else None, tek_en_iyi_ters=p(~ayni[ikisi]) if ikisi.any() else None, rastgele_uyusma=1 / G.shape[1],
                capraz_kazanc=p(c), capraz_ar95=[float(q) for q in np.percentile(cb, [2.5, 97.5])], capraz_pozitif=p(c > 0), capraz_negatif=p(c < 0), capraz_sifir=p(c == 0), secilen_tekrarda_iyimser_kazanc=float(np.mean([G[:, :, r].max(1) - G[:, 0, r] for r in range(G.shape[2])])),
                getiri_ort=[float(q) for q in ort.mean(0)], getiri_yayilim=float(ort.std()), tekrar_farki=float(np.abs(G[:, :, 0] - G[:, :, 1]).mean()),
                gae_kar_isaret={f"gae{'−0+'[x + 1]} kar{'−0+'[y + 1]}": int(((sg == x) & (sd == y)).sum()) for x in (-1, 0, 1) for y in (-1, 0, 1)}, gae_kar_uyusma=p((sg == sd)[(sg != 0) & (sd != 0)]) if ((sg != 0) & (sd != 0)).any() else None,
                deger_ekleyince_en_iyi_degisen=p((en_iyi(ort) != en_iyi(GV.mean(2))).any(1)), deger_ekleyince_ters_donen_cift=p(kisa * uzun < 0), deger_ekleyince_bagi_cozulen_cift=p((kisa == 0) & (uzun != 0)),
                ayni_sonraki_gozlem=p(H["ayni_obs"]), ayni_sonraki_durum=p(H["ayni_durum"]), uc_aday_ayni_durum=p(np.asarray(H["ayni_durum"]).all((1, 2))),
                odul_esit_ama_farkli={k: p(esit_hep & v) for k, v in ayri.items()}, odul_esit_her_dalda=p(esit_hep), odul_esit_ama_ihtiyac_can_farkli=p(esit_hep & (ayri["hasar"] | ayri["can"] | ayri["besin"] | ayri["su"] | ayri["enerji"])),
                olumlu_dal=int(np.asarray(H["olum"]).sum()), dal=int(np.prod(G.shape)), dal_adim=int(H["adim"].sum()), dal_adim_ust=int(np.prod(G.shape) * plan["DAL_UFUK"]))


def gecmis_tanisi(M, X, S, t, H):
    """Benzer temsil ve aynı ihtiyaçlarda farklı tercih var mı? Zaman komşuları dışlanır. Betimseldir; geçmiş eksikliğini kanıtlamaz."""
    bos, plan = bos_bellek(M), M.PLAN
    x = np.asarray(X.temsil(S["par"], bos, X.kapali, t["obs"], t["gecici"]), np.float64)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    ort, ad, N = np.asarray(H["G"], np.float64).mean(2), np.asarray(H["aday"]), M.A["N"]
    e = en_iyi(ort)
    tek = e.sum(1) == 1
    iyi = ad[np.arange(len(ad)), e.argmax(1)]
    ih = np.rint(np.asarray(t["obs"])[:, IHTIYAC] * 10).astype(int)
    blok, dun, an = H["blok"], H["sec"] % N, (H["blok"] - H["blok"].min()) * M.A["T"] + H["sec"] // N
    i, j = np.triu_indices(len(ad), 1)
    uygun = (ih[i] == ih[j]).all(1) & ~((dun[i] == dun[j]) & (np.abs(an[i] - an[j]) <= plan["KOMSU"])) & tek[i] & tek[j]
    i, j = i[uygun], j[uygun]
    iki = (ad[i] == iyi[j][:, None]).any(1) & (ad[j] == iyi[i][:, None]).any(1)        # iki tercih de iki örnekte denenmiş olmalı
    i, j = i[iki], j[iki]
    b = (x[i] * x[j]).sum(1) >= plan["BENZER"]
    f = iyi[i] != iyi[j]
    gc = np.asarray(t["gecici"])
    return dict(karsilastirilabilir_cift=int(len(i)), benzer_cift=int(b.sum()), benzerde_farkli_tercih=int((b & f).sum()), benzerde_farkli_oran=oran(int((b & f).sum()), int(b.sum())), benzer_olmayanda_farkli_oran=oran(int((~b & f).sum()), int((~b).sum())),
                benzerde_farkli_gecici_baglam=oran(int((b & (gc[i] != gc[j]).any(1)).sum()), int(b.sum())), benzerlik_esigi=plan["BENZER"], dislanan_komsuluk=plan["KOMSU"])


def yol_ozeti(M, X, par, o, gc):
    """Ek yolun gerçek katkısı: logit payı, norm, etkin boyut ve yol kapanınca karar değişimi."""
    bos, r = bos_bellek(M), {}
    u0 = np.asarray(yol_baslangici(M)["yol_u"])
    for k, p in par.items():
        if genis_mi(p):
            y, q = [np.asarray(v, np.float64) for v in X.yol_oku(p, bos, X.kapali, o, gc)]
            l = np.asarray(X.cikar(p, bos, X.yol_kapali, o, gc)["lp"])
            oz = np.linalg.eigvalsh(np.cov(y.T)).clip(0)
            r[k] = dict(logit_katki_ort=float(np.abs(q).mean()), logit_katki_en_buyuk=float(np.abs(q).max()), eski_logit_yayilim=float(l.std(1).mean()), etkin_boyut=float(oz.sum() ** 2 / max(np.square(oz).sum(), 1e-30)),
                        u_degisim=float(np.linalg.norm(np.asarray(p["yol_u"]) - u0)), b_norm=float(np.linalg.norm(np.asarray(p["yol_b"]))), v_norm=float(np.linalg.norm(np.asarray(p["yol_v"]))),
                        kapaninca=dagilim_farki(X.cikar(p, bos, X.kapali, o, gc)["lp"], l))
    return r


def mekanizma(M, X, ortak_par, par, t):
    """Hedef ağırlıklara geçti mi? Eğitimde kullanılan aynı gözlemlerde, yeni bellek boş ve kapalı. Yeni dünya başarısı değildir."""
    bos, ad = bos_bellek(M), np.asarray(t["aday"])
    z, zt, zg = [np.asarray(t[k], np.float64) for k in ("z", "z_ters", "z_gae")]
    lp = {k: X.cikar(p, bos, X.kapali, t["obs"], t["gecici"])["lp"] for k, p in par.items()}
    P = {k: aday_olasilik(v, ad) for k, v in lp.items()}
    r = dict(n=len(ad), kol={k: dict(hedefe_kl={h: kl_ort(t[h], lp[k]) for h in ("gae", "kar", "ters", "duz")}, en_olasi_hedefle_ayni=None if k == "A" else float((np.asarray(lp[k]).argmax(-1) == np.asarray(t[HEDEF_KOL[k]]).argmax(-1)).mean())) for k in par}, fark={})
    for x, y in (("C", "A"), ("E", "A"), ("C", "B"), ("E", "D"), ("E", "F"), ("E", "G"), ("D", "G"), ("F", "G"), ("E", "C"), ("D", "B")):
        e = P[x] - P[y]
        m = z != 0
        r["fark"][f"{x}−{y}"] = dict(kar_z=grup_ort(e, z), gae_z=grup_ort(e[:, 0], zg), ters_z=grup_ort(e, zt), kar_yon_uyumu=float((np.sign(e[m]) == np.sign(z[m])).mean()) if m.any() else None, kl=kl_ort(lp[x], lp[y]))
    izle = lambda g: g["pozitif"] is not None and g["negatif"] is not None and g["pozitif"] > 0 > g["negatif"]
    r["E_hedefi_izledi"] = bool(izle(r["fark"]["E−G"]["kar_z"]) and r["kol"]["E"]["hedefe_kl"]["kar"] < r["kol"]["G"]["hedefe_kl"]["kar"])
    r["C_hedefi_izledi"] = bool(izle(r["fark"]["C−B"]["kar_z"]) and r["kol"]["C"]["hedefe_kl"]["kar"] < r["kol"]["B"]["hedefe_kl"]["kar"])
    r["E_C_den_iyi_uydu"] = r["kol"]["E"]["hedefe_kl"]["kar"] < (1 - UYUM_PAYI) * r["kol"]["C"]["hedefe_kl"]["kar"]
    r["yol"] = yol_ozeti(M, X, par, t["obs"], t["gecici"])
    return r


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
                taslak = dict(par={k:p[k] for k in egitilen(p)}, adam=ad)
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
            ham = arsivle(dict(par={k:p[k] for k in egitilen(p)}, adam=ad), dict(bag=bag, seri=seri), tohum, M)
            depo.yaz("yardimci_ara.bin", hashlib.sha256(ham).digest()+ham)
        if ara:
            ara(kol, i + 1)
    return p, dict(guncelleme=len(seri), ilk_kl=round(seri[0]["kl"], 7), son_kl=round(seri[-1]["kl"], 7), en_buyuk_gradyan=round(max(q["gradyan"] for q in seri), 5),
                   kl_serisi=[round(q["kl"], 7) for q in seri])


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


# ═════════════ 11 · Ölçüm ve istatistik ═════════════
def parti_olc(M, par, bellek, maske, no, parti):
    """64 dünyalık bir parti. no=None: 3. dersin resmî anahtarı aynen kullanılır."""
    jax, jnp = M.jax, M.jnp
    k = jax.random.PRNGKey(no) if parti is None else jax.random.fold_in(jax.random.PRNGKey(no), parti)
    e, ort = jax.device_get(M.olc(par, bellek, jnp.array(maske, jnp.float32), k))
    ham = {q: (np.round(np.asarray(v, float), 3) if q == "odul" else np.asarray(v).astype(int)).tolist() for q, v in e.items() if q != "basarim"}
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


def aralik(f, boot, olcek=1):
    """Eşli dünya farkı. f: tek panel (n) veya tekrar × dünya (r, n). Tekrarlar eşit ağırlıktadır; her tekrarın dünyaları kendi içinde yeniden örneklenir.
    Tam sayıyla toplanır ve YUVARLANMAZ: sıfıra eşit bir sınır kayan nokta gürültüsüyle pozitif görünmez."""
    f = np.atleast_2d(np.asarray(f, float)) * olcek
    if not f.size or not np.isfinite(f).all():
        raise BozukKayit("Eşli fark boş veya sonlu değil. Hüküm verilmedi.")
    t, (r, n) = np.rint(f).astype(np.int64), f.shape
    if np.abs(f - t).max() > 1e-3:
        raise BozukKayit("Ölçüm beklenen hassasiyette değil.")
    if (r, n, boot) not in _BOOT:
        _BOOT.clear()
        _BOOT[r, n, boot] = [np.random.default_rng([ANAHTAR["bootstrap"], r, q]).integers(n, size=(boot, n), dtype=np.int32) for q in range(r)]
    o = sum(np.concatenate([t[q][j[i:i + 2000]].sum(1) for i in range(0, boot, 2000)]) for q, j in enumerate(_BOOT[r, n, boot]))
    payda = r * n * olcek
    q = lambda a: [float(v) / payda for v in np.percentile(o, [100 * a / 2, 100 - 100 * a / 2])]
    return dict(n=r * n, ortalama=int(t.sum()) / payda, tekrar=[int(x.sum()) / (n * olcek) for x in t], ar95=q(.05), ar9875=q(.05 / 4))


IKINCIL = ("uzunluk", "basarim", "yeme", "icme", "hasar", "demir", "arac", "hasar_yaratik", "acil_su_cozulen", "olum_susuz", "olum_ac", "uyku")


def panel_farki(X, Y, boot, tam=True):
    """X, Y: panelin tekrar listesi. Dünyalar aynı sırada eşlidir."""
    f = lambda k: aralik([np.array(x[k], float) - np.array(y[k], float) for x, y in zip(X, Y)], boot, 1000 if k == "odul" else 1)
    return {k: f(k) for k in ("odul",) + (IKINCIL if tam else ("uzunluk",))}


def beceri_farki(X, Y, boot):
    a, b = [[basarim_matrisi(h) for h in q] for q in (X, Y)]
    return [dict(beceri=ad, n=sum(len(q) for q in a), x_sayi=int(sum(q[:, i].sum() for q in a)), y_sayi=int(sum(q[:, i].sum() for q in b)), fark=aralik([p[:, i] - q[:, i] for p, q in zip(a, b)], boot)) for i, ad in enumerate(BASARIMLAR)]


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
    g = json.loads(os.environ["DIBEKGOZ_4D_TEMIZ"])
    with np.load(g["gozlem"], allow_pickle=False) as f:
        o, gc = f["obs"], f["gecici"]
    cik = {}
    for ad, yol in g["paketler"].items():
        par, m, tohum = temiz_ac(Path(yol).read_bytes())
        M = temiz_surec.M = getattr(temiz_surec, "M", None) or motor_kur(g["ayar"], tohum_oku(tohum)[0])
        jnp = M.jnp
        M.PLAN = PLAN
        if not sablona_uyar(M, par):
            raise BozukKayit("Paket temiz şablona uymuyor.")
        cik[ad] = np.asarray(M.jax.nn.log_softmax(M.ag({k: jnp.asarray(v) for k, v in par.items()}, bos_bellek(M), jnp.array(YENI_KAPALI, jnp.float32), jnp.asarray(o), jnp.asarray(gc))[0]))
    np.savez(g["cikti"], **cik)


def temiz_surecte_sina(A, paketler, obs, gecici, beklenen, gecici_kok):
    """Paketleri CPU'da çalışan yeni bir Python sürecinde yükler ve ana süreçteki çıktıyla karşılaştırır."""
    d = Path(gecici_kok) / f"dibekgoz4d_{uuid.uuid4().hex[:8]}"
    d.mkdir(parents=True)
    try:
        (d / "ders4d.py").write_text(kendi_kodu(), encoding="utf-8")
        np.savez(d / "gozlem.npz", obs=np.asarray(obs), gecici=np.asarray(gecici))
        yol = {}
        for k, h in paketler.items():
            (d / f"{k}.npz").write_bytes(h); yol[k] = str(d / f"{k}.npz")
        c = dict(os.environ, JAX_PLATFORMS="cpu", DIBEKGOZ_4D_TEMIZ=json.dumps(dict(ayar=A, paketler=yol, gozlem=str(d / "gozlem.npz"), cikti=str(d / "cikti.npz"))))
        c.pop("DIBEKGOZ_TOKEN", None)
        r = subprocess.run([sys.executable, str(d / "ders4d.py")], env=c, capture_output=True, text=True, timeout=900, cwd=str(d))
        if r.returncode or not (d / "cikti.npz").is_file():
            raise DersHatasi("Temiz süreç çalışmadı:\n" + (r.stderr or r.stdout)[-1200:])
        with np.load(d / "cikti.npz", allow_pickle=False) as f:
            return {k: float(np.abs(f[k] - np.asarray(beklenen[k])).max()) for k in paketler}
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ═════════════ 13 · Ön kontrol: yalnız geçici kopyada ═════════════
TOL = 1e-4          # GPU'da aynı işlemin iki derlenişi arasında kabul edilen en büyük kayan nokta farkı
TEMIZ_TOL = 2e-3    # GPU ile CPU'daki temiz süreç arasında log-olasılık farkı
LP_TOL = 1e-3       # Öğretmenin seçilen eylem log olasılığı ile akıştaki değer arasında
AV_TOL = 1e-3       # Akıştaki ham avantaj ile bağımsız hesaplanan GAE arasında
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


def silme_sinamalari(M, X, ortak_par, bellek, kollar, o, gc):
    """Silme, maske, yol kapatma, geri alma ve sızıntı sınamaları. Her biri geçmek zorundadır."""
    jnp, bos, s = M.jnp, bos_bellek(M), {}
    lp = lambda p, B, m: np.asarray(X.cikar(p, B, m, o, gc)["lp"])
    baska = dict(bellek, obs=bellek["obs"][::-1], sonuc=bellek["sonuc"][::-1] + 1., eylem=(bellek["eylem"] + 3) % 17)
    def f(a,b):
        if a.shape!=b.shape or not (np.isfinite(a).all() and np.isfinite(b).all()):
            raise DersHatasi("Geçersiz silme karşılaştırması.")
        return float(np.abs(a-b).max())
    # Farklı XLA çizgeleri için mevcut TOL ve ayrıca olasılık sınırı.
    # Aynı geniş çizgede yolun ağırlıkları değişse bile kapalı çıktı birebir korunmalı.
    s.update(cizge_log_farki=0., cizge_olasilik_farki=0., kapali_yol_sizinti=0.)
    def denetle(p, dar):
        off=lp(p,bos,X.yol_kapali)
        zero=dict(p,yol_v=jnp.zeros_like(p["yol_v"]))
        degis=dict(p,yol_v=p["yol_v"] + jnp.linspace(-2.,2.,17)[None,:],yol_b=p["yol_b"]+1.)
        s["kapali_yol_sizinti"]=max(s["kapali_yol_sizinti"], f(off,lp(degis,bos,X.yol_kapali)), f(off,lp(zero,bos,jnp.asarray([1.,1.,0.,1.],jnp.float32))))
        s["cizge_log_farki"]=max(s["cizge_log_farki"], f(off,dar))
        s["cizge_olasilik_farki"]=max(s["cizge_olasilik_farki"], f(np.exp(off.astype(float)),np.exp(dar.astype(float))))
        return f(off,dar)
    s["maske_ile_fiziksel_silme_farki"] = max(f(lp(p, bellek, X.kapali), lp(p, bos, X.acik)) for p in kollar.values())
    s["silinmisken_icerik_degisince_fark"] = max(f(lp(p, bellek, X.kapali), lp(p, baska, X.kapali)) for p in kollar.values())
    s["bos_bellekte_okuma_agirligi"] = max(float(np.abs(np.asarray(X.cikar(p, bos, X.acik, o, gc)["w"])).sum()) for p in kollar.values())
    s["geri_alininca_A_farki"], s["geri_alininca_agirlik_A_ile_ayni"], s["yol_kapaliyken_yol_silinmis_gibi"] = {}, True, 0.
    a = lp(kollar["A"], bos, X.kapali)
    for k, p in kollar.items():
        if k != "A":
            geri = dict(p, **{q: ortak_par[q] for q in EGITILEN})
            s["geri_alininca_A_farki"][k] = f(lp(daralt(geri), bos, X.kapali), a)
            s["geri_alininca_agirlik_A_ile_ayni"] &= agirlik_id(daralt(geri)) == agirlik_id(kollar["A"]) == agirlik_id(ortak_par)
            if genis_mi(p):
                denetle(geri,a)
                s["yol_kapaliyken_yol_silinmis_gibi"] = max(s["yol_kapaliyken_yol_silinmis_gibi"],denetle(p,lp(daralt(p),bos,X.kapali)))
    limit=dict(cizge_log_farki=TOL,yol_kapaliyken_yol_silinmis_gibi=TOL,kapali_yol_sizinti=0.,bos_bellekte_okuma_agirligi=0.)
    kotu=[k for k,v in s.items() if k!="geri_alininca_agirlik_A_ile_ayni" and any(not np.isfinite(x) or x>limit.get(k,1e-5) for x in (v.values() if isinstance(v,dict) else [v]))]
    if not s["geri_alininca_agirlik_A_ile_ayni"]: kotu.append("geri_alininca_agirlik_A_ile_ayni")
    yaz(f"  Yol denetimi · aynı ağda sızıntı {s['kapali_yol_sizinti']:.2e} · farklı ağlarda log farkı {s['cizge_log_farki']:.2e} · olasılık farkı {s['cizge_olasilik_farki']:.2e}")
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
    jnp, beta, i = M.jnp, M.PLAN["BETA"], np.arange(len(t["a"]))
    L, ad = np.asarray(t["duz"], np.float64), np.asarray(t["aday"])
    z, zt, zg = [np.asarray(t[k]) for k in ("z", "z_ters", "z_gae")]
    g17 = np.zeros((len(ad), 17)); g17[i, np.asarray(t["a"])] = zg
    s = {}
    for k, q in (("kar", z17_kur(ad, z)), ("ters", z17_kur(ad, zt)), ("gae", g17), ("duz", 0 * g17)):
        d = np.asarray(t[k], np.float64) - L - beta * np.asarray(q, np.float64)
        s[f"{k}_oran_farki"] = float((d.max(-1) - d.min(-1)).max())        # bütün eylemler arası oran tam olarak β·z kadar değişmeli
    s["toplam_olasilik_farki"] = max(float(np.abs(np.exp(np.asarray(t[k], np.float64)).sum(-1) - 1).max()) for k in ("gae", "kar", "ters", "duz"))
    s["beta0_farki"] = float(np.abs(np.asarray(X.duzelt17(t["L"], jnp.asarray(z17_kur(ad, z)), jnp.float32(0.))) - np.asarray(t["duz"])).max())
    s["ters_coklu_kume_korundu"] = bool(np.array_equal(np.sort(z, 1), np.sort(zt, 1)))
    s["z_siniri_dogru"] = bool(max(np.abs(z).max(), np.abs(zg).max()) <= M.PLAN["KIRP_Z"])
    kotu = [k for k, v in s.items() if v is False or (not isinstance(v, bool) and not v <= 1e-4)]
    if kotu:
        raise DersHatasi("Hedef sınaması geçmedi: " + ", ".join(f"{k}={s[k]}" for k in kotu))
    return s


def yol_gradyan_sinamasi(M, X, par, ver):
    """V sıfırken ilk adımda yalnız V gradyan alır; V açılınca U da öğrenir."""
    bos, mb = bos_bellek(M), min(M.PLAN["MB"], len(ver["obs"]))
    x = {k: v[:mb] for k, v in ver.items()}
    p, ad, n = genislet(M, par), X.yard_adam(genislet(M, par)), lambda q, k: float(np.abs(np.asarray(q["m"][k])).max())
    p1, a1, _ = X.yardimci(p, ad, bos, x, M.jnp.float32(M.PLAN["YLR"]))
    _, a2, _ = X.yardimci(p1, X.yard_adam(p1), bos, x, M.jnp.float32(M.PLAN["YLR"]))
    r = dict(ilk_V=n(a1, "yol_v"), ilk_U=n(a1, "yol_u"), ikinci_U=n(a2, "yol_u"))
    if not (r["ilk_V"] > 0 and r["ilk_U"] == 0 and r["ikinci_U"] > 0):
        raise DersHatasi(f"Ek yolun gradyanı beklenen sırada değil: {r}")
    return r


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
        raise DersHatasi(f"4D'nin olağan güncellemesi 3. dersinkinden ayrıldı (tam sayılar aynı: {tam}, fark {en:.1e}).")
    b = time.monotonic()
    S3, _, _ = M.blok_iz(S2); jax.block_until_ready(S3)
    R["guncelleme_sn"] = round(time.monotonic() - b, 3)
    duz, m, _ = arsiv_ac(arsivle(S2, dict(prova=True), kaynak.tohum, M))
    if agac_ozeti(durumu_yukle(M, duz)) != agac_ozeti(S2):
        raise DersHatasi("Kaydet/yükle turu bire bir aynı durumu vermedi.")
    # Avantaj, örnek, hedef ve küçük aktarım: yalnız ayrı prova anahtarlarıyla
    v_uc = np.asarray(M.ag(S["par"], S["bellek"], X.acik, S2["obs"], S2["gecici"])[1])
    g = gae_bagimsiz(jax.device_get({k: iz[k] for k in ("odul", "v", "bitti", "v_son")}), v_uc, M.A["GAMMA"], M.A["LAM"])
    R["avantaj_bagimsiz_hesap_farki"] = float(np.abs(g - np.asarray(iz["av"])).max())
    if not np.isfinite(R["avantaj_bagimsiz_hesap_farki"]) or R["avantaj_bagimsiz_hesap_farki"] > AV_TOL:
        raise DersHatasi(f"Akıştaki avantaj, bağımsız GAE hesabıyla uyuşmuyor ({R['avantaj_bagimsiz_hesap_farki']:.1e}).")
    n = iz["a"].size
    r = np.asarray(X.cikar(S["par"], S["bellek"], X.acik, iz["obs"].reshape(n, 1345), iz["gecici"].reshape(n, 21))["risk"]).reshape(iz["risk"].shape)
    R["risk_eylem_oncesi_fark"] = float(np.abs(r - np.asarray(iz["risk"])).max())
    if not np.isfinite(R["risk_eylem_oncesi_fark"]) or R["risk_eylem_oncesi_fark"] > 1e-2:
        raise DersHatasi("Akıştaki risk tahmini, eylem öncesi gözlemden yeniden hesaplananla aynı değil.")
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
    R["grup_boyutu_ayrilan_dal"] = int((np.abs(d3["G"] - d2["G"][:kucuk]) > TOL).sum())
    if R["grup_boyutu_ayrilan_dal"] > max(1, d3["G"].size // 20):
        raise DersHatasi("Dal sonucu grup boyutuna bağlı çıktı.")
    R["dal_vram"], R["donus"], R["prova_havuzu"], R["ogretmen_lp_farki"], R["prova_kar_s"] = vram(jax), oz["donus"], oz["aday"], oz["lp_fark"], oz["kar_s"]
    R["hedef"] = hedef_sinamalari(M, X, t)
    ob, gc = t["obs"], t["gecici"]
    genis = genislet(M, S["par"])
    if mimari_adi(S["par"]) != f"mevcut-{kaynak.olcu['parametre']}" or sum(np.size(genis[k]) for k in YOL_PAR) != M.A["GIZLI"] * plan["YOL"] + plan["YOL"] + plan["YOL"] * 17:
        raise DersHatasi("Parametre sayısı beklenenden farklı.")
    R["mimari"] = [mimari_adi(S["par"]), mimari_adi(genis)]
    R["genis_baslangic_farki"] = max(float(np.abs(np.asarray(X.cikar(genis, S["bellek"], m, ob, gc)["lp"]) - np.asarray(X.cikar(S["par"], S["bellek"], m, ob, gc)["lp"])).max()) for m in (X.acik, X.kapali))
    if R["genis_baslangic_farki"] > 1e-5:
        raise DersHatasi("Ek yol başlangıç davranışını değiştirdi.")
    b = time.monotonic()
    Z = dict(S2, par=dict(genis, yol_v=genis["yol_v"] + .01), adam=adam_genislet(M, S2["adam"], genis))
    Z2, zo, _ = M.blok_iz(Z); jax.block_until_ready(Z2)
    R["genis_derleme_sn"] = round(time.monotonic() - b, 1)
    adim = M.A["MINI"] * M.A["GECIS"]
    if not bool(zo["sonlu"]) or int(Z2["adam"]["t"]) != int(S2["adam"]["t"]) + adim or int(Z2["adam"]["t_yol"]) != adim or any(np.array_equal(np.asarray(Z2["par"][k]), np.asarray(Z["par"][k])) for k in YOL_PAR):
        raise DersHatasi("Ek yol olağan PPO içinde öğrenmedi veya sayaçlar yanlış.")
    k_ = len(ob) - len(ob) % plan["MB"]
    ver = {k: {q: x[:k_] for q, x in kol_verisi(t, k).items()} for k in HEDEF_KOL}
    R["yol_gradyan"] = yol_gradyan_sinamasi(M, X, S["par"], ver["G"])
    kollar = dict(A=S["par"])
    b = time.monotonic()
    for kol in HEDEF_KOL:
        ilk_par = genis if kol in GENIS else S["par"]
        kollar[kol], q = aktar(M, X, ilk_par, kol, ver[kol], n_en=2)
        donuk_denetimi(X, ilk_par, kollar[kol])
        if agirlik_id(kollar[kol]) == agirlik_id(ilk_par):
            raise DersHatasi(f"{kol} aktarımı ağırlıkları değiştirmedi.")
    if agirlik_id(aktar(M, X, genis, "E", ver["E"], lr=0., n_en=2)[0]) != agirlik_id(genis):
        raise DersHatasi("Sıfır öğrenme hızında ağırlık değişti.")
    R["kucuk_aktarim_sn"] = round(time.monotonic() - b, 2)
    n = min(256, len(ob))
    R["silme"] = silme_sinamalari(M, X, S["par"], S["bellek"], kollar, ob[:n], gc[:n])
    parti_olc(M, S["par"], S["bellek"], TUM_ACIK, ANAHTAR["prova"], 0)
    b = time.monotonic()
    uyku_ozeti(parti_olc(M, S["par"], S["bellek"], YENI_KAPALI, ANAHTAR["prova"], 1)[0])
    R["olcum_sn"] = round(time.monotonic() - b, 2)
    for m_ in (YENI_KAPALI, YOL_KAPALI):                # geniş ağın iki ölçüm derlemesi burada yapılır
        uyku_ozeti(parti_olc(M, kollar["E"], bos_bellek(M), m_, ANAHTAR["prova"], 1)[0])
    b = time.monotonic()
    bek = {k: X.cikar(kollar[k], bos_bellek(M), X.kapali, ob[:32], gc[:32])["lp"] for k in "CE"}
    R["temiz_surec_farki"] = temiz_surecte_sina(M.A, {k: temiz_paket(kollar[k], kaynak.tohum, dict(kol="prova")) for k in "CE"}, ob[:32], gc[:32], bek, gecici_kok)
    R["temiz_surec_farki"] = max(R["temiz_surec_farki"].values())
    R["temiz_surec_sn"] = round(time.monotonic() - b, 1)
    if not np.isfinite(R["temiz_surec_farki"]) or R["temiz_surec_farki"] > TEMIZ_TOL:
        raise DersHatasi(f"Temiz süreç farklı karar dağılımı verdi ({R['temiz_surec_farki']:.1e}).")
    if agac_ozeti(S) != once:
        raise DersHatasi("Ön kontrol kaynak öğrencinin kopyasını değiştirdi.")
    kaynak.denetle()
    R["vram"], R["sure_sn"], R["olcum_partisi"] = vram(jax), round(time.monotonic() - b0, 1), len(beklenen_olcumler(plan))
    ppo = plan["ORTAK"] + len(KOLLAR) * plan["TEKRAR"] * plan["KALICI"]
    R["tahmini_dakika"] = round((R["olcum_partisi"] * R["olcum_sn"] + ppo * R["guncelleme_sn"] + plan["SON"] * plan["ORNEK"] * R["dal_sn_ornek"] + (len(KOLLAR) - 1) * 3 + plan["TEKRAR"] * len(KOLLAR) * 2 + R["temiz_surec_sn"] * (2 + plan["TEKRAR"]) + 90) / 60 * 1.15, 1)
    yaz(f"Ön kontrol GEÇTİ · {R['sure_sn']:.0f} sn · 3. ders güncellemesiyle en büyük fark {en:.1e} · aynı ana dönüş, dallar, hedefler, ek yol, silme, geri alma, dondurma ve temiz süreç sınamaları tamam")
    yaz(f"Kaynak tahmini: {R['olcum_partisi']} ölçüm partisi × {M.A['OLC_N']} dünya × ≈{R['olcum_sn']:.1f} sn · {ppo} PPO güncellemesi · dal üst sınırı {plan['SON'] * plan['ORNEK'] * plan['ADAY'] * plan['DAL_TEKRAR'] * plan['DAL_UFUK']:,} adım, örnek başına {1000 * R['dal_sn_ornek']:.0f} ms · VRAM en çok {R['vram']}"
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
    """Panellerin, provanın, ortak ve ek eğitimlerin başlangıç dünyaları birbirinden, resmî kümelerden ve önceki derslerin dünyalarından farklı mı?"""
    tek = [r + 1 for r in range(plan["TEKRAR"])]
    g = dict(ana=dunya_ozetleri(M, ANAHTAR["ana"], plan["PARTI"]), prova=dunya_ozetleri(M, ANAHTAR["prova"], 2), gozlem=dunya_ozetleri(M, ANAHTAR["gozlem"], 1, "egitim"),
             ortak_egitim=[hashlib.sha256(x.tobytes()).hexdigest()[:20] for x in np.asarray(S0["dunya"].map)])
    g.update({f"gecikmeli_{r}": dunya_ozetleri(M, ANAHTAR[f"gecikmeli_{r}"], plan["GEC_PARTI"]) for r in tek})
    g.update({f"kalici_{r}": dunya_ozetleri(M, ANAHTAR[f"kalici_{r}"], 1, "egitim") for r in tek})
    panel = ["ana"] + [f"gecikmeli_{r}" for r in tek] + [f"kalici_{r}" for r in tek]
    g.update({"resmi_" + ad: dunya_ozetleri(M, no, 1, "resmi") for ad, no in OLCUM_SETLERI.items()})
    g.update({f"eski_panel_{no}": dunya_ozetleri(M, no, n) for no, n in ESKI_PANEL.items()})
    g.update({f"eski_egitim_{no}": dunya_ozetleri(M, no, 1, "egitim") for no in ESKI_EGITIM})
    gorulen = {}
    for ad, v in g.items():
        for q in v:
            if q in gorulen:
                raise DersHatasi(f"Dünya çakışması: {ad} ile {gorulen[q]}. Deney durduruldu.")
            gorulen[q] = ad
    return dict(kimlikler={k: g[k] for k in panel}, ozet={k: dict(n=len(v), sha256=hashlib.sha256("".join(v).encode()).hexdigest()) for k, v in g.items()}, cakisma=0)


def gec_ad(r, kol):
    return f"kol_{kol}_tekrar{r}_temiz.npz"


def _pilot(M, X, S0, kaynak, klasor, yapi, ortam, prova, kol_sirasi, kanca, gecici_kok):
    jax, plan, bos, bas = M.jax, M.PLAN, bos_bellek(M), time.monotonic()
    y = klasor.yol / "yapilandirma.json"
    b = time.monotonic()
    if y.is_file():
        if klasor.json_oku("yapilandirma.json") != json.loads(json.dumps(yapi)):
            raise Cakisma("Deney klasöründeki yapılandırma bu kodunkiyle aynı değil.")
    else:
        klasor.json_yaz("yapilandirma.json", yapi)      # Hipotez, eşik, kural ve anahtarlar ilk ölçümden önce mühürlenir.
    D = Deney(klasor, yapi, ortam)
    I = D.v["isler"]
    D.v["prova"] = dict(prova, drive_yazma_sn=round(time.monotonic() - b, 2))
    yaz(f"Deney {klasor.yol.name} · deneme {D.v['deneme']} · oturum {D.v['oturum_sayisi']} · kayıtlı iş {len(I)} · klasör Ders4D/{klasor.yol.name} · Drive yazma ≈ {D.v['prova']['drive_yazma_sn']:.1f} sn")
    sure_olc = []

    def asama(ad):
        D.asama(ad)
        yaz(f"  geçen {(time.monotonic() - bas) / 60:.1f} dk · VRAM en çok {vram(jax)}")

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
            yaz(f"  {ad:<32} ödül {np.mean(r['odul']):6.2f} · yaşam {np.mean(r['uzunluk']):6.1f} · kalan ölçüm ≈ {kal:.0f} dk")
        return r

    # ── A. Kaynak ──
    asama("1/6 · Kaynak doğrulaması: 3. dersin resmî iki kümesi ve dünya çakışması")
    for kume, no in OLCUM_SETLERI.items():
        olc(f"tekrar/{kume}", S0["par"], S0["bellek"], TUM_ACIK, no, None)
    D.v["tekrar"] = tekrar_denetimi(kaynak, I)
    yaz("  3. ders sonucu yeniden üretildi: " + " · ".join(f"{k} ödül {q['odul']:.2f} (ders 3: {q['ders3_odul']:.2f}), yaşam {q['yasam']:.1f} ({q['ders3_yasam']:.1f}), birebir aynı dünya {q['birebir_ayni_dunya']}" for k, q in D.v["tekrar"].items()))
    D.is_yap("dunyalar", lambda: dunyalari_denetle(M, S0, plan))
    kaynak.denetle()

    # ── B. Ortak öğrenme, aynı ana dönüş, dallar ve yedi kol ──
    asama("2/6 · Ortak öğrenme, aynı andan alternatifler, hedefler ve aktarım")
    eksik = [k for k in KOLLAR if f"aktarim/{k}" not in I]
    tampon = None
    if D.v["ortak"] is None or eksik or "mekanizma" not in I:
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
        ilk_par = genislet(M, S["par"]) if kol in GENIS else S["par"]
        if kol == "A":
            p, q = ilk_par, dict(guncelleme=0)
        else:
            b = time.monotonic()
            p, q = aktar(M, X, ilk_par, kol, kol_verisi(tampon, kol), ara=lambda k_, i: kanca(f"yardimci/{k_}/{i}"),
                         kayit=(klasor, dict(kol=kol, deney=klasor.yol.name, deneme=D.v["deneme"], tampon=D.v["ortak"]["tampon"][kol], agirlik=agirlik_id(ilk_par)), kaynak.tohum))
            q["sure_sn"] = round(time.monotonic() - b, 2)
        donuk_denetimi(X, ilk_par, p)
        ham = temiz_paket(p, kaynak.tohum, dict(kol=kol, asama="silme sonrası", deney=klasor.yol.name, deneme=D.v["deneme"]))
        klasor.yaz(f"kol_{kol}_temiz.npz", ham)
        D.is_yap(f"aktarim/{kol}", lambda: dict(q, mimari=mimari_adi(p), agirlik=agirlik_id(p), dosya_sha256=hashlib.sha256(ham).hexdigest()))
        D.kaydet(True)
        yaz(f"  {kol} · {KOL_ADI[kol]} · yardımcı güncelleme {q['guncelleme']}" + (f" · KL {q['ilk_kl']:.5f} → {q['son_kl']:.5f}" if kol != "A" else ""))
        kanca(f"temiz/{kol}")
    if klasor.hedef("yardimci_ara.bin").exists():
        klasor.yaz("yardimci_ara.bin", b"kapandi")
        klasor.hedef("yardimci_ara.bin").unlink()
    par = {kol: paket_yukle(M, klasor, f"kol_{kol}_temiz.npz", I[f"aktarim/{kol}"]) for kol in KOLLAR}
    if "mekanizma" not in I:
        kanca("mekanizma")
        D.is_yap("mekanizma", lambda: mekanizma(M, X, S["par"], par, tampon))
        D.kaydet(True)
    tampon = None                                       # Örnekler, dallar, hedefler ve yardımcı Adam buradan sonra yok.
    kaynak.denetle()

    # ── C. Silme ve davranış ──
    asama("3/6 · Silme, yol kapatma, geri alma ve temiz süreç sınamaları")
    if "davranis" not in I or "sinama" not in I:
        kanca("silme")
        go, gg = X.gozlem_topla(S["par"], S["bellek"], jax.random.PRNGKey(ANAHTAR["gozlem"]))
        def sina():
            r = silme_sinamalari(M, X, S["par"], S["bellek"], par, go, gg)
            r["temiz_surec_farki"] = temiz_denetim(M, X, par, {k: f"kol_{k}_temiz.npz" for k in KOLLAR}, klasor, go[:64], gg[:64], gecici_kok)
            return r
        D.is_yap("sinama", sina)
        D.is_yap("davranis", lambda: davranis(M, X, S, par, go, gg))
        D.kaydet(True)
    yaz("  Bütün sınamalar geçti.")

    asama("4/6 · Ana panel: silinmiş, bellekli tanı ve ek yol kapalı tanı")
    for q in range(plan["PARTI"]):
        for kol in kol_sirasi:
            olc(f"ana/{kol}/silinmis/{q}", par[kol], bos, YENI_KAPALI, ANAHTAR["ana"], q, True)
        olc(f"ana/E/yolkapali/{q}", par["E"], bos, YOL_KAPALI, ANAHTAR["ana"], q, True)
    kaynak.denetle()
    for q in range(plan["PARTI"]):
        for kol in BELLEKLI_KOL:
            olc(f"ana/{kol}/bellekli/{q}", par[kol], S["bellek"], TUM_ACIK, ANAHTAR["ana"], q)
    kaynak.denetle()

    # ── D. Üç ayrı ek öğrenme tekrarı ──
    for r in range(1, plan["TEKRAR"] + 1):
        asama(f"5/6 · Ek öğrenme tekrarı {r}/{plan['TEKRAR']}: aktarım sonrası aynı kopyadan {plan['KALICI']} olağan PPO, sonra yeni dünyalar")
        gec = {}
        for kol in kol_sirasi:
            ad = f"kalici/{r}/{kol}"
            if ad not in I:
                kanca(ad)
                Z, q = kalici_egit(M, S, par[kol], bos, r)
                ham = temiz_paket(Z["par"], kaynak.tohum, dict(kol=kol, asama="gecikmeli", tekrar=r, deney=klasor.yol.name, deneme=D.v["deneme"]))
                klasor.yaz(gec_ad(r, kol), ham)
                D.is_yap(ad, lambda: dict(q, tekrar=r, kaynak_agirlik=I[f"aktarim/{kol}"]["agirlik"], agirlik=agirlik_id(Z["par"]), dosya_sha256=hashlib.sha256(ham).hexdigest()))
                D.kaydet(True)
                yaz(f"  {kol} · {q['guncelleme']} PPO, {q['gecis']:,} geçiş, {q['sure_sn']:.1f} sn · ana Adam sayacı {q['adam_t']}" + (f", yol sayacı {q['adam_t_yol']}" if q["adam_t_yol"] is not None else ""))
            gec[kol] = paket_yukle(M, klasor, gec_ad(r, kol), I[ad])
        if len({I[f"kalici/{r}/{k}"]["baslangic"] for k in KOLLAR}) != 1:
            raise DersHatasi("Ek öğrenmenin ortak başlangıçları kollar arasında farklı.")
        D.is_yap(f"gecikmeli_kontrol/{r}", lambda: temiz_denetim(M, X, gec, {k: gec_ad(r, k) for k in KOLLAR}, klasor, S0["obs"][:32], S0["gecici"][:32], gecici_kok))
        if "yol_gecikmeli/" + str(r) not in I:
            D.is_yap(f"yol_gecikmeli/{r}", lambda: yol_ozeti(M, X, gec, S0["obs"], S0["gecici"]))
        D.kaydet(True)
        for q in range(plan["GEC_PARTI"]):
            for kol in kol_sirasi:
                olc(f"gecikmeli/{r}/{kol}/silinmis/{q}", gec[kol], bos, YENI_KAPALI, ANAHTAR[f"gecikmeli_{r}"], q, True)
            olc(f"gecikmeli/{r}/E/yolkapali/{q}", gec["E"], bos, YOL_KAPALI, ANAHTAR[f"gecikmeli_{r}"], q, True)
        kaynak.denetle()

    if bekleyen_olcum(plan, I):
        raise DersHatasi("Beklenen ölçümlerin tamamı yok. Tamamlandı işareti yazılmadı.")
    kaynak.denetle()
    D.v.update(vram=vram(jax), kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz))
    asama("6/6 · Rapor")
    kanca("rapor")
    return raporu_bitir(klasor, kaynak, yapi, D.v, kanca)


def temiz_denetim(M, X, par, dosya, klasor, o, gc, gecici_kok):
    """Diskteki temiz paketler ayrı CPU sürecinde aynı kararları veriyor mu?"""
    bos = bos_bellek(M)
    fark = temiz_surecte_sina(M.A, {k: (klasor.yol / a).read_bytes() for k, a in dosya.items()}, o, gc, {k: X.cikar(par[k], bos, X.kapali, o, gc)["lp"] for k in dosya}, gecici_kok)
    if set(fark) != set(dosya) or not all(np.isfinite(v) and v <= TEMIZ_TOL for v in fark.values()):
        raise DersHatasi("Temiz süreç farklı karar dağılımı verdi. Bilimsel sonuç üretilmedi.")
    return fark


def durum_ozeti(S):
    return {k: agac_ozeti({k: S[k]}) for k in ("par", "adam", "bellek", "dunya", "obs", "gecici", "bol", "anahtar")}


def dagilim_farki(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return dict(kl=round(float((np.exp(a) * (a - b)).sum(-1).mean()), 7), en_olasi_eylem_uyusmasi=round(float((a.argmax(-1) == b.argmax(-1)).mean()), 5),
                ort_log_olasilik_farki=round(float(np.abs(a - b).mean()), 6), toplam_degisim=round(float(.5 * np.abs(np.exp(a) - np.exp(b)).sum(-1).mean()), 6))


def ortak_kur(M, X, S0, kaynak, klasor, D, kanca):
    """Ortak 32 PPO ve RAM'deki ortak örnekler, dallar ve hedefler. Kesintiden sonra örnekler yeniden üretilir ve özetle doğrulanır."""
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
    t, oz, hm = [], [], []
    S, say2 = ortak_ilerlet(M, X, S, ara_no, plan["ORTAK"], t, oz, hm, kanca)
    t = tampon_birlestir(M, t)
    hm = {k: np.concatenate([x[k] for x in hm]) for k in hm[0]}
    say = {k: (np.array(say.get(k, 0)) + np.array(v)).tolist() for k, v in say2.items()}
    yeni = dict(durum=durum_ozeti(S), tampon=dict(tampon_ozetleri(t), dallar=agac_ozeti({k: hm[k] for k in ("G", "GV", "adim", "olum")})))
    if eski is not None and (eski["durum"] != yeni["durum"] or eski["tampon"] != yeni["tampon"]):
        yaz("  Kesintiden sonra ortak aşama bire bir yeniden üretilemedi (GPU kayan nokta farkı). Farklı örnekler kıyaslanmayacak:"
            " ortak aşama ve bütün kollar yeni bir deneme olarak birlikte yeniden kuruluyor.")
        D.ortagi_sil()
    kanca("ortak_son")
    if D.v["ortak"] is None:
        yk = M.jax.device_get(M.yokla(S["par"], S["bellek"], S["obs"], S["gecici"]))
        ham = arsivle(S, dict(asama="ortak son", deneme=D.v["deneme"], guncelleme=plan["ORTAK"], say=say), kaynak.tohum, M)
        klasor.yaz("ortak.npz", ham)
        D.v["ortak"] = dict(yeni, dosya_sha256=hashlib.sha256(ham).hexdigest(), say=say, sinyal=oz, hedef=hedef_ozeti(M, X, t), hedef_sinama=hedef_sinamalari(M, X, t), bilgi=bilgi_degeri(hm, plan), gecmis=gecmis_tanisi(M, X, S, t, hm), ornek=len(t["obs"]), agirlik=agirlik_id(S["par"]),
                            sure_sn=round(time.monotonic() - b, 1), adam_t=int(np.asarray(S["adam"]["t"])), dolu=int(np.asarray(S["bellek"]["dolu"]).sum()),
                            bellek_okuma={k: round(float(yk[k]), 5) for k in ("bos", "etkin_yuva", "en_buyuk", "kl", "eylem_degisimi")})
        D.kaydet(True)
        q, h, w = D.v["ortak"]["sinyal"], D.v["ortak"]["hedef"], D.v["ortak"]["bilgi"]
        yaz(f"  Ortak öğrenme · {plan['ORTAK']} güncelleme, {say['gecis']:,} geçiş · {len(t['obs'])} ortak an yalnız RAM'de · {w['dal']:,} dal, {w['dal_adim']:,} simülasyon adımı (üst sınır {w['dal_adim_ust']:,}; öğrenci geçişine eklenmez) · dallanma {sum(x['dal_sn'] for x in q):.0f} sn")
        yaz(f"  Bilgi değeri: üç aday eşit {yz(w['uc_aday_esit'])} · iki tekrarda tek en iyi uyuşma {yz(w['tek_en_iyi_uyusma']) if w['tek_en_iyi_uyusma'] is not None else 'yok'} · çapraz doğrulanmış kazanç {tr(w['capraz_kazanc'], 4)} [{tr(w['capraz_ar95'][0], 4)}; {tr(w['capraz_ar95'][1], 4)}]")
        yaz(f"  Hedef KL: GAE {tr(h['uzaklik']['gae−duz'], 4)} · karşılaştırmalı {tr(h['uzaklik']['kar−duz'], 4)} · karşılaştırmalı−karıştırılmış {tr(h['uzaklik']['kar−ters'], 4)}")
    return S, t


def paket_yukle(M, klasor, ad, bilgi):
    p = klasor.yol / ad
    if not p.is_file():
        raise BozukKayit(f"{ad} bulunamadı. Deney durduruldu.")
    ham = p.read_bytes()
    par, m, _ = temiz_ac(ham)
    if hashlib.sha256(ham).hexdigest() != bilgi["dosya_sha256"] or m["agirlik"] != bilgi["agirlik"]:
        raise BozukKayit(f"{ad} kayıtlı özetle eşleşmiyor. Üzerine yazılmadı, deney durduruldu.")
    if not sablona_uyar(M, par):
        raise BozukKayit(f"{ad} temiz şablona uymuyor.")
    return {k: M.jnp.asarray(v) for k, v in par.items()}


def kalici_egit(M, S, par, bos, r):
    """Silmeden sonra olağan PPO. Dünya, rastgele akış ve eski ağın ana Adam'ı aynı tekrarın bütün kollarında aynı başlar. Yeni bellek her güncellemede boştur."""
    jax, jnp = M.jax, M.jnp
    k0, k1 = jax.random.split(jax.random.PRNGKey(ANAHTAR[f"kalici_{r}"]))
    o, d = M.dogur(k0, M.A["N"])
    Z = dict(par=par, adam=adam_genislet(M, S["adam"], par) if genis_mi(par) else S["adam"], bellek=bos, dunya=d, obs=o, gecici=jnp.zeros_like(S["gecici"]),
             bol=jax.tree_util.tree_map(jnp.zeros_like, S["bol"]), anahtar=k1)
    eski = dict(m=daralt(Z["adam"]["m"]), v=daralt(Z["adam"]["v"]), t=Z["adam"]["t"])
    ilk = hashlib.sha256(json.dumps({k: v for k, v in durum_ozeti(dict(Z, adam=eski)).items() if k != "par"}, sort_keys=True).encode()).hexdigest()
    say, b = {}, time.monotonic()
    for _ in range(M.PLAN["KALICI"]):
        Z, q, _ = M.blok_iz(Z)
        jax.block_until_ready(Z)
        q = jax.device_get(q)
        if not bool(q["sonlu"]) or q["say"]["bellek_okuma"] != 0:
            raise DersHatasi("Ek öğrenmede sonlu olmayan sayı veya silinmiş bellekten okuma var.")
        ekle(say, q)
        Z = dict(Z, bellek=bos)
    return Z, dict(guncelleme=M.PLAN["KALICI"], gecis=int(say["gecis"]), olusup_silinen_yazma=int(say["yazma"]), sure_sn=round(time.monotonic() - b, 2), bellek_bos=not any(np.asarray(v).any() for v in Z["bellek"].values()),
                   baslangic=ilk, adam_t=int(np.asarray(Z["adam"]["t"])), adam_t_yol=int(np.asarray(Z["adam"]["t_yol"])) if genis_mi(par) else None)


def davranis(M, X, S, par, o, gc):
    """Ortak gözlem panelinde, serbest oyundan ayrı davranış aktarımı ölçüsü. Uykuda eylem ortamca yok sayıldığından uyanık KL ayrıca verilir."""
    bos, acik = bos_bellek(M), X.cikar(S["par"], S["bellek"], X.acik, o, gc)
    sig = lambda x: 1 / (1 + np.exp(-np.asarray(x, float)))
    a = X.cikar(par["A"], bos, X.kapali, o, gc)
    u = np.asarray(o[:, 1344]) < .5
    r = dict(gozlem=len(o), uyanik_gozlem=int(u.sum()), kol={})
    lp = {k: X.cikar(p, bos, X.kapali, o, gc)["lp"] for k, p in par.items()}
    r["kollar_arasi"] = {f"{a}−{b}": dagilim_farki(lp[a], lp[b]) for a, b in KIYAS + KESIF}
    r["yol"] = yol_ozeti(M, X, par, o, gc)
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
    ana = [(k, "silinmis") for k in KOLLAR] + [("E", "yolkapali")]
    return [f"tekrar/{k}" for k in OLCUM_SETLERI] + [f"ana/{k}/{d}/{q}" for k, d in ana + [(k, "bellekli") for k in BELLEKLI_KOL] for q in range(plan["PARTI"])] + \
           [f"gecikmeli/{r}/{k}/{d}/{q}" for r in range(1, plan["TEKRAR"] + 1) for k, d in ana for q in range(plan["GEC_PARTI"])]


def bekleyen_olcum(plan, isler):
    return sum(k not in isler for k in beklenen_olcumler(plan))


def panel_denetle(h, n, ad):
    """Bir ölçümün bütün alanları tam, sonlu ve kendi içinde tutarlı mı?"""
    gerek = set(OLCUM_SAYILARI) | {"odul", "basarim", "basarim_bit", "olum", "sure", "bitmedi", "lav", "uykuda_kesilen", "dunya_no"}
    kotu = sorted(gerek - set(h)) or [k for k, v in h.items() if len(v) != n or not np.isfinite(np.asarray(v, float)).all()]
    if not kotu:
        z = np.array(h["olum"]) + np.array(h["sure"]) + np.array(h["bitmedi"])
        kotu = [k for k, m in (("uzunluk", np.array(h["uzunluk"]) >= 1), ("bölüm sonu", z == 1), ("başarım", basarim_matrisi(h).sum(1) == np.array(h["basarim"]))) if not m.all()]
    if kotu:
        raise BozukKayit(f"{ad} ölçümü eksik veya tutarsız ({', '.join(map(str, kotu))}). Hüküm verilmedi.")
    uyku_ozeti(h)


# ═════════════ 15 · Karar ve rapor: yalnız doğrulanmış durum dosyasından üretilir ═════════════
def olcum_kumesi_denetle(I, plan):
    """Beklenen ölçümler tam olarak bir kez bulunmalı: eksik veya fazla parti varsa hüküm verilmez."""
    var, bek = {k for k in I if k.split("/")[0] in ("tekrar", "ana", "gecikmeli")}, set(beklenen_olcumler(plan))
    if var != bek:
        raise BozukKayit(f"Ölçüm kümesi beklenenle aynı değil (eksik: {', '.join(sorted(bek - var)) or 'yok'}; fazla: {', '.join(sorted(var - bek)) or 'yok'}). Hüküm verilmedi.")


def havuz(I, on, n, dunya):
    """Partileri dünya sırasıyla birleştirir. Yinelenen, yer değiştirmiş, kısa veya bozuk parti varsa hüküm verilmez."""
    for q in range(n):
        panel_denetle(I[f"{on}/{q}"], dunya, f"{on}/{q}")
    h = birlestir(*(I[f"{on}/{q}"] for q in range(n)))
    if h["dunya_no"] != list(range(n * dunya)):
        raise BozukKayit(f"{on} panelinde yinelenen veya yer değiştirmiş dünya var. Hüküm verilmedi.")
    return h


def isaret(f, ar="ar9875"):
    return "+" if f[ar][0] > 0 else "−" if f[ar][1] < 0 else "0"


def karar_ver(C):
    """Önceden kaydedilmiş kurallar. Birincil sonuç üç tekrarın gecikmeli panelidir. Bütün karşılaştırmalar yuvarlanmamış değerlerle yapılır."""
    ana, gec, H, W, B = C["ana"], C["gecikmeli"], C["ortak"]["hedef"], C["mekanizma"], C["ortak"]["bilgi"]
    ad = [f"{a}−{b}" for a, b in KIYAS]
    sayi = [v for p in (ana, gec) for k in ad for v in (p[k]["odul"]["ortalama"], *p[k]["odul"]["ar95"], *p[k]["odul"]["ar9875"], *p[k]["odul"]["tekrar"])]
    if not np.isfinite(np.asarray(sayi, float)).all():
        raise BozukKayit("Birincil aralıklarda sonlu olmayan değer var. Hüküm verilmedi.")
    teknik = [k for k, v in C["teknik"].items() if v is not True]
    s = {k: isaret(gec[k]["odul"]) for k in ad}
    arti = {k: sum(x > 0 for x in gec[k]["odul"]["tekrar"]) for k in ad}
    ust, cok, ana_poz = all(v == "+" for v in s.values()), all(v >= 2 for v in arti.values()), all(ana[k]["odul"]["ortalama"] > 0 for k in ad)
    asagi = [k for k in ad if s[k] == "−"]
    ayrismadi = bool(H["kar_hepsi_sifir"] or H["EF_ayni"])
    hukum = "GEÇERSİZ" if teknik else "AYRIŞMADI" if ayrismadi else "OLUMLU PİLOT" if ust and cok and ana_poz else "OLUMSUZ İŞARET" if asagi else "BELİRSİZ"
    dusen = {p: dusen_beceriler(C["beceri"][p]) for p in ("ana", "gecikmeli")}
    dusen_t = [dusen_beceriler(x) for x in C["beceri_tekrar"]]
    yasam = [(k, p) for k in ("E−A", "E−C") for p, x in (("ana", ana), ("gecikmeli", gec)) if x[k]["uzunluk"]["ortalama"] < 0]
    yasam_t = {k: gec[k]["uzunluk"]["tekrar"] for k in ("E−A", "E−C")}
    zarar = bool(yasam or dusen["ana"] or dusen["gecikmeli"])
    pan = dict(ana="ana panel", gecikmeli="gecikmeli panel")
    neler = {"E−A": "toplam fayda", "E−C": "ek sinir yolunun faydası", "E−D": "karşılaştırmalı hedefin GAE'ye göre faydası", "E−F": "doğru eşlemenin faydası"}
    y = []
    if teknik:
        y.append("Teknik denetim tam değil: " + ", ".join(teknik) + ". Bilimsel hüküm verilmedi.")
    if ayrismadi:
        y.append("AYRIŞMADI: " + ("karşılaştırma sinyali tümüyle sıfır" if H["kar_hepsi_sifir"] else "E ile F hedefleri tamamen aynı") + ". Karşılaştırmalı hedef sınanamadı. Bu, ağın kapasitesi hakkında bir şey söylemez.")
    if hukum == "OLUMLU PİLOT":
        y.append("E, gecikmeli panelde A, C, D ve F'yi düzeltilmiş eşikte geçti; tekrarlar ve ana panel aynı yönde. Ortak öğrenci ve aktarım tek olduğundan bağımsız tam eğitimlerle tekrar gerekir.")
    elif ust and not ayrismadi and not teknik:
        y.append("Düzeltilmiş gecikmeli aralıklar pozitif, ama " + " ve ".join(([] if cok else ["bir kıyasta tekrarların en az ikisi pozitif değil"]) + ([] if ana_poz else ["ana panel aynı yönü desteklemiyor"])) + ". Olumlu hüküm verilmedi.")
    for k in ad:
        if s[k] == "0":
            y.append(f"{k} belirsiz: {neler[k]} gösterilmedi ({arti[k]}/{len(gec[k]['odul']['tekrar'])} tekrar pozitif). Bu, etki olmadığını göstermez.")
    if asagi:
        y.append("E şu gecikmeli kıyaslarda daha düşük ödül aldı: " + ", ".join(asagi) + ".")
    if zarar:
        y.append("İHTİYAT UYARISI: " + "; ".join([f"{k} yaşam ortalaması {pan[p]}de düştü" for k, p in yasam] + [f"{pan[p]}de yerleşik beceride en az 5 puan kayıp: {', '.join(v)}" for p, v in dusen.items() if v]) + ". Aralıklar ve tekrarlar aşağıda; belirsiz bir düşüş kesin zarar değildir.")
    # Bilgi değeri: önceden kayıtlı üç ölçüt
    zayif = [m for m, k in ((f"üç aday çoğu zaman eşit ({yz(B['uc_aday_esit'])})", B["uc_aday_esit"] > .5),
             (f"bağımsız tekrarda tercih çoğu zaman değişiyor (uyuşma {yz(B['tek_en_iyi_uyusma']) if B['tek_en_iyi_uyusma'] is not None else 'ölçülemedi'})", B["tek_en_iyi_uyusma"] is None or B["tek_en_iyi_uyusma"] < .5),
             ("çapraz doğrulanmış kazancın alt sınırı sıfırı geçmiyor", B["capraz_ar95"][0] <= 0)) if k]
    y.append("Öğrenme sinyali zayıf: " + "; ".join(zayif) + "." if zayif else "Öğrenme sinyali üç kayıtlı ölçütü de geçti: adaylar ayrışıyor, tekrarda tutarlı ve çapraz doğrulanmış kazanç pozitif.")
    y.append("E karşılaştırmalı hedefi beklenen yönde izledi." if W["E_hedefi_izledi"] else "E'nin ağırlıkları karşılaştırmalı hedefi G'ye göre beklenen yönde izlemedi: oyun sonucu hedef fikrinin temiz bir sınaması sayılmaz.")
    yakin = [k for k in ad if C["davranis"]["kollar_arasi"][k]["kl"] < YAKIN_KL]
    if yakin:
        y.append("Aktarım sonunda politikaları neredeyse aynı olan çiftler: " + ", ".join(f"{k} (KL {tr(C['davranis']['kollar_arasi'][k]['kl'], 6)})" for k in yakin) + ". 4B'de KL'si 0,000124 olan iki kopya 16 güncelleme sonra 0,51 ödül ayrılmıştı. Bu kıyaslardaki gecikmeli fark ek eğitimin rastlantısını yansıtabilir; üç tekrar bunu azaltır, ortadan kaldırmaz.")
    yol_isi = isaret(C["yol_etkisi"]["gecikmeli"]["odul"], "ar95")
    y.append({"+": "Aynı E ağırlıklarında ek yol kapatılınca gecikmeli ödül düşüyor (%95).", "−": "Aynı E ağırlıklarında ek yol kapatılınca gecikmeli ödül artıyor (%95).", "0": "Ek yolu kapatmanın gecikmeli ödüle etkisi belirsiz."}[yol_isi])
    cb, ec = isaret(gec["C−B"]["odul"], "ar95"), s["E−C"]
    if teknik:
        yol = "Teknik denetim tam değil: mimari karar verilmez."
    elif ayrismadi or zayif:
        yol = "Önce öğrenme sinyalini, olay ufkunu ve değer tahminini geliştir. Bu sonuçtan kapasite artırma kararı çıkmaz."
    elif cb == "+" and ec != "+":
        yol = "Mevcut ağla devam etmeyi önceliklendir: karşılaştırmalı hedef mevcut ağda umut verdi, ek yolun ek faydası gösterilmedi. Bu, mevcut ağın her ihtiyaca yeteceğini göstermez."
    elif hukum == "OLUMLU PİLOT" and yol_isi == "+" and not zarar:
        yol = "Hibrit aday için bağımsız tam eğitim tekrarları yap; sonra eşit parametre bütçeli geniş MLP ile karşılaştır."
    elif W["E_C_den_iyi_uydu"] and ec != "+":
        yol = "Ek yol eğitim örneklerine daha iyi uydu, ama yeni dünyalarda ek fayda gösterilmedi. Genellemeyi ve çelişkili hedefleri incele; yalnız daha çok parametre veya daha uzun eğitim önerme."
    else:
        yol = "Bulgular tek bir mimari kararı ayırmadı. Geçmiş tanısına ve ihtiyaçlar arası girişime bakmadan ağı büyütme."
    return dict(hukum=hukum, isaret_gecikmeli=s, pozitif_tekrar=arti, isaret_ana={k: isaret(ana[k]["odul"]) for k in ad}, ayrismadi=ayrismadi, sinyal_zayif=zayif, yakin_politika=yakin, hedef_izlendi=bool(W["E_hedefi_izledi"]), yol_etkisi_isaret95=yol_isi, CB_isaret95=cb,
                ihtiyat=zarar, dusen_beceri=dusen, dusen_beceri_tekrar=dusen_t, yasami_dusen=[f"{k} {p}" for k, p in yasam], yasam_tekrar=yasam_t, yorum=y, mimari=yol,
                terfi="Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz." + ("" if hukum == "OLUMLU PİLOT" and not zarar else " Geçiş önerilmez."))


def sonuc_kur(v, yapi):
    I, plan, n64 = v["isler"], yapi["plan"], yapi["ayar"]["OLC_N"]
    olcum_kumesi_denetle(I, plan)
    boot, O, tek = plan["BOOT"], v["ortak"], range(1, plan["TEKRAR"] + 1)
    P, G = plan["PARTI"], plan["GEC_PARTI"]
    al = dict(ana={k: [havuz(I, f"ana/{k}/silinmis", P, n64)] for k in KOLLAR}, gecikmeli={k: [havuz(I, f"gecikmeli/{r}/{k}/silinmis", G, n64) for r in tek] for k in KOLLAR})
    yolk = dict(ana=[havuz(I, "ana/E/yolkapali", P, n64)], gecikmeli=[havuz(I, f"gecikmeli/{r}/E/yolkapali", G, n64) for r in tek])
    acik = {k: [havuz(I, f"ana/{k}/bellekli", P, n64)] for k in BELLEKLI_KOL}
    f = {p: {f"{a}−{b}": panel_farki(al[p][a], al[p][b], boot, (a, b) in KIYAS) for a, b in KIYAS + KESIF} for p in al}
    od = lambda p, k: [np.array(h["odul"], float) for h in al[p][k]]
    etk = {p: aralik([(e - d) - (c - b) for e, d, c, b in zip(od(p, "E"), od(p, "D"), od(p, "C"), od(p, "B"))], boot, 1000) for p in al}
    s, H, kim = I["sinama"], O["hedef"], I["dunyalar"]["kimlikler"]
    butce = plan["SON"] * plan["ORNEK"] // plan["MB"] * plan["YGECIS"]
    adim = yapi["ayar"]["MINI"] * yapi["ayar"]["GECIS"] * plan["KALICI"]
    kal = [I[f"kalici/{r}/{k}"] for r in tek for k in KOLLAR]
    hepsi = sum((kim[k] for k in kim), [])
    teknik = dict(kaynak_tekrari=set(v["tekrar"]) == set(OLCUM_SETLERI), dunya_cakismasi_yok=I["dunyalar"]["cakisma"] == 0 and len(set(hepsi)) == len(hepsi),
                  dunya_sayisi=len(set(kim["ana"])) == P * n64 and all(len(set(kim[f"gecikmeli_{r}"])) == G * n64 for r in tek),
                  geri_alma=bool(s["geri_alininca_agirlik_A_ile_ayni"]) and set(s["geri_alininca_A_farki"]) == set(KOLLAR) - {"A"}, bos_okuma_sifir=s["bos_bellekte_okuma_agirligi"] == 0,
                  temiz_surec=set(s["temiz_surec_farki"]) == set(KOLLAR) and all(set(I[f"gecikmeli_kontrol/{r}"]) == set(KOLLAR) for r in tek),
                  ortak_baslangic=all(len({I[f"kalici/{r}/{k}"]["baslangic"] for k in KOLLAR}) == 1 for r in tek), tekrarlar_ayri=len({I[f"kalici/{r}/A"]["baslangic"] for r in tek}) == plan["TEKRAR"],
                  tekrar_ayni_kopyadan=all(I[f"kalici/{r}/{k}"]["kaynak_agirlik"] == I[f"aktarim/{k}"]["agirlik"] for r in tek for k in KOLLAR),
                  yardimci_butce=all(I[f"aktarim/{k}"]["guncelleme"] == (0 if k == "A" else butce) for k in KOLLAR), kalici_butce=all(x["guncelleme"] == plan["KALICI"] and x["bellek_bos"] for x in kal),
                  adam_sayaclari=all(x["adam_t"] == O["adam_t"] + adim for x in kal) and all(I[f"kalici/{r}/{k}"]["adam_t_yol"] == (adim if k in GENIS else None) for r in tek for k in KOLLAR),
                  mimari=all(I[f"aktarim/{k}"]["mimari"].startswith("genis" if k in GENIS else "mevcut") for k in KOLLAR), ornek_sayisi=O["ornek"] == plan["SON"] * plan["ORNEK"] == H["n"] == O["bilgi"]["ornek"] and len(O["sinyal"]) == plan["SON"],
                  ayni_hedefler=O["tampon"]["B"] == O["tampon"]["D"] and O["tampon"]["C"] == O["tampon"]["E"], karistirma_coklu_kume=H["F_coklu_kume_korundu"] is True,
                  ana_donus=all(x["donus"]["blok_sonu_tam_sayilar_ayni"] and x["donus"]["tek_dunya_tam_sayilar_ayni"] and x["donus"]["olay_ayrilan"] == 0 and x["donus"]["eylem_ayrilan"] <= EYLEM_SAPMA for x in O["sinyal"]))
    C = dict(deney=v["deney"], deneme=v["deneme"], kod=yapi["kod"], ortam=v["ortam"], kaynak=yapi["kaynak"], tekrar=v["tekrar"], prova=v["prova"], ortak=O, sinama=s, gecikmeli_kontrol={str(r): I[f"gecikmeli_kontrol/{r}"] for r in tek}, mekanizma=I["mekanizma"],
             teknik=teknik, aktarim={k: I[f"aktarim/{k}"] for k in KOLLAR}, kalici={f"{r}/{k}": I[f"kalici/{r}/{k}"] for r in tek for k in KOLLAR}, davranis=I["davranis"], yol_gecikmeli={str(r): I[f"yol_gecikmeli/{r}"] for r in tek}, ana=f["ana"], gecikmeli=f["gecikmeli"], etkilesim=etk,
             yol_etkisi={p: panel_farki(al[p]["E"], yolk[p], boot, False) for p in al}, bellek_yarari={k: panel_farki(acik[k], al["ana"][k], boot, False) for k in BELLEKLI_KOL},
             ozet=dict(silinmis={p: {k: olcum_ozeti(birlestir(*al[p][k])) for k in KOLLAR} for p in al}, tekrar={k: [dict(odul=float(np.mean(h["odul"])), yasam=float(np.mean(h["uzunluk"]))) for h in al["gecikmeli"][k]] for k in KOLLAR}, bellekli={k: olcum_ozeti(acik[k][0]) for k in BELLEKLI_KOL}, yolkapali={p: olcum_ozeti(birlestir(*yolk[p])) for p in yolk}),
             beceri={p: beceri_farki(al[p]["E"], al[p]["A"], boot) for p in al}, beceri_tekrar=[beceri_sayimi(e, a) for e, a in zip(al["gecikmeli"]["E"], al["gecikmeli"]["A"])], beceri_sayilari={p: {k: basarim_matrisi(birlestir(*al[p][k])).sum(0).tolist() for k in KOLLAR} for p in al},
             uyku={p: {k: uyku_ozeti(birlestir(*al[p][k])) for k in KOLLAR} for p in al}, sure=v["sure"], vram=v["vram"], oturum_sayisi=v["oturum_sayisi"], dunyalar=I["dunyalar"], kaynak_dosyalari=v["kaynak_dosyalari"])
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
    vir = lambda x, n=2: "yok" if x is None else f"{x:+.{n}f}".replace(".", ",")
    f2 = lambda x, n=2: vir(x["ortalama"], n) + " " + ar(x["ar95"], n)
    f3 = lambda x, n=2: ar(x["ar9875"], n)
    tk = lambda x, n=2: " / ".join(vir(q, n) for q in x["tekrar"])
    es = lambda x: f"{x:.1e}"
    pu = lambda x: "yok" if x is None else f"{100 * x:+.2f}".replace(".", ",")
    oy = lambda x: "ölçülemedi" if x is None else yz(x)
    pay = lambda a, b: f"{a}/{b}" + (f" ({yz(a / b)})" if b else "")
    K, plan, n64 = C["karar"], yapi["plan"], yapi["ayar"]["OLC_N"]
    n, nt, R = plan["PARTI"] * n64, plan["GEC_PARTI"] * n64, plan["TEKRAR"]
    ng = nt * R
    O, H, B, W, d, o = C["ortak"], C["ortak"]["hedef"], C["ortak"]["bilgi"], C["mekanizma"], C["davranis"], C["ozet"]["silinmis"]
    PAN = (("ana", "Ana panel", n), ("gecikmeli", f"Gecikmeli panel, {R} tekrar birlikte", ng))
    ye, yg = W["yol"]["E"], [C["yol_gecikmeli"][str(r + 1)]["E"] for r in range(R)]
    z("# Dibekgoz 006B · Ders 4D: Aynı andan karşılaştırmalı öğrenme ve ek sinir yolu\n")
    z(f"**Hüküm: {K['hukum']}.** {K['terfi']}\n")
    for q in K["yorum"]:
        z("- " + q)
    z(f"\nDeney `{C['deney']}` · {C['ortam']['aygit']} · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Dallanma, simülatör kullanan bir eğitim provasıdır; öğrencinin öğrenilmiş dünya modeli yoktur. Ek yolu araştırmacı ekledi; öğrenci kendi mimarisini geliştirmedi.\n")
    z("## İlk bakış: beş ayrı soru\n")
    tablo(["Soru", "Bulgu"], [
        ["1 · Bilgi değeri", f"Üç aday eşit: {yz(B['uc_aday_esit'])}. Tek en iyinin tekrarda uyuşması: {oy(B['tek_en_iyi_uyusma'])} (rastgele {yz(B['rastgele_uyusma'])}). Çapraz doğrulanmış kazanç {vir(B['capraz_kazanc'], 4)} {ar(B['capraz_ar95'], 4)}"],
        ["2 · Ağırlıklara aktarım", f"E−G: karşılaştırmalı z + iken {pu(W['fark']['E−G']['kar_z']['pozitif'])}, − iken {pu(W['fark']['E−G']['kar_z']['negatif'])} puan. C−B: {pu(W['fark']['C−B']['kar_z']['pozitif'])} / {pu(W['fark']['C−B']['kar_z']['negatif'])} puan"],
        ["3 · Yeni dünyada oyun (silmeden hemen sonra)", f"E−A {f2(C['ana']['E−A']['odul'])} · E−C {f2(C['ana']['E−C']['odul'])}"],
        ["4 · Kalıcılık (ek öğrenmeden sonra)", f"E−A {f2(C['gecikmeli']['E−A']['odul'])} · E−C {f2(C['gecikmeli']['E−C']['odul'])}"],
        ["5 · Mimari maliyeti", f"{C['aktarim']['E']['mimari'].split('-')[1]} parametre (mevcut {C['aktarim']['A']['mimari'].split('-')[1]}). Yolun ortalama logit katkısı {tr(ye['logit_katki_ort'], 4)}. Aynı E ağırlıklarında yol açık − kapalı gecikmeli ödül {f2(C['yol_etkisi']['gecikmeli']['odul'])}"]])
    z("### Birincil kıyaslar: gecikmeli bölüm ödülü\n")
    z(f"Eşli dünya farkı, {R} tekrarın eşit ağırlıklı ortalaması. Tekrar başına {nt} dünya. Aralıklar gerçekleşen {R} ek eğitime koşulludur; {ng} dünya {ng} bağımsız eğitim değildir. Kararlar yuvarlanmamış değerlerle verildi.\n")
    sat = lambda ks: [[f"{a}−{b}", f2(C["gecikmeli"][f"{a}−{b}"]["odul"]), f3(C["gecikmeli"][f"{a}−{b}"]["odul"]), tk(C["gecikmeli"][f"{a}−{b}"]["odul"]), f2(C["ana"][f"{a}−{b}"]["odul"])] for a, b in ks]
    bas = ["Ortalama [%95]", "Düzeltilmiş %98,75", "Tekrar 1 / 2 / 3", f"Ana panel ({n} dünya)"]
    tablo(["Birincil kıyas", *bas], sat(KIYAS))
    e_ = C["etkilesim"]
    tablo(["Keşifsel (hükme girmez)", *bas], sat(KESIF) + [["(E−D)−(C−B) etkileşimi", f2(e_["gecikmeli"]), f3(e_["gecikmeli"]), tk(e_["gecikmeli"]), f2(e_["ana"])],
          ["E yol açık − E yol kapalı", f2(C["yol_etkisi"]["gecikmeli"]["odul"]), f3(C["yol_etkisi"]["gecikmeli"]["odul"]), tk(C["yol_etkisi"]["gecikmeli"]["odul"]), f2(C["yol_etkisi"]["ana"]["odul"])]])
    uc = {k: C["gecikmeli"][k]["odul"]["tekrar"] for k in (f"{a}−{b}" for a, b in KIYAS)}
    z("Tekrar ortalamalarının en küçüğü ve en büyüğü: " + "; ".join(f"{k} {vir(min(v))} … {vir(max(v))}" for k, v in uc.items()) + ".\n")
    tablo(["Kol", "Ödül: gecikmeli", "Tekrar 1 / 2 / 3", "Ödül: ana, silinmiş", "Ödül: ana, bellekli", "Yaşam: gecikmeli", "Yaşam: ana"],
          [[f"{k} · {KOL_ADI[k]}", tr(o["gecikmeli"][k]["odul_ort"]), " / ".join(tr(x["odul"]) for x in C["ozet"]["tekrar"][k]), tr(o["ana"][k]["odul_ort"]), tr(C["ozet"]["bellekli"][k]["odul_ort"]) if k in BELLEKLI_KOL else "ölçülmedi", tr(o["gecikmeli"][k]["yasam_ort"], 1), tr(o["ana"][k]["yasam_ort"], 1)] for k in KOLLAR])
    z("### Mimari karar\n")
    z(K["mimari"] + " Ders 4E kendiliğinden başlamaz.\n")
    z("## 1 · Bilgi değeri\n")
    tablo(["Kaynak güncelleme", *(str(x["no"]) for x in O["sinyal"])], [[ad, *(f(x) for x in O["sinyal"])] for ad, f in (
        ("Uygun ve uyanık aday adım", lambda x: x["aday"]), ("Seçilen an", lambda x: x["ornek"]), ("GAE RMS", lambda x: tr(x["rms"], 4)), ("Karşılaştırma ölçeği s", lambda x: tr(x["kar_s"], 5)),
        ("Karşılaştırma sinyali sıfır mı", lambda x: "EVET" if x["kar_sinyal_yok"] else "hayır"), ("Karşılaştırmalı z: + / − / 0 (üç aday)", lambda x: "{pozitif} / {negatif} / {sifir}".format(**x["kar_isaret"])),
        ("GAE z: + / − / 0", lambda x: "{pozitif} / {negatif} / {sifir}".format(**x["gae_isaret"])), ("Kırpılan: GAE / karşılaştırma", lambda x: f"{x['gae_kirpilan']} / {x['kar_kirpilan']}"),
        ("Simülasyon adımı / üst sınır", lambda x: f"{x['dal_adim']} / {x['dal_adim_ust']}"), ("Kısa ufuklu an", lambda x: x["kisa_ufuk"]), ("Aynı ana dönüşte yeniden örneklenince ayrılan eylem", lambda x: x["donus"]["eylem_ayrilan"]))])
    z("Karşılaştırma sinyali sıfır olan blok sayısı: " + str(sum(x["kar_sinyal_yok"] for x in O["sinyal"])) + ".\n")
    g = B["gae_kar_isaret"]
    tablo(["Ölçü", "Değer"], [["Üç adayın iki tekrar ortalaması eşit", yz(B["uc_aday_esit"])], ["Tek tekrarda üç aday eşit (1. / 2.)", " / ".join(yz(x) for x in B["tekrarda_uc_aday_esit"])], ["En iyi aday bağlı", yz(B["en_iyi_bagli"])],
          ["İki tekrarda da tek en iyi bulunan an", pay(B["iki_tekrarda_tek_en_iyi"], B["ornek"])], ["Bunlarda en iyi aynı / farklı", f"{oy(B['tek_en_iyi_uyusma'])} / {oy(B['tek_en_iyi_ters'])}"],
          ["Çapraz kazanç: bir tekrarda seçilenin öbüründe gerçek eyleme farkı", vir(B["capraz_kazanc"], 5) + " " + ar(B["capraz_ar95"], 5)], ["Çapraz kazanç + / − / 0", f"{yz(B['capraz_pozitif'])} / {yz(B['capraz_negatif'])} / {yz(B['capraz_sifir'])}"],
          ["Karşılaştırma için: aynı tekrarın kendi maksimumu (iyimser, başarı değildir)", vir(B["secilen_tekrarda_iyimser_kazanc"], 5)], ["Aday getirileri, ortalama (gerçek / 2. / 3.)", " / ".join(tr(x, 4) for x in B["getiri_ort"])],
          ["Farklı ilk eylem, aynı sonraki gözlem / aynı sonraki durum (çift)", f"{yz(B['ayni_sonraki_gozlem'])} / {yz(B['ayni_sonraki_durum'])}"], ["Değer eklenince en iyi aday değişen / çift sırası ters dönen / bağı çözülen", f"{yz(B['deger_ekleyince_en_iyi_degisen'])} / {yz(B['deger_ekleyince_ters_donen_cift'])} / {yz(B['deger_ekleyince_bagi_cozulen_cift'])}"],
          ["Ödül bütün dallarda eşit", yz(B["odul_esit_her_dalda"])], ["Ödül eşit ama can, hasar veya ihtiyaç farklı", yz(B["odul_esit_ama_ihtiyac_can_farkli"])], ["Ödül eşit ama yaşanan adım farklı", yz(B["odul_esit_ama_farkli"]["adim"])]])
    tablo(["Gerçek eylemde GAE işareti", "Karşılaştırma −", "Karşılaştırma 0", "Karşılaştırma +"], [[x, *(g[f"gae{x} kar{q}"] for q in "−0+")] for x in "−0+"])
    z(f"Sıfırlar dışında işaret uyumu {oy(B['gae_kar_uyusma'])}. İki ölçünün ufku ve referansı farklıdır; uyuşmazlık doğrudan GAE hatası değildir. Çapraz kazanç aralığı ardışık anları bağımsız sayar, gerçek belirsizlik daha geniştir.\n")
    q = O["gecmis"]
    z(f"**Geçmiş tanısı.** Aynı ihtiyaçlarda, zaman komşuları dışlanınca karşılaştırılabilir {q['karsilastirilabilir_cift']} an çifti var. Temsili benzer (kosinüs ≥ {tr(q['benzerlik_esigi'])}) {q['benzer_cift']} çiftin {oy(q['benzerde_farkli_oran'])} kadarında tercih farklı; benzer olmayanlarda oran {oy(q['benzer_olmayanda_farkli_oran'])}. Bu, geçmiş bilgisinin eksik olduğunu tek başına kanıtlamaz: tercih gürültüsü de aynı görünümü verir.\n")
    z("## 2 · Hedefler ve ağırlıklara aktarım\n")
    TAD = dict(gae="GAE (B ve D)", kar="Karşılaştırmalı (C ve E)", ters="Karıştırılmış (F)", kar_yalniz_gercek_tani="Tanı: karşılaştırma yalnız gerçek eylemde (eğitilmedi)")
    tablo(["Hedef", "Öğretmene KL, ortalama", "Medyan / %90 / %99", "En olası eylemi değişen", "Kendi z'si + (puan)", "Kendi z'si − (puan)"],
          [[TAD[k], tr(x["oz_kl"]["ort"], 5), " / ".join(tr(x["oz_kl"][f"y{q}"], 4) for q in (50, 90, 99)), yz(x["en_olasi_degisen"]), pu(x.get("kendi_z", x["kar_z"])["pozitif"]), pu(x.get("kendi_z", x["kar_z"])["negatif"])] for k, x in H["hedef"].items()])
    z(f"Düzeltmenin örnek başına RMS normu: GAE {tr(H['norm']['gae'], 3)}, karşılaştırmalı {tr(H['norm']['kar'], 3)}, yalnız gerçek eylemde {tr(H['norm']['kar_yalniz_gercek'], 3)}. Etkin örnek: GAE {yz(H['etkin_ornek']['gae'])}, karşılaştırmalı {yz(H['etkin_ornek']['kar'])}. "
      f"İki hedef farklı sayıda eylemi etkiler; farkları yalnız bilgi kalitesine bağlanamaz. F'de değeri gerçekten değişen düzeltme {yz(H['F_deger_degisen'])}, örnek {yz(H['F_ornek_degisen'])}.\n")
    z(f"Eğitimde kullanılan aynı {W['n']} gözlemde, yeni bellek boş ve kapalı. Bu uyum yeni dünya başarısı değildir. A satırı aktarım öncesidir.\n")
    tablo(["Politika", "GAE hedefine KL", "Karşılaştırmalı hedefe KL", "Karıştırılmış hedefe KL", "Düzeltmesiz öğretmene KL"], [[k, *(tr(x["hedefe_kl"][h], 5) for h in ("gae", "kar", "ters", "duz"))] for k, x in W["kol"].items()])
    tablo(["Olasılık farkı (puan)", "Karşılaştırmalı z +", "Karşılaştırmalı z −", "GAE z +, gerçek eylem", "GAE z −, gerçek eylem", "Karşılaştırma yönüne uyum", "KL"],
          [[k, pu(x["kar_z"]["pozitif"]), pu(x["kar_z"]["negatif"]), pu(x["gae_z"]["pozitif"]), pu(x["gae_z"]["negatif"]), oy(x["kar_yon_uyumu"]), tr(x["kl"], 6)] for k, x in W["fark"].items()])
    z(f"Eğitimde kullanılmayan {d['gozlem']} ortak gözlemde, silinmiş politikalar:\n")
    tablo(["Kol", "Tam öğretmene KL", "Yalnız uyanık KL", "Aynı en olası eylem", "Değer sapması (A'dan)", "Risk sapması (A'dan)"],
          [[k, tr(x["tam_ogretmene"]["kl"], 5), tr((x["uyanik_tam_ogretmene"] or {}).get("kl"), 5), yz(x["tam_ogretmene"]["en_olasi_eylem_uyusmasi"]), tr(x["deger_sapmasi"], 4), tr(x["risk_sapmasi"], 4)] for k, x in d["kol"].items()])
    ks = [f"{a}−{b}" for a, b in KIYAS + KESIF]
    tablo(["Kolların politikaları", *ks], [["KL", *(tr(d["kollar_arasi"][k]["kl"], 6) for k in ks)], ["Aynı en olası eylem", *(yz(d["kollar_arasi"][k]["en_olasi_eylem_uyusmasi"]) for k in ks)]])
    z("## 3 · Ek sinir yolu\n")
    tablo(["Kol", "Ortalama logit katkısı", "En büyük", "Etkin boyut (16 üzerinden)", "U değişimi", "b normu", "V normu", "Yol kapanınca KL", "Yol kapanınca aynı en olası eylem"],
          [[ad, tr(x["logit_katki_ort"], 4), tr(x["logit_katki_en_buyuk"], 3), tr(x["etkin_boyut"]), tr(x["u_degisim"], 4), tr(x["b_norm"], 4), tr(x["v_norm"], 4), tr(x["kapaninca"]["kl"], 6), yz(x["kapaninca"]["en_olasi_eylem_uyusmasi"])]
           for ad, x in [(k, W["yol"][k]) for k in GENIS] + [(f"E, tekrar {r + 1} sonunda", x) for r, x in enumerate(yg)]])
    z("Parametre artışı, hesaplama ve güncelleme serbestliğini de artırır; sonuç benzersiz bir mimari üstünlük olarak sunulamaz. Ek yol yalnız orta temsili görür; temsilde kaybolmuş geçmiş bilgisini geri getiremez. Yol kapatma, ortak ağırlıklardaki değişimi geri almaz.\n")
    z("## 4 · Yaşam ve beceriler\n")
    for p, ad, m in PAN:
        q = o[p]
        tablo([f"{ad}, silinmiş ({m} dünya)", *KOLLAR], [[a, *(f(q[k]) for k in KOLLAR)] for a, f in (
            ("Ödül / bölüm", lambda x: tr(x["odul_ort"])), ("Yaşam (adım)", lambda x: tr(x["yasam_ort"], 1)), ("Ölüm / 1.000 geçiş", lambda x: tr(x["bin_geciste_olum"], 3)), ("Başarım / bölüm", lambda x: tr(x["basarim_ort"])),
            ("Ölüm anında su 0", lambda x: pay(x["toplam"]["olum_susuz"], x["olum"])), ("Ölüm anında besin 0", lambda x: pay(x["toplam"]["olum_ac"], x["olum"])), ("Su ≤ 3'e düşüşlerden içerek çıkış", lambda x: pay(x["toplam"]["acil_su_cozulen"], x["toplam"]["acil_su"])),
            ("Su içme / bölüm", lambda x: tr(x["toplam"]["icme"] / m)), ("Beslenme / bölüm", lambda x: tr(x["toplam"]["yeme"] / m)), ("Can kaybı / bölüm", lambda x: tr(x["toplam"]["hasar"] / m)), ("Demir / bölüm", lambda x: tr(x["toplam"]["demir"] / m)),
            ("Araç / bölüm", lambda x: tr(x["toplam"]["arac"] / m)), ("Uykuda adım payı", lambda x: yz(x["uyku_orani"])))])
    z("Ölüm anında su veya besinin 0 olması eşzamanlılıktır, ölüm nedeni değildir.\n")
    for k in ("E−A", "E−C"):
        tablo([k, "Gecikmeli", "Tekrar 1 / 2 / 3", "Ana"], [[ad, f2(C["gecikmeli"][k][a], 1), tk(C["gecikmeli"][k][a], 1), f2(C["ana"][k][a], 1)] for ad, a in (("Yaşam (adım)", "uzunluk"), ("Başarım", "basarim"), ("Su içme", "icme"), ("Beslenme", "yeme"), ("Can kaybı", "hasar"),
              ("Demir", "demir"), ("Araç", "arac"), ("Kritik susuzluğu giderme", "acil_su_cozulen"), ("Uykuda adım", "uyku"))])
    bs = C["beceri_sayilari"]
    for p, ad, m in PAN:
        tablo([f"Beceri · {ad}", *KOLLAR, "E − A"], [[b["beceri"], *(yz(bs[p][k][i] / m) for k in KOLLAR), f"{100 * b['fark']['ortalama']:+.1f} [{100 * b['fark']['ar95'][0]:+.1f}; {100 * b['fark']['ar95'][1]:+.1f}] puan".replace(".", ",")] for i, b in enumerate(C["beceri"][p])])
    du = K["dusen_beceri"]
    z(("Yerleşik becerilerde (A'da ≥ %80) en az 5 puanlık kayıp: " + "; ".join(f"{p}: {', '.join(v)}" for p, v in du.items() if v) if any(du.values()) else "Yerleşik becerilerde 5 puana ulaşan kayıp görülmedi. Bu, korunma kanıtı değildir")
      + ". Tekrar bazında: " + "; ".join(f"{r + 1}: {', '.join(x) or 'yok'}" for r, x in enumerate(K["dusen_beceri_tekrar"])) + ". Aralıklar 22 beceri için çoklu ölçüm düzeltmesi taşımaz. Craftax Classic zırh sunmaz.\n")
    z("### Uyku ve uyanma\n")
    z("Uyku fırsatı: " + HIPOTEZLER["uyku_firsati"] + " Resmî uyanma başarımı sağ uyanmayla aynı değildir: ortam, uyuyan öğrenciye zombi vurunca da, vuruş öldürücü olsa bile başarımı verir.\n")
    for p, ad, m in PAN:
        u = C["uyku"][p]
        t_ = lambda k, a: pay(u[k]["toplam"][a], u[k]["toplam"]["uykuya_giris"])
        tablo([ad, *KOLLAR], [["Uyku fırsatı olan dünya", *(pay(u[k]["firsat_olan"], u[k]["dunya"]) for k in KOLLAR)], ["Uykuya giren dünya", *(pay(u[k]["giren"], u[k]["dunya"]) for k in KOLLAR)], ["Resmî uyanma başarımı", *(pay(u[k]["resmi"], u[k]["dunya"]) for k in KOLLAR)],
              ["En az bir kez sağ uyanan, girenlerde", *(pay(u[k]["sag_uyanan"], u[k]["giren"]) for k in KOLLAR)], ["Dinç uyanış / uyku", *(t_(k, "uyanma_dinc") for k in KOLLAR)], ["Saldırıyla sağ uyanış / uyku", *(t_(k, "uyanma_bolunme") for k in KOLLAR)],
              ["Uykuda ölüm / uyku", *(t_(k, "uykuda_olum") for k in KOLLAR)], ["Süre sınırında uykuda", *(u[k]["toplam"]["uykuda_kesilen"] for k in KOLLAR)]])
    tablo(["Kol", "Yeni bellek açık − silinmiş ödül, ana panel", "Yaşam"], [[k, f2(x["odul"]), f2(x["uzunluk"], 1)] for k, x in C["bellek_yarari"].items()])
    z("## 5 · Bütünlük\n")
    s, p = C["sinama"], C["prova"]
    dn = [x["donus"] for x in O["sinyal"]]
    tablo(["Sınama", "Sonuç"], [["Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark", es(p["ders3_ppo_ile_fark"]["en_buyuk"])], ["Ham avantaj, bağımsız GAE hesabıyla fark", es(p["avantaj_bagimsiz_hesap_farki"])],
          ["Aynı ana dönüş: blok sonu dünya, gözlem ve bağlam", ("tam sayılar aynı" if all(x["blok_sonu_tam_sayilar_ayni"] for x in dn) else "FARKLI") + f", kayan nokta farkı {es(max(x['blok_sonu_fark'] for x in dn))}"],
          ["Gerçek eylem, özgün alt anahtarla tek dünyada", ("tam sayılar aynı" if all(x["tek_dunya_tam_sayilar_ayni"] for x in dn) else "FARKLI") + f", kayan nokta farkı {es(max(x['tek_dunya_fark'] for x in dn))}"],
          ["Ek yol eklenince başlangıç farkı", es(p["genis_baslangic_farki"])], ["Resmî iki kümede ödül (ders 3)", " · ".join(f"{q['odul']:.2f} ({q['ders3_odul']:.2f})".replace(".", ",") for q in C["tekrar"].values())],
          ["Kapalı yol sızıntısı (sınır 0)", es(s["kapali_yol_sizinti"])], ["Geniş ve dar ağ log farkı (sınır 1e-4)", es(s["cizge_log_farki"])], ["Olasılık farkı (sınır 1e-5)",es(s["cizge_olasilik_farki"])],
          ["Maskeyle kapatma ile fiziksel silme farkı", es(s["maske_ile_fiziksel_silme_farki"])], ["Boş bellekte okuma ağırlığı", es(s["bos_bellekte_okuma_agirligi"])], ["Yol maskesi ile yolu çıkarma farkı", es(s["yol_kapaliyken_yol_silinmis_gibi"])],
          ["Altı kolun eski ağırlıkları geri alınınca A'dan en büyük fark", es(max(s["geri_alininca_A_farki"].values()))], ["Temiz CPU sürecinde en büyük fark (aktarım sonrası / gecikmeli)", es(max(s["temiz_surec_farki"].values())) + " / " + es(max(max(x.values()) for x in C["gecikmeli_kontrol"].values()))],
          ["Panel, eğitim ve eski ders dünyaları", f"{sum(x['n'] for x in C['dunyalar']['ozet'].values())} başlangıç, çakışma yok"], ["Teknik denetimler", "hepsi tam" if all(v is True for v in C["teknik"].values()) else "EKSİK"], ["Ana kayıt, ders arşivleri, 4A, 4B ve 4C klasörleri", "başta ve sonda aynı SHA-256"]])
    z("## 6 · Maliyet\n")
    a4 = C["aktarim"]
    tablo(["Aşama", "Süre", "Ayrıntı"], [["Ortak öğrenme, dallar ve hedefler", f"{O['sure_sn']:.0f} sn", f"{plan['ORTAK']} PPO, {O['say']['gecis']} gerçek geçiş; ayrıca {B['dal_adim']} simülasyon adımı (üst sınır {B['dal_adim_ust']}), {sum(x['dal_sn'] for x in O['sinyal']):.0f} sn"],
          *[[f"Aktarım {k}", f"{a4[k]['sure_sn']} sn", f"{a4[k]['guncelleme']} yardımcı güncelleme, minibatch KL {a4[k]['ilk_kl']:.5f} → {a4[k]['son_kl']:.5f}, {a4[k]['mimari']}"] for k in KOLLAR if k != "A"],
          ["Ek olağan eğitim", f"{sum(x['sure_sn'] for x in C['kalici'].values()):.0f} sn", f"{R} tekrar × {len(KOLLAR)} kol × {plan['KALICI']} PPO"], ["Ölçümler", f"{sum(C['sure'].get(k, 0) for k in ('tekrar', 'ana', 'gecikmeli')):.0f} sn", f"en yüksek VRAM {C['vram']} · oturum {C['oturum_sayisi']}"]])
    z("## Sınırlar\n")
    for x in (HIPOTEZLER["egitim_rastlantisi"], HIPOTEZLER["ortak_baslangic"], "Karşılaştırmalı getiri 16 adımla sınırlıdır; daha geç sonuçları göremez. Üç aday 17 eylemin tamamını temsil etmez.",
              "Dallar öğrencinin kendi donuk politikasıyla sürer. 'Daha iyi eylem', bu politika altında kısa vadede daha iyi demektir.", "Düzeltme kuralı, ufuk, aday sayısı ve ek yol insan tasarımıdır; sonuçlara göre tarama yapılmadı.",
              f"{n} ve tekrar başına {nt} dünya küçük ödül farklarını kesin ayırmayı garanti etmez. Belirsizlik eşdeğerlik değildir."):
        z("- " + x)
    z(f"\nKod `{C['kod'][0]}` (`{C['kod'][1]}`) · JAX {C['ortam']['jax']} · Craftax {C['ortam']['craftax']} · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.")
    return "\n".join(T) + "\n"


def readme4_taslak(C):
    K, f2 = C["karar"], lambda x: f"{x['ortalama']:+.2f} [{x['ar95'][0]:+.2f}; {x['ar95'][1]:+.2f}]".replace(".", ",")
    return "\n".join(["<!-- Yayımlanmadı. Mustafa Akbaş onaylarsa README'ye eklenecek taslak. -->",
        f"| Ders 4D | Aynı oyun anından alternatif eylemler karşılaştırıldı ve küçük bir ek sinir yolu yedi eşlenmiş kopyada sınandı. Hüküm: {K['hukum']}. Üç ek öğrenme tekrarında ödül farkı " + ", ".join(f"{a}−{b} {f2(C['gecikmeli'][f'{a}−{b}']['odul'])}" for a, b in KIYAS) + f".{' İhtiyat uyarısı var.' if K['ihtiyat'] else ''} |",
        "| Araştırma öğrencisi | Değişmedi. 3. ders sonu öğrencisi korunuyor. |", f"| Mimari karar | {K['mimari']} |", ""])


RAPOR_DOSYALARI = ("Ders4D.json", "Ders4D.md", "README_Ders4D_taslak.md")
def duzgun(x):
    """JSON gösterimi için 10 ondalık. Kararlar bundan önce, yuvarlanmamış değerlerle verilir; bu adım yalnız dosyayı bire bir yeniden üretilebilir kılar."""
    if isinstance(x, dict):
        return {k: duzgun(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [duzgun(v) for v in x]
    return round(x, 10) if isinstance(x, float) and abs(x) > 1e-4 else x


def rapor_uret(v, yapi):
    C = sonuc_kur(v, yapi)
    return C, {"Ders4D.json": json.dumps(duzgun(C), ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False).encode(),
               "Ders4D.md": rapor4_yaz(C, yapi).encode(), "README_Ders4D_taslak.md": readme4_taslak(C).encode()}


def veri_dosyalari():
    return ["yapilandirma.json", "durum.json", "ortak.npz"] + [f"kol_{k}_temiz.npz" for k in KOLLAR] + [gec_ad(r, k) for r in range(1, PLAN["TEKRAR"] + 1) for k in KOLLAR]


def raporu_bitir(klasor, kaynak, yapi, v, kanca=lambda ad: None):
    v, yapi = json.loads(json.dumps(v, sort_keys=True)), json.loads(json.dumps(yapi, sort_keys=True))     # Rapor, diskten okunan kayıtla aynı sırada üretilir.
    # Önce veri: bütün arşivler ölçümde kullanılan özetleriyle karşılaştırılır. Rapor ancak sonra yazılır.
    eksik = [a for a in veri_dosyalari() if not (klasor.yol / a).is_file()]
    if eksik:
        raise DersHatasi("Beklenen dosyalar eksik; tamamlandı işareti yazılmadı: " + ", ".join(eksik))
    if klasor.json_oku("durum.json")["isler"] != v["isler"]:
        raise BozukKayit("Durum dosyası bellekteki sonuçla aynı değil.")
    for ad, is_ in [(f"kol_{k}_temiz.npz", f"aktarim/{k}") for k in KOLLAR] + [(gec_ad(r, k), f"kalici/{r}/{k}") for r in range(1, yapi["plan"]["TEKRAR"] + 1) for k in KOLLAR]:
        ham, bilgi = (klasor.yol / ad).read_bytes(), v["isler"][is_]
        if hashlib.sha256(ham).hexdigest() != bilgi["dosya_sha256"] or temiz_ac(ham)[1]["agirlik"] != bilgi["agirlik"]:
            raise BozukKayit(f"{ad} ölçümden sonra değişti.")
    if ozet_dosya(klasor.yol / "ortak.npz") != v["ortak"]["dosya_sha256"]:
        raise BozukKayit("ortak.npz kayıtlı özetle aynı değil.")
    kanca("son_arsiv")
    C, dos = rapor_uret(v, yapi)
    for ad, ham in dos.items():
        klasor.yaz(ad, ham)
        kanca(f"rapor/{ad}")
    try:
        klasor.yaz("Dibekgoz_006B_Ders4D_T4.py", kendi_kodu().encode())
    except DersHatasi:
        pass
    kaynak.denetle()
    kanca("tamam")
    klasor.json_yaz("TAMAM.json", dict(deney=klasor.yol.name, hukum=C["karar"]["hukum"], dosyalar={a: ozet_dosya(klasor.yol / a) for a in [*veri_dosyalari(), *RAPOR_DOSYALARI]}, kaynak_dosyalari=dict(kaynak.iz, **kaynak.eski_iz)))
    goster(C, klasor)
    return C


def goster(C, klasor):
    m = (klasor.yol / "Ders4D.md").read_text("utf-8").split("\n## 1 · Bilgi değeri")[0]
    yaz("\n" + m + f"\n… Raporun tamamı: Dibekgoz/006B/Ders4D/{klasor.yol.name}/Ders4D.md")
    yaz(f"\n✔ TAMAMLANDI · hüküm: {C['karar']['hukum']}{' · İHTİYAT UYARISI' if C['karar']['ihtiyat'] else ''} · ana öğrenci ve ders arşivleri değişmedi (SHA-256 baştaki ile aynı) · Ders 4E başlatılmadı · GitHub'a gönderim yok")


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
    yaz(f"Dibekgoz {KOD_SURUMU} · Ders 4D · aynı andan karşılaştırmalı öğrenme ve ek sinir yolu")
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. Önceki derslerin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    deney, _ = kimlik_kur(AYAR, PLAN, KAYNAK)
    if not (kok / "Ders4D" / deney / "TAMAM.json").is_file():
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
        temiz_surec() if os.environ.get("DIBEKGOZ_4D_TEMIZ") else basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None