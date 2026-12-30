"""Yalnız başlangıç ağının görünen satırlara verdiği tepkilerle üç küme öğren."""
import numpy as np
from transfer import response


def _responses(p, shown):
    # Geniş ağlarda ara katman belleğini pano sayısından bağımsız tut.
    return np.concatenate([response(p, shown[i:i+512]) for i in range(0, len(shown), 512)])


def _balanced(scores):
    """Kapasite yalnız öğrenirken uygulanır. İlk merkezin sabiti sıfırdır."""
    k = len(scores) // 3
    a = scores[:, 1] - scores[:, 0]
    b = scores[:, 2] - scores[:, 0]
    lo, hi = -a.max() - 1., -a.min() + 1.
    for _ in range(48):
        v = (lo + hi) / 2
        # Üçüncü merkezin diğer ikisine göre farkının üst üçte birini al.
        margin = b - np.maximum(0., a + v)
        cut = np.partition(margin, [-k-1, -k])
        shift = np.array([0., v, -(cut[-k-1] + cut[-k]) / 2])
        labels = (scores + shift).argmax(1)
        size = np.bincount(labels, minlength=3)
        if size[1] == k and size[2] == k:
            return labels, shift
        if size[1] < k:
            lo = v
        else:
            hi = v
    # Kesim noktasında eşit puanlar varsa eğitimde geliş sırasını koru.
    order = np.argsort(-margin, kind='stable')
    rest = order[k:]
    labels = np.zeros(len(scores), dtype=np.intp)
    labels[order[:k]] = 2
    labels[rest[np.argsort(-a[rest], kind='stable')[:k]]] = 1
    return labels, shift


def fit(p, shown):
    if shown.shape != (24576, 5, 8):
        raise ValueError('Kümeleri öğrenmek için 24.576 eğitim panosu gerekli.')
    h = _responses(p, shown)
    # Tek tepki hesabından REV8 ile aynı başlangıç ve karşılaştırma kaydı.
    mean = h.mean(0)
    centered = h - mean
    axis = np.linalg.eigh(centered.T @ centered)[1][:, -1]
    if axis[np.argmax(np.abs(axis))] < 0:
        axis = -axis
    z = centered @ axis
    cuts = np.quantile(z, [1/3, 2/3])
    first = np.searchsorted(cuts, z)
    labels = first
    if np.any(np.bincount(first, minlength=3) != len(h)//3):
        labels = np.empty_like(first)
        labels[np.argsort(z, kind='stable')] = np.repeat(np.arange(3), len(h)//3)
    for turn in range(1, 7):
        centers = np.stack([h[labels == j].mean(0) for j in range(3)])
        new, shift = _balanced(h @ centers.T)
        if np.array_equal(new, labels):
            break
        labels = new
    model = dict(ilk=first.copy(), ortalama=mean, yon=axis, kesim=cuts,
                 merkez=centers, sabit=shift, tur=np.array(turn))
    return model, labels


def assign(p, shown, model):
    """Yeni panolar birbirinden bağımsız atanır. Sabitler yeniden öğrenilmez."""
    h = _responses(p, shown)
    return (h @ model['merkez'].T + model['sabit']).argmax(1)
