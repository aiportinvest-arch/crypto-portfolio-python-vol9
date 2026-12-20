"""9장: 책 시험 결과 파일에서 리밸런싱 네 방식 비교와 C 인출 시험을 다시 읽는다(앱 원본 필요)."""
import os, sys, csv
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정")
    sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
rows = list(csv.DictReader(open(ROOT / "results/rebal_modes_v2.csv", encoding="utf-8-sig")))
NAME = {"Q": "분기", "M": "월", "B25": "밴드25", "Y": "연1회"}
WIN = [("design", "설계"), ("holdout", "보류"), ("live_etf", "실거래")]

print("연수익(코인 수단, 비용 후)")
print("성향 방식    " + "  ".join(f"{w[1]:>6}" for w in WIN) + "   회전율(설계·보류·실거래)")
for p in "ABCD":
    for m in ("Q", "M", "B25", "Y"):
        x = {r["window"]: r for r in rows if r["profile"] == p and r["mode"] == m}
        c = "  ".join(f"{float(x[w]['cagr']):6.1%}" for w, _ in WIN)
        t = " · ".join(f"{float(x[w]['turnover']):.2f}" for w, _ in WIN)
        print(f"{p}    {NAME[m]:<6} {c}   {t}")

print("\n구간별 연수익 1위·꼴찌 방식")
for p in "ABCD":
    out = []
    for w, wn in WIN:
        x = {r["mode"]: float(r["cagr"]) for r in rows if r["profile"] == p and r["window"] == w}
        out.append(f"{wn} {NAME[max(x, key=x.get)]}/{NAME[min(x, key=x.get)]}")
    print(f"{p}: " + ", ".join(out))

print("\n네 성향 평균(방식별 연수익 / 회전율)")
for w, wn in WIN:
    out = []
    for m in ("Q", "M", "B25", "Y"):
        x = [r for r in rows if r["mode"] == m and r["window"] == w]
        cg = sum(float(r["cagr"]) for r in x) / len(x); tn = sum(float(r["turnover"]) for r in x) / len(x)
        out.append(f"{NAME[m]} {cg:.1%}/{tn:.2f}")
    print(f"  {wn}: " + ", ".join(out))

print("\nC 처방 36개월 인출(시작 자산 1.0)")
for r in csv.DictReader(open(ROOT / "results/withdraw_C_v2.csv", encoding="utf-8-sig")):
    print(f"  연 {float(r['rate']):.0%}: 시작 월 {r['starts']}, 끝 중앙 {float(r['median_final']):.2f},"
          f" 하위 10% {float(r['p10_final']):.2f}, 최악 {float(r['worst_final']):.2f},"
          f" 0.8 미만 {float(r['share_below_80']):.2f}, 경로 중 최저 {float(r['worst_min_path']):.2f}")
