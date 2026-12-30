"""AVUL 0.006 REV1. İlk on alanı 28 baytlık paketlerden yeniden denetle."""
import json
from pathlib import Path
import sys

ALT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ALT.parent / 'six'))
from base import ROOT, np, p


def denetle():
    model = p.legacy.load()
    for k in (3, 4, 5, 6):
        banka = p.load(model.rev / f'veri/b{k}.npz')
        for ad, n in (('v', 85), ('a', 33)):
            x = banka[ad]
            if x.dtype != np.uint8 or x.shape != (768, n, 28):
                raise ValueError(f'b{k}/{ad} ham paket biçimi farklı.')

    ham = model.evaluate(raw=True)
    ozet = p.legacy._check(ham, None)
    if not all(h['birebir'] and h['gecis'] for h in ozet.values()):
        raise ValueError('REV2 karar veya başarı denetimi geçmedi.')
    for yol in (ROOT / 'old.npz', p.OUT / 'base/old.npz'):
        referans = p.load(yol)
        if ham.keys() != referans.keys() or set(ham) != {'A', 'B'}:
            raise ValueError(f'{yol} havuzları farklı.')
        for ad in ham:
            np.testing.assert_array_equal(ham[ad], referans[ad], strict=True,
                                          err_msg=f'{yol} havuz {ad}')
    np.savez(ALT / 'old.npz', **ham)
    return ozet


if __name__ == '__main__':
    print(json.dumps(denetle(), ensure_ascii=False, indent=2))
