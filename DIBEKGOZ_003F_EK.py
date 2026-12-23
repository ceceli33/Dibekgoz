"""003F ek · Aynı üç seçenek, çevre ayrımı açık veya kapalı. Geçici deney."""
import argparse
from pathlib import Path
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003F as f

# 003D, sabırlı ve hızlı. Eşit maliyette 003D öncelikli.
def kos(d,t,tip):
    karma=tip=="karma"
    x=f.kur(d,t,karma)
    maliyet=[[0,0,0] for _ in range(3)]
    enerji=[12,12,12]
    sonuc=[]
    def adim():
        sinif=f.yorumla(x["izlem"])[1]
        kollar=(0,1+sinif)
        tercih=[0]+[min(range(3),key=maliyet[j].__getitem__) for j in kollar]
        r,_=f.tur(x,tip)
        # Her iki kolda aynı puanlama, aynı bilgi bütçesi ve aynı adaylar.
        for j in kollar:
            for i in range(3):
                su,olum=r[i]
                maliyet[j][i]=(255*maliyet[j][i]+128)//256 + 256*(1-su+12*olum)
        v=[]
        for j,k in enumerate(tercih):
            iyi=r[k][0]
            e=min(12,enerji[j]+(1 if iyi else -2))
            enerji[j]=e if e>0 else 12
            v.append((iyi,int(e<=0)))
        if v[0]!=r[0]:
            raise AssertionError("003D ayrıştı")
        return v
    if not karma:
        for _ in range(600+t*73%800 if tip=="degisken" else 1024):
            adim()
    for j in range(4 if karma else 2):
        if not karma:
            if j and tip=="degisken":
                for _ in range((t*97)%500):
                    adim()
            if tip!="sabit":
                x["anlam"]^=1
        z=[[0,0,0] for _ in range(3)]
        for u in range(1024):
            for i,(su,olum) in enumerate(adim()):
                z[i][0]+=su
                z[i][1]+=olum
                z[i][2]+=su if u<256 else 0
        sonuc.append(z)
    return sonuc


def panel(d,bas,tip):
    r=[kos(d,t,tip) for t in range(bas,bas+64)]
    print(bas,tip,"003D | tek puan tablosu | çevreye göre iki puan tablosu")
    if tip=="karma":
        z=[[sum(v[j][i][k] for v in r for j in range(4)) for k in range(2)] for i in range(3)]
        print([(a,round(a*100/262144,3),b) for a,b in z])
    else:
        for j in range(2):
            z=[[sum(v[j][i][k] for v in r) for k in range(3)] for i in range(3)]
            print([(round(a*100/65536,2),b,round(c*100/16384,2)) for a,b,c in z])


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003F ek · Geçici deney")
    p.add_argument("--kayit",type=Path)
    p.add_argument("--grup",choices=["eski","yeni","ek","tumu"],default="tumu")
    a=p.parse_args()
    if a.kayit:
        d=ilk.oku(a.kayit)
    else:
        d=ilk.yeni()
        for _ in range(4096):
            ilk.adim(d)
    for g in (("eski","yeni","ek") if a.grup=="tumu" else (a.grup,)):
        if g=="eski":
            for t,k in ((13000,"sabit"),(14000,"donus"),(15000,"degisken")):
                panel(d,t,k)
        else:
            for t in ((34000,35000) if g=="yeni" else (36000,37000)):
                panel(d,t,"karma")
