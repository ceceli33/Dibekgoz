"""0.004 REV2'nin kabul edilen ağlarını açık üretici ve tohumlarla yeniden eğit.

Komut: python -B src/base_public.py YENI_DIZIN --workers 3
Bu bileşen 0.004'ün tüm eski karşılaştırma kollarını ve arama turlarını
çalıştırmaz. Sabitlenmiş ortak dönüşüm ile 12 kapılı ağı sıfırdan öğrenir.
Gerekli işlemler için ../0.004/src ve ../0.004/taban kaynaklarını kullanır.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True
import numpy as np

SOURCE = Path(__file__).resolve().parents[2] / "0.004"
sys.path.extend([str(SOURCE / sub) for sub in ("src", "taban")])
import banka
import dunya42
import ogren42
import ortak42


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_source():
    manifest = SOURCE / "MANIFEST.sha256"
    if sha(manifest) != "e723c8cb3639996d7f33f89ad7d7584d08336f38b678a90ba0e08677e43dc19f":
        raise ValueError("0.004 REV2 kaynak listesi farklı.")
    for line in manifest.read_text().splitlines():
        code, name = line.split("  ", 1)
        if name.startswith(("src/", "taban/", "kayit/")):
            f = SOURCE / name
            if not f.resolve().is_relative_to(SOURCE) or code != sha(f):
                raise ValueError("0.004 REV2 dosyası farklı: " + name)
    chosen = json.loads((SOURCE / "kayit/turlar.json").read_text())["31"]["bulgu"]["ayar"]
    if chosen != [3, "gate", 0, 4200]:
        raise ValueError("0.004 REV2 seçim kaydı uyuşmuyor.")


def prepare_bank(pool, k):
    # 0.004/src/uret42.py. Her miktar için tüm örnekler, orijinal sıra.
    size = 384 if k == 0 else 64
    args = ((k + 31, n, i, i % 2 if k == 0 else (k - 1) % 2)
            for n in range(1, 13) for i in range(size))
    v, a = map(np.stack, zip(*pool.map(banka.tek, args, chunksize=16)))
    assert v.shape == (12 * size, 85, 28) and a.shape == (12 * size, 33, 28)
    assert v.dtype == a.dtype == np.uint8
    assert np.all(v[:, :, 12:] == 136) and np.all(a[:, :, :12] == 136)
    np.savez(f"veri/b{k}.npz", v=v, a=a)
    # Altı açık özellik ailesi, asıl uygulamanın sırasıyla.
    from oz42 import bir
    features = list(pool.map(bir, [(k, m, i) for m in range(2) for i in range(3)]))
    assert all(np.isfinite(t).all() for t in features)
    np.savez(f"ara/f{k}.npz", x=np.hstack(features[:3]), y=np.hstack(features[3:]))
    print(f"0.004 REV2 • banka {k} • {size * 12} çift", flush=True)


def train_gate(i):
    # src/egit42.py'nin yalnız ana ağı. Hiçbir hazır ağırlık okunmaz.
    z = np.load("ara/train.npy", allow_pickle=False)
    x, y = dunya42.train(z, 128880 + i, 0)
    gate = ogren42.fit(x, y, "gate", 188290 + i, 4200)
    path = Path(f"kilit/gate{i:02d}.npz")
    np.savez(path, **gate)
    return sha(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="Henüz mevcut olmayan çalışma klasörü")
    p.add_argument("--workers", type=int, default=3)
    args = p.parse_args()
    if not __debug__ or args.workers < 1:
        raise ValueError("Python -O kullanmayın. Süreç sayısı pozitif olmalı.")
    check_source()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    os.environ["AVUL_BASE"] = str(root)
    rev = root / "tam1/rev2"
    for s, d in (("src", rev / "src"), ("taban", root / "tam1/av004/src")):
        shutil.copytree(SOURCE / s, d, ignore=shutil.ignore_patterns("__pycache__"))
    for d in ("kilit", "veri", "ara"):
        (rev / d).mkdir()
    os.chdir(rev)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        prepare_bank(pool, 0)
        params = ortak42.fit(3)
        np.savez("kilit/ortak.npz", **params)
        z0 = ortak42.code(3, params, 0)
        np.save("ara/train.npy", z0, allow_pickle=False)
        np.save(root / "train.npy", z0, allow_pickle=False)
        print("0.004 REV2 • ortak dönüşüm öğrenildi.", flush=True)
        gates = []
        for i, h in enumerate(pool.map(train_gate, range(12))):
            gates.append(h)
            print(f"0.004 REV2 • kapılı ağ {i+1}/12", flush=True)
        assert len(set(gates)) == 12
        # Eski sınav üretiminden önce mevcut model ve kaynakları sabitle.
        items = sorted(Path("kilit").glob("*.npz")) + sorted(Path("src").glob("*.py"))
        items += sorted(Path("../av004/src").glob("*.py"))
        lines = [sha(f) + "  " + f.as_posix() for f in items]
        Path("KILIT.sha256").write_text("\n".join(lines) + "\n")
        for k in range(1, 7):
            prepare_bank(pool, k)
    import legacy
    import senses
    np.testing.assert_array_equal(senses.bank(0), z0)
    old = legacy.load(root / "tam1").evaluate(raw=False)
    np.savez(root / "old.npz", **old)
    count = sum((x[..., 0] == x[..., 1]).sum() for x in old.values())
    print(f"0.004 REV2 • iki havuzun tüm kararları birebir • doğru {count} / 61440", flush=True)


if __name__ == "__main__":
    main()
