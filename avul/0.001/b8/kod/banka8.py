"""Aynı kodlayıcı ve ayrık yeni 32 çizim stili, toplam 512 paket."""
import sys,os
from pathlib import Path
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[name]='1'
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'b7/kod'))
import banka7 as a
import temel7 as prev
np=a.np
o=a.o
def history():
    return set.union(*a.prior().values(),a.codes(np.load(ROOT/'b7/girdi.npz')['pkt']))
