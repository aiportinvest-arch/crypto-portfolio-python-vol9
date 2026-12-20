"""11장: 책 시험 결과에서 B 처방의 후보·채택 판정을 다시 계산하고, 비교 행·총자산 곡선을 읽는다(앱 원본 필요)."""
import os, sys, csv
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정")
    sys.exit(0)
R = Path(os.environ["AIPORT_ROOT"]) / "results"
def rows(name): return list(csv.DictReader(open(R / name, encoding="utf-8-sig")))
f = float

D = sorted([r for r in rows("design_v2.csv") if r["profile"] == "B"], key=lambda r: -f(r["cer"]))
print(f"설계 구간 B 후보 {len(D)}개, CER 상위 5")
for r in D[:5]:
    print(f"  {r['core']}-{r['ovl']}-{r['sat']}: 연수익 {f(r['cagr']):.1%} 변동성 {f(r['vol']):.1%} MDD {f(r['mdd']):.1%} CER {f(r['cer']):.3f}")

H = rows("holdout_live_v2.csv")
def pick(tag, win, veh, core="AW_C"):
    return [x for x in H if x["profile"] == "B" and x["tag"] == tag and x["core"] == core and x["window"] == win and x["vehicle"] == veh][0]

print("\n채택 판정 다시 계산(run_extras.py 와 같은 식)")
for tag in ("cand1", "cand2", "cand3"):
    hc, lc = pick(tag, "holdout", "coin"), pick(tag, "live_etf", "etf")
    hs, ls = pick("static", "holdout", "coin"), pick("static", "live_etf", "etf")
    d_h = f(hc["cer"]) - f(hs["cer"]); cut = 1 - abs(f(hc["mdd"])) / abs(f(hs["mdd"])); d_l = f(lc["cer"]) - f(ls["cer"])
    c2 = d_h >= 0 or (d_h >= -0.03 and cut >= 0.25)
    c3 = d_l >= 0 if d_h >= 0 else ((d_l >= -0.03 and 1 - abs(f(lc["mdd"])) / abs(f(ls["mdd"])) >= 0.25) or d_l >= 0)
    print(f"  {tag} {hc['ovl']}-{hc['sat']}: d_h {d_h:+.4f} 낙폭감소 {cut:.3f} d_l {d_l:+.4f} -> ②{'통과' if c2 else '미달'} ③{'통과' if c3 else '미달'}")

print("\n보류·실거래 성적(B, 비교 행은 profile 이 ref)")
for tag, core in (("cand2", "AW_C"), ("cand1", "AW_C"), ("static", "AW_C"), ("rp", "RP"), ("btc_hold", "K_BTC")):
    for win, veh in (("holdout", "coin"), ("live_etf", "coin"), ("live_etf", "etf")):
        q = [x for x in H if x["profile"] in ("B", "ref") and x["tag"] == tag and x["core"] == core and x["window"] == win and x["vehicle"] == veh]
        if q:
            r = q[0]
            print(f"  {tag:<8} {win:<8} {veh:<4} 연수익 {f(r['cagr']):6.1%} 변동성 {f(r['vol']):5.1%} MDD {f(r['mdd']):6.1%}"
                  f" CER {f(r['cer']):6.3f} 손실12개월 비율 {f(r['loss12']):5.1%} 포획 {f(r['upcap']):.3f}/{f(r['dncap']):.3f} 회전 {f(r['turnover']):.2f}")

print("\n부트스트랩(BTC 보유 대비, 95% 구간)")
for r in rows("bootstrap_v2.csv"):
    if r["profile"] == "B":
        print(f"  {r['window']:<8} 평균 {f(r['mean_excess_vs_btc']):.1%} [{f(r['lo']):.1%}, {f(r['hi']):.1%}]")

print("\n총자산 60·40 + B 주머니(현물 ETF 수단)")
for r in rows("pocket_curve_v2.csv"):
    if r["profile"] == "B" and f(r["pocket"]) in (0, .05, .10, .20, .25):
        print(f"  {r['window']:<8} 주머니 {f(r['pocket']):4.0%}: 연수익 {f(r['cagr']):5.1%} 변동성 {f(r['vol']):5.1%} MDD {f(r['mdd']):6.1%}")
