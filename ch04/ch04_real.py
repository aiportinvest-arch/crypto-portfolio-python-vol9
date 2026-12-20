"""4장(앱 원본 필요): 상관 화면·실험실·국면 화면의 숫자를 파생 JSON으로 다시 세고, 역할을 더하는 표를 결과 csv에서 짠다."""
import csv, json, os, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
DATA = ROOT / "site_book" / "data"
load = lambda n: json.load(open(DATA / f"{n}.json", encoding="utf-8"))
corr, lab, reg, crash = load("corr"), load("lab"), load("regime"), load("crash")

for w in ("m90", "m365"):
    m = np.array([[np.nan if v is None else v for v in row] for row in corr[w]], dtype=float)
    off = m[np.triu_indices(len(m), 1)]; off = off[~np.isnan(off)]
    print(f"상관 화면 {w}: 평균 쌍별 {off.mean():.2f}, 가장 낮은 쌍 {off.min():.2f}, 쌍 {len(off)}개")

# 실험실(corrlab.html:32-50)과 같은 계산: 90일 창, 7일마다 한 점, 위기 = BTC 1년 고점 -30% 아래
sel = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "XMR"]; DN = len(lab["dates"]); n = 90
LR = {}
for k in sel:
    a = lab["assets"][k]; r = np.full(DN, np.nan); c = np.array(a["c"], dtype=float)
    r[a["start"] + 1:a["start"] + len(c)] = np.diff(np.log(c)); LR[k] = r
bt = np.array(lab["assets"]["BTC"]["c"], dtype=float)
crisis = np.array([bt[j] / bt[max(0, j - 364):j + 1].max() - 1 <= -0.3 for j in range(len(bt))])
frames = list(range(DN - 1, n - 1, -7))[::-1]
avg = []
for i in frames:
    v = [np.corrcoef(LR[a][i - n + 1:i + 1], LR[b][i - n + 1:i + 1])[0, 1] for x, a in enumerate(sel) for b in sel[x + 1:]]
    v = [x for x in v if np.isfinite(x)]; avg.append(np.mean(v) if len(v) >= 3 else np.nan)
avg = np.array(avg); cr = np.array([crisis[i] for i in frames])
print(f"\n실험실 90일: 마지막 점 {avg[-1]:.2f}, 위기 주 {cr.sum()}점 평균 {np.nanmean(avg[cr]):.2f}, 그 밖의 주 {(~cr).sum()}점 평균 {np.nanmean(avg[~cr]):.2f}")
first = frames[int(np.argmax(cr))]
print(f"위기 점이 처음 나온 날 {lab['dates'][first]}, 그 점의 90일 창은 {lab['dates'][first - n + 1]}부터")

e, b = LR["ETH"][1:], LR["BTC"][1:]
pts = [(np.corrcoef(e[i - n + 1:i + 1], b[i - n + 1:i + 1])[0, 1], np.cov(e[i - n + 1:i + 1], b[i - n + 1:i + 1])[0, 1] / b[i - n + 1:i + 1].var(ddof=1)) for i in range(n - 1, len(e), 7)]
pts = np.array(pts)
print(f"ETH 대 BTC 90일 롤링(7일마다 {len(pts)}점): 상관 {pts[:, 0].min():.2f}~{pts[:, 0].max():.2f}, 베타 {pts[:, 1].min():.2f}~{pts[:, 1].max():.2f}, 마지막 상관 {pts[-1, 0]:.2f}·베타 {pts[-1, 1]:.2f}")

print("\n국면 화면(regime.json): 국면별 일수 비중, BTC 변동성, 상위 10개 평균 90일 상관")
for k in ("calm_up", "normal_up", "stormy_up", "calm_down", "normal_down", "stormy_down"):
    s = reg["stats"][k]; print(f"  {k:12s}{s['share']:>7.1%}{s['vol_ann']:>8.0%}{s['avg_corr_top10']:>7.2f}")

print("\n동반 급락(crash.json, 그날 거래된 코인 중 -10% 이하 비율 1위 다섯 날)")
for d in crash["top_days"][:5]:
    print(f"  {d['date']} 비율 {d['share']:.0%} (코인 {d['n']}개), BTC {d['btc']:+.1%}")

with open(ROOT / "results" / "design_v2.csv", encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if r["ovl"] == "O0" and r["sat"] == "S0" and r["rebal"] == "Q"]
x = {}
for r in rows: x.setdefault(r["core"], r)
print("\n역할을 더할 때(설계 2018~2021, 정적·분기)")
print(f"{'코어':7s}{'코인':>5s}{'연수익':>8s}{'변동성':>8s}{'최대낙폭':>9s}{'CER':>8s}{'상승포획':>8s}{'하락포획':>8s}")
share = {"K_BTC": 1.0, "K_BE73": 1.0, "K_CAP": 1.0, "AW_H": 0.8, "AW_G": 0.7}
for k, s in share.items():
    g = lambda c: float(x[k][c])
    print(f"{k:7s}{s:>5.0%}{g('cagr'):>8.1%}{g('vol'):>8.1%}{g('mdd'):>9.1%}{g('cer'):>8.3f}{g('upcap'):>8.2f}{g('dncap'):>8.2f}")
print(f"AW_G 변동성 / K_CAP 변동성 = {float(x['AW_G']['vol']) / float(x['K_CAP']['vol']):.2f} (코인 몫 0.70)")
