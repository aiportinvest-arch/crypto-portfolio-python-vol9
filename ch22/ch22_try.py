"""22장 직접 해 볼 것: D1 의 연 1회·분기 되돌리기(합성 자료), 알트 바스켓 고르기, 유동성 등급.
되돌리기 회계는 책 시험 엔진(engine.py run)과 같다: 칸별 편도 비용(코인 0.3%, 나머지 0.05%),
회전율 = 거래액 합 / 2 / 평가액. 자료는 numpy 로 만든 가상 값이다(실제 성과 아님).
"""
import numpy as np

SLOTS = ["BTC", "ETH", "ALT", "VTI", "BOND", "GOLD", "CASH"]
D1 = np.array([.18, .10, .02, .25, .20, .15, .10])
TC = np.array([.003, .003, .003, .0005, .0005, .0005, .0005])
MU = np.array([.020, .022, .022, .007, .003, .004, .002])
SD = np.array([.20, .25, .30, .045, .030, .040, .000])

def make_returns(seed, n=120):
    g = np.random.default_rng(seed)
    c = np.eye(7); c[:3, :3] = .7; np.fill_diagonal(c, 1); c[:3, 3] = c[3, :3] = .3
    r = g.multivariate_normal(MU, np.outer(SD, SD) * c, size=n)
    return np.clip(r, -0.9, None)

def run(r, w, rebal, start_month=1):
    V = 1.0 - float((w * TC).sum()); v = V * w; nav = [1.0]; turn = 0.0   # 첫 매수 비용
    for t in range(len(r)):
        v = v * (1 + r[t]); V = v.sum()
        m = (start_month - 1 + t) % 12 + 1                     # 달력 월(1~12)
        do = (m == 12) if rebal == "Y" else (m in (3, 6, 9, 12))
        if do:
            new = V * w
            cost = float((np.abs(new - v) * TC).sum())
            turn += float(np.abs(new - v).sum() / 2 / V)
            V -= cost; v = V * w
        nav.append(V)
    nav = np.array(nav); yrs = len(r) / 12
    cagr = (nav[-1] / nav[0]) ** (1 / yrs) - 1
    mdd = float((nav / np.maximum.accumulate(nav) - 1).min())
    return cagr, turn / yrs, mdd

print("D1 합성 자료 120개월, 칸별 편도 비용 코인 0.3%·나머지 0.05%")
print("씨앗 | 연1회 연수익 | 분기 연수익 | 연1회 회전율 | 분기 회전율 | 연1회 낙폭 | 분기 낙폭")
for seed in (22, 32, 42):
    r = make_returns(seed)
    y, q = run(r, D1, "Y"), run(r, D1, "Q")
    print(f"{seed} | {y[0]:.1%} | {q[0]:.1%} | {y[1]:.2f} | {q[1]:.2f} | {y[2]:.1%} | {q[2]:.1%}")

# ── 알트 바스켓: 직전 90일 평균 거래대금 상위 5, 자료가 120일 이상 쌓인 종목만(engine.py features 와 같은 규칙) ──
g = np.random.default_rng(7)
names = [f"ALT{i:02d}" for i in range(18)]
days = 400
listed = g.integers(0, 300, size=18); listed[:6] = 0             # 앞 6개는 처음부터 상장
level = g.lognormal(16, 1.0, size=18)
vol = np.array([[level[j] * g.lognormal(0, .6) if d >= listed[j] else np.nan for j in range(18)] for d in range(days)])
print()
print("월말 | 바스켓(직전 90일 평균 거래대금 상위 5)")
prev = None
for d in range(149, days, 30):                                   # 30일마다를 월말로 본다
    cnt = (~np.isnan(vol[:d + 1])).sum(axis=0)
    av = [j for j in range(18) if cnt[j] >= 120]
    mean90 = {j: np.nanmean(vol[max(0, d - 89):d + 1, j]) for j in av}
    top = sorted(mean90, key=mean90.get, reverse=True)[:5]
    cur = [names[j] for j in top]
    ch = "" if prev is None else f"  (바뀜 {len(set(cur) - set(prev))})"
    print(f"{d:3d}일 | {' '.join(cur)}{ch}"); prev = cur

# ── 유동성 등급: derive.py 와 같은 문턱(30일 중앙 거래대금) ──
def tier(x):
    return "A" if x >= 5e8 else "B" if x >= 5e7 else "C" if x >= 5e6 else "D"
print()
for x in (2.1e9, 5e8, 4.9e8, 1.49e8, 6e7, 8e6, 4.7e6):
    print(f"{x:>15,.0f} → {tier(x)}")
