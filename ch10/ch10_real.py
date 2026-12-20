"""10장: (1) 교차 자산 포트폴리오 화면의 계산을 사이트 자료로 다시 하고, (2) 책 시험 결과에서 A 처방 표를 다시 읽는다(앱 원본 필요)."""
import os, sys, csv, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "site_book/data"
risk = json.loads((D / "risk.json").read_text(encoding="utf-8"))["assets"]
corr = json.loads((D / "corr.json").read_text(encoding="utf-8"))

picks = [("BTC", .40), ("ETH", .20), ("SOL", .10)]
vols = [risk[a]["vol365"] for a, _ in picks]; w = [x for _, x in picks]
ix = [corr["assets"].index(a) for a, _ in picks]
cov = [[vols[i] * vols[j] * corr["m365"][ix[i]][ix[j]] for j in range(3)] for i in range(3)]
s = [sum(w[j] * cov[i][j] for j in range(3)) for i in range(3)]; var = sum(w[i] * s[i] for i in range(3))
print("화면 입력 BTC 40 · ETH 20 · SOL 10 (주식·채권 0)")
print("  1년 변동성:", ", ".join(f"{a} {v:.2%}" for (a, _), v in zip(picks, vols)))
print("  365일 상관: BTC-ETH {:.2f}, BTC-SOL {:.2f}, ETH-SOL {:.2f}".format(cov[0][1] / vols[0] / vols[1], cov[0][2] / vols[0] / vols[2], cov[1][2] / vols[1] / vols[2]))
print(f"  포트폴리오 변동성 {math.sqrt(var):.1%}, 위험 비중 " + " / ".join(f"{w[i] * s[i] / var:.0%}" for i in range(3)))
stress = sum(x * risk[a]["worst_week"] for a, x in picks)
print(f"  스트레스(최악의 주 동시): {stress:.4f} x 100000 = {stress * 1e5:,.0f}")

R = ROOT / "results"
def rows(name): return list(csv.DictReader(open(R / name, encoding="utf-8-sig")))
f = lambda x: float(x)

print("\n설계 구간 A 후보 CER 상위 6(후보 수 %d)" % sum(r["profile"] == "A" for r in rows("design_v2.csv")))
A = sorted([r for r in rows("design_v2.csv") if r["profile"] == "A"], key=lambda r: -f(r["cer"]))
for r in A[:6]:
    print(f"  {r['core']}-{r['ovl']}-{r['sat']}-{r['rebal']}: 연수익 {f(r['cagr']):.1%} 변동성 {f(r['vol']):.1%} MDD {f(r['mdd']):.1%} CER {f(r['cer']):.3f}")

print("\n채택 판정(정적 대비)")
for r in rows("adoption_v2.csv"):
    if r["profile"] == "A":
        print(f"  {r['tag']} {r['core']}-{r['ovl']}-{r['sat']}: 보류 CER 차 {r['dcer_h']}, 낙폭 감소 {r['mdd_cut_h']}, 실거래 CER 차 {r['dcer_live']} -> {'채택' if r['adopted'] == 'True' else '-'}")

print("\n보류·실거래 성적")
H = rows("holdout_live_v2.csv")
for tag, core, ovl in (("cand1", "AW_G", "OT"), ("static", "AW_G", "O0"), ("btc_hold", "K_BTC", "O0")):
    for win, veh in (("holdout", "coin"), ("live_etf", "etf")):
        r = [x for x in H if x["tag"] == tag and x["core"] == core and x["window"] == win and x["vehicle"] == veh][0]
        print(f"  {tag:<8} {win:<8} {veh}: 연수익 {f(r['cagr']):6.1%} 변동성 {f(r['vol']):5.1%} MDD {f(r['mdd']):6.1%}"
              f" CER {f(r['cer']):6.3f} 나쁜12개월 {f(r['worst12']):6.1%} 포획 {f(r['upcap']):.3f}/{f(r['dncap']):.3f}")

print("\n코인 편도 비용 민감도(A, 코인 수단)")
for r in rows("cost_sens_v2.csv"):
    if r["profile"] == "A":
        print(f"  {f(r['tc']):.1%} {r['window']:<8} 연수익 {f(r['cagr']):.1%}")

print("\n부트스트랩(BTC 보유 대비 일 수익률 차 연환산, 95% 구간)")
for r in rows("bootstrap_v2.csv"):
    if r["profile"] == "A":
        print(f"  {r['window']:<8} 평균 {f(r['mean_excess_vs_btc']):.1%}  [{f(r['lo']):.1%}, {f(r['hi']):.1%}]")

print("\n총자산 60·40 + A 주머니(현물 ETF 수단), 실거래 구간")
for r in rows("pocket_curve_v2.csv"):
    if r["profile"] == "A" and r["window"] == "live_etf":
        print(f"  주머니 {f(r['pocket']):5.1%}: 연수익 {f(r['cagr']):.1%} 변동성 {f(r['vol']):.1%} MDD {f(r['mdd']):.1%} CER {f(r['cer']):.4f}")
