"""2장: 수집기의 거름망으로 유니버스를 고르고, 종가·고저가 변동성 추정치 셋을 견준다(합성 자료, numpy만)."""
import math, re, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

# binance_vision.py 의 규칙을 줄여 옮김(목록은 일부만)
STABLE = {"USDC", "FDUSD", "TUSD", "DAI", "PAXG", "WBTC", "WBETH"}
NON_CRYPTO = {"AAPLB", "XAUT", "SPYB"}
STABLE |= NON_CRYPTO
LEVER = re.compile(r"(UP|DOWN|BULL|BEAR)USDT$")

# 지어낸 종목: (기호, 지난달 거래대금 합계(백만), 그 달 일봉 개수)
listing = [("BTCUSDT", 31000, 31), ("ETHUSDT", 33000, 31), ("SOLUSDT", 9000, 31), ("XRPUSDT", 12000, 31),
           ("DOGEUSDT", 4000, 31), ("ADAUSDT", 5000, 31), ("NEWUSDT", 15000, 9), ("USDCUSDT", 40000, 31),
           ("FDUSDUSDT", 25000, 31), ("PAXGUSDT", 900, 31), ("WBTCUSDT", 700, 31), ("AAPLBUSDT", 300, 31),
           ("XAUTUSDT", 200, 31), ("BTCUPUSDT", 100, 31), ("ETHDOWNUSDT", 80, 31), ("BTCEUR", 2000, 31), ("ETHBTC", 3000, 31)]

cand = [x for x in listing if x[0].endswith("USDT") and x[0][:-4] not in STABLE and not LEVER.search(x[0])]
ranked = sorted([x for x in cand if x[2] >= 25], key=lambda x: -x[1])
print(f"목록 {len(listing)}개 → USDT 후보 {len(cand)}개 → 25일 이상 {len(ranked)}개")
print("빠진 것:", ", ".join(x[0] for x in listing if x not in cand), "/ 상장 첫 달:", ", ".join(x[0] for x in cand if x[2] < 25))
print("순위:", " > ".join(x[0][:-4] for x in ranked))

# 하루 안의 경로를 steps 칸으로 그린 가상 일봉 90개. 참 변동성 60%(연, 365일)
rng = np.random.default_rng(3)
SIG, DAYS = 0.60, 90


def ohlc(steps):
    s = SIG / math.sqrt(365) / math.sqrt(steps)
    o, h, l, c = [], [], [], []; p = 100.0
    for _ in range(DAYS):
        path = p * np.exp(np.cumsum(rng.normal(-0.5 * s * s, s, steps)))
        o.append(p); h.append(max(p, path.max())); l.append(min(p, path.min())); c.append(path[-1]); p = path[-1]
    return map(np.array, (o, h, l, c))


def estimators(o, h, l, c):
    """derive.py:81-84 와 같은 식. 종가 대 종가, 파킨슨, 가먼·클라스."""
    r = np.diff(np.log(np.concatenate([[o[0]], c])))
    hl, oc = np.log(h / l), np.log(c / o)
    cc = r.std(ddof=1) * math.sqrt(365)
    park = math.sqrt((hl ** 2).mean() / (4 * math.log(2)) * 365)
    gk = math.sqrt((0.5 * hl ** 2 - (2 * math.log(2) - 1) * oc ** 2).mean() * 365)
    return cc, park, gk


print(f"\n참 변동성 {SIG:.0%}, 90일, 한 번 그린 경로")
print(f"{'하루 칸 수':>10s}{'종가대종가':>12s}{'파킨슨':>10s}{'가먼클라스':>12s}{'파킨슨/종가':>12s}")
for steps in (1440, 96, 24):
    cc, pk, gk = estimators(*ohlc(steps))
    print(f"{steps:>10d}{cc:>12.1%}{pk:>10.1%}{gk:>12.1%}{pk / cc:>12.2f}")

print(f"\n같은 실험 200번 평균(하루 96칸): 추정치의 평균과 흩어짐")
res = np.array([estimators(*ohlc(96)) for _ in range(200)])
for name, col in zip(("종가대종가", "파킨슨", "가먼클라스"), res.T):
    print(f"{name:10s} 평균 {col.mean():.1%}  표준편차 {col.std():.1%}  참값과 차이 {col.mean() - SIG:+.1%}p")
