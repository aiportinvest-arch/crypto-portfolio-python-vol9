"""16장: '처방 - 비트코인 보유'의 일 수익률 차이를 정지 블록 부트스트랩(평균 블록 30일, 2,000회)으로 다시 뽑는다.
책 시험(run_extras.py)과 같은 방식: 시작점은 균등, 블록 길이는 기하분포(평균 30), 끝을 넘으면 처음으로 돈다.
하루씩 섞는 부트스트랩과 폭을 견주고, 가설 여러 개의 p값에 Holm 보정을 적용한다. 합성 자료이며 실제 성과가 아니다."""
import numpy as np


def make_diff(n, seed, phi=0.0):
    """거친 날이 몰려 오는(변동성 군집) 합성 '처방 - BTC' 일 수익률 차이. phi > 0 이면 어제 차이가 오늘로 이어진다."""
    g = np.random.default_rng(seed); vol = np.empty(n); v = 0.02
    for t in range(n):
        v = np.sqrt(0.00001 + 0.10 * (g.normal() * v) ** 2 + 0.88 * v ** 2); vol[t] = v
    e = vol * g.standard_t(5, n) / np.sqrt(5 / 3); d = np.empty(n); prev = 0.0
    for t in range(n):
        prev = phi * prev + e[t]; d[t] = prev
    return 0.0002 + d


def stationary(d, B=2000, L=30, seed=9):
    rng = np.random.default_rng(seed); n = len(d); est = np.empty(B)
    for b in range(B):
        idx = []
        while len(idx) < n:
            s0 = rng.integers(0, n); l = rng.geometric(1 / L); idx.extend([(s0 + k) % n for k in range(l)])
        est[b] = d[idx[:n]].mean() * 365
    return np.percentile(est, [2.5, 97.5])


def iid(d, B=2000, seed=9):
    rng = np.random.default_rng(seed)
    est = d[rng.integers(0, len(d), size=(B, len(d)))].mean(axis=1) * 365
    return np.percentile(est, [2.5, 97.5])


print(f"{'표본':<16}{'관측 차이(연)':>12}{'정지 블록 95%':>22}{'폭':>8}{'하루씩 95%':>22}{'폭':>8}")
for label, n, phi in (("보류 2년(730일)", 730, 0.0), ("실거래 2.5년", 900, 0.0), ("10년(3,650일)", 3650, 0.0), ("2년, 자기상관 0.5", 730, 0.5)):
    d = make_diff(n, 16, phi); m = d.mean() * 365; s = stationary(d); i = iid(d)
    print(f"{label:<16}{m:>+12.1%}{f'[{s[0]:+.1%}, {s[1]:+.1%}]':>22}{s[1] - s[0]:>8.1%}{f'[{i[0]:+.1%}, {i[1]:+.1%}]':>22}{i[1] - i[0]:>8.1%}")


def holm(ps):
    """engine2.js holm() 을 그대로 옮김: None 은 빼고 보정, 순서가 뒤집히지 않게 누적 최댓값."""
    idx = sorted([(p, i) for i, p in enumerate(ps) if p is not None]); m = len(idx); out = [None] * len(ps); run = 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p)); out[i] = run
    return out


tests = [("처방 A", 0.012), ("처방 B", 0.030), ("처방 C", 0.041), ("처방 D", 0.200), ("월별(표본 15개)", None)]
adj = holm([p for _, p in tests])
print(f"\n{'가설':<14}{'원래 p':>8}{'Holm p':>9}  5%에서 남는가")
for (name, p), a in zip(tests, adj):
    print(f"{name:<14}{'—' if p is None else f'{p:.3f}':>8}{'—' if a is None else f'{a:.3f}':>9}  {'—' if a is None else ('예' if a < 0.05 else '아니오')}")
print("보정에 들어간 가설 수 m =", sum(p is not None for _, p in tests))
