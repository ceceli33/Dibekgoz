"""Paylaşılan hücrelerin gözlenen girişlerde birbirinin yerini tutma ölçüsü."""
import numpy as np

if __package__:
    from .compose import layer
else:
    from compose import layer


def redundancy(p, values):
    """Her hücrenin en yakın diğer hücreye RMS uzaklığı, giriş sapması biriminde."""
    x = np.asarray(values, dtype=np.float32)
    if x.ndim != 1 or not x.size or not np.isfinite(x).all():
        raise ValueError("Giriş sonlu, boş olmayan bir koordinat dizisi olmalı.")

    # Gözlem sırasını at, tekrarlı değerlerin deneysel sıklıklarını koru.
    x = np.sort(x)
    scale = x.std(dtype=np.float64)
    if scale == 0:
        raise ValueError("Sabit girişin standart sapmasıyla uzaklık ölçülemez.")
    pairs = np.random.default_rng(0).choice(x, size=(4096, 2), replace=True)
    responses = layer(p, pairs)[0].T.astype(np.float64)

    # Her çifti bir kez karşılaştır. Tek hücre varsa komşu uzaklığı sonsuz.
    nearest = np.full(len(responses), np.inf)
    for i in range(1, len(responses)):
        delta = responses[:i] - responses[i]
        distances = np.sqrt(np.mean(delta * delta, axis=1)) / scale
        nearest[:i] = np.minimum(nearest[:i], distances)
        nearest[i] = distances.min()
    return nearest
