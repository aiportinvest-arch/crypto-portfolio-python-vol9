"""21장: 책 시험 결과 csv 에서 C 후보 채택 판정과 인출 표를 다시 계산한다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 results/)를 지정한다. 읽기만 한다.
"""
import csv, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"]); RES = ROOT / "results"

def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

H = rows("aw_holdout_live_v3.csv")
def g(profile, tag, window, vehicle):
    for r in H:
        if (r["profile"], r["tag"], r["window"], r["vehicle"]) == (profile, tag, window, vehicle):
            return {k: (float(v) if k in ("cagr", "vol", "mdd", "cer", "worst12", "turnover") else v) for k, v in r.items()}
    raise KeyError((profile, tag, window, vehicle))

print("C 후보 채택 판정(run_aw.py 의 식 그대로)")
print("후보 | 보류 CER 차 | 보류 낙폭 감소 | 실거래 CER 차 | ② | ③")
for tag in ("cand1", "cand2", "cand3"):
    hc, hm = g("C", tag, "holdout", "coin"), g("C", "mix_of_" + tag, "holdout", "coin")
    lc, lm = g("C", tag, "live_etf", "etf"), g("C", "mix_of_" + tag, "live_etf", "etf")
    d_h = hc["cer"] - hm["cer"]; cut = 1 - abs(hc["mdd"]) / abs(hm["mdd"]); d_l = lc["cer"] - lm["cer"]
    c2 = d_h >= 0 or (d_h >= -0.03 and cut >= 0.25)
    c3 = (d_l >= 0) if d_h >= 0 else (d_l >= 0 or (d_l >= -0.03 and 1 - abs(lc["mdd"]) / abs(lm["mdd"]) >= 0.25))
    print(f"{hc['alloc']}·{hc['rebal']} | {d_h:+.3f} | {cut:.1%} | {d_l:+.3f} | {c2} | {c3}")

print()
print("C3 분기 대 같은 코인 15% 단순 혼합")
print("구간 | C3 연수익 | 혼합 연수익 | 차(%p) | C3 낙폭 | 혼합 낙폭 | 낙폭 차(%p)")
for w, v in (("holdout", "coin"), ("live_etf", "etf")):
    c, m = g("C", "cand1", w, v), g("C", "mix_of_cand1", w, v)
    print(f"{w}({v}) | {c['cagr']:.2%} | {m['cagr']:.2%} | {(c['cagr'] - m['cagr']) * 100:+.2f} | "
          f"{c['mdd']:.2%} | {m['mdd']:.2%} | {(c['mdd'] - m['mdd']) * 100:+.2f}")

print()
print("인출 36개월(aw_withdraw_C_v3.csv)")
print("연 인출률 | 창 | 끝 중앙 | 최악 | 하위10% | 0.8 아래 | 경로 중 최저")
for r in rows("aw_withdraw_C_v3.csv"):
    print(f"{float(r['rate']):.0%} | {r['starts']} | {float(r['median_final']):.2f} | {float(r['worst_final']):.2f} | "
          f"{float(r['p10_final']):.2f} | {float(r['share_below_80']):.2f} | {float(r['worst_min_path']):.2f}")
