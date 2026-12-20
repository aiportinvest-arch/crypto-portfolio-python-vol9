"""12장: 변동성 원뿔(engine2.js 의 rollStd·volCone)과 꼬리 탐색(tail)을 파이썬으로 옮겨,
꼬리가 두꺼운 합성 가격 730일(조용한 기간 뒤 거친 기간)에 적용한다. 합성 자료이며 실제 성과가 아니다."""
import math, random, statistics as st


def quantile(a, q):
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]


def roll_std(x, n):
    return [None] * (n - 1) + [st.stdev(x[i - n + 1:i + 1]) for i in range(n - 1, len(x))]


def vol_cone(c, wins=(7, 14, 30, 60, 90, 180, 365), qs=(0.05, 0.25, 0.5, 0.75, 0.95)):
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]; out = []
    for n in wins:
        if len(lr) > n + 30:
            v = [x * math.sqrt(365) for x in roll_std(lr, n) if x is not None]
            out.append({"n": n, "q": [quantile(v, p) for p in qs], "now": v[-1],
                        "rank": sum(x < v[-1] for x in v) / len(v)})
    return out


def tail(c, h, q):
    lr = [math.log(c[i + 1] / c[i]) for i in range(len(c) - 1)]
    s = [math.expm1(sum(lr[i - h + 1:i + 1])) for i in range(h - 1, len(lr))]
    v = quantile(s, 1 - q); bad = [x for x in s if x <= v]
    z = -1.6448536269514722 if q == 0.95 else None             # 정규 분위수(95% 만 사용)
    return {"n": len(s), "var": v, "cvar": st.mean(bad), "exceed": len(bad),
            "normal": st.mean(s) + st.stdev(s) * z, "worst": min(s)}


g = random.Random(12); c = [100.0]
for d in range(729):
    sd = 0.022 if d < 500 else 0.040                          # 마지막 229일이 거칠다
    t = g.gauss(0, 1) / math.sqrt(g.gammavariate(1.5, 1 / 1.5))   # 자유도 3 의 t 분포 근사(꼬리가 두꺼움)
    c.append(c[-1] * math.exp(-0.0003 + sd * t / math.sqrt(3)))

print("창     5%    50%    95%   지금   지금보다 낮았던 비율")
for r in vol_cone(c):
    print(f"{r['n']:3d}일 {r['q'][0]:5.0%} {r['q'][2]:6.0%} {r['q'][4]:6.0%} {r['now']:6.0%}   {r['rank']:5.0%}")

for h in (1, 7, 30):
    tl = tail(c, h, 0.95)
    print(f"\n{h}일 꼬리(95%): VaR {tl['var']:.1%}, CVaR {tl['cvar']:.1%}, 정규 가정 VaR {tl['normal']:.1%},"
          f" 넘은 횟수 {tl['exceed']}/{tl['n']}, 최악 {tl['worst']:.1%}")

# 같은 가격에서 '조용한 기간만' 본 원뿔: 창 길이가 같아도 표본 기간이 결론을 바꾼다
calm = vol_cone(c[:501], wins=(30, 90))
print("\n조용한 500일만으로 만든 원뿔: " + ", ".join(f"{r['n']}일 중앙 {r['q'][2]:.0%}" for r in calm))
