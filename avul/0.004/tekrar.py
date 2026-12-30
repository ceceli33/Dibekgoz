"""AVUL 0.004 REV2 • kayıt kontrolü, 60 tur veya önceki sürümlerle birlikte eğitim."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
ADLAR = ("Görsel miktar", "İşitsel miktar", "Görsel → görsel", "Ses → ses",
         "Görsel → ses", "Ses → görsel", "Saklı çiftler", "Tek örnek",
         "Kural değişimi", "Yanıltıcı ilk örnek")

def oku(p):
    return json.loads(p.read_text(encoding="utf-8"))

def gerek(kosul, aciklama):
    if not kosul:
        raise RuntimeError(aciklama)

def denetle():
    for satir in (KOK/"MANIFEST.sha256").read_text().splitlines():
        beklenen, ad = satir.split("  ", 1)
        p = KOK/ad
        gerek(p.resolve().is_relative_to(KOK) and p.is_file() and not p.is_symlink(), ad)
        gerek(hashlib.sha256(p.read_bytes()).hexdigest() == beklenen, "Dosya farklı " + ad)
    kayit = oku(KOK/"kayit/turlar.json")
    sayim = oku(KOK/"kayit/sayim.json")
    gerek(set(kayit) == {f"{n:02}" for n in range(1,61)}, "60 kayıt bekleniyor")
    baraj = kayit["01"]["bulgu"]["baraj"]
    gerek(baraj == [90,90,90,90,80,80,85,80,85,80], "Beklenmeyen alan eşikleri")
    toplam = 0
    for no, havuz in enumerate("AB",51):
        r = kayit[str(no)]["bulgu"]
        for model in ("ana","eski","sabitkapi"):
            d = sayim[havuz][model]
            gerek(len(d)==12 and all(len(s)==10 and all(type(v)==int and 0<=v<=256 for v in s) for s in d), model)
            adet = list(map(sum,zip(*d)))
            oran = [100*v/3072 for v in adet]
            dogru = r["puan" if model=="ana" else model]
            gerek(all(math.isclose(x,y,abs_tol=1e-10) for x,y in zip(oran,dogru,strict=True)), "Puanlar uyuşmuyor")
            if model == "ana":
                alan = [100*v >= 3072*e for v,e in zip(adet,baraj)]
                gerek(adet==r["adet"] and alan==r["alan"], "Alan denetimi")
                gerek((all(alan) and sum(adet)*100>=30720*85)==r["gecis"], "Havuz denetimi")
                toplam += sum(adet)
        print("KAYIT",havuz,"REV2",round(r["ortalama"],4),"önceki",round(sum(r["eski"])/10,4),
              "sabit kapı",round(sum(r["sabitkapi"])/10,4),flush=True)
    gerek(toplam==kayit["60"]["bulgu"]["toplam_dogru"],"Doğru sayısı farklı")
    print("Arşiv kontrol edildi.",toplam,"/ 61440",flush=True)
    return sayim

def olc(yeni, sayim, birebir):
    import numpy as np
    beklenen = oku(KOK/"kayit/kararlar.json")
    fark = []
    for havuz in "AB":
        with np.load(yeni/f"sonuc/{havuz}.npz",allow_pickle=False) as z:
            gerek(set(z.files)==set(beklenen[havuz])|{"kapi"}, "Eksik kontrol")
            for ad,kod in beklenen[havuz].items():
                if hashlib.sha256(z[ad].tobytes()).hexdigest()!=kod:
                    fark.append(havuz+"/"+ad)
            for ad,adet in sayim[havuz].items():
                g = (z[ad][...,0]==z[ad][...,1]).sum(-1).tolist()
                if g!=adet:
                    fark.append(havuz+"/"+ad+" öğrenci sayımı")
    a,b = [oku(yeni/f"tur/{k}.json")["bulgu"] for k in [51,52]]
    sonuc = oku(yeni/"tur/60.json")["bulgu"]
    print("\nYENİ ÖLÇÜM                 A         B")
    for isim,x,y in zip(ADLAR,a["puan"],b["puan"],strict=True):
        print(f"{isim:<22} {x:8.2f}  {y:8.2f}")
    print("Ortalamalar",round(a["ortalama"],4),round(b["ortalama"],4))
    print(sonuc["toplam_dogru"],"/",sonuc["ana_karar"],"GEÇTİ" if sonuc["gecis"] else "GEÇEMEDİ")
    print("Yeni çıktılar",yeni)
    if fark:
        print("Yeniden hesaplanan sonuçların bir kısmı arşivden farklı.",len(fark),"uyuşmazlık",fark[:8])
        gerek(not birebir,"Birebir tekrar sağlanmadı")
    else:
        print("İki havuzda 706.560 ana ve kontrol kararı kayıtla birebir aynı.")

if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--hizli",action="store_true",help="Yalnızca açık kayıtların tutarlılığını kontrol et")
    g.add_argument("--tam",action="store_true",help="0.004 ve REV2'yi ham uyaranlardan eğit ve ölç")
    g.add_argument("--zincir",action="store_true",help="Önce 0.001–0.003 deneylerini de yeniden çalıştır")
    p.add_argument("--birebir",action="store_true",help="Yeni ve arşivlenmiş kararlar farklıysa hata ver")
    p.add_argument("--cikti",help="Yeni deney için henüz mevcut olmayan dizin")
    args = p.parse_args()
    gerek(__debug__,"Python -O kullanmayın")
    sayim = denetle()
    if args.tam or args.zincir:
        from kos import calistir
        olc(calistir(args.cikti,args.zincir),sayim,args.birebir)
    else:
        print("Yalnızca kayıt kontrolü yapıldı. Tekrar eğitim için --tam kullanın.")
