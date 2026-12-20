"""7장: 전략 실험실의 모멘텀 규칙(engine2.js weights·backtest)을 옮긴다.
합성 가격 세 개에서 되돌아보기 일수만 바꿔 거래 수와 회전율을 본다.
회전율은 실험실 정의(비중 변화 절댓값의 연간 합)다. 자료는 합성이다.
"""
import math
import random


def prices(seed, days=900):
    rnd, c, up = random.Random(seed), [100.0], True
    for _ in range(days):
        if rnd.random() > 0.99:
            up = not up
        mu = 0.0020 if up else -0.0020
        c.append(c[-1] * math.exp(mu + 0.035 * rnd.gauss(0, 1)))
    return c


def weights(c, look):                          # rule {type:"mom", look}
    w = [0.0] * len(c)
    for i in range(look, len(c)):
        w[i] = 1.0 if c[i] / c[i - look] - 1 > 0 else 0.0
    return w


def backtest(c, w, cost_bps, warm):            # engine2.js backtest
    r = [c[i + 1] / c[i] - 1 for i in range(len(c) - 1)]
    pr, ws, prev, turn, trades = [], [], 0.0, 0.0, 0
    for t in range(warm, len(r)):
        dw = abs(w[t] - (0.0 if t == warm else prev))
        pr.append(w[t] * r[t] - dw * cost_bps / 1e4)
        ws.append(w[t])
        turn += dw
        trades += dw > 1e-12
        prev = w[t]
    eq, pk, mdd = 1.0, 1.0, 0.0
    for x in pr:
        eq *= 1 + x
        pk = max(pk, eq)
        mdd = min(mdd, eq / pk - 1)
    yrs = len(pr) / 365
    return {"cagr": eq ** (1 / yrs) - 1, "mdd": mdd,
            "turn": turn / yrs, "trades": trades,
            "expo": sum(ws) / len(ws)}


print("시장 | 되돌아보기 | 규칙 연수익 | 보유 연수익 | 규칙 MDD | "
      "보유 MDD | 거래 | 회전율 | 노출")
for seed in (3, 8, 21):
    c = prices(seed)
    for look in (30, 90):
        hold = backtest(c, [1.0] * len(c), 30, look)
        rule = backtest(c, weights(c, look), 30, look)
        print(f"{seed} | {look}일 | {rule['cagr']:6.1%} | "
              f"{hold['cagr']:6.1%} | {rule['mdd']:6.1%} | "
              f"{hold['mdd']:6.1%} | {rule['trades']:3d} | "
              f"{rule['turn']:6.0%} | "
              f"{rule['expo']:4.0%}")

c = prices(8)
w = weights(c, 90)
print("\n시장 8, 되돌아보기 90일: 비용(편도 bp)만 바꿨을 때")
base = None
for bps in (10, 30, 60):
    res = backtest(c, w, bps, 90)
    base = base or res
    print(f"{bps:2d}bp | 연수익 {res['cagr']:6.1%} | "
          f"10bp 대비 {(res['cagr'] - base['cagr']) * 100:+5.2f}%p | "
          f"어림(회전율×비용 차) {-res['turn'] * (bps - 10) / 1e4:+.2%}")
