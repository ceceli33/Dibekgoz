"""Yalnız dış ölçüm için eşlenmiş panolar ve zorunlu karşı seçenek."""
import numpy as np

if __package__:
    from kit import sayi
    from . import genel
else:
    import sayi
    import genel


def yap(r, n, yeni=False):
    """Her çiftin ilk panosu toplam, ikincisi mutlak fark. pos sıfır tabanlı."""
    pano, _ = (genel if yeni else sayi).adet(r, n)
    a = np.repeat(pano, 2, axis=0)
    u = pano[:, 1::3] - 15
    v = pano[:, 2::3] - 15
    sonuc = np.stack((u + v, np.abs(u - v)), axis=1) + 15
    a[:, 3:10:3] = sonuc[:, :, :3].reshape(2*n, 3)
    hedef = sonuc[:, :, 3]
    y = hedef.reshape(2*n)

    # Her iki hedefi çıkarıp kalan altı karttan ikisini tekrarsız seç.
    kart = np.arange(16, 24, dtype=np.int64)
    puan = r.random((n, len(kart)))
    np.put_along_axis(puan, hedef - 16, np.inf, axis=1)
    ek = kart[puan.argsort(axis=1)[:, :2]]
    ortak = np.concatenate((hedef, ek), axis=1)
    sira = r.random((n, 4)).argsort(axis=1)
    opts = np.repeat(np.take_along_axis(ortak, sira, axis=1), 2, axis=0)
    pos = (opts == y[:, None]).argmax(axis=1)
    return a, y, opts, pos


if __name__ == '__main__':
    for yeni in (False, True):
        for n in (0, 1, 4096):
            a, y, opts, pos = yap(np.random.default_rng(3210), n, yeni)
            assert a.shape == (2*n, 12) and a.dtype == np.int64
            assert y.shape == pos.shape == (2*n,) and opts.shape == (2*n, 4)
            assert (a[:, 0] == -1).all()
            t = np.column_stack((a[:, 1:], y)).reshape(n, 2, 4, 3) - 15
            assert np.array_equal(t[:, 0, :, :2], t[:, 1, :, :2])
            x, z = t[:, 0, :, :2].transpose(2, 0, 1)
            assert np.array_equal(t[:, 0, :, 2], x+z)
            assert np.array_equal(t[:, 1, :, 2], abs(x-z))
            assert np.array_equal(opts[::2], opts[1::2])
            assert ((16 <= opts) & (opts <= 23)).all()
            assert (np.diff(np.sort(opts, axis=1), axis=1) > 0).all()
            assert np.array_equal(opts[np.arange(2*n), pos], y)
            assert (pos[::2] != pos[1::2]).all()
        print('yeni' if yeni else 'eski', '4096 çift', np.bincount(pos))
