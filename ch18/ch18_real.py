"""18장: 책 시험 결과 csv 로 2부 채택 판정을 반올림 전 값으로 다시 하고, 저장된 판정 파일과 맞대 본다.
이어서 1부 채택 처방과 2부 채택 후보를 같은 구간에 놓는다. AIPORT_ROOT 에 앱 원본 루트를 지정. 읽기만 한다.
"""
import csv, json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"]); RES = ROOT / "results"

def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

spec = json.loads((ROOT / "spec" / "spec_v3.json").read_text(encoding="utf-8"))
print("봉인:", [json.loads(l)["sha256_16"] for l in open(ROOT / "spec" / "ledger.jsonl", encoding="utf-8") if '"spec_v3"' in l],
      "/ 시도 누계", spec["ledger_N_total"], "/ 구간", spec["periods"])

H = rows("aw_holdout_live_v3.csv")
def g(p, t, w, v):
    return next(r for r in H if (r["profile"], r["tag"], r["window"], r["vehicle"]) == (p, t, w, v))
saved = {(r["profile"], r["tag"]): r for r in rows("aw_adoption_v3.csv")}
print("후보 | 보류 CER 차 | 낙폭 감소 | 실거래 CER 차(반올림 전) | ② ③ | 저장된 판정과 같음")
for (p, t), s in saved.items():
    hc, hm = g(p, t, "holdout", "coin"), g(p, "mix_of_" + t, "holdout", "coin")
    lc, lm = g(p, t, "live_etf", "etf"), g(p, "mix_of_" + t, "live_etf", "etf")
    f = lambda r, k: float(r[k])
    d_h = f(hc, "cer") - f(hm, "cer"); cut = 1 - abs(f(hc, "mdd")) / abs(f(hm, "mdd")); d_l = f(lc, "cer") - f(lm, "cer")
    c2 = d_h >= 0 or (d_h >= -0.03 and cut >= 0.25)
    c3 = (d_l >= 0) if d_h >= 0 else (d_l >= 0 or (d_l >= -0.03 and 1 - abs(f(lc, "mdd")) / abs(f(lm, "mdd")) >= 0.25))
    same = (str(c2), str(c3)) == (s["c2"], s["c3"])
    print(f"{p} {s['alloc']}·{s['rebal']} | {d_h:+.4f} | {cut:.3f} | {d_l:+.5f} | {c2} {c3} | {same}"
          + ("  ← 채택" if s["adopted"] == "True" else ""))

# B1 의 ③ 은 수단을 바꾸면 부호가 바뀐다
lc, lm = g("B", "cand2", "live_etf", "coin"), g("B", "mix_of_cand2", "live_etf", "coin")
print(f"B1 실거래 코인 수단 CER 차: {float(lc['cer']) - float(lm['cer']):+.5f}")

# 1부 채택 처방(주머니 단독) 대 2부 채택 후보(총자산)
A1 = {r["profile"]: r for r in rows("adoption_v2.csv") if r["adopted"] == "True"}
H1 = rows("holdout_live_v2.csv")
def p1(p, w, v):
    a = A1[p]
    return next(r for r in H1 if (r["profile"], r["tag"], r["window"], r["vehicle"]) == (p, a["tag"], w, v))
tag2 = {"A": "cand1", "B": "cand2", "C": "cand1", "D": "cand1"}
fmt = lambda r: f"{float(r['cagr']):.1%} / {float(r['vol']):.1%} / {float(r['mdd']):.1%} / {float(r['cer']):.3f}"
for w, v in (("holdout", "coin"), ("live_etf", "etf")):
    print(f"[{w}·{v}] 성향 | 1부 연수익/변동성/낙폭/CER | 2부")
    for p in "ABCD":
        print(f"  {p} | {fmt(p1(p, w, v))} | {g(p, tag2[p], w, v)['alloc']} {fmt(g(p, tag2[p], w, v))}")
