from checkpoint import *
import neuron as n,time
from functools import lru_cache
def controllers(sub='steps',prefix=''):
    out=[p.load(R/sub/(prefix+k+'.npz')) for k in 'gh']
    for m in out:
        for a in m.values():a.setflags(write=False)
    return out
@lru_cache(2)
def bank(t):
    base=1701+(int(R.name[1:])-1)*10+2*t
    return np.concatenate([np.load(Q/f'z{k}.npy') for k in [base,base+1]],axis=2)
def questions(t,i,f):
    return p.world.test(bank(t),f,p.read(Q/'seed.json')['seed']+100000*t+1000*i+f,256,True)
def stream(v,g,h,hist,tags,c,q,aux):
    panels=[];signals=[];trace=[];count=awake=total=seen=0
    for x,e,u in zip(hist.swapaxes(0,1),tags.swapaxes(0,1),aux.swapaxes(0,1)):
        panels.append(x);signals.append(e)
        z=np.ascontiguousarray(np.column_stack((x.reshape(len(u),-1),u)))
        names=z.view(np.dtype((np.void,z.dtype.itemsize*z.shape[1]))).ravel()
        _,idx,inv=np.unique(names,return_index=True,return_inverse=True)
        y,_,on,*_=n.act(v,g,h,x[idx],u[idx])
        trace.append(y[inv]);count+=len(idx);awake+=int(on.sum())
        total+=len(inv);seen+=int(on[inv].sum())
    return mind.context(np.stack(panels,1),np.stack(signals,1),c,q),[total,seen,count,awake],p.digest(np.stack(trace,1))
def job(task):
    t,i=task
    nets={j:net(f'{j}{i:02d}') for j in p.GROUPS}
    g,h=controllers()
    ctrl={'mix':controllers('control'),'init':controllers('steps','init_')}
    records={j:{} for j in nets}
    for f in range(11,21):
        d,ix=questions(t,i,f)
        for u in d:u.setflags(write=False)
        hist,e,c,q,opt,gold,aux=d
        assert np.array_equal(q[ix[::2]],q[ix[1::2]]) and np.array_equal(opt[ix[::2]],opt[ix[1::2]])
        assert np.all(gold[ix[::2]]!=gold[ix[1::2]])
        for j,v in nets.items():
            rec=records[j]
            def add(k,x):rec.setdefault(k,[]).append(x)
            def grade(y):return p.world.score(y,opt,gold)[ix]
            x,usage,trail=stream(v,g,h,hist,e,c,q,aux)
            y,a,on,risk,which,feat,prior=n.act(v,g,h,x,q)
            if f==19:
                cut=hist.copy();cut[:,:,-3:]=0
                start,_,opened,*_=n.act(v,g,h,mind.context(cut,e,c,q),q)
                add('start',grade(start));add('start_on',opened[ix])
            add('trail',trail);add('usage',usage)
            add('risk',risk[ix]);add('on',on[ix]);add('which',which[ix]);add('pred',y[ix])
            add('main',grade(y));add('first',grade(a))
            # Ana karar artık sabit. Kontrollerin adayları ana kararı etkileyemez.
            opts,meta=n.expand(v,x,q,a,feat,prior)
            full,idx=n.select(h,opts,meta)
            add('pair',grade(opts[:,1]));add('distill',grade(opts[:,2]))
            add('heavy',grade(full));add('idx',idx[ix])
            for name,(gc,hc) in ctrl.items():
                oc,rc=n.call(gc,feat)
                yc,ic=n.select(hc,opts,meta)
                add(name+'_on',oc[ix]);add(name+'_risk',rc[ix])
                add(name,grade(np.where(oc[:,None],yc,a)))
                add(name+'_h',grade(np.where(on[:,None],yc,a)))
                add(name+'_g',grade(np.where(oc[:,None],full,a)))
            np.testing.assert_array_equal(grade(y),grade(np.where(on[:,None],full,a)))
            np.testing.assert_array_equal(which,np.where(on,idx,0))
            np.testing.assert_array_equal(p.ok(p.world.score(y,opt[:,::-1],3-gold))[ix],p.ok(grade(y)))
            if f in (17,18,20):
                assert np.array_equal(hist[ix[::2]],hist[ix[1::2]])
                blank=n.act(v,g,h,mind.context(hist,e,c*0,q),q)[0]
                blind=grade(blank);assert np.all(blind[::2,1]==blind[1::2,1])
                add('blind',blind)
            if i==0:
                y2,a2,o2,*_=n.act(v,g,h,x[::-1],q[::-1])
                np.testing.assert_array_equal(on,o2[::-1]);np.testing.assert_array_equal(grade(y),grade(y2[::-1]))
                b,active,k,*_=v
                np.testing.assert_array_equal(a,p.single(b,active,k,d[:4]))
    for j,r in records.items():
        dest=Q/f'out/{t}_{j}{i:02d}.npz'
        np.savez_compressed(dest,**{key:np.stack(vals) for key,vals in r.items()})
    return (t,i)
def test():
    confirm()
    (Q/'out').mkdir()
    start=time.monotonic()
    with ProcessPoolExecutor(6) as ex:
        for job_id in ex.map(job,[(t,i) for t in range(2) for i in range(12)]):
            print('Bitti',job_id,round(time.monotonic()-start,1),flush=True)
    confirm()
    p.save(Q/'out.json',{f.name:p.sha(f) for f in (Q/'out').glob('*.npz')})
if __name__=='__main__':
    lock();banks(int(sys.argv[1]) if len(sys.argv)>1 else None);test()
