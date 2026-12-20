"""23장 직접 해 볼 것: engine2.js 의 timeMachine·bootDCA 와 책 시험 엔진의 상대 밴드 규칙을 합성 자료로 돌린다.
가상 비트코인 일 종가(3년)와 가상 월 수익률을 쓴다(실제 성과 아님). 난수는 mulberry32(engine2.js:6)를 옮겼다.
"""
import math
import numpy as np

def rng(seed):
    a = seed & 0xFFFFFFFF
    imul = lambda x, y: (x * y) & 0xFFFFFFFF
    def f():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF; t = a
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return f

def time_machine(c, s, dca_months=12):
    seg = c[s:]; eq = seg / seg[0]
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    n = min(dca_months, (len(seg) - 1) // 30 + 1)
    units = sum((1 / n) / seg[k * 30] for k in range(n))
    cagr = eq[-1] ** (365 / (len(seg) - 1)) - 1 if len(seg) > 365 else None
    return eq[-1], cagr, mdd, float((seg < seg[0]).mean()), units * seg[-1]

def boot_dca(c, months, block=7, paths=1000, seed=7):
    lr = np.diff(np.log(c))[-3 * 365:]; g = rng(seed); D = months * 30; L, Dc = [], []
    for _ in range(paths):
        path = []
        while len(path) < D:
            s = math.floor(g() * (len(lr) - block)); path += list(lr[s:s + block])
        f = np.exp(np.add.reduceat(np.array(path[:D]), np.arange(0, D, 30)))
        lump = float(np.prod(f)); dca = 0.0
        for m in range(months): dca = (dca + 1 / months) * f[m]
        L.append(lump); Dc.append(dca)
    L, Dc = np.array(L), np.array(Dc)
    return np.median(L), np.median(Dc), (Dc > L).mean(), (L < 1).mean(), (Dc < 1).mean()

# 가상 비트코인: 하루 변동성 3.5%, 국면이 바뀌는 평균(상승·하락) — 1,096일
g = np.random.default_rng(23)
drift = np.repeat(g.choice([.004, -.003], size=8), 137)[:1095]
c = 100 * np.exp(np.cumsum(drift + g.normal(0, .035, 1095))); c = np.concatenate([[100], c])
amt = 10000
print("시작(오늘에서 며칠 전) | 끝 가치 | 연수익 | 최대낙폭 | 시작가 아래 날 | 같은 날 12개월 분할")
for back in (900, 730, 540, 365):
    end, cagr, mdd, below, dca = time_machine(c, len(c) - 1 - back)
    cg = "—" if cagr is None else f"{cagr:+.1%}"
    print(f"{back}일 | {amt * end:,.0f} | {cg} | {mdd:.0%} | {below:.0%} | {amt * dca:,.0f}")
losers = np.mean([c[-1] / c[s] - 1 < 0 for s in range(len(c) - 30)])
print(f"모든 시작일 {len(c) - 30}개 중 손실 {losers:.0%}")
print()
for blk in (7, 1):
    ml, md, win, pl, pd_ = boot_dca(c, 12, block=blk)
    print(f"블록 {blk}일: 일시 중앙 {ml:.2f} · 분할 중앙 {md:.2f} · 분할이 앞선 경로 {win:.1%} · 손실 확률 일시 {pl:.1%} 분할 {pd_:.1%}")

# 책 시험 엔진(engine.py run)의 되돌리기 조건: 분기 = 3·6·9·12월, B25 = 목표 2% 넘는 칸 중 하나라도 |현재/목표 − 1| > 0.25
A2 = np.array([.15, .07, .03, .25, .25, .15, .10])
MU = np.array([.02, .022, .022, .007, .003, .004, .002]); SD = np.array([.2, .25, .3, .045, .03, .04, 0])
r = np.clip(np.random.default_rng(5).normal(MU, SD, size=(120, 7)), -.9, None)
for rule in ("Q", "B25"):
    v = A2.copy(); cnt = 0
    for t in range(120):
        v = v * (1 + r[t]); cw = v / v.sum(); m = t % 12 + 1; mask = A2 > .02
        do = (m in (3, 6, 9, 12)) if rule == "Q" else bool((np.abs(cw[mask] / A2[mask] - 1) > .25).any())
        if do: v = v.sum() * A2; cnt += 1
    print(f"A2 {rule}: 120개월 동안 되돌린 횟수 {cnt}")
