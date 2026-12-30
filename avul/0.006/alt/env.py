import sys,os
from pathlib import Path
D=Path(__file__).resolve().parent
HOME=D.parent
sys.path.insert(0,str(HOME/'six'))
from base import p,np
import mind,deep,compose,relay
def net(s):
    b,a,l,k=p.blocks10(s)
    keep=set((0,*a,*k,*l['pair']))
    m=p.load(HOME/f'six/weights/{s}.npz')
    for v in m.values():v.setflags(write=False)
    return ({j:b[j] for j in keep},a,k,l['pair'],m)
