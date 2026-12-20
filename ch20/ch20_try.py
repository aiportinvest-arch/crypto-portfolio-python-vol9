"""20장: engine2.js regimeLabels·fwdStats·transitions 를 파이썬으로 옮겨(derive.py labels_of 와 같은 식) 합성 가격에 붙인다.
합성 자료(numpy). 국면별 '이후 30일' 통계가 겹치는 창 때문에 얼마나 쉽게 부풀려지는지 본다.
"""
import bisect, math
import numpy as np

REG = ["up_calm", "up_stormy", "mixed_calm", "mixed_stormy", "down_calm", "down_stormy"]

def sma(c, n):
    o = np.full(len(c), np.nan); s = np.cumsum(c)
    o[n - 1:] = (s[n - 1:] - np.concatenate([[0], s[:-n]])) / n
    return o

def regime_labels(c):
    n = len(c); s50, s200 = sma(c, 50), sma(c, 200)
    lr = np.concatenate([[np.nan], np.diff(np.log(c))]); vol = np.full(n, np.nan)
    for i in range(30, n): vol[i] = np.std(lr[i - 29:i + 1], ddof=1) * math.sqrt(365)
    lab, seen = [None] * n, []
    for i in range(n):
        if not np.isnan(vol[i]): bisect.insort(seen, vol[i])          # 그날까지의 변동성만 정렬해 모은다
        if np.isnan(s200[i]) or i < 220 or len(seen) < 365: continue
        m = len(seen); p = (m - 1) * 0.5; f = int(p)
        med = seen[f] + (seen[f + 1] - seen[f]) * (p - f) if f + 1 < m else seen[f]
        sl = s50[i] - s50[i - 20]
        tr = "up" if c[i] > s200[i] and sl > 0 else "down" if c[i] < s200[i] and sl < 0 else "mixed"
        lab[i] = f"{tr}_{'calm' if vol[i] <= med else 'stormy'}"
    return lab

def fwd_stats(c, lab, L, h):
    s = [c[i + h] / c[i] - 1 for i in range(len(c) - h) if lab[i] == L]
    allv = [c[i + h] / c[i] - 1 for i in range(len(c) - h) if lab[i] is not None]
    if not s: return None
    up = sum(x > 0 for x in s) / len(s); p0 = sum(x > 0 for x in allv) / len(allv)
    neff = max(1, len(s) // h); z = (up - p0) / math.sqrt(p0 * (1 - p0) / neff)
    z_naive = (up - p0) / math.sqrt(p0 * (1 - p0) / len(s))      # 겹침을 무시하고 날 수를 그대로 표본으로 센 z
    return len(s), neff, up, p0, z, z_naive

def stay(lab):
    runs = {L: [] for L in REG}; cur, ln = None, 0
    for x in lab:
        if x == cur: ln += 1
        else:
            if cur: runs[cur].append(ln)
            cur, ln = x, (1 if x else 0)
    if cur: runs[cur].append(ln)
    return {L: (np.mean(v) if v else float("nan")) for L, v in runs.items()}

rng = np.random.default_rng(20)
r = rng.standard_t(4, 1826) * 0.025 + 0.0005                         # 꼬리가 두꺼운 합성 일 수익률 5년
r[600:700] *= 2.2; r[1200:1300] -= 0.004                             # 거친 구간 하나, 내리는 구간 하나
c = 100 * np.exp(np.cumsum(r))
lab = regime_labels(c); sty = stay(lab)
print("라벨 붙은 날:", sum(x is not None for x in lab), "/ 앞에서 빈 날:", next(i for i, x in enumerate(lab) if x))
print("국면 | 날 수 | 평균 체류(일) | 30일 뒤 상승 비율 | 유효 n | z | 겹침 무시 z | 1.96 넘음")
for L in REG:
    s = fwd_stats(c, lab, L, 30)
    if s is None: print(f"{L} | 0"); continue
    n, neff, up, p0, z, zn = s
    print(f"{L} | {n} | {sty[L]:.1f} | {up:.1%} | {neff} | {z:+.2f} | {zn:+.2f} | {'예' if abs(z) >= 1.96 else '아니오'}")
print(f"전체 기준선(30일 뒤 상승 비율): {s[3]:.1%}")
