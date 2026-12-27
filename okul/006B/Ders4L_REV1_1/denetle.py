"""Dibekgoz 4L REV1.1 toplu tabloları. Python 3.9+, ek paket gerekmez."""
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(cond, key):
    if not cond:
        raise ValueError(f"Uyuşmazlık: {key}")


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src, delimiter=";"))


def integrity():
    entries = (ROOT / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
    names = set()
    for item in entries:
        digest, name = item.split("  ")
        check(name == Path(name).name and name not in names, "liste")
        names.add(name)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    check(names == {"README.md", "sonuclar.json", "acik_ozet.csv", "maliyet.csv",
                    "esli_istatistik.csv", "akis_becerileri.csv", "dogrula.py", "denetle.py"},
          "dosya kümesi")


def intervals(data):
    # 4L'nin iki akışa eşit ağırlık veren tarihsel hesap yöntemi.
    detail = defaultdict(dict)
    for row in rows("esli_istatistik.csv"):
        key = row["iddia"], row["karsilastirma"]
        flow = int(row["akis"])
        check(flow not in detail[key], key)
        detail[key][flow] = (int(row["n"]), float(row["ortalama_log_fark"]),
                             float(row["ornek_varyansi"]))
    summary = rows("acik_ozet.csv")
    table = {(r["iddia"], r["karsilastirma"]): r for r in summary}
    check(len(table) == len(summary) == 35 and len(detail) == 18, "satır sayısı")
    z = statistics.NormalDist().inv_cdf(1 - .025 / 9)
    for (claim, label), row in table.items():
        h = data["hukumler"][claim]
        check(h["hukum"] == row["hukum"], claim)
        x = h["sayi"]
        if label.startswith("beceri · "):
            x = x["beceri"][label.split(" · ")[1]]
        else:
            x = x[label]
        check(x["n"] == int(row["n"]), label)
        for col, val in zip(("ortalama", "alt", "ust", "akis_1", "akis_2"),
                            (x["m"], *x["aralik"], *x["akis"])):
            check(abs(float(row[col]) - val) < 5.01e-7, (label, col))
    for (claim, label), streams in detail.items():
        check(set(streams) == {1, 2}, label)
        group = list(streams.values())
        check(all(n > 1 and v >= 0 for n, _, v in group), label)
        m = statistics.mean(x[1] for x in group)
        var = sum(v / n for n, _, v in group) / 4
        if claim == "L9" or (claim == "L4" and not label.endswith("_0")):
            var += .063**2 / 2
        margin = z * math.sqrt(var)
        x = data["hukumler"][claim]["sayi"][label]
        check(x["n"] == sum(a[0] for a in group), label)
        for k in (1, 2):
            check(abs(streams[k][1] - x["akis"][k-1]) < 1e-8, label)
        for a, b in zip((m, m-margin, m+margin), (x["m"], *x["aralik"])):
            check(abs(a-b) < 1e-8, (claim, label))
    print("35 özet satırı ve 18 eşli log yaşam aralığı tutarlı.")


def skills_and_cost(data):
    rows_b = rows("akis_becerileri.csv")
    arms = set(data["canli"]["tumu"])
    check(len(rows_b) == 14, "beceri satırları")
    for arm in sorted(arms):
        pair = [r for r in rows_b if r["kol"] == arm]
        check({r["akis"] for r in pair} == {"1", "2"}, arm)
        for row in pair:
            n = int(row["n"])
            check(len(row) == 14 and n == 3584, arm)
            check(all(0 <= int(x) <= n for x in list(row.values())[3:]), arm)
        if arm in ("OZ", "BASIT", "BEKLE"):
            print(arm, "demir kazma", sum(int(r["demir_kazma"]) for r in pair), "/ 7168")
    groups = defaultdict(dict)
    sums = {}
    for row in rows("maliyet.csv"):
        n = int(row["gecis"])
        check(n >= 0, "negatif maliyet")
        if row["kapsam"] == "iç bütçe":
            key, field = row["kalem"].split(" · ")
            check(field not in groups[key], key)
            groups[key][field] = n
        else:
            sums[row["kapsam"]] = n
    check(len(groups) == 12, "maliyet kolları")
    for key, s in groups.items():
        flow, arm = key.split(" ")[1].split("/")
        check(s["geri_alinan"] <= s["ogrenme"], key)
        check(s["toplam"] == s["ogrenme"] + s["nobet"] + s["sinav"]
              == data["gecis"]["ic"][flow][arm], key)
    total = sum(s["toplam"] for s in groups.values()) + sum(sums[k] for k in
                                                            ("öğretici", "geliştirme", "ölçüm"))
    check(total == sums["toplam"] == data["gecis"]["toplam"], "toplam")
    print("Kayıtlı geçiş toplamı", total)


def composition():
    # Yalnız bu iki komşu ve eş dönüşüm çifti için. Bitler yuva 1, 2, 3, 4.
    A = (0, 3, 4, 1, 2, *range(5, 17))
    B = (0, 1, 2, 4, 3, *range(5, 17))
    diffs = 0
    for p, q, r, s in itertools.product((False, True), repeat=4):
        for a in range(17):
            y = a
            states = []
            for active, op in ((s, B), (r, B), (q, A), (p, A)):
                y = op[y] if active else y
                states.append(y)
            b = B[a] if r ^ s else a
            compact = (B[a] if s else a, b, A[b] if q else b, A[b] if p ^ q else b)
            check(tuple(states) == compact, "ara komutlar")
            other = B[a] if r or s else a
            diffs += y != (A[other] if p or q else other)
    check(diffs == 22, "tek uygulama")
    print("272 girişte ara ve son komutlar eşdeğer. Tek uygulama 22 son komutu değiştiriyor.")


if __name__ == "__main__":
    integrity()
    data = json.loads((ROOT / "sonuclar.json").read_text(encoding="utf-8"))
    intervals(data)
    skills_and_cost(data)
    composition()
