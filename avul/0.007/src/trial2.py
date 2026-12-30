from setup7 import *
import time,secrets,importlib,iz
from functools import lru_cache
def checkpaths(j):
    D=stage(j)
    src=[S/f'{s}.py' for s in ('setup7','trial2','judge2','sense2','auditory','percept','read7','maketwo','develop2','compact7','compress7','design7','compare2','route'+str(j))]
    src+=[S/'PLAN.md',D/'METHOD.md',*D.glob('*.npz'),*D.glob('*.py'),*D.glob('*.txt'),*(D/'steps').glob('*.json')]
    for a in ['alt','six','project/avul/0.005/src','project/avul/0.004/src','project/avul/0.004/taban']:
        src+=list((HOME/a).glob('*.py'))
    for a in ['clean/weights','clean/models','six/weights','alt/R1/steps']:
        src+=list((HOME/a).glob('*.npz'))
    src+=[HOME/x for x in ['clean/base/train.npy','alt/old.npz','clean/base/old.npz']]
    return {str(f.relative_to(HOME)):p.sha(f) for f in src}
def verify(j):
    D=stage(j)
    prev=None;w=signature(p.load(D/'start.npz'))
    for k in range(1,101):
        f=D/f'steps/{k:03}.json'
        a=p.read(f)
        assert a['previous']==prev and a['step']==k and a['before']==w and a['after']!=w and a['weight']>0
        prev=p.sha(f);w=a['after']
    assert w==signature(p.load(D/'router.npz'))
    assert p.read(D/'lock.json')==checkpaths(j)
    if (D/'seed.json').exists():assert p.read(D/'seed.json')['lock']==p.sha(D/'lock.json')
def lock(j,seed=None):
    D=stage(j)
    assert iz.verify(p.OUT)
    assert all(p.sha(HOME/k)==h for k,h in p.read(HOME/'alt/R1/trial/lock.json')['files'].items())
    assert not set(p.world.TRAIN)&set(p.world.SEALED)
    p.legacy._check(p.load(HOME/'alt/old.npz'),None)
    p.save(D/'lock.json',checkpaths(j));verify(j)
    print('Kilit',p.sha(D/'lock.json'),flush=True)
    seed=seed if seed is not None else 7000000000000+secrets.randbelow(900000000000)
    p.save(D/'seed.json',dict(seed=seed,lock=p.sha(D/'lock.json')))
    Q=D/'banks';Q.mkdir()
    with ProcessPoolExecutor(4) as ex:list(ex.map(make,[(j,t) for t in range(4)]))
    for key in ('v','a'):
        seen=set()
        for folder in [p.OUT/'base/tam1/rev2/veri',p.OUT/'new',HOME/'six/trial',HOME/'six/probe',HOME/'alt/R1/trial',*[stage(i)/'banks' for i in range(j)],Q]:
            for f in sorted(folder.glob('b*.npz')):
                z=p.load(f)[key]
                assert z.dtype==np.uint8 and z.shape[-1]==28 and np.all((z[:,:,12:] if key=='v' else z[:,:,:12])==136)
                keys={p.digest(v) for v in z}
                if folder==Q:assert not keys&seen and len(keys)==len(z)
                seen.update(keys)
    p.save(D/'banks.json',{f.name:p.sha(f) for f in Q.iterdir()})
def make(a):
    j,i=a
    k=2701+10*j+i
    root=stage(j)/'banks'
    # Aynı 28 baytlık paketten iki temsili tek özellik çıkarımıyla üret.
    import sense2
    orig=p.senses._features
    def both(v,a):
        h,l=orig(v,a)
        np.save(root/f'w{k}.npy',sense2.richer(stage(j),a,h,l))
        return h,l
    p.senses._features=both
    try:p.senses.make(k,root)
    finally:p.senses._features=orig
@lru_cache(None)
def bank(j,t):
    return np.concatenate([np.load(stage(j)/f'banks/z{2701+j*10+t*2+d}.npy') for d in range(2)],axis=2)
def questions(j,t,i,f):
    return p.world.test(bank(j,t),f,p.read(stage(j)/'seed.json')['seed']+100000*t+1000*i+f,256,True)
@lru_cache(None)
def bank2(j,t):
    return np.concatenate([np.load(stage(j)/f'banks/w{2701+j*10+t*2+d}.npy')for d in range(2)],axis=2)
def observed(j,t,i,field,ix):
    (hist,_,_,q,_,_,aux),order=p.world.test(bank2(j,t),field,p.read(stage(j)/'seed.json')['seed']+100000*t+1000*i+field,256,True)
    np.testing.assert_array_equal(order,ix)
    return hist,q,aux
def act(route,v,g,m,x,q,xx,qq):
    y,f,b=n.first(v,x,q)
    on,risk=n.call(g,f)
    idx=np.full(len(x),-1,np.int8)
    if on.any():idx[on]=route.choose(m,xx[on],qq[on],y[on],f[on],b[on])
    assert np.array_equal(on,idx>=0) and idx.max()<2
    idx.setflags(write=False)
    out=y.copy()
    for side in (0,1):
        k=idx==side
        if k.any():out[k]=route.expert(side,v,xx[k],qq[k],y[k],f[k],b[k])
    return out,idx,risk,y,f,b
def job(args):
    j,t,i=args
    D=stage(j)
    route=importlib.import_module('route'+str(j))
    m,mix=[route.load(D,k) for k in ('router','mix')]
    g,h=gh()
    nets={s:net(s) for s in p.JOBS if int(s[1:])==i}
    rec={s:{} for s in nets}
    for field in range(11,21):
        d,ix=questions(j,t,i,field)
        for u in d:u.setflags(write=False)
        hist,e,c,q,opt,gold,aux=d
        assert np.array_equal(q[ix[::2]],q[ix[1::2]]) and np.array_equal(opt[ix[::2]],opt[ix[1::2]]) and np.all(gold[ix[::2]]!=gold[ix[1::2]])
        x=mind.context(hist,e,c,q)
        h2,qq,aux2=observed(j,t,i,field,ix)
        xx=mind.context(h2,e,c,q)
        def grade(r):return p.world.score(r,opt,gold)[ix]
        # Tekrarlanan ara görevlerde aynı girdi bir kez işlenir, geçmişi değiştirmez.
        scenes=[]
        for w,u,w2,u2 in zip(hist.swapaxes(0,1),aux.swapaxes(0,1),h2.swapaxes(0,1),aux2.swapaxes(0,1)):
            z=np.ascontiguousarray(np.column_stack((w.reshape(len(u),-1),u,w2.reshape(len(u),-1),u2)))
            names=z.view(np.dtype((np.void,z.dtype.itemsize*z.shape[1]))).ravel()
            _,id1=np.unique(names,return_index=True)
            scenes.append((w[id1],u[id1],w2[id1],u2[id1]))
        for s,v in nets.items():
            def add(k,z):rec[s].setdefault(k,[]).append(z)
            usage=np.zeros(3,int)
            for w,u,w2,u2 in scenes:
                intermediate,im,*_=act(route,v,g,m,w,u,w2,u2)
                usage+=np.bincount(im+1,minlength=3)
            add('usage',usage)
            y,r,risk,a,f,b=act(route,v,g,m,x,q,xx,qq)
            add('pred',y[ix]);add('route',r[ix]);add('risk',risk[ix]);add('main',grade(y));add('first',grade(a))
            if field==19:
                cut=hist.copy();cut[:,:,-3:]=0
                cut2=h2.copy();cut2[:,:,-3:]=0
                first,fr,*_=act(route,v,g,m,mind.context(cut,e,c,q),q,mind.context(cut2,e,c,q),qq)
                add('start',grade(first));add('start_route',fr[ix])
            if field in (17,18,20):
                blank=act(route,v,g,m,mind.context(hist,e,c*0,q),q,mind.context(h2,e,c*0,q),qq)[0]
                blind=grade(blank);assert np.array_equal(blind[::2,1],blind[1::2,1])
                add('blind',blind)
            if i==0:
                yr,rr,*_=act(route,v,g,m,x[::-1],q[::-1],xx[::-1],qq[::-1])
                assert np.array_equal(r,rr[::-1]) and np.array_equal(grade(y),grade(yr[::-1]))
            assert np.array_equal(p.ok(p.world.score(y,opt[:,::-1],3-gold))[ix],p.ok(grade(y)))
            # Yanıtlar artık sabit. Aşağıdaki kontroller ana çıkarıma girmez.
            opts,meta=n.expand(v,x,q,a,f,b)
            old,hi=n.select(h,opts,meta)
            add('previous',grade(np.where((r>=0)[:,None],old,a)));add('pair',grade(opts[:,1]))
            full=route.choose(m,xx,qq,a,f,b);ctrl=route.choose(mix,xx,qq,a,f,b)
            assert np.all(full[r>=0]==r[r>=0])
            choices=np.stack([route.expert(side,v,xx,qq,a,f,b) for side in (0,1)],1)
            for l in (0,1):add('alt'+str(l),grade(choices[:,l]))
            heavy=choices[np.arange(len(q)),full]
            np.testing.assert_array_equal(grade(y),grade(np.where((r>=0)[:,None],heavy,a)))
            add('heavy',grade(heavy));add('mix',grade(np.where((r>=0)[:,None],choices[np.arange(len(q)),ctrl],a)))
    for s,vals in rec.items():np.savez_compressed(D/f'out/{t}_{s}.npz',**{k:np.stack(v)for k,v in vals.items()})
    return t,i
def run(j):
    D=stage(j);verify(j)
    (D/'out').mkdir()
    tic=time.monotonic()
    with ProcessPoolExecutor(6) as ex:
        for a in ex.map(job,[(j,t,i) for t in range(2) for i in range(12)]):print(a,round(time.monotonic()-tic,1),flush=True)
    verify(j)
    p.save(D/'out.json',{f.name:p.sha(f) for f in (D/'out').glob('*.npz')})
if __name__=='__main__':
    j=int(sys.argv[1]);lock(j,int(sys.argv[2]) if len(sys.argv)>2 else None);run(j)
    import judge2
    judge2.main(j)
