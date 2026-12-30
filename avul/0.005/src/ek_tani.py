"""AVUL 0.005 REV10, sonuçlar alındıktan sonra yapılan ek tanılar.

Ana koşu tamamlandıktan sonra 0.005 dizininden çalıştırın.

    python -B src/ek_tani.py CIKTI_DIZINI

İlk tasarımdaki küçük dikkat ağı aynı eğitim yöntemi ile sıfırdan kurulur.
Bu ağın 12 başlangıcı 11–20. alanlarda sınanır. Eğitim bütçeleri farklıdır.
REV10'un 84 öğrencisi için 17, 18 ve 20. alanlarda seçilen pano son panoyla
değiştirilir. Ayrıca ana, sıfır ipucu ve örneksiz kollar yeniden hesaplanır.
İlk koşudaki ipucusuz ve örneksiz kontroller burada da gösterilir.

Bu tanılar seçimi, geçişi veya istatistiksel üstünlük kararını değiştirmez.
Yeni eğitim, yalnızca küçük kıyas modeline uygulanır. Deney kayıtlarına hiçbir
dosya yazılmaz. Tek işlemin JSON çıktısında sayılar [doğru, toplam] biçimindedir.
"""
from math import sqrt
import json
import os
import sys
from pathlib import Path

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np


D, H, K = 16, 2, 8


def _prepare(x, q):
    x, q = np.asarray(x, np.float32), np.asarray(q, np.float32)
    if (x.ndim != 3 or x.shape[1:] != (5, 8) or q.shape != (len(x), 6)
            or not np.isfinite(x).all() or not np.isfinite(q).all()):
        raise ValueError("Sonlu (N,5,8) satırlar ve (N,6) sorgular gerekli.")
    mask = np.ones((len(x), 6), dtype=bool)
    mask[:, :5] = np.any(x != 0, axis=2)
    return x, q, mask


def _init(seed):
    rng = np.random.default_rng(seed)
    p = {}
    for name, a, b in (("row", 8, D), ("query", 6, D), ("Q", D, D),
                       ("KV", D, 2 * D), ("O", D, D), ("up", D, 2 * D),
                       ("down", 2 * D, D), ("read", D, 2)):
        p[name] = rng.standard_normal((a, b), dtype=np.float32) / sqrt(a)
        if name in ("row", "query", "up", "down", "read"):
            p[name + "_b"] = np.zeros(b, np.float32)
    for i in ("1", "2"):
        p["scale" + i] = np.ones(D, np.float32)
        p["bias" + i] = np.zeros(D, np.float32)
    return p


def _forward(p, x, q, mask):
    def norm(z, i):
        c = z - z.mean(1, keepdims=True)
        inv = 1 / np.sqrt((c * c).mean(1, keepdims=True) + 1.e-5)
        u = c * inv
        return u * p["scale" + i] + p["bias" + i], (u, inv)

    n = len(q)
    tokens = np.empty((n, 6, D), dtype=p["row"].dtype)
    rows = x.reshape(-1, 8)
    tokens[:, :5] = (rows @ p["row"] + p["row_b"]).reshape(n, 5, D)
    t = tokens[:, 5] = q @ p["query"] + p["query_b"]
    flat = tokens.reshape(-1, D)
    ask = (t @ p["Q"]).reshape(n, H, K)
    kv = (flat @ p["KV"]).reshape(n, 6, 2, H, K)
    key, val = kv[:, :, 0], kv[:, :, 1]
    score = np.einsum("bshk,bhk->bsh", key, ask) / sqrt(K)
    score[~mask] = -np.inf
    w = np.exp(score - score.max(1, keepdims=True))
    w /= w.sum(1, keepdims=True)
    ctx = np.einsum("bsh,bshk->bhk", w, val).reshape(n, D)
    z, n1 = norm(t + ctx @ p["O"], "1")
    a = z @ p["up"] + p["up_b"]
    # GELU'nun tanh yaklaşımı
    u = np.tanh(.7978845608 * a * (1 + .044715 * a * a))
    h = .5 * a * (1 + u)
    last, n2 = norm(z + h @ p["down"] + p["down_b"], "2")
    out = last @ p["read"] + p["read_b"]
    return out, (rows, q, t, flat, ask, key, val, w, ctx, z, n1, a, u, h, last, n2)


def _backward(p, cache, dy):
    rows, q, t, flat, ask, key, val, w, ctx, z, n1, a, u, h, last, n2 = cache
    g = {}

    def norm_grad(d, saved, i):
        normalized, inv = saved
        g["bias" + i] = d.sum(0)
        g["scale" + i] = (d * normalized).sum(0)
        da = d * p["scale" + i]
        return inv * (da - da.mean(1, keepdims=True)
                      - normalized * (da * normalized).mean(1, keepdims=True))

    g["read"], g["read_b"] = last.T @ dy, dy.sum(0)
    d = norm_grad(dy @ p["read"].T, n2, "2")
    g["down"], g["down_b"] = h.T @ d, d.sum(0)
    du = (1 - u * u) * .7978845608 * (1 + 3 * .044715 * a * a)
    da = (d @ p["down"].T) * (.5 * (1 + u + a * du))
    g["up"], g["up_b"] = z.T @ da, da.sum(0)
    dt = norm_grad(d + da @ p["up"].T, n1, "1")
    g["O"] = ctx.T @ dt
    dc = (dt @ p["O"].T).reshape(-1, H, K)
    dw = np.einsum("bhk,bshk->bsh", dc, val)
    ds = w * (dw - (dw * w).sum(1, keepdims=True)) / sqrt(K)
    dq = np.einsum("bsh,bshk->bhk", ds, key).reshape(-1, D)
    g["Q"] = t.T @ dq
    dkv = np.empty((len(q), 6, 2, H, K), dtype=dt.dtype)
    dkv[:, :, 0] = ds[..., None] * ask[:, None]
    dkv[:, :, 1] = w[..., None] * dc[:, None]
    dkv = dkv.reshape(-1, 2 * D)
    g["KV"] = flat.T @ dkv
    tok = (dkv @ p["KV"].T).reshape(-1, 6, D)
    dr = tok[:, :5].reshape(-1, D)
    dt += tok[:, 5] + dq @ p["Q"].T
    g["row"], g["row_b"] = rows.T @ dr, dr.sum(0)
    g["query"], g["query_b"] = q.T @ dt, dt.sum(0)
    return g


def fit(x, q, y, seed, steps, batch_seed=None):
    """Bağımsız minibatch akışı, karesel hata ve 128 örneklik Adam adımları."""
    x, q, mask = _prepare(x, q)
    y = np.asarray(y, np.float32)
    if not len(x) or y.shape != (len(x), 2) or not np.isfinite(y).all():
        raise ValueError("Sonlu (N,2) hedefler ve pozitif N gerekli.")
    if not isinstance(steps, (int, np.integer)) or steps < 0:
        raise ValueError("Adım sayısı negatif olmayan bir tamsayı olmalı.")
    p = _init(seed)
    if batch_seed is None:
        batch_seed = seed
    rng = np.random.default_rng(batch_seed)
    m = {k: np.zeros_like(a) for k, a in p.items()}
    v = {k: np.zeros_like(a) for k, a in p.items()}
    for t in range(1, steps + 1):
        idx = rng.integers(len(x), size=128)
        out, cache = _forward(p, x[idx], q[idx], mask[idx])
        grad = _backward(p, cache, (out - y[idx]) / 128)
        lr = .003 * min(1., .15 + 3 * (1 - t / steps))
        rate = lr * sqrt(1 - .999 ** t) / (1 - .9 ** t)
        for k, a in p.items():
            m[k] *= .9
            m[k] += .1 * grad[k]
            v[k] *= .999
            v[k] += .001 * (grad[k] * grad[k])
            a -= rate * m[k] / (np.sqrt(v[k]) + 1.e-8)
    return p


def predict(p, x, q):
    """N × 2 birim yönler, sıfır çıktı için (1,0)."""
    x, q, mask = _prepare(x, q)
    out = np.empty((len(x), 2), np.float32)
    for i in range(0, len(x), 2048):
        s = slice(i, i + 2048)
        out[s] = _forward(p, x[s], q[s], mask[s])[0]
    norm = np.hypot(out[:, 0], out[:, 1])
    np.divide(out, norm[:, None], out=out, where=norm[:, None] > 0)
    out[norm == 0] = (1., 0.)
    return out


def recalled(recall, h, e, z):
    """Yalnız görünür ipucu ve panoları kullanarak bir pano çıkar."""
    panels = h.reshape(*h.shape[:2], -1)
    return recall.reduce(e, z, panels, "nearest").reshape(-1, 5, 8)


def diagnose(out):
    os.environ['AVUL_OUT'] = str(out)
    import pipeline
    import brain10
    import recall
    import world

    if pipeline.OUT != out:
        raise ValueError("Çıktı dizini uyuşmuyor")
    train = np.load(out / "base" / "train.npy", allow_pickle=False)
    groups = pipeline.GROUPS
    fields = (17, 18, 20)
    tiny = np.zeros((2, 10, 2), dtype=np.int64)
    counts = {name: np.zeros((2, len(fields), 2), dtype=np.int64)
              for name in ("ana", "son", "ipucusuz", "orneksiz")}
    for i in range(12):
        # Küçük Transformer yalnızca eğitim bankasını kullanır.
        nets = [pipeline.blocks10(f"{g}{i:02}") for g in groups]
        data = world.training(train, 171107 + i, noise=.08)
        model = fit(*data, seed=33819 + i, steps=5300, batch_seed=88109 + i)
        del data
        for t in range(2):
            for f in range(11, 21):
                question, order = pipeline.questions(i, t, f)
                h, e, z, q, choices, answers, _ = question

                def grade(y, same=False):
                    scores = world.score(y, choices, answers)[order]
                    if same and np.any(scores[::2, 1] != scores[1::2, 1]):
                        raise ValueError("Aynı gözlemlere farklı ikiz yanıtları")
                    return [np.sum(scores[:, 0] == scores[:, 1]), len(scores)]

                x = recalled(recall, h, e, z)
                tiny[t, f - 11] += grade(predict(model, x, q))
                if f not in fields:
                    continue
                # Son panoda tek kayıt var. İpucu ne olursa olsun tek ağırlık 1.
                inputs = {"ana": x, "son": h[:, -1],
                          "ipucusuz": recalled(recall, h, e, np.zeros_like(z)),
                          "orneksiz": np.zeros_like(x)}
                for blocks, active, _, selected in nets:
                    path = tuple(selected)
                    for name, shown in inputs.items():
                        y = brain10.predict(blocks, active, [path], shown, q)[path]
                        counts[name][t, fields.index(f)] += grade(y, name != "ana")
        print(f"Tamamlanan sıra {i + 1}/12", file=sys.stderr, flush=True)
    assert np.all(tiny[:, :, 1] == 12 * 256)
    assert all(np.all(values[:, :, 1] == len(groups) * 12 * 256)
               for values in counts.values())
    all_counts = {"tiny": tiny, **counts}
    result = {k: {name: values[t].tolist() for name, values in all_counts.items()}
              for t, k in enumerate("AB")}
    result["AB"] = {name: values.sum(axis=(0, 1)).tolist()
                    for name, values in all_counts.items()}
    result["alan_sirasi"] = {"tiny": list(range(11, 21)), "diger": list(fields)}
    result["kapsam"] = "Sonradan ek tanı. Ana karara ve üstünlük hesabına girmez."
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("python -B src/ek_tani.py CIKTI_DIZINI")
    print(json.dumps(diagnose(Path(sys.argv[1]).resolve()), ensure_ascii=False, indent=2))
