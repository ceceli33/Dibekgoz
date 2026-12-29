from egit10 import *
import akis10 as a
def test(d):
    parts=[]
    for i in range(8):
        p=weights(d,'akis10',i)
        rows=a.exam(p,field(i,i//4),63000000+(i//4)*100000+i*1000+800)
        parts.append(rows)
    return parts
if __name__=='__main__':
    r=test(sys.argv[1]);dump(sys.argv[2],r)
    print({k:round(float(np.mean([x[k] for x in r])),5) for k in r[0]})
