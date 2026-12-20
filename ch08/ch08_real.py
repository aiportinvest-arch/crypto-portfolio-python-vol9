"""8장: 책 시험 결과 csv 에서 비용 민감도와 수단 차이를 다시 본다.
비용 차이를 회전율로 어림한 범위와 맞대고, 남아 있는 옛 결과 파일
(_ENGINE_BUG_tc)과 고친 결과의 ETF 행 차이도 찍는다.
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
        for k in ("cagr", "vol", "mdd", "cer", "turnover", "tc"):
            if r.get(k):
                r[k] = float(r[k])
    return out


CS, HL = rows("cost_sens_v2.csv"), rows("holdout_live_v2.csv")
OLD = rows("holdout_live_v2_ENGINE_BUG_tc.csv")
ADOPT = {"A": "cand1", "B": "cand2", "C": "cand1", "D": "cand1"}
COIN = {"A": .70, "B": .40, "C": .40, "D": .55}
YEARS = {"holdout": 2.0, "live_etf": 2.47}


def pick(src, p, w, v):
    return next(r for r in src if (r["profile"], r["tag"], r["window"],
                                   r["vehicle"]) == (p, ADOPT[p], w, v))


print("코인 편도 0.1%→0.6%: 실제 차이와 회전율 어림 상한(%p)")
print("성향 | 구간 | 회전율 | 실제 | 상한 | 코인 쪽 거래 비율")
for p in "ABCD":
    for w in ("holdout", "live_etf"):
        c = {r["tc"]: r["cagr"] for r in CS
             if r["profile"] == p and r["window"] == w}
        turn = pick(HL, p, w, "coin")["turnover"]
        first = COIN[p] * 0.005 / YEARS[w]     # 첫 매수 비용 몫
        hi = 2 * turn * 0.005 + first          # 사고판 양쪽이 다 코인
        real = c[0.001] - c[0.006]
        share = (real - first) / (2 * turn * 0.005)
        print(f"{p} | {w} | {turn:.2f} | {real * 100:.2f} | "
              f"{hi * 100:.2f} | {share:.0%}")

print("\n실거래 구간 같은 처방: 코인 직접 / 현물 ETF / 차이")
for p in "ABCD":
    a, b = pick(HL, p, "live_etf", "coin"), pick(HL, p, "live_etf", "etf")
    print(f"{p} | {a['cagr']:.1%} / {b['cagr']:.1%} / "
          f"{(a['cagr'] - b['cagr']) * 100:.2f}%p | 변동성 "
          f"{a['vol']:.1%} / {b['vol']:.1%}")

print("\n옛 결과 파일과 고친 결과: 달라진 행")
for new in HL:
    old = next(o for o in OLD if all(o[k] == new[k] for k in (
        "profile", "tag", "core", "ovl", "sat", "rebal", "window",
        "vehicle")))
    d = (new["cagr"] - old["cagr"]) * 100
    if abs(d) > 1e-4:
        print(f"{new['profile']} {new['tag']} {new['window']} "
              f"{new['vehicle']} | 옛 {old['cagr']:.2%} -> "
              f"{new['cagr']:.2%} ({d:+.2f}%p) | 회전율 "
              f"{old['turnover']:.3f} -> {new['turnover']:.3f}")
