"""Eşlenmiş akışlar. Öğrenciye yalnızca pano veya panonun öneki verilir."""
import numpy as np
import ortam


def gen(bank, seed, n=256):
    """A ilk kural, B karşı kural. Her satır için iki ayrı şık indeksi döner."""
    _, choices, keyB, extra = ortam.test(bank, 9, seed, n=n)
    # Test 9'da son kural B'dir. İkizindeki temiz geçmiş bu satırın A'sıdır.
    twin = np.arange(n) ^ 1
    all_b = extra["temiz"]
    stable = all_b[twin]
    pulse = stable.copy()
    switch = stable.copy()
    # Yalnızca 3., 4. ve 5. örneklerin sonuç yuvaları değişebilir.
    pulse[:, 8] = all_b[:, 8]
    switch[:, 8:15:3] = all_b[:, 8:15:3]
    pano = {"stable": stable, "pulse": pulse, "switch": switch}
    return pano, choices, keyB[twin], keyB


def prefix(x, l):
    """İlk l üçlüyü sorunun hemen soluna yerleştirir. Boş yuvalar sıfırdır."""
    if not isinstance(l, (int, np.integer)) or not 1 <= l <= 5:
        raise ValueError("Gözlem sayısı 1 ile 5 arasında bir tam sayı olmalı.")
    l = int(l)
    if x.ndim < 2 or x.shape[-2] != 17:
        raise ValueError("Pano 17 etkinlik içermeli.")
    y = np.zeros_like(x)
    y[..., 15-3*l:15, :] = x[..., :3*l, :]
    y[..., 15:, :] = x[..., 15:, :]
    return y


def _check():
    # Yalnızca denetim için her konumun değeri, duyusu ve kayıt sırası okunabilir.
    m, v, j = np.indices((2, 12, 32))
    bank = np.stack((v + 1, m, j), axis=-1).astype("f")
    for seed, n in ((1, 4), (42, 256), (153, 1024)):
        p, c, a, b = gen(bank, seed, n)
        old, cards, key, _ = ortam.test(bank, 9, seed, n)
        twin = np.arange(n) ^ 1
        assert np.array_equal(c, cards) and np.array_equal(c, c[twin])
        assert np.array_equal(b, key) and np.array_equal(a, b[twin])
        assert (a != b).all()
        rows = np.arange(n)
        for name, rules in (("stable", "AAAAA"), ("pulse", "AABAA"),
                            ("switch", "AABBB")):
            x = p[name]
            assert x.shape == (n, 17, 3)
            fixed = np.arange(17) % 3 != 2
            assert np.array_equal(x[:, fixed], old[:, fixed])
            assert np.array_equal(x[:, :, 1:], old[:, :, 1:])
            # Sonuçları ve anahtarları doğrudan işlenenlerden doğrula.
            for t, rule in enumerate(rules):
                left, right, value = x[:, 3*t:3*t+3, 0].T
                q1, q2 = x[:, 15:, 0].T
                plus = rows % 2 == (rule == "B")
                assert np.array_equal(value, np.where(plus, left+right, abs(left-right)))
                assert np.array_equal(c[rows, a if rule == "A" else b, 0],
                                      np.where(plus, q1+q2, abs(q1-q2)))
            for l in range(1, 6):
                y = prefix(x, l)
                assert not y[:, :15-3*l].any()
                assert np.array_equal(y[:, 15-3*l:15], x[:, :3*l])
                assert np.array_equal(y[:, 15:], old[:, 15:])
            assert np.array_equal(prefix(x, 2), prefix(old, 2))
        assert np.array_equal(prefix(p["pulse"], 3), prefix(p["switch"], 3))
        assert np.array_equal(p["switch"][:, 9:], old[:, 9:])


if __name__ == "__main__":
    _check()
    print("Eşlenmiş akış denetimi geçti.")
