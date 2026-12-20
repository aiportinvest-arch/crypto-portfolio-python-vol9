"""24장 직접 해 볼 것: 파이프라인이 공개 파일을 내보내기 전에 스스로 거르는 세 가지 점검을 작은 자료로 돌린다.
① NaN·Infinity 를 null 로 바꾸는 안전한 JSON 쓰기(derive.py:10-19) ② NaN 이 남은 JSON 을 읽기에서 막기
③ 가격 수준이 공개 파일에 남았는지 찾기 — 단순 포함 검사(derive.py:353)와 숫자 경계 검사(derive_book.py:116) 비교.
"""
import io, json, math, re
import numpy as np

def _clean(o):
    if isinstance(o, float): return o if math.isfinite(o) else None
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_clean(v) for v in o]
    if isinstance(o, np.generic): return _clean(o.item())
    return o

plain = {"vol30": 0.52, "ret1y": float("nan"), "ratio": float("inf")}
buf = io.StringIO(); json.dump(plain, buf)
print("① 기본 json.dump   :", buf.getvalue())
try:
    json.dumps(plain, allow_nan=False)
except ValueError as e:
    print("   allow_nan=False  :", type(e).__name__, "-", e)
rec = {**plain, "n": np.int64(729), "skew": np.float32(-0.25)}
try:
    json.dumps(rec)
except TypeError as e:
    print("   numpy 정수 그대로 :", type(e).__name__, "-", e)
print("   _clean 뒤 쓰기    :", json.dumps(_clean(rec), allow_nan=False))

def strict_load(txt):
    def bad(x): raise ValueError(x)
    return json.loads(txt, parse_constant=bad)
print()
for txt in ('{"vol30": 0.52}', '{"vol30": NaN}', '{"ratio": Infinity}'):
    try:
        strict_load(txt); print("②", txt, "→ 통과")
    except ValueError as e:
        print("②", txt, "→ 막음", e)

print()
px = 61234.5                                     # 가상의 마지막 종가
files = {
    "risk.json":      '{"vol30":0.4412,"mdd":-0.7712}',
    "leak.json":      '{"last":61234.50,"x":1}',
    "underwater.json": '{"series":[-0.161234,-0.2,0.3161235,-0.1]}',
    "fan.json":       '{"q":[0.061234,61235,-0.2]}',
}
def naive(txt):                                  # derive.py:353 과 같은 단순 포함
    return f"{px:.2f}" in txt or f"{round(px)}," in txt
def bounded(txt):                                # derive_book.py:116 과 같은 숫자 경계
    pats = {f"{px:.2f}", f"{px:.6g}", f"{round(px)},"}
    return any(len(s.replace('.', '').replace(',', '')) >= 4 and re.search(r'(?<![\d.])' + re.escape(s) + r'(?![\d])', t)
               for s in pats for t in [txt])
print("③ 파일 | 단순 포함 | 숫자 경계")
for name, txt in files.items():
    print(f"   {name} | {'걸림' if naive(txt) else '-'} | {'걸림' if bounded(txt) else '-'}")
print("   찾는 문자열:", sorted({f'{px:.2f}', f'{px:.6g}', f'{round(px)},'}))
