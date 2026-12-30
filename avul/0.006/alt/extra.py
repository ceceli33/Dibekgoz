from checkpoint import *
from count import auc
import json
def summary():
    confirm()
    y=p.read(D/'cost.json')
    rec=[];risks=[];neg=[];rand=[];wr=[];data=[];sub=[]
    for t in range(2):
        for s in p.JOBS:
            d=p.load(Q/f'out/{t}_{s}.npz')
            ok={k:p.ok(d[k]) for k in ('main','first','pair','heavy','distill','mix','mix_h','mix_g','init','init_h','init_g')}
            on=d['on']
            a,b,k=ok['first'],ok['main'],ok['heavy']
            assert np.all(d['which']==np.where(on,d['idx'],0))
            assert np.all(np.where(on,k,a)==b)
            choice=np.bincount(d['which'][on],minlength=3)
            risks.append(d['risk'].ravel());neg.append(d['mix_risk'].ravel());rand.append(d['init_risk'].ravel());wr.append(~a.ravel())
            res=dict(id=s,pool=t,**{j:v.sum() for j,v in ok.items()},opened=on.sum(),mix_open=d['mix_on'].sum(),keep=choice[0],pick_pair=choice[1],pick_distill=choice[2],fix=(~a&b).sum(),harm=(a&~b).sum(),first19=d['start_on'].sum())
            # Aynı açılmalar. Son seçicinin eylemlerini rasgele dağıt.
            res['choice_expected']=a[~on].sum()+np.dot(choice,[v[on].mean() for v in (a,ok['pair'],ok['distill'])])
            res['only_pair']=np.where(on,ok['pair'],a).sum()
            res['only_distill']=np.where(on,ok['distill'],a).sum()
            res['mix_same']=np.where((d['mix_risk'].ravel().argsort().argsort()>=a.size-on.sum()).reshape(on.shape),k,a).sum()
            rec.append(res)
            v,h,z=[y[s][l]for l in ('rev10','check','deep')]
            tot,allop,n,op=d['usage'].sum(0)
            data.append([[m,o,m*v,m*(v+h)+o*z,m*(v+z),m*(v+h+z)] for m,o in [(a.size,on.sum()),(256,d['start_on'].sum()),(n,op)]])
            sub.append(np.stack([l.sum(1) for l in (a,b,~a&b,a&~b,on,ok['pair'],k,ok['mix_h'],ok['mix_g'])],1))
    def stats(k):return np.array([r[k] for r in rec]).reshape(2,7,12)
    rng=np.random.default_rng(606308817).integers(0,12,size=(20000,12))
    def diff(k):
        delta=(stats('main')-stats(k)).mean((0,1))/25.60
        return [float(delta.mean()),*np.percentile(delta[rng].mean(1),[2.5,97.5])]
    out=dict(cost=np.sum(data,axis=0),fields=np.sum(sub,axis=0),totals={k:stats(k).sum() for k in rec[0] if k not in ('id','pool')},
    intervals={k:diff(k) for k in ('mix','mix_h','mix_g','init_h','init_g','choice_expected','only_pair','only_distill','heavy','pair','mix_same')},
    auc=[auc(v,wr) for v in [risks,neg,rand]],better=int(((stats('main')-stats('first')).sum(0)>0).sum()),worse=int(((stats('main')-stats('first')).sum(0)<0).sum()),minmax=[int(stats('opened').min()),int(stats('opened').max())])
    return out,rec
if __name__=='__main__':
    info,rows=summary();print(json.dumps(info,default=p.convert))
    if not (R/'extra.json').exists():p.save(R/'extra.json',dict(**info,rows=rows))
