"""003E · Gerçek ve sanal enerji. 001, 003D ve bu dosya. Python 3.10+.
Kişisel kayda yazmaz. Aynı dış akışta her yöntemin kendi gerçek enerjisi izlenir.
"""
import argparse
from pathlib import Path
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003D as d3

AD = ("003D","yakın","hızlı","sabırlı","sanal_hızlı","sanal_sabırlı","koşullu","maliyet","003C")
N = 64


def kur(d,t,karma):
    x = d3.aktar(d)
    o,b = x["d"]["ortam"],x["d"]["birey"]
    o.update(akim=(2000000 if karma else 400000)+t,enerji=12,olum=0)
    o["su"]=ilk.cek(o,"akim",2)
    b.update(akim=(4000000 if karma else 300000)+t,iz=0)
    x["cevre"]["akim"]=(3000000 if karma else 500000)+t
    x["anlam"]=t%2
    x["sira"]=[(t+(-1 if t%8>=4 else 1)*j)%4 for j in range(4)]
    x.update(bicim="003E-deney/1",enerjiler=[12]*len(AD),son=0)
    return x


def tercihler(s,e):
    # Gerçek enerji dışındaki girdiler yalnız geçmişe dayanır.
    k=s["tercih"]
    a=s["aday"]
    sanal=a[k][4]
    yakin=k
    if e[1]<=5 and sanal!=e[1]:
        yakin=min(range(len(a)),key=lambda i:(abs(a[i][4]-e[1]),a[i][3],i!=k))
    return (k,yakin,1 if e[2]<=5 else k,0 if e[3]<=5 else k,
            1 if sanal<=5 else k,0 if sanal<=5 else k,
            1 if e[6]<=5 and d3.AYAR[k][0]<=2 else k,
            (0 if a[0][3] <= a[1][3] else 1) if e[7]<=5 else k,0)


def adim(x,p):
    s,e=x["secici"],x["enerjiler"]
    k=s["tercih"]
    aday=s["aday"]
    sanal=aday[k][4]
    dusuk=e[0]<=5
    fark=sanal!=e[0]
    degisti=x["son"]!=k
    x["son"]=k
    tercih=tercihler(s,e)
    yorum=[a[0] for a in aday]
    o,b=x["d"]["ortam"],x["d"]["birey"]
    if p<0:
        _,_,su,dayanak,yon=d3.tur(x)
    else:
        # 003C'nin akış sırasını aynen izle.
        degisim=ilk.cek(o,"akim",100)<50
        simge=int(degisim)^x["anlam"]^int(ilk.cek(x["cevre"],"akim",100)<10)
        ilk.cek(x["cevre"],"akim",2)
        yon,dayanak=d3.karar(b,s,simge)
        o["su"] ^= int(degisim)
        su=int(yon==o["su"])
        d3.guncelle(s,yon,dayanak,su)
        b["iz"]=1+2*yon+su
        o["adim"]+=1
        o["enerji"]=min(12,o["enerji"]+(1 if su else -2))
        if o["enerji"]<=0:
            o["olum"]+=1
            o["enerji"]=12
        x["zaman"]+=1
    # Tek doğru yön varsayımı altında sonuç ve eylem önceki su tarafını tam verir.
    # Bu yüzden dayanak ve aday puanları ortaktır. Enerji ve ölüm ayrı yürütülür.
    sonuc=[]
    for i,j in enumerate(tercih):
        iyi=su if dayanak is None or yorum[j]==yorum[k] else 1-su
        e[i]=min(12,e[i]+(1 if iyi else -2))
        olum=int(e[i]<=0)
        if olum:
            e[i]=12
        sonuc.append((iyi,olum))
    if e[0]!=o["enerji"] or e[-1]!=aday[0][4]:
        raise AssertionError("Yeniden yürütme ayrıştı")
    oldu=sonuc[0][1]
    return sonuc,(degisti,degisti and fark,dusuk,dusuk and fark,oldu and fark,oldu and sanal>2)


def olc(x,p,r):
    for i in range(1024):
        v,tani=adim(x,p)
        for j,(iyi,olum) in enumerate(v):
            a=r[j]
            a[0]+=iyi
            a[1]+=olum
            if i<256:
                a[2]+=iyi
        for j,a in enumerate(tani):
            r[-1][j]+=a


def panel(d,bas,tip):
    karma=tip=="karma"
    r=[[[0,0,0] for _ in AD]+[[0]*6] for _ in range(4 if karma else 2)]
    for t in range(bas,bas+N):
        x=kur(d,t,karma)
        if karma:
            for j in x["sira"]:
                olc(x,-1,r[j])
        else:
            for _ in range(600+t*73%800 if tip=="degisken" else 1024):
                adim(x,0)
            for j in range(2):
                if j and tip=="degisken":
                    for _ in range(t*97%500):
                        adim(x,0)
                if tip!="sabit":
                    x["anlam"]^=1
                olc(x,0,r[j])
    print(bas,tip,"| ölüm ve su %",AD)
    for j,z in enumerate(r):
        print(d3.AD[j] if karma else j+1, *[f"{a[1]}/{100*a[0]/(1024*N):.2f}" for a in z[:-1]])
    if karma:
        print("Toplam",[(sum(z[i][1] for z in r),round(100*sum(z[i][0] for z in r)/(N*4096),3)) for i in range(len(AD))])
        print("Değişim, değişimde fark, düşük, düşükte fark, ölümde fark, ölümde sanal enerji>2",
              [sum(z[-1][i] for z in r) for i in range(6)])
    return r


def dene(d):
    ham=ilk.kodla(d)
    ana=[panel(d,t,"karma") for t in (21000,22000)]
    if [sum(z[0][1] for z in r) for r in ana]!=[199,178]:
        raise AssertionError("003D doğrulanamadı")
    eski=[panel(d,t,p) for t,p in ((13000,"sabit"),(14000,"donus"),(15000,"degisken"))]
    if [z[0][1] for r in eski for z in r]!=[3,4,13,8,17,15]:
        raise AssertionError("Geri dönüş paneli ayrıştı")
    ek=[panel(d,t,"karma") for t in (23000,24000)]
    for i,k in enumerate(AD):
        # Karma gruplarda ölüm azalmalı, su kaybı 0,25 yüzde puanını aşmamalı.
        iyi=all(sum(z[i][1]-z[0][1] for z in r)<0 and
                sum(z[i][0]-z[0][0] for z in r)>=-.0025*N*4096 for r in ana+ek)
        koru=all(z[i][0]>=.85*N*1024 and z[i][1]<=(6 if j==0 else 16)
                 and (j==0 or z[i][2]>=.8*N*256) for j,r in enumerate(eski) for z in r)
        print(k,"karma üstünlük",iyi,"eski dünya sınırları",koru)
    if ilk.kodla(d)!=ham:
        raise AssertionError("Başlangıç değişti")


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003E · Geçici enerji karşılaştırması")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 kaydı")
    p.add_argument("--ek",action="store_true",help="Yalnız son iki karşılaştırma grubunu çalıştır")
    a=p.parse_args()
    yol=a.kayit
    if yol:
        d=ilk.oku(yol)
    else:
        d=ilk.yeni()
        for _ in range(4096):
            ilk.adim(d)
    if a.ek:
        for bas in (25000,26000):
            panel(d,bas,"karma")
    else:
        dene(d)
