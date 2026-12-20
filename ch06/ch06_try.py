"""6장 (1): 변동성 목표 화면의 계산을 파이썬으로 옮긴다.
engine.js 의 cryptoWeightFor·maxCryptoWeight 와 같은 순서로 계산한다.
입력값은 화면 기본값(주식 17.5%, 채권 7.7%, 상관 0.42·0.01·0.08)이다.
"""
import math


def port_vol(w, vols, corr):
    n = len(w)
    v = sum(w[i] * w[j] * vols[i] * vols[j] * corr[i][j]
            for i in range(n) for j in range(n))
    return math.sqrt(max(v, 0.0))


def crypto_weight_for(c, p):
    t = 1 - c
    w = [c, t * p["stockShare"], t * (1 - p["stockShare"])]
    vols = [p["cryptoVol"], p["stockVol"], p["bondVol"]]
    corr = [[1, p["corrCS"], p["corrCB"]],
            [p["corrCS"], 1, p["corrSB"]],
            [p["corrCB"], p["corrSB"], 1]]
    vol = port_vol(w, vols, corr)
    s = [sum(w[j] * vols[i] * vols[j] * corr[i][j] for j in range(3))
         for i in range(3)]
    var = sum(wi * si for wi, si in zip(w, s))
    rc = [wi * si / var if var > 0 else 0 for wi, si in zip(w, s)]
    return vol, rc


def max_crypto_weight(p):
    cap = p.get("cap", 1.0)
    best, bv, c = 0.0, float("inf"), 0.0
    while c <= cap + 1e-12:                    # 격자 0.001 로 최소점
        v = crypto_weight_for(c, p)[0]
        if v < bv:
            bv, best = v, c
        c += 0.001
    if bv > p["target"]:
        return {"c": 0.0, "feasible": False, "minVol": bv}
    if crypto_weight_for(cap, p)[0] <= p["target"]:
        return {"c": cap, "feasible": True}
    lo, hi = best, cap
    for _ in range(60):                        # 최소점 오른쪽 이분법
        m = (lo + hi) / 2
        if crypto_weight_for(m, p)[0] <= p["target"]:
            lo = m
        else:
            hi = m
    return {"c": lo, "feasible": True}


BASE = {"cryptoVol": 0.43, "stockVol": 0.175, "bondVol": 0.077,
        "stockShare": 0.60, "corrCS": 0.42, "corrCB": 0.01,
        "corrSB": 0.08, "cap": 1.0}
print("코인 몫 | 포트폴리오 변동성 | 코인 위험 비중")
for c in (0, 0.01, 0.02, 0.03, 0.05, 0.10, 0.20):
    vol, rc = crypto_weight_for(c, BASE)
    print(f"{c:4.0%} | {vol:5.1%} | {rc[0]:4.0%}")

print()
for tgt in (0.10, 0.12, 0.15, 0.20, 0.45):
    m = max_crypto_weight({**BASE, "target": tgt})
    if not m["feasible"]:
        print(f"목표 {tgt:.0%}: 불가능, 가장 낮은 변동성 "
              f"{m['minVol']:.1%}")
        continue
    vol, rc = crypto_weight_for(m["c"], BASE)
    print(f"목표 {tgt:.0%}: 코인 몫 상한 {m['c']:.1%}, "
          f"그때 변동성 {vol:.1%}, 코인 위험 비중 {rc[0]:.0%}")

# 코인과 주식의 상관을 낮추면 변동성 곡선의 최소점이 생긴다
low = {**BASE, "corrCS": -0.10}
pts = [(c / 100, crypto_weight_for(c / 100, low)[0])
       for c in range(0, 11)]
c_min, v_min = min(pts, key=lambda x: x[1])
print(f"\n상관 -0.10 가정: 코인 0% {pts[0][1]:.2%}, "
      f"최소점 코인 {c_min:.0%} {v_min:.2%}")
m = max_crypto_weight({**low, "target": pts[0][1]})
print(f"목표를 코인 0% 변동성과 같게 두면 상한 {m['c']:.1%}")
