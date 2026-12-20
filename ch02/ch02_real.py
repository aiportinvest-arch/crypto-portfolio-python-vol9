"""2장(앱 원본 필요): 책용 사이트 사본의 유니버스 순서, 변동성 표, 범위 대 종가 비, 유동성 등급을 대조한다."""
import json, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
DATA = ROOT / "site_book" / "data"
load = lambda n: json.load(open(DATA / f"{n}.json", encoding="utf-8"))
meta, risk, liq = load("meta"), load("risk"), load("liquidity")
ko = json.load(open(ROOT / "site_book" / "i18n" / "ko.json", encoding="utf-8"))

names = [a["base"] for a in meta["assets"]]
print(f"기준일 {meta['asof']}, 자산 {len(names)}개(순서 = 거래대금 순위)")
print(" ".join(names))

A = risk["assets"]
print(f"\n{'자산':6s}{'시작':>12s}{'변동30':>8s}{'변동90':>8s}{'변동1년':>8s}{'파킨슨90':>9s}{'GK90':>7s}{'파킨슨/90':>9s}{'최대낙폭':>9s}")
for k in names:
    a = A[k]
    print(f"{k:6s}{a['first']:>12s}{a['vol30']:>8.0%}{a['vol90']:>8.0%}{a['vol365']:>8.0%}{a['park90']:>9.0%}{a['gk90']:>7.0%}{a['park90'] / a['vol90']:>9.2f}{a['mdd']:>9.1%}")

top10 = names[:10]
rank30 = sorted(top10, key=lambda k: -A[k]["vol30"])
print("\n30일 변동성 순(상위 10):", " > ".join(f"{k} {A[k]['vol30']:.0%}" for k in rank30))
ratios = [A[k]["park90"] / A[k]["vol90"] for k in names[:15]]
print(f"범위 대 종가 비(상위 15): 1보다 큰 자산 {sum(r > 1 for r in ratios)}개 / 15, 최소 {min(ratios):.2f}, 최대 {max(ratios):.2f}")

coins = [k for k in names if k not in ("BTC", "ETH")]
alt_v = sorted(A[k]["vol365"] for k in coins)
print(f"\n1년 변동성: BTC {A['BTC']['vol365']:.0%}, ETH {A['ETH']['vol365']:.0%}, 알트 18종 중앙값 {alt_v[len(alt_v) // 2]:.0%} (최소 {alt_v[0]:.0%}, 최대 {alt_v[-1]:.0%})")
below_btc = [k for k in coins if A[k]["vol365"] < A["BTC"]["vol365"]]
print("BTC보다 1년 변동성이 낮은 알트:", below_btc or "없음")

L = liq["assets"]; cut = {"A": 5e8, "B": 5e7, "C": 5e6}
cnt = {t: sum(1 for v in L.values() if v["tier"] == t) for t in "ABCD"}
print("\n유동성 등급별 자산 수:", cnt)
print("코드 문턱(30일 중앙 거래대금, 달러): A ≥ 5억, B ≥ 5천만, C ≥ 5백만, D 그 아래")
for t in "ABCD":
    print(f"  화면 문구 liq.tier.{t} = {ko['liq.tier.' + t]}")
