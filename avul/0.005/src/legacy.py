"""AVUL 0.004 REV2. İki havuzda on alanı ağırlıklardan yeniden çalıştır.

load(tam1).student(i) yalnız görünür girdiyi alan bir tahmin işlevi döndürür.
verify(tam1, kararlar, raw=True) 28 baytlık paketlerden başlar. Varsayılan
yol aynı paketlerin önceden çıkarılmış özelliklerinden başlar. Hiçbir yol
sonuc/ dizinini okumaz. tam1, av004/ ile rev2/ dizinlerinin üst dizinidir.
"""
import hashlib
import os
import importlib.util
import json
from pathlib import Path
from types import MappingProxyType

import numpy as np


_PUBLIC = Path(os.environ.get("AVUL_BASE", Path(__file__).resolve().parents[1] / "out/base")).resolve()
_RECORD = Path(__file__).resolve().parents[2] / "0.004/kayit/kararlar.json"
_RECORD_SHA = "66b8aa24479fba68c312ebe1dc21babd7d92d9e3e05e34e282f7b1a1a53ab1e2"
_BARS = np.array([90, 90, 90, 90, 80, 80, 85, 80, 85, 80])


def _read(path):
    with np.load(path, allow_pickle=False) as archive:
        arrays = dict(archive)
    for a in arrays.values():
        a.setflags(write=False)
    return MappingProxyType(arrays)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _check(results, kararlar):
    # Anahtar ve karar iç içe, öğrenci × alan × soru × 2, C düzeninde.
    raw = Path(kararlar or _RECORD).read_bytes()
    if _sha(raw) != _RECORD_SHA:
        raise ValueError("Açık REV2 karar dosyası farklı.")
    record = json.loads(raw)
    summary = {}
    for name in "AB":
        z = results[name]
        if z.shape != (12, 10, 256, 2) or z.dtype != np.int8:
            raise ValueError("REV2 kayıt biçimi farklı.")
        digest = _sha(z.tobytes())
        if digest != record[name]["ana"]:
            raise ValueError(f"{name} havuzu, anahtar veya karar farklı. SHA256 {digest}")
        correct = (z[..., 0] == z[..., 1]).sum(axis=(0, 2))
        passed = 100 * correct >= 3072 * _BARS
        summary[name] = dict(sha256=digest, birebir=True, adet=correct.tolist(),
                             puan=(100 * correct / 3072).tolist(), alan=passed.tolist(),
                             ortalama=100 * int(correct.sum()) / 30720,
                             gecis=bool(passed.all() and 100 * correct.sum() >= 85 * 30720))
    return summary


class Frozen:
    def __init__(self, tam1):
        self.rev = Path(tam1).resolve() / "rev2"
        lock = self.rev / "KILIT.sha256"
        self._lock = {}
        if lock.exists():
            for line in lock.read_text().splitlines():
                digest, name = line.split("  ", 1)
                self._lock[name] = digest
        self._gate = self._module("src/gate42.py").predict
        self._common = _read(self._path("kilit/ortak.npz"))
        self._weights = tuple(_read(self._path(f"kilit/gate{i:02d}.npz")) for i in range(12))

    def _path(self, name):
        path = self.rev / name
        if self._lock and self._lock.get(name) != _sha(path.read_bytes()):
            raise ValueError(f"REV2 kilidi uyuşmadı. {name}")
        return path

    def _module(self, name):
        # Bağımsız kaynakları kendi yollarından al, sys.path ve cwd değişmez.
        path = self._path(name)
        spec = importlib.util.spec_from_file_location("_av004_" + path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def student(self, i):
        """Bir başlangıcı sabitle. Tahmin işlevine yalnız x verilir."""
        if not isinstance(i, (int, np.integer)) or not 0 <= i < 12:
            raise ValueError("Öğrenci sıra numarası 0–11 olmalı.")
        gate, weights = self._gate, self._weights[i]

        def predict(x):
            x = np.asarray(x, dtype=np.float32)
            if x.ndim == 2 and x.shape[1] == 2 and np.isfinite(x).all():
                return x.copy()  # ad42.eval10 içindeki tek gözlem eşlemesi
            if x.ndim != 3 or x.shape[1:] != (17, 2):
                raise ValueError("Görünür girdi (N,2) veya (N,17,2) olmalı.")
            return gate(weights, x)
        return predict

    def predict(self, x, i=0):
        return self.student(i)(x)

    def _features(self, k):
        # oz42.bir / yap ile aynı altı özellik çıkarıcı, ara dosya yazılmaz.
        data = _read(self.rev / f"veri/b{k}.npz")
        old = "../av004/src/"
        v = self._module(old + "gorsel.py").map32(data["v"])
        a = self._module(old + "ses4.py").unpack(data["a"])
        return (np.hstack([self._module(f).features(v) for f in
                           (old + "gozoz.py", old + "doku4.py", "src/vision42.py")]),
                np.hstack([self._module(f).features(a) for f in
                           (old + "sesoz.py", old + "tini4.py", "src/audio42.py")]))

    def _bank(self, k, raw):
        if raw:
            features = self._features(k)
        else:
            f = _read(self.rev / f"ara/f{k}.npz")
            features = f["x"], f["y"]
        # ortak42.don ve code, tur 31'de seçilen j=3 (CCA, 1, .015, raw).
        p = self._common
        encoded = []
        for m, x in enumerate(features):
            z = (x - p[f"mu{m}"]) @ p[f"w{m}"]
            z = np.c_[z, np.ones(len(z))]
            encoded.append((z / np.linalg.norm(z, axis=1, keepdims=True)).astype("f"))
        return np.stack(encoded).reshape(2, 12, 64, 2)

    def _run(self, raw, student):
        env = self._module("../av004/src/ortam.py")
        factory = self.student if student is None else student
        learners = [factory(i) for i in range(12)]
        out = {}
        for pool, k in (("A", 3), ("B", 5)):
            v, b = self._bank(k, raw), self._bank(k + 1, raw)
            rows = []
            for i, predict in enumerate(learners):
                seed = 490100 + k * 3000 + i * 100  # son42.run_one
                scores = []
                for m in (0, 1):
                    x, c, key = env.match(b, m, seed + m)
                    scores.append(env.score(predict(x), c, key))
                for area in range(3, 11):
                    x, c, key, _ = env.test(v, area, seed + area)
                    scores.append(env.score(predict(x), c, key))
                rows.append(np.stack(scores))
            out[pool] = np.stack(rows)
        return out

    def evaluate(self, kararlar=None, *, raw=False, student=None):
        """student(i) birleşik modelin yalnız görünür x alan işlevini verebilir."""
        out = self._run(raw, student)
        _check(out, kararlar)
        return out


def load(tam1=None):
    return Frozen(tam1 or _PUBLIC / "tam1")


def verify(tam1=None, kararlar=None, *, raw=False, student=None):
    results = load(tam1)._run(raw, student)
    return _check(results, kararlar)


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
