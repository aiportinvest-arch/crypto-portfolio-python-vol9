"""21장 직접 해 볼 것: C3 올웨더(합성 자료)의 36개월 인출 시험.
책 시험 엔진(run_aw.py)의 인출 고리와 같은 식으로, 시작 월을 한 달씩 옮긴 창에서
연 3·4·5%를 매달 12분의 1씩 뺀다. 자료는 numpy 로 만든 가상 월 수익률이다(실제 성과 아님).
"""
import numpy as np

SLOTS = ["BTC", "ETH", "ALT", "VTI", "BOND", "GOLD", "CASH"]
C3 = np.array([.09, .05, .01, .20, .40, .10, .15])           # spec_v3 의 C3
MIX = np.array([.7 * .15, .3 * .15, 0, .6 * .85, .4 * .85, 0, 0])  # 같은 코인 15% 단순 혼합
MU = np.array([.025, .030, .030, .007, .003, .004, .002])     # 가상 월 평균
SD = np.array([.20, .25, .30, .045, .030, .040, .000])        # 가상 월 표준편차
N = 101                                                       # 2018-02~2026-06 월 수익률 개수와 같은 길이

def corr():
    c = np.eye(7)
    for i in range(3):
        for j in range(3):
            if i != j: c[i, j] = .7                              # 코인끼리
        c[i, 3] = c[3, i] = .3                                   # 코인-주식
    c[3, 4] = c[4, 3] = -.2                                      # 주식-국채
    return c

def make_returns(seed=21):
    g = np.random.default_rng(seed)
    cov = np.outer(SD, SD) * corr()
    r = g.multivariate_normal(MU, cov, size=N)
    return np.clip(r, -0.9, None)                                # 한 달 −90% 아래는 자름

def run(r, w, every=3):
    """칸별 평가액을 굴리고 every 개월마다 목표 비중으로 되돌린다(비용 없음)."""
    v = w.copy(); nav = [1.0]
    for t in range(len(r)):
        v = v * (1 + r[t])
        if (t + 1) % every == 0: v = v.sum() * w
        nav.append(v.sum())
    nav = np.array(nav)
    return nav[1:] / nav[:-1] - 1, nav

def mdd(nav):
    return float((nav / np.maximum.accumulate(nav) - 1).min())

def windows(mr, rate, n_starts):
    fin, low = [], []
    for st in range(0, n_starts):
        w = 1.0; mn = 1.0
        for k in range(36):
            w = w * (1 + mr[st + k]) - rate / 12; mn = min(mn, w)
        fin.append(w); low.append(mn)
    return np.array(fin), np.array(low)

r = make_returns()
mr, nav = run(r, C3)
mr_mix, nav_mix = run(r, MIX)
print("합성 자료 월", len(mr), "개 · C3 분기 되돌리기(비용 없음)")
print(f"연 변동성  C3 {mr.std(ddof=1) * 12 ** .5:.1%}   단순 혼합 {mr_mix.std(ddof=1) * 12 ** .5:.1%}")
print(f"최대낙폭  C3 {mdd(nav):.1%}   단순 혼합 {mdd(nav_mix):.1%}")
print()
print("연 인출률 | 창 | 끝 중앙 | 하위10% | 최악 | 경로 중 최저 | 1 아래 | 0.8 아래")
for rate in (.03, .04, .05):
    fin, low = windows(mr, rate, len(mr) - 36)               # run_aw.py 와 같은 range(0, len(mr) - 36)
    print(f"{rate:.0%} | {len(fin)} | {np.median(fin):.2f} | {np.percentile(fin, 10):.2f} | {fin.min():.2f} | "
          f"{low.min():.2f} | {(fin < 1).mean():.1%} | {(fin < .8).mean():.1%}")
print()
full = len(mr) - 35                                           # 마지막 달까지 쓰는 창 개수
print(f"range(0, len(mr) - 36) 의 창 수 {len(mr) - 36}, 마지막 달까지 쓸 수 있는 창 수 {full}")
fin66, _ = windows(mr, .04, full)
print(f"연 4%, 빠진 마지막 창의 끝 자산 {fin66[-1]:.2f} (창 {full}개 중앙 {np.median(fin66):.2f})")
