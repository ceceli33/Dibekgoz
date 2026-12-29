from kilit import check
from ikiz import *
def test():
    m=check()
    for p in m['sinav']:
        check()
        run(p,[m['aday']])
    check()
if __name__=='__main__':test()
