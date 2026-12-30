"""Eğitim bankasındaki iki eş duyunun vekil hedefi. Sıra, sayı etiketi ve sınav yok."""
from percept import *
import auditory
def learn(dst):
    dst.mkdir()
    m=p.load(S/'data1/brain.npz')
    np.savez(dst/'expert.npz',**m)
    t=teacher(m)
    rnd=np.random.default_rng(777028)
    fit,check=np.split(rnd.permutation(len(t)),[len(t)*4//5])
    pred=[];audit=[]
    for i in [0,1]:
        x=feat(0,i)
        # Eğitim gözlemlerinde seçilen düzenleme
        grid=(.005,.05,.5,5.,50.,500.)
        mu=x[fit].mean(0,dtype='d');sd=x[fit].std(0,dtype='d')+1.e-6
        a=(x[fit]-mu)/sd
        yy=t[fit];center=yy.mean()
        cov=a.T@a;rhs=a.T@(yy-center)
        vals=[]
        for l in grid:
            w=np.linalg.solve(cov+np.eye(len(cov))*l,rhs)
            vals.append(((x[check]-mu)/sd)@w+center)
        costs=np.square(np.array(vals)-t[check]).mean(1)
        idx=costs.argmin()
        pred.append(vals[idx]);audit.append((grid[idx],costs.tolist()))
        np.savez(dst/f'ridge{i}.npz',**ridge(x,t,grid[idx]))
    audio=data(0)['a']
    e=auditory.fit(audio[fit],t[fit])
    b=auditory.predict(e,audio[check])
    delta=b-pred[1]
    alpha=np.clip((t[check]-pred[1])@delta/(delta@delta),0.,1.)
    np.savez(dst/'blend.npz',alpha=alpha,loss=np.array([v[1]for v in audit]))
    print(audit,alpha,flush=True)
    e=auditory.fit(audio,t)
    np.savez(dst/'ear.npz',**e)
if __name__=='__main__':learn(S/'aux2')
