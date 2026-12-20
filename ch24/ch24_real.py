"""24장: 책 결과 파일에서 그림 24-3(성향별 후보 3개의 설계·보류·실거래 연수익)을 다시 만들고,
사이트 사본의 prereg.json 에서 '표본외 일수'를 derive.py:236-240 의 식으로 다시 계산한다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 results/, site_book/)를 지정한다. 읽기만 한다.
"""
import csv, json, os, sys
from datetime import date
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])

def rows(name, enc="utf-8"):
    with open(ROOT / "results" / name, encoding=enc) as f:
        return list(csv.DictReader(f))
DES, H = rows("aw_design_v3.csv"), rows("aw_holdout_live_v3.csv")
AD = {(r["profile"], r["tag"]): r["adopted"] for r in rows("aw_adoption_v3.csv", "utf-8-sig")}

def pick(p, tag, w, v):
    return next(r for r in H if (r["profile"], r["tag"], r["window"], r["vehicle"]) == (p, tag, w, v))
print("성향 | 후보 | 설계 | 보류(코인) | 실거래(ETF) | 채택")
for p in "ABCD":
    for tag in ("cand1", "cand2", "cand3"):
        h = pick(p, tag, "holdout", "coin"); l = pick(p, tag, "live_etf", "etf")
        d = next(r for r in DES if (r["profile"], r["alloc"], r["rebal"]) == (p, h["alloc"], h["rebal"]))
        print(f"{p} | {h['alloc']}·{h['rebal']} | {float(d['cagr']):.1%} | {float(h['cagr']):.1%} | {float(l['cagr']):.1%} | {AD[(p, tag)]}")
b_h, b_l = pick("ref", "btc_hold", "holdout", "coin"), pick("ref", "btc_hold", "live_etf", "etf")
print(f"BTC 보유 | — | — | {float(b_h['cagr']):.1%} | {float(b_l['cagr']):.1%} | —")

P = json.load(open(ROOT / "site_book" / "data" / "prereg.json", encoding="utf-8"))
reg, asof = date.fromisoformat(P["registry"]["registered"]), date.fromisoformat(P["asof"])
oos = (asof - reg).days
print()
print(f"등록일 {reg} · 자료 기준일 {asof} · 다시 계산한 표본외 일수 {oos} · 파일 값 {P['out_of_sample_days_so_far']}")
print(f"상태: {'evaluation pending' if oos < P['registry']['evaluation_months'] * 30 else 'due'} (파일 값 {P['status']})")
print("가설:", ", ".join(s["id"] + "=" + s["metric"] for s in P["registry"]["studies"]))
