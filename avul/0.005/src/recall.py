"""Duyusal ipucundan bölüm özeti çağırma. Kalıcı durum tutulmaz.

Girdi belleği O(NL(D+H) + ND), ek bellek O(NL + NH), süre O(NL(D+H)).
Yakın yönler karışabilir. En yakında küçük bir değişim seçimi çevirebilir.
Yumuşak dikkatte benzer hatıralar birbirinin katkısını seyreltebilir.
"""

import numpy as np


def weights(e, q, mode):
    """e (N,L,D) ve q (N,D) için toplamı bir olan (N,L) ağırlıklar.

    'nearest' en yüksek kosinüsü paylaşan yönlere eşit ağırlık verir.
    'soft' kosinüsler üzerinde sıcaklığı 0.1 olan softmax kullanır.
    Yönü olmayan vektörler kıyas dışı kalır. Hiçbir kıyas yapılamayan
    satırda tüm bölümler eşit ağırlık alır.
    """
    e, q = np.asarray(e, dtype=np.float32), np.asarray(q, dtype=np.float32)
    if e.ndim != 3 or not e.shape[1] or not e.shape[2] or q.shape != e.shape[::2]:
        raise ValueError("Beklenen boyutlar e (N,L,D), q (N,D), L ve D pozitif")

    # Ara çarpımları geniş tutarak çok küçük ve büyük genlikleri de koru.
    en = np.sqrt(np.einsum("nld,nld->nl", e, e, dtype=np.float64))
    qn = np.sqrt(np.einsum("nd,nd->n", q, q, dtype=np.float64))
    if not (np.isfinite(en).all() and np.isfinite(qn).all()):
        raise ValueError("Duyusal vektörler sonlu olmalı")
    scale = en * qn[:, None]
    valid = scale > 0
    score = np.einsum("nld,nd->nl", e, q, dtype=np.float64)
    np.divide(score, scale, out=score, where=valid)
    score[~valid] = -np.inf
    score[~valid.any(axis=1)] = 0
    score -= score.max(axis=1, keepdims=True)

    if mode == "nearest":
        w = (score == 0).astype(np.float64)
    elif mode == "soft":
        w = np.exp(score / 0.1)
    else:
        raise ValueError("Bilinmeyen kip. 'nearest' veya 'soft' kullanın")
    return (w / w.sum(axis=1, keepdims=True)).astype(np.float32)


def reduce(e, q, h, mode):
    """h (N,L,H) özetlerini yalnızca e ve q ile ağırlıklandırıp (N,H) döndür."""
    w = weights(e, q, mode)
    h = np.asarray(h, dtype=np.float32)
    if h.ndim != 3 or h.shape[:2] != w.shape:
        raise ValueError("h (N,L,H) ile e (N,L,D) ilk iki boyutta uyuşmalı")
    return np.einsum("nl,nlh->nh", w, h)
