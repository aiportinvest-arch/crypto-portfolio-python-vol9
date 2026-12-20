"""19장: 사이트 리밸런싱 화면(engine.js simulateRebalance·commonWindow)을 파이썬으로 옮겨 화면 표를 다시 낸다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 site_book/data/monthly.json)를 지정한다. 읽기만 한다.
"""
import json, math, os, statistics as st, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
M = json.load(open(Path(os.environ["AIPORT_ROOT"]) / "site_book" / "data" / "monthly.json", encoding="utf-8"))

def common_window(series):
    T = len(series[0]); s = T
    for t in range(T - 1, -1, -1):
        if all(x[t] is not None for x in series): s = t
        else: break
    return s

def simulate(rets, target, mode, band, cost_bps):
    hold = list(target); values = [1.0]; turnover = 0.0; T = len(rets[0])
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]; V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = mode == "monthly" or (mode == "quarterly" and m % 3 == 0) or (mode == "annual" and m % 12 == 0) \
            or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w)))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4; V -= cost; hold = [x * V for x in target]; turnover += traded / (V + cost)
        values.append(V)
    r = [b / a - 1 for a, b in zip(values, values[1:])]; peak, mdd = values[0], 0.0
    for v in values: peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    return values[-1], values[-1] ** (12 / T) - 1, st.stdev(r) * math.sqrt(12), mdd, turnover / (T / 12)

def screen(picks, band_pp, cost_bps):
    tw = sum(w for _, w in picks); target = [w / tw for _, w in picks]
    series = [M["returns"][a] for a, _ in picks]; s0 = common_window(series); rets = [x[s0:] for x in series]
    print(f"입력 {picks} → 목표 {[round(x, 3) for x in target]}, 공용 구간 {M['months'][s0]}~{M['months'][-1]} ({len(rets[0])}개월)")
    for mode in ("none", "monthly", "quarterly", "annual", "band"):
        end, cagr, vol, mdd, turn = simulate(rets, target, mode, band_pp / 100, cost_bps)
        print(f"  {mode:9s} {end:.2f}× {cagr:+.1%} 변동성 {vol:.0%} 낙폭 {mdd:.0%} 회전율 {turn:.0%}")

screen([("BTC", 15), ("ETH", 7), ("SOL", 3)], 10, 30)     # 그림의 입력 그대로
screen([("BTC", 15), ("ETH", 7), ("SOL", 3)], 15, 30)     # 책의 상대 ±25% 를 화면 단위(BTC 60%의 25%)로 환산
screen([("BTC", 15), ("ETH", 7)], 10, 30)                 # SOL 을 빼면 공용 구간이 길어진다
