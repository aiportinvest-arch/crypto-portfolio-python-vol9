"""9장: 리밸런싱 시뮬레이터와 분할 대 일시를 파이썬으로 옮겨 손 계산 예를 다시 맞춘다.
합성 자료(가상 세 코인 60개월)로 다섯 방식을 비교한다. 실제 성과가 아니다."""
import random, statistics as st


def path_stats(values, ppy=12):
    r = [values[i + 1] / values[i] - 1 for i in range(len(values) - 1)]
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    yrs = len(r) / ppy
    return {"end": values[-1], "cagr": (values[-1] / values[0]) ** (1 / yrs) - 1,
            "vol": st.stdev(r) * ppy ** 0.5 if len(r) > 1 else 0.0, "mdd": mdd}


def simulate_rebalance(rets, target, mode="quarterly", band=0.05, cost_bps=10):
    T = len(rets[0]); hold = list(target); values = [1.0]; turnover = 0.0; trades = 0
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0)
               or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band for i, wi in enumerate(w))))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost; hold = [wi * V for wi in target]; turnover += traded / (V + cost); trades += 1
        values.append(V)
    out = path_stats(values); out.update(turn=turnover / (T / 12), trades=trades)
    return out


def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((lump, dca))
    return out


print("손 계산 예(엔진 시험 5번·8번)")
r = [[1.0, -0.5], [0.0, 0.0]]
print(f"  월 리밸런싱, 비용 0     : {simulate_rebalance(r, [.5, .5], 'monthly', cost_bps=0)['end']:.7g}")
print(f"  되돌리지 않음           : {simulate_rebalance(r, [.5, .5], 'none')['end']:.7g}")
print(f"  월 리밸런싱, 비용 100bp : {simulate_rebalance(r, [.5, .5], 'monthly', cost_bps=100)['end']:.7g}")
lump, dca = dca_vs_lump([0.1, -0.1], 2)[0]
print(f"  분할 대 일시 [+10%, -10%]: 일시 {lump:.3f}, 분할 {dca:.3f}")
r_up = [[1.0, 1.0], [0.0, 0.0]]
print(f"  두 달 내리 +100%(추세): 월 {simulate_rebalance(r_up, [.5, .5], 'monthly', cost_bps=0)['end']:.4g}, "
      f"안 함 {simulate_rebalance(r_up, [.5, .5], 'none')['end']:.4g}")


def market(seed, T=60):
    g = random.Random(seed); out = [[], [], []]
    for _ in range(T):
        f = g.gauss(0.02, 0.17)                      # 공통 요인(코인끼리 상관이 높게)
        out[0].append(max(-0.9, 0.8 * f + g.gauss(0, 0.06)))
        out[1].append(max(-0.9, 1.1 * f + g.gauss(0, 0.09)))
        out[2].append(max(-0.9, 1.4 * f + g.gauss(0.002, 0.15)))
    return out


modes = ["none", "monthly", "quarterly", "annual", "band"]
rets = market(9); tgt = [0.5, 0.3, 0.2]
print("\n가상 시장(씨앗 9, 60개월, 비용 10bp, 밴드 10%p)")
print("방식       끝 가치  연수익  최대낙폭  연 회전율  횟수")
for m in modes:
    s = simulate_rebalance(rets, tgt, m, band=0.10, cost_bps=10)
    print(f"{m:<10} {s['end']:6.2f}배 {s['cagr']:6.1%} {s['mdd']:8.1%} {s['turn']:9.0%} {s['trades']:5d}")

print("\n씨앗 20개에서 연수익 1위 방식과 회전율 순서")
wins = {m: 0 for m in modes}; order_same = 0
for seed in range(1, 21):
    res = {m: simulate_rebalance(market(seed), tgt, m, band=0.10) for m in modes}
    wins[max(res, key=lambda m: res[m]["cagr"])] += 1
    tr = sorted(["monthly", "quarterly", "annual"], key=lambda m: -res[m]["turn"])
    order_same += tr == ["monthly", "quarterly", "annual"]
print("  1위 횟수:", ", ".join(f"{m} {wins[m]}" for m in modes))
print(f"  회전율 월 > 분기 > 연 순서가 지켜진 씨앗: {order_same}/20")
