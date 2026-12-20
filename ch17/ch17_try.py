"""17장: 상장 시점이 다른 일곱 칸을 한 표에 놓기, 상장 이전 대역, 수단(코인 직접·현물 ETF) 비교.
합성 자료만 쓴다(numpy). 숫자는 실제 시장이 아니라 코드의 움직임을 보기 위한 것이다.
"""
import numpy as np

# 1) engine.js commonWindow 를 그대로 옮김: 끝에서 거꾸로 걸어가며 모든 자산이 값이 있는 마지막 연속 구간의 시작
def common_window(series):
    T = len(series[0]); s = T
    for t in range(T - 1, -1, -1):
        if all(x[t] is not None for x in series): s = t
        else: break
    return s

print("엔진 시험 9번:", common_window([[None, 1, 2, 3], [None, None, 1, 2]]))

# 2) 월 칸 2018-01 ~ 2026-06, 칸마다 첫 '완결 월'(상장 다음 달)을 정해 둔 합성 표
months = [f"{y}-{m:02d}" for y in range(2018, 2027) for m in range(1, 13)][:102]
first = {"BTC": "2018-01", "ETH": "2018-01", "ALT": "2018-01", "VTI": "2018-01", "BOND": "2018-01",
         "GOLD": "2018-01", "CASH": "2018-01", "BTC_ETF": "2024-02", "ETH_ETF": "2024-08"}
rng = np.random.default_rng(17)
table = {k: [None if mo < f else float(rng.normal(0.01, 0.05)) for mo in months] for k, f in first.items()}
seven = ["BTC", "ETH", "ALT", "VTI", "BOND", "GOLD", "CASH"]
s0 = common_window([table[k] for k in seven])
s1 = common_window([table[k] for k in ["BTC_ETF", "ETH_ETF", "ALT", "VTI", "BOND", "GOLD", "CASH"]])
print("일곱 칸(코인 직접) 공통 구간 시작:", months[s0], f"({len(months) - s0}개월)")
print("BTC·ETH 칸을 ETF 로 바꾸면 시작:", months[s1], f"({len(months) - s1}개월)")

# 3) build_panel.py 의 대역: 상장 전 ETF 일 수익률 = 코인 일 수익률 - 총보수/365
fee = 0.0025
coin_d = rng.normal(0.0008, 0.035, 365 * 4)
proxy_d = coin_d - fee / 365
g = lambda r: np.prod(1 + r) ** (365 / len(r)) - 1
print(f"4년 합성 코인 연수익 {g(coin_d):.4%} / 대역 {g(proxy_d):.4%} / 차 {(g(coin_d) - g(proxy_d)) * 100:.3f}%p")

# 4) 수단 비교: 엔진의 비용 규칙(코인 칸 편도 0.3%, 그 밖 0.05%)과 분기 말 되돌리기만 흉내
W = {"A2": [.15, .07, .03, .25, .25, .15, .10], "B1": [.12, .06, .02, .30, .30, .10, .10],
     "C3": [.09, .05, .01, .20, .40, .10, .15], "D1": [.18, .10, .02, .25, .20, .15, .10]}
REB = {"A2": "Q", "B1": "Q", "C3": "Q", "D1": "Y"}
days = 900                                   # 실거래 구간 길이와 비슷한 일수
mu = np.array([.0012, .0013, .0012, .0004, .0001, .0003, .00012])
sd = np.array([.032, .040, .050, .011, .006, .009, .0002])
R = rng.normal(mu, sd, (days, 7))
month_end = [d for d in range(days) if (d + 1) % 30 == 0]   # 합성 달력: 30일마다 월말

def run(w, rebal, etf):
    w = np.array(w); tc = np.array([.003, .003, .003, .0005, .0005, .0005, .0005])
    r = R.copy()
    if etf:
        tc[:2] = .0005; r[:, :2] -= fee / 365        # BTC·ETH 칸만 ETF(알트는 코인 그대로)
    nav = 1 - float((w * tc).sum()); v = nav * w; paid = 1 - nav
    for d in range(days):
        v = v * (1 + r[d]); nav = v.sum()
        k = month_end.index(d) + 1 if d in month_end else 0
        if k and (k % 3 == 0 if rebal == "Q" else k % 12 == 0):
            cost = float((np.abs(nav * w - v) * tc).sum()); nav -= cost; paid += cost; v = nav * w
    return nav ** (365 / days) - 1, paid

print("처방 | 리밸런싱 | 코인 직접 연수익 | ETF 연수익 | 차(%p) | 비용 합 코인/ETF(%)")
for k, w in W.items():
    c, pc = run(w, REB[k], False); e, pe = run(w, REB[k], True)
    print(f"{k} | {REB[k]} | {c:.3%} | {e:.3%} | {(c - e) * 100:+.3f} | {pc * 100:.3f} / {pe * 100:.3f}")
