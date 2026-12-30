"""AVUL 0.005 duyuları. AVUL_BASE, base_public.py çıktısını gösterir."""
import builtins
from functools import lru_cache
import hashlib
import importlib.util
import operator
import os
from pathlib import Path

import numpy as np


_BASE = Path(os.environ.get("AVUL_BASE", Path(__file__).resolve().parents[1] / "out/base")).resolve()
_PUBLIC = Path(__file__).resolve().parents[2] / "0.004"
_REV = _BASE / "tam1/rev2"


@lru_cache(maxsize=1)
def _weights():
    name = "kilit/ortak.npz"
    path = _REV / name
    lock = _REV / "KILIT.sha256"
    if lock.exists():
        hashes = {p: h for h, p in (s.split("  ", 1) for s in lock.read_text().splitlines())}
        if hashes.get(name) != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("Ortak dönüştürücü REV2 kilidiyle uyuşmuyor.")
    with np.load(path, allow_pickle=False) as p:
        return tuple((p[f"mu{m}"], p[f"w{m}"]) for m in range(2))


def _encode(x, y, size):
    # ortak42.don, j=3. Tek CCA ekseni, sabit 1 ve birim uzunluk.
    channels = []
    for a, (mu, w) in zip((x, y), _weights()):
        if a.shape != (12 * size, len(mu)) or not np.isfinite(a).all():
            raise ValueError("Duyusal özellik boyutu veya değeri geçersiz.")
        z = np.c_[(a - mu) @ w, np.ones(len(a))]
        channels.append((z / np.linalg.norm(z, axis=1, keepdims=True)).astype("f"))
    out = np.stack(channels).reshape(2, 12, size, 2)
    if not np.isfinite(out).all():
        raise ValueError("Duyusal yön sonlu değil.")
    out.setflags(write=False)
    return out


@lru_cache(maxsize=3)
def bank(k):
    """0 eğitim, 1 serbest ve 2 sabit geliştirme. Eski sınav havuzları açılmaz."""
    k = operator.index(k)
    if k not in (0, 1, 2):
        raise ValueError("Yalnız 0, 1, 2 bankaları hazırdır.")
    with np.load(_REV / f"ara/f{k}.npz", allow_pickle=False) as f:
        return _encode(f["x"], f["y"], 384 if k == 0 else 64)


@lru_cache(maxsize=None)
def _public(name):
    folder = "src" if name in ("vision42", "audio42") else "taban"
    path = _PUBLIC / folder / f"{name}.py"
    spec = importlib.util.spec_from_file_location("_duyu005_" + name, path)
    module = importlib.util.module_from_spec(spec)
    if name == "banka":
        # banka.py'nin mutlak yerel içe aktarımları için yalnız ona özel arama.
        # sys.path, sys.modules içindeki adaşlar ve çalışma dizini değişmez.
        def local_import(key, *args, **kwargs):
            if key in ("resim", "gorsel", "dalga", "ses4", "gozoz", "sesoz"):
                return _public(key)
            return builtins.__import__(key, *args, **kwargs)
        module.__builtins__ = dict(vars(builtins), __import__=local_import)
    spec.loader.exec_module(module)
    return module


def _features(v, a):
    x = _public("gorsel").map32(v)
    y = _public("ses4").unpack(a)
    return (np.hstack([_public(n).features(x) for n in ("gozoz", "doku4", "vision42")]),
            np.hstack([_public(n).features(y) for n in ("sesoz", "tini4", "audio42")]))


def make(k, root):
    """Kilit sonrası yeni paketleri ve yönleri kaydet, yönleri döndür."""
    k = operator.index(k)
    if k < 3:
        raise ValueError("Yeni banka numarası en az 3 olmalı.")
    mode = (k - 3) % 2
    tek = _public("banka").tek
    pairs = (tek((k + 10912, n, i, mode)) for n in range(1, 13) for i in range(64))
    v, a = map(np.stack, zip(*pairs))
    if (v.shape != (768, 85, 28) or a.shape != (768, 33, 28)
            or v.dtype != np.uint8 or a.dtype != np.uint8
            or np.any(v[:, :, 12:] != 136) or np.any(a[:, :, :12] != 136)):
        raise ValueError("28 baytlık duyu paketi veya nötr bölümü geçersiz.")
    z = _encode(*_features(v, a), 64)
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    np.savez(root / f"b{k}.npz", v=v, a=a)
    np.save(root / f"z{k}.npy", z, allow_pickle=False)
    return z
