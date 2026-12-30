from pathlib import Path
import sys,os
ROOT=Path(__file__).resolve().parent
HOME=ROOT.parent
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
os.environ['AVUL_OUT']=str(HOME/'clean')
sys.path.insert(0,str(HOME/'project/avul/0.005/src'))
import pipeline as p,numpy as np
