"""REV10 havuz 3, öğrenci 00, akış 0. Çıktı varsayılan olarak ornek.json.

Proje kökünden çalıştırın. İşlem için ilk üç görsel aşama ve REV8'in
üretilmiş 00 numaralı bileşenleri gerekir. Çıktıda ağırlık yoktur.
"""
import argparse
import json
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Denetimleri devrede tutun.")
ROOT = Path.cwd()
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "b10/kod"))
import kok10 as src
import ortak10b as memory
import olc9 as task

np = src.np
STUDENT, POOL, BATCH, ROW = 0, 3, 256, 0
SEED = 63000000 + POOL * 100000 + STUDENT * 1000 + 600


def pca(h):
    """Eğitimden sonra 512 aktivasyonu tek bir koordinat sistemine taşı."""
    x = h.astype("float64")
    center = x.mean(0)
    gram = (x - center).T @ (x - center)
    lam, basis = np.linalg.eigh(gram)
    v = basis[:, -3:][:, ::-1]
    # Her eksenin mutlak değerce en büyük katsayısı pozitif olsun.
    v *= np.where(v[np.abs(v).argmax(0), np.arange(3)] < 0, -1., 1.)
    assert np.allclose(v.T @ v, np.eye(3))
    def project(value):
        return ((value - center) @ v).round(7).tolist()
    return project, (lam[::-1][:3] / lam.sum()).round(10).tolist()


def inputs(h):
    """Özgün bölüm üretecinin aynı sıralamada kullandığı paket numaralarını al."""
    r = np.random.default_rng(SEED)
    ctx = r.random((BATCH, 16)).argsort(1)[:, :4]
    ids = r.random((BATCH, 32)).argsort(1)
    teach = ctx * 32 + ids[:, :4]
    test = ctx * 32 + ids[:, 4:8]
    for j in range(4):
        groups = []
        for dual in (0, 1):
            for shared in (0, 1):
                n = BATCH // 4
                k, v, q, kc, vc, qc, ref, t = task.deneyim8.episode(
                    r, h, 32, n, 4, dual, shared, False)
                rr = np.arange(n)[:, None]
                perm = r.random(ref.shape[:2]).argsort(1)
                groups.append((k, v, q, ref[rr, perm], perm.argsort(1)[rr, t], kc, vc, qc))
        order = r.permutation(BATCH)
        # Gözlemcinin kaydettiği satırın özgün grup ve grup içi yeri.
        block, item = divmod(order[ROW], BATCH // 4)
        kc, vc, qc = [a[item] for a in groups[block][5:]]
        k, v, q, ref, t = [np.concatenate(g)[order] for g in list(zip(*groups))[:5]]
        yield j, teach[:, j], test[:, j], k, v, q, ref, t, kc, vc, qc


def run():
    raw = src.bank(POOL).reshape(-1, 28)
    h = src.field(STUDENT, POOL)
    assert h.shape == (512, 32) and raw.shape == (512, 28)
    assert (raw[:, 12:] == 136).all()
    selector = src.t.kos8.restore(STUDENT, ROOT / "b8/kayit")[2]
    project, ratios = pca(h)
    reverse = {v.tobytes(): i for i, v in enumerate(h)}
    assert len(reverse) == 512
    points = [dict(id=i, color=i // 128, shape=(i // 32) % 4, style=i % 32,
                   hex=bytes(raw[i]).hex().upper(), xyz=project(v)) for i, v in enumerate(h)]
    state = memory.init(BATCH)
    steps = []
    # Her yazımdan sonra yalnız ilk bölümdeki soruyu okuruz. İkinci ve
    # üçüncü okumalar görselleştirme içindir. Öğrenme geri bildirimi verilmez.
    for j, teach, test, k, v, q, refs, t, kc, vc, qc in inputs(h):
        mask = selector.select(k, v)
        state = task.write9(memory, state, k, v, h[teach], mask)
        if j == 0:
            question = q.copy()
            comparison = refs.copy()
            context = h[test].copy()
            first = t.copy()
            query = dict(context=int(test[ROW]), keys=qc[0].tolist(),
                         key_xyz=project(q[ROW, 0]),
                         refs=[reverse[z.tobytes()] for z in refs[ROW]], target=int(t[ROW, 0]))
        y = memory.read(state, question, context)
        scores = task.unit(y) @ task.unit(comparison).transpose(0, 2, 1)
        choice = task.nearest(y, comparison)
        keep = np.flatnonzero(mask[ROW])
        selected = [dict(row=int(i), keys=kc[i].tolist(), key_xyz=project(k[ROW, i]),
                         value=int(vc[i])) for i in keep]
        steps.append(dict(step=j+1, context=int(teach[ROW]), selected=selected,
                          prediction_xyz=project(y[ROW, 0]), cosines=scores[ROW, 0].astype("d").round(7).tolist(),
                          choice=int(choice[ROW, 0]), correct=bool(choice[ROW, 0] == first[ROW, 0]),
                          first_block_accuracy=float((choice == first).mean())))
    # Bağımsız asıl sınav çağrısından ilk bölümün baş ve son oranlarını doğrula.
    original = task.four(STUDENT, h, selector, SEED, BATCH, memory)
    assert original["now0"] == steps[0]["first_block_accuracy"]
    assert original["last0"] == steps[3]["first_block_accuracy"]
    assert original["bytes"] == state[ROW].nbytes
    return dict(student=STUDENT, pool=POOL, stream=ROW, seed=SEED, memory_bytes=state[ROW].nbytes,
                variance=ratios, colors=["kırmızı", "mavi", "yeşil", "sarı"],
                rgb=src.t.o.d.duyu.PAL.astype(int).tolist(),
                shapes=["daire", "kare", "üçgen", "artı"], points=points, steps=steps, query=query)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("ornek.json"))
    args = parser.parse_args()
    data = run()
    with args.output.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        f.write("\n")
    print("Üç bileşenin açıkladığı toplam varyans", round(sum(data["variance"]), 5))
    print("Her bölümde seçilen gözlem sayısı", [len(v["selected"]) for v in data["steps"]])
    print("İlk sorunun dört yanıttaki doğruluk durumu", [v["correct"] for v in data["steps"]])
