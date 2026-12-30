from setup7 import *
from trial2 import verify
from gate import gate
import counts
def auc(r,wrong):
    a=np.sort(r[~wrong]);b=r[wrong]
    return float((np.searchsorted(a,b,side='left')+np.searchsorted(a,b,side='right')).mean()/(2*len(a)))
def main(j):
    D=stage(j);verify(j)
    expected=p.read(D/'out.json')
    assert len(expected)==168 and all(p.sha(D/'out'/k)==h for k,h in expected.items())
    assert all(p.sha(D/'banks'/k)==h for k,h in p.read(D/'banks.json').items())
    old=p.load(HOME/'alt/old.npz');ref=p.load(p.OUT/'base/old.npz')
    p.legacy._check(old,None)
    rows=[];groups=[];fail=[];risks=[];wrong=[];use=[]
    for t in range(2):
        prev=old['AB'[t]]
        for g in p.GROUPS:
            trials=[p.load(D/f'out/{t}_{g}{i:02d}.npz') for i in range(12)]
            ok=gate(prev,ref['AB'[t]],np.stack([d['main'] for d in trials]),np.stack([d['start'][0] for d in trials]))
            group=[]
            for i,d in enumerate(trials):
                s=f'{g}{i:02d}'
                h,b,k,f,v,l,r,m=[p.ok(d[n])for n in ('main','first','heavy','pair','previous','alt0','alt1','mix')]
                choice=d['route'];on=choice>=0
                assert np.array_equal(h,np.where(on,np.where(choice==0,l,r),b))
                assert np.array_equal(h,np.where(on,k,b)) and np.array_equal(m[~on],b[~on])
                z=~p.ok(d['start'][0])
                row=np.r_[h.sum(1),z.sum(),(z&h[8]).sum()].astype(int).tolist()
                group.append(row)
                if not ok[i]:fail.append((t,s,row))
                risks.append(d['risk'].ravel());wrong.append(~b.ravel());use.append(d['usage'].sum(0))
                nr=(choice==1).sum(1)
                ll=np.where(on,l,b);rr=np.where(on,r,b)
                rand=ll.sum()+np.sum(nr/np.maximum(1,on.sum(1))*(rr.sum(1)-ll.sum(1)))
                rows.append(dict(pool=t,id=s,main=h.sum(),first=b.sum(),previous=v.sum(),pair=f.sum(),mix=m.sum(),heavy=k.sum(),left=ll.sum(),right=rr.sum(),rand=rand,fields=row,
                    all_left=l.sum(),all_right=r.sum(),awake=on.sum(),second=nr.sum(),expected=b.sum()+on.mean()*(k.sum()-b.sum()),early=(~b&on).sum(),
                    fix=(~b&h).sum(),harm=(b&~h).sum(),blind=p.ok(d['blind']).sum(),cue=h[[6,7,9]].sum(),
                    hidden=(h[2:].sum()-v[2:].sum()),ok=ok[i]))
            if not counts.valid(group,counts.NEW) or not counts.valid(p.ok(prev).sum(2).tolist(),counts.OLD):groups.append((t,g))
    def get(k):return np.array([r[k] for r in rows]).reshape(2,7,12)
    def totals(t):
        vals={k:get(k)[t].sum() for k in rows[0] if k not in ('id','pool','fields')}
        n=get('main')[t].size*2560
        return dict(**vals,n=n,accuracy=vals['main']/n,opened=vals['awake']/n,rshare=vals['second']/vals['awake'],at_risk=vals['early']/vals['awake'],at_rest=(n-vals['first']-vals['early'])/(n-vals['awake']))
    a,b,z=totals(0),totals(1),totals(slice(None))
    draws=np.random.default_rng(7060257).integers(0,12,(20000,12))
    def delta(k):
        x=(get('main')-get(k)).mean((0,1))/25.6
        return [x.mean(),*np.percentile(x[draws].mean(1),[2.5,97.5])]
    diff={k:delta(k)for k in ('first','previous','pair','left','right','rand','mix','expected','heavy','all_left','all_right')}
    def beats(k):return diff[k][1]>0 and all(v['main']>v[k] for v in (a,b))
    u=auc(np.concatenate(risks),np.concatenate(wrong))
    old5=[u>=.70,z['at_risk']>=2*z['at_rest'] and all(v['at_risk']>v['at_rest']for v in (a,b)),np.all((get('awake')>0)&(get('awake')<2560)) and .05<=z['opened']<=.60,beats('first'),diff['expected'][1]>0 and diff['heavy'][0]>=-1 and z['opened']<=.60]
    improved=int(((get('main')-get('previous')).sum(0)>0).sum())
    import compare2
    live=compare2.run(j)
    if not (D/'live.json').exists():p.save(D/'live.json',live)
    print('Canlı doğrulama',live['all'],flush=True)
    # Aynı G. Önceki her açılışta iki ek uzman hesaplanır.
    new5=[all(.05<=v['rshare']<=.95 for v in (a,b)),beats('previous') and beats('pair') and live['all']['ek7']<=.55*live['all']['ek6'] and live['all']['ek7']==z['awake'],beats('left') and beats('right'),beats('rand') and beats('mix'),improved>=76 and z['hidden']*100>=168*2048]
    data=dict(A=a,B=b,all=z,auc=u,difference=diff,failed=fail,groups=groups,old5=list(map(bool,old5)),new5=list(map(bool,new5)),improved=improved,hidden_pp=z['hidden']*100/(168*2048),passed=not fail and not groups and all(old5+new5),intermediate=np.sum(use,0))
    for k,item in [('scores',rows),('summary',data)]:
        f=D/(k+'.json')
        if f.exists():assert p.read(f)==json.loads(json.dumps(item,default=p.convert))
        else:p.save(f,item)
    print(json.dumps(data,default=p.convert,ensure_ascii=False,indent=1))
if __name__=='__main__':main(int(sys.argv[1]))
