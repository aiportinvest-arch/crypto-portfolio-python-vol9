"""16장(앱 원본 필요): 책의 부트스트랩 구간 8개, 설계 구간 의존의 크기, 사이트 계절성 화면의 Holm 보정 값을 다시 계산한다."""
import csv, json, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])


def rows(name):
    with open(ROOT / "results" / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


print("== 처방 - BTC 보유, 연환산 평균과 95% 구간(정지 블록 30일, 2,000회) ==")
inside = 0
for r in rows("bootstrap_v2.csv"):
    m, lo, hi = (float(r[k]) for k in ("mean_excess_vs_btc", "lo", "hi")); z = lo < 0 < hi; inside += z
    print(f"{r['profile']} {r['window']:9s} {m:+.1%}  [{lo:+.1%}, {hi:+.1%}]  폭 {hi - lo:.1%}p  0 포함 {z}")
print("0을 포함한 구간:", inside, "/ 8")

DES, MODES = rows("design_v2.csv"), rows("rebal_modes_v2.csv")
AD = {r["profile"]: r for r in rows("adoption_v2.csv") if r["adopted"] == "True"}
print("\n== 설계 구간 의존: 채택 처방의 설계 / 보류 / 실거래(코인) 연수익 ==")
for p in "ABCD":
    a = AD[p]; c = {r["window"]: float(r["cagr"]) for r in MODES if r["profile"] == p and r["mode"] == a["rebal"]}
    print(f"{p} {a['core']} {a['ovl']}: {c['design']:.1%} / {c['holdout']:.1%} / {c['live_etf']:.1%}   설계 후보 수 {sum(r['profile'] == p for r in DES)}")


def holm(ps):
    idx = sorted([(p, i) for i, p in enumerate(ps) if p is not None]); m = len(idx); out = [None] * len(ps); run = 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p)); out[i] = run
    return out


S = json.load(open(ROOT / "site_book" / "data" / "seasonality.json", encoding="utf-8"))
DOW = "월화수목금토일"
print("\n== 사이트 계절성(책용 빌드, 기준일", S["asof"], ") ==")
for k in ("BTC", "ETH"):
    a = S["assets"][k]; ps = [a["dow"][str(d)]["p"] for d in range(7)] + [a["month"][str(m)]["p"] for m in range(1, 13)]
    adj = holm(ps); n_mon = [a["month"][str(m)]["n"] for m in range(1, 13)]
    sig = [(DOW[d], ps[d], adj[d]) for d in range(7) if ps[d] < 0.05]
    print(f"{k}: 요일 p<0.05 {len(sig)}개 " + ", ".join(f"{d} p={p:.3f}→Holm {q:.3f}" for d, p, q in sig))
    print(f"   월별 표본 수 {min(n_mon)}~{max(n_mon)}개, 월별 p값이 비어 있는 칸 {sum(x is None for x in ps[7:])}/12, 보정에 들어간 m = {sum(x is not None for x in ps)}")
print("method:", S["method"])
