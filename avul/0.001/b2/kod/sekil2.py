"""01B REV2. Ana kol B. Veri üreticisi, öğrenci ve doğrulama ayrıdır."""
from duyu2 import *
from ogrenci2 import Memory

from ogrenci import part
def mix(a,b):
    return np.concatenate([a.reshape(960,48,*a.shape[1:]),b.reshape(960,16,*b.shape[1:])],1).reshape(61440,*a.shape[1:])

G=B2/'girdi'
def lock():
    if not __debug__:raise ValueError("Denetimler kapalı")
    for line in (B2/'KILIT.sha256').read_text().splitlines():
        h,k=line.split('  ',1)
        assert hashlib.sha256((BASE/k).read_bytes()).hexdigest()==h,k
def sample(i,kind):
    z=b.scene(i,kind)
    if kind not in ('egit','tanidik'):z['idx']=45+z['idx']%5
    return z
def sensor(v,original):
    if original:return v
    return np.concatenate([v[...,:16],v[...,16:17].repeat(4,-1),v[...,17:18].repeat(4,-1)],-1)
def inputs(raw,norm,extra,original):
    v,s,t=raw
    return (*b.scale((sensor(v,original),s,t),norm),(v-extra[0])/extra[1])
def data(i,original,load_audio):
    z=sample(i,'egit')
    imgs=np.load(G/('ilk.npy' if original else 'sekil.npy'))
    new=b.unpackall(*b.stimuli(z,imgs,load_audio))
    old=b.oldset(i)
    bank=np.load(BASE/'rev2'/'veri'/'goz.npy' if original else G/'rakam.npy')
    prev=b.board(old,bank,load_audio,'idx')
    return new,prev,z['goal'],old['goal']
def train(task):
    i,p=task
    (p/'bolum.json').write_text(json.dumps(b.meta(i),indent=2)+'\n')
    audio=np.load(BASE/'rev2'/'veri'/'egit.npz')['B']
    assert not audio[:,:,:10].any() and not audio[:,:,35:].any()
    source,norm=b.old(i,'B')
    noise=np.random.default_rng(2521000+i).random((960,64))
    sham=np.random.default_rng(2621000+i).random(61440)<.25
    out={}
    for orig,arms in [(False,['B'])]:
        new,prev,goal1,goal2=data(i,orig,audio)
        for arm in arms:
            raw=new if arm=='T' else tuple(mix(u,v) for u,v in zip(new,prev))
            key=goal1 if arm=='T' else mix(goal1,goal2)
            n=48 if arm=='T' else 64
            eps=noise[:,:n].reshape(-1)
            first=raw[0][:1024].reshape(-1,24)
            extra=first.mean(0),np.maximum(first.std(0),.12)
            out[arm+'norm']=np.stack(extra)
            obs=inputs(raw,norm,extra,orig)
            m=Memory(source.W,2700000+i,arm=='U')
            before=part(obs,slice(64))
            assert np.array_equal(m.logits(before),source.logits(before[:3]))
            actions=np.empty(len(eps),'u1')
            bits=np.empty(len(eps),bool)
            for j in range(960):
                sl=slice(j*n,j*n+n)
                batch=part(obs,sl)
                a,state=m.choose(batch,eps[sl])
                bit=sham[sl] if arm=='R' else a==key[sl]
                m.update(batch,a,bit,state)
                actions[sl],bits[sl]=a,bit
                if j in (479,959):
                    tag=arm+('ara' if j==479 else 'son')
                    for k,r in enumerate(m.W):
                        assert np.isfinite(r).all()
                        if arm!='U' and k<7:
                            assert np.array_equal(r,source.W[k])
                        else:out[tag+str(k)]=r.copy()
            assert np.array_equal(bits,sham if arm=='R' else actions==key)
            out[arm+'iz']=np.packbits(np.stack([actions>>1,actions&1,bits]),axis=1)
            del raw,obs
    np.savez_compressed(p/'ag.npz',**out)
    return i
def revive(i,arm,w,stage='son'):
    s,norm=b.old(i,'B')
    m=Memory(s.W,2700000+i,arm=='U')
    for k,z in enumerate(m.W):
        if arm!='E' and stage!='ilk' and (k>=7 or arm=='U'):
            z[:]=w[arm+stage+str(k)]
        z.setflags(write=False)
    return m,norm,w[('B' if arm=='E' else arm)+'norm']
