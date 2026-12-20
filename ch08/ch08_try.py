"""8장: 세금 시점 화면의 계산(engine.js usLotGains·isLongTerm·
krCryptoTax)을 파이썬으로 옮겨 화면 기본 입력과 엔진 시험 예를 넣는다.
세율을 곱하지 않는 미국 쪽은 손익만, 한국 쪽은 세액까지 낸다.
"""
from datetime import date


def plus_one_year(d):
    # JS Date.UTC(y+1, m, d): 2월 29일은 다음 해 3월 1일로 넘어간다
    try:
        return d.replace(year=d.year + 1)
    except ValueError:
        return date(d.year + 1, 3, 1)


def is_long_term(buy, sell):
    return date.fromisoformat(sell) > plus_one_year(
        date.fromisoformat(buy))


def us_lot_gains(lots, sell, method="FIFO"):
    order = [dict(l, i=i) for i, l in enumerate(lots)]
    if method == "FIFO":
        order.sort(key=lambda l: (l["date"], l["i"]))
    elif method == "LIFO":
        order.sort(key=lambda l: (l["date"], l["i"]), reverse=True)
    elif method == "HIFO":
        order.sort(key=lambda l: (-l["price"], l["i"]))
    left, st, lt = sell["qty"], 0.0, 0.0
    for l in order:
        if left <= 1e-12:
            break
        q = min(l["qty"], left)
        left -= q
        g = q * (sell["price"] - l["price"])
        if is_long_term(l["date"], sell["date"]):
            lt += g
        else:
            st += g
    return st, lt


def kr_crypto_tax(sells, deduction=2_500_000, rate=0.22, start=2027):
    by_year = {}
    for s in sells:
        basis = (max(s["cost"], s.get("deemed", 0))
                 if s["before2027"] else s["cost"])
        by_year[s["year"]] = (by_year.get(s["year"], 0)
                              + s["qty"] * (s["sellPrice"] - basis))
    out = []
    for y, g in sorted(by_year.items()):
        taxable = max(g - deduction, 0) if y >= start else 0
        out.append((y, g, taxable, taxable * rate))
    return out


LOTS = [{"date": "2024-01-05", "qty": 1, "price": 40000},
        {"date": "2025-09-01", "qty": 1, "price": 100000},
        {"date": "2026-02-01", "qty": 1, "price": 80000}]
for when in ("2026-12-15", "2026-06-01"):
    sell = {"date": when, "qty": 1.5, "price": 90000}
    print(f"미국: {when} 에 1.5개를 90,000달러에 매도")
    print("방식 | 단기 | 장기 | 합")
    for m in ("FIFO", "HIFO", "LIFO"):
        st, lt = us_lot_gains(LOTS, sell, m)
        print(f"{m} | {st:+,.0f} | {lt:+,.0f} | {st + lt:+,.0f}")
    print()

for b, s in (("2025-03-10", "2026-03-10"), ("2025-03-10", "2026-03-11"),
             ("2024-02-29", "2025-03-01"), ("2024-02-29", "2025-03-02")):
    print(f"{b} -> {s}: {'장기' if is_long_term(b, s) else '단기'}")

print("\n한국: 엔진 시험 12번의 매도 세 건")
SELLS = [
    {"year": 2027, "qty": 1, "sellPrice": 150_000_000,
     "cost": 50_000_000, "before2027": True, "deemed": 140_000_000},
    {"year": 2027, "qty": 1, "sellPrice": 10_000_000,
     "cost": 12_000_000, "before2027": False},
    {"year": 2026, "qty": 1, "sellPrice": 100_000_000,
     "cost": 50_000_000, "before2027": True, "deemed": 0}]
for y, g, taxable, tax in kr_crypto_tax(SELLS):
    print(f"{y} | 손익 {g:,.0f}원 | 과세 대상 {taxable:,.0f}원 | "
          f"세금 {tax:,.0f}원")
print("시작 연도를 2029로 미루면:",
      [f"{y}: {tax:,.0f}원" for y, _, _, tax in
       kr_crypto_tax(SELLS, start=2029)])
