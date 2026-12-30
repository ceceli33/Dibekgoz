"""İki bağımsız eşlemeyi birlikte uygulama soruları. Yalnız ortam üreteci."""
from itertools import permutations
from operator import index
import numpy as np

# Dört öğeli tek çevrimler. Her biri iki farklı örnekle tekil olarak belirlenir.
_C = np.array([q for q in permutations(range(4))
               if all(q[q[j]] != j for j in range(4))],dtype=np.int64)
_S = _C[[4,0,3,5,2,1]]
_DELTAS = ((0,1,2),(3,),(3,),(3,),(4,),(5,))

def _ornek(r, x, sabit, rules, renk):
    # Sorgunun bir özelliğini başka bir bağlamda ve bir çeldiriciyle göster.
    keys = np.column_stack((x, (x+r.integers(1,4,len(x)))%4))
    keys = np.where(r.integers(2,size=(len(x),1)), keys, keys[:,::-1])
    values = np.take_along_axis(rules, keys, axis=1)
    fixed = (sabit[:,None]+r.integers(1,4,keys.shape))%4
    pair = np.stack((keys, values),axis=2)
    return (4*pair+fixed[:,:,None] if renk else 4*fixed[:,:,None]+pair).reshape(len(x),4)

def bilesim(r,n,split):
    """Dört örnek çifti ve bir sorgu. Kartlar 4 × renk + biçim."""
    n,split = index(n),index(split)
    if n<0 or split not in range(6):
        raise ValueError('Geçersiz soru sayısı veya bölüm.')
    options = np.array([(j,(j+d)%6) for d in _DELTAS[split] for j in range(6)], dtype=np.int64)
    ids = r.permutation(len(options))[np.arange(n)%len(options)]
    a,b = options[r.permutation(ids)].T
    color,shape = _C[a],_S[b]
    query = r.integers(0,16,size=n)
    c,s = divmod(query,4)
    ctx = np.full((n,12),-1,dtype=np.int64)
    ctx[:,3:7] = _ornek(r,c,s,color,True)
    ctx[:,7:11] = _ornek(r,s,c,shape,False)
    ctx[:,11] = query
    i = np.arange(n)
    return ctx,4*color[i,c]+shape[i,s]
