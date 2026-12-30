"""Öğrenme olmadan üreteci, ikizleri ve baraj sınırlarını denetle."""
import hashlib
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
import world as w
import counts
from gate import gate

def digest(data):
    return hashlib.sha256(data).hexdigest()
def audit_families():
    tt=np.indices((12,12,12)).reshape(3,-1)+1
    matrix={}
    for i in range(3):
        a,b,c=tt[(i+1)%3],tt[(i+2)%3],tt[i]
        for u,x in enumerate([a+b,abs(a-b),np.minimum(a,b),np.maximum(a,b)]):
            for v,y in enumerate([x+c,abs(x-c),np.minimum(x,c),np.maximum(x,c)]):
                matrix[u,v,i]=y
                assert np.array_equal(y,w.F[:,w.ID[u,v,i]])
    fam=np.unique(np.stack(list(matrix.values())),axis=0)
    assert len(fam)==w.F.shape[1]
    assert set(w.SEALED)=={w.ID[u,v,i] for u,v,i in matrix if (u,v) in [(0,1),(1,0)]}
    assert not set(w.SEALED)&(set(w.TRAIN)|set(w.VALIDATE))
    sets=set()
    n=0
    for origin in (320619727,762819643):
        for t in range(2):
            for i in range(12):
                for f in range(11,21):
                    seed=origin+100000*t+1000*i+f
                    triples,out=w.core(np.random.default_rng(seed),128,f,True)
                    assert (triples>=1).all() and (triples<=12).all() and (out>=1).all() and (out<=12).all()
                    assert (out[:,0,-1]!=out[:,1,-1]).all()
                    sorted_abc=np.sort(triples,axis=-1)
                    assert ((sorted_abc[:,:-1]!=sorted_abc[:,[-1]]).any(axis=-1)).all()
                    ids=(triples-1)@np.array([144,12,1])
                    hit=w.F[ids]
                    for j in range(2):
                        wrong=hit[:,:-1]!=out[:,j,:-1,None]
                        possibles=wrong.sum(1)<=int(f>=19)
                        assert (possibles.sum(-1)==1).all()
                        truth=possibles.argmax(1)
                        assert set(truth)<=(set(w.SEALED) if f>12 else set(w.TRAIN))
                        assert np.array_equal(out[:,j,-1],hit[np.arange(len(out)),-1,truth])
                        if f>=19:
                            assert (wrong[np.arange(len(out)),0,truth]).all()
                            assert np.array_equal((~wrong[:,1:].any(1)),possibles)
                    sets.add(digest(np.c_[ids,out.reshape(len(ids),-1)].tobytes()))
                    n+=len(ids)*2
    assert len(sets)==480
    return dict(uc=slice_size(),sira=len(matrix),tekil=len(fam),sakli=len(w.SEALED),takim=len(sets),soru_konumu=n)
def slice_size(): return len(w.F)

def test_cutoffs():
    # Tam sayı sınırına eşit veya bir eksik. Diğer tüm alanları tam tut.
    ref=np.zeros((12,10,256,2),np.int8)
    main=ref.copy()
    first=np.zeros((12,256,2),np.int8)
    first[:,:,1]=1
    assert all(gate(ref,ref,main,first))
    for i,bar in enumerate(counts.OLD+counts.NEW):
        n=(bar*256+99)//100
        for delta in (0,-1):
            old=ref.copy()
            fresh=main.copy()
            target=old if i<10 else fresh
            target[0,i%10,n+delta:,1]=-1
            checks=gate(old,old.copy(),fresh,first)
            assert checks[0]==(delta==0) and all(checks[1:])
    # İlk hata yoksa düzeltme tanımlı değildir. Son başarı yine yüksek.
    first[0,:,1]=0
    assert not gate(ref,ref,main,first)[0]
    first[0,:5,1]=1
    main[0,8,0,1]=1
    assert gate(ref,ref,main,first)[0]
    main[0,8,1,1]=1
    assert not gate(ref,ref,main,first)[0]
    # Bir tek eski kararın değişmesi de geçişi engeller.
    main[:]=0
    changed=ref.copy()
    changed[0,0,0,1]=1
    assert not gate(changed,ref,main,first)[0]
    # Dört seçenek arasında eşit en yüksek kosinüs.
    y=np.array([[1.,0.]])
    assert w.score(y,np.repeat(y[:,None],4,axis=1),np.array([0]))[0,1]==-1
    # Bir yarı tüm tekil eşikleri sağlarken %85 ortalama koşulunda kalabilir.
    row=[(b*256+99)//100 for b in counts.NEW]+[100,100]
    assert not counts.valid([row],counts.NEW)
    row[0:3]=[256]*3
    assert counts.valid([row],counts.NEW)

if __name__=='__main__':
    if not __debug__:raise ValueError('Python -O kullanmayın.')
    test_cutoffs()
    print('Geçiş sınırları ve karşı örnekler doğrulandı.')
    print(audit_families())
