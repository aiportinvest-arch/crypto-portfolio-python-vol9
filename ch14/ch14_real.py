"""14장(앱 원본 필요): 그림 14-3의 회전율, 비용 민감도, 수단 비교(코인 대 현물 ETF)를 결과 csv에서 다시 짠다."""
import csv, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
RES = Path(os.environ["AIPORT_ROOT"]) / "results"


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


MODES, COST, H = rows("rebal_modes_v2.csv"), rows("cost_sens_v2.csv"), rows("holdout_live_v2.csv")
AD = {r["profile"]: r for r in rows("adoption_v2.csv") if r["adopted"] == "True"}
WIN = (("design", "설계"), ("holdout", "보류"), ("live_etf", "실거래"))

print("== 연 회전율(한쪽 기준, 코인 수단): 월 / 분기 / 밴드 ±25% / 연 1회 ==")
for p in "ABCD":
    for w, tag in WIN:
        c = {r["mode"]: float(r["turnover"]) for r in MODES if r["profile"] == p and r["window"] == w}
        print(f"{p} {tag:4s} " + "  ".join(f"{m}:{c[m]:.2f}" for m in ("M", "Q", "B25", "Y")))

print("\n== 같은 처방, 되돌림 방식별 보류·실거래 연수익(코인) ==")
for p in "ABCD":
    c = {(r["mode"], r["window"]): float(r["cagr"]) for r in MODES if r["profile"] == p}
    print(f"{p} " + "  ".join(f"{m}: {c[(m, 'holdout')]:.1%}/{c[(m, 'live_etf')]:.1%}" for m in ("M", "Q", "B25", "Y")))

print("\n== 코인 편도 비용 0.1% / 0.3% / 0.6% 일 때 연수익(채택 처방, 코인) ==")
for p in "ABCD":
    for w, tag in WIN[1:]:
        c = {r["tc"]: float(r["cagr"]) for r in COST if r["profile"] == p and r["window"] == w}
        print(f"{p} {tag:4s} " + " / ".join(f"{c[k]:.1%}" for k in ("0.001", "0.003", "0.006")))

print("\n== 실거래 구간 수단 비교(채택 처방) ==")
for p in "ABCD":
    a = AD[p]
    for veh in ("coin", "etf"):
        r = next(x for x in H if (x["profile"], x["core"], x["ovl"], x["sat"], x["rebal"], x["window"], x["vehicle"]) ==
                 (p, a["core"], a["ovl"], a["sat"], a["rebal"], "live_etf", veh))
        print(f"{p} {veh:4s} 연수익 {float(r['cagr']):.1%}  변동성 {float(r['vol']):.1%}  최대낙폭 {float(r['mdd']):.1%}  CER {float(r['cer']):.3f}  회전율 {float(r['turnover']):.2f}")
