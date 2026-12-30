"""REV10. Önce öğrenme ve kilit, sonra yeni örnekler ve dış değerlendirme."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from functools import lru_cache
import os,sys,hashlib,json
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.dont_write_bytecode=True
if not __debug__:raise RuntimeError('Denetimler için -O kapalı olmalı')
HERE=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('AVUL_OUT',HERE/'out')).resolve()
os.environ['AVUL_BASE']=str(OUT/'base')
import numpy as np
from build import GROUPS,JOBS
import senses,legacy,world,recall,brain10 as brain

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def ok(a):return a[...,0]==a[...,1]
def convert(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))
def load(p):
    with np.load(p,allow_pickle=False) as d:return dict(d)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,obj):
    text=json.dumps(obj,default=convert,ensure_ascii=False,sort_keys=True,allow_nan=False)
    with p.open('x',encoding='utf-8') as f:f.write(text+'\n')
def log(n,action,**kw):
    prev=sha(OUT/f'round/{n-1:03}.json') if n>1 else None
    save(OUT/f'round/{n:03}.json',dict(tur=n,onceki=prev,islem=action,kayit=kw))
    print(f'{n:03}/100  {action}',flush=True)
def record(i):return read(OUT/f'round/{i:03}.json')['kayit']
def get(s):
    d=OUT/'models'
    r=read(d/f'{s}.json')
    blocks={}
    for p in sorted(d.glob(f'{s}_*.npz')):
        j=int(p.stem.split('_')[1])
        blocks[j]=load(p)
        for a in blocks[j].values():a.setflags(write=False)
    return blocks,tuple(r['active']),{k:tuple(v) for k,v in r['links'].items()}
def picked(s):return read(OUT/f'learn/{s}.json')
def blocks10(s):
    blocks,a,l=get(s)
    for k in (8,9):
        blocks[k]=load(OUT/f'weights/{s}_{k}.npz')
        for v in blocks[k].values():v.setflags(write=False)
    return blocks,a,l,tuple(picked(s)['chosen'])
def sizes(b):return {k:sum(a.nbytes for a in p.values()) for k,p in b.items()}
def local(files):return {str(p.relative_to(OUT)):sha(p) for p in files}
def seeds():
    u=np.random.default_rng(1020261230).integers(2**41,2**61,size=(84,8))
    assert np.unique(u).size==u.size
    return dict(zip(JOBS,u.tolist()))
def init():
    for name in ('round','learn','weights','result','new'):(OUT/name).mkdir(exist_ok=True)
    log(1,'Kaynak özeti',kaynak=sha(HERE/'MANIFEST.sha256'))
    files=list((OUT/'models').glob('*.npz'))
    assert len(files)==630 and all(get(s)[0] for s in JOBS)
    log(2,'84 ağın donmuş blokları',blok=len(files))
    np.testing.assert_array_equal(data(),senses.bank(0))
    log(3,'Eğitim yönleri',ozet=sha(OUT/'base/train.npy'))
    assert world.BARS.tolist()==[90,85,80,80,80,80,85,80,80,75]
    assert not set(world.TRAIN)&set(world.SEALED) and len(world.SEALED)==6
    log(4,'Kural ayrılığı ve yirmi baraj',baraj=np.r_[legacy._BARS,world.BARS])
    old=legacy._check(load(OUT/'base/old.npz'),None)
    assert all(x['gecis'] and x['birebir'] for x in old.values())
    log(5,'İlk on alanın referansı',kontrol=old)
    save(OUT/'seeds.json',seeds())
    log(6,'Eğitim tohumları',ozet=sha(OUT/'seeds.json'))
@lru_cache(1)
def data():return np.load(OUT/'base/train.npy',allow_pickle=False)
def learn(s):
    seed=seeds()[s]
    blocks,active,links=get(s)
    x=world.training(data(),seed[0],16384,noise=.12)[0]
    note,arrays=brain.choose(blocks,active,links['new'],links['pair'],links['main'],x,seed[1:])
    note.update(panel=[digest(t) for t in np.split(x,[8192,12288])],active=active,pair=links['pair'],rev9=links['main'])
    files=[OUT/f'learn/{s}.json',OUT/f'learn/{s}.npz']
    save(files[0],note)
    np.savez_compressed(files[1],**arrays)
    for k in (8,9):
        p=OUT/f'weights/{s}_{k}.npz'
        np.savez(p,**blocks[k]);files.append(p)
    return local(files)
def train(workers):
    init()
    todo=JOBS
    with ProcessPoolExecutor(workers) as ex:
        for idx,hashes_ in enumerate(ex.map(learn,todo)):
            if idx%2==0:first=hashes_
            else:
                j=JOBS.index(todo[idx])//2
                log(7+j,'Öğrenme ve uyutma '+', '.join(todo[idx-1:idx+1]),dosya=first|hashes_)
    panels=set()
    for j,g in enumerate(GROUPS):
        rows=JOBS[j*12:j*12+12];records=[picked(s) for s in rows]
        for s,r in zip(rows,records):
            b,a,l,k=blocks10(s)
            assert {str(i):n for i,n in sizes(b).items()}==r['sizes']
            assert not set((0,*a))&set(k)
            panels.update(r['panel'])
        log(49+j*3,'Ağırlık denetimi '+g,ortak=sum(r['ortak']for r in records),ikinci=sum(r['kalici'] for r in records))
        log(50+j*3,'Etkin yollar '+g,secim=[r['chosen'] for r in records])
        for s,r in zip(rows,records):
            d=load(OUT/f'learn/{s}.npz');h=brain.tag(r['short'])
            z=d['c0']-d['c'+h]
            ok=z.mean()>=-.015 and min(z[d['nc']==t].mean() for t in (2,3,4))>=-.06
            assert r['chosen']==(r['short'] if ok else [])
        log(51+j*3,'İç kontrolü yeniden say '+g,ret=sum(r['short']!=r['chosen'] for r in records))
    assert len(panels)==252

def code():
    paths=[HERE/'MANIFEST.sha256',HERE/'tekrar.py',*sorted((HERE/'src').glob('*.py'))]
    paths+=sorted((HERE.parent/'0.004/src').glob('*.py'))
    paths+=sorted((HERE.parent/'0.004/taban').glob('*.py'))
    return {str(p.relative_to(HERE.parent)):sha(p) for p in paths}
def lock():
    ref=load(OUT/'base/old.npz')
    again=legacy.load().evaluate(raw=True)
    for tag in 'AB':np.testing.assert_array_equal(again[tag],ref[tag])
    np.savez(OUT/'result/old.npz',**again)
    log(70,'Eski kararları paketlerden yeniden hesapla',karar=legacy._check(again,None))
    paths={s:picked(s)['chosen'] for s in JOBS}
    save(OUT/'choices.json',paths)
    log(71,'Öğrenilmiş seçimleri sabitle',ozet=sha(OUT/'choices.json'),kollar=ARMS)
    log(72,'Çalışma kodu',dosya=code())
    assert not any((OUT/'new').iterdir())
    files=[p for p in OUT.rglob('*') if p.is_file()]
    save(OUT/'LOCK.json',dict(source=code(),trained=local(files)))
    log(73,'Sınav öncesi kilit',muhur=sha(OUT/'LOCK.json'),dosya=len(files))
    check()
def check():
    p=OUT/'LOCK.json'
    assert sha(p)==record(73)['muhur']
    d=read(p)
    assert d['source']==code()
    for f,h in d['trained'].items():assert sha(OUT/f)==h,f
    if (OUT/'banks.json').exists():
        for f,h in read(OUT/'banks.json').items():assert sha(OUT/f)==h,f
    return True

# Yalnız eski uyaranları üret. Önceki sürümlerin sonuçları veya cevapları gerekmez.
def earlier(arg):
    off,k=arg
    tek=senses._public('banka').tek
    pairs=(tek((k+off,n,i,(k-3)%2)) for n in range(1,13) for i in range(64))
    return tuple([digest(x) for x in arr] for arr in zip(*pairs))
def makebank(k):
    senses.make(k,OUT/'new')
    return k
def banks(workers):
    check()
    seen=[set(),set()]
    def append(lists):
        for values,taken in zip(lists,seen):
            assert not taken.intersection(values) and len(values)==len(set(values))
            taken.update(values)
    def count(n):
        assert list(map(len,seen))==[n,n]
        return n
    def add(p):
        d=load(p)
        assert d['v'].shape[1:]==(85,28) and d['a'].shape[1:]==(33,28)
        assert d['v'].dtype==d['a'].dtype==np.uint8
        assert np.all(d['v'][:,:,12:]==136) and np.all(d['a'][:,:,:12]==136)
        append([list(map(digest,d[key])) for key in 'va'])
    def accept(k):add(OUT/f'new/b{k}.npz')
    for k in range(7):add(OUT/f'base/tam1/rev2/veri/b{k}.npz')
    with ProcessPoolExecutor(workers) as ex:
        for offsets in [(160,520,981),(1553,2789,4957,6821,8192)]:
            for pairs in ex.map(earlier,[(off,k) for off in offsets for k in range(3,7)]):
                append(pairs)
            if len(offsets)==3:log(74,'Eğitim ve ilk uyaranlar',duyu_basina=count(18432))
        for k in ex.map(makebank,range(3,7)):accept(k)
        log(75,'Önceki sınav uyaranlarının ayrılığı',duyu_basina=count(36864))
        for k in ex.map(makebank,range(431,435)):accept(k)
        log(76,'Önceki ek uyaranların ayrılığı',duyu_basina=count(39936))
        for k in ex.map(makebank,range(531,535)):
            accept(k)
            log(77+k-531,f'Yeni banka {k}',duyu_basina=count(39936+(k-530)*768))
        for k in ex.map(makebank,range(535,539)):accept(k)
    print('Ek C ve D dahil, duyu başına benzersiz paket grubu',count(46080),flush=True)
    save(OUT/'banks.json',local(sorted((OUT/'new').glob('*'))))
    check()

ARMS=('main','base','rev9','pair','noalt','random','readpair','oldread','focus','uniform','allnew')
def links10(links,k):
    a=links['pair']
    return {'main':k,'noalt':tuple(j for j in k if j!=8),'random':tuple(9 if j==8 else j for j in k),
            'readpair':a,'focus':a+(8,),'uniform':a+(9,),'allnew':links['new']+(8,)}
def decide(b,active,links,k,inputs):
    h,e,c,q=inputs
    x=recall.reduce(e,c,h.reshape(*h.shape[:2],-1),'nearest').reshape(-1,5,8)
    new=links10(links,k)
    prev=dict(base=(),rev9=links['main'],pair=links['pair'],oldread=k)
    y=brain.predict(b,active,list(dict.fromkeys(new.values())),x,q)
    z=brain.joint.multi(b,active,list(dict.fromkeys(prev.values())),x,q)
    return {**{n:y[s] for n,s in new.items()},**{n:z[s] for n,s in prev.items()}}
def single(blocks,active,k,inputs):
    h,e,c,q=inputs
    x=recall.reduce(e,c,h.reshape(*h.shape[:2],-1),'nearest').reshape(-1,5,8)
    return brain.predict(blocks,active,[k],x,q)[k]
def stream(blocks,active,k,h,e,c,q,other):
    # Bütün ara görevleri yanıtla. Aynı adımda özdeş girdi yalnız bir kez hesaplanır.
    states=[];keys=[];trail=[]
    for pano,tag,ask in zip(h.swapaxes(0,1),e.swapaxes(0,1),other.swapaxes(0,1)):
        states.append(pano.copy());keys.append(tag.copy())
        u=np.ascontiguousarray(np.column_stack((pano.reshape(len(ask),-1),ask)))
        key=u.view(np.dtype((np.void,u.dtype.itemsize*u.shape[1]))).ravel()
        _,idx,inv=np.unique(key,return_index=True,return_inverse=True)
        val=brain.predict(blocks,active,[k],pano[idx],ask[idx])[k]
        trail.append(val[inv])
    return single(blocks,active,k,(np.stack(states,1),np.stack(keys,1),c,q)),np.stack(trail,1)
# 0..1 ana, 2..3 ek, 4..7 yalnız geriye dönük denetim.
POOLS='ABCDefgh'
@lru_cache(2)
def bank(t):
    k=(531,533,535,537,3,5,431,433)[t]
    return np.concatenate([np.load(OUT/f'new/z{j}.npy',allow_pickle=False) for j in (k,k+1)],axis=2)
def questions(i,t,f):
    seed=(320619727,762819643,125337719,739138919)[t//2]
    return world.test(bank(t),f,seed+100000*(t%2)+1000*i+f,256,True)
def job(args):
    # Aynı sıradaki 7 ağa aynı sorular sorulur. Tekrar üretmeye gerek yoktur.
    t,i=args
    nets={g:blocks10(f'{g}{i:02d}') for g in GROUPS}
    data={g:{} for g in GROUPS}
    for f in range(11,21):
        d,ix=questions(i,t,f)
        h,e,c,q,opt,gold,aux=d
        for arr in d:arr.setflags(write=False)
        assert np.array_equal(q[ix[::2]],q[ix[1::2]]) and np.array_equal(opt[ix[::2]],opt[ix[1::2]])
        assert (gold[ix[::2]]!=gold[ix[1::2]]).all()
        def grade(y):return world.score(y,opt,gold)[ix]
        for g,(b,a,l,k) in nets.items():
            rec=data[g]
            def add(n,val):rec.setdefault(n,[]).append(val)
            if t<4:
                results=decide(b,a,l,k,d[:4])
                assert set(results)==set(ARMS)
                for n,v in results.items():add(n,grade(v))
            else:
                add('main',grade(single(b,a,k,d[:4])))
            if t<2:
                slim={j:b[j] for j in (0,*a,*k)}
                main,trail=stream(slim,a,k,h,e,c,q,aux)
                np.testing.assert_array_equal(main,results['main'])
                add('trail',np.frombuffer(bytes.fromhex(digest(trail)),dtype='u1'))
                add('blank',grade(single(slim,a,k,(h*0,e,c,q))))
                p=world.score(main,opt[:,::-1],3-gold)[ix]
                assert np.array_equal(ok(p),ok(rec['main'][-1]))
                if f in (17,18,20):
                    assert np.array_equal(h[ix[::2]],h[ix[1::2]])
                    blind=grade(single(slim,a,k,(h,e,c*0,q)))
                    assert np.array_equal(blind[::2,1],blind[1::2,1])
                    add('nocue',blind)
            if f==19:
                cut=h.copy();cut[:,:,-3:]=0
                args0=(cut,e,c,q)
                preds=decide(b,a,l,k,args0) if t<4 else {'main':single(b,a,k,args0)}
                for n,v in preds.items():rec[n+'_first']=grade(v)
    return {g:{k:np.stack(v) if isinstance(v,list) else v for k,v in row.items()}
            for g,row in data.items()}
def evaluate(workers,pools):
    with ProcessPoolExecutor(workers) as ex:
        for t in pools:
            rows=[]
            for r in ex.map(job,[(t,i) for i in range(12)]):
                rows.append(r)
                print('Havuz',POOLS[t],len(rows),'/ 12',flush=True)
            for g in GROUPS:
                result={n:np.stack([r[g][n] for r in rows]) for n in rows[0][g]}
                np.savez_compressed(OUT/f'result/{g}{POOLS[t]}.npz',**result)
def exam(workers):
    check()
    evaluate(workers,[0,1])
    for j,g in enumerate(GROUPS):
        for t in range(2):
            p=OUT/f'result/{g}{POOLS[t]}.npz'
            log(81+2*j+t,'Kilitli sınav '+p.stem,ozet=sha(p))
    check()
