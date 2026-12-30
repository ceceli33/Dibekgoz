"""REV1 yeniden üretildikten sonra çalıştırın. Yalnızca stdout'a JSON yazar."""
import sys
sys.dont_write_bytecode = True
import json
from unittest.mock import patch
import exam
from exam import n, net, p, np, mind, Q

YOL = ['ilk', 'ikili', 'damıtılmış']
TUR = ['kapalı', 'açık_ilki_korudu', 'yanlışı_düzeltti', 'doğruyu_bozdu']


def miktar(bank, v):
    # Yalnız dış açıklamada. Yönün ait olduğu duyu bankası satırını bul.
    rows = np.unique(np.where(np.all(bank == v, axis=-1))[1])
    return int(rows[0])+1 if len(rows) == 1 else None


def main():
    assert Q.parent.name == 'R1'
    path = Q/'out/0_K07.npz'
    assert p.sha(path) == p.read(Q/'out.json')[path.name]
    rec = p.load(path)
    ag = net('K07')
    g, h = exam.controllers()
    found = {}
    totals = np.zeros(4, dtype=int)
    for f in range(11, 21):
        data, ix = exam.questions(0, 7, f)
        hist, tags, cue, q, opt, gold, aux = data
        x = mind.context(hist, tags, cue, q)
        with patch.object(n, 'select', wraps=n.select) as log:
            y, a, on, risk, which, feat, prior = n.act(ag, g, h, x, q)
        def grade(v):
            return p.world.score(v, opt, gold)
        first, last = grade(a), grade(y)
        for k, v in dict(pred=y, first=first, main=last, on=on, risk=risk, which=which).items():
            np.testing.assert_array_equal(v[ix], rec[k][f-11])
        # Gerçek seçici girdilerini kullan. Kapalı satırlar yalnız sonradan incelenir.
        candidates, meta = n.expand(ag, x, q, a, feat, prior)
        scores = n.logits(h, meta)
        if on.any():
            _, cand, z = log.call_args.args
            scores[on] = n.logits(h, z)
            candidates[on] = cand
        np.testing.assert_array_equal(which[on], scores[on].argmax(1))
        grades = np.stack([grade(candidates[:, j])[:, 1] for j in range(3)], 1)
        for j, k in enumerate(['first', 'pair', 'distill']):
            np.testing.assert_array_equal(grades[ix, j], rec[k][f-11, :, 1])
        ok, end = p.ok(first), p.ok(last)
        masks = [~on, on & (which == 0), ~ok & end, ok & ~end]
        totals += [m.sum() for m in masks]
        for label, m in zip(TUR, masks):
            if label in found or not m.any():
                continue
            idx = int(np.flatnonzero(m[ix])[0])
            r = ix[idx]
            bank = exam.bank(0)
            def decode(v):
                return [miktar(bank, u) for u in v.reshape(-1, 2)]
            dots = candidates[r] @ opt[r].T
            w = p.recall.weights(tags[r:r+1], cue[r:r+1], 'nearest')[0]
            found[label] = dict(alan=f, sıra=idx+1, ikiz=idx//2+1, üye=idx%2+1,
                geçmiş=len(w), ipucu=cue[r] if cue[r].any() else None,
                çağrılan_panolar=np.flatnonzero(w)+1,
                örnekler=[decode(v) for v in x[r] if v.any()], soru=decode(q[r]),
                seçenekler=decode(opt[r]), doğru=gold[r]+1,
                risk=risk[r], açık=on[r], seçici_ham=scores[r] if on[r] else None,
                sonradan_açılırsa_ham=None if on[r] else scores[r],
                aday_seçenekleri=grades[r]+1, doğru_seçeneğin_adaylardaki_sırası=
                1+(dots > dots[:, [gold[r]]]).sum(1), dış_puanlar=dots,
                yol=YOL[which[r]], son_seçenek=last[r, 1]+1)
    print(json.dumps(dict(ağ='K07', havuz='A', doğrulanan=rec['on'].size, adaylar=YOL,
        sayılar=dict(zip(TUR, totals)), örnekler={k:found[k] for k in TUR}),
        ensure_ascii=False, allow_nan=False, default=p.convert, indent=2))


if __name__ == '__main__':
    main()
