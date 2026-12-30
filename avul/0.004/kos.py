"""Kaynak kodu ve sentetik verilerle bağımsız AVUL 0.004 REV2 deneyi."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent

def calistir(cikti=None, zincir=False):
    if not __debug__:
        raise RuntimeError("Denetimler için Python -O kullanmayın.")
    if cikti:
        kok = Path(cikti).resolve()
        kok.mkdir(parents=True, exist_ok=False)
    else:
        kok = Path(tempfile.mkdtemp(prefix="dibekgoz-004-"))
    print("Yeni çalışma dizini", kok, flush=True)
    ilk, yeni = kok / "av004", kok / "rev2"
    for yol, kaynak in [(ilk, "taban"), (yeni, "src")]:
        shutil.copytree(KOK / kaynak, yol / "src", ignore=shutil.ignore_patterns("__pycache__"))
        for klasor in ("veri", "kilit", "tur", "ara", "sonuc"):
            (yol / klasor).mkdir()
    for ad in ("PLAN.md", "on.sha256", "f.sha", "g.sha"):
        shutil.copyfile(KOK / ad, yeni / ad)
    ortam = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
                 OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
    ortam.pop("PYTHONPATH", None)
    def git(yol, betik, *arg):
        print("Çalışıyor", yol.name, betik, *arg, flush=True)
        env = ortam.copy()
        if yol == yeni:
            env["PYTHONPATH"] = os.pathsep.join([str(yeni / "src"), str(ilk / "src")])
        subprocess.run([sys.executable, "-Bu", betik, *arg], cwd=yol, env=env, check=True)

    # Ayrı saklanan 0.003 REV2 kolu. Hızlı sayım ve tam eğitim ayrı bildirilir.
    once = KOK.parent / "0.003"
    git(once, "tekrar.py", "--tam" if zincir else "--hizli")
    kayit = json.loads((once / "kayit/turlar.json").read_text(encoding="utf8"))
    assert all(kayit[t]["aday"]["sekiz"] for t in ("26", "27"))
    (yeni / "koruma.json").write_text(json.dumps(dict(alan=8, kip="egitim" if zincir else "sayim")))
    # Taban model önce kendi verileriyle eğitilir. Sonra REV2 ile aynı yeni soruları alır.
    git(ilk, "src/banka.py", "0")
    git(ilk, "src/baslangic.py", "egit")
    git(ilk, "src/banka.py", "1", "2", "3", "4", "5", "6")
    git(ilk, "src/baslangic.py", "olc")
    for betik in ("uret42", "oz42"):
        git(yeni, "src/" + betik + ".py", "0", "1", "2")
    for betik in ("ana42", "ortak42", "ad42", "dev42", "diger42", "prova42", "egit42", "lock42"):
        git(yeni, "src/" + betik + ".py")
    for betik in ("uret42", "oz42"):
        git(yeni, "src/" + betik + ".py", "3", "4", "5", "6")
    git(yeni, "src/son42.py")
    git(yeni, "src/bitir42.py")
    return yeni

if __name__ == "__main__":
    calistir(sys.argv[1] if len(sys.argv)>1 else None)
