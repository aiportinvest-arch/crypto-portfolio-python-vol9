"""22장: 책 시험 결과에서 D 후보의 회전율·채택 판정을, 사이트 사본 liquidity.json 에서 등급을 다시 센다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 results/, site_book/)를 지정한다. 읽기만 한다.
"""
import csv, json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])

with open(ROOT / "results" / "aw_holdout_live_v3.csv", encoding="utf-8") as f:
    H = list(csv.DictReader(f))
def g(tag, window, vehicle):
    r = next(x for x in H if (x["profile"], x["tag"], x["window"], x["vehicle"]) == ("D", tag, window, vehicle))
    return {k: (float(v) if k in ("cagr", "mdd", "cer", "turnover") else v) for k, v in r.items()}

print("D 후보 연수익·회전율(보류=코인, 실거래=ETF)")
print("후보 | 보류 연수익 | 보류 회전율 | 실거래 연수익 | 실거래 회전율")
for tag in ("cand1", "cand2", "cand3", "mix_of_cand1"):
    h, l = g(tag, "holdout", "coin"), g(tag, "live_etf", "etf")
    print(f"{h['alloc']}·{h['rebal']}{'(혼합)' if tag.startswith('mix') else ''} | {h['cagr']:.1%} | {h['turnover']:.2f} | {l['cagr']:.1%} | {l['turnover']:.2f}")

print()
print("D 채택 판정(run_aw.py 의 식)")
for tag in ("cand1", "cand2", "cand3"):
    hc, hm = g(tag, "holdout", "coin"), g("mix_of_" + tag, "holdout", "coin")
    lc, lm = g(tag, "live_etf", "etf"), g("mix_of_" + tag, "live_etf", "etf")
    d_h = hc["cer"] - hm["cer"]; cut = 1 - abs(hc["mdd"]) / abs(hm["mdd"]); d_l = lc["cer"] - lm["cer"]
    c2 = d_h >= 0 or (d_h >= -0.03 and cut >= 0.25); c3 = d_l >= 0 if d_h >= 0 else d_l >= 0
    print(f"{hc['alloc']}·{hc['rebal']} | 보류 CER 차 {d_h:+.3f} | 낙폭 감소 {cut:.1%} | 실거래 CER 차 {d_l:+.3f} | ②{c2} ③{c3}")

L = json.load(open(ROOT / "site_book" / "data" / "liquidity.json", encoding="utf-8"))
def tier(x):
    return "A" if x >= 5e8 else "B" if x >= 5e7 else "C" if x >= 5e6 else "D"
print()
print("liquidity.json 기준일", L["asof"], "종목", len(L["assets"]))
bad = [k for k, v in L["assets"].items() if tier(v["qv_med30"]) != v["tier"]]
print("등급 수:", dict(sorted(Counter(v["tier"] for v in L["assets"].values()).items())), "· 규칙과 다른 종목:", bad or "없음")
print("등급별 종목:", {t: [k for k, v in L["assets"].items() if v["tier"] == t] for t in "AB"})
