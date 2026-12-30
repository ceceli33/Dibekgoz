"""AVUL 0.005 REV10 için tek havuzda bağımsız bireysel geçiş denetimi."""

import numpy as np


def gate(old, ref, main, first):
    """Sırayla 0–11 numaralı öğrencilerin geçişlerini Python bool listesi olarak ver."""
    shape = (12, 10, 256, 2)
    for name, data in (("old", old), ("ref", ref), ("main", main), ("first", first)):
        expected = (12, 256, 2) if name == "first" else shape
        if data.shape != expected or data.dtype != np.int8:
            raise ValueError(f"{name} için {expected} boyutunda int8 dizi gerekli")
        if (data[..., 0] < 0).any() or (data[..., 1] < -1).any() or (data > 3).any():
            raise ValueError(f"{name} içinde geçersiz anahtar veya karar")

    final19 = main[:, 19 - 11]
    if not np.array_equal(first[..., 0], final19[..., 0]):
        raise ValueError("Alan 19 için ilk ve son anahtarlar farklı")

    # Sütunlar 1–20 sırasındadır. Eşitlik kararı (-1) hiçbir anahtarla eşleşmez.
    thresholds = np.array([90, 90, 90, 90, 80, 80, 85, 80, 85, 80,
                           90, 85, 80, 80, 80, 80, 85, 80, 80, 75])
    answers = np.concatenate((old, main), axis=1)
    hits = np.count_nonzero(answers[..., 0] == answers[..., 1], axis=2)
    fields_ok = np.all(100 * hits >= 256 * thresholds, axis=1)
    old_total = hits[:, :10].sum(axis=1)
    new_total = hits[:, 10:].sum(axis=1)
    means_ok = (100 * old_total >= 85 * 2560) & (100 * new_total >= 85 * 2560)

    baseline = np.count_nonzero(ref[..., 0] == ref[..., 1], axis=(1, 2))
    loss_ok = 100 * (baseline - old_total) <= 2560
    unchanged = np.all(old == ref, axis=(1, 2, 3))

    errors = first[..., 0] != first[..., 1]
    corrected = errors & (final19[..., 0] == final19[..., 1])
    wrong = errors.sum(axis=1)
    recovery_ok = (wrong > 0) & (100 * corrected.sum(axis=1) >= 80 * wrong)
    return (fields_ok & means_ok & loss_ok & unchanged & recovery_ok).tolist()
