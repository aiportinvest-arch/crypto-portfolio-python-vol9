"""13장: 처방 D(코인 55·금 20·현금 25)를 합성 자료로 굴려, 덮개와 되돌림 달력이 거래를 얼마나 만드는지 본다.
책 시험 엔진의 run() 규칙을 줄여 옮겼다: 월말 판단, 추세 덮개(BTC가 200일 평균 아래면 코인 몫 절반),
Q = 3·6·9·12월 말 또는 덮개 상태 변경, Y = 12월 말 또는 덮개 상태 변경, 비용 코인 편도 0.3%·그 밖 0.05%.
합성 자료(난수)이며 실제 성과가 아니다."""
import datetime as dt
import numpy as np

CORE = {"BTC": .30, "ETH": .15, "ALT": .10, "GOLD": .20, "CASH": .25}
COINS = ("BTC", "ETH", "ALT")
TC = {"BTC": .003, "ETH": .003, "ALT": .003, "GOLD": .0005, "CASH": .0005}
WARM, YEARS = 200, 6
DATES = [dt.date(2017, 6, 15) + dt.timedelta(days=i) for i in range(WARM + 365 * YEARS)]


def market(seed):
    """상승·하락 국면이 120~400일씩 번갈아 오는 합성 일 수익률."""
    g = np.random.default_rng(seed); n = len(DATES); btc = np.empty(n); i = 0; up = True
    while i < n:
        L = int(g.integers(120, 400)); mu = 0.0040 if up else -0.0030
        btc[i:i + L] = g.normal(mu, 0.035, size=min(L, n - i)); i += L; up = not up
    return {"BTC": btc, "ETH": 1.2 * btc + g.normal(0, 0.02, n), "ALT": 1.4 * btc + g.normal(0, 0.03, n),
            "GOLD": g.normal(0.0002, 0.009, n), "CASH": np.full(n, 0.0001)}


def run(R, ovl, rebal):
    names = list(CORE); A = np.column_stack([R[a] for a in names]); tcs = np.array([TC[a] for a in names])
    lv = np.cumprod(1 + R["BTC"]); v = np.zeros(len(names)); nav = 1.0; navs = []
    k_prev, started, turn, n_cal, n_ovl = None, False, 0.0, 0, 0
    for i in range(WARM, len(DATES)):
        if started:
            v = v * (1 + A[i]); nav = v.sum()
        month_end = i == len(DATES) - 1 or DATES[i + 1].month != DATES[i].month
        if month_end or not started:
            k = 1.0 if (not ovl or lv[i] > lv[i - 199:i + 1].mean()) else 0.5
            w = {a: CORE[a] * (k if a in COINS else 1.0) for a in names}
            w["CASH"] += sum(CORE[a] * (1 - k) for a in COINS)
            tg = np.array([w[a] for a in names])
            changed = k_prev is not None and abs(k - k_prev) > 1e-9
            cal = DATES[i].month in (3, 6, 9, 12) if rebal == "Q" else DATES[i].month == 12
            if (not started) or cal or changed:
                newv = nav * tg
                if started:
                    turn += np.abs(newv - v).sum() / 2 / nav
                    n_ovl += changed; n_cal += not changed
                cost = float((np.abs(newv - v) * tcs).sum()) if started else float((newv * tcs).sum())
                nav -= cost; v = nav * tg; started = True
            k_prev = k
        navs.append(nav)
    navs = np.array(navs); yrs = len(navs) / 365
    return dict(cagr=navs[-1] ** (1 / yrs) - 1, mdd=(navs / np.maximum.accumulate(navs) - 1).min(),
                turn=turn / yrs, cal=n_cal, ovl=n_ovl)


RULES = [("정적·분기", False, "Q"), ("D-1 덮개·분기", True, "Q"), ("D-2 덮개·연 1회", True, "Y")]
print("합성 시장 4개, 채점 6년(365일 달력), 앞 200일은 평균 계산용")
print(f"{'시장':>4} {'규칙':<14}{'연수익':>8}{'최대낙폭':>9}{'회전율(연)':>11}{'달력 거래':>9}{'덮개 거래':>9}")
share = []
for seed in (3, 8, 21, 34):
    R = market(seed)
    for name, ovl, rb in RULES:
        m = run(R, ovl, rb)
        print(f"{seed:>4} {name:<14}{m['cagr']:>8.1%}{m['mdd']:>9.1%}{m['turn']:>11.2f}{m['cal']:>9d}{m['ovl']:>9d}")
        if name.startswith("D-2"):
            share.append(m["ovl"] / max(1, m["ovl"] + m["cal"]))
print(f"\nD-2에서 덮개 신호가 만든 거래의 비율(시장별): {', '.join(f'{s:.0%}' for s in share)}")
d1 = run(market(3), True, "Q"); d1c = run(market(3), True, "Q")
print("같은 입력으로 두 번 돌린 결과가 같은가:", d1 == d1c)
