# 가상자산 포트폴리오, 증거만큼만 짜라 — 파이썬 코드판 9권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다. 책이 따라가는 사이트는 aicoininvesting.com 입니다.

## 구성

| 폴더 | 장 | 스크립트 | 실행 결과 |
|---|---|---|---|
| `ch01/` | 1장 이 책의 질문 | ch01_real.py, ch01_try.py | out/ |
| `ch02/` | 2장 가상자산 유니버스 지도 | ch02_real.py, ch02_try.py | out/ |
| `ch03/` | 3장 잃는다는 것의 측정 | ch03_real.py, ch03_try.py | out/ |
| `ch04/` | 4장 역할의 분산 | ch04_real.py, ch04_try.py | out/ |
| `ch05/` | 5장 코어 만들기 | ch05_real.py, ch05_try.py | out/ |
| `ch06/` | 6장 위험 예산과 덮개 | ch06_real.py, ch06_try.py, ch06_try_b.py | out/ |
| `ch07/` | 7장 위성과 모멘텀 | ch07_real.py, ch07_try.py | out/ |
| `ch08/` | 8장 비용·세금·보관 | ch08_real.py, ch08_try.py | out/ |
| `ch09/` | 9장 리밸런싱·적립·인출 | ch09_real.py, ch09_try.py, ch09_try_b.py | out/ |
| `ch10/` | 10장 처방 A | ch10_real.py, ch10_try.py, ch10_try_b.py | out/ |
| `ch11/` | 11장 처방 B | ch11_real.py, ch11_try.py, ch11_try_b.py | out/ |
| `ch12/` | 12장 처방 C | ch12_real.py, ch12_try.py, ch12_try_b.py | out/ |
| `ch13/` | 13장 처방 D | ch13_real.py, ch13_try.py | out/ |
| `ch14/` | 14장 운용 달력과 점검표 | ch14_real.py, ch14_try.py, ch14_try_b.py | out/ |
| `ch15/` | 15장 책 포트폴리오의 실시간 기록 | ch15_real.py, ch15_try.py | out/ |
| `ch16/` | 16장 한계와 맺음 | ch16_real.py, ch16_try.py | out/ |
| `ch17/` | 17장 올웨더를 가상자산으로 넓힌다 | ch17_real.py, ch17_try.py | out/ |
| `ch18/` | 18장 올웨더 방안의 시험 | ch18_real.py, ch18_try.py, ch18_try_b.py | out/ |
| `ch19/` | 19장 올웨더 A | ch19_real.py, ch19_try.py | out/ |
| `ch20/` | 20장 올웨더 B | ch20_try.py, ch20_try_b.py | out/ |
| `ch21/` | 21장 올웨더 C | ch21_real.py, ch21_try.py | out/ |
| `ch22/` | 22장 올웨더 D | ch22_real.py, ch22_try.py | out/ |
| `ch23/` | 23장 올웨더 운용법 | ch23_real.py, ch23_try.py | out/ |
| `ch24/` | 24장 제2부 한계와 책 전체 맺음 | ch24_real.py, ch24_try.py | out/ |

부록의 스크립트 목록과 코드 찾아보기는 책에 있습니다.

## 실행

환경: Python 3.10 이상(저자 환경 3.13), numpy, pandas 2.2 이상.

```
pip install -r requirements.txt
python -B ch01/ch01_try.py
```

- `chNN_try*.py` 는 앱 소스 없이 돕니다. 숫자 자료는 스크립트가 만드는 합성 자료이거나 설명용 가정입니다.
- `chNN_real*.py` 는 사이트와 시험 엔진의 소스·결과 파일(앱 원본)을 읽습니다. 이 저장소에는 앱 원본이 들어 있지 않습니다. 원본 루트 폴더(그 아래 `site_book/`, `sim/`, `spec/`, `results/` 가 있는 폴더)를 환경 변수 `AIPORT_ROOT` 로 알려 주어야 돕니다. 원본이 없으면 안내 문구를 찍고 끝납니다. 이때는 `out/` 의 출력을 읽으십시오.
- `out/` 의 파일은 저자의 환경에서 실제로 돌려 얻은 출력입니다.
- 엔진을 불러오는 스크립트는 `PYTHONDONTWRITEBYTECODE=1` 을 주고 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

라이선스: MIT (LICENSE).
