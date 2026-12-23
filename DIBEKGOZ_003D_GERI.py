"""003D'nin 003C ana panelinde kayıp denetimi. 001, 003, 003B, 003B_EK, 003C, 003D gerekir."""
import argparse
from pathlib import Path
import DIBEKGOZ_003C as eski
import DIBEKGOZ_003D as yeni
import DIBEKGOZ_001 as ilk


def adim(x,s):
    b,o=x["d"]["birey"],x["d"]["ortam"]
    c=x["cevre"]
    degisim=ilk.cek(o,"akim",100)<50
    simge=int(degisim)^c["ters"]^int(ilk.cek(c,"akim",100)<10)
    ilk.cek(c,"akim",2)
    yon,dayanak=yeni.karar(b,s,simge)
    o["su"]^=int(degisim)
    su=int(yon==o["su"])
    yeni.guncelle(s,yon,dayanak,su)
    b["iz"]=1+2*yon+su
    o["adim"]+=1
    o["enerji"]=min(12,o["enerji"]+(1 if su else -2))
    if o["enerji"]<=0:
        o["olum"]+=1
        o["enerji"]=12
    return su


def kos(d,t,p):
    a=eski.kur(d,t)
    b=eski.kur(d,t)
    s=yeni.aktar(d)["secici"]
    def tur():
        geri=eski.adim(a,"deneme")
        su=adim(b,s)
        if a["d"]["ortam"]["su"]!=b["d"]["ortam"]["su"] or a["yorum"]!=s["aday"][0][0] or a["d"]["ortam"]["enerji"]!=s["aday"][0][4]:
            raise AssertionError("003C veya dünya eşleşmedi")
        return geri,su
    for _ in range(600+(t*73)%800 if p=="degisken" else 1024):
        tur()
    v=[]
    for j in range(2):
        if j and p=="degisken":
            for _ in range((t*97)%500):
                tur()
        if p!="sabit":
            for z in (a,b):
                z["cevre"]["ters"]^=1
        oa,ob=a["d"]["ortam"],b["d"]["ortam"]
        ilk_a,ilk_b=oa["olum"],ob["olum"]
        sonuclar=[tur() for _ in range(1024)]
        v.append((oa["olum"]-ilk_a,ob["olum"]-ilk_b,sum(y for _,y in sonuclar[:256]),sum(y for _,y in sonuclar)))
    return v


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003C eşlenmiş dünya denetimi")
    p.add_argument("--kayit",type=Path)
    d=eski.oyun.basla(p.parse_args().kayit)
    for ad,bas in (("sabit",13000),("donus",14000),("degisken",15000)):
        r=[kos(d,t,ad) for t in range(bas,bas+64)]
        for j in (0,1):
            a,b,c,e=map(sum,zip(*(v[j] for v in r)))
            print(ad,j+1,"ölüm 003C / 003D",a,b,"003D su % 256 / 1024",round(100*c/16384,2),round(100*e/65536,2))
