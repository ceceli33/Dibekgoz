"""AVUL 0.003 REV2 · Yalnız dış tanı ortamı için sabit toplam alanlı uyaran."""
from operator import index

import numpy as np

AREA = 840


def draw(count, seed):
    """1–8 ayrı nesneden oluşan 80 × 80 RGB uint8 görüntüyü döndürür."""
    n = index(count)
    if not 1 <= n <= 8:
        raise ValueError("Nesne sayısı 1 ile 8 arasında olmalı.")
    rng = np.random.default_rng([index(seed), 32002])
    image = np.full((80, 80, 3), 192, dtype=np.uint8)

    # 840 tüm n değerlerine bölünür. Çiftler arasında alan aktarımı toplamı korur.
    base = AREA // n
    areas = np.full(n, base, dtype=int)
    delta = rng.integers(-(base // 4), base // 4 + 1, size=n // 2)
    areas[:n // 2] += delta
    areas[n - n // 2:] -= delta

    # Hücrelerin birer piksellik çerçevesi her zaman arka plan kalır.
    side = min(n, 3)
    cells = rng.permutation(side * side)[:n]
    for area, cell in zip(areas, cells):
        row, col = divmod(int(cell), side)
        y0, y1 = 80 * row // side + 1, 80 * (row + 1) // side - 1
        x0, x1 = 80 * col // side + 1, 80 * (col + 1) // side - 1
        y, x = np.ogrid[y0:y1, x0:x1]
        margin = np.sqrt(area / np.pi) + 0.5
        cy = rng.uniform(y0 + margin, y1 - 1 - margin)
        cx = rng.uniform(x0 + margin, x1 - 1 - margin)
        # Kesirli merkeze en yakın tam 'area' pikseli seç.
        distance = (y - cy) ** 2 + (x - cx) ** 2
        chosen = np.argpartition(distance.ravel(), area - 1)[:area]
        dy, dx = np.unravel_index(chosen, distance.shape)
        image[y0 + dy, x0 + dx] = 0
    return image
