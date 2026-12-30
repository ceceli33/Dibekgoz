from tani42 import *
from dev42 import denetim
def rapor():
    i=val(31)['kazanan']
    j,m,kind,st=val(i)['ayar']
    seed=72300
    v,b,m,q=denetim(i)
    main=oku('sonuc/d%d.npz'%i)['ana']
    assert np.array_equal(main,eval10(v,b,q,m,seed))
    d=yan(v,b,q,m,seed)
    np.savez('sonuc/tani.npz',**d)
    rec(32,'Geliştirmede sorguyu ve örneği gizleme',**sor(d))
    rec(33,'Eşit uzunlukta üç geçmişte 2–5. gözlemler',**aki(d))
    rec(34,'Bir gösterim ve saklı çifti birleştirme',puan=oran(d['tek_sakli']))
    dy={k:z[None] for k,z in d.items()};dy['ana']=main[None]
    rec(35,'Yanıltma ve yeni kuralda ilk karardan dönüş',k9=durum(dy,9),k10=durum(dy,10))
    for u in (26,27,28):
        vu,bu,_,qu=denetim(u)
        y,z=pass2(vu,bu,qu,seed)
        assert np.array_equal(z,oku('sonuc/d%d.npz'%u)['ana'])
        np.savez('sonuc/iki%d.npz'%u,ilk=y,son=z)
        rec(u+10,'Yeni bilgi olmadan iki geçişli akran model',aday=u,**fark(y[2:],z[2:]))
    trained=deneme(j); x,y=dunya42.train(code(j,trained,0),7201,kind)
    fixed=ogren42.fit(x,y,'fixed',7202,st)
    ctrl=eval10(v,b,fixed,'fixed',seed)
    np.savez('ara/fixed.npz',**fixed)
    rec(39,'Aynı eğitimle sabit kapı kontrolü',sabit=oran(ctrl),ogrenilen=oran(main))
    p=fit(j,True)
    shuffled=np.r_[olc(code(j,p,1)),olc(code(j,p,2))]
    rec(40,'Senkron gözlem sıraları karışık kontrol',karisik=shuffled,gercek=val(6+j)['puan'])
    h=dogru(main[2:])
    rec(41,'Geliştirmede ikizlerin ikisi de doğru',oran=100*(h[:,::2]&h[:,1::2]).mean(1),kapi=d['kapi'])
    # Tekrarlanabilirlik ve salt karar kontrolleri
    r=np.random.default_rng(239)
    for k in range(3,11):
        xx,c,t,_=ortam.test(v,k,seed+k)
        idx=r.permutation(len(xx))
        blind=ogren42.predict(q,xx[idx],m)[idx.argsort()]
        assert np.array_equal(ortam.score(blind,c,t),main[k-1])
    rec(42,'Soru satırlarının rastgele sıralanması',adet=2048,fark=0)
    for k in range(3,11):
        xx,c,t,_=ortam.test(v,k,seed+k)
        blind=ogren42.predict(q,xx,m)
        for _ in range(5):
            idx=r.permutation(4)
            y=ortam.score(blind,c[:,idx],idx.argsort()[t])
            assert (dogru(y)==dogru(main[k-1])).all()
    rec(43,'Şıkların karıştırılması',adet=10240,fark=0)
    old=ilk_model(0,1,seed)
    assert (old[...,0]==main[...,0]).all()
    rec(44,'Dondurulmuş önceki mimari aynı geliştirme soruları',eski=oran(old),yeni=oran(main))
    import tek42
    rec(45,'Saklı çiftlerin tüm eğitim türlerinde sayımı',denetim=tek42.check())
if __name__=='__main__':rapor()
