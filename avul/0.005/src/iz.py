"""Eğitilen dizileri grup başına tek SHA-256 özetiyle karşılaştır."""
import json
import hashlib
from pathlib import Path
import sys

GROUPS='VUTNEFK'

def combined(paths):
    h=hashlib.sha256()
    for p in paths:h.update(hashlib.sha256(p.read_bytes()).digest())
    return dict(files=len(paths),sha256=h.hexdigest())

def fingerprints(out):
    # İsimler alfabetik. ZIP başlıkları dahil dosya içeriği karşılaştırılır.
    result={'old':combined(sorted((out/'base/tam1/rev2/kilit').glob('*.npz')))}
    for g in GROUPS:
        for folder in ('models','weights'):
            paths=sorted((out/folder).glob(g+'*.npz'))
            result[g+'_'+folder]=combined(paths)
    return result

def verify(out):
    expect=Path(__file__).resolve().parents[1]/'kayit/egitim.json'
    expected=json.loads(expect.read_text(encoding='utf-8'))
    result=fingerprints(out)
    different=[k for k in result if result[k]!=expected[k]]
    if different:
        print('Model dosyası farklı olan gruplar',different,flush=True)
        return False
    print('Model dosyalarının grup özetleri birebir eşleşti.',sum(v['files'] for v in result.values()),flush=True)
    return True

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('python -B src/iz.py CIKTI_DIZINI')
    if not verify(Path(sys.argv[1])):raise SystemExit(1)
