"""Ders 4K açık sonuç denetimi. Yalnız Python standart kitaplığı."""
import csv
import hashlib
import math
from pathlib import Path

root = Path(__file__).resolve().parent

def rows(name):
    with (root / name).open(encoding="utf-8") as stream:
        return list(csv.reader(stream, delimiter=";"))[1:]

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

for line in (root / "SHA256SUMS.txt").read_text().splitlines():
    digest, name = line.split("  ")
    check(hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name)
for k, count in zip("ABC", (570, 240, 480)):
    data = {}
    for env, arm, metric, x, y, avg in rows(k + "_akis.csv"):
        check(math.isclose((float(x)+float(y))/2, float(avg), abs_tol=1e-8, rel_tol=0), (env, arm, metric))
        data[env, arm, metric] = (float(x), float(y))
    check(len(data) == count, k)
b = rows("B_kararlar.csv")
check(len(b) == 4 and all(r[3] == "geri al" for r in b), "B")
for stream, step in (("1","256"), ("2","352")):
    log = [r for r in rows("C_kararlar.csv") if r[1] == stream]
    check([r[2] for r in log if r[3] == "geri dön"] == [step], stream)
    after = [r[3] for r in log if int(r[2]) > int(step)]
    check(after and set(after) == {"bekle"}, stream)
for env in "ABCD":
    check(data[env,"OZ/yavast2","yasam"] == data[env,"OZ/yavas576","yasam"], env)
print("4K A/B/C doğrulandı. B kalıcı temsil 0/4. C yeniden uyanma 0/2.")
