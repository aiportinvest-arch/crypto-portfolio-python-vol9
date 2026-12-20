"""23장: 사이트 사본의 lab.json 으로 engine2.js 의 timeMachine·allStarts·bootDCA 를 파이썬으로 다시 계산해
타임머신·분할 대 일시 화면의 숫자와 맞춰 본다. 난수는 mulberry32 를 그대로 옮겨 같은 수열을 쓴다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 site_book/)를 지정한다. 읽기만 한다.
"""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
LB = json.load(open(Path(os.environ["AIPORT_ROOT"]) / "site_book" / "data" / "lab.json", encoding="utf-8"))

def rng(seed):                                   # engine2.js:6 mulberry32
    a = seed & 0xFFFFFFFF
    imul = lambda x, y: (x * y) & 0xFFFFFFFF
    def f():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF; t = a
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return f

def quantile(a, q):                              # engine.js:7
    s = sorted(a); p = (len(s) - 1) * q; i = math.floor(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]

def metrics(r):                                  # engine2.js:33-38 중 쓰는 값
    eq = [1.0]
    for x in r: eq.append(eq[-1] * (1 + x))
    pk, mdd, under, longest = 1.0, 0.0, 0, 0
    for v in eq:
        if v >= pk: pk, under = v, 0
        else: under += 1; longest = max(longest, under)
        mdd = min(mdd, v / pk - 1)
    return eq[-1], eq[-1] ** (365 / len(r)) - 1, mdd, longest

def time_machine(c, s, dca_months=12):           # engine2.js:107-113
    seg = c[s:]; end, cagr, mdd, longest = metrics([seg[i + 1] / seg[i] - 1 for i in range(len(seg) - 1)])
    below = sum(1 for x in seg if x < seg[0])
    n = min(dca_months, (len(seg) - 1) // 30 + 1); units = sum((1 / n) / seg[k * 30] for k in range(n))
    return dict(end=end, cagr=cagr if len(seg) > 365 else None, mdd=mdd, longest=longest,
                below=below / len(seg), dca=units * seg[-1], days=len(seg) - 1)

def boot_dca(c, months, paths=1000, block=7, seed=7, lookback=3 * 365):   # engine2.js:92-104
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)][-lookback:]
    g = rng(seed); D = months * 30; lumps, dcas = [], []
    for _ in range(paths):
        path = []
        while len(path) < D:
            s = math.floor(g() * (len(lr) - block))
            for k in range(block):
                if len(path) < D: path.append(lr[s + k])
        lump, dca = 1.0, 0.0
        for m in range(months):
            dca += 1 / months; f = math.exp(sum(path[m * 30:(m + 1) * 30])); lump *= f; dca *= f
        lumps.append(lump); dcas.append(dca)
    return lumps, dcas, len(lr)

a = LB["assets"]["BTC"]; c = a["c"]; dates = LB["dates"][a["start"]:a["start"] + len(c)]
r = time_machine(c, 0); amt = 10000
starts = [c[-1] / c[s] - 1 for s in range(len(c) - 30)]          # allStarts(c, 30)
print(f"타임머신 BTC, 시작 {dates[0]}, 금액 {amt:,}")
print(f"현재 가치 {amt * r['end']:,.0f} · 연간 수익률 {r['cagr']:+.1%} · 최대 낙폭 {r['mdd']:.0%}")
print(f"피크 아래 가장 긴 시간 {r['longest']}일 · 시작가 아래 날 {r['below']:.0%} · 12개월 분할 {amt * r['dca']:,.0f} · 보유 {r['days']}일")
print(f"모든 시작일 {len(starts)}개 중 손실 {sum(x < 0 for x in starts) / len(starts):.0%}")
print()
lumps, dcas, n = boot_dca(c, 12); m = 12000
print(f"bootDCA 12개월, 재료 일 수익률 {n}개(lookbackDays 1095 중), 1,000경로, 씨앗 7, 금액 {m:,}")
for name, q in (("나쁜 경우(5%)", .05), ("중앙값", .5), ("좋은 경우(95%)", .95)):
    print(f"{name} 일시 {m * quantile(lumps, q):,.0f} · 분할 {m * quantile(dcas, q):,.0f}")
print(f"분할이 앞선 경로 {sum(d > l for d, l in zip(dcas, lumps)) / 1000:.1%} · "
      f"손실 확률 일시 {sum(x < 1 for x in lumps) / 1000:.1%} 분할 {sum(x < 1 for x in dcas) / 1000:.1%}")

# 그림 23-3: 실거래 구간 코인 직접 − 현물 ETF 연수익 차이(반올림 전)
import csv
H = list(csv.DictReader(open(Path(os.environ["AIPORT_ROOT"]) / "results" / "aw_holdout_live_v3.csv", encoding="utf-8")))
print()
print("후보 | 코인 연수익 | ETF 연수익 | 차(%p)")
for r in H:
    if r["window"] == "live_etf" and r["vehicle"] == "coin" and r["tag"].startswith("cand"):
        e = next(x for x in H if x["window"] == "live_etf" and x["vehicle"] == "etf" and x["profile"] == r["profile"] and x["tag"] == r["tag"])
        print(f"{r['alloc']}·{r['rebal']} | {float(r['cagr']):.2%} | {float(e['cagr']):.2%} | {(float(r['cagr']) - float(e['cagr'])) * 100:.2f}")
