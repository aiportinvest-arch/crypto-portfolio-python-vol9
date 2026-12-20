"""1장(앱 원본 필요): 채택 처방 표를 결과 csv에서 다시 짜고, 낙폭 화면의 숫자를 파생 JSON에서 대조한다."""
import csv, json, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
RES, DATA = ROOT / "results", ROOT / "site_book" / "data"


def rows(name):
    with open(RES / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


H = rows("holdout_live_v2.csv")
AD = {r["profile"]: r for r in rows("adoption_v2.csv") if r["adopted"] == "True"}
BS = {(r["profile"], r["window"]): r for r in rows("bootstrap_v2.csv")}
BUG = rows("holdout_live_v2_ENGINE_BUG_tc.csv")
NAME = {"OT": "추세 덮개", "O0": "덮개 없음", "OD": "낙폭 계단", "SM": "+위성", "S0": ""}


def pick(table, p, core, ovl, sat, win, veh):
    for r in table:
        if (r["profile"], r["core"], r["ovl"], r["sat"], r["window"], r["vehicle"]) == (p, core, ovl, sat, win, veh):
            return r


f = lambda x: f"{float(x):.1%}"
print("== 채택 처방: 보류(코인)·실거래(현물 ETF) ==")
print(f"{'성향':4s}{'처방':22s}{'구간':6s}{'연수익':>8s}{'변동성':>8s}{'최대낙폭':>9s}{'CER':>8s}")
for p in "ABCD":
    a = AD[p]; label = f"{a['core']} {NAME[a['ovl']]}{NAME[a['sat']]}"
    for win, veh, tag in (("holdout", "coin", "보류"), ("live_etf", "etf", "실거래")):
        r = pick(H, p, a["core"], a["ovl"], a["sat"], win, veh)
        print(f"{p:4s}{label:22s}{tag:6s}{f(r['cagr']):>8s}{f(r['vol']):>8s}{f(r['mdd']):>9s}{float(r['cer']):>8.3f}")
for win, veh, tag in (("holdout", "coin", "보류"), ("live_etf", "etf", "실거래")):
    r = pick(H, "ref", "K_BTC", "O0", "S0", win, veh)
    print(f"{'ref':4s}{'비트코인 보유':22s}{tag:6s}{f(r['cagr']):>8s}{f(r['vol']):>8s}{f(r['mdd']):>9s}{float(r['cer']):>8.3f}")

print("\n== 처방 - 비트코인 보유, 일 수익률 차이의 연환산 평균과 95% 구간(정지 블록 30일, 2,000회) ==")
for p in "ABCD":
    print(p, "  ".join(f"{w}: {float(BS[(p, w)]['mean_excess_vs_btc']):+.1%} ({float(BS[(p, w)]['lo']):+.1%} ~ {float(BS[(p, w)]['hi']):+.1%})" for w in ("holdout", "live_etf")))

print("\n== 엔진 정정 전후: 실거래 ETF 행 연수익 ==")
for p in "ABCD":
    a = AD[p]; new = pick(H, p, a["core"], a["ovl"], a["sat"], "live_etf", "etf"); old = pick(BUG, p, a["core"], a["ovl"], a["sat"], "live_etf", "etf")
    print(f"{p}: 정정 전 {f(old['cagr'])} → 정정 후 {f(new['cagr'])}")

print("\n== 시험 장부 ==")
for line in (ROOT / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
    j = json.loads(line); print(j["seq"], j.get("spec", j.get("event", ""))[:40], "N_total" , j.get("N_total", j.get("N", "-")))

dd = json.load(open(DATA / "drawdowns.json", encoding="utf-8")); rk = json.load(open(DATA / "risk.json", encoding="utf-8"))
E, A = dd["assets"]["BTC"], rk["assets"]["BTC"]
print(f"\n== 낙폭 화면(BTC, 기준일 {dd['asof']}) ==")
print(f"최대 낙폭 {A['mdd']:.1%}, 최고점 대비 {A['cur_dd']:.1%}, 가장 긴 수중(다섯 번 중) {max(e['days_under'] for e in E)}일")
for e in E:
    ok = e["days_under"] == e["to_trough_days"] + (e["recovery_days"] or 0)
    print(f"{e['peak']} → {e['trough']} {e['depth']:.1%}  바닥까지 {e['to_trough_days']}일, 회복 {e['recovered']} ({e['recovery_days']}일), 물속 {e['days_under']}일, 합 일치 {ok}")
