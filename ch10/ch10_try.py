"""10장: 포트폴리오 변동성과 위험 비중(engine.js 의 covFrom·portVol·riskContrib)을 옮기고,
추세 덮개가 켜진 달의 배분(sim/engine.py 의 scale_coins)을 계산한다. 변동성·상관은 지어낸 값이다."""
import math


def cov_from(vols, corr):
    return [[vi * vj * corr[i][j] for j, vj in enumerate(vols)] for i, vi in enumerate(vols)]


def port_vol(w, cov):
    return math.sqrt(max(sum(w[i] * w[j] * cov[i][j] for i in range(len(w)) for j in range(len(w))), 0))


def risk_contrib(w, cov):
    s = [sum(wj * cov[i][j] for j, wj in enumerate(w)) for i in range(len(w))]
    v = sum(wi * si for wi, si in zip(w, s))
    return [wi * si / v if v > 0 else 0 for wi, si in zip(w, s)]


def scale_coins(w, k, coins=("BTC", "ETH", "ALT")):
    w = dict(w); cut = 0.0
    for a in list(w):
        if a in coins:
            cut += w[a] * (1 - k); w[a] *= k
    w["CASH"] = w.get("CASH", 0) + cut
    return w


# 엔진 시험 1번: 2자산 닫힌 식
v = port_vol([0.2, 0.8], cov_from([0.6, 0.15], [[1, .3], [.3, 1]]))
print(f"2자산 시험(변동성 60%·15%, 비중 20·80, 상관 0.3): {v:.16f}")

names = ["BTC", "ETH", "ALT", "GOLD", "CASH"]
vols = [0.45, 0.62, 0.80, 0.15, 0.0]
corr = [[1, .82, .78, .10, 0], [.82, 1, .80, .10, 0], [.78, .80, 1, .10, 0], [.10, .10, .10, 1, 0], [0, 0, 0, 0, 1]]
C = cov_from(vols, corr)


def show(title, w):
    rc = risk_contrib([w.get(n, 0) for n in names], C)
    vol = port_vol([w.get(n, 0) for n in names], C)
    coin_w = sum(w.get(n, 0) for n in names[:3]); coin_rc = sum(rc[:3])
    print(f"\n{title}\n  변동성 {vol:.1%}, 코인 몫 {coin_w:.0%}, 코인 위험 비중 {coin_rc:.1%}")
    print("  " + "  ".join(f"{n} {w.get(n, 0):.0%}->{r:.1%}" for n, r in zip(names, rc)))


AW_G = {"BTC": .40, "ETH": .20, "ALT": .10, "GOLD": .15, "CASH": .15}
show("화면처럼 코인 세 칸만(합 70%, 나머지는 위험 0)", {"BTC": .40, "ETH": .20, "ALT": .10})
show("A 코어 다섯 칸(금 15·현금 15)", AW_G)
show("덮개가 켜진 달(k=0.5, 코인 몫 절반을 현금으로)", scale_coins(AW_G, 0.5))
show("코인을 비중 그대로 100% 로 다시 나눈 경우(화면 리밸런싱의 방식)",
     {n: AW_G[n] / 0.7 for n in names[:3]})

print("\nSOL 대역 변동성을 바꾸면 알트 10% 의 위험 몫")
for sv in (0.6, 0.8, 1.2):
    vols2 = vols[:2] + [sv] + vols[3:]
    rc = risk_contrib([AW_G[n] for n in names], cov_from(vols2, corr))
    print(f"  알트 변동성 {sv:.0%}: 알트 위험 비중 {rc[2]:.1%}, BTC {rc[0]:.1%}")
