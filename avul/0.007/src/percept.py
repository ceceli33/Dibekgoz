from setup7 import *
def data(k):
    return p.load(p.OUT/f'base/tam1/rev2/veri/b{k}.npz')
def old(k):
    bank=p.senses.bank(k)
    return (bank[...,0]/bank[...,1]).reshape(2,-1)
def teacher(m):
    src=old(0)
    return m['z'][deep.nearest(m['knots'],src.mean(0))]
def ridge(x,t,penalty):
    mu=x.mean(0,dtype='d');sd=x.std(0,dtype='d')+1.e-6
    a=(x-mu)/sd
    w=np.linalg.solve(a.T@a+np.eye(a.shape[1])*penalty,a.T@(t-t.mean()))
    return dict(mu=mu,sd=sd,w=w,intercept=t.mean())
def ridge_pred(z,x):
    return ((x-z['mu'])/z['sd'])@z['w']+z['intercept']
def feat(k,idx):
    return p.load(p.OUT/f'base/tam1/rev2/ara/f{k}.npz')['xy'[idx]]
