# Dibekgoz 006B · Ders 4I · kısa başlatıcı. Çalışma zamanı: T4 GPU.
KIP = "pilot"        # "pilot": varsayılan kısa koşu · "prova": yalnız ön kontrol · "dogrulama": yeni akış ve dünyalarla uzun koşu
EK_KOLLAR = ""       # isteğe bağlı, virgülle: L,K,KR,KT,KY,K2,K2E,K16,KC,SK,SM,HK

import hashlib, os, runpy
from pathlib import Path
from google.colab import drive
drive.mount("/content/drive")
ana = Path("/content/drive/MyDrive/Dibekgoz/006B/Ders4I_Teslim/Dibekgoz_006B_Ders4I_T4.py")
beklenen = "f4199144b1818a6b403f0047fab5c536e987ecdbaac1027b1655dcedf7e74002"
if not ana.is_file():
    raise SystemExit(f"DURDU · {ana} bulunamadı. Ders4I_Teslim klasörü bu Google hesabında olmalı.")
ham = ana.read_bytes()
if hashlib.sha256(ham).hexdigest() != beklenen:
    raise SystemExit("DURDU · Ana dosya bu başlatıcının beklediği sürüm değil. Çalıştırılmadı.")
yerel = Path("/content") / ana.name
yerel.write_bytes(ham)
os.environ.update(DIBEKGOZ_4I_KIP=KIP, DIBEKGOZ_4I_EK=EK_KOLLAR)
_ = runpy.run_path(str(yerel), run_name="__main__")
