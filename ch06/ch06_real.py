"""6장: 책 시험 결과 csv 에서 덮개의 보험료와 보장을 다시 계산한다.
보험료 = 정적 연수익 - 덮개 연수익(%p), 보장 = 1 - |덮개 MDD|/|정적 MDD|.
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


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        out = list(csv.DictReader(f))
    for r in out:
        for k in ("cagr", "mdd", "cer", "turnover"):
            r[k] = float(r[k])
    return out


def bill(o, s):
    prem = (s["cagr"] - o["cagr"]) * 100
    cover = 1 - abs(o["mdd"]) / abs(s["mdd"])
    gap = (abs(s["mdd"]) - abs(o["mdd"])) * 100
    return f"{prem:+5.1f} | {cover:4.0%} | {gap:4.1f}%p"


print("설계 구간(위성 없음·분기): 보험료 | 보장 | 낙폭 차")
DES, seen = rows("design_v2.csv"), set()
for r in DES:
    key = (r["core"], r["ovl"])
    if r["sat"] != "S0" or r["rebal"] != "Q" or r["ovl"] == "O0" \
            or key in seen:
        continue
    seen.add(key)
    s = next(x for x in DES if (x["core"], x["ovl"], x["sat"],
                                x["rebal"]) == (r["core"], "O0",
                                                "S0", "Q"))
    print(f"{r['core']}-{r['ovl']} | {bill(r, s)} | 회전율 "
          f"{r['turnover']:.2f} (정적 {s['turnover']:.2f})")

print("\n보류(코인)·실거래(ETF): 보험료 | 보장 | 낙폭 차")
HL = rows("holdout_live_v2.csv")
for r in HL:
    if not r["tag"].startswith("cand") or r["sat"] != "S0" \
            or r["ovl"] == "O0":
        continue
    if (r["window"], r["vehicle"]) not in (("holdout", "coin"),
                                           ("live_etf", "etf")):
        continue
    s = next(x for x in HL if x["tag"] == "static"
             and (x["core"], x["rebal"], x["window"], x["vehicle"])
             == (r["core"], r["rebal"], r["window"], r["vehicle"]))
    print(f"{r['profile']} {r['tag']} {r['core']}-{r['ovl']}-"
          f"{r['rebal']} {r['window']} | {bill(r, s)} | "
          f"CER {r['cer']:+.3f} 대 {s['cer']:+.3f}")
