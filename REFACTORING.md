# 리팩토링 과정

> **목표**: 레거시 코드를 유지보수 가능한 구조로 개선  
> **전략**: 모듈 분리 + 문서화 + Mock Data Mode

---

## 레거시 코드 특징

### 설계 의도

**단일 파일 구조를 선택한 이유**:

- Google Colab에서 간편하게 조회 가능
- 외부 환경에서도 단일 파일만으로 실행 가능
- 빠른 프로토타이핑 및 테스트

> [!NOTE]
> **당시 상황**
>
> 수년 전, 실제 비즈니스 문제를 빠르게 해결하기 위해 작성한 코드입니다.
> 단일 파일 구조는 **의도적인 선택**이었으며, 당시 목적에는 적합했습니다.
> 원본 crawler.py(609줄)는 저장소에 포함하지 않았습니다 — 비공개 보관, 요청 시 공유.

### 구조

```
crawler.py (609줄)
├── Crawler 클래스 (Base)
│   ├── __init__(): WebDriver 초기화
│   ├── 공통 유틸리티 메서드 (find_css, save_df_to_csv 등)
│   └── 40개 메서드
├── SsCrawler 클래스 (Smartstore)
│   ├── Request Interception
│   ├── 로그인 자동화
│   └── 상품 목록 크롤링
└── OnCrawler 클래스 (온채널)
    ├── DOM 파싱
    ├── 로그인 자동화
    └── 상품 정보 추출
```

### 장점

1. **실행 가능성**: 단일 파일로 어디서든 실행 가능
2. **빠른 개발**: 프로토타이핑 속도 빠름
3. **실제 사용**: 2.7MB 실제 데이터 수집 성공

### 개선 필요 사항

1. **가독성**: 609줄 단일 파일은 이해하기 어려움
2. **유지보수**: 기능 추가/수정 시 영향 범위 파악 어려움
3. **재사용성**: 다른 프로젝트에서 재사용하기 어려움
4. **문서화**: 주석 부족, 특히 복잡한 로직 설명 없음

---

## 개선 사항

### 1. 모듈 분리

**Before**: 단일 파일 609줄

```
crawler.py (609줄)
├── Crawler 클래스
├── SsCrawler 클래스
└── OnCrawler 클래스
```

**After**: 모듈 분리

```
crawlers/
├── base.py          # Crawler 공통 기능
├── smartstore.py    # SsCrawler
├── onchannel.py     # OnCrawler
└── __init__.py      # 패키지 초기화
```

**효과**:

- 가독성 향상: 각 파일이 명확한 책임을 가짐
- 유지보수 용이: 기능별로 파일이 분리되어 수정 영향 범위 명확
- 재사용성 증가: 필요한 모듈만 import 가능

### 2. 공통 기능 계층 검증·이동

**Before**: 단일 파일 안의 공통 계층

> [!NOTE]
> **레거시 코드의 설계**
>
> 사실 대부분의 중복 함수는 이미 `Crawler` 클래스에 선언되어 있었습니다.
> `SsCrawler`와 `OnCrawler`는 `Crawler`를 상속받아 사용했습니다.

레거시 코드에서도 공통 기능은 `Crawler` 클래스에 잘 정리되어 있었습니다:

```python
# Crawler 클래스 (레거시)
class Crawler:
    def find_css(self, selector, driver=None):
        if driver is None:
            driver = self.driver
        return driver.find_element(By.CSS_SELECTOR, selector)

    def save_df_to_csv(self, data, path):
        # ... CSV 저장 로직
```

**After**: 공통 계층을 `base.py`로 이동하고 docstring 보강 (로직은 검증 후 유지)

```python
# crawlers/base.py (리팩토링)
class Crawler:
    def find_css(self, selector, driver=None):
        """CSS 셀렉터로 단일 요소 검색"""
        if driver is None:
            driver = self.driver
        return driver.find_element(By.CSS_SELECTOR, selector)
```

**효과**:

- 공통 계층이 독립 파일이 되어 상속 구조가 폴더 구조에서 바로 읽힘
- 문서화 개선: Docstring 추가로 사용법 명확화

### 3. 주석 및 Docstring 추가

**Before**: 주석 최소

```python
def _interceptor(self, request):
    if request.method == 'POST':
        # ...
```

**After**: 상세 설명 추가

```python
def _interceptor(self, request):
    """
    Request Interception

    Virtual Scrolling 대응:
    - 스마트스토어는 DOM에 일부만 렌더링
    - JSON 응답에는 전체 데이터 포함
    - 페이지 사이즈를 조정하여 전체 데이터 수집
    """
    # ...
```

**효과**:

- 코드 이해도 향상: 복잡한 로직의 의도 명확화
- 설명 가능성: 기술적 선택의 이유를 기록으로 남겨 근거 추적 가능

### 4. Mock Data Mode 추가

**Before**: 실제 크롤링만 가능

```python
# 레거시: 실제 사이트 접속 필수
ss_crawler = SsCrawler()
ss_data = ss_crawler.craw_prod_info_list()
```

**After**: Mock Data Mode 추가

```python
# 리팩토링: 샘플 데이터로 실행 가능
if args.mock:
    ss_data = pd.read_csv('sample_data/ss_prod_info_sample.csv')
    on_data = pd.read_csv('sample_data/on_prod_info_sample.csv')
```

**효과**:

- 실행 가능성: 사이트 변경 후에도 로직 검증 가능
- 검증 개방성: 읽는 사람이 직접 실행해 확인 가능

---

## 성장 포인트

### 1. 아키텍처 이해

- **Before**: 빠른 개발을 위한 단일 파일 (의도적 선택)
- **After**: 유지보수를 위한 모듈 분리
- **학습**: 상황에 맞는 아키텍처 선택의 중요성

### 2. 코드 품질

- **Before**: 최소한의 주석, 빠른 구현
- **After**: 상세한 Docstring, 명확한 의도 전달
- **학습**: 코드는 작성보다 읽히는 시간이 더 길다

### 3. 유지보수성

- **Before**: 기능별 분리 없음
- **After**: 명확한 책임 분리
- **학습**: 확장 가능한 구조의 중요성

### 4. 실행 가능성

- **Before**: 실제 사이트 접속 필수
- **After**: Mock Data Mode로 언제든 실행 가능
- **학습**: 공개하는 코드는 실행 가능해야 한다

---

## 완료한 개선

- **단위 테스트** — 핵심 판정 로직을 crawler와 분리한 `inventory` 모듈로 추출하고, 샘플 데이터로 검증하는 단위 테스트를 추가(`tests/test_inventory.py`, selenium 없이 pandas만으로 실행).

## 다음 개선 계획 (우선순위순)

1. **에러 핸들링 강화** — 로그인 실패 재시도와 Custom Exception 도입.
2. **설정 분리** — URL·타임아웃 등 환경별 설정값을 config로 분리.

---

## 회고

### 레거시 코드의 가치

- 실제 비즈니스 문제를 해결했다
- 150개 상품 재고 상태를 관리했다.
- 빠른 프로토타이핑으로 가설을 검증했다

### 리팩토링의 가치

- 코드를 다시 읽으며 당시의 선택을 이해했다
- 더 나은 구조로 개선하는 방법을 배웠다
- 공개를 준비하며 설명 가능한 코드를 작성했다

### 배운 점

> "완벽한 코드는 없다. 상황에 맞는 코드가 있을 뿐이다."
> — 프로젝트 회고 중

- 당시에는 단일 파일이 최선의 선택이었다
- 지금은 모듈 분리가 더 나은 선택이다
- 중요한 것은 **왜 그렇게 했는지** 설명할 수 있는 것이다
