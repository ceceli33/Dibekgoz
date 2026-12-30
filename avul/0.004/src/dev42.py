from ad42 import *
def denetim(i):
    a=val(i)['ayar'];j,m=a[:2]
    q=oku('ara/q%d.npz'%i);p=deneme(j)
    return code(j,p,1),code(j,p,2),m,q
if __name__=='__main__':
    j,l,n=sirala()[:3]
    blok(21,[(j,'gate',0,2100),(l,'gate',0,2100),(n,'gate',0,2100),(j,'gate',1,2100),(j,'gate',2,2100)])
