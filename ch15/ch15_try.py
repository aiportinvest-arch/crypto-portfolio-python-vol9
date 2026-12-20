"""15장: 봉인 지문(SHA-256 앞 16자리)을 표준 라이브러리로 만든다.
파일 바이트를 그대로 해시하면 줄바꿈(CRLF/LF)·공백·키 순서까지 지문에 들어간다. 정규화(canon) 뒤 해시와 견준다.
이어 사전 등록부의 표본 밖 일수와 상태를 자료 기준일별로 계산한다(평가 24개월 = 720일)."""
import datetime as dt
import hashlib, json

spec = {"spec": "예시 처방 D", "periods": {"holdout": ["2022-01-01", "2023-12-31"]},
        "cores": {"AW_M": {"BTC": 0.30, "ETH": 0.15, "ALT": 0.10, "GOLD": 0.20, "CASH": 0.25}},
        "overlays": {"OT": "BTC가 200일 평균 아래면 코인 몫의 절반을 현금으로(월말 판단)"},
        "costs": {"coin_one_way": 0.003, "etf_gold_cash_one_way": 0.0005}}
sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16]
canon = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

text_lf = json.dumps(spec, ensure_ascii=False, indent=2)        # 사람이 읽는 파일 모양
file_lf = text_lf.encode("utf-8")
file_crlf = text_lf.replace("\n", "\r\n").encode("utf-8")       # 같은 내용, 줄바꿈만 다름
reordered = dict(reversed(list(spec.items())))                   # 같은 내용, 키 순서만 다름
changed = json.loads(text_lf); changed["costs"]["coin_one_way"] = 0.0031

rows = [("파일 바이트(LF)", sha16(file_lf)), ("파일 바이트(CRLF)", sha16(file_crlf)),
        ("키 순서만 바꾼 파일", sha16(json.dumps(reordered, ensure_ascii=False, indent=2).encode("utf-8"))),
        ("canon(원래 사전)", sha16(canon(spec))), ("canon(CRLF 파일을 다시 읽음)", sha16(canon(json.loads(file_crlf)))),
        ("canon(키 순서만 바꿈)", sha16(canon(reordered))), ("canon(비용 0.3%→0.31%)", sha16(canon(changed)))]
print(f"{'경우':<28}{'지문 앞 16자리':<18}LF 파일과 같은가")
for name, h in rows:
    print(f"{name:<28}{h:<18}{'예' if h == rows[0][1] else '아니오'}")
print("\ncanon 끼리 같은가(원래·CRLF·키 순서):", rows[3][1] == rows[4][1] == rows[5][1])

# 시험 장부 한 줄: 무엇을, 몇 번째로, 결과를 보기 전인지
ledger = [{"seq": 1, "spec": "예시", "sha256_16": sha16(file_lf), "N": 16, "note": "결과 보기 전"}]
ledger.append({"seq": 2, "event": "보류 구간 한 번 열기", "N_added": 0})
for line in ledger:
    print(json.dumps(line, ensure_ascii=False))


def status(asof, registered="2026-11-10", months=24):
    days = (dt.date.fromisoformat(asof) - dt.date.fromisoformat(registered)).days
    st = "evaluation pending" if days < months * 30 else "due"
    guard = "기준일이 등록일보다 앞섬" if days < 0 else ""
    return days, st, guard


print(f"\n{'자료 기준일':<12}{'표본 밖 일수':>10}  상태               점검")
for asof in ("2026-06-30", "2026-11-12", "2027-06-30", "2028-10-30", "2028-11-09"):
    d, s, gd = status(asof)
    print(f"{asof:<12}{d:>10}  {s:<19}{gd}")
