"""19장: 책 시험 엔진(sim/engine.py run)의 되돌리기 규칙을 줄여 옮겨, 합성 일 수익률로 A2·단순 혼합을 견준다.
이어서 '모자란 칸부터 채우는 적립'을 한 달치 계산한다. 합성 자료(numpy)이며 책의 숫자를 재현하지 않는다.
"""
import datetime as dt
import numpy as np

SLOTS = ["BTC", "ETH", "ALT", "VTI", "BOND", "GOLD", "CASH"]
TC = np.array([.003, .003, .003, .0005, .0005, .0005, .0005])      # engine.py 113줄의 비용 규칙
A2 = np.array([.15, .07, .03, .25, .25, .15, .10])
c = .25; MIX = np.array([.7 * c, .3 * c, 0, .6 * (1 - c), .4 * (1 - c), 0, 0])   # run_aw.py 14줄
days = [dt.date(2022, 1, 1) + dt.timedelta(d) for d in range(730)]
month_end = {d for d, n in zip(days, days[1:] + [None]) if n is None or n.month != d.month}

def run(R, tg, rebal):
    v = np.zeros(7); started = False; turn = 0.0; navs = []
    for i, d in enumerate(days):
        if started: v = v * (1 + R[i])
        nav = v.sum() if started else 1.0
        if d in month_end or not started:
            do = not started
            if started and rebal == "Q": do = d.month in (3, 6, 9, 12)
            if started and rebal == "Y": do = d.month == 12
            if started and rebal == "B25":                        # 목표의 ±25% 상대 밴드, 목표 2% 초과 칸만 본다
                cw = v / v.sum(); m = tg > 0.02
                do = bool((np.abs(cw[m] / tg[m] - 1) > 0.25).any())
            if do:
                new = nav * tg
                cost = float(((new if not started else np.abs(new - v)) * TC).sum())
                if started: turn += float(np.abs(new - v).sum() / 2 / nav)
                nav -= cost; v = nav * tg; started = True
        navs.append(nav)
    navs = np.array(navs); cagr = navs[-1] ** (365 / len(navs)) - 1
    mdd = (navs / np.maximum.accumulate(navs) - 1).min()
    me = np.array([navs[i] for i, d in enumerate(days) if d in month_end]); mr = me[1:] / me[:-1] - 1
    cer = mr.mean() * 12 - 1.5 * mr.var(ddof=1) * 12             # engine.py metrics 의 CER(γ=3)
    return cagr, mdd, cer, turn / (len(days) / 365)

mu = np.array([-.0004, -.0006, -.0010, -.0002, -.0003, .0001, .00005])   # 약세장 2년을 흉내 낸 합성 평균
sd = np.array([.032, .040, .050, .012, .007, .009, .0002])
print("씨앗 | 방안 | 연수익 | 최대낙폭 | CER | 연 회전율")
for seed in (19, 29, 39):
    R = np.random.default_rng(seed).normal(mu, sd, (len(days), 7))
    for name, tg, rb in (("A2·Q", A2, "Q"), ("A2·B25", A2, "B25"), ("혼합·Q", MIX, "Q")):
        g, dd, ce, tn = run(R, tg, rb)
        print(f"{seed} | {name} | {g:+.1%} | {dd:.1%} | {ce:+.3f} | {tn:.2f}")

# 사이트 리밸런싱 화면은 입력 비중을 합으로 나눈다(rebalance.html 28줄): 15·7·3 → 코인만의 바구니
w = np.array([15, 7, 3]); print("화면이 쓰는 목표:", np.round(w / w.sum(), 3), "/ BTC 15%의 상대 ±25% =", .15 * .25,
                              "→ 화면 단위로는 ±", round(.25 * w[0] / w.sum() * 100, 1), "%p")

# 모자란 칸부터 채우는 적립: (현재+적립금)×목표 − 현재 가 양수인 칸에, 그 크기 비율대로 나눈다
now = np.array([1_800_000, 900_000, 300_000, 2_300_000, 2_600_000, 1_500_000, 1_100_000]); add = 500_000
gap = np.maximum((now.sum() + add) * A2 - now, 0); put = add * gap / gap.sum()
print("칸 | 지금 | 지금 비중 | 목표 | 적립 배분")
for s, n, t, p in zip(SLOTS, now, A2, put):
    print(f"{s} | {n:,} | {n / now.sum():.1%} | {t:.0%} | {p:,.0f}")
after = (now + put) / (now.sum() + add)
print("적립 뒤 최대 이탈(%p):", round(float(np.abs(after - A2).max()) * 100, 2), "/ 파는 거래 0건")
