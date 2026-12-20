"""11장: B 코어(BTC 25·ETH 10·알트 5·금 25·현금 35)를 정적과 추세 덮개로 돌리고,
정적의 가장 깊은 낙폭이 시작된 날(고점)에 덮개 신호가 이미 켜져 있었는지를 기록한다.
시장은 합성 자료(상승 뒤 하락 뒤 회복, 씨앗마다 길이가 다름)이며 실제 성과가 아니다."""
import random

COINS = ("BTC", "ETH", "ALT")
AW_C = {"BTC": .25, "ETH": .10, "ALT": .05, "GOLD": .25, "CASH": .35}
TC = {"BTC": .003, "ETH": .003, "ALT": .003, "GOLD": .0005, "CASH": .0005}


def sma(c, n):                                    # engine2.js:10 을 옮김: 창이 차기 전은 None
    o, s = [None] * len(c), 0.0
    for i, x in enumerate(c):
        s += x
        if i >= n: s -= c[i - n]
        if i >= n - 1: o[i] = s / n
    return o


def market(seed, days=1460):
    g = random.Random(seed); up, down = g.randint(300, 700), g.randint(150, 400); out = []
    for d in range(days):
        mu = 0.0025 if d < up else (-0.0045 if d < up + down else 0.0012)
        f = g.gauss(mu, 0.03)
        out.append({"BTC": f, "ETH": 1.15 * f + g.gauss(0, .012), "ALT": 1.3 * f + g.gauss(0, .02),
                    "GOLD": g.gauss(0.0002, 0.009), "CASH": 0.00012})
    return out


def run(R, overlay):
    lv = [1.0]
    for r in R: lv.append(lv[-1] * (1 + r["BTC"]))
    lv = lv[1:]; ma = sma(lv, 200)
    v = {}; nav = 1.0; navs = []; k_prev = None; sig = []
    for d, r in enumerate(R):
        if v: v = {a: x * (1 + r[a]) for a, x in v.items()}; nav = sum(v.values())
        if (d + 1) % 30 == 0 or not v:              # 월말(30일)에만 판단
            ok = ma[d] is None or lv[d] > ma[d]
            k = 0.5 if (overlay and not ok) else 1.0
            w = {a: x * (k if a in COINS else 1) for a, x in AW_C.items()}
            w["CASH"] += sum(AW_C[a] * (1 - k) for a in COINS)
            if not v or (d + 1) // 30 % 3 == 0 or k != k_prev:
                new = {a: nav * w[a] for a in w}
                nav -= sum(abs(new[a] - v.get(a, 0)) * TC[a] for a in w)
                v = {a: nav * w[a] for a in w}
            k_prev = k
        navs.append(nav); sig.append(k_prev == 0.5)
    return navs, sig


def max_dd(navs):
    peak, pk_i, mdd, at = navs[0], 0, 0.0, 0
    for i, x in enumerate(navs):
        if x > peak: peak, pk_i = x, i
        if x / peak - 1 < mdd: mdd, at = x / peak - 1, pk_i
    return mdd, at


print("시장(씨앗)  정적 MDD  덮개 MDD   보장   정적 고점 날 덮개   덮개 켜진 날")
for seed in range(1, 9):
    R = market(seed); s, _ = run(R, False); o, sig = run(R, True)
    ms, pk = max_dd(s); mo, _ = max_dd(o)
    print(f"{seed:6d}     {ms:7.1%}  {mo:7.1%}  {1 - mo / ms:5.0%}   {'켜짐' if sig[pk] else '꺼짐':>8}"
          f"        {sum(sig) / len(sig):4.0%}")
