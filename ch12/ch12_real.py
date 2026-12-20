"""12장: (1) 사이트 실험실 자료로 BTC 변동성 원뿔·30일 꼬리를 다시 계산하고,
(2) 책 시험 결과에서 C 처방·대안·낙폭 계단 덮개·인출 표를 읽는다(앱 원본 필요)."""
import os, sys, csv, json, math, statistics as st
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
lab = json.loads((ROOT / "site_book/data/lab.json").read_text(encoding="utf-8"))
c = lab["assets"]["BTC"]["c"]; lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]


def q(a, p):
    s = sorted(a); x = (len(s) - 1) * p; i = int(x)
    return s[i] + (s[i + 1] - s[i]) * (x - i) if i + 1 < len(s) else s[i]


print(f"BTC 실험실 자료 {lab['dates'][0]} ~ {lab['dates'][-1]}, 종가 {len(c)}개")
print("창     5%    50%    95%   지금   순위")
for n in (7, 14, 30, 60, 90, 180, 365):
    v = [st.stdev(lr[i - n + 1:i + 1]) * math.sqrt(365) for i in range(n - 1, len(lr))]
    print(f"{n:3d}일 {q(v, .05):5.0%} {q(v, .5):6.0%} {q(v, .95):6.0%} {v[-1]:6.0%} {sum(x < v[-1] for x in v) / len(v):6.0%}")
s30 = [math.expm1(sum(lr[i - 29:i + 1])) for i in range(29, len(lr))]
var = q(s30, 0.05); bad = [x for x in s30 if x <= var]
print(f"30일 꼬리(95%): VaR {var:.1%}, CVaR {st.mean(bad):.1%}, 정규 가정 {st.mean(s30) - 1.6448536269514722 * st.stdev(s30):.1%}, 넘은 횟수 {len(bad)}/{len(s30)}")

R = ROOT / "results"
def rows(name): return list(csv.DictReader(open(R / name, encoding="utf-8-sig")))
f = float
H = rows("holdout_live_v2.csv")
print("\nC 성향 처방과 비교")
for tag, core, ovl, prof in (("cand1", "AW_C", "O0", "C"), ("static", "AW_L", "O0", "C"), ("cand2", "AW_C", "OD", "C"), ("btc_hold", "K_BTC", "O0", "ref")):
    for win, veh in (("holdout", "coin"), ("live_etf", "coin"), ("live_etf", "etf")):
        r = [x for x in H if x["profile"] == prof and x["tag"] == tag and x["core"] == core and x["ovl"] == ovl and x["window"] == win and x["vehicle"] == veh][0]
        print(f"  {core}-{ovl} {win:<8} {veh:<4} 연수익 {f(r['cagr']):6.1%} 변동성 {f(r['vol']):5.1%} MDD {f(r['mdd']):6.1%} CER {f(r['cer']):6.3f} 나쁜12개월 {f(r['worst12']):6.1%}")

print("\n낙폭 계단 덮개(OD) 판정")
for r in rows("adoption_v2.csv"):
    if r["profile"] == "C":
        print(f"  {r['tag']} {r['core']}-{r['ovl']}: ② {r['c2']} ③ {r['c3']} 보류 CER 차 {r['dcer_h'] or '-'} 낙폭 감소 {r['mdd_cut_h'] or '-'} -> {'채택' if r['adopted'] == 'True' else '-'}")

print("\n설계 구간 C 후보")
for r in sorted([r for r in rows("design_v2.csv") if r["profile"] == "C"], key=lambda r: -f(r["cer"])):
    print(f"  {r['core']}-{r['ovl']}: 연수익 {f(r['cagr']):.1%} 변동성 {f(r['vol']):.1%} MDD {f(r['mdd']):.1%} CER {f(r['cer']):.3f}")

print("\nC-1 리밸런싱 방식별 보류·실거래 최대낙폭(코인 수단)")
for r in rows("rebal_modes_v2.csv"):
    if r["profile"] == "C" and r["window"] != "design":
        print(f"  {r['mode']:<3} {r['window']:<8} 연수익 {f(r['cagr']):5.1%} MDD {f(r['mdd']):6.1%} CER {f(r['cer']):.3f}")

print("\nC-1 경로 36개월 인출(시작 월 65개)")
for r in rows("withdraw_C_v2.csv"):
    print(f"  연 {f(r['rate']):.0%}: 끝 중앙 {f(r['median_final']):.4f} 하위10% {f(r['p10_final']):.4f} 최악 {f(r['worst_final']):.4f} 경로 최저 {f(r['worst_min_path']):.4f}")
