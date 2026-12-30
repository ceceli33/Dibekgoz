from aday import *
def wrap(net,i,s,n,cost,askcost):
    out=[];use=[];views=[];delta=[]
    for g in range(1,9):
        x,z,ref,pos=pano(i,s,g,n)
        if g<8:
            a=net.infer(x,cost)
            q=net.grade(a,ref,pos)
            out.append(np.tile(q,(4,1)))
        else:
            x0=extra(x,1)
            a=net.infer(x0,cost)
            ask=a[3]>askcost
            first=net.grade(a,ref,pos)
            final=first.copy()
            if ask.any():
                use_x=extra(x[ask],3)
                chosen=net.infer(use_x,cost)
                final[ask]=net.grade(chosen,ref[ask],pos[ask])
            # Karardan sonra bağımsız karşılaştırma. İstenmeyen örnekler ölçüm içindir.
            cf=net.infer(extra(x,3),cost)
            full=net.grade(cf,ref,pos)
            assert np.array_equal(final,np.where(ask,full,first))
            out.append(np.stack([first,final,ask,full]))
            x=x0
        rate=a[2]
        use.append(rate.mean())
        cards=(x>0).sum(1)
        views.append(int(np.dot(cards,1+(net.k-1)*rate)))
        delta.append(int(cards.sum()))
    return np.stack(out),dict(oran=use,ilk_paket=views,ilk_kart=delta)
def score(a):
    err=(~a[:,7,0])
    return dict(alan=list(a[:,:7,0].mean((0,2)))+[np.mean((err&a[:,7,1]).sum(1)/np.maximum(err.sum(1),1))],
          istek=a[:,7,2].mean(),son=a[:,7,1].mean(),bozuk=(a[:,7,0]&~a[:,7,1]).mean())
def measure(t):
    net=Net(t,load('a'+keyof(t)),2)
    return [wrap(net,t[0],2,512,COST,v) for v in read(S/'20.json')['esikler']]
def choose():
    q=read(S/'20.json')
    a=q['aday']
    keys=q['esikler']
    rows=[];options=[]
    with ProcessPoolExecutor(4) as pool:
        for num,t in enumerate(a):
            v=list(pool.map(measure,[config(t,i) for i in range(4)]))
            d=[score(np.stack([j[k][0] for j in v])) for k in range(len(keys))]
            rows.append(dict(egri=d,oran=np.mean([j[0][1]['oran'] for j in v],axis=0)))
            ok=[k for k in range(len(keys)) if d[k]['alan'][7]>=.8]
            best=min(ok,key=lambda k:(d[k]['istek'],-d[k]['alan'][7])) if ok else max(range(len(d)),key=lambda k:d[k]['alan'][7])
            z=np.array(d[best]['alan'])
            margin=np.delete(z-L.limit,3).min()
            options.append((min(0.,margin),z[3],-t[1],num,best))
    evt(21,dict(kayit=rows,aday=a,esik=keys))
    sel=max(options,key=lambda x:x[:3])
    evt(22,dict(secim=a[sel[3]],esik=keys[sel[4]],sira=options,gelisim=rows[sel[3]]['egri'][sel[4]]))
def diagnostic(net,i,s,n=256):
    out=[]
    for tip in (0,10,11):
        x,z,ref,pos=pano(i,s,4,n,tip)
        ok,a=net.run(x,ref,pos,COST)
        # Sorguyu, seçenekleri, doğru konumu sabit tut, örnekleri başka sorudan getir.
        mix=x.copy()
        perm=np.random.default_rng([661,i,s,tip]).permutation(n)
        mix[:,:-2]=x[perm,:-2]
        ctrl,_=net.run(mix,ref,pos,COST)
        q=np.arange(n)[::-1]
        again,_=net.run(x[q],ref[q],pos[q],COST)
        assert np.array_equal(ok[q],again)
        rev,_=net.run(x,ref[:,::-1],3-pos,COST)
        assert np.array_equal(ok,rev)
        out.append(dict(puan=ok.mean(),ikisi=ok.reshape(-1,2).all(1).mean() if tip else None,karisik=ctrl.mean(),ayrinti=a[2].mean()))
    return out
def summary(records):
    return [{key:np.mean([r[j][key] for r in records]) for key in records[0][j] if records[0][j][key]!=None} for j in range(3)]
def devchecks():
    cfg=read(S/'22.json')['secim']
    results={}
    for s in [2,3]:
        z=[]
        for i in range(4):
            t=config(cfg,i)
            net=Net(t,load('a'+keyof(t)),s)
            z.append(diagnostic(net,i,s,512))
        results[s]=summary(z)
    evt(23,results)
def finalize(i):
    t=config(read(S/'22.json')['secim'],i)
    if i<4:
        a=load('a'+keyof(t))
    else:a=create(t,False)
    store(f'model{i:02}',a)
    model=Net(t,a,2)
    r,usage=wrap(model,i,2,256,COST,read(S/'22.json')['esik'])
    print('öğrenci',i,round(r[3,0].mean(),4),flush=True)
    return r,usage
def finalfit():
    with ProcessPoolExecutor(6) as pool:
        v=list(pool.map(finalize,[4,5,6,7,8,9,10,11,0,1,2,3]))
    a=np.stack([r[0] for r in v])
    evt(24,dict(gelisim=tekrar_say.say(a),okuma=np.mean([r[1]['oran'] for r in v],0)))
if __name__=='__main__':
    choose();devchecks();finalfit()
