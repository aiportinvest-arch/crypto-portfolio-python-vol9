"""3장(앱 원본 필요): 변동성 원뿔의 꼬리 숫자를 lab.json 으로 다시 세고, 범위 팬·설계 구간 위험 표를 대조한다."""
import csv, json, math, os, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
DATA = ROOT / "site_book" / "data"
lab = json.load(open(DATA / "lab.json", encoding="utf-8"))
fan = json.load(open(DATA / "fan.json", encoding="utf-8"))


def quantile(x, p):
    s = np.sort(x); h = (len(s) - 1) * p; lo = int(math.floor(h))
    return s[lo] + (h - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])


def tail(close, h, q):
    lr = np.diff(np.log(close)); cs = np.concatenate([[0], np.cumsum(lr)])
    s = np.expm1(cs[h:] - cs[:-h]); v = quantile(s, 1 - q); bad = s[s <= v]
    z = -1.6448536269514722 if q == 0.95 else -2.3263478740408408
    return len(s), v, bad.mean(), len(bad), s.mean() + s.std(ddof=1) * z, s.min()


print(f"lab.json: {lab['dates'][0]} ~ {lab['dates'][-1]}, {len(lab['dates'])}일(값은 창 첫 종가 = 100 지수)")
for k in ("BTC", "ETH"):
    c = np.array(lab["assets"][k]["c"], dtype=float)
    n, v, cv, ex, nv, w = tail(c, 30, 0.95)
    print(f"{k} 30일 95%: VaR {v:.1%}, CVaR {cv:.1%}, 정규 VaR {nv:.1%}, 초과 {ex}/{n}, 최악 {w:.1%}, 역사/정규 {v / nv:.2f}배")

print("\n범위 팬(fan.json, 최근 3년·7일 블록·2,000 경로): 30일 끝")
for k in ("BTC", "ETH", "SOL"):
    e = fan["assets"][k]; i = e["days"].index(30)
    print(f"{k}: 5% {e['q']['5'][i]:+.1%}, 중앙 {e['q']['50'][i]:+.1%}, 95% {e['q']['95'][i]:+.1%}, 0 아래 {e['end']['30']['p_loss']:.1%}, -30% 이하 {e['end']['30']['p_down30']:.1%}")

with open(ROOT / "results" / "design_v2.csv", encoding="utf-8") as f:
    D = [r for r in csv.DictReader(f) if r["ovl"] == "O0" and r["sat"] == "S0" and r["rebal"] == "Q"]
seen, rows = set(), []
for r in D:
    if r["core"] not in seen: seen.add(r["core"]); rows.append(r)
print("\n설계 구간(2018~2021) 정적 배분, 분기 리밸런싱: 깊이·길이·꼬리와 CER")
print(f"{'코어':7s}{'연수익':>8s}{'변동성':>8s}{'최대낙폭':>9s}{'궤양':>7s}{'최악12M':>9s}{'손실12M':>8s}{'CER':>8s}")
for r in sorted(rows, key=lambda r: float(r["mdd"])):
    g = lambda k: float(r[k])
    print(f"{r['core']:7s}{g('cagr'):>8.1%}{g('vol'):>8.1%}{g('mdd'):>9.1%}{g('ulcer'):>7.3f}{g('worst12'):>9.1%}{g('loss12'):>8.1%}{g('cer'):>8.3f}")
x = {r["core"]: r for r in rows}
for k in ("K_BTC", "AW_G"):
    g = lambda c: float(x[k][c])
    print(f"{k}: CER {g('cer'):.3f} / 연수익 - 1.5 x 변동성^2 = {g('cagr') - 1.5 * g('vol') ** 2:.3f} / 연수익 - 변동성^2 = {g('cagr') - g('vol') ** 2:.3f}")
