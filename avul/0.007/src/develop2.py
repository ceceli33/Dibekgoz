from setup7 import *
import shutil
def prep():
    data=[p.load(S/f'data2/{i}.npz') for i in range(84)]
    return {k:samples(np.stack([d[k] for d in data]))for k in data[0]}
def learn(folder):
    folder.mkdir()
    (folder/'steps').mkdir()
    shutil.copyfile(S/'data2/brain.npz',folder/'expert.npz')
    d=prep()
    r=np.random.default_rng(700327)
    u=d['u'].astype('d');meta=d['meta'].astype('d')
    w=rl.init(u[0],48,2,r);a=rl.init(meta[0].reshape(-1,33),20,2,r);mix={k:v.copy()for k,v in w.items()}
    np.savez(folder/'start.npz',**w);np.savez(folder/'accept_start.npz',**a)
    mem,am,mixm={},{},{}
    prev=None
    for j in range(100):
        old=signature(w);initial=signature(a)
        hit=d['hits'][j]
        win=hit.astype(float);on=d['on'][j]
        wt=(hit.sum(1)==1)*(0.4+0.6*on)
        # Doğru görüşle ilk karar çelişiyorsa gözlem hangisini destekliyor?
        label=np.stack([np.broadcast_to(d['first'][j,:,None],hit.shape),hit],-1)
        aw=(label.sum(-1)==1)*(0.4+0.6*on[:,None])
        bad=np.random.default_rng(710210+j).permutation(len(on))
        loss=[]
        for ix in np.array_split(r.permutation(len(on)),8):
            lr=.004*(1-.8*j/99)
            wloss=rl.update(w,u[j,ix],win[ix],wt[ix],mem,lr)
            mloss=rl.update(mix,u[j,ix],win[bad[ix]],wt[bad[ix]],mixm,lr)
            aloss=rl.update(a,meta[j,ix].reshape(-1,33),label[ix].reshape(-1,2).astype(float),aw[ix].ravel(),am,lr)
            loss.append([wloss,mloss,aloss])
        assert old!=signature(w) and initial!=signature(a)
        f=folder/f'steps/{j+1:03}.json'
        p.save(f,dict(step=j+1,count=len(on),weight=wt.sum(),loss=np.mean(loss,0),previous=prev,before=old,after=signature(w),prior_accept=initial,end_accept=signature(a),data=signature({k:q[j]for k,q in d.items()})))
        prev=p.sha(f)
        if (j+1)%10==0:print(j+1,np.mean(loss,0),prev[:12],flush=True)
    for name,z in [('router',w),('accept',a),('mix',mix)]:np.savez(folder/(name+'.npz'),**z)
if __name__=='__main__':learn(S/'prep_two')
