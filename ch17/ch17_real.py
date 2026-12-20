"""17장: 책 시험 결과에서 수단(코인 직접·현물 ETF) 차이를 반올림 전 값으로 다시 보고,
사이트 '가상자산 포트폴리오' 화면의 세 숫자(변동성·가상자산 위험 비중·스트레스)를 파이썬으로 다시 계산한다.
AIPORT_ROOT 에 앱 원본 루트(그 아래 results/, site_book/)를 지정한다. 읽기만 한다.
"""
import csv, json, os, sys
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 1) 실거래 구간 같은 처방의 코인 직접 대 현물 ETF
with open(ROOT / "results" / "aw_holdout_live_v3.csv", encoding="utf-8-sig") as f:
    H = [r for r in csv.DictReader(f) if r["window"] == "live_etf" and r["tag"].startswith("cand")]
pair = {}
for r in H: pair.setdefault((r["profile"], r["tag"]), {})[r["vehicle"]] = r
print("후보 | 코인 연수익 | ETF 연수익 | 차(반올림 전 %p) | 표시값 차(%p)")
diffs = []
for (p, t), v in pair.items():
    c, e = float(v["coin"]["cagr"]), float(v["etf"]["cagr"])
    shown = round(c * 100, 1) - round(e * 100, 1); diffs.append(c - e)
    print(f"{p} {t} {v['coin']['alloc']}·{v['coin']['rebal']} | {c:.4f} | {e:.4f} | {(c - e) * 100:+.2f} | {shown:+.1f}")
print(f"후보 행 {len(diffs)}개, 반올림 전 차 {min(diffs) * 100:.2f}~{max(diffs) * 100:.2f}%p")

# 2) 포트폴리오 화면(portfolio.html run())을 파이썬으로: 코인은 risk.json·corr.json, 주식·채권은 etf_inputs.json
D = ROOT / "site_book" / "data"
risk = json.load(open(D / "risk.json", encoding="utf-8"))["assets"]
C = json.load(open(D / "corr.json", encoding="utf-8"))
EI = json.load(open(D / "etf_inputs.json", encoding="utf-8"))

def screen(picks, ws, wb, amount=100000):
    n = len(picks); w = np.array([x for _, x in picks] + [ws, wb])
    vols = [risk[a]["vol365"] or risk[a]["vol90"] for a, _ in picks] + [EI["stock_vol"] / 100, EI["bond_vol"] / 100]
    k = len(w); corr = np.eye(k)
    for i in range(k):
        for j in range(k):
            if i == j: continue
            if i < n and j < n:
                corr[i, j] = C["m365"][C["assets"].index(picks[i][0])][C["assets"].index(picks[j][0])]
            elif i < n or j < n:
                corr[i, j] = EI["corr_crypto_stock"] if (i == n or j == n) else EI["corr_crypto_bond"]
            else:
                corr[i, j] = EI["corr_stock_bond"]
    cov = np.outer(vols, vols) * corr
    var = w @ cov @ w; rc = w * (cov @ w) / var
    stress = sum(x * risk[a]["worst_week"] for a, x in picks)
    return np.sqrt(var), rc[:n].sum(), amount * stress, w.sum(), rc

for name, picks, ws, wb in (("A2", [("BTC", .15), ("ETH", .07), ("SOL", .03)], .25, .25),
                            ("B1", [("BTC", .12), ("ETH", .06), ("SOL", .02)], .30, .30)):
    v, crc, st, sw, rc = screen(picks, ws, wb)
    print(f"{name}: 변동성 {v:.1%} / 가상자산 위험 비중 {crc:.0%} / 스트레스 {st:,.0f} USD / 입력 합 {sw:.0%}")
    print("   위험 비중:", " ".join(f"{a}={x:.0%}" for a, x in zip([p for p, _ in picks] + ["주식", "채권"], rc)))
