"""Sabit beş ölçüt. İki havuz ve 7 soyda 12 eşleşmiş küme."""
from env import *
from checkpoint import Q,confirm
from gate import gate
import counts,json
def auc(r,y):
    arr=np.concatenate(r);z=np.concatenate(y).astype(bool)
    a=np.sort(arr[~z]);b=arr[z]
    return float((np.searchsorted(a,b,side='left')+np.searchsorted(a,b,side='right')).mean()/(2*len(a)))
def main():
    confirm()
    meta=p.read(Q/'out.json')
    assert len(meta)==168 and all(p.sha(Q/'out'/f)==h for f,h in meta.items())
    old=p.load(D/'old.npz')
    ref=p.load(p.OUT/'base/old.npz')
    p.legacy._check(old,None)
    risk=[];error=[];events=[];base_ok=True;both=True
    rows=[];failed=[];groups=[];draws=np.random.default_rng(606308817).integers(0,12,(20000,12))
    for t in range(2):
        for g in p.GROUPS:
            trials=[p.load(Q/f'out/{t}_{g}{i:02d}.npz') for i in range(12)]
            prev=old['AB'[t]]
            flags=gate(prev,ref['AB'[t]],np.stack([d['main']for d in trials]),np.stack([d['start'][0] for d in trials]))
            group=[]
            for i,d in enumerate(trials):
                s=f'{g}{i:02d}'
                h,b,k,f=(p.ok(d[n]) for n in ('main','first','heavy','pair'))
                on=d['on']
                assert np.all(h==np.where(on,k,b))
                wrong=~p.ok(d['start'][0])
                row=np.r_[h.sum(1),wrong.sum(),(h[8]&wrong).sum()].astype(int).tolist()
                assert flags[i]==(counts.valid([row],counts.NEW) and counts.valid([p.ok(prev[i]).sum(1).tolist()],counts.OLD))
                if not flags[i]:failed.append((t,s,row))
                group.append(row)
                both &= 0<int(on.sum())<h.size
                risk.append(d['risk'].ravel());error.append(~b.ravel())
                events.append(d['usage'].sum(0))
                rows.append(dict(pool=t,id=s,main=h.sum(),first=b.sum(),heavy=k.sum(),pair=f.sum(),fields=row,
                     awake=on.sum(),expected=b.sum()+on.mean()*(k.sum()-b.sum()),early=(~b&on).sum(),
                     fix=(~b&h).sum(),harm=(b&~h).sum(),blind=p.ok(d['blind']).sum(),cue=h[[6,7,9]].sum(),
                     first19=d['start_on'].sum(),ok=flags[i]))
            if not counts.valid(group,counts.NEW) or not counts.valid(p.ok(prev).sum(2).tolist(),counts.OLD):groups.append((t,g))
    n=2560*168
    def stats(key):return np.array([r[key] for r in rows]).reshape(2,7,12)
    def vals(m):
        def get(x):return float(stats(x)[m].sum())
        out={k:get(k) for k in ('ok','first','main','pair','heavy','awake','expected','early','fix','harm','blind','cue','first19')}
        d=stats('main')[m].size*2560
        return dict(**out,n=d,opened=out['awake']/d,at_risk=out['early']/out['awake'],
                    at_rest=(d-out['first']-out['early'])/(d-out['awake']),accuracy=out['main']/d)
    def delta(key):
        x=(stats('main')-stats(key)).mean((0,1))/2560
        return dict(pp=x.mean()*100,interval=np.percentile(x[draws].mean(1)*100,[2.5,97.5]))
    a,b,z=vals(0),vals(1),vals(slice(None))
    dif={k:delta(k) for k in ('first','expected','heavy','pair')}
    u=auc(risk,error)
    cond=[u>=.70,z['at_risk']>=2*z['at_rest'] and all(v['at_risk']>v['at_rest'] for v in (a,b)),
          both and .05<=z['opened']<=.60,all(v['fix']>v['harm'] for v in (a,b)) and dif['first']['interval'][0]>0,
          dif['expected']['interval'][0]>0 and dif['heavy']['pp']>=-1. and z['opened']<=.6]
    record=dict(A=a,B=b,all=z,auc=u,difference=dif,failed=failed,groups=groups,conditions=list(map(bool,cond)),
            passed=not failed and not groups and all(cond),n_unique_passed=84-len({x[1] for x in failed}),
            intermediate=np.sum(events,0))
    print(json.dumps(record,default=p.convert,ensure_ascii=False,indent=1))
    for key,d in [('summary',record),('scores',rows)]:
        path=Q/f'{key}.json'
        if path.exists():assert p.read(path)==json.loads(json.dumps(d,default=p.convert))
        else:p.save(path,d)
if __name__=='__main__':main()
