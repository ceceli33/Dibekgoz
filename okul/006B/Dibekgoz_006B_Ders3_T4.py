# AkbasCore · Dibekgoz 006B · Craftax Classic'te üçüncü ders · Tek hücre
# © 2026 Mustafa Akbaş · AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz. Craftax ayrı MIT lisanslıdır.

# ───────────── KULLANICI AYARLARI ─────────────
TRAIN_SECONDS = 7200     # 3. dersin saf eğitim süresi. Ders başladıktan sonra değiştirmek etkisizdir.
OLCUM_DAKIKALARI = (30, 60, 90)   # Ara ölçümler. Başlangıç ve ders sonu ölçümü her zaman yapılır.
DRY_RUN = False          # True: GPU'da 1 dakikalık prova. Drive'ı yalnız okur, GitHub'a dokunmaz.
SADECE_GITHUB = False    # True: Biten 3. dersi eğitim yapmadan GitHub'a aktarır.
DIL_PILOTU = False       # True: 3. ders bittikten sonra ayrı öğrenci kopyalarında İlk Dost denemesi.
DIL_DAKIKA = 10          # Dil denemesinde koşul başına eğitim dakikası (üç koşul var).
ZORLA_DEVAM = False      # Yalnız başka açık oturum olmadığından eminsen True yap.
# ──────────────────────────────────────────────

import base64, dataclasses, hashlib, importlib, importlib.metadata, importlib.util, io, json, os
import re, subprocess, sys, time, uuid
from email.utils import parsedate_to_datetime
from pathlib import Path
from types import SimpleNamespace
from urllib import error, request
import numpy as np

KOD_SURUMU = "006B-Ders3-1.2"
KOD_OZETI = "e115f83b8233c29b"
SEMA = "dibekgoz-006b/1"
OGRENCI = "005R-106-4-0"
DERS_NO = 3
# 3. ders yalnız bu kayıttan başlayabilir.
DERS2_ARSIV = "0d5c9730ecd7ff610c25e7c6192a957b6b9e2f5679d44277cc799b4a78bc1b58"
DERS2_AGIRLIK = "a57f1b4f1dc5918c046dbca53a13d09dde40040b57f0914edda7501843baefef"
DERS2_GUNCELLEME = 21786
GITHUB_DERS2 = "e430cb4ef9b024f2a1a88c26fbc42db3461ff7fd"
GITHUB_KOD = "okul/006B/Dibekgoz_006B_Ders3_T4.py"
GITHUB_RAPOR = "okul/006B/Ders3.md"
REPO = "ceceli33/Dibekgoz"
TOHUM_YOLU = "okul/ogrenci.npz"
TOHUM_COMMIT = "24ac3925b5190f14d5b90e01f189c72d99cc4a76"
TOHUM_BLOB = "2de7a50a2906166dca2108de85200c1b4ffbe33a"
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


class DersHatasi(RuntimeError): pass
class Cakisma(DersHatasi): pass
class YetkiHatasi(DersHatasi): pass
class AgHatasi(DersHatasi): pass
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


def ac(ham):
    try:
        with np.load(io.BytesIO(ham), allow_pickle=False) as f:
            meta = json.loads(str(f["meta"]))
            diz = {k: f[k] for k in f.files if k != "meta"}
        man = meta.pop("manifest")
        saglam = (meta["sema"] == SEMA and meta["ogrenci"] == OGRENCI and set(man) == set(diz)
                  and all(man[k] == [v.dtype.str, list(v.shape), ozet256(v)] for k, v in diz.items()))
    except Exception as h:
        raise BozukKayit(f"006B kaydı açılamadı ({type(h).__name__}). Sıfırlama yapılmadı.") from None
    if not saglam:
        raise BozukKayit("006B kaydının kimliği, şeması veya bütünlük listesi uyuşmuyor. Sıfırlama yapılmadı.")
    tohum = diz.pop("tohum_npz").tobytes()
    tohum_oku(tohum)
    return {k[2:]: v for k, v in diz.items()}, meta, tohum


def diske_yaz(yol, ham):
    yol = Path(yol)
    gecici = yol.with_name(yol.name + "." + uuid.uuid4().hex + ".gecici")
    with open(gecici, "wb") as f:
        f.write(ham); f.flush(); os.fsync(f.fileno())
    ac(gecici.read_bytes())
    os.replace(gecici, yol)


# ═════════════ 3 · Drive ═════════════
class DriveDepo:
    """Özel tam kayıt. İlk iki dersin arşivlerine hiçbir yol yazmaz."""
    def __init__(self, kok):
        self.kok = Path(kok)
        self.son = self.kok / "son.npz"
        self.saat = time.time()

    def arsiv(self, no):
        p = self.kok / f"ders_{no:04d}.npz"
        return p.read_bytes() if p.is_file() else None

    def arsiv_izi(self):
        return {p.name: ozet_dosya(p) for n in (1, 2) for p in (self.kok / f"ders_{n:04d}.npz", self.kok / f"ders_{n:04d}.json") if p.is_file()}

    def son_kayit(self):
        self.saat = time.time()
        if not self.son.is_file():
            raise BozukKayit(f"{self.son} bulunamadı. Doğru Drive hesabını bağla. Yeni öğrenci oluşturulmadı.")
        h = self.son.read_bytes()
        ac(h)
        return h, blob_kimligi(h)

    def kaydet(self, h, uzak):
        m = ac(h)[1]
        if m["ders"]["no"] != DERS_NO:
            raise BozukKayit("Bu kod yalnız 3. ders kaydı yazar.")
        try:
            eski, sha = self.son_kayit()
            if sha != uzak:
                raise Cakisma("Drive kaydı başka oturumda değişmiş. Üzerine yazılmadı.")
            if ac(eski)[1]["toplam"]["guncelleme"] > m["toplam"]["guncelleme"]:
                raise Cakisma("Drive'da daha ileri bir kayıt var. Üzerine yazılmadı.")
            diske_yaz(self.kok / "onceki.npz", eski)
            diske_yaz(self.son, h)
            if self.son.read_bytes() != h:
                raise BozukKayit("Drive geri okuması farklı.")
            if m["ders"]["durum"] == "bitti":
                self.arsivi_tamamla(h)
        except OSError as x:
            raise AgHatasi(f"Drive'a yazılamadı ({type(x).__name__}).") from None
        self.saat = time.time()

    def arsivi_tamamla(self, h):
        """Yalnız aynı tamamlanmış öğrenciye ait eksikleri onar. Çelişen arşivi koru."""
        m = ac(h)[1]
        if m["ders"]["no"] != DERS_NO or m["ders"]["durum"] != "bitti" or self.son.read_bytes() != h:
            raise Cakisma("Arşiv için güncel, tamamlanmış üçüncü ders gerekli.")
        p = self.kok / f"ders_{DERS_NO:04d}.npz"
        j = p.with_suffix(".json")
        metin = json.dumps(m, ensure_ascii=False, sort_keys=True, allow_nan=False)
        if (p.exists() and p.read_bytes() != h) or (j.exists() and j.read_text("utf-8") != metin):
            raise Cakisma("Farklı bir üçüncü ders arşivi bulundu. Dosyalara dokunulmadı.")
        if not p.exists():
            diske_yaz(p, h)
        if not j.exists():
            self.metin(j.name, metin)
        if p.read_bytes() != h or j.read_text("utf-8") != metin or self.son.read_bytes() != h:
            raise BozukKayit("Ders arşivi doğrulanamadı. GitHub aktarımı durdu.")

    def metin(self, ad, icerik):
        p = self.kok / ad
        g = p.with_name(p.name + ".gecici")
        g.write_text(icerik, encoding="utf-8")
        os.replace(g, p)


def ozet_dosya(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class _Yonlenme(request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):    # Yetki başlığı başka sunucuya taşınmasın.
        return None


def ag_istegi(yontem, url, baslik, veri):
    q = request.Request(url, method=yontem, headers=baslik, data=veri)
    try:
        with request.build_opener(_Yonlenme).open(q, timeout=60) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except error.HTTPError as h:
        return h.code, {k.lower(): v for k, v in h.headers.items()}, h.read()


class Depo:
    KOK = "https://api.github.com/repos/" + REPO

    def __init__(self, anahtar=None, istek=ag_istegi, uyu=time.sleep):
        self._anahtar, self._istek, self._uyu = anahtar, istek, uyu
        self.sahte = False
        self.saat = time.time()
        self._benim = set()      # Bu oturumun gönderdiği içerikler: yanıtı kaybolan kendi yazımız çakışma sayılmaz.

    def _tek(self, yontem, yol, veri=None, kabul="application/vnd.github+json"):
        b = {"Accept": kabul, "Cache-Control": "no-cache", "User-Agent": "Dibekgoz-006B",
             "X-GitHub-Api-Version": "2022-11-28"}
        if self._anahtar:
            b["Authorization"] = "Bearer " + self._anahtar
        if veri is not None:
            veri = json.dumps(veri).encode()
            b["Content-Type"] = "application/json"
        try:
            kod, baslik, govde = self._istek(yontem, self.KOK + yol, b, veri)
        except Exception as h:              # URLError, zaman aşımı, yarım okuma
            raise AgHatasi(f"GitHub bağlantısı kurulamadı ({type(h).__name__}).") from None
        try:
            self.saat = parsedate_to_datetime(baslik["date"]).timestamp()
        except Exception:
            self.saat = time.time()
        return kod, baslik, govde

    @staticmethod
    def _gecici(kod, b):
        return kod >= 500 or kod == 429 or (kod == 403 and (b.get("x-ratelimit-remaining") == "0" or "retry-after" in b))

    def _bekle(self, deneme, b=None):
        try:
            s = float((b or {}).get("retry-after", 2 ** (deneme + 1)))
        except ValueError:
            s = 2 ** (deneme + 1)
        self._uyu(min(60, max(1, s)))

    def oku(self, yol, kabul="application/vnd.github+json", bos_olabilir=False):
        for d in range(5):
            b = None
            try:
                kod, b, govde = self._tek("GET", yol, kabul=kabul)
                if kod == 200:
                    return govde
                if kod == 404 and bos_olabilir:
                    return None
                if not self._gecici(kod, b):
                    raise YetkiHatasi(f"GitHub okuma isteği {kod} döndürdü. Bu durum ilk ders sayılmadı.")
            except AgHatasi:
                pass
            if d < 4:
                self._bekle(d, b)
        raise AgHatasi("GitHub'dan okunamadı. Bu durum ilk ders sayılmadı; biraz sonra aynı hücreyi yeniden çalıştır.")

    def _json(self, yol, **k):
        g = self.oku(yol, **k)
        return None if g is None else json.loads(g)

    def dal_ucu(self):
        return self._json("/git/ref/heads/main")["object"]["sha"]

    def kimlik(self, yol, ref):
        # 1 MB üstünde yalnız object/raw türleri desteklenir; burada sadece blob kimliği gerekiyor.
        j = self._json(f"/contents/{yol}?ref={ref}", kabul="application/vnd.github.object+json", bos_olabilir=True)
        return None if j is None else j["sha"]

    def blob(self, sha):
        ham = self.oku(f"/git/blobs/{sha}", kabul="application/vnd.github.raw+json")
        if blob_kimligi(ham) != sha:
            raise BozukKayit("GitHub'dan inen içerik Git kimliğiyle eşleşmedi.")
        return ham

    def yazma_denemesi(self):
        """Commit oluşturmadan yazma yetkisini sınar: hiçbir dala bağlı olmayan küçük bir blob."""
        for d in range(4):
            b = None
            try:
                kod, b, _ = self._tek("POST", "/git/blobs", {"content": "Dibekgoz 006B yazma denemesi", "encoding": "utf-8"})
                if kod == 201:
                    return
                if not self._gecici(kod, b):
                    raise YetkiHatasi(f"GitHub yazma yetkisi yok ({kod}). DIBEKGOZ_TOKEN yalnız {REPO} için "
                                      "Contents → Read and write yetkili ve süresi geçmemiş olmalı.")
            except AgHatasi:
                pass
            self._bekle(d, b)
        raise AgHatasi("GitHub yazma yetkisi sınanamadı. Ders başlatılmadı.")

    def son_kayit(self):
        """(ham, blob) veya gerçekten hiç kayıt yoksa (None, None)."""
        uc = self.dal_ucu()
        sha = self.kimlik(HEDEF, uc)
        if sha is None:
            if self._json(f"/commits?sha={uc}&path={HEDEF}&per_page=1"):
                raise BozukKayit("Daha önce bir 006B kaydı vardı ama silinmiş. Git geçmişinden geri getir; yeni öğrenci başlatılmadı.")
            return None, None
        return self.blob(sha), sha

    def kaydet(self, ham, onceki, mesaj, yol=None):
        yol = yol or HEDEF
        hedef, catisma = blob_kimligi(ham), 0
        for d in range(5):
            b = None
            try:
                simdi = self.kimlik(yol, "main")
                if simdi == hedef:          # Önceki deneme aslında ulaşmış olabilir.
                    commit = self._json(f"/commits?sha=main&path={yol}&per_page=1")[0]["sha"]
                    return self._dogrula(commit, hedef, ham, yol)
                if simdi != onceki and simdi in self._benim:
                    onceki = simdi
                if simdi != onceki:
                    raise Cakisma("Başka bir oturum GitHub dosyasını değiştirdi. Üzerine yazılmadı.")
                veri = {"branch": "main", "message": mesaj, "content": base64.b64encode(ham).decode()}
                if onceki:
                    veri["sha"] = onceki
                self._benim.add(hedef)
                kod, b, g = self._tek("PUT", f"/contents/{yol}", veri)
                if kod in (200, 201):
                    j = json.loads(g)
                    if j["content"]["sha"] != hedef:
                        raise BozukKayit("GitHub yanıtındaki içerik kimliği uyuşmadı.")
                    return self._dogrula(j["commit"]["sha"], hedef, ham, yol)
                if kod in (409, 422):
                    # Yazma SHA koşullu olduğundan, dosya değişmediyse tek tekrar başkasını ezemez.
                    catisma += 1
                    simdi = self.kimlik(yol, "main")
                    if simdi != hedef and (simdi != onceki or kod == 422 or catisma > 1):
                        raise Cakisma(f"GitHub yazmayı {kod} ile reddetti. Üzerine yazılmadı.")
                elif not self._gecici(kod, b):
                    raise YetkiHatasi(f"GitHub yazma isteğini {kod} ile reddetti. Anahtar yetkisini ve süresini kontrol et.")
            except AgHatasi:
                pass
            if d < 4:
                self._bekle(d, b)
        raise AgHatasi("GitHub kaydı sınırlı denemede doğrulanamadı.")

    def _dogrula(self, commit, hedef, ham, yol):
        if self.kimlik(yol, commit) != hedef:
            raise BozukKayit("Yazılan commit beklenen içeriği göstermiyor.")
        if hashlib.sha256(self.blob(hedef)).digest() != hashlib.sha256(ham).digest():
            raise BozukKayit("Geri okunan baytlar farklı.")
        return commit


# Drive tüm eğitim durumunu ve raporları saklar. GitHub'da yalnız model ve bellek yayımlanır.
HEDEF="okul/006B/son.npz"
def yayin(h):
    state,m,seed=ac(h)
    model={k:v for k,v in state.items() if k.startswith(("par/","bellek/"))}
    if not any(k.startswith("par/") for k in model): raise BozukKayit("Model eksik.")
    tanim=dict(ogrenci=OGRENCI,sema="006B-model-1",ders=m["ders"]["no"],
               guncelleme=m["toplam"]["guncelleme"],agirlik=m["son_agirlik"],
               eski_oyun_adimi=85568,ayar=m["ayar"])
    f=io.BytesIO()
    np.savez_compressed(f,meta=json.dumps(tanim,sort_keys=True),tohum_npz=np.frombuffer(seed,np.uint8),**model)
    return f.getvalue()

def yayinla(git, drive, ham, kod, rapor):
    """Yalnız model alt kümesi, ders kodu ve rapor. Drive kaydının kendisi gönderilmez."""
    m = ac(ham)[1]
    if m["ders"]["no"] != DERS_NO or m["ders"]["durum"] != "bitti":
        raise DersHatasi("Yalnız bitmiş 3. ders yayımlanır.")
    if git is None:
        return ("GitHub bekliyor. Drive kaydı tamam. Colab gizli bilgilerine DIBEKGOZ_TOKEN ekleyip aynı hücreyi "
                "yeniden çalıştırman yeterli; eğitim tekrarlanmaz.")
    dosyalar = [(HEDEF, yayin(ham))]
    if kod and not re.search(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", kod):   # Koda anahtar yapıştırıldıysa yayımlama.
        dosyalar.append((GITHUB_KOD, kod.encode()))
    if rapor:
        dosyalar.append((GITHUB_RAPOR, rapor.encode()))
    izp = drive.kok / "github_ders3.json"
    iz = json.loads(izp.read_text()) if izp.is_file() else {}
    git.yazma_denemesi()
    baglar = []
    for yol, veri in dosyalar:
        yeni, simdi = blob_kimligi(veri), git.kimlik(yol, "main")
        bilinen = set(iz.get(yol, [])) | ({GITHUB_DERS2} if yol == HEDEF else {None})
        if simdi != yeni and simdi not in bilinen:
            raise Cakisma(f"GitHub'daki {yol} tanınmayan bir sürüm ({str(simdi)[:10]}). Üzerine yazılmadı.")
        if simdi is not None and simdi != yeni and yol == HEDEF:
            git.blob(simdi)                 # Üzerine yazılacak dosya önce indirilip kimliği doğrulanır.
        iz.setdefault(yol, []).append(yeni)  # Yanıt kaybolsa da kendi yazımız sonra tanınsın.
        drive.metin(izp.name, json.dumps(iz))
        if simdi != yeni:
            c = git.kaydet(veri, simdi, f"006B · 3. ders · {yol.rsplit('/', 1)[1]} · {m['toplam']['guncelleme']} güncelleme · {m['son_agirlik'][:12]}", yol)
            baglar.append(f"https://github.com/{REPO}/commit/{c}")
    return "GitHub güncel ve geri okunarak doğrulandı." + "".join("\n  " + b for b in baglar)


def github_bagla():
    try:
        from google.colab import userdata
        token=userdata.get("DIBEKGOZ_TOKEN").strip()
    except Exception:
        return None
    return Depo(token) if token else None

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


# ═════════════ 5 · Öğrenci, oyun ve öğrenme (JAX) ═════════════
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
    def blok(S):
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
            cik = dict({x: e[x] for x in ("odul", "bitti", "olum", "hasar", "yeme", "icme")},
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
        return dict(par=p2, adam=ad, bellek=B2, dunya=d, obs=o, gecici=gc, bol=bol, anahtar=k), olcu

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
        return dict(c[5], bitmedi=c[4], basarim=c[1].achievements), {k: v / gec for k, v in c[7].items()}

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
        blok=jax.jit(blok), olc=jax.jit(olc), etki=jax.jit(etki), yokla=jax.jit(yokla), gozle=jax.jit(gozle),
        bellek_fark=jax.jit(bellek_fark), ag_tam=ag_tam, hasar_ayir=hasar_ayir, adam=adam, sec=sec, gecici_yap=gecici_yap)


def numpyye(M, S):
    return M.jax.tree_util.tree_map(np.asarray, M.jax.device_get(S))


def durumu_yukle(M, duz):
    beklenen = duzle(M.sablon())
    if set(beklenen) != set(duz):
        raise BozukKayit("Kayıttaki alanlar bu kod sürümüyle uyuşmuyor. Sıfırlama yapılmadı.")
    for k, v in beklenen.items():
        if tuple(v.shape) != duz[k].shape or np.dtype(v.dtype) != duz[k].dtype:
            raise BozukKayit(f"Kayıttaki {k} dizisinin boyutu veya türü farklı. Sıfırlama yapılmadı.")
    return topla(M.sablon(), duz, M.jnp.asarray)


# ═════════════ 6 · Ölçüm özeti ═════════════
# İlk küme 2. dersle aynı 64 başlangıçtır. İkinci küme hiçbir eğitimde veya ölçümde kullanılmadı.
OLCUM_SETLERI = {"eski": 900601, "yeni": 903003}
OLCUM_SAYILARI = (
    "uzunluk", "yeme", "icme", "hasar", "dinlenme", "hasar_ihtiyac", "hasar_yaratik", "hasar_uykuda", "uyku", "susuz", "ac", "yorgun",
    "su_kritik_gorunur", "su_kritik_gorulmus", "su_kritik_hic", "besin_kritik_gorunur", "besin_kritik_gorulmus", "besin_kritik_hic",
    "acil_su", "acil_su_cozulen", "odun", "tas", "komur", "demir", "elmas", "arac", "zombi", "iskelet",
    "olum_susuz", "olum_ac", "olum_yorgun", "olum_son_ihtiyac", "olum_son_yaratik", "olum_son_ikisi", "olum_su_gorulmus")
BASARIMLAR = ("odun toplama", "masa kurma", "inek yeme", "fidan toplama", "su içme", "tahta kazma", "tahta kılıç", "fidan dikme",
              "zombi yenme", "taş toplama", "taş koyma", "bitki yeme", "iskelet yenme", "taş kazma", "taş kılıç", "uyanma",
              "fırın kurma", "kömür toplama", "demir toplama", "elmas toplama", "demir kazma", "demir kılıç")
KOSULLAR = {    # maske = [eski alarm, eski anılar, yeni bellek]
    "alarm_kapali": (0., 1., 1.), "izler_kapali": (1., 0., 1.), "alarm_ve_izler_kapali": (0., 0., 1.), "yeni_bellek_kapali": (1., 1., 0.)}
KOSUL_ADI = {"acik": "tümü açık", "alarm_kapali": "eski alarm kapalı", "izler_kapali": "eski izler kapalı",
             "alarm_ve_izler_kapali": "alarm + izler kapalı", "yeni_bellek_kapali": "yeni bellek kapalı",
             "eski_ortalamada": "alarm + izler ortalamada sabit", "yeni_ortalamada": "yeni bellek ortalamada sabit"}


def olcum_al(M, par, bellek, kume, maske=(1., 1., 1.)):
    e, ort = M.jax.device_get(M.olc(par, bellek, M.jnp.array(maske, M.jnp.float32), M.jax.random.PRNGKey(OLCUM_SETLERI[kume])))
    ham = {k: (np.round(np.asarray(v, float), 3) if k == "odul" else np.asarray(v).astype(int)).tolist() for k, v in e.items() if k != "basarim"}
    b = np.asarray(e["basarim"])
    ham["basarim"] = b.sum(1).astype(int).tolist()
    ham["basarim_bit"] = (b.astype(np.int64) << np.arange(b.shape[1])).sum(1).tolist()
    return ham, {k: np.asarray(v, float).round(6).tolist() for k, v in ort.items()}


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


def aralik_hesapla(fark, yuzde=95):
    """Eşli fark için dünya düzeyinde yeniden örnekleme. Yalnız test dünyası değişkenliğini kapsar, eğitim tekrarını değil."""
    f = np.asarray(fark, float)
    r = np.random.default_rng(601)
    o = f[r.integers(len(f), size=(4000, len(f)))].mean(1)
    u = (100 - yuzde) / 2
    return [round(float(v), 3) for v in (f.mean(), *np.percentile(o, [u, 100 - u]))]


def esli_fark(x, y, alanlar=("uzunluk", "odul", "basarim", "yeme", "icme", "hasar_ihtiyac", "hasar_yaratik", "tas", "demir", "arac", "zombi", "iskelet")):
    return {k: aralik_hesapla(np.array(x[k], float) - np.array(y[k], float)) for k in alanlar}


def ozet_yaz(ad, o):
    yaz(f"  {ad:<34} yaşam {o['yasam_ort']:>6.1f} · ödül {o['odul_ort']:5.2f} · başarım {o['basarim_ort']:5.2f} · ölüm/1000 {o['bin_geciste_olum']:.2f}"
        f" · ölümde su 0: %{100 * (o['olumde_su0'] or 0):.0f} · su {o['toplam']['icme']} · besin {o['toplam']['yeme']}")


# ── Öğrenci kopyasında iç gözlem ──
def auc(puan, etiket):
    """Rastgele bir olaylı anın, olaysız andan yüksek puan alma olasılığı. 0,5 = ayırt etmiyor."""
    puan, etiket = np.asarray(puan, float).ravel(), np.asarray(etiket, bool).ravel()
    p, n = int(etiket.sum()), int((~etiket).sum())
    if p < 10 or n < 10:
        return None
    _, ters, say = np.unique(puan, return_inverse=True, return_counts=True)
    sira = (np.cumsum(say) - (say - 1) / 2)[ters]
    return round(float((sira[etiket].sum() - p * (p + 1) / 2) / (p * n)), 4)


def ic_gozlem(M, S, no):
    g = {k: np.asarray(v) for k, v in M.jax.device_get(M.gozle(S, M.jax.random.fold_in(M.jax.random.PRNGKey(31003), no))).items()}
    T, H = M.A["T"], M.A["UFUK"]
    def etiket(olay):
        y, canli = np.zeros(g["bitti"][:T].shape, bool), np.ones(g["bitti"][:T].shape, bool)
        for j in range(H):
            y |= canli & olay[j:j + T]
            canli &= ~g["bitti"][j:j + T]
        return y
    teh, kaz = etiket(g["hasar"]), etiket(g["kazanc"])
    def boyut(z):
        z = z[:T].reshape(-1, z.shape[-1]).astype(float)
        o = np.linalg.eigvalsh(np.cov(z.T))[::-1].clip(0)
        return dict(etkin_boyut=round(float(o.sum() ** 2 / (o ** 2).sum()), 2), yuzde99_boyut=int((np.cumsum(o) / o.sum() < .99).sum() + 1),
                    genislik=int(z.shape[1]), doymus=round(float((np.abs(z) > .97).mean()), 4))
    r = g["risk"][:T]
    return dict(ornek=int(teh.size), tehlike_sikligi=round(float(teh.mean()), 4), kazanc_sikligi=round(float(kaz.mean()), 4),
                risk_auc=auc(r[..., 0], teh), risk_ortalama=round(float(r[..., 0].mean()), 4), kazanc_auc=auc(r[..., 1], kaz),
                eski_alarm_auc=auc(g["eski"][:T, :, 0], teh), eski_iz1_auc=auc(g["eski"][:T, :, 1], teh), eski_iz2_auc=auc(g["eski"][:T, :, 2], teh),
                eski_okuma_ort=g["eski"].mean((0, 1)).round(4).tolist(), eski_okuma_ss=g["eski"].std((0, 1)).round(4).tolist(),
                bellek={k: round(float(g[k].mean()), 4) for k in ("bos", "etkin_yuva", "en_buyuk")}, govde=boyut(g["h"]), orta=boyut(g["x"]))


# ── Yeni belleğin yaş defteri: eğitim durumunun dışında, yalnız gözlem ──
YAS_KOVA = (1, 2, 5, 10, 20, 50, 100, 500, 1000, 5000)


def defter_kur(B, no):
    return dict(dogum=[no if x else -1 for x in np.asarray(B["dolu"])], ders_oncesi=np.asarray(B["dolu"]).astype(int).tolist(), omur=[0] * (len(YAS_KOVA) + 1), silinen=0,
                omur_toplam=0, ders_oncesi_silinen=0, tazelenen=0, yoklama=0, okunan_yas=0., bos=0., etkin_yuva=0., en_buyuk=0., kl=0., eylem_degisimi=0.)


def defter_isle(K, f, no):
    for i in np.flatnonzero(f["yeni"] | f["bosalan"]):
        if K["ders_oncesi"][i]:
            K["ders_oncesi_silinen"] += 1       # Gerçek yaşı bilinmiyor; ömür dağılımına katılmaz.
        elif K["dogum"][i] >= 0:
            y = no - K["dogum"][i]
            K["omur"][int(np.searchsorted(YAS_KOVA, y))] += 1; K["silinen"] += 1; K["omur_toplam"] += y
        K["ders_oncesi"][i], K["dogum"][i] = 0, no if f["yeni"][i] else -1
    K["tazelenen"] += int(f["taze"].sum())


def defter_yokla(K, y, no):
    w = np.asarray(y["w"], float)
    yas = np.array([no - b if b >= 0 else 0 for b in K["dogum"]], float)
    K["yoklama"] += 1
    K["okunan_yas"] += float((w * yas).sum() / max(w.sum(), 1e-9))
    for k in ("bos", "etkin_yuva", "en_buyuk", "kl", "eylem_degisimi"):
        K[k] += float(y[k])


def defter_ozeti(K):
    n, s = K["yoklama"], K["silinen"]
    b = np.cumsum(K["omur"])
    i = int(np.searchsorted(b, s / 2)) if s else None
    return dict(silinen=s, ders_oncesi_silinen=K["ders_oncesi_silinen"], ders_oncesinden_kalan=int(sum(K["ders_oncesi"])), tazelenen=K["tazelenen"],
                ortalama_omur=round(K["omur_toplam"] / s, 2) if s else None,
                ortanca_omur_en_cok=None if i is None else (YAS_KOVA[i] if i < len(YAS_KOVA) else f">{YAS_KOVA[-1]}"),
                omur_dagilimi=dict(zip([f"≤{k}" for k in YAS_KOVA] + [f">{YAS_KOVA[-1]}"], K["omur"])), yoklama=n,
                **{k: round(K[k] / n, 4) if n else None for k in ("okunan_yas", "bos", "etkin_yuva", "en_buyuk", "kl", "eylem_degisimi")})


# ═════════════ 7 · Ön kontrol ═════════════
def on_kontrol(M, S, tohum_a, meta, tohum, gpu_sart):
    """Geçici kopyada çalışır; verilen S değişmez. Dönen süre, ısınmış bir güncellemenin süresidir."""
    jax, jnp = M.jax, M.jnp
    # 1) Aktarılan alarm ve anılar, eski 256 girdide özgün hesapla aynı mı?
    fark = np.abs(np.asarray(M.eski_oku(jnp.asarray(TUM_BIT, jnp.float32))) - eski_referans(tohum_a, TUM_BIT)).max()
    if fark > 1e-5:
        raise DersHatasi(f"Eski alarm okuması özgün hesaptan saptı ({fark:.2e}).")
    # 2) Oyun arayüzü
    o, d = M.env.reset(jax.random.PRNGKey(601), M.P)
    bek = np.array([d.player_health, d.player_food, d.player_drink, d.player_energy], float) / 10
    if o.shape != (1345,) or np.abs(np.asarray(o)[IHTIYAC] - bek).max() > 1e-3:
        raise DersHatasi("Craftax gözlem düzeni beklenenden farklı.")
    # 3) Gerçek adım + geri yayılım + kayıt turu; 2 güncelleme ile 1 + kaydet/yükle + 1 karşılaştırması
    b = time.monotonic()
    S1, _ = M.blok(S); jax.block_until_ready(S1)
    derleme = time.monotonic() - b
    if gpu_sart and "cuda" not in str(S1["obs"].devices()).lower() and "gpu" not in str(S1["obs"].devices()).lower():
        raise DersHatasi("Güncelleme GPU'da çalışmadı.")
    b = time.monotonic()
    S2, o2 = M.blok(S1); jax.block_until_ready(S2)
    sure = time.monotonic() - b
    if not bool(o2["sonlu"]):
        raise DersHatasi("Isınma güncellemesinde sonlu olmayan sayı oluştu.")
    ham = paketle(numpyye(M, S1), meta, tohum)
    yuk = durumu_yukle(M, ac(ham)[0])
    esit = all(np.array_equal(np.asarray(x), np.asarray(y)) for x, y in zip(jax.tree_util.tree_leaves(S1), jax.tree_util.tree_leaves(yuk)))
    if not esit:
        raise DersHatasi("Kaydet/yükle turu bire bir aynı durumu vermedi.")
    S3, _ = M.blok(yuk)
    tam, kay = True, 0.
    for x, y in zip(jax.tree_util.tree_leaves(S2), jax.tree_util.tree_leaves(S3)):
        x, y = np.asarray(x), np.asarray(y)
        if x.dtype.kind == "f":
            kay = max(kay, float(np.abs(x - y).max()) if x.size else 0.)
        else:
            tam &= np.array_equal(x, y)
    degisim = max(float(np.abs(np.asarray(x) - np.asarray(y)).max()) for x, y in
                  zip(jax.tree_util.tree_leaves(S["par"]), jax.tree_util.tree_leaves(S1["par"])))
    if degisim == 0:
        raise DersHatasi("Güncelleme parametreleri değiştirmedi.")
    yaz(f"Ön kontrol tamam · eski 256 girdi farkı {fark:.1e} · derleme+ilk güncelleme {derleme:.0f} sn · sonraki güncelleme {sure:.2f} sn"
        f" (≈{M.A['N'] * M.A['T'] / sure:,.0f} geçiş/sn) · kayıt {len(ham) / 1e6:.2f} MB")
    yaz(f"Devam sınaması · kaydet/yükle bire bir · 2 güncelleme ile 1+yükle+1: tam sayılar {'aynı' if tam else 'FARKLI'}, en büyük kayan nokta farkı {kay:.1e}")
    if not tam or kay > 1e-4:
        yaz("  Uyarı: yüklenen durum bire bir aynı olduğundan fark, cihazın tekrarlı hesapta ürettiği farktır. Bit düzeyinde tekrarlanabilirlik iddia edilmiyor.")
    return dict(derleme_sn=round(derleme, 1), guncelleme_sn=round(sure, 3), eski256_fark=float(fark), devam_tamsayi_ayni=bool(tam),
                devam_kayan_fark=kay, kayit_bayt=len(ham))


# ═════════════ 8 · Ders ═════════════
def yeni_meta(tohum_m, A, surumler):
    return dict(sema=SEMA, ogrenci=OGRENCI, kod_surumu=KOD_SURUMU, kod_ozeti=KOD_OZETI, ayar=A, surumler=surumler,
                kaynak=dict(depo=REPO, commit=TOHUM_COMMIT, yol=TOHUM_YOLU, blob=TOHUM_BLOB, sha256=TOHUM_SHA256,
                            eski_oyun_adimi=tohum_m["i"], not_="Eski adımlar Craftax adımı değildir."),
                toplam=dict(guncelleme=0, vektor_adimi=0, egitim_sn=0., odul=0., bolum_odul=0.), ders=None, dersler=[], ilk_olcum=None,
                oturum=None, onceki_blob=None)


def ekle(hedef, o):
    for k, v in o["say"].items():
        v = np.asarray(v)
        if v.ndim:
            hedef[k] = (np.array(hedef.get(k, [0] * len(v))) + v).astype(int).tolist()
        else:
            hedef[k] = hedef.get(k, 0) + int(v)
    for k, v in o["kes"].items():
        hedef[k] = hedef.get(k, 0.) + float(v)


def ders_durumu(h, A):
    """Kaydın 3. derse izinli bir başlangıç, yarım veya bitmiş hâl olduğunu doğrular. Başka hiçbir kayıtla sürülmez."""
    a, m, _ = ac(h)
    D, n = m["ders"], m["toplam"]["guncelleme"]
    kimlik = agirlik_id({k[4:]: v for k, v in a.items() if k.startswith("par/")})
    if (kimlik != m["son_agirlik"] or m["ayar"] != A or int(a["adam/t"]) != n * A["MINI"] * A["GECIS"]
            or m["toplam"]["gecis"] != A["N"] * A["T"] * n):
        raise BozukKayit("Ağırlık kimliği, ayar veya sayaçlar uyuşmuyor. Ders başlatılmadı.")
    if D["no"] == DERS_NO - 1 and D["durum"] == "bitti":
        if kimlik != DERS2_AGIRLIK or n != DERS2_GUNCELLEME:
            raise BozukKayit("Bu, beklenen 2. ders sonu öğrencisi değil. Ders başlatılmadı.")
        if hashlib.sha256(h).hexdigest() != DERS2_ARSIV:
            raise BozukKayit("2. ders kaydının SHA-256 değeri beklenen arşivle aynı değil. Ders başlatılmadı.")
        return "yeni"
    if D["no"] == DERS_NO and D["ilk_agirlik"] == DERS2_AGIRLIK and D["ilk_guncelleme"] == DERS2_GUNCELLEME and n >= DERS2_GUNCELLEME:
        return "bitti" if D["durum"] == "bitti" else "yarim"
    raise BozukKayit(f"Kayıt {D['no']}. derse ait ({D['durum']}). Bu defter yalnız 2. ders sonundan 3. dersi yürütür.")


def iki_kume_olc(M, S, D, ad, etiket):
    """Aynı 64 ve yeni 64 başlangıçta ölçer. Süresi eğitim süresine katılmaz."""
    b = time.monotonic()
    k = dict(egitim_sn=round(D["gecen_sn"], 2), guncelleme=int(np.asarray(S["adam"]["t"])) // (M.A["MINI"] * M.A["GECIS"]))
    for kume in OLCUM_SETLERI:
        k[kume], k["ort_" + kume] = olcum_al(M, S["par"], S["bellek"], kume)
    k["ic"] = ic_gozlem(M, S, k["guncelleme"])
    D["olcumler"][ad] = k
    dt = time.monotonic() - b
    D["sure"]["olcum_sn"] += dt
    k["olcum_sn"] = round(dt, 1)
    yaz(f"Ölçüm · {etiket} ({dt:.0f} sn, eğitim süresine dahil değil)")
    for kume in OLCUM_SETLERI:
        ozet_yaz(f"{kume} 64 dünya", olcum_ozeti(k[kume]))


def onceki_dersi_olc(M, depo, D):
    """1. ders arşivini yalnız okuyarak yeni dünyalarda ölçer: genelleme eğrisinin başlangıç noktası."""
    try:
        h = depo.arsiv(1)
        if h is None:
            raise FileNotFoundError
        S1 = durumu_yukle(M, ac(h)[0])
        b = time.monotonic()
        D["ders1_yeni"] = olcum_al(M, S1["par"], S1["bellek"], "yeni")[0]
        D["sure"]["olcum_sn"] += time.monotonic() - b
        ozet_yaz("1. ders sonu, yeni 64 dünya", olcum_ozeti(D["ders1_yeni"]))
    except Exception as x:
        D["ders1_yeni"] = None
        yaz(f"1. ders arşivi yeni dünyalarda ölçülemedi ({type(x).__name__}). Raporda ölçülmedi yazılacak.")


def ders(depo, *, saniye, A, yerel, gpu_sart, yazilir, zorla=False, ilk_kayit=30, aralik=300, kayit_siniri=900,
         olcum_sn=(1800, 3600, 5400), log_sn=60, yokla_her=10):
    """3. dersi başlatır veya kaldığı yerden sürdürür. (S, meta, tohum, son kayıt baytları) döner."""
    yerel = Path(yerel)
    ham, uzak = depo.son_kayit()
    hal = ders_durumu(ham, A)
    arsiv_izi = depo.arsiv_izi()
    kendi = False
    if yazilir and yerel.is_file():
        y = yerel.read_bytes()
        kendi = y == ham
        if not kendi:
            try:
                ym = ac(y)[1]
                ders_durumu(y, A)
                turev = ym["onceki_blob"] == uzak and ym["toplam"]["guncelleme"] >= ac(ham)[1]["toplam"]["guncelleme"]
            except DersHatasi:
                turev = False
            if turev:
                yaz("Drive'a ulaşmamış yerel kayıt bulundu ve Drive kaydından türediği doğrulandı. Oradan sürüyor.")
                depo.kaydet(y, uzak)
                ham, uzak = depo.son_kayit()
                hal, kendi = ders_durumu(ham, A), True
            else:
                ayri = yerel.with_name(f"{yerel.stem}_ayrisan_{blob_kimligi(y)[:8]}.npz")
                os.replace(yerel, ayri)
                yaz(f"Drive'dan ayrışmış yerel kopya {ayri.name} adıyla saklandı.")
    duz, meta, tohum = ac(ham)
    ot = meta["oturum"] or {}
    yas = depo.saat - ot.get("son_kayit", 0)
    if hal == "bitti" and yazilir:
        raise DersHatasi("3. ders zaten bitmiş. 4. ders otomatik başlatılmaz.")
    if yazilir and ot.get("durum") == "suruyor" and yas < kayit_siniri and not zorla and not kendi:
        raise Cakisma(f"Başka bir oturum {yas / 60:.0f} dk önce kayıt yaptı ve hâlâ açık olabilir. O oturum kapandıysa "
                      f"{(kayit_siniri - yas) / 60:.0f} dk sonra yeniden dene veya ZORLA_DEVAM = True yap.")
    tohum_a, _ = tohum_oku(tohum)
    M = motor_kur(A, tohum_a)
    jax = M.jax
    S = durumu_yukle(M, duz)
    surumler = {k: surum(k) for k in ("jax", "jaxlib", "flax", "numpy", "craftax")}
    surumler.update(python=sys.version.split()[0], aygit=str(jax.devices()[0].device_kind))
    top, ilk_id = meta["toplam"], agirlik_id(S["par"])
    yaz(f"Öğrenci {OGRENCI} doğrulandı · ağırlık {ilk_id[:16]} · {top['guncelleme']:,} güncelleme · {top['gecis']:,} geçiş")
    if hal == "yarim" and yazilir:          # Prova, yarım derse dokunmaz; kendi kısa dersini bellekte kurar.
        D = meta["ders"]
        yaz(f"Yarım kalan 3. ders sürüyor · tamamlanan {D['gecen_sn'] / 60:.1f} dk · kalan {max(0, D['hedef_sn'] - D['gecen_sn']) / 60:.1f} dk")
        if D["hedef_sn"] != saniye:
            yaz(f"Not: dersin hedefi başlangıçta {D['hedef_sn'] / 60:g} dk seçilmişti; o değer geçerli.")
    else:
        D = meta["ders"] = dict(no=DERS_NO, hedef_sn=saniye, gecen_sn=0., durum="suruyor", ilk_guncelleme=top["guncelleme"], ilk_agirlik=ilk_id,
                                say={}, oturum_sayisi=0, olcumler={}, seri=[], defter=defter_kur(numpyye(M, S["bellek"]), top["guncelleme"]),
                                sure=dict(olcum_sn=0., kayit_sn=0., hazirlik_sn=0.))
        yaz(f"3. ders · {saniye / 60:g} dk eğitim · mimari, oyun ve ödül 2. dersle aynı")
    b = time.monotonic()
    meta.update(kod_surumu=KOD_SURUMU, kod_ozeti=KOD_OZETI, surumler=surumler, onceki_blob=uzak)
    meta["on_kontrol"] = on_kontrol(M, S, tohum_a, meta, tohum, gpu_sart)
    D["sure"]["hazirlik_sn"] += time.monotonic() - b
    D["oturum_sayisi"] += 1
    meta["oturum"] = dict(kimlik=uuid.uuid4().hex[:12], durum="suruyor", son_kayit=depo.saat)

    def kaydet(etiket, durum="suruyor"):
        nonlocal uzak, ham
        b = time.monotonic()
        meta["oturum"].update(durum=durum, son_kayit=time.time())
        meta["son_agirlik"] = D["son_agirlik"] = agirlik_id(S["par"])
        h = paketle(numpyye(M, S), meta, tohum)
        diske_yaz(yerel, h)
        if yazilir:
            depo.kaydet(h, uzak)
            uzak = meta["onceki_blob"] = blob_kimligi(h)
        ham = h
        D["sure"]["kayit_sn"] += time.monotonic() - b
        yaz(f"  {'Drive’a kaydedildi ve geri okundu' if yazilir else 'Yalnız yerel prova kaydı'} · {etiket} · {len(h) / 1e6:.2f} MB · {top['guncelleme']:,} güncelleme")

    oturum_sn, ilk_yapildi, son_log, son_kayit, pencere = 0., False, D["gecen_sn"], D["gecen_sn"], {}
    try:
        if "0" not in D["olcumler"]:
            iki_kume_olc(M, S, D, "0", "ders başı")
            onceki_dersi_olc(M, depo, D)
        while D["gecen_sn"] < D["hedef_sn"]:
            b = time.monotonic()
            S2, o = M.blok(S)
            jax.block_until_ready(S2)
            o = jax.device_get(o)
            dt = time.monotonic() - b
            if not bool(o["sonlu"]):
                raise DersHatasi("Sonlu olmayan parametre oluştu. Bu güncelleme atıldı.")
            fark = {k: np.asarray(v) for k, v in jax.device_get(M.bellek_fark(S["bellek"], S2["bellek"])).items()}
            S = S2                      # Yalnız tamamlanmış ve sonlu güncelleme kabul edilir.
            oturum_sn += dt; D["gecen_sn"] += dt; top["egitim_sn"] += dt
            top["guncelleme"] += 1; top["vektor_adimi"] += A["T"]
            for q in (top, D["say"], pencere):
                ekle(q, o)
            defter_isle(D["defter"], fark, top["guncelleme"])
            if top["guncelleme"] % yokla_her == 0:
                defter_yokla(D["defter"], jax.device_get(M.yokla(S["par"], S["bellek"], S["obs"], S["gecici"])), top["guncelleme"])
            g = D["gecen_sn"]
            if g - son_log >= log_sn or g >= D["hedef_sn"]:
                w, q = pencere, o["ogr"]
                bo = max(w["bolum"], 1)
                satir = dict(dk=round(g / 60, 2), bolum=w["bolum"], yasam=round(w["bolum_uzunluk"] / bo, 1), odul=round(w["bolum_odul"] / bo, 3),
                             olum_binde=round(1000 * w["olum"] / w["gecis"], 3), su_binde=round(1000 * w["icme"] / w["gecis"], 2),
                             besin_binde=round(1000 * w["yeme"] / w["gecis"], 2), susuz_olum=oran(w["olurken_susuz"], w["olum"]),
                             entropi=round(float(q["entropi"]), 3), kl=round(float(q["kl_son"]), 5), deger=round(float(q["deger"]), 4),
                             gradyan=round(float(q["gradyan"]), 3), risk=round(float(q["risk"]), 4),
                             basarim=[round(x / bo, 3) for x in w["basarim"]])
                D["seri"].append(satir)
                bolum = f"yaşam {satir['yasam']:.0f} · ödül {satir['odul']:.2f}" if w["bolum"] else "biten bölüm yok"
                yaz(f"{g / 60:6.1f} dk · geçiş {top['gecis']:,} · {bolum} · su/besin {w['icme']}/{w['yeme']} · ölüm/1000 {satir['olum_binde']:.2f}"
                    f" · bellek yazma {w['yazma']} · entropi {satir['entropi']:.2f} · KL {satir['kl']:.4f} · değer kaybı {satir['deger']:.3f}")
                son_log, pencere = g, {}
            ara = False
            for sn in olcum_sn:
                ad = f"{sn / 60:g}"
                if sn <= g and sn < D["hedef_sn"] and ad not in D["olcumler"]:
                    iki_kume_olc(M, S, D, ad, f"{ad}. dakika")
                    ara = True
            if g < D["hedef_sn"] and (ara or (not ilk_yapildi and oturum_sn >= ilk_kayit) or int(g // aralik) > int(son_kayit // aralik)):
                try:
                    kaydet("ara kayıt")
                except AgHatasi as h:
                    yaz(f"  Uyarı: {h} Yerel doğrulanmış kopya: {yerel}. Ders sürüyor, sonraki kayıtta yeniden denenecek.")
                ilk_yapildi, son_kayit = True, g
        D["durum"] = "olcum"
        D["tasma_sn"] = round(D["gecen_sn"] - D["hedef_sn"], 3)
        kaydet("eğitim bitti, son ölçüm öncesi")
        son_olcumler(M, S, D, lambda: kaydet("son ölçüm sürüyor"))
        D["rapor"] = ders_raporu(M, S, meta)
        D["durum"] = "bitti"
        meta["dersler"].append({k: v for k, v in D.items() if k not in ("olcumler", "seri", "kosullar", "defter", "ders1_yeni")})
        if depo.arsiv_izi() != arsiv_izi:
            raise BozukKayit("İlk iki dersin arşivleri ders sırasında değişmiş. Bu kod onlara yazmaz; Drive'ı kontrol et.")
        kaydet("ders sonu", "kapandi")
    except KeyboardInterrupt:
        # Yarım sayaçları güncel kaydın üzerine yazma.
        if (int(np.asarray(S["adam"]["t"])) != top["guncelleme"] * A["GECIS"] * A["MINI"]
                or top["gecis"] != top["guncelleme"] * A["N"] * A["T"] or D["durum"] == "bitti"):
            raise DersHatasi("Kayıt geçişi kesildi. Aynı hücreyi son doğrulanmış durumdan sürdür.") from None
        yaz("Durdurma isteği alındı. Tamamlanan güncellemeler kaydediliyor.")
        kaydet("elle durduruldu", "kapandi")
    except DersHatasi as h:
        raise type(h)(f"{h} Son yerel kopya: {yerel}. Ortam kapanmadan aynı hücreyi yeniden çalıştır veya dosyayı indir.") from None
    yaz(f"3. ders {'tamamlandı' if D['durum'] == 'bitti' else 'yarım'} · eğitim {D['gecen_sn']:.1f} sn · ölçüm {D['sure']['olcum_sn']:.0f} sn · kayıt {D['sure']['kayit_sn']:.0f} sn"
        f" · hazırlık {D['sure']['hazirlik_sn']:.0f} sn · toplam {top['guncelleme']:,} güncelleme, {top['gecis']:,} geçiş")
    return S, meta, tohum, ham


def son_olcumler(M, S, D, ara_kaydet):
    """Son ölçüm ve kapatma koşulları. Hepsi kopyada çalışır; yarıda kalırsa bitenler tekrarlanmaz."""
    if "son" not in D["olcumler"]:
        iki_kume_olc(M, S, D, "son", "ders sonu")
    K = D.setdefault("kosullar", {})
    once = agirlik_id(S["par"]), ozet_bellek(S)
    for ad in list(KOSULLAR) + ["eski_ortalamada", "yeni_ortalamada"]:
        kol = K.setdefault(ad, {})
        for kume in OLCUM_SETLERI:
            if kume in kol:
                continue
            b = time.monotonic()
            par, maske = S["par"], KOSULLAR.get(ad)
            if maske is None:
                hangi = ad.split("_")[0]
                par = ortalamada_sabitle(M, par, D["olcumler"]["son"]["ort_" + kume], hangi)
                maske = KOSULLAR["alarm_ve_izler_kapali" if hangi == "eski" else "yeni_bellek_kapali"]
            K[ad][kume] = olcum_al(M, par, S["bellek"], kume, maske)[0]
            ozet_yaz(f"{KOSUL_ADI[ad]} ({kume})", olcum_ozeti(K[ad][kume]))
            D["sure"]["olcum_sn"] += time.monotonic() - b
            ara_kaydet()
    if (agirlik_id(S["par"]), ozet_bellek(S)) != once:
        raise BozukKayit("Ölçüm ana öğrenciyi değiştirdi.")


def ozet_bellek(S):
    return hashlib.sha256("".join(ozet256(np.asarray(v)) for _, v in sorted(S["bellek"].items())).encode()).hexdigest()


def havuz(k):
    return birlestir(k["eski"], k["yeni"])


def beceri_tablosu(ilk, son):
    """İki kümenin 128 dünyası birlikte, dünya eşli. 22 karşılaştırma yapıldığından %99 aralık kullanılır."""
    a, b = basarim_matrisi(havuz(ilk)), basarim_matrisi(havuz(son))
    t = []
    for i, ad in enumerate(BASARIMLAR):
        f = aralik_hesapla(b[:, i] - a[:, i], 99)
        p, q = round(float(a[:, i].mean()), 3), round(float(b[:, i].mean()), 3)
        durum = ("gelişti" if f[1] > 0 else "geriledi" if f[2] < 0 else "yerleşik" if min(p, q) >= .9 else
                 "henüz yok" if max(p, q) <= .05 else "belirgin değişim yok")
        t.append(dict(beceri=ad, ilk=p, son=q, fark=f, durum=durum))
    return t


def ihtiyac_karari(R):
    """Eşikler ders başlamadan sabitlendi. 0 kanıt yok · 1 zayıf · 2 orta · 3 güçlü. Eşikler sezgisel bir ön kayıttır, istatistiksel test değildir."""
    s, yok = R["havuz_son"], lambda x: 0. if x is None else x
    ic, df = R["ic_son"], R["bellek"]
    t = []
    def koy(ihtiyac, gelisim, duzey, kanit):
        t.append(dict(ihtiyac=ihtiyac, gelisim=gelisim, duzey=int(duzey), kanit=kanit))
    x, y = yok(s["su_kritik_gorulmus"]), yok(s["olumde_su0"])
    koy("Önceden görülen suya dönüşü araştırma", "Çalışma belleği ve planlama", 3 if x >= .5 and y >= .4 else 2 if x >= .3 and y >= .3 else 1 if x >= .15 else 0,
        f"Su ≤ 3 iken adımların %{100 * x:.0f}'ında su bu yaşamda görülmüş ama artık görüş dışında; ölümlerin %{100 * y:.0f}'ında su 0")
    f, bos, om = R["kosul_fark"]["yeni_bellek_kapali"]["odul"], yok(df["bos"]), df["ortalama_omur"]
    n = int(f[1] <= 0) + int(df["bos"] is not None and bos < .05) + int(om is not None and om < 50)
    koy("Yararlı kayıtların kaybolması", "Seçici ve genişleyebilir bellek", 2 if n == 3 else 1 if n == 2 else 0,
        f"Yeni belleğin ödüle katkısı {f[0]:+.2f} [{f[1]:+.2f}, {f[2]:+.2f}]; 'hiçbir şey hatırlama' ağırlığı {bos:.3f}; ortalama kayıt ömrü {om} güncelleme. "
        "Bu ölçümler tek başına seçicilik veya kapasite sorununu kanıtlamaz")
    ger = [b["beceri"] for b in R["beceri"] if b["durum"] == "geriledi"]
    odul = R["fark"]["havuz"]["odul"]
    koy("Eski deneyimleri unutma", "Silikon Hipokampüs", 3 if len(ger) >= 3 or odul[2] < 0 else 2 if ger else 0, "Gerileyen beceriler: " + (", ".join(ger) or "yok"))
    yr, au = yok(s["can_kaybinda_yaratik"]), ic["risk_auc"]
    koy("Tehlikeyi yanlış değerlendirme", "Öğrenebilir amigdala", int(yr >= .6) + int(au is not None and au < .75) + int(yr >= .6 and au is not None and au < .75),
        f"Can kaybının %{100 * yr:.0f}'ı yaratıklardan; risk tahmini AUC {au}; eski alarm AUC {ic['eski_alarm_auc']}")
    sg = R["son_bolum_fark"]
    dur = sg is not None and sg["odul"][1] <= 0
    dolu = ic["orta"]["yuzde99_boyut"] >= .9 * ic["orta"]["genislik"]
    koy("Mevcut ağın yetersizliği", "Kontrollü sinir ağı genişlemesi", int(dur) + int(dolu) + int(dur and dolu),
        f"Son yarıda ödül farkı {'ölçülmedi' if sg is None else '%+.2f [%+.2f, %+.2f]' % tuple(sg['odul'])}; orta katmanda varyansın %99'u {ic['orta']['yuzde99_boyut']}/{ic['orta']['genislik']} boyutta")
    e, y2, ar = R["fark"]["eski"]["odul"], R["fark"]["yeni"]["odul"], R["genelleme_acigi"]
    koy("Yeni durumlara uyum sağlayamama", "Yeni temsil ve öğrenme mekanizmaları", 3 if e[1] > 0 and y2[1] <= 0 and ar[2] < 0 else 2 if ar[2] < 0 else 1 if e[1] > 0 and y2[1] <= 0 else 0,
        f"Ödül artışı eski dünyalarda {e[0]:+.2f}, yenilerde {y2[0]:+.2f}; ders sonunda yeni − eski {ar[0]:+.2f} [{ar[1]:+.2f}, {ar[2]:+.2f}]")
    koy("İletişim ihtiyacı", "İlk Dost ve Türkçe semboller", 0, "Ana derste ölçülmedi; bu ortamda iletişim yok")
    return aday_sec(t)


def aday_sec(t):
    t = sorted(t, key=lambda q: (-q["duzey"], q["gelisim"]))
    puan = t[0]["duzey"]
    ortak = [q["gelisim"] for q in t if q["duzey"] == puan and puan >= 2]
    if not ortak:
        sec = dict(ihtiyac="Gelişimin sürmesi", gelisim="Mevcut eğitimin devamı", duzey=0, kanit="Yeterli bulgu yok")
    elif len(ortak) > 1:
        sec = dict(ihtiyac="Eşit puan", gelisim="Ek karşılaştırma", duzey=puan, kanit="Tek bir aday seçilmedi")
    else:
        sec = t[0]
    return dict(tablo=t, secilen=sec, berabere=ortak if len(ortak)>1 else [])


KONTROLLU_DENEY = {
    "Ek karşılaştırma": "Tek aday seçilmedi. Eşit puanlı hipotezleri aynı öğrencinin kopyalarında, eşit geçiş bütçesi ve yeni ortak başlangıçlarla ayrı ayrı sınayın. Sonuç ayrışana kadar mimariyi değiştirmeyin.",
    "Çalışma belleği ve planlama": "Aynı 3. ders sonu öğrencisinden üç kopya: (a) değişmeden, (b) bölüm içi tekrarlayan bellek eklenmiş, çıkışı sıfırdan başlayan, (c) aynı sayıda parametre eklenmiş ama belleksiz. Üçü eşit geçiş sayısı ve aynı tohumlarla eğitilir. Kaynak konumunu değerlendirme sırasında izleyin. Aynı suya dönüşü yeni su bulmaktan ayırın ve başlangıç mesafesi ile yol engellerini eşleştirin. Birincil ölçü: su ≤ 3 iken görülmüş suya dönüş ve susuz ölüm oranı.",
    "Seçici ve genişleyebilir bellek": "Dört kopya: (a) değişmeden, (b) yalnız seçici okuma ve 'hatırlama' seçeneği düzeltilmiş 64 yuva, (c) yalnız 256 yuva, (d) ikisi birlikte. Birincil ölçü: belleği kapatınca oluşan ödül kaybı ve kayıt ömrü.",
    "Silikon Hipokampüs": "Kopyalar: (a) değişmeden, (b) gerileyen becerilere ait yaşantıların uyku benzeri tekrarı, (c) aynı miktarda rastgele tekrar. Birincil ölçü: gerileyen becerilerin geri dönüşü ve diğerlerinin korunması.",
    "Öğrenebilir amigdala": "Kopyalar: (a) değişmeden, (b) eski alarm ağırlıkları düşük hızla öğrenebilir, (c) aynı boyutta sıfırdan alarm. Birincil ölçü: yaratık hasarı ve tehlike AUC değeri.",
    "Kontrollü sinir ağı genişlemesi": "Kopyalar: (a) değişmeden, (b) çıkışı sıfırdan başlayan ek nöronlarla genişletilmiş, (c) değişmeden ama öğrenme hızı ayarlanmış. Birincil ölçü: iki kümede ödül artışı.",
    "Yeni temsil ve öğrenme mekanizmaları": "Kopyalar: (a) değişmeden, (b) gözlem aynalama gibi temsil düzenlemesi, (c) daha çok paralel dünya. Birincil ölçü: yeni dünyalardaki ödül.",
    "Mevcut eğitimin devamı": "Aynı yapıyla devam; bu dersin ölçümleri aynen tekrarlanır."}


def ders_raporu(M, S, meta):
    D = meta["ders"]
    O, K = D["olcumler"], D["kosullar"]
    ilk, son = O["0"], O["son"]
    ara = [k for k in O if k not in ("0", "son")]
    ara.sort(key=float)
    sira = ["0"] + ara + ["son"]
    yari = min(ara, key=lambda k: abs(O[k]["egitim_sn"] - D["gecen_sn"] / 2)) if ara else None
    r = np.random.default_rng(601)
    e, y = np.array(son["eski"]["odul"]), np.array(son["yeni"]["odul"])
    acik = y[r.integers(len(y), size=(4000, len(y)))].mean(1) - e[r.integers(len(e), size=(4000, len(e)))].mean(1)
    fk = lambda a, b: dict(eski=esli_fark(a["eski"], b["eski"]), yeni=esli_fark(a["yeni"], b["yeni"]), havuz=esli_fark(havuz(a), havuz(b)))
    R = dict(ozet={k: {q: olcum_ozeti(O[k][q]) for q in OLCUM_SETLERI} for k in sira}, fark=fk(son, ilk),
             asama_fark={f"{a}→{b}": fk(O[b], O[a])["havuz"] for a, b in zip(sira, sira[1:])},
             son_bolum_fark=fk(son, O[yari])["havuz"] if yari else None, genelleme_acigi=[round(float(v), 3) for v in (y.mean() - e.mean(), *np.percentile(acik, [2.5, 97.5]))],
             havuz_son=olcum_ozeti(havuz(son)), havuz_ilk=olcum_ozeti(havuz(ilk)), beceri=beceri_tablosu(ilk, son),
             kosul={k: {q: olcum_ozeti(v[q]) for q in OLCUM_SETLERI} for k, v in K.items()},
             kosul_fark={k: esli_fark(havuz(son), havuz(v)) for k, v in K.items()}, bellek=defter_ozeti(D["defter"]),
             ic={k: O[k]["ic"] for k in sira}, ic_son=son["ic"], ic_ilk=ilk["ic"], ders1_yeni=olcum_ozeti(D["ders1_yeni"]) if D.get("ders1_yeni") else None,
             parametre=int(sum(np.size(x) for x in M.jax.tree_util.tree_leaves(S["par"]))))
    R["karar"] = ihtiyac_karari(R)
    D["rapor_md"] = rapor_yaz(R, meta, sira)
    yaz("\n" + "\n".join(D["rapor_md"].split("\n")[:60]) + "\n… Raporun tamamı Drive'daki Ders3.md dosyasında.")
    return R


def tr(x, n=2):
    return "ölçülmedi" if x is None else f"{x:.{n}f}".replace(".", ",")


def yz(x):
    return "ölçülmedi" if x is None else f"%{100 * x:.1f}".replace(".", ",")


def ar(f, n=2):
    return f"{f[0]:+.{n}f} [{f[1]:+.{n}f}; {f[2]:+.{n}f}]".replace(".", ",")


def hukum(f):
    return "arttı" if f[1] > 0 else "azaldı" if f[2] < 0 else "belirsiz"


def rapor_yaz(R, meta, sira):
    D, T = meta["ders"], []
    top, z = meta["toplam"], T.append
    adlar = {k: "Ders başı" if k == "0" else "Ders sonu" if k == "son" else f"{k}. dakika" for k in sira}
    def tablo(bas, satir):
        z("| " + " | ".join(bas) + " |"); z("|" + "---|" * len(bas))
        for q in satir:
            z("| " + " | ".join(str(v) for v in q) + " |")
        z("")
    F, k = R["fark"], R["karar"]
    z("# Dibekgoz 006B · Üçüncü ders\n")
    z(f"{meta['surumler']['aygit']} üzerinde Craftax Classic, aynı öğrenci ({OGRENCI}) ve aynı mimariyle {D['gecen_sn']:.0f} saniye eğitim. "
      f"Bu derste {top['guncelleme'] - D['ilk_guncelleme']} güncelleme ve {D['say']['gecis']} çevre geçişi yapıldı. Ağırlık kimliği `{D['ilk_agirlik'][:16]}…` → `{D['son_agirlik'][:16]}…`.\n")
    z("## Sonuç\n")
    z(f"- Ödül, aynı 64 dünyada {hukum(F['eski']['odul'])}: {ar(F['eski']['odul'])}. Yeni 64 dünyada {hukum(F['yeni']['odul'])}: {ar(F['yeni']['odul'])}.")
    z(f"- Yaşam süresi, aynı dünyalarda {hukum(F['eski']['uzunluk'])}: {ar(F['eski']['uzunluk'], 1)}. Yeni dünyalarda {hukum(F['yeni']['uzunluk'])}: {ar(F['yeni']['uzunluk'], 1)}.")
    z(f"- Dördüncü ders için öne çıkan gelişim: **{k['secilen']['gelisim']}** (ön değerlendirme puanı {k['secilen']['duzey']}/3)." + (f" Aynı düzeyde: {', '.join(k['berabere'])}." if k["berabere"] else "") + "\n")
    z("Köşeli ayraçlar, test dünyaları üzerinden eşli %95 aralıktır. Tek eğitim tekrarı olduğundan eğitim şansını kapsamaz.\n")
    z("## İlerleme\n")
    tablo(["Zaman", "Dünyalar", "Yaşam", "Ödül", "Başarım", "Ölüm/1000", "Su", "Besin", "Ölümde su 0"],
          [[adlar[a], q, tr(o["yasam_ort"], 1), tr(o["odul_ort"]), tr(o["basarim_ort"]), tr(o["bin_geciste_olum"]), o["toplam"]["icme"], o["toplam"]["yeme"], yz(o["olumde_su0"])]
           for a in sira for q in OLCUM_SETLERI for o in [R["ozet"][a][q]]])
    if R["ders1_yeni"]:
        z(f"Yeni dünyalarda 1. ders sonu öğrencisi: ödül {tr(R['ders1_yeni']['odul_ort'])}, yaşam {tr(R['ders1_yeni']['yasam_ort'], 1)}.\n")
    z(f"Ders sonunda yeni dünyalar − eski dünyalar ödül farkı: {ar(R['genelleme_acigi'])} (farklı dünyalar olduğundan eşli değil).\n")
    z("Öğrenme hızı, birbirini izleyen ölçümler arasında ödül farkı (128 dünya):\n")
    tablo(["Aralık", "Ödül", "Yaşam"], [[f"{adlar[a.split('→')[0]]} → {adlar[a.split('→')[1]].lower()}", ar(v["odul"]), ar(v["uzunluk"], 1)] for a, v in R["asama_fark"].items()])
    z("## Hayatta kalma ve kaynak yönetimi (128 dünya)\n")
    a, b = R["havuz_ilk"], R["havuz_son"]
    tablo(["Ölçü", "Ders başı", "Ders sonu"], [
        ["Ölüm anında su / besin / enerji 0"] + [f"{yz(o['olumde_su0'])} / {yz(o['olumde_besin0'])} / {yz(o['olumde_enerji0'])}" for o in (a, b)],
        ["Son darbe: yalnız ihtiyaç / yalnız yaratık"] + [f"{yz(o['son_darbe_ihtiyac'])} / {yz(o['son_darbe_yaratik'])}" for o in (a, b)],
        ["Lav ölümü"] + [o["lav"] for o in (a, b)],
        ["Can kaybının kaynağı: ihtiyaç / yaratık"] + [f"{yz(o['can_kaybinda_ihtiyac'])} / {yz(o['can_kaybinda_yaratik'])}" for o in (a, b)],
        ["1.000 adımda ihtiyaç / yaratık hasarı"] + [f"{tr(o['bin_adimda_ihtiyac_hasari'])} / {tr(o['bin_adimda_yaratik_hasari'])}" for o in (a, b)],
        ["Yaratık hasarının uykuda alınan bölümü"] + [yz(o["yaratik_hasarinda_uyku"]) for o in (a, b)],
        ["Uykuda geçen adım"] + [yz(o["uyku_orani"]) for o in (a, b)],
        ["Su ≤ 3 iken: su görünür / görülmüş ama görünmüyor / hiç görülmemiş"] + [f"{yz(o['su_kritik_gorunur'])} / {yz(o['su_kritik_gorulmus'])} / {yz(o['su_kritik_hic'])}" for o in (a, b)],
        ["Su ≤ 3'e düşüşlerden içerek çıkış"] + [yz(o["acil_su_cozulme"]) for o in (a, b)],
        ["Taş / kömür / demir / elmas"] + [" / ".join(str(o["toplam"][q]) for q in ("tas", "komur", "demir", "elmas")) for o in (a, b)],
        ["Üretilen araç"] + [o["toplam"]["arac"] for o in (a, b)],
        ["Yenilen zombi / iskelet"] + [f"{o['toplam']['zombi']} / {o['toplam']['iskelet']}" for o in (a, b)]])
    z("Son darbe, can sıfırlandığı adımdaki hasarın kaynağıdır. Önceki kayıpları tek başına açıklamaz. Su, besin veya enerjinin 0 olması ölümle eş zamanlılıktır.\n")
    z("## Beceriler\n")
    tablo(["Beceri", "Ders başı", "Ders sonu", "Fark [%99 aralık]", "Durum"], [[q["beceri"], yz(q["ilk"]), yz(q["son"]), ar(q["fark"]), q["durum"]] for q in R["beceri"]])
    z("## Bellek ve amigdala: kapatma koşulları\n")
    z("Hepsi ders sonu öğrencisinin kopyasında ölçüldü. Fark, tümü açık − koşul (128 dünya).\n")
    tablo(["Koşul", "Yaşam eski/yeni", "Ödül eski/yeni", "Ödül farkı", "Yaşam farkı"],
          [[KOSUL_ADI["acik"], " / ".join(tr(R["ozet"]["son"][q]["yasam_ort"], 1) for q in OLCUM_SETLERI), " / ".join(tr(R["ozet"]["son"][q]["odul_ort"]) for q in OLCUM_SETLERI), "—", "—"]] +
          [[KOSUL_ADI[c], " / ".join(tr(v[q]["yasam_ort"], 1) for q in OLCUM_SETLERI), " / ".join(tr(v[q]["odul_ort"]) for q in OLCUM_SETLERI), ar(R["kosul_fark"][c]["odul"]), ar(R["kosul_fark"][c]["uzunluk"], 1)] for c, v in R["kosul"].items()])
    z("“Ortalamada sabit” koşulunda okuma, içeriği silinip kendi ortalamasıyla değiştirilir. Kapatmak çok, sabitlemek az zarar veriyorsa ağ okumanın bilgisine değil, sabit bir girdiye alışmıştır.\n")
    q, i, j = R["bellek"], R["ic_ilk"], R["ic_son"]
    tablo(["Yeni bellek", "Değer"], [["Bu derste yazma / silme / tazeleme", f"{D['say']['yazma']} / {D['say']['silme']} / {D['say']['tazeleme']}"],
        ["Silinen kaydın ortalama ömrü (güncelleme)", tr(q["ortalama_omur"])], ["Ortanca ömür en çok", q["ortanca_omur_en_cok"] or "ölçülmedi"],
        ["Okunan kayıtların ortalama yaşı (güncelleme)", tr(q["okunan_yas"])], ["Ders başından hâlâ duran kayıt", q["ders_oncesinden_kalan"]],
        ["“Hiçbir şey hatırlama” ağırlığı", tr(q["bos"], 4)], ["Bir okumada etkin yuva sayısı", tr(q["etkin_yuva"])],
        ["Belleği kapatınca en olası eylemin değişmesi", yz(q["eylem_degisimi"])]])
    z("Okunan kayıtların yaşı, ders başından kalan kayıtlar için alt sınırdır.\n")
    tablo(["Tehlikeyi ayırt etme (AUC, 0,5 = ayırt etmiyor)", "Ders başı", "Ders sonu"],
          [[ad, tr(i[c], 3), tr(j[c], 3)] for ad, c in (("Öğrenilmiş risk tahmini", "risk_auc"), ("Öğrenilmiş kazanç tahmini", "kazanc_auc"), ("Eski alarm", "eski_alarm_auc"), ("Eski iz 1", "eski_iz1_auc"), ("Eski iz 2", "eski_iz2_auc"))])
    z("## Ağın kullanımı\n")
    tablo(["Katman", "Ders başı: %99 varyans boyutu / doymuş", "Ders sonu"], [[ad, *(f"{v[c]['yuzde99_boyut']}/{v[c]['genislik']} · {yz(v[c]['doymus'])}" for v in (i, j))] for ad, c in (("Gövde", "govde"), ("Orta", "orta"))])
    z(f"Eğitilebilir parametre {R['parametre']}. Bu derste yapı değişmedi, kendiliğinden büyüme olmadı.\n")
    z("## Dördüncü ders kararı\n")
    tablo(["İhtiyaç", "Gelişim", "Kanıt", "Dayanak"], [[q["ihtiyac"], q["gelisim"], f"{q['duzey']}/3", q["kanit"]] for q in k["tablo"]])
    z(f"**Öneri: {k['secilen']['gelisim']}.** {KONTROLLU_DENEY[k['secilen']['gelisim']]}\n")
    for aday in k["berabere"]:
        z(f"- **{aday}** — {KONTROLLU_DENEY[aday]}")
    z("Suyun görüşten çıkması unutmayı, ölüm sırasında suyun sıfır olması da ölüm nedenini kanıtlamaz.")
    z("Eşikler ders başlamadan sabitlendi ve sezgiseldir. Karar gözlemseldir; ihtiyacı ancak dördüncü dersteki kontrollü karşılaştırma doğrular.\n")
    z("## Süre\n")
    s = D["sure"]
    tablo(["Eğitim", "Ölçüm", "Kayıt", "Hazırlık ve derleme", "Oturum"], [[f"{D['gecen_sn']:.0f} sn", f"{s['olcum_sn']:.0f} sn", f"{s['kayit_sn']:.0f} sn", f"{s['hazirlik_sn']:.0f} sn", D["oturum_sayisi"]]])
    z(f"Kod `{KOD_SURUMU}` (`{KOD_OZETI}`) · JAX {meta['surumler']['jax']} · Craftax {meta['surumler']['craftax']}")
    return "\n".join(T)


def readme_bolumu(meta):
    D = meta["ders"]
    R, top = D["rapor"], meta["toplam"]
    F, k = R["fark"], R["karar"]["secilen"]
    return "\n".join([
        "| Aşama | 006B · Üçüncü Craftax dersi tamamlandı. Toplam " + tr(top["egitim_sn"] / 3600, 1) + f" saat, {top['guncelleme']} güncelleme ve {top['gecis']} çevre geçişi. |",
        "| Araştırma öğrencisi | " + OGRENCI + " · [Model ve bellek](okul/006B/son.npz) · [Üçüncü ders kodu](okul/006B/Dibekgoz_006B_Ders3_T4.py) · [Sonuçlar](okul/006B/Ders3.md) |",
        f"| Üçüncü dersin bulgusu | Ödül aynı dünyalarda {ar(F['eski']['odul'])}, yeni dünyalarda {ar(F['yeni']['odul'])}. Yaşam süresi yeni dünyalarda {hukum(F['yeni']['uzunluk'])}. |",
        f"| Sıradaki iş | 4. ders · {k['gelisim']} (ön değerlendirme puanı {k['duzey']}/3), eşlenmiş kopyalarda kontrollü karşılaştırma. |", ""])


# ═════════════ 9 · İlk Dost: ayrı kopyada dil denemesi (varsayılan kapalı) ═════════════
KAVRAM = ("sessiz", "su", "yemek", "kaç")
SIMGE = np.array([0, 2, 3, 1])       # Kavram → öğrencinin duyduğu keyfî simge. Öğrenciye anlamı hiçbir yerde verilmez.
DIL_OLC_T = 1024


def dil_kur(M, S0, kosul):
    """Öğrencinin ağırlıkları donuktur; yalnız küçük bir duyma/konuşma katmanı öğrenir.
    kosul: 'sessiz' (dost konuşmaz, karşılık vermez), 'karisik' (kelime ve karşılık rastgele), 'dogru'."""
    jax, jnp, A = M.jax, M.jnp, M.A
    lax, N, T, G = jax.lax, A["N"], A["T"], A["GIZLI"]
    p, B, ACIK = S0["par"], S0["bellek"], jnp.ones(3, jnp.float32)
    r = np.random.default_rng(7007)
    L0 = dict(duy=jnp.zeros((3, G), jnp.float32), soz_w=jnp.asarray(r.normal(size=(G, 4)) * .01, jnp.float32),
              soz_b=jnp.array([2., 0., 0., 0.], jnp.float32), deger_w=jnp.zeros((G, 1), jnp.float32), deger_b=jnp.zeros(1, jnp.float32))
    simge, kavram = jnp.asarray(SIMGE, jnp.int32), jnp.asarray(np.argsort(SIMGE), jnp.int32)
    dogru, sessiz = kosul == "dogru", kosul == "sessiz"

    def dilli(L, o, gc, duyulan):
        """Duyulan kelime karara karışır. Söz, kelime duyulmadan önceki iç durumdan üretilir; papağanlık yapamaz."""
        ek = jax.nn.one_hot(duyulan, 4)[:, 1:] @ L["duy"]
        (l, v, _, _), ic = M.ag_tam(p, B, ACIK, o, gc, ek)
        ic0 = M.ag_tam(p, B, ACIK, o, gc)[1]["x"]
        return l, v + (ic["x"] @ L["deger_w"] + L["deger_b"])[:, 0], ic0 @ L["soz_w"] + L["soz_b"]

    def olay(d):
        """Dostun gördüğü durum: 0 yok, 1 su, 2 yemek, 3 tehlike. Dost öğrenciden daha uzağı görür."""
        s, c = jnp.arange(d.map.shape[1]), d.player_position
        yakin = (jnp.abs(s[None] - c[:, :1]) <= 8)[:, :, None] & (jnp.abs(s[None] - c[:, 1:]) <= 8)[:, None, :]
        su = ((d.map == 3) & yakin).any((1, 2)) & (d.player_drink <= 6)
        def canli(m, u):
            return (m.mask & (jnp.abs(m.position - c[:, None]).max(-1) <= u)).any(1)
        ye = canli(d.cows, 8) & (d.player_food <= 6)
        return jnp.where(canli(d.zombies, 6) | canli(d.skeletons, 6), 3, jnp.where(su, 1, jnp.where(ye, 2, 0))).astype(jnp.int32)

    def konus(k, kv, tur):
        """tur: 0 sessiz, 1 karışık, 2 doğru. Olayların yarısında susar ki öğrenci kendi başına da kalsın."""
        k1, k2 = jax.random.split(k)
        n = kv.shape[0]
        soyle = (kv > 0) & (jax.random.uniform(k1, (n,)) < .5) & (tur > 0)
        w = jnp.where(tur == 1, jax.random.randint(k2, (n,), 1, 4).astype(jnp.int32), simge[kv])
        return jnp.where(soyle, w, 0)

    def karsilik(k, d, soz, bekle, tur):
        """Dostun yardımı. Anlam yalnız dünyanın tepkisindedir. Her sözden sonra 25 adım yeni istek dinlemez."""
        n = soz.shape[0]
        dinler = (soz > 0) & (bekle == 0)
        ist = jnp.where(tur == 1, jax.random.randint(k, (n,), 1, 4).astype(jnp.int32), kavram[soz])
        ver = lambda c: dinler & (tur > 0) & (ist == c)
        z = d.zombies
        kov = ver(3)[:, None] & z.mask & (jnp.abs(z.position - d.player_position[:, None]).max(-1) <= 6)
        i = jnp.arange(n)[:, None]
        hm = d.mob_map.astype(jnp.uint8).at[i, z.position[..., 0], z.position[..., 1]].min((~kov).astype(jnp.uint8)).astype(bool)
        d = d.replace(player_drink=jnp.where(ver(1), jnp.minimum(d.player_drink + 3, 9), d.player_drink),
                      player_food=jnp.where(ver(2), jnp.minimum(d.player_food + 3, 9), d.player_food),
                      zombies=z.replace(mask=z.mask & ~kov), mob_map=hm)
        return d, jnp.where(dinler, 25, jnp.maximum(bekle - 1, 0))

    def adim_at(L, d, o, gc, bekle, k, n, konusma, tepki, duyar=1, soyler=1):
        k = jax.random.split(k, 6)
        kv = olay(d)
        duyulan = konus(k[0], kv, konusma)
        l, v, sz = dilli(L, o, gc, duyulan * duyar)
        a = jax.random.categorical(k[1], l).astype(jnp.int32)
        soz = jax.random.categorical(k[2], sz).astype(jnp.int32) * soyler
        d1, bekle2 = karsilik(k[3], d, soz, bekle, tepki)
        o2, d2, e = M.oyna(k[4], d1, o, a, n)          # Fark, dostun verdiğini de içerir: o, yardımdan öncesidir.
        lp = jnp.take_along_axis(jax.nn.log_softmax(l), a[:, None], 1)[:, 0] + jnp.take_along_axis(jax.nn.log_softmax(sz), soz[:, None], 1)[:, 0]
        return o2, d2, e, dict(obs=o, gecici=gc, duyulan=duyulan, a=a, soz=soz, lp=lp, v=v), kv, bekle2, k[5]

    tur0 = jnp.int32(0 if sessiz else 2 if dogru else 1)

    def kayip(L, x):
        l, v, sz = dilli(L, x["obs"], x["gecici"], x["duyulan"])
        la, ls = jax.nn.log_softmax(l), jax.nn.log_softmax(sz)
        yeni = jnp.take_along_axis(la, x["a"][:, None], 1)[:, 0] + jnp.take_along_axis(ls, x["soz"][:, None], 1)[:, 0]
        q = jnp.exp(yeni - x["lp"])
        av = (x["av"] - x["av"].mean()) / (x["av"].std() + 1e-8)
        pol = -jnp.minimum(q * av, jnp.clip(q, 1 - A["KIRP"], 1 + A["KIRP"]) * av).mean()
        # Dinleyerek öğrenme: iç durumdan, dostun o an söylediği simgeyi öngör. Hedef gerçekten duyulan sestir.
        duydu = (x["duyulan"] > 0).astype(jnp.float32)
        ongoru = -jnp.take_along_axis(ls, x["duyulan"][:, None], 1)[:, 0]
        dinle = (ongoru * duydu).sum() / jnp.maximum(duydu.sum(), 1.) + .1 * (ongoru * (1 - duydu)).mean()
        ent = -(jnp.exp(ls) * ls).sum(-1).mean()
        top = pol + .5 * .5 * jnp.square(v - x["getiri"]).mean() - .01 * ent + (.0 if sessiz else .2) * dinle
        return top, dict(dinle=dinle, ent=ent)

    def ilk(k):
        o, d = M.dogur(k, N)
        s = jax.tree_util.tree_map(jnp.zeros_like, L0)
        return dict(L=L0, ad=dict(m=s, v=s, t=jnp.zeros((), jnp.int32)), d=d, o=o, gc=jnp.zeros((N, 21), jnp.float32), bekle=jnp.zeros(N, jnp.int32))

    def dil_blok(Z, k):
        k1, k2 = jax.random.split(k)

        def adim(c, k):
            d, o, gc, bekle = c
            o2, d2, e, kay, _, bekle, k3 = adim_at(Z["L"], d, o, gc, bekle, k, N, tur0, tur0)
            b = e["bitti"]
            gc2 = M.gecici_yap(kay["a"], e["fark"])
            v_son = lax.cond(e["sure"].any(), lambda: dilli(Z["L"], o2, gc2, jnp.zeros(N, jnp.int32))[1], lambda: jnp.zeros(N, jnp.float32))
            o3, d3 = lax.cond(b.any(), lambda: M.sec(b, M.dogur(k3, N), (o2, d2)), lambda: (o2, d2))
            s = 1 - b.astype(jnp.float32)
            return (d3, o3, gc2 * s[:, None], jnp.where(b, 0, bekle)), dict(kay, odul=e["odul"], bitti=b, v_son=v_son * e["sure"])
        (d, o, gc, bekle), R = lax.scan(adim, (Z["d"], Z["o"], Z["gc"], Z["bekle"]), jax.random.split(k1, T))
        av = M.gae(R, dilli(Z["L"], o, gc, jnp.zeros(N, jnp.int32))[1])
        veri = dict({x: R[x] for x in ("obs", "gecici", "duyulan", "a", "soz", "lp")}, av=av, getiri=av + R["v"])
        veri = jax.tree_util.tree_map(lambda x: x.reshape((N * T,) + x.shape[2:]), veri)

        def mini(c, i):
            (_, b), g = jax.value_and_grad(kayip, has_aux=True)(c[0], jax.tree_util.tree_map(lambda x: x[i], veri))
            L, ad, _ = M.adam(c[0], c[1], g)
            return (L, ad), b
        sira = jnp.concatenate([jax.random.permutation(q, N * T).reshape(A["MINI"], -1) for q in jax.random.split(k2, A["GECIS"])], 0)
        (L, ad), b = lax.scan(mini, (Z["L"], Z["ad"]), sira)
        sonlu = jnp.stack([jnp.isfinite(x).all() for x in jax.tree_util.tree_leaves(L)]).all()
        return dict(L=L, ad=ad, d=d, o=o, gc=gc, bekle=bekle), dict(sonlu=sonlu, dinle=b["dinle"].mean(), soz=(R["soz"] > 0).astype(jnp.float32).mean())

    def dil_olc(L, konusma, tepki, duyar, soyler):
        """Eğitimde görülmemiş dünyalarda ölçüm. konusma/tepki: 0 sessiz, 1 karışık, 2 doğru."""
        n = A["OLC_N"]
        kd, ka = jax.random.split(jax.random.PRNGKey(905003))
        o, d = M.dogur(kd, n)

        def adim(c, t):
            d, o, gc, bekle, canli = c
            o2, d2, e, kay, kv, b2, _ = adim_at(L, d, o, gc, bekle, jax.random.fold_in(ka, t), n, konusma, tepki, duyar, soyler)
            z = jnp.zeros(n, jnp.int32)
            l0 = jax.nn.log_softmax(dilli(L, o, gc, z)[0])
            kl = jnp.stack([(jnp.exp(l0) * (l0 - jax.nn.log_softmax(dilli(L, o, gc, z + w)[0]))).sum(-1) for w in (1, 2, 3)], -1)
            sz = jax.nn.log_softmax(dilli(L, o, gc, z)[2])
            y = dict(canli=canli, kv=kv, soz=kay["soz"], p_soz=jnp.exp(sz), kl=kl, odul=e["odul"], su=d.player_drink, besin=d.player_food, hasar=e["hasar"])
            o2, d2, gc2, b2 = M.sec(canli, (o2, d2, M.gecici_yap(kay["a"], e["fark"]), b2), (o, d, gc, bekle))
            return (d2, o2, gc2, b2, canli & ~e["bitti"]), y
        t = min(DIL_OLC_T, A["OLC_T"])
        return lax.scan(adim, (d, o, jnp.zeros((n, 21), jnp.float32), jnp.zeros(n, jnp.int32), jnp.ones(n, bool)), jnp.arange(t))[1]
    olc_j = jax.jit(dil_olc)
    return SimpleNamespace(ilk=jax.jit(ilk), blok=jax.jit(dil_blok), L0=L0, dilli=dilli, olay=olay, karsilik=karsilik, konus=konus,
                           olc=lambda L, **q: {k: np.asarray(v) for k, v in jax.device_get(
                               olc_j(L, *(jnp.int32(int(q[x])) for x in ("konusma", "tepki", "duyar", "soyler")))).items()})


def dil_ozeti(O):
    """Beş gelişimi ayrı ölçer. O: aynı dünyalarda dört ölçüm."""
    d, s = O["duyar"], O["yalniz"]
    c = d["canli"]
    yasam = lambda y: y["canli"].sum(0)
    odul = lambda y: (y["odul"] * y["canli"]).sum(0)
    sm = {k: int(SIMGE[i]) for i, k in enumerate(KAVRAM)}
    ps, cs = s["p_soz"], s["canli"]
    olas = lambda m, k: round(float(ps[..., sm[k]][m & cs].mean()), 4) if (m & cs).any() else None
    m = c & (d["kv"] > 0)
    # Simge ile olay eşleşmesi: kelime duyulmamış iç durumdan üç simge arasında en olası olan doğru mu?
    tah = d["p_soz"][..., 1:].argmax(-1) + 1
    dogr = [float((tah == SIMGE[i])[m & (d["kv"] == i)].mean()) if (m & (d["kv"] == i)).any() else None for i in (1, 2, 3)]
    var = [x for x in dogr if x is not None]
    ihtiyac = {"su": (olas(s["su"] <= 3, "su"), olas(s["su"] >= 7, "su")), "yemek": (olas(s["besin"] <= 3, "yemek"), olas(s["besin"] >= 7, "yemek")),
               "kaç": (olas(s["kv"] == 3, "kaç"), olas(s["kv"] != 3, "kaç"))}
    return {"1_algilama_kl": {k: round(float(d["kl"][..., sm[k] - 1][c].mean()), 5) for k in KAVRAM[1:]},
            "2_iliskilendirme_dogruluk": dict(dict(zip(KAVRAM[1:], dogr)), dengeli=round(float(np.mean(var)), 4) if var else None, sans=round(1 / 3, 4)),
            "3_duyarak_davranis": dict(yasam=aralik_hesapla(yasam(d) - yasam(O["sagir"])), odul=aralik_hesapla(odul(d) - odul(O["sagir"]))),
            "4_ihtiyacta_uretim": {k: dict(ihtiyacta=a, ihtiyac_yokken=b) for k, (a, b) in ihtiyac.items()},
            "4_soz_sikligi": round(float((s["soz"] > 0)[cs].mean()), 4),
            "5_yeni_dunyada_konusmanin_yarari": dict(yasam=aralik_hesapla(yasam(O["konusur"]) - yasam(O["yalniz_suskun"])), odul=aralik_hesapla(odul(O["konusur"]) - odul(O["yalniz_suskun"])))}


def dil_yukle(p, kimlik, kosul, sablon, cevir=np.asarray):
    with np.load(p, allow_pickle=False) as f:
        m = json.loads(str(f["meta"]))
        veriler = {k:f[k] for k in f.files if k != "meta"}
    if (m["agirlik"] != kimlik or m["kosul"] != kosul or m["simge"] != dict(zip(KAVRAM, SIMGE.tolist()))
            or m["ogrenci"] != OGRENCI or m["sema"] != "006B-dil-1"):
        raise BozukKayit("Dil kaydının kaynağı, simgeleri veya koşulu uyuşmuyor.")
    bek = duzle(sablon)
    if set(veriler) != set(bek):
        raise BozukKayit("Dil katmanının alanları uyuşmuyor.")
    for k,v in veriler.items():
        if (v.shape != bek[k].shape or v.dtype != bek[k].dtype or not np.isfinite(v).all()
                or ozet256(v) != m["ozet"][k]):
            raise BozukKayit("Dil katmanı doğrulanamadı.")
    return topla(sablon, veriler, cevir)


def dil_sakla(drive, kimlik, kosul, Z, n, deney):
    kat = {"L":Z["L"], "ad":Z["ad"]}
    diz = {k:np.asarray(v) for k,v in duzle(kat).items()}
    m = dict(ogrenci=OGRENCI, sema="006B-dil-1", kod=KOD_SURUMU, agirlik=kimlik,
             kosul=kosul, guncelleme=n, simge=dict(zip(KAVRAM, SIMGE.tolist())),
             ozet={k:ozet256(v) for k,v in diz.items()})
    p = drive.kok / f"dil_0003_{deney}_{kosul}.npz"
    tmp = p.with_suffix(".gecici")
    with tmp.open("xb") as f:
        np.savez_compressed(f, meta=json.dumps(m, sort_keys=True), **diz)
        f.flush()
        os.fsync(f.fileno())
    dil_yukle(tmp, kimlik, kosul, kat)
    if p.exists():
        raise Cakisma("Dil kaydı zaten var.")
    os.replace(tmp,p)
    return p.name, dil_yukle(p, kimlik, kosul, kat)


def dil_pilotu(drive, ham, A, dakika):
    """3. ders sonu öğrencisinin üç kopyası. Drive'daki öğrenci kaydına hiç yazmaz; yalnız ayrı bir JSON bırakır."""
    duz, meta, tohum = ac(ham)
    M = motor_kur(A, tohum_oku(tohum)[0])
    jax, S = M.jax, durumu_yukle(M, duz)
    R = {}
    deney = uuid.uuid4().hex[:12]
    for kosul in ("sessiz", "karisik", "dogru"):
        X = dil_kur(M, S, kosul)
        k = jax.random.PRNGKey(77003)               # Üç koşul aynı dünyalar ve aynı rastgele akışla başlar.
        Z, gecen, n, o = X.ilk(k), 0., 0, None
        while gecen < dakika * 60:
            b = time.monotonic()
            Z, o = X.blok(Z, jax.random.fold_in(k, n)); jax.block_until_ready(Z)
            if n or dakika * 60 < 60:               # İlk derleme süreye sayılmaz.
                gecen += time.monotonic() - b
            n += 1
            if not bool(o["sonlu"]):
                raise DersHatasi("Dil denemesinde sonlu olmayan sayı oluştu. Ana öğrenci etkilenmedi.")
        ad, tekrar = dil_sakla(drive, meta["son_agirlik"], kosul, Z, n, deney)
        Z["L"] = jax.tree_util.tree_map(M.jnp.asarray, tekrar["L"])
        O = dict(duyar=X.olc(Z["L"], konusma=2, tepki=0, duyar=True, soyler=False), sagir=X.olc(Z["L"], konusma=2, tepki=0, duyar=False, soyler=False),
                 yalniz=X.olc(Z["L"], konusma=0, tepki=0, duyar=True, soyler=True), konusur=X.olc(Z["L"], konusma=0, tepki=2, duyar=True, soyler=True))
        O["yalniz_suskun"] = X.olc(Z["L"], konusma=0, tepki=2, duyar=True, soyler=False)
        R[kosul] = dict(dil_ozeti(O), dosya=ad, guncelleme=n, egitim_sn=round(gecen, 1), dinleme_kaybi=float(o["dinle"]))
        yaz(f"İlk Dost · {kosul}: " + json.dumps(R[kosul], ensure_ascii=False))
    if agirlik_id(S["par"]) != meta["son_agirlik"]:
        raise BozukKayit("Dil denemesi öğrenci kopyasını değiştirdi.")
    drive.metin("dil_pilotu_0003.json", json.dumps(dict(kod=KOD_SURUMU, ozet=KOD_OZETI, agirlik=meta["son_agirlik"], simge=dict(zip(KAVRAM, SIMGE.tolist())), sonuc=R), ensure_ascii=False, indent=1))
    yaz("Dil denemesi bitti. Sonuç Drive'daki dil_pilotu_0003.json dosyasında. Öğrenci kaydı değişmedi.")
    return R


# ═════════════ 10 · Giriş ═════════════
def hucre_kodu():
    """Çalışan hücrenin kendisi. Yayımlanan kod, çalıştırılan kodla aynı olsun diye."""
    try:
        k = get_ipython().user_ns["In"][-1]
        return k if "def ders_raporu(" in k and KOD_OZETI in k else None
    except Exception:
        return None


def bitir(drive, ham):
    """Biten dersin belgelerini Drive'a, izinli bölümünü GitHub'a koyar. Eğitim yapmaz, tekrar çalıştırılabilir."""
    m = ac(ham)[1]
    drive.arsivi_tamamla(ham)
    drive.metin("Ders3.md", m["ders"]["rapor_md"])
    drive.metin("README_Ders3_bolumu.md", readme_bolumu(m))
    kp = drive.kok / f"Dibekgoz_006B_Ders3_{m['kod_ozeti']}.py"
    if not kp.is_file() and hucre_kodu() and m["kod_ozeti"] == KOD_OZETI:
        drive.metin(kp.name, hucre_kodu())
    try:
        yaz(yayinla(github_bagla(), drive, ham, kp.read_text("utf-8") if kp.is_file() else None, m["ders"]["rapor_md"]))
    except (DersHatasi, OSError) as h:
        yaz(f"GitHub aktarımı tamamlanmadı: {h} Drive kaydı tamam. Aynı hücreyi yeniden çalıştırınca yalnız aktarım denenir; eğitim tekrarlanmaz.")


def basla():
    yaz(f"Dibekgoz {KOD_SURUMU} · {'PROVA' if DRY_RUN else '3. DERS'}")
    import jax
    if jax.default_backend() != "gpu":
        raise DersHatasi("JAX GPU görmüyor. Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU seç ve aynı hücreyi yeniden çalıştır.")
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    kok = Path("/content/drive/MyDrive/Dibekgoz/006B")
    if not kok.is_dir():
        raise DersHatasi("MyDrive/Dibekgoz/006B klasörü yok. İlk iki dersin yapıldığı Google hesabını bağla. Yeni öğrenci oluşturulmadı.")
    depo = DriveDepo(kok)
    ham, _ = depo.son_kayit()
    hal = ders_durumu(ham, AYAR)
    yaz({"yeni": "2. ders sonu kaydı doğrulandı.", "yarim": "Yarım 3. ders bulundu.", "bitti": "3. ders zaten bitmiş. Yeni ders başlatılmayacak."}[hal])
    if SADECE_GITHUB and hal != "bitti":
        raise DersHatasi("GitHub'a yalnız bitmiş 3. ders aktarılır.")
    if DIL_PILOTU and hal != "bitti":
        raise DersHatasi("Dil denemesi, ana dersin sonucu kesinleştikten sonra çalışır. Önce DIL_PILOTU = False ile 3. dersi bitir.")
    if hal == "bitti" and not DRY_RUN:
        bitir(depo, ham)
        if DIL_PILOTU:
            kurulum()
            dil_pilotu(depo, ham, AYAR, DIL_DAKIKA)
        gdrive.flush_and_unmount()
        return
    kurulum()
    yaz("Python " + sys.version.split()[0] + " · " + " · ".join(f"{k} {surum(k)}" for k in ("jax", "jaxlib", "craftax", "flax", "numpy")) + f" · {jax.devices()[0].device_kind}")
    if DRY_RUN:
        # Dersin bütün yolunu kısa sürede dener: eğitim, ara ölçüm, son koşullar, rapor. Hiçbir yere yazmaz.
        ders(depo, saniye=60, A=AYAR, yerel=Path("/content/Dibekgoz_006B_Ders3_PROVA.npz"), gpu_sart=True, yazilir=False, olcum_sn=(30,), log_sn=15, ilk_kayit=10)
        yaz("Prova bitti. Drive'daki öğrenciye ve GitHub'a yazılmadı. Buradaki sayılar ders sonucu değildir.")
        return
    yaz(f"GERÇEK EĞİTİM · 3. ders · {TRAIN_SECONDS // 60} dk hedef · önce başlangıç kontrolleri ve ölçümler yapılır." if hal=="yeni" else "GERÇEK EĞİTİM · 3. ders kaldığı yerden sürüyor.")
    sinama = kok / f"yazma_{uuid.uuid4().hex}.tmp"
    sinama.write_bytes(b"006B"); tamam = sinama.read_bytes() == b"006B"; sinama.unlink()
    if not tamam:
        raise DersHatasi("Drive yazma denetimi başarısız.")
    yaz("GitHub anahtarı bulundu; aktarım ders sonunda yapılacak." if github_bagla() else "GitHub anahtarı yok. Ders Drive'a kaydedilecek; anahtarı sonra ekleyip aynı hücreyi çalıştırabilirsin.")
    _, meta, _, ham = ders(depo, saniye=TRAIN_SECONDS, A=AYAR, yerel=Path("/content/Dibekgoz_006B_Ders3.npz"), gpu_sart=True, yazilir=True,
                           zorla=ZORLA_DEVAM, olcum_sn=tuple(60 * x for x in OLCUM_DAKIKALARI))
    if meta["ders"]["durum"] == "bitti":
        bitir(depo, ham)
    gdrive.flush_and_unmount()


if __name__ == "__main__":
    try:
        basla()
    except DersHatasi as _h:
        raise SystemExit(f"DURDU · {_h}") from None