"""AVUL 0.005'te kullanılan donmuş bağlantıların eğitimden yeniden üretimi.

Tek girdi 0 numaralı eğitim bankasının yönleridir. Grup harfi ve sıra,
modelin hangi eğitim aşamalarından geçtiğini ve rastgelelik dizisini seçer.
Önceki sınav verisi, ağırlık ya da öğrenciye özel seçim tablosu okunmaz.
"""
import numpy as np
import world, relay, plastic, probe, value, search57, transfer, advance

# İlk ayarlar geliştirme aşamasında seçildi. Son sınav verisini kullanmaz.
KW = dict(base=1., bias=.06, cells=6, scale=.09, shape=.1, shrink=.65,
          tune=.8, width=24)
STREAMS = (
    ('EFKD',    87162994112,  40, 12),
    ('NEFK',    604711999991, 41, 20),
    ('TNEFK',   714775399967, 41, 30),
    ('UTNEFK',  851977531187, 41, 22),
    ('VUTNEFK', 926432171181, 41, 30),
)


def _seeds(group, index):
    for groups, seed, low, count in STREAMS:
        if group in groups:
            source = np.random.default_rng(seed)
            matrix = source.integers(2**low, 2**61, size=(len(groups),12,count))
            yield matrix[groups.index(group),index].tolist()
        else:
            yield None


def _freeze(params):
    # Ara kayıtların özgün NPZ geçişi gibi her dizi bağımsız ve salt okunur.
    copied = {k: np.array(v, copy=True, order='K') for k,v in params.items()}
    for v in copied.values():
        v.setflags(write=False)
    return copied


def build_one(name, z0):
    """Örn. 'K07' ve z0 için blok sözlüğü, daimi ekler ve üç kolun ekleri."""
    if len(name)!=3 or name[0] not in STREAMS[-1][0] or name[1:] not in {f'{j:02d}' for j in range(12)}:
        raise ValueError('Geçersiz eğitim başlangıcı')
    if z0.shape != (2,12,384,2) or z0.dtype != np.float32:
        raise ValueError('Eğitim bankası iki duyuda 12 × 384 çift yön olmalı.')
    g,i = name[0], int(name[1:])
    s5,s6,s7,s8,s9 = _seeds(g, i)
    rng = np.random.default_rng

    def panels(seed, n, noise=.12):
        return world.training(z0, seed, n=n, noise=noise)[0].copy()

    if g == 'K':
        a,b,c,d = 614149+i, 9020051+i, 2755556+i, 7103500+i
    elif g == 'E':
        a = 20261230+103*i
        b,c,d = a+20, a+40, a+60
    elif g == 'F':
        a,b,c,d = s5[:4]
    else:
        a,b = next(s for s in (s6,s7,s8,s9) if s is not None)[:2]
    p = relay.fit(*world.training(z0,a,noise=.12), seed=b, steps=2300, **KW)
    p = _freeze(p)

    if s5 is not None:
        # Geçici kanal, ardından bağımsız iki iç gözlem bölümüyle koruma.
        p, _ = plastic.run(p, panels(c,8192), d, n=384, cycles=3, swap=True, steps=480)
        p, _, _ = probe.run(_freeze(p), panels(s5[5],16384), *map(rng,s5[6:9]))
        p = _freeze(p)

    if s6 is not None:
        # Yeni adayın değerini ağın kendi geçmiş gözlemlerinden öngör.
        _,trial,_ = probe.run(p, panels(s6[2],16384), *map(rng,s6[3:6]))
        trial = _freeze(trial)
        model = value.fit(p, trial, panels(s6[6],8192), rng(s6[7]))[0]
        samples = [(panels(s6[8+2*j],2048,noise), rng(s6[9+2*j]))
                   for j,noise in enumerate((0.,.12,.24))]
        if value.rehearse(p,trial,model,samples)[0]['kabul']:
            p = trial

    if s7 is not None:
        # İlk kol bir veya iki kanalı beraber koruyabilir.
        proposals,_ = search57.search(p, panels(s7[2],16384), *map(rng,s7[3:7]))
        p = _freeze(proposals[0])

    blocks, active, spare = {0:p}, (), ()
    if s8 is not None:
        # Gruplarda ayrı eğitilen eski bloklar ve iç kontrolle korunanlar.
        trained,summary,_ = transfer.learn(p,panels(s8[2],32768),s8[3:13],KW)
        active = tuple(summary['korunan'][0])
        spare = tuple(j for j in range(1,len(trained)) if j not in active)
        blocks = {j:_freeze(v) for j,v in enumerate(trained)}

    # Öğrenci başına farklı ekler ve sabit ikili karşılaştırma.
    result,_ = advance.learn(blocks,active,spare,panels(s9[2],35840),s9[3:18],KW)
    links = {k:tuple(result['kollar'][k]) for k in ('pair','main','new')}
    return {j:_freeze(v) for j,v in blocks.items()}, active, links
