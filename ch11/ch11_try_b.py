"""11장: 모멘텀 위성(sim/engine.py 의 features)을 줄여 옮겨, 같은 위성이 추세 시장과 되돌림 시장에서
어떻게 달라지는지 본다. 점수 = ((12-1개월 수익) + (6-1개월 수익))/2, 상위 3개를 변동성 역가중,
켜짐 조건 = BTC 가 200일 평균 위이고 12-1개월 수익이 플러스. 합성 자료이며 실제 성과가 아니다."""
import random, statistics as st

NAMES = ["BTC", "ETH", "A1", "A2", "A3", "A4"]


def market(kind, seed, days=1460):
    g = random.Random(seed); drift = [g.gauss(0.0008, 0.0012) for _ in NAMES]; out = []
    for d in range(days):
        if kind == "되돌림" and d % 240 == 0:          # 8개월마다 강자와 약자가 뒤바뀜
            drift = [-x + 0.0012 for x in drift]
        f = g.gauss(0.0004, 0.025)
        out.append([b * f + dr + g.gauss(0, 0.02 + 0.004 * i) for i, (b, dr) in enumerate(zip([1, 1.1, 1.3, 1.3, 1.4, 1.4], drift))])
    return out


def satellite(R, cap):
    P = [[1.0] * len(NAMES)]
    for r in R: P.append([p * (1 + x) for p, x in zip(P[-1], r)])
    P = P[1:]; nav, navs, w, on, on_days = 1.0, [], {}, False, 0
    for i, r in enumerate(R):
        sat_r = sum(wt * r[a] for a, wt in w.items())
        core_r = 0.25 * r[0] + 0.10 * r[1] + 0.05 * st.mean(r[2:]) + 0.00012 * 0.6
        nav *= 1 + ((1 - cap) * core_r + cap * sat_r if on else core_r); navs.append(nav); on_days += on
        if (i + 1) % 30 == 0 and i >= 380:
            btc = [p[0] for p in P[:i + 1]]
            on = btc[-1] > st.mean(btc[-200:]) and btc[-31] / btc[-366] - 1 > 0
            sc = {a: ((P[i - 30][a] / P[i - 365][a] - 1) + (P[i - 30][a] / P[i - 184][a] - 1)) / 2 for a in range(len(NAMES))}
            top = sorted(sc, key=sc.get, reverse=True)[:3]
            iv = {a: 1 / st.stdev([x[a] for x in R[i - 62:i + 1]]) for a in top}; z = sum(iv.values())
            w = {a: iv[a] / z for a in top}
    yrs = len(R) / 365; peak, mdd = 1.0, 0.0
    for x in navs: peak = max(peak, x); mdd = min(mdd, x / peak - 1)
    return nav ** (1 / yrs) - 1, mdd, on_days / len(R)


print("시장(씨앗)    위성 없음 연수익/MDD   위성 15% 연수익/MDD   위성 켜진 날")
for kind in ("추세", "되돌림"):
    diffs = []
    for seed in (1, 2, 3):
        R = market(kind, seed); a = satellite(R, 0.0); b = satellite(R, 0.15); diffs.append(b[0] - a[0])
        print(f"{kind}({seed})    {a[0]:7.1%} / {a[1]:6.1%}      {b[0]:7.1%} / {b[1]:6.1%}      {b[2]:4.0%}")
    print(f"  {kind} 시장 평균 차이(위성 - 없음): {st.mean(diffs):+.1%}p")
