from pathlib import Path
import sys,os
S=Path(__file__).resolve().parent
HOME=S.parent
sys.path.insert(0,str(HOME/'alt'))
from env import net,p,np,mind,compose,deep
import neuron as n,revlearn as rl
from fit import signature
import json
from concurrent.futures import ProcessPoolExecutor
def gh():
    return [p.load(HOME/f'alt/R1/steps/{k}.npz') for k in ('g','h')]
def stage(number):
    return S/f'R{number}'
def samples(a):
    return a.reshape(84,100,64,*a.shape[2:]).swapaxes(0,1).reshape(100,5376,*a.shape[2:])
