from dev42 import *
def pick():return sec(range(16,31))
if __name__=='__main__':
    j,l,n=sirala()[:3]
    blok(26,[(j,'review',0,2400),(l,'review',0,2400),(j,'review',1,2400),(j,'gate',0,4200),(j,'gate',1,4200)])
    i=pick();print(i,val(i))
    rec(31,'Önceden belirlenen kuralla model seçimi',adaylar=list(range(16,31)),kazanan=i,**val(i))
