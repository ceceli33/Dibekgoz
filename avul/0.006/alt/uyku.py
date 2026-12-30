"""A havuzu, sıra 00. REV1'in yalnız son kararlarında gerçek ek çağrıları izle."""
import json
from collections import Counter
from unittest.mock import patch

import exam
from env import mind, net, np, p
import neuron as n


def izle(v, g, h, x, q):
    blok, etkin, _, ikili, m = v
    joint = n.brain10.joint
    # İkizlerde soru tek başına yeterli değil. Pano ve soru birlikte benzersiz.
    yer = {(a.tobytes(), b.tobytes()): i for i, (a, b) in enumerate(zip(x, q))}
    assert len(yer) == len(x) == len(q)

    def kimlik(a, b):
        assert len(a) == len(b)
        return [yer[u.tobytes(), w.tobytes()] for u, w in zip(a, b)]

    yollar = (0, *etkin, *ikili)
    satir = {k: [] for k in ('expand', 'pair', 'distill', *yollar, 'forward')}
    bekleyen, aday = [], []
    expand, gather, explain = n.expand, joint.gather, joint.explain
    distilled, build, forward = n.distilled, n.compose.build, n.compose.forward
    assert joint.forward is forward

    def genis(ag, a, b, *args):
        assert ag is v
        satir['expand'].extend(kimlik(a, b))
        opt, z = expand(ag, a, b, *args)
        aday.append((opt.copy(), z.copy()))
        return opt, z

    def cift(models, a, b):
        assert tuple(models) == yollar and all(models[j] is blok[j] for j in yollar)
        satir['pair'].extend(kimlik(a, b))
        return gather(models, a, b)

    def alt_blok(model, a, b):
        j, = [j for j in yollar if model is blok[j]]
        raw = build(a, b, np.zeros((len(b), 2), 'f'), False)[0]
        z = n.relay.soften(raw, model['knots'], model['shrink'])
        bekleyen.append((j, model, kimlik(a, b), n.relay.warp(z, model['curve'])[0]))
        y = explain(model, a, b)
        assert not bekleyen
        return y

    def damit(model, a, b):
        assert model is m
        satir['distill'].extend(kimlik(a, b))
        return distilled(model, a, b)

    def hazirla(a, b, *args):
        z = build(a, b, *args)
        bekleyen.append(('forward', m, kimlik(a, b), m['z'][n.deep.nearest(m['knots'], z[0])]))
        return z

    def ileri(model, u, *args, **kwargs):
        j, beklenen, ids, z = bekleyen.pop()
        assert beklenen is model
        np.testing.assert_array_equal(u, z)
        satir[j].extend(ids)
        return forward(model, u, *args, **kwargs)

    # İlk yol brain10.gather kullanır. Ek ikili yolun joint.gather ve forward
    # başvuruları ayrıdır. Aynı ağırlıklar kullanılsa bile çağrılar karışmaz.
    with patch.object(n, 'expand', side_effect=genis) as ex, \
            patch.object(joint, 'gather', side_effect=cift) as pa, \
            patch.object(joint, 'explain', side_effect=alt_blok), \
            patch.object(joint, 'forward', side_effect=ileri) as pf, \
            patch.object(n, 'distilled', side_effect=damit) as di, \
            patch.object(n.compose, 'build', side_effect=hazirla), \
            patch.object(n.compose, 'forward', side_effect=ileri) as df, \
            patch.object(n, 'select', wraps=n.select) as sec:
        pred, ilk, on, risk, hangi, *_ = n.act(v, g, h, x, q)

    ids = np.flatnonzero(on).tolist()
    assert not bekleyen and all(s == ids for s in satir.values())
    assert ex.call_count == pa.call_count == di.call_count == sec.call_count == int(bool(ids))
    assert df.call_count == (len(ids) + 127) // 128 and pf.call_count == len(yollar)*df.call_count
    np.testing.assert_array_equal(pred[~on], ilk[~on])
    assert not hangi[~on].any()
    opt = None
    if ids:
        (opt, z), = aday
        model, secenek, olcu = sec.call_args.args
        assert model is h
        np.testing.assert_array_equal(secenek, opt)
        np.testing.assert_array_equal(olcu, z)
        np.testing.assert_array_equal(opt[:, 0], ilk[on])
        np.testing.assert_array_equal(hangi[on], n.logits(h, z).argmax(1))
        np.testing.assert_array_equal(pred[on], opt[np.arange(len(ids)), hangi[on]])
    say = Counter(ikili_cagri=pa.call_count, ikili_soru=len(satir['pair']),
                  ikili_blok_cagri=pf.call_count, ikili_blok_satir=sum(len(satir[j]) for j in yollar),
                  damitilmis_cagri=di.call_count, damitilmis_soru=len(satir['distill']),
                  damitilmis_ileri_cagri=df.call_count, damitilmis_ileri_satir=len(satir['forward']),
                  secici_cagri=sec.call_count, kapali_ikili=int((~on[satir['pair']]).sum()),
                  kapali_damitilmis=int((~on[satir['forward']]).sum()))
    return pred, ilk, on, risk, hangi, opt, say


def denetle(v, g, h, veri, ix, kayit, k):
    x, q = mind.context(*veri[:4]), veri[3]
    pred, ilk, on, risk, hangi, opt, say = izle(v, g, h, x, q)
    def puan(y):
        return p.world.score(y, *veri[4:6])[ix]
    for ad, deger in dict(on=on[ix], risk=risk[ix], which=hangi[ix], pred=pred[ix],
                          main=puan(pred), first=puan(ilk)).items():
        np.testing.assert_array_equal(deger, kayit[ad][k])
    acik = on[ix]
    np.testing.assert_array_equal(hangi[ix], np.where(acik, kayit['idx'][k], 0))
    np.testing.assert_array_equal(puan(pred)[acik], kayit['heavy'][k][acik])
    if opt is not None:
        for j, ad in enumerate(('pair', 'distill'), 1):
            y = ilk.copy()
            y[on] = opt[:, j]
            np.testing.assert_array_equal(puan(y)[acik], kayit[ad][k][acik])

    kapali = ~on
    if kapali.any():
        tekrar, _, uyan, *_, kontrol = izle(v, g, h, x[kapali], q[kapali])
        assert not uyan.any() and not any(kontrol.values())
        np.testing.assert_array_equal(tekrar, pred[kapali])
        say.update(ayri_kapali=int(kapali.sum()), ayri_ek_cagri=kontrol['ikili_cagri']
                   + kontrol['damitilmis_cagri'] + kontrol['secici_cagri'])
    secim = np.bincount(hangi[on], minlength=3)
    say.update(soru=len(ix), acik=int(on.sum()), kapali=int(kapali.sum()),
               ilk_secildi=int(secim[0]), ikili_secildi=int(secim[1]), damitilmis_secildi=int(secim[2]),
               secim_eslesti=int((hangi[ix] == kayit['which'][k]).sum()),
               farkli_kapili_ikiz=int((acik[::2] != acik[1::2]).sum()))
    return say


def main():
    if not __debug__:
        raise RuntimeError('Doğrulamalar için -O kullanmayın.')
    dosyalar = p.read(exam.Q/'out.json')
    g, h = exam.controllers()
    aglar = {j+'00': net(j+'00') for j in p.GROUPS}
    assert len(aglar) == 7
    once, ayrinti, toplam = {}, {}, Counter()
    for ad in aglar:
        yol = exam.Q/'out'/f'0_{ad}.npz'
        assert p.sha(yol) == dosyalar[yol.name]
        once[ad] = p.load(yol)
        ayrinti[ad] = dict(sayim=Counter(), alan={})
    for f in range(11, 21):
        veri, ix = exam.questions(0, 0, f)
        np.testing.assert_array_equal(np.sort(ix), np.arange(256))
        for z in veri:
            z.setflags(write=False)
        for ad, v in aglar.items():
            say = denetle(v, g, h, veri, ix, once[ad], f-11)
            ayrinti[ad]['alan'][f] = say
            ayrinti[ad]['sayim'].update(say)
            toplam.update(say)
    print(json.dumps(dict(revizyon=exam.R.name, havuz='A', sira=0, toplam=toplam,
                          aglar=ayrinti), allow_nan=False))


if __name__ == '__main__':
    main()
