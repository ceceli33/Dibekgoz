"""Seçilen REV9 ağırlıklarını oku."""
from temel9 import np
def load(i,dst):
    with np.load(dst/f'{i:02}.npz') as f:
        return [[f[k+str(j)] for j in range(sum(p.startswith(k) for p in f.files))] for k in 'abc']
