"""Yol tahminlerinden yön okuma. Yalnızca yoğunluk merkezlerini seyreltir."""
from operator import index

import numpy as np


def read(r, prob, band, top=0):
    """Her satır için (sin, cos) döndür. top=0 tüm merkezleri kullanır."""
    r, prob = np.asarray(r), np.asarray(prob)
    top = index(top)
    if r.ndim != 2 or prob.shape != r.shape or not r.shape[1] or top < 0:
        raise ValueError("Aynı biçimde (N, P) dizileri, P > 0 ve top >= 0 gerekli.")
    if band <= 0:
        y = np.stack(((prob * np.sin(r)).sum(1), (prob * np.cos(r)).sum(1)), 1)
        return y.astype(np.float32, copy=False)

    centers = r
    if 0 < top < r.shape[1]:
        # Eşit olasılıklarda ve eşit yoğunluklarda ilk yol önceliklidir.
        ids = np.argsort(-prob, axis=1, kind="stable")[:, :top]
        centers = np.take_along_axis(r, np.sort(ids, axis=1), axis=1)

    # Her merkez tüm yollardan oy alır. Tek çekirdek tamponunu yeniden kullan.
    kernel = np.subtract(centers[:, :, None], r[:, None, :],
                         dtype=np.result_type(r, band, np.float32))
    kernel /= band
    np.square(kernel, out=kernel)
    kernel *= -.5
    np.exp(kernel, out=kernel)
    mass = (kernel @ prob[:, :, None])[:, :, 0]
    est = centers[np.arange(len(r)), mass.argmax(1)][:, None]
    for _ in range(2):
        post = prob * np.exp(-.5 * ((r - est) / band)**2)
        est = (r * post).sum(1, keepdims=True) / np.maximum(post.sum(1, keepdims=True), 1e-16)
    return np.concatenate((np.sin(est), np.cos(est)), axis=1).astype(np.float32, copy=False)
