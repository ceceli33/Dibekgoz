from egit10 import *
OLD=('avul9c','guven9b','ortak9b','serbest9')
FIRST=('avul10','guven10','ortak10','serbest10')
def one(job):
    i,src,model,p,kind,stage=job
    h=field(i,p);A,m,S,old=t.frozen(i)
    pa,pg,c=e.load(i,src)
    n,f,r=[(96,48,144),(96,48,144),(144,72,288),(192,96,384),(192,96,384)][p]
    seed=63000000+p*100000+i*1000
    x={}
    def run(tag):
        mod=import_module(tag)
        if tag.startswith('avul'):
            return o.panel(i,h,A,pa if tag==OLD[0] else weights(model,tag,i),seed,n,mod)
        if tag.startswith('guven'):
            return o.trust(i,h,old,S,pg if tag==OLD[1] else weights(model,tag,i),seed+20,f,mod,oldF)
        if tag.startswith('ortak'):
            count=256 if p>=3 else (128 if p==2 else 64)
            path=Path(stage)/f'w{p}-{i:02}.npz' if p>=3 and tag==read(HERE/'secim.json')['secim'][2] else None
            return {**o.four(i,h,S,seed+600,count,mod,path),**o.repair(i,h,S,seed+650,r,mod,True)}
        if tag.startswith('serbest'):
            return o.trust(i,h,old,S,pg,seed+20,f,oldG,mod)
        raise ValueError(tag)
    for tag in kind:x[tag]=run(tag)
    if p>=3:
        x['iliski']=o.iliski9.exam(c,m,h,seed+700,320,True)
        x['akis']=import_module('akis10').exam(weights(model,'akis10',i),h,seed+800)
    return x
def evaluate(src,model,p,kind,stage):
    verify();priors(src)
    p=int(p)
    if p>=3:
        assert (HERE/'KILIT.sha256').is_file()
        assert kind==read(HERE/'aday.json')
        verify_models(model)
    stage=Path(stage);stage.mkdir(exist_ok=True,parents=True)
    path=stage/f'{p}.json'
    assert not path.exists()
    with ProcessPoolExecutor(int(os.getenv('JOBS',4))) as pool:
        rows=[]
        group=range(0,4) if p==0 else range(4,8) if p==1 else range(12)
        for i,row in zip(group,pool.map(one,[(i,Path(src),model,p,kind,stage) for i in group])):
            rows.append(row);print('Havuz',p,i,flush=True)
    dump(path,rows)
    if p>=3:
        verify_models(model)
        dump(stage/f'{p}_imza.json',[sha(stage/f'w{p}-{i:02}.npz') for i in range(12)])
    verify();priors(src)
def verify_models(model):
    for k,digests in read(Path(model)/'yerel.json').items():
        assert digests==[sha(Path(model)/k/f'{i:02}.npz') for i in range(12)],k
def mean(rows,tag):
    return {k:float(np.mean([v[tag][k] for v in rows])) for k in rows[0][tag]}
def inspect(rows):
    for tag in rows[0]:
        x=mean(rows,tag)
        kk=next((v for k,v in [('avul','static_new static_A move_new move_A move_V'),('guven','all_gate 140_gate 140_old 141_gate 141_free all_equal'),('ortak','corrected protected avg_last avg_direct'),('serbest','all_open all_full 140_open 141_open')] if tag.startswith(k)),'')
        print(tag,*[f'{k}={100*x[k]:.2f}' for k in kk.split()])
if __name__=='__main__':
    src,m,p,stage,*tags=sys.argv[1:]
    if not tags:tags=read(HERE/'aday.json')
    evaluate(src,m,p,tags,stage)
    inspect(read(Path(stage)/(p+'.json')))
