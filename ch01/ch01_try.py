"""1장: 365일 달력으로 연수익·변동성·최대낙폭을 세고, 낙폭 에피소드를 뽑는다(합성 자료, numpy만)."""
import sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

rng = np.random.default_rng(7)
N = 4 * 365 + 1                                   # 2018-01-01부터 4년치 달력 일
dates = np.datetime64("2018-01-01") + np.arange(N)

# 합성 '비트코인 대역': 오르는 국면과 내리는 국면이 번갈아 온다(실제 가격 아님)
mu = np.where((np.arange(N) // 240) % 2 == 0, 0.006, -0.003)
btc = mu + rng.standard_t(4, N) * 0.02
btc = np.clip(btc, -0.5, 0.5)
gold = 0.0002 + rng.normal(0, 0.009, N)           # 합성 금
cash = np.full(N, 0.00011)                        # 연 4% 안팎 현금


def metrics(r, ann=365):
    """engine2.js metrics 를 옮김: 자산 곡선, 기하 연수익, 변동성, 최대낙폭, 가장 긴 수중 일수."""
    eq = np.concatenate([[1.0], np.cumprod(1 + r)])
    pk, mdd, under, longest = 1.0, 0.0, 0, 0
    for v in eq:
        if v >= pk: pk, under = v, 0
        else: under += 1; longest = max(longest, under)
        mdd = min(mdd, v / pk - 1)
    yrs = len(r) / ann
    return dict(cagr=eq[-1] ** (1 / yrs) - 1, vol=r.std(ddof=1) * np.sqrt(ann), mdd=mdd, longest=longest, eq=eq)


def mix(weights, every=91, tc=0.003):
    """코인·금·현금을 every 일마다 목표 비중으로 되돌린다. 코인 몫만 편도 0.3% 비용."""
    R = np.column_stack([btc, gold, cash]); w = np.array(weights)
    v = w * (1 - tc * w[0]); out = []; prev = v.sum()
    for i in range(N):
        v = v * (1 + R[i]); nav = v.sum()
        if (i + 1) % every == 0:
            new = nav * w; cost = abs(new[0] - v[0]) * tc; v = (nav - cost) * w
        out.append(v.sum() / prev - 1); prev = v.sum()
    return np.array(out)


def episodes(close, k=5):
    """derive.py episodes 를 옮김: 물속에 들어간 날부터 다시 고점에 닿는 날까지를 한 에피소드로."""
    dd = close / np.maximum.accumulate(close) - 1; eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0: j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append(dict(peak=dates[s], trough=dates[t], depth=dd[t], down=int(t - s),
                            rec=dates[j] if j < n else None, under=int((j if j < n else n - 1) - s)))
            i = j
        else: i += 1
    return sorted(eps, key=lambda e: e["depth"])[:k]


def cer_monthly(r, gamma=3.0):
    """engine.py metrics 의 CER: 월 수익률 평균 x12 - gamma/2 x 월 분산 x12 (30일을 한 달로 근사)."""
    eq = np.cumprod(1 + r); m = eq[29::30]; mr = m[1:] / m[:-1] - 1
    return mr.mean() * 12 - gamma / 2 * mr.var(ddof=1) * 12


a, b = metrics(btc, 365), metrics(btc, 252)
print("== 같은 일 수익률, 연율화 달력만 바꿈 ==")
print(f"{'지표':8s}{'365일':>10s}{'252일':>10s}")
for k in ("cagr", "vol", "mdd"):
    print(f"{k:8s}{a[k]:>10.1%}{b[k]:>10.1%}")

m = mix([0.40, 0.25, 0.35]); c = metrics(m)
print("\n== 비트코인 대역 100% 대 코인40·금25·현금35(91일마다 되돌림) ==")
print(f"{'배분':10s}{'연수익':>8s}{'변동성':>8s}{'최대낙폭':>9s}{'수중(일)':>9s}{'CER':>8s}")
for name, r, x in (("BTC 100", btc, a), ("혼합", m, c)):
    print(f"{name:10s}{x['cagr']:>8.1%}{x['vol']:>8.1%}{x['mdd']:>9.1%}{x['longest']:>9d}{cer_monthly(r):>8.3f}")

print("\n== 비트코인 대역의 가장 깊었던 낙폭 다섯 번 ==")
print(f"{'고점':12s}{'저점':12s}{'낙폭':>7s}{'저점까지':>8s}  {'회복':12s}{'물속':>6s}")
for e in episodes(a["eq"][1:]):
    rec = str(e["rec"]) if e["rec"] is not None else "미회복"
    print(f"{str(e['peak']):12s}{str(e['trough']):12s}{e['depth']:>7.1%}{e['down']:>8d}  {rec:12s}{e['under']:>6d}")
print(f"\n가장 긴 수중(다섯 번 중 최대) {max(e['under'] for e in episodes(a['eq'][1:]))}일, metrics 의 longest {a['longest']}일")
