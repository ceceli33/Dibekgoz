"""AVUL 0.006 REV1 için alan içi ek denetim. Yalnız sonuçları okur."""
from pathlib import Path
import hashlib
import io
import json
import os
import numpy as np

REV = os.environ.get('AVUL_REV', 'R1')
ROOT = Path(__file__).resolve().parent / REV / 'trial'
GROUPS = 'VUTNEFK'
KEYS = ('auc', 'at_risk', 'at_rest', 'risk_pp', 'risk_ratio', 'net_pp')
SEED = 606308817


def cell(risk, on, first, main, heavy):
    """Bir ağ, alan ve havuz. Girdilerde True doğru karardır."""
    if not np.array_equal(main, np.where(on, heavy, first)):
        raise ValueError('İkinci yol seçimi uyuşmuyor')
    miss = ~first
    good, bad = np.sort(risk[first]), risk[miss]
    auc = np.nan
    if good.size and bad.size:
        ranks = np.searchsorted(good, bad, 'left') + np.searchsorted(good, bad, 'right')
        auc = ranks.mean() / (2 * good.size)
    a = miss[on].mean() if on.any() else np.nan
    b = miss[~on].mean() if (~on).any() else np.nan
    # Her karara seçilme olasılığı K/N. Başarı farkını yuvarlamadan hesapla.
    expected = first.sum() + on.sum() * (heavy.sum() - first.sum()) / first.size
    return (auc, a, b, 100 * (a - b), a / b if b > 0 else np.nan,
            100 * (main.sum() - expected) / first.size,
            first.sum(), on.sum(), main.sum(), expected, first.size, heavy.sum())


def read_all(root):
    paths = {f'{t}_{g}{i:02d}.npz': (i, t, j)
             for t in range(2) for j, g in enumerate(GROUPS) for i in range(12)}
    meta = json.loads((root / 'out.json').read_text())
    if set(meta) != set(paths) or {p.name for p in (root / 'out').glob('*.npz')} != set(paths):
        raise ValueError('168 sonuç dosyasının tümü gerekli')
    rows = np.empty((12, 2, 7, 10, 12))
    for name, slot in paths.items():
        data = (root / 'out' / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != meta[name]:
            raise ValueError(name)
        with np.load(io.BytesIO(data), allow_pickle=False) as d:
            risk, on = d['risk'], d['on']
            scores = [d[key] for key in ('first', 'main', 'heavy')]
        if (risk.shape != (10, 256) or on.shape != risk.shape or on.dtype != bool
                or not np.isfinite(risk).all() or not np.array_equal(on, risk > 0)
                or any(s.shape != (10, 256, 2) or s.dtype.kind != 'i'
                       or not np.array_equal(s[..., 0], scores[0][..., 0])
                       or s[..., 0].min() < 0 or s[..., 1].min() < -1 or s.max() > 3
                       for s in scores)):
            raise ValueError(name)
        first, main, heavy = scores
        if not np.array_equal(main, np.where(on[..., None], heavy, first)):
            raise ValueError(name)
        ok = [s[..., 0] == s[..., 1] for s in scores]
        rows[slot] = [cell(*args) for args in zip(risk, on, *ok)]
    return rows


def bootstrap_weights():
    draws = np.random.default_rng(SEED).integers(0, 12, (20000, 12))
    return np.stack([(draws == i).sum(1) for i in range(12)], 1)


def summary(rows, weights):
    # Her sıradaki tüm soy, havuz ve seçili alanları birlikte örnekle.
    x = rows.reshape(12, -1, 12)
    n = x.shape[1] * 12
    first, calls, main, expected, total, heavy = x[..., 6:].sum((0, 1))
    out = dict(cells=n, decisions=int(total), first=int(first), opened=int(calls),
               main=int(main), heavy=int(heavy), expected=float(expected), undefined={}, ci95={},
               bootstrap_undefined={})
    for j, key in enumerate(KEYS):
        v = x[..., j]
        count = np.isfinite(v).sum(1)
        sums = np.nansum(v, axis=1)
        out['undefined'][key] = n - int(count.sum())
        out[key] = float(sums.sum() / count.sum()) if count.sum() else None
        den = (weights * count).sum(1)
        num = (weights * sums).sum(1)
        valid = den > 0
        out['bootstrap_undefined'][key] = int((~valid).sum())
        out['ci95'][key] = (np.percentile(num[valid] / den[valid], [2.5, 97.5]).tolist()
                            if valid.any() else None)
    # Aynı hücre bileşiminde iki hata oranı ve oranların bölümü.
    paired = x[np.isfinite(x[..., 3])]
    a, b = paired[:, 1:3].mean(0).tolist() if len(paired) else (None, None)
    out['matched'] = dict(cells=len(paired), at_risk=a, at_rest=b, ratio=a/b if b else None)
    out['cases'] = dict(no_error=int((x[..., 6] == x[..., 10]).sum()),
                        no_correct=int((x[..., 6] == 0).sum()),
                        never_open=int((x[..., 7] == 0).sum()),
                        always_open=int((x[..., 7] == x[..., 10]).sum()),
                        zero_rest_risk=int((x[..., 2] == 0).sum()),
                        zero_open_risk=int((x[..., 1] == 0).sum()))
    return out


def main():
    rows = read_all(ROOT)
    w = bootstrap_weights()
    result = dict(revision=REV, seed=SEED, draws=len(w), blocks=12,
                  fields={str(j + 11): summary(rows[:, :, :, j], w) for j in range(10)},
                  pools={k: summary(rows[:, t], w) for t, k in enumerate('AB')},
                  all=summary(rows, w))
    print(json.dumps(result, allow_nan=False, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
