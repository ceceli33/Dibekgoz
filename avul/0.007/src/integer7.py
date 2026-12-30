"""Yalnız dış değerlendirme. Özgün sayı ile gürültülü doğru kaydın merkezini ayırır."""
from setup7 import *
def results():
    d=S/'transfer'
    m=p.load(d/'model.npz')
    res=[]
    for t in (0,1):
        db=np.concatenate([np.load(d/f'z{i+2*t}.npy')for i in [3801,3802]],axis=2)
        raw=p.load(d/f'pool{t}.npz')
        target=raw['opts'][np.arange(len(raw['gold'])),raw['gold']]
        lookup={}
        for i in range(db.shape[1]):
            for a in db[:,i].reshape(-1,2):lookup.setdefault(a.tobytes(),set()).add(i)
        numbers=[]
        for a in target:
            choices=lookup[a.tobytes()]
            assert len(choices)==1
            numbers.append(min(choices))
        r={}
        for kind in ['main','swap','scramble']:
            h=raw[kind]
            sel=p.ok(p.world.score(h,raw['opts'],raw['gold']))
            response=n.pos(h,m['knots'])
            centers=n.pos(target,m['knots'])
            actual=response==numbers
            r[kind]=dict(n=len(numbers),options=sel.sum(),center=(response==centers).sum(),integer=actual.sum(),correct_choice_wrong_integer=(sel&~actual).sum(),correct_integer_wrong_choice=(~sel&actual).sum(),center_drift=(centers!=numbers).sum(),by_shape=[actual[raw['group']==v].sum()for v in [0,1]])
        res.append(r)
    return res
if __name__=='__main__':print(json.dumps(results(),default=p.convert))
