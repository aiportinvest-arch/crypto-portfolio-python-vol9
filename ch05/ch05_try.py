"""5장: 코인 몫이 위험과 CER 순위를 정한다(합성 가정값).
표준 라이브러리만 쓴다. 숫자는 실제 시장값이 아니라 가정값이다.
"""
import math

NAMES = ["BTC", "ETH", "ALT", "GOLD", "CASH"]
VOL = [0.70, 0.85, 1.00, 0.15, 0.01]          # 연 변동성(가정)
CORR = [[1.00, 0.80, 0.75, 0.10, 0.00],
        [0.80, 1.00, 0.80, 0.10, 0.00],
        [0.75, 0.80, 1.00, 0.10, 0.00],
        [0.10, 0.10, 0.10, 1.00, 0.00],
        [0.00, 0.00, 0.00, 0.00, 1.00]]
CORES = {"AW_H 집중(80)": [.50, .25, .05, .10, .10],
         "AW_G 성장(70)": [.40, .20, .10, .15, .15],
         "AW_M 균형(55)": [.30, .15, .10, .20, .25],
         "AW_C 보수(40)": [.25, .10, .05, .25, .35],
         "AW_L 방어(20)": [.15, .05, .00, .25, .55]}


def cov_from(vols, corr):                      # engine.js covFrom
    return [[vi * vj * corr[i][j] for j, vj in enumerate(vols)]
            for i, vi in enumerate(vols)]


def port_vol(w, cov):                          # engine.js portVol
    n = len(w)
    v = sum(w[i] * w[j] * cov[i][j] for i in range(n) for j in range(n))
    return math.sqrt(max(v, 0.0))


def risk_contrib(w, cov):                      # engine.js riskContrib
    s = [sum(wj * cov[i][j] for j, wj in enumerate(w))
         for i in range(len(w))]
    v = sum(wi * si for wi, si in zip(w, s))
    return [wi * si / v if v > 0 else 0.0 for wi, si in zip(w, s)]


COV = cov_from(VOL, CORR)
print("1) 코어별 변동성과 위험 기여(가정값)")
print("코어 | 변동성 | BTC | ETH | ALT | 금 | 현금 | 코인 합")
for name, w in CORES.items():
    rc = risk_contrib(w, COV)
    cells = " | ".join(f"{x:5.1%}" for x in rc)
    print(f"{name} | {port_vol(w, COV):5.1%} | {cells} | "
          f"{sum(rc[:3]):5.1%}")

# 2) CER = 평균 - (γ/2)·분산 (engine.py metrics 와 같은 꼴, γ=3)
#    코인 칸 하나(연 변동성 SIG_C)와 금·현금 칸 하나로 줄여 본다.
SIG_C, MU_S, SIG_S, RHO, GAMMA = 0.75, 0.03, 0.06, 0.05, 3.0


def cer(c, mu_c):
    mu = c * mu_c + (1 - c) * MU_S
    var = ((c * SIG_C) ** 2 + ((1 - c) * SIG_S) ** 2
           + 2 * c * (1 - c) * RHO * SIG_C * SIG_S)
    return mu - GAMMA / 2 * var


print("\n2) 코인 몫별 CER: 코인 기대수익 가정만 바꿨다")
SHARES = [0.20, 0.40, 0.55, 0.70, 0.80]
print("코인 기대수익 | " + " | ".join(f"{c:.0%}" for c in SHARES)
      + " | CER 최고 몫")
for mu_c in (0.60, 0.30, 0.05):
    vals = [cer(c, mu_c) for c in SHARES]
    best = SHARES[vals.index(max(vals))]
    star = (mu_c - MU_S) / (GAMMA * SIG_C ** 2)   # 대략의 최적 몫
    print(f"연 {mu_c:4.0%} | " + " | ".join(f"{v:+.3f}" for v in vals)
          + f" | {best:.0%} (연속해 풀면 약 {star:.0%})")


# 3) engine2.js 의 mulberry32 를 옮긴 것: 같은 씨앗이면 같은 수열
def mulberry32(seed):
    a = seed & 0xFFFFFFFF

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt


g = mulberry32(42)
print("\n3) mulberry32(42) 처음 세 수:",
      ", ".join(f"{g():.6f}" for _ in range(3)))
g = mulberry32(42)
best = None
for _ in range(3000):                          # randomPortfolios 와 같은 뽑기
    e = [-math.log(1 - g()) for _ in NAMES]
    w = [x / sum(e) for x in e]
    v = port_vol(w, COV)
    if best is None or v < best[0]:
        best = (v, w)
v, w = best
print(f"무작위 3,000개 중 최소 변동성 {v:.1%}: "
      + ", ".join(f"{n} {x:.1%}" for n, x in zip(NAMES, w)))
