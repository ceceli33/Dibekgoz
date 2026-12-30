from tur import *
def run2(no,m,steps,s,n,k,view,lr=.003):
    rows=run(m,range(k),steps,s,n,'t'+str(no),lr,view)
    write(root/f't{no}.json',rows)
    evt(no,profile(rows,m))
def mid():
    from tani_sayi import decode,measures
    r=[]
    for v in ('temel','cift'):
        vals=np.mean([measures(bank_view(i,0,v)[16:],bank_view(i,1,v)[16:]) for i in range(12)],axis=0)
        r.append([v,vals])
    r.append(['ham',measures(*[decode(np.load(root/f'p{s}.npy'))[16:] for s in (0,1)])])
    evt(16,r)
    for no,v in ((17,'temel'),(18,'cift')):
        run2(no,['uzay','serbest3','baglanti'],1024,2,256,3,v)
    z={}
    for no in (17,18):
        rows=read(root/f't{no}.json')
        for model in ['uzay','serbest3','baglanti']:
            v=[q for q in rows if q['model']==model]
            z[str(no)+model]={k:np.mean([q[k] for q in v]) for k in ('ilk','yanlis','duzelen','bozulan','talep','son','hepsi','rast_beklenti','net_fayda')}
    evt(19,z)
    run2(20,['trafo'],1024,2,256,3,'temel')
if __name__=='__main__':mid()
