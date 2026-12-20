"""5장: 책 시험 결과 csv 에서 정적 코어의 세 구간 표를 다시 뽑는다.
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
NUM = ("cagr", "vol", "mdd", "cer", "turnover")


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        out = list(csv.DictReader(f))
    for r in out:
        for k in NUM:
            if r.get(k):
                r[k] = float(r[k])
    return out


DES, HL = rows("design_v2.csv"), rows("holdout_live_v2.csv")
SHARE = {"K_BTC": 1.0, "AW_H": .80, "AW_G": .70, "AW_M": .55,
         "AW_C": .40, "AW_L": .20}


def design(core):
    for r in DES:
        if (r["core"], r["ovl"], r["sat"], r["rebal"]) == \
                (core, "O0", "S0", "Q"):
            return r


def later(core, window, vehicle):
    tags = ("btc_hold",) if core == "K_BTC" else ("static", "cand1",
                                                  "cand3")
    for r in HL:
        if (r["core"], r["ovl"], r["sat"], r["rebal"], r["window"],
                r["vehicle"]) == (core, "O0", "S0", "Q", window,
                                  vehicle) and r["tag"] in tags:
            return r


def cell(r):
    if r is None:
        return "—"
    return f"{r['cagr']:+.1%} / {r['mdd']:.1%} / {r['cer']:+.3f}"


print("정적 코어(분기) 연수익 / 최대낙폭 / CER")
print("코어 | 코인 몫 | 설계 | 보류(코인) | 실거래(ETF)")
best = {}
for core, c in SHARE.items():
    trio = (design(core), later(core, "holdout", "coin"),
            later(core, "live_etf", "etf"))
    print(f"{core} | {c:.0%} | " + " | ".join(cell(r) for r in trio))
    for i, r in enumerate(trio):
        if r and core != "K_BTC" and (i not in best
                                      or r["cer"] > best[i][1]):
            best[i] = (core, r["cer"])
for r in HL:
    if r["tag"] == "rp" and r["window"] == "live_etf":
        print("RP(위험 균등, 코인 가격) 실거래 | " + cell(r))
names = ("설계", "보류", "실거래")
print("CER 1위(올웨더 다섯 코어):",
      ", ".join(f"{names[i]} {best[i][0]}" for i in sorted(best)))
