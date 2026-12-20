"""14장 b: 월말 판단을 '같은 날 종가'에 체결할 때와 하루·사흘 늦게 체결할 때의 차이.
책 시험 엔진은 월말 종가로 판단하고 같은 종가에서 비중을 바꾼다(지연 0). 실제 운용은 확인 뒤에 거래하므로 지연이 생긴다.
처방 D를 '코인 칸 55%(덮개 때 27.5%) + 나머지 현금'으로 줄였다. 비용 코인 편도 0.3%. 합성 자료이며 실제 성과가 아니다."""
import datetime as dt
import numpy as np

N, WARM = 365 * 4, 200
DATES = [dt.date(2020, 6, 15) + dt.timedelta(days=i) for i in range(WARM + N)]
ME = {i for i in range(len(DATES) - 1) if DATES[i + 1].month != DATES[i].month}


def market(seed):
    g = np.random.default_rng(seed); r = np.empty(len(DATES)); i = 0; up = True
    while i < len(r):
        L = int(g.integers(90, 300)); r[i:i + L] = g.normal(0.004 if up else -0.003, 0.035, size=min(L, len(r) - i)); i += L; up = not up
    return r


def run(r, lag):
    lv = np.cumprod(1 + r); coin, cashv = 0.55, 0.45; queue = {}
    nav = []
    for i in range(WARM, len(DATES)):
        coin *= 1 + r[i]; cashv *= 1.0001
        if i in queue:                                   # 예약된 체결: 그날 종가로 비중을 맞춘다
            tot = coin + cashv; want = queue.pop(i) * tot; cost = abs(want - coin) * 0.003
            coin, cashv = want, tot - want - cost
        if i in ME or i == WARM:
            k = 1.0 if lv[i] > lv[i - 199:i + 1].mean() else 0.5
            if lag == 0:
                tot = coin + cashv; want = 0.55 * k * tot; cost = abs(want - coin) * 0.003
                coin, cashv = want, tot - want - cost
            else:
                queue[i + lag] = 0.55 * k
        nav.append(coin + cashv)
    nav = np.array(nav)
    return nav[-1] ** (365 / len(nav)) - 1, (nav / np.maximum.accumulate(nav) - 1).min()


print(f"{'시장':>4}{'지연 0일(엔진)':>14}{'1일':>9}{'3일':>9}{'최대낙폭 0일':>12}{'3일':>9}")
gaps = []
for seed in (2, 5, 7, 9, 11, 13):
    r = market(seed); a0, m0 = run(r, 0); a1, _ = run(r, 1); a3, m3 = run(r, 3)
    gaps.append(a3 - a0)
    print(f"{seed:>4}{a0:>14.1%}{a1:>9.1%}{a3:>9.1%}{m0:>12.1%}{m3:>9.1%}")
print(f"\n사흘 지연의 연수익 차이: 평균 {np.mean(gaps):+.2%}p, 가장 큰 폭 {max(gaps, key=abs):+.2%}p")
