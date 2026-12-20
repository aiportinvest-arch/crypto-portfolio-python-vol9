"""12장: C-1(코인 40%)·C-2(코인 20%)·C-1+낙폭 계단 덮개를 합성 월 수익률 101개월로 돌리고,
책의 인출 시험(시작 월 65개 x 36개월, 정액 연 4%·6%)과 나쁜 12개월을 비교한다. 합성 자료이며 실제 성과가 아니다."""
import random, statistics as st

C1 = {"BTC": .25, "ETH": .10, "ALT": .05, "GOLD": .25, "CASH": .35}
C2 = {"BTC": .15, "ETH": .05, "ALT": .00, "GOLD": .25, "CASH": .55}
COINS = ("BTC", "ETH", "ALT")


def market(seed, T=101):
    g = random.Random(seed); out = []
    for t in range(T):
        f = g.gauss(0.025, 0.20) if g.random() > 0.05 else g.gauss(-0.25, 0.08)   # 가끔 큰 하락 달
        out.append({"BTC": f, "ETH": 1.15 * f + g.gauss(0, .06), "ALT": 1.3 * f + g.gauss(0, .10),
                    "GOLD": g.gauss(0.005, 0.04), "CASH": 0.0025})
    return out


def path(R, core, steps=False):
    """분기 되돌림. steps=True 면 낙폭 계단(-25% 면 코인 2/3, -40% 면 1/3, BTC 10개월 평균 위면 원복)."""
    btc, lv, nav, peak, level, hold, mr, k_prev = [], 1.0, 1.0, 1.0, 0, dict(core), [], 1.0
    for t, r in enumerate(R):
        lv *= 1 + r["BTC"]; btc.append(lv)
        new = sum(hold[a] * (1 + r[a]) for a in hold); mr.append(new / nav - 1); nav = new; peak = max(peak, nav)
        hold = {a: hold[a] * (1 + r[a]) for a in hold}
        k = 1.0
        if steps:
            dd = nav / peak - 1
            if dd <= -0.40: level = 2
            elif dd <= -0.25: level = max(level, 1)
            if level and btc[-1] > st.mean(btc[-10:]): level = 0
            k = [1.0, 2 / 3, 1 / 3][level]
        if (t + 1) % 3 == 0 or k != k_prev:          # 분기 말 + 덮개 단계가 바뀐 달
            w = {a: x * (k if a in COINS else 1) for a, x in core.items()}
            w["CASH"] += sum(core[a] * (1 - k) for a in COINS)
            hold = {a: nav * w[a] for a in w}
        k_prev = k
    return mr


def withdraw(mr, rate):
    fin, low = [], []
    for s in range(len(mr) - 36):
        w, mn = 1.0, 1.0
        for x in mr[s:s + 36]:
            w = w * (1 + x) - rate / 12; mn = min(mn, w)
        fin.append(w); low.append(mn)
    return st.median(fin), min(fin), min(low)


def worst12(mr):
    v = [1.0]
    for x in mr: v.append(v[-1] * (1 + x))
    return min(v[i + 12] / v[i] - 1 for i in range(len(v) - 12))


print("씨앗 처방        나쁜12개월  4%: 끝 중앙/최악/경로 최저   6%: 끝 중앙/최악/경로 최저")
for seed in (3, 4, 5):
    R = market(seed)
    for name, mr in (("C-1", path(R, C1)), ("C-2", path(R, C2)), ("C-1+계단", path(R, C1, True))):
        a = withdraw(mr, 0.04); b = withdraw(mr, 0.06)
        print(f"{seed:3d}  {name:<9} {worst12(mr):9.1%}   {a[0]:5.2f} / {a[1]:4.2f} / {a[2]:4.2f}"
              f"        {b[0]:5.2f} / {b[1]:4.2f} / {b[2]:4.2f}")
