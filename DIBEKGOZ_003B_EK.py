"""003B ek · İki yönlü dünyanın simetrisini kullanarak değişen bağı izle.
001, 003 ve 003B ile aynı klasörde çalıştırılır. Kişisel dosya salt okunur.
"""
import argparse
import json
from pathlib import Path
import tempfile
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003 as oyun
import DIBEKGOZ_003B as ana


def kur(d,t,kol):
    x = ana.kur(d,t,kol)
    x.update(bicim="Dibekgoz-003B-ek/1", kanit=0, yorum=0)
    return x


def sec(b,isaret,yorum):
    # İki yön ve tek su varsayımı. Önceki yön, başarısızsa suyun karşı tarafıdır.
    if not b["iz"]:
        return ilk.cek(b,"akim",2),None
    yon,sonuc = divmod(b["iz"]-1,2)
    once = yon ^ (1-sonuc)
    return once ^ isaret ^ yorum,once


def tur(x):
    d,c = x["d"],x["cevre"]
    b,o = d["birey"],d["ortam"]
    degisim = ilk.cek(o,"akim",100)<50
    simge = int(degisim) ^ c["ters"] ^ int(ilk.cek(c,"akim",100)<10)
    rastgele = ilk.cek(c,"akim",2)
    if x["yontem"]=="karisik":
        simge = rastgele
    c["eski"] = simge
    yon,once = sec(b,simge,x["yorum"])
    o["su"] ^= int(degisim)
    su = int(yon==o["su"])
    # 003 tablosunu da güncelle, ek kolda karar için kullanılmaz.
    b["iz"] = oyun.baglam(b["iz"],simge,"birlikte")
    ilk.ogren(b,yon,su,"ogren")
    o["adim"] += 1
    o["enerji"] = min(12,o["enerji"]+(1 if su else -2))
    if o["enerji"]<=0:
        o["olum"] += 1
        o["enerji"] = 12
    if once is not None:
        simdi = yon ^ (1-su)
        oy = (once ^ simdi) ^ simge
        sinir = {"son":1,"iki":2,"uc":3,"erken":3,"karisik":2,"sinirsiz":10**9}[x["yontem"]]
        x["kanit"] = max(-sinir,min(sinir,x["kanit"]+(1 if oy else -1)))
        if x["kanit"] or x["yontem"]=="erken":
            yeni = int(x["kanit"]>0) if x["kanit"] else oy
            x["gecis"] += int(yeni != x["yorum"])
            x["yorum"] = yeni
    return su


def donem(x):
    o = x["d"]["ortam"]
    once = o["olum"]
    s = 0
    v = []
    for i in range(1,1025):
        s += tur(x)
        if i in ana.PENCERE:
            v.append(100*s/i)
    return v+[o["olum"]-once]


def kos(d,t,k,p):
    x = kur(d,t,k)
    for _ in range(600+(t*73)%800 if p=="degisken" else 1024):
        tur(x)
    olum = x["d"]["ortam"]["olum"]
    if p!="sabit":
        x["cevre"]["ters"] ^= 1
    a = donem(x)
    if p=="degisken":
        for _ in range((t*97)%500):
            tur(x)
    if p!="sabit":
        x["cevre"]["ters"] ^= 1
    b = donem(x)
    return a,b,100*oyun.donus(x,t)/1024,olum


def dene(d):
    with tempfile.TemporaryDirectory() as tmp:
        x = kur(d,111,"erken")
        for _ in range(512):
            tur(x)
        yol = Path(tmp)/"gecici.json"
        yol.write_bytes(ilk.kodla(x))
        y = json.loads(yol.read_bytes())
        for i in range(1024):
            if i==128:
                for z in (x,y):
                    z["cevre"]["ters"] ^= 1
            if tur(x)!=tur(y) or x!=y:
                raise AssertionError("Devam ayrıştı")
    print("Geçici devam geçti.")
    for k in ("iki","uc","son","sinirsiz","karisik","erken"):
        ok = True
        for p,bas in (("sabit",5000),("donus",6000),("degisken",7000)):
            if k=="erken":
                bas += 3000  # Sonradan eklenen keşif kolu, ayrı akışlar
            r = [kos(d,t,k,p) for t in range(bas,bas+64)]
            geri = sum(x[2] for x in r)/64
            ok &= geri>=85.95
            print(k,p,"001 dönüş",round(geri,2),"alışma ölümü",sum(x[3] for x in r))
            for j in (0,1):
                v = [sum(x[j][i] for x in r)/64 for i in range(5)]
                print("  su %",*(f"{s:.2f}" for s in v[:4]),"ölüm",int(v[-1]*64))
                ok &= v[3]>=85 and (v[4]<=.10 if p=="sabit" else v[2]>=80 and v[4]<=.25)
        print(k,"GEÇTİ" if ok else "GEÇMEDİ")


if __name__=="__main__":
    p = argparse.ArgumentParser(description="003B ek · Geçici deney")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    dene(oyun.basla(p.parse_args().kayit))
