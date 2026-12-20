"""20장: engine.py metrics 의 CER·상승/하락 포획을 옮겨, 합성 월 수익률로 B1 과 같은 코인 20% 단순 혼합을 견준다.
수단을 바꿀 때 CER 차가 얼마나 움직이는지, B25 밴드가 어느 칸을 보는지도 본다. 합성 자료(numpy).
"""
import numpy as np

B1 = np.array([.12, .06, .02, .30, .30, .10, .10])                  # BTC ETH ALT VTI BOND GOLD CASH
MIX = np.array([.14, .06, 0, .48, .32, 0, 0])                       # 코인 20% 를 BTC 70·ETH 30, 나머지 주식 60·국채 40
TC = np.array([.003, .003, .003, .0005, .0005, .0005, .0005])

def path(R, w, etf=False):
    """분기마다 되돌리는 월 경로. etf=True 면 BTC·ETH 칸 비용 0.05%, 수익률에서 총보수 0.25%/12 를 뺀다."""
    tc = TC.copy(); R = R.copy()
    if etf: tc[:2] = .0005; R[:, :2] -= .0025 / 12
    v = w * (1 - (w * tc).sum()); out = []
    for t in range(len(R)):
        v = v * (1 + R[t]); nav = v.sum()
        if (t + 1) % 3 == 0:
            nav -= float((np.abs(nav * w - v) * tc).sum()); v = nav * w
        out.append(nav)
    nav = np.array(out); return nav[1:] / nav[:-1] - 1

def metrics(mr, bench):
    cer = mr.mean() * 12 - 3.0 / 2 * mr.var(ddof=1) * 12             # engine.py 56줄
    up, dn = bench > 0, bench < 0
    return cer, mr[up].mean() / bench[up].mean(), mr[dn].mean() / bench[dn].mean()

mu = np.array([.025, .028, .030, .008, .002, .005, .003]); sd = np.array([.18, .23, .30, .045, .03, .04, .001])
print("씨앗 | B1 상승 포획 | B1 하락 포획 | 혼합 상승 | 혼합 하락 | CER 차(코인 수단) | CER 차(ETF 수단) | 수단에 따른 변화")
for seed in (20, 30, 40, 50):
    R = np.random.default_rng(seed).normal(mu, sd, (121, 7)); bench = R[1:, 0]
    out = {}
    for etf in (False, True):
        b, m = path(R, B1, etf), path(R, MIX, etf)
        out[etf] = (metrics(b, bench), metrics(m, bench))
    (cb, ub, db), (cm, um, dm) = out[False]
    d_coin = cb - cm; d_etf = out[True][0][0] - out[True][1][0]
    print(f"{seed} | {ub:.3f} | {db:.3f} | {um:.3f} | {dm:.3f} | {d_coin:+.4f} | {d_etf:+.4f} | {d_etf - d_coin:+.5f}")

# 반올림: 소수 셋째 자리로 보면 같은데 부호는 다르다
for a, b in ((0.1108, 0.1106), (0.1114, 0.1116)):
    print(f"{a:.4f} - {b:.4f} = {a - b:+.4f} → 표시 {round(a, 3):.3f} 대 {round(b, 3):.3f}, ③ 판정 {'통과' if a - b >= 0 else '미달'}")

# B25 밴드는 목표가 2%를 넘는 칸만 본다(engine.py 159줄): B1 의 알트 2% 는 빠진다
for name, w in (("A2", np.array([.15, .07, .03, .25, .25, .15, .10])), ("B1", B1), ("C3", np.array([.09, .05, .01, .20, .40, .10, .15]))):
    print(name, "밴드 감시 칸:", [s for s, x in zip(["BTC", "ETH", "ALT", "VTI", "BOND", "GOLD", "CASH"], w) if x > 0.02])
