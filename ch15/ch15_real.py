"""15장(앱 원본 필요): 봉인한 사양 파일과 시험 엔진의 SHA-256 앞 16자리를 다시 계산해 시험 장부와 대조한다.
보류 구간 잠금 표시와 사이트 사전 등록부의 기준일·표본 밖 일수도 읽는다."""
import hashlib, json, os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

if "AIPORT_ROOT" not in os.environ:
    print("앱 소스가 없으면 out/ 의 출력을 읽는다. AIPORT_ROOT 에 앱 원본 루트를 지정"); sys.exit(0)
ROOT = Path(os.environ["AIPORT_ROOT"])
sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16]

ledger = [json.loads(x) for x in (ROOT / "spec" / "ledger.jsonl").read_text(encoding="utf-8").splitlines()]
book = {"spec_v1": "5f3a61bba3489e03", "spec_v2": "3cc2b4fb42c11ae9", "spec_v3": "ffd7f45a41981e45"}
print("== 사양 파일: 파일 바이트 해시 / 줄바꿈을 LF로 바꾼 해시 / 장부 값 ==")
for name in ("spec_v1", "spec_v2", "spec_v3"):
    b = (ROOT / "spec" / f"{name}.json").read_bytes()
    led = next(x["sha256_16"] for x in ledger if x.get("spec") == name)
    print(f"{name}: {sha16(b)}  LF {sha16(b.replace(b'\r\n', b'\n'))}  장부 {led}  책 {book[name]}  "
          f"일치 {sha16(b) == led == book[name]}  CRLF {b.count(b'\r\n')}줄")

eng = (ROOT / "sim" / "engine.py").read_bytes()
print("\n== 시험 엔진 ==")
print(f"sim/engine.py 지금 {sha16(eng)} / 책(정정 후) 546dfc7a4b7420b4 / 장부 1번 줄(첫 봉인) {ledger[0]['engine_sha256_16']}")
print("지금 사본이 정정 후 엔진과 같은가:", sha16(eng) == "546dfc7a4b7420b4")

print("\n== 시험 장부 ==")
for x in ledger:
    print(x["seq"], x.get("spec", ""), x.get("event", "")[:34], "N", x.get("N", x.get("N_total", "+" + str(x.get("N_added", 0)))))

print("\n== 보류 구간 잠금 표시 ==")
for lock in ("holdout.LOCK", "aw_holdout.LOCK"):
    p = ROOT / "results" / lock
    print(lock, repr(p.read_text(encoding="utf-8")) if p.exists() else "없음")

print("\n== 채점 스크립트에서 잠금을 다루는 줄 ==")
for script in ("run_holdout_live.py", "run_aw.py"):
    for no, line in enumerate((ROOT / "sim" / script).read_text(encoding="utf-8").splitlines(), 1):
        if "LOCK" in line or "if False" in line:
            print(f"{script}:{no}: {line.strip()[:72]}")

pr = json.load(open(ROOT / "site_book" / "data" / "prereg.json", encoding="utf-8"))
print("\n== 사이트 사전 등록부(책용 빌드) ==")
print("자료 기준일", pr["asof"], "/ 등록일", pr["registry"]["registered"], "/ 표본 밖 일수", pr["out_of_sample_days_so_far"], "/ 상태", pr["status"])
print("가설:", ", ".join(f"{s['id']} {s['rule']}·{s['metric']}" for s in pr["registry"]["studies"]))
