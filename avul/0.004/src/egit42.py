from tani42 import *
def yukle(i):return {k:oku('kilit/%s%02d.npz'%(k,i)) for k in ('gate','fixed','review')}
def egit(i,save=True):
    j,m,kind,st=val(31)['ayar']
    assert m=='gate'
    p=oku('kilit/ortak.npz')
    x,y=dunya42.train(code(j,p,0),128880+i,kind)
    models={}
    for method in ('gate','fixed','review'):
        q=ogren42.fit(x,y,method,188290+i,st if method!='review' else 2400)
        if save:np.savez('kilit/%s%02d.npz'%(method,i),**q)
        models[method]=q
    if save:return [i,*(h('kilit/%s%02d.npz'%(k,i)) for k in models)]
    return models
if __name__=='__main__':
    j=val(31)['ayar'][0]
    p=fit(j)
    q=deneme(j)
    assert all(np.array_equal(v,q[k]) for k,v in p.items())
    np.savez('kilit/ortak.npz',**p)
    with ProcessPoolExecutor(5) as pool:
        jobs=[pool.submit(egit,i) for i in range(12)]
        for k in range(3):
            rows=[f.result() for f in jobs[k*4:k*4+4]]
            rec(46+k,'Her başlangıçta ana ağ, sabit kapı ve ikinci geçiş eğitimi',imzalar=rows)
    assert len(set(h('kilit/gate%02d.npz'%i) for i in range(12)))==12
    a=yukle(0);b=egit(0,False)
    assert all(np.array_equal(t,b[k][s]) for k,u in a.items() for s,t in u.items())
    rec(49,'Tekrarlı eğitim ve 12 ayrı başlangıç',ortak_ayni=True,tum_gruplar_birebir=3)
