from odak import *
COST=.1
def prepare():
    v=[]
    for no in [14,15,18,19]:
        for d in read(S/f'{no}.json'):
            v.append((d['gelisim'][3],d['esalan'][0],d['t'],no))
    # Birinci geliştirmede hem normal hem eşit alan başarısı. Az paket kullanan yolu da tut.
    finalists=[]
    for k in [5,21]:
        top=sorted([a for a in v if a[2][1]==k],key=lambda a:-(a[0]+a[1]))[:1 if k==5 else 2]
        finalists.extend([a[2] for a in top])
    # Birinci geliştirmede %82'yi geçen istek ayarları. %80 nihai barajı değişmez.
    r=read(S/'17.json')
    costs=[c for c,score in zip(r['tutar'][1:],r['egri'][1:]) if score[1]>=.82]
    assert costs and len(finalists)==3
    assert all(t[4]==6200 for t in finalists)
    evt(20,dict(sira=v,aday=finalists,esikler=costs,okuma=COST))
def config(t,i):return [i,*t[1:]]
def candidate(t):
    if t[0]==0:
        a=load(keyof(t))
        par=alternative(t,a[:2],a[2:])
    else:par=create(t,False)
    store('a'+keyof(t),par)
    print('hazır',t,flush=True)
def prepdev():
    pool0=read(S/'20.json')['aday']
    with ProcessPoolExecutor(6) as pool:
        list(pool.map(candidate,[config(t,i) for i in [1,2,3,0] for t in pool0]))
if __name__=='__main__':prepare();prepdev()
