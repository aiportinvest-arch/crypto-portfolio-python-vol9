"""10장: 추세 덮개(월말에 BTC 가 200일 평균 아래면 코인 몫 절반을 현금으로)의 보험료와 보장.
sim/engine.py 의 결정 순서(일 단위 표류, 월말 결정, 분기 + 상태 변화 때 되돌림)를 줄여 옮겼다.
시장은 합성 자료이며 실제 성과가 아니다."""
import random, math

COINS = ("BTC", "ETH", "ALT")
AW_G = {"BTC": .40, "ETH": .20, "ALT": .10, "GOLD": .15, "CASH": .15}
TC = {"BTC": .003, "ETH": .003, "ALT": .003, "GOLD": .0005, "CASH": .0005}


def make_market(kind, seed, days=1460):
    g = random.Random(seed); out = []
    for d in range(days):
        if kind == "상승":   mu = 0.0020
        elif kind == "폭락": mu = 0.0025 if d < 500 else (-0.0035 if d < 900 else 0.0010)
        else:                mu = 0.0008 + 0.0030 * math.sin(d / 90)  # 출렁임
        f = g.gauss(mu, 0.028)
        out.append({"BTC": f, "ETH": 1.15 * f + g.gauss(0, .012), "ALT": 1.3 * f + g.gauss(0, .02),
                    "GOLD": g.gauss(0.0002, 0.009), "CASH": 0.00012})
    return out


def run(R, overlay, ma_n=200):
    lv, btc = 1.0, []
    v = {a: 0.0 for a in AW_G}; nav = 1.0; peak = 1.0; mdd = 0.0; started = False; k_prev = None; on_days = 0
    for d, r in enumerate(R):
        lv *= 1 + r["BTC"]; btc.append(lv)
        if started:
            v = {a: x * (1 + r[a]) for a, x in v.items()}; nav = sum(v.values())
        peak = max(peak, nav); mdd = min(mdd, nav / peak - 1)
        month_end = (d + 1) % 30 == 0 or not started               # 30일을 한 달로 줄임
        if month_end:
            ma_ok = btc[-1] > sum(btc[-ma_n:]) / ma_n if len(btc) >= ma_n else True
            k = 0.5 if (overlay and not ma_ok) else 1.0
            w = {a: x * (k if a in COINS else 1) for a, x in AW_G.items()}
            w["CASH"] += sum(AW_G[a] * (1 - k) for a in COINS)
            m = (d + 1) // 30
            do = (not started) or (m % 3 == 0) or (k != k_prev)
            if do:
                new = {a: nav * w[a] for a in w}
                nav -= sum(abs(new[a] - v[a]) * TC[a] for a in w) if started else sum(new[a] * TC[a] for a in w)
                v = {a: nav * w[a] for a in w}; started = True
            k_prev = k
        on_days += k_prev == 0.5
    yrs = len(R) / 365
    return nav ** (1 / yrs) - 1, mdd, on_days / len(R)


print("시장(씨앗)        정적 연수익/MDD      덮개 연수익/MDD     덮개 켜진 날")
for kind in ("상승", "폭락", "출렁임"):
    for seed in (1, 2):
        R = make_market(kind, seed)
        s = run(R, False); o = run(R, True)
        print(f"{kind}({seed})  {s[0]:8.1%} / {s[1]:6.1%}   {o[0]:8.1%} / {o[1]:6.1%}   {o[2]:6.0%}"
              f"   보험료/보장 {o[0] - s[0]:+.1%}p")
