"""18장: 공개판 수집기(binance_vision.py collect_symbol)의 '지난달 월 묶음 404' 처리 수정 전후를 가짜 저장소로 흉내 낸다.
네트워크·파일 쓰기 없음. 가짜 저장소 규칙: 상장 2024-03-05, 지난달 월 묶음은 매월 3일까지 404, 일 묶음은 어제 것까지 있다.
"""
import datetime as dt, hashlib

LIST = dt.date(2024, 3, 5)

def month_file(y, m, today):
    first_day_next = dt.date(y + (m == 12), m % 12 + 1, 1)
    if first_day_next <= LIST: return None                            # 상장 전 달
    if (today - first_day_next).days < 3: return None                 # 아직 안 올라옴(월초 사흘)
    d, out = max(dt.date(y, m, 1), LIST), []
    while d.month == m: out.append(d); d += dt.timedelta(days=1)
    return out

def day_file(d, today):
    return [d] if LIST <= d < today else None

def months(start, end):
    y, m = start
    while (y, m) <= end:
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)

def collect(today, done, store, fixed):
    last = today.replace(day=1) - dt.timedelta(days=1)
    for y, m in months((2024, 1), (last.year, last.month)):
        key = f"M{y}-{m:02d}"
        if key in done: continue
        rows = month_file(y, m, today)
        if rows is None:
            if fixed and (y, m) == (last.year, last.month):           # 수정: 지난달이면 일 묶음으로 메우고 done 에 넣지 않음
                d = dt.date(y, m, 1)
                while d.month == m:
                    r = day_file(d, today)
                    if r and f"D{d}" not in done: store[f"D{d}"] = r; done.add(f"D{d}")
                    d += dt.timedelta(days=1)
                continue
            done.add(key); continue                                   # 수정 전: 무조건 '상장 전 달'
        store[key] = rows; done.add(key)
    d = today.replace(day=1)
    while d < today:                                                  # 이번 달 일 묶음
        r = day_file(d, today)
        if r and f"D{d}" not in done: store[f"D{d}"] = r; done.add(f"D{d}")
        d += dt.timedelta(days=1)
    for k in [k for k in store if k[0] == "D"]:                       # 월 묶음이 생긴 달의 일 묶음 정리
        dd = dt.date.fromisoformat(k[1:])
        if f"M{dd.year}-{dd.month:02d}" in store: del store[k]; done.discard(k)

def nov_days(store):
    s = set()
    for v in store.values(): s |= {d for d in v if (d.year, d.month) == (2026, 11)}
    return len(s), dt.date(2026, 11, 30) in s

print("수집기 | 11-30 실행 뒤 | 12-02 실행 뒤 | 12-05 실행 뒤 | 11-30 있음? | 11월 월 묶음")
for fixed in (False, True):
    done, store, cnt = set(), {}, []
    for t in (dt.date(2026, 11, 30), dt.date(2026, 12, 2), dt.date(2026, 12, 5)):
        collect(t, done, store, fixed); cnt.append(nov_days(store)[0])
    rec = "받음" if "M2026-11" in store else ("상장 전 달로 잘못 기록" if "M2026-11" in done else "없음")
    print(f"{'수정 후' if fixed else '수정 전'} | {cnt[0]} | {cnt[1]} | {cnt[2]} | {'예' if nov_days(store)[1] else '아니오'} | {rec}")
print("상장 전 달로 기록된 달:", sorted(k for k in done if k[0] == "M" and k not in store))

# fetch_zip 의 체크섬 대조(54~65줄)만 따로
blob = b"1704067200000,100.0,101.0,99.0,100.5"           # 가짜 일봉 한 줄
want = hashlib.sha256(blob).hexdigest()
for name, got in (("내려받은 그대로", blob), ("한 바이트 깨짐", blob[:-1] + b"6")):
    print(f"체크섬 대조({name}):", "통과" if hashlib.sha256(got).hexdigest() == want else "checksum mismatch → 저장하지 않음")
