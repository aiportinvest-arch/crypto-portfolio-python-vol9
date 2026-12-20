"""9장: 인출 시험(시작 월을 밀며 36개월, 정액 인출)과 수익률 순서 위험, 적립으로 되돌리기.
책의 인출 계산과 같은 식(자산 x (1+월 수익) - 연 인출률/12)을 합성 월 수익률에 쓴다. 실제 성과가 아니다."""
import random, statistics as st

g = random.Random(7)
mr = [g.gauss(0.012, 0.11) for _ in range(101)]          # 합성 월 수익률 101개 -> 시작 월 65개


def withdraw(path, rate, months=36):
    w, low = 1.0, 1.0
    for x in path[:months]:
        w = w * (1 + x) - rate / 12; low = min(low, w)
        if w <= 0:
            return 0.0, 0.0
    return w, low


def pct(a, q):
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (p - i)


print("연 인출률  시작 월 수  끝 중앙  하위 10%  최악  0.8 미만  경로 중 최저")
for rate in (0.04, 0.06):
    fin, low = [], []
    for s in range(0, len(mr) - 36):
        f, l = withdraw(mr[s:], rate); fin.append(f); low.append(l)
    print(f"{rate:>7.0%} {len(fin):10d} {st.median(fin):8.2f} {pct(fin, .1):8.2f} {min(fin):6.2f}"
          f" {sum(f < 0.8 for f in fin) / len(fin):8.1%} {min(low):10.2f}")

# 수익률 순서 위험: 같은 36개 수익률을 순서만 바꿔 인출
seg = mr[:36]; bad_first = sorted(seg); good_first = sorted(seg, reverse=True)
geo = 1.0
for x in seg:
    geo *= 1 + x
print(f"\n같은 36개월 수익률(인출 없이 끝 가치 {geo:.2f}배)을 순서만 바꿔 연 6% 인출")
for name, p in (("원래 순서", seg), ("나쁜 달 먼저", bad_first), ("좋은 달 먼저", good_first)):
    f, l = withdraw(p, 0.06)
    print(f"  {name:<8} 끝 자산 {f:5.2f}  경로 중 최저 {l:5.2f}")

# 적립으로 되돌리기: 새 돈을 모자란 칸에 먼저 넣으면 파는 거래가 얼마나 줄어드나
def rebalance_cost(rets, tgt, add, use_flow):
    hold = list(tgt); sold = 0.0
    for t in range(len(rets[0])):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        if use_flow:                                       # 새 돈을 목표보다 모자란 칸 순서로
            V = sum(hold) + add; gap = [max(0.0, tgt[i] * V - h) for i, h in enumerate(hold)]
            G = sum(gap) or 1.0
            hold = [h + add * gp / G for h, gp in zip(hold, gap)]
        else:                                              # 새 돈을 목표 비중대로 나눔
            hold = [h + add * tgt[i] for i, h in enumerate(hold)]
        if (t + 1) % 3 == 0:                               # 분기 말 되돌리기: 판 금액만 센다
            V = sum(hold); sold += sum(max(0.0, h - tgt[i] * V) for i, h in enumerate(hold))
            hold = [w * V for w in tgt]
    return sold, sum(hold)


g2 = random.Random(11)
rets = [[g2.gauss(0.02, 0.16) for _ in range(60)], [0.006] * 60, [0.003] * 60]   # 코인·금·현금 대역
tgt = [0.4, 0.25, 0.35]
for add in (0.0, 0.01):
    a, va = rebalance_cost(rets, tgt, add, False); b, vb = rebalance_cost(rets, tgt, add, True)
    print(f"\n매달 적립 {add:.0%}: 판 금액 합계 비중대로 {a:.3f} / 모자란 칸 먼저 {b:.3f}  (끝 가치 {va:.2f} / {vb:.2f})")
