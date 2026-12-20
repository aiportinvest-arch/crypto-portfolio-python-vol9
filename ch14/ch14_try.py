"""14장: 세 겹 달력을 합성 자료로 따라간다. 월말에는 확인만(덮개 신호·기록 폭), 분기 말과 덮개 상태가 바뀐 달에만 거래.
월말 날짜는 책 시험 엔진처럼 '그달 자료의 마지막 날'로 잡는다. 합성 자료(난수)이며 실제 성과가 아니다."""
import datetime as dt
import numpy as np

COIN_T, BTC_T = 0.55, 0.30              # 처방 D: 코인 칸 55, 그 가운데 비트코인 30
BAND = 0.25                              # 점검용 기록 폭(목표의 상대 ±25%), 채택 규칙이 아님
g = np.random.default_rng(14)
n = 200 + 730
dates = [dt.date(2023, 6, 14) + dt.timedelta(days=i) for i in range(n)]
btc = g.normal(0.0012, 0.032, n); eth = 1.2 * btc + g.normal(0, 0.02, n); alt = 1.4 * btc + g.normal(0, 0.03, n)
gold = g.normal(0.0002, 0.009, n); cash = np.full(n, 0.0001)
R = np.column_stack([btc, eth, alt, gold, cash]); TGT = np.array([.30, .15, .10, .20, .25])
lv = np.cumprod(1 + btc)

# 월말 = 그달 자료의 마지막 날(자료가 달 중간에 끝나면 그 날도 월말로 친다)
last = {}
for i, d in enumerate(dates):
    last[(d.year, d.month)] = i
month_ends = sorted(last.values())
print("자료 마지막 날:", dates[-1], "/ 엔진이 월말로 치는가:", (n - 1) in month_ends)

print("\n기록 폭(상대 ±25%)")
for name, c, b in (("A", .70, .40), ("B·C", .40, .25), ("D", .55, .30)):
    print(f"  {name:4s} 코인 칸 {c:.0%}: {c * (1 - BAND):.2%}~{c * (1 + BAND):.2%}   비트코인 칸 {b:.0%}: {b * (1 - BAND):.2%}~{b * (1 + BAND):.2%}")

v = TGT.copy(); k_prev = None; log = []; trades = records = 0
for i in range(200, n):
    v = v * (1 + R[i])
    if i not in month_ends:
        continue
    d = dates[i]; w = v / v.sum(); coin, b = w[:3].sum(), w[0]
    above = lv[i] > lv[i - 199:i + 1].mean(); k = 1.0 if above else 0.5
    signal = "위" if above else "아래"
    if k_prev is None: move = "시작"
    elif k == k_prev: move = f"{signal} 유지"
    else: move = f"{'아래→위' if above else '위→아래'}"
    tgt_coin = COIN_T * k
    out_band = not (tgt_coin * (1 - BAND) <= coin <= tgt_coin * (1 + BAND))
    q_end = d.month in (3, 6, 9, 12) and i != n - 1
    if k_prev is None: act = "거래(시작)"
    else: act = "거래(덮개)" if k != k_prev else ("거래(분기)" if q_end else ("기록만" if out_band else "확인만"))
    if act.startswith("거래"):
        tg = TGT.copy(); tg[:3] *= k; tg[4] += TGT[:3].sum() * (1 - k)
        v = v.sum() * tg; trades += 1
    elif out_band:
        records += 1
    log.append((d, signal, move, coin, tgt_coin, act)); k_prev = k

print("\n월말 점검표(앞 12개월)")
print(f"{'월말':<11}{'BTC/200일':<9}{'상태 변화':<10}{'코인 칸':>7}{'목표':>7}  할 일")
for d, s, mv, c, t, a in log[:12]:
    print(f"{d!s:<11}{s:<9}{mv:<10}{c:>7.1%}{t:>7.1%}  {a}")
print(f"\n24개월 합계: 월말 확인 {len(log)}번, 거래 {trades}번, 거래 없이 기록만 {records}번")
