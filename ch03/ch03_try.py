"""3장: 꼬리(VaR·CVaR·정규 VaR), 깊이·길이·꼬리 지표, CER을 합성 자료로 다시 센다(numpy·표준 라이브러리)."""
import math, sys
from statistics import NormalDist
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")


def norm_inv(p):
    """engine2.js normInv(Acklam 근사)를 옮김."""
    a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239]
    b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572]
    c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783]
    d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > 1 - pl: return -norm_inv(1 - p)
    q = p - 0.5; r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def quantile(x, p):
    """engine.js quantile 과 같은 선형 보간(정렬 후 (n-1)p 자리)."""
    s = np.sort(x); h = (len(s) - 1) * p; lo = int(math.floor(h))
    return s[lo] + (h - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])


def tail(close, h, q):
    """engine2.js tail: 겹치는 h일 누적 단순수익률의 하위 분위수·평균 초과손실·정규 가정 VaR."""
    lr = np.diff(np.log(close)); cs = np.concatenate([[0], np.cumsum(lr)])
    s = np.expm1(cs[h:] - cs[:-h])
    v = quantile(s, 1 - q); bad = s[s <= v]
    return dict(n=len(s), var=v, cvar=bad.mean(), exceed=len(bad), normal=s.mean() + s.std(ddof=1) * norm_inv(1 - q), worst=s.min())


print(f"normInv(0.05) = {norm_inv(0.05):.6f}, normInv(0.01) = {norm_inv(0.01):.6f}, 표준 라이브러리 {NormalDist().inv_cdf(0.05):.6f}")

rng = np.random.default_rng(5)
N = 3 * 365
r = 0.002 + rng.standard_t(3, N) * 0.022           # 꼬리가 두꺼운 합성 일 수익률(실제 가격 아님)
close = 100 * np.cumprod(np.concatenate([[1], 1 + r]))
t = tail(close, 30, 0.95)
print("\n== 30일 꼬리(신뢰수준 95%) ==")
for k, lab in (("n", "표본 수(겹치는 30일 창)"), ("var", "VaR(하위 5% 분위수)"), ("cvar", "CVaR(그보다 나쁜 창의 평균)"),
               ("normal", "정규 가정 VaR"), ("exceed", "초과 창 수"), ("worst", "최악 창")):
    print(f"{lab:28s}{t[k]:>10.1%}" if isinstance(t[k], float) else f"{lab:28s}{t[k]:>10d}")
print(f"독립인 30일 덩어리는 {N // 30}개뿐")

# engine.py metrics 의 깊이·길이·꼬리 지표(월말은 30일마다로 근사)
nav = close / close[0]; dd = nav / np.maximum.accumulate(nav) - 1
under = longest = 0
for x in dd:
    under = under + 1 if x < 0 else 0; longest = max(longest, under)
roll = nav[365:] / nav[:-365] - 1
mdd_m = dd[29::30]
print("\n== 위험 지표 ==")
print(f"{'최대낙폭(깊이)':20s}{dd.min():>9.1%}")
print(f"{'가장 긴 수중(길이)':20s}{longest:>8d}일")
print(f"{'최악의 12개월(꼬리)':20s}{roll.min():>9.1%}")
print(f"{'12개월 손실 비율':20s}{(roll < 0).mean():>9.1%}")
print(f"{'궤양 지수(월말 낙폭)':20s}{math.sqrt((mdd_m ** 2).mean()):>9.3f}")


def cer(mr, gamma=3.0):
    return mr.mean() * 12 - gamma / 2 * mr.var(ddof=1) * 12


print("\n== 평균이 같은 월 수익률 세 줄의 CER(γ=3) ==")
print(f"{'월 표준편차':>10s}{'연 변동성':>10s}{'산술 연수익':>12s}{'CER':>9s}")
base = rng.standard_normal(120); base = (base - base.mean()) / base.std(ddof=1)
for sd in (0.03, 0.07, 0.17):
    mr = 0.015 + base * sd
    print(f"{sd:>10.0%}{sd * math.sqrt(12):>10.1%}{mr.mean() * 12:>12.1%}{cer(mr):>9.3f}")
