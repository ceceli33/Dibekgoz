"""Tek durum, açık sorgu ve bağlamla yeni bir Python sürecinde çalışma."""
from pathlib import Path
import sys,tempfile,shutil,subprocess,hashlib,json,os
for t in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[t]='1'
import numpy as np
def main(folder,phase,modname):
    expected=json.loads((folder/f'{phase}_imza.json').read_text())
    seen=0
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        shutil.copyfile(Path(modname).resolve(),root/'model.py')
        for i,digest in enumerate(expected):
            path=folder/f'w{phase}-{i:02}.npz'
            assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
            with np.load(path) as f:
                np.savez(root/'girdi.npz',**{k:f[k] for k in ('w','q','c')})
                assert {p.name for p in root.iterdir()}=={'model.py','girdi.npz'}
                subprocess.run([sys.executable,'-B','-c',"""import numpy as np,model
w,q,c=[np.load('girdi.npz')[k] for k in ('w','q','c')]
y=model.read(w,q,c)
assert not model.read(np.zeros_like(w),q,c).any()
np.save('cikti.npy',y)"""],cwd=root,check=True)
                assert np.array_equal(f['y'],np.load(root/'cikti.npy'))
                seen+=int(np.prod(f['y'].shape[:2]))
                (root/'cikti.npy').unlink()
    print('Ayrı süreçte aynı çıktı, sıfır ağırlıkta sıfır',phase,seen)
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
