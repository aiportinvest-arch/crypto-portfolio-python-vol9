"""13장(앱 원본 필요): 처방 D의 세 구간 표·덮개의 보험료와 보장·되돌림 방식 비교를 결과 csv에서 다시 짠다."""
import csv, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
RES = Path(os.environ["AIPORT_ROOT"]) / "results"


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


DES, H, MODES = rows("design_v2.csv"), rows("holdout_live_v2.csv"), rows("rebal_modes_v2.csv")
BS = {(r["profile"], r["window"]): r for r in rows("bootstrap_v2.csv")}
f = lambda x: f"{float(x):.1%}"


def des(core, ovl, rb):
    return next(r for r in DES if (r["profile"], r["core"], r["ovl"], r["rebal"]) == ("D", core, ovl, rb))


def hl(p, core, ovl, rb, win, veh):
    return next(r for r in H if (r["profile"], r["core"], r["ovl"], r["rebal"], r["window"], r["vehicle"]) == (p, core, ovl, rb, win, veh))


print("== D 설계 구간 후보 16개 중 CER 상위 5 ==")
for r in sorted((r for r in DES if r["profile"] == "D"), key=lambda r: -float(r["cer"]))[:5]:
    print(f"{r['core']:5s} {r['ovl']} {r['rebal']}  연수익 {f(r['cagr'])}  최대낙폭 {f(r['mdd'])}  CER {float(r['cer']):.3f}  회전율 {float(r['turnover']):.2f}")

print("\n== 세 구간(설계·보류 코인, 실거래 현물 ETF) ==")
for name, core, ovl, rb in (("D-1", "AW_M", "OT", "Q"), ("D-2", "AW_M", "OT", "Y"), ("정적 Q", "AW_M", "O0", "Q"),
                            ("정적 Y", "AW_M", "O0", "Y"), ("BTC 보유", "K_BTC", "O0", "Q")):
    p = "ref" if core == "K_BTC" else "D"
    cells = [] if p == "ref" else [des(core, ovl, rb)]
    cells += [hl(p, core, ovl, rb, "holdout", "coin"), hl(p, core, ovl, rb, "live_etf", "etf")]
    print(f"{name:8s}" + "  ".join(f"{f(c['cagr']):>6s}/{f(c['mdd']):>6s}" for c in cells))

print("\n== 덮개의 보험료(설계)와 보장(보류·실거래): D-1 - 정적 분기 ==")
d1d, s_d = des("AW_M", "OT", "Q"), des("AW_M", "O0", "Q")
print(f"설계 연수익 차이 {float(d1d['cagr']) - float(s_d['cagr']):+.1%}")
for win, veh in (("holdout", "coin"), ("live_etf", "etf")):
    a, b = hl("D", "AW_M", "OT", "Q", win, veh), hl("D", "AW_M", "O0", "Q", win, veh)
    cut = 1 - abs(float(a["mdd"])) / abs(float(b["mdd"]))
    print(f"{win:9s} 연수익 {float(a['cagr']) - float(b['cagr']):+.1%}  CER {float(a['cer']) - float(b['cer']):+.3f}  낙폭 {f(b['mdd'])} → {f(a['mdd'])} ({cut:.1%} 감소)")

print("\n== D-1 구성, 되돌림 방식별(코인 수단) ==")
for mode in ("M", "Q", "B25", "Y"):
    c = {r["window"]: r for r in MODES if r["profile"] == "D" and r["mode"] == mode}
    print(f"{mode:4s} 설계 {f(c['design']['cagr'])}  보류 {f(c['holdout']['cagr'])}/{f(c['holdout']['mdd'])}  실거래 {f(c['live_etf']['cagr'])}/{f(c['live_etf']['mdd'])}  실거래 회전율 {float(c['live_etf']['turnover']):.2f}")

print("\n== D-1 - BTC 보유, 연환산 평균과 95% 구간 ==")
for w in ("holdout", "live_etf"):
    b = BS[("D", w)]
    print(f"{w:9s} {float(b['mean_excess_vs_btc']):+.1%}  ({float(b['lo']):+.1%} ~ {float(b['hi']):+.1%})")
