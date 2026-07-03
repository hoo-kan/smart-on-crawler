# E-market 재고/가격 모니터링 크롤러

> 오픈마켓 셀러로 스토어를 운영하며 겪은 **품절 페널티**와 **가격 변동 리스크**를 막기 위해 만든
> **재고/가격 모니터링 자동화 도구**입니다. 본인 셀러 계정과 본인이 등록한 상품을 대상으로 동작하며, 실제 운영에 적용했습니다.
> (저장소 이름 smart-on-crawler는 셀러 채널 **Smart**store와 당시 공급사 **온**채널에서 따왔습니다.)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.15.0-green.svg)](https://www.selenium.dev/)

## 한눈에

| | |
|---|---|
| **역할** | 백엔드·데이터 자동화 — 재고/가격 모니터링 |
| **스택** | Python · Selenium-Wire · Pandas |
| **규모** | 실운영 약 150개 상품 (공개 샘플은 40개 추출본) · 셀러 채널 ↔ 공급사 매칭 |
| **성과** | 매일 반복하던 수동 점검을 자동화 · 공급사 품절을 사전 감지해 주문 취소 페널티 예방 |
| **상태** | 아카이브(플랫폼 개편으로 미동작) · 샘플 데이터 **Mock 모드**로 로직 검증 |

---

## 프로젝트 배경

오픈마켓 스토어를 운영하면서 직면한 두 가지 리스크:

1. **품절 페널티** — 도매 공급사 품절을 늦게 발견 → 고객 주문 후 취소 → 페널티 발생 → 스토어 신뢰도 하락
2. **가격 변동** — 공급사 가격 변동을 놓침 → 이익 감소 또는 손해. 수동 확인은 한계가 명확

**해결**: 공급사 재고 상태를 자동 확인하고, 내 스토어 상품과 매칭해 품절 위험·가격 차이를 감지한다.

---

## 현재 상태 · 범위 · 한계

- **시점**: 수년 전 스마트스토어 셀러 운영 시절 작성해 실운영에 사용한 코드입니다. 동봉한 샘플 데이터는 당시 공급사(온채널) 수집본입니다.
- **미동작 사유**: 작성 후 시간이 지나며 스마트스토어·공급사 모두 화면 구조가 바뀌었습니다. 공급사 크롤러는 당시 온채널 사이트 기준 코드 그대로이며(동봉 샘플과 같은 출처), **실제 크롤링은 현재 동작하지 않습니다.**
- **이 저장소의 역할**: 크롤링 접근법(Request Interception)과 재고/가격 판정 로직의 전시.
- **검증 경로**: 샘플 데이터 기반 **Mock 모드** (`python main.py --mock`).
- **범위**: 본인이 운영하던 셀러 계정과 본인이 등록한 상품, 본인이 거래하던 공급사만 대상이었습니다. 다른 셀러·고객 등 제3자의 개인·거래 데이터는 수집하지 않았으며, 공급사 데이터도 본인이 계약·소싱하던 상품 정보에 한정됩니다.
- **약관**: 플랫폼 자동 수집은 약관상 민감할 수 있는 영역임을 인지하고 있습니다.
- **공개 범위**: 저장소에 자격증명·실데이터를 포함하지 않습니다(`.env`는 `.gitignore` 처리). 동봉한 샘플은 온채널 시절 수집본의 일부입니다.

---

## 핵심 역량 (백엔드 전이)

크롤러라는 형태지만, 이 프로젝트가 증명하는 역량은 백엔드로 전이됩니다.

- **네트워크 계층에서 문제 풀기**: Virtual Scrolling으로 DOM에 일부만 렌더되는 한계를, UI 우회가 아니라 요청을 가로채 page size를 키워 **JSON 응답을 직접 수집**하는 방식으로 해결(Request Interception).
- **관심사 분리·테스트 가능 설계**: 재고/가격 판정 로직을 crawler·webdriver와 분리한 순수 모듈(`inventory.py`)로 추출 → selenium 없이 **단위 테스트(6케이스)**로 회귀 고정.
- **데이터 매칭·조인**: 셀러 상품과 공급사 재고를 상품 코드 기준으로 매칭해 품절 위험·가격 차이를 추출(Pandas).
- **범위·중단 판단**: 자동 등록을 80%에서 ROI 판단으로 멈춘 우선순위 결정, 약관 민감성 인지 — "무엇을 만들지/멈출지"를 판단한 흔적.
- **레거시 개선**: 609줄 단일 파일을 책임이 분리된 모듈 구조로 리팩토링하고, "왜 당시엔 단일 파일이 최선이었나"까지 문서화([REFACTORING.md](REFACTORING.md)).

---

## 시스템 구조

- **`crawlers/`** — 수집 계층. `base.py`(WebDriver·로깅·공통 유틸)를 상속해 `smartstore.py`(셀러 채널, Request Interception)·`onchannel.py`(공급사, DOM 파싱).
- **`inventory.py`** — 판정 계층(순수 함수 `find_stockout_risks`·`find_price_diffs`). 수집과 분리돼 selenium 없이 단독 검증.
- **`main.py`** — 진입점. CSV 로드·콘솔 출력(I/O)을 맡고 판정은 `inventory`에 위임.

**왜 이 구조인가**: ① 수집(외부 의존·불안정)과 판정(순수 로직)을 분리해, 외부 사이트 없이도 핵심 로직을 단위 테스트로 고정한다. ② DOM 파싱 대신 Request Interception을 택해 Virtual Scrolling 제약을 API 계층에서 우회한다.

```
smart-on-crawler/
├── crawlers/          # 수집 계층 (base · smartstore · onchannel)
├── inventory.py       # 판정 계층 (순수 함수)
├── main.py            # 진입점 (Mock Data Mode)
├── sample_data/       # Mock 데이터
├── tests/             # 단위 테스트
└── REFACTORING.md     # 레거시 → 모듈 분리 과정
```

---

## 기술 하이라이트 — Request Interception

셀러 어드민의 상품 목록은 Virtual Scrolling을 사용해 DOM에 일부만 렌더링됩니다.

**문제**: 공식적으로 1000개까지 조회 가능하지만, DOM 파싱 시 스크롤 밖 요소는 태그만 있고 실제 값이 없음.

**해결**: Request Interception으로 JSON 응답을 직접 활용. (아래는 핵심만 발췌 — 실제 코드는 method·Content-Type 검증과 Content-Length 재계산을 포함, `crawlers/smartstore.py` 참조.)

```python
def _interceptor(self, request):
    """
    Virtual Scrolling 대응:
    - DOM에는 일부만 렌더링되지만 JSON 응답에는 전체 데이터가 있음
    - 요청의 page size를 키워 전체 데이터를 한 번에 수집
    """
    if request.path == '/api/products/list/search':
        data = json.loads(request.body)
        data['size'] = '300'  # 등록 상품 약 150개 기준 (해당 API는 문자열 수치 필드)
        request.body = json.dumps(data).encode()
```

**효과**: Virtual Scrolling 제약을 우회해 전체 상품 데이터를 한 번에 수집.

---

## 완성하여 운영한 기능 / 중단한 기능

**완성하여 운영 — 재고 모니터링**

- 내 스토어 상품 목록 크롤링 → 공급사 재고 상태 확인 → 품절 위험 리스트 생성 → 가격 차이 감지.
- 약 150개 상품을 자동 점검해 수동 확인을 대체, 공급사 품절로 인한 주문 취소 페널티를 예방.

**80%에서 중단 — 자동 등록 (중단 판단 근거)**

- 완료: 공급사 상품 파싱 / 미구현: 셀러 채널 등록 API 연동.
- **중단 판단**: 자동 등록은 가격 정책 분기(공급사별 마진·옵션가)가 모니터링 대비 복잡했고, 이 시점에 스토어 운영을 접어 ROI가 사라졌습니다. "완성 가능했으나 더 만들 가치가 없어 멈춘" 우선순위 판단입니다.

---

## 사용 기술

- **Selenium-Wire**: Request/Response Interception
- **Pandas**: 데이터 매칭·처리
- **python-dotenv**: 환경 변수 관리

---

## 실행 방법

```bash
pip install -r requirements.txt
python main.py --mock      # 샘플 데이터 기반 Mock 모드
```

**출력 예시**:

```
=== 재고 모니터링 시작 ===

스마트스토어 등록 상품: 40개
공급사 품절 상품: 16개

⚠️  품절 위험 상품: 16개

품절 위험 상품 목록:
              productName sellerManagementCode productStatusType  stockQuantity
3                 태블릿 거치대            CH1393727              SALE             60
5     복실기모 커플 망토 잠옷 (이벤트)            CH1422791        OUTOFSTOCK              0
6               심쿵 체크 머플러            CH1415902              SALE            120
8            분위기 니트 울 벙거지            CH1422487              SALE             90
10           안전 일산화탄소 경보기            CH1087171              SALE              8
11     한겨울 융털 방한 양말 (1+1)            CH1413995        OUTOFSTOCK              0
...  (총 16건)

👉 조치 필요: 해당 상품의 재고를 확인하고 품절 처리하세요.

=== 재고 모니터링 완료 ===
```

> 핵심 가치: 내 스토어는 **판매중(SALE)**인데 공급사가 품절된 상품(위 16건 중 다수)을, 고객 주문 취소·페널티가 나기 전에 잡아낸다.

> 실제 크롤링 모드는 위 '현재 상태'대로 플랫폼 개편으로 동작하지 않습니다. 로직은 Mock 모드로 검증하세요.

---

## 테스트

핵심 판정 로직을 crawler·webdriver와 분리한 `inventory` 모듈(`find_stockout_risks`, `find_price_diffs`)에 대한 단위 테스트를 제공합니다. selenium 없이 pandas만으로 실행됩니다.

```bash
python -m unittest discover -s tests -t .
```

---

## 개발 과정 · 문서

- [REFACTORING.md](REFACTORING.md) — 609줄 단일 파일 레거시를, 책임이 분리된 모듈 구조로 개선한 과정과 근거.
- 커밋 이력은 원본(단일 파일 `crawler.py`, 비공개)을 모듈 구조로 재구성해 공개하는 과정을 정리한 것으로, 원작 시점과 다릅니다.

---

## 향후 개선 (우선순위순)

1. 로그인 실패 재시도 + Custom Exception
2. URL·타임아웃 등 설정값 config 분리
3. 클라우드 스케줄러(Lambda/Cloud Functions) + 알림(Slack/이메일)

---


## License

열람·참고 목적으로 공개합니다 — 별도 라이선스를 부여하지 않습니다.

---

## Author

- GitHub [@hoo-kan](https://github.com/hoo-kan)

> 이 프로젝트로 보여주려는 것: 실데이터로 검증한 문제 해결 + 레거시를 설명 가능한 코드로 개선하는 역량.
