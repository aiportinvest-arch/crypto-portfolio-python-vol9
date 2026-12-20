"""6장 (2): 추세 덮개의 보험료와 보장을 합성 시장에서 잰다.
규칙은 책 시험(engine.py 의 OT)과 같은 꼴이다. 월말에 BTC 가
200일 평균 아래면 코인 몫의 절반을 현금으로, 분기 말이나 덮개
상태가 바뀐 달 말에 목표 비중으로 되돌린다. 자료는 합성이다.
"""
import random

CORE = {"BTC": .25, "ETH": .10, "ALT": .05, "GOLD": .25, "CASH": .35}
COINS = ("BTC", "ETH", "ALT")
TC = {"BTC": .003, "ETH": .003, "ALT": .003, "GOLD": .0005,
      "CASH": .0005}
WARM, DAYS = 200, 365 * 8


def market(seed):
    rnd, bull, out = random.Random(seed), True, []
    for _ in range(WARM + DAYS):
        if rnd.random() > 0.988:               # 국면이 가끔 바뀐다
            bull = not bull
        b = (0.0028 if bull else -0.0022) + \
            (0.030 if bull else 0.045) * rnd.gauss(0, 1)
        out.append({"BTC": b,
                    "ETH": 1.15 * b + 0.020 * rnd.gauss(0, 1),
                    "ALT": 1.30 * b + 0.030 * rnd.gauss(0, 1),
                    "GOLD": 0.0002 + 0.009 * rnd.gauss(0, 1),
                    "CASH": 0.0001})
    for d in out:
        for k in d:
            d[k] = max(d[k], -0.9)
    return out


def target(k):
    w = dict(CORE)
    cut = sum(w[a] * (1 - k) for a in COINS)
    for a in COINS:
        w[a] *= k
    w["CASH"] += cut
    return w


def run(R, overlay):
    lv = [1.0]
    for d in R:
        lv.append(lv[-1] * (1 + d["BTC"]))
    nav, v, k_prev, navs, ks = 1.0, None, None, [], []
    for i in range(WARM, WARM + DAYS):
        t = i - WARM
        if v is not None:
            v = {a: x * (1 + R[i][a]) for a, x in v.items()}
            nav = sum(v.values())
        month_end = (t + 1) * 12 // 365 > t * 12 // 365
        if v is None or month_end:
            ma = sum(lv[i - 199:i + 1]) / 200
            k = 0.5 if overlay and lv[i] < ma else 1.0
            q_end = ((t + 1) * 12 // 365) % 3 == 0
            if v is None or q_end or k != k_prev:
                tg = target(k)
                old = v or {a: 0.0 for a in tg}
                nav -= sum(abs(nav * tg[a] - old[a]) * TC[a] for a in tg)
                v = {a: nav * x for a, x in tg.items()}
            k_prev = k
        navs.append(nav)
        ks.append(k_prev)
    yrs = DAYS / 365
    peak, mdd, top, worst = 0.0, 0.0, 0, (0, 0)
    for j, x in enumerate(navs):
        if x > peak:
            peak, top = x, j
        if x / peak - 1 < mdd:
            mdd, worst = x / peak - 1, (top, j)
    return navs[-1] ** (1 / yrs) - 1, mdd, worst, ks, navs


print("시장 | 정적 연수익 | 덮개 연수익 | 보험료(%p) | 정적 MDD | "
      "덮개 MDD | 보장 | 덮개가 켜진 때 정적 낙폭")
for seed in range(1, 9):
    R = market(seed)
    s_cagr, s_mdd, (top, low), _, sn = run(R, False)
    o_cagr, o_mdd, _, ks, _ = run(R, True)
    prem = (s_cagr - o_cagr) * 100
    cover = 1 - abs(o_mdd) / abs(s_mdd)
    on = next((j for j in range(top, low + 1) if ks[j] < 1), None)
    at = "안 켜짐" if on is None else f"{sn[on] / sn[top] - 1:6.1%}"
    print(f"{seed} | {s_cagr:6.1%} | {o_cagr:6.1%} | {prem:+5.1f} | "
          f"{s_mdd:6.1%} | {o_mdd:6.1%} | {cover:4.0%} | {at}")
