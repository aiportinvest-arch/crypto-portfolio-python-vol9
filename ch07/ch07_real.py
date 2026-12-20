"""7장: 책 시험 결과 csv 에서 위성 있음·없음을 맞대어 본다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 results/)를 지정한다. 읽기만 한다.
"""
import csv
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. "
          "AIPORT_ROOT 에 앱 원본 루트를 지정")
    sys.exit(0)
RES = Path(os.environ["AIPORT_ROOT"]) / "results"
NUM = ("cagr", "vol", "mdd", "cer", "turnover", "upcap", "dncap")


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        out = list(csv.DictReader(f))
    for r in out:
        for k in NUM:
            r[k] = float(r[k])
    return out


DES = [r for r in rows("design_v2.csv") if r["profile"] in "AB"]
pairs = []
for s in DES:
    if s["sat"] != "SM":
        continue
    n = next(x for x in DES if x["sat"] == "S0" and
             (x["profile"], x["core"], x["ovl"], x["rebal"]) ==
             (s["profile"], s["core"], s["ovl"], s["rebal"]))
    pairs.append((s, n))
k = len(pairs)
print(f"설계 구간 쌍 {k}개(A·B, 같은 코어·덮개·분기)")
print("연수익 위성 쪽이 높은 쌍:",
      sum(s["cagr"] > n["cagr"] for s, n in pairs))
print("CER 위성 쪽이 높은 쌍:", sum(s["cer"] > n["cer"] for s, n in pairs))
for key, name in (("cagr", "평균 연수익"), ("turnover", "평균 회전율"),
                  ("mdd", "평균 최대낙폭")):
    a = sum(s[key] for s, _ in pairs) / k
    b = sum(n[key] for _, n in pairs) / k
    print(f"{name}: 위성 {a:.3f} / 없음 {b:.3f}")
lost = [f"{s['profile']} {s['core']}-{s['ovl']}" for s, n in pairs
        if s["cagr"] <= n["cagr"]]
print("연수익이 오히려 낮았던 쌍:", ", ".join(lost))

print("\n보류(코인)·실거래(ETF): 연수익 / 변동성 / 낙폭 / CER / "
      "회전율 / 상승·하락 포획")
HL = rows("holdout_live_v2.csv")
for prof, tags in (("A", ("cand1", "cand2")),
                   ("B", ("cand2", "cand1", "cand3", "static"))):
    for tag in tags:
        for win, veh in (("holdout", "coin"), ("live_etf", "etf")):
            r = next(x for x in HL if (x["profile"], x["tag"],
                                       x["window"], x["vehicle"]) ==
                     (prof, tag, win, veh))
            print(f"{prof} {tag} {r['core']}-{r['ovl']}-{r['sat']} "
                  f"{win} | {r['cagr']:+.1%} / {r['vol']:.1%} / "
                  f"{r['mdd']:.1%} / {r['cer']:+.3f} / "
                  f"{r['turnover']:.2f} / {r['upcap']:.2f}·"
                  f"{r['dncap']:.2f}")

print("\n채택 판정(adoption_v2.csv)")
with open(RES / "adoption_v2.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["profile"] in "AB":
            print(r["profile"], r["tag"], r["core"], r["ovl"], r["sat"],
                  r["dcer_h"], r["dcer_live"], r["c2"], r["c3"],
                  "채택" if r["adopted"] == "True" else "")
