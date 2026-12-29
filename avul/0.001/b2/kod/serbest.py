"""01B REV2. Yedi kartın bütün sıralı çiftlerini tartan ilişki modeli.

Girdi N×7×32. Görme katmanının kart başına 32 değeri dışında bir ölçü
alınmaz. Çıktı son dört kartın ham puanları. Türev kayba göre değil,
dışarıdan verilen dört puan türevine göre hesaplanır.
"""

import numpy as np

D = 32
ROLE = np.array([0, 1, 2, 3, 3, 3, 3])
LEFT, RIGHT = ROLE[:, None], ROLE[None, :]


class Free:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)

        def rand(shape, scale):
            return (rng.standard_normal(shape) * scale).astype('f')

        def matrix():
            return rand((D, D), D ** -.5)

        def bias():
            return rand((D,), .05)

        # Rol çifti başına her gizil bileşenin katsayısı bağımsızdır.
        # İşaret ve büyüklükler öğrenilir. Adayların rolü ortaktır.
        self.W = [matrix(), bias(),
                  rand((4, 4, D), 1 / 7), rand((4, 4, D), 7 ** -.5),
                  matrix(), bias(), matrix(), bias(), rand((D,), D ** -.5)]
        assert sum(w.size for w in self.W) == 4224

    def _forward(self, x):
        if x.ndim != 3 or x.shape[1:] != (7, D):
            raise ValueError('Beklenen girdi boyutları (N, 7, 32)')
        a, b, g, l, u, c, v, d, _ = self.W
        h = np.tanh(x @ a + b)
        # Her satır kendi kartını ve diğer altı kartın tamamını içerir.
        pairs = h[:, :, None, :] * h[:, None, :, :]
        global_sum = np.einsum('nijd,ijd->nd', pairs, g[LEFT, RIGHT])
        local_sum = np.einsum('nijd,ijd->nid', pairs, l[LEFT, RIGHT])
        context = np.tanh(global_sum @ u + c)
        items = np.tanh(local_sum @ v + d)
        return h, pairs, global_sum, local_sum, context, items

    def logits(self, x):
        _, _, _, _, context, items = self._forward(x)
        score = (items * context[:, None, :]) @ self.W[-1]
        return score[:, 3:]

    def grad(self, x, dz):
        if dz.shape != (len(x), 4):
            raise ValueError('Beklenen puan türevi boyutları (N, 4)')
        _, _, g, l, u, _, v, _, readout = self.W
        h, pairs, global_sum, local_sum, context, items = self._forward(x)
        dscore = np.zeros(items.shape[:2], dtype=items.dtype)
        dscore[:, 3:] = dz
        weighted_items = np.einsum('ni,nid->nd', dscore, items)
        dr = (weighted_items * context).sum(0)
        dc = weighted_items * readout * (1 - context**2)
        di = dscore[:, :, None] * (context * readout)[:, None, :] * (1 - items**2)
        dg = dc @ u.T
        dl = di @ v.T
        # Aynı rolü paylaşan kartların katsayı türevleri toplanır.
        dG, dL = np.zeros_like(g), np.zeros_like(l)
        np.add.at(dG, (LEFT, RIGHT), np.einsum('nijd,nd->ijd', pairs, dg))
        np.add.at(dL, (LEFT, RIGHT), np.einsum('nijd,nid->ijd', pairs, dl))
        dp = dg[:, None, None, :] * g[LEFT, RIGHT]
        dp += dl[:, :, None, :] * l[LEFT, RIGHT]
        dh = (np.einsum('nijd,njd->nid', dp, h)
              + np.einsum('nijd,nid->njd', dp, h))
        da = dh * (1 - h**2)
        return [x.reshape(-1, D).T @ da.reshape(-1, D), da.sum((0, 1)),
                dG, dL, global_sum.T @ dc, dc.sum(0),
                local_sum.reshape(-1, D).T @ di.reshape(-1, D), di.sum((0, 1)), dr]
