from lab import *
def first():
    for f in [p0,p2]:
        for l in (f/'MANIFEST.sha256').read_text().splitlines():
            h,q=l.split('  ',1)
            assert sha(f/q)==h
    evt(1,{'temel':sha(p0/'MANIFEST.sha256'),'ikinci':sha(p2/'MANIFEST.sha256'),'ana':read(p0/'yerel/karar.json')['ortak']})
    past=set(duyu.past())
    size=len(past)
    table=[]
    for j in range(4):
        codes=np.load(root/f'p{j}.npy')
        items=set(map(bytes,codes.reshape(-1,28)))
        assert len(items)==codes.size//28 and items.isdisjoint(past)
        past.update(items)
        table.append([j,len(items),sha(root/f'p{j}.npy')])
    evt(2,{'eski':size,'yeni':table})
    v=[]
    for i in range(12):
        a=unit(bank(i,0).mean(1));b=bank(i,1)
        y=[]
        for lo,hi in [(0,16),(16,24)]:
            s=(b[lo:hi]@a[lo:hi].T).argmax(2)
            y.append(float((s==np.arange(hi-lo)[:,None]).mean()))
        v.append(y)
    evt(3,{'temsil_probu':['kart16','adet8'],'deger':np.mean(v,0),'ogrenci':v})
    count=[]
    for area in range(1,9):
        x,z,r,pos=dataset(0,1,2048,area)
        assert set(pos)==set(range(4)) and np.isfinite(x).all()
        count.append(np.bincount(pos,minlength=4))
    evt(4,{'secenek_sayilari':count,'kodlayici':'28B','egitimde_sik':False})
    rows=read(root/'taban.json')
    evt(5,{m:np.mean([v['alan'] for v in rows if v['model']==m],0) for m in ['son','ortalama','onceki']})
if __name__=='__main__':first()
