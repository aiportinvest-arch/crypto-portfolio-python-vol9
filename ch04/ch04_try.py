"""4장: 공통 요인을 나눠 갖는 합성 코인 셋과 금으로 주간 상관, '하락 주' 두 가지 정의, 롤링 상관·베타를 본다(numpy만)."""
import sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")

rng = np.random.default_rng(11)
D = 3 * 364                                        # 3년, 156주(실제 가격 아님)
crash = rng.random(D) < 0.02                       # 드물게 오는 급락일
f = 0.0015 + rng.normal(0, 0.03, D) - np.where(crash, 0.10, 0.0)   # 공통 요인
lr = {"BTC": f + rng.normal(0, 0.012, D),
      "ETH": 1.15 * f + rng.normal(0, 0.020, D),
      "ALT": 1.20 * f + rng.normal(0, 0.025, D),
      "GOLD": 0.0002 + rng.normal(0, 0.009, D)}
names = list(lr)
W = {k: np.expm1(v.reshape(-1, 7).sum(axis=1)) for k, v in lr.items()}   # 7일 복리 = 주간 수익률

C = np.corrcoef(np.array([W[k] for k in names]))
print("== 주간 상관 ==")
print("      " + "".join(f"{k:>7s}" for k in names))
for i, k in enumerate(names):
    print(f"{k:6s}" + "".join(f"{C[i, j]:>7.2f}" for j in range(len(names))))


def pairs_avg(idx):
    cs = [np.corrcoef(W[a][idx], W[b][idx])[0, 1] for a, b in (("BTC", "ETH"), ("BTC", "ALT"), ("ETH", "ALT"))]
    return np.mean(cs)


# 정의 1(원래 책): 비트코인 주간 수익률이 하위 10%인 주 = 기준 자산의 큰 움직임으로 표본을 고름
cut = np.quantile(W["BTC"], 0.10); down = W["BTC"] <= cut
# 정의 2(실험실 화면): 비트코인이 지난 1년 고점보다 30% 이상 낮은 상태의 주 = 국면으로 표본을 고름
lv = np.exp(np.cumsum(lr["BTC"]))[6::7]; hi = np.array([lv[max(0, i - 51):i + 1].max() for i in range(len(lv))])
state = lv / hi - 1 <= -0.30
print(f"\n정의 1 하락 주(BTC 주간 {cut:.1%} 이하) {down.sum()}주: 코인 세 쌍 평균 상관 {pairs_avg(down):.2f}, 그 밖의 주 {pairs_avg(~down):.2f}")
print(f"정의 2 위기 주(1년 고점 -30% 아래) {state.sum()}주: 평균 상관 {pairs_avg(state):.2f}, 그 밖의 주 {pairs_avg(~state):.2f}")
print(f"정의 1의 주에서 BTC 주간 수익 표준편차 {W['BTC'][down].std():.1%}, 전체 {W['BTC'].std():.1%}")
for k in names:
    print(f"  하락 주 평균 {k:5s}{W[k][down].mean():>7.1%}   그 밖의 주 {W[k][~down].mean():>7.1%}")


def roll_corr_beta(a, b, n, step=7):
    """engine2.js rollCorrBeta 를 옮김: 창 n, step 마다 한 점. 베타 = 공분산 / b 의 분산."""
    out = []
    for i in range(n - 1, len(a), step):
        x, y = a[i - n + 1:i + 1], b[i - n + 1:i + 1]
        sxy = ((x - x.mean()) * (y - y.mean())).sum(); sxx = ((x - x.mean()) ** 2).sum(); syy = ((y - y.mean()) ** 2).sum()
        out.append((i, sxy / np.sqrt(sxx * syy), sxy / syy))
    return np.array(out)


rb = roll_corr_beta(lr["ETH"], lr["BTC"], 90)
print(f"\n이더리움 대 비트코인 90일 롤링({len(rb)}점): 상관 {rb[:, 1].min():.2f}~{rb[:, 1].max():.2f}, 베타 {rb[:, 2].min():.2f}~{rb[:, 2].max():.2f}")
g = roll_corr_beta(lr["GOLD"], lr["BTC"], 90)
print(f"금 대 비트코인 90일 롤링: 상관 {g[:, 1].min():.2f}~{g[:, 1].max():.2f}, 베타 {g[:, 2].min():.2f}~{g[:, 2].max():.2f}")

# 코인 70 + 금·현금 30 이 변동성을 얼마나 줄이나: 노출 축소 대 분산 효과
coin = 0.6 * W["BTC"] + 0.3 * W["ETH"] + 0.1 * W["ALT"]
mix = 0.7 * coin + 0.15 * W["GOLD"] + 0.15 * 0.0008
print(f"\n코인 100의 주간 변동성 {coin.std() * np.sqrt(52):.1%}, 코인 70·금 15·현금 15 {mix.std() * np.sqrt(52):.1%}, 비율 {mix.std() / coin.std():.2f} (코인 몫 0.70)")
