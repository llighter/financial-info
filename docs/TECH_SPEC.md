# 기술 명세서 (Technical Specification)

## 프로젝트 개요

**프로젝트명**: 기업 재무 비교 분석 시스템
**버전**: 1.0.0
**작성일**: 2025-10-06
**언어**: Python 3.13+

## 1. 시스템 아키텍처

### 1.1 전체 구조

```
┌─────────────────────────────────────────────────────────┐
│                   사용자 인터페이스                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Streamlit UI │  │ CLI (단일)    │  │ CLI (비교)    │  │
│  │   (app.py)   │  │(company_     │  │(compare_     │  │
│  │              │  │financials.py)│  │companies.py) │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   비즈니스 로직 계층                        │
│  ┌──────────────────────────────────────────────────┐  │
│  │         CompanyFinancials 클래스                  │  │
│  │  - 데이터 조회 메서드                              │  │
│  │  - 지표 계산 메서드                               │  │
│  │  - 포맷팅 유틸리티                                │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   데이터 계층                             │
│  ┌──────────────────────────────────────────────────┐  │
│  │              yfinance API                         │  │
│  │  - Yahoo Finance 데이터 제공                      │  │
│  │  - 실시간 시장 데이터                              │  │
│  │  - 재무제표 데이터                                 │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 1.2 데이터 플로우

```
사용자 입력 (티커)
    ↓
CompanyFinancials 클래스 초기화
    ↓
yfinance API 호출
    ↓
데이터 수집 및 캐싱
    ↓
지표 계산
    ↓
시각화 생성 (차트/테이블)
    ↓
사용자에게 결과 표시
```

## 2. 핵심 컴포넌트

### 2.1 CompanyFinancials 클래스

**파일**: `company_financials.py`

#### 주요 메서드

| 메서드 | 반환 타입 | 설명 |
|--------|-----------|------|
| `get_market_cap()` | `float` | 시가총액 (USD) |
| `get_revenue()` | `float` | 매출액 - 최근 연도 (USD) |
| `get_operating_income()` | `float` | 영업이익 - 최근 연도 (USD) |
| `get_operating_margin()` | `float` | 영업이익률 (%) |
| `get_price_to_sales()` | `float` | PSR (매출액 대비 시가총액) |
| `get_price_to_operating_income()` | `float` | 영업이익 대비 시가총액 |
| `get_all_metrics()` | `dict` | 모든 재무 지표 |

#### 정적 메서드

| 메서드 | 설명 |
|--------|------|
| `format_currency(value)` | 통화 포맷팅 ($1.23T, $45.6B 등) |
| `format_percentage(value)` | 퍼센트 포맷팅 |
| `format_ratio(value)` | 비율 포맷팅 |

### 2.2 Streamlit 웹 애플리케이션

**파일**: `app.py`

#### 주요 함수

| 함수 | 설명 |
|------|------|
| `load_company_data(ticker)` | 기업 데이터 로드 (캐싱) |
| `create_comparison_dataframe(data)` | 비교 데이터프레임 생성 |
| `create_bar_chart(df, column, title, y_label)` | 막대 그래프 생성 |
| `create_comparison_chart(df)` | 종합 비교 차트 생성 |
| `format_currency(value)` | 통화 포맷팅 |

#### 캐싱 전략

```python
@st.cache_data(ttl=3600)  # 1시간 TTL
def load_company_data(ticker: str):
    # 데이터 로드 및 반환
    # pickle 직렬화 가능한 데이터만 반환
```

## 3. 데이터 모델

### 3.1 기업 데이터 구조

```python
{
    'success': bool,              # 조회 성공 여부
    'ticker': str,                # 티커 심볼
    'name': str,                  # 기업명
    'market_cap': float,          # 시가총액 (USD)
    'revenue': float,             # 매출액 (USD)
    'operating_income': float,    # 영업이익 (USD)
    'operating_margin': float,    # 영업이익률 (%)
    'psr': float,                 # PSR
    'price_to_oi': float         # 영업이익 대비 시총
}
```

### 3.2 비교 데이터프레임 스키마

| 컬럼명 | 데이터 타입 | 설명 |
|--------|------------|------|
| 티커 | string | 티커 심볼 |
| 기업명 | string | 회사 이름 |
| 시가총액 | float | 시가총액 (USD) |
| 매출액 | float | 매출액 (USD) |
| 영업이익 | float | 영업이익 (USD) |
| 영업이익률 (%) | float | 영업이익률 |
| PSR | float | Price-to-Sales Ratio |
| 영업이익 대비 시총 | float | 시총/영업이익 |

## 4. API 명세

### 4.1 yfinance API 사용

```python
import yfinance as yf

# 티커 객체 생성
stock = yf.Ticker("TSLA")

# 기업 정보
info = stock.info

# 재무제표
financials = stock.financials
```

#### 사용하는 데이터 필드

- `info['marketCap']` - 시가총액
- `info['longName']` - 기업명
- `financials.loc['Total Revenue']` - 매출액
- `financials.loc['Operating Income']` - 영업이익

## 5. 시각화

### 5.1 차트 타입

| 차트 | 라이브러리 | 용도 |
|------|-----------|------|
| 막대 그래프 | Plotly | 시가총액, 매출액, 영업이익 비교 |
| 그룹 막대 그래프 | Plotly | 종합 지표 비교 |
| 수평선 포함 차트 | Plotly | 평균선 표시 (영업이익률, PSR) |

### 5.2 Plotly 차트 설정

```python
fig = px.bar(
    data,
    x='기업명',
    y='지표',
    color='기업명',
    title='제목',
    labels={'지표': 'Y축 라벨'}
)

fig.update_traces(
    texttemplate='%{text:.2f}',
    textposition='outside'
)

fig.update_layout(
    showlegend=False,
    height=500,
    title_x=0.5
)
```

## 6. 성능 최적화

### 6.1 캐싱

- **Streamlit 캐싱**: `@st.cache_data(ttl=3600)`
- **TTL**: 1시간
- **직렬화**: pickle 사용

### 6.2 데이터 로딩 최적화

- 병렬 처리 가능 (향후 개선)
- 프로그레스 바 표시
- 실패한 티커 건너뛰기

## 7. 오류 처리

### 7.1 예외 처리 전략

```python
try:
    company = CompanyFinancials(ticker)
    # 데이터 처리
except Exception as e:
    return {'success': False, 'error': str(e)}
```

### 7.2 사용자 피드백

- 오류 메시지 표시
- 일부 실패 시 성공한 데이터로 계속 진행
- 친절한 안내 메시지

## 8. 보안 고려사항

### 8.1 현재 구현

- API 키 불필요 (yfinance 공개 API 사용)
- 사용자 입력 검증 (티커 형식)
- SQL Injection 위험 없음 (DB 미사용)

### 8.2 향후 개선

- Rate limiting
- 입력 sanitization 강화
- HTTPS 강제 (배포 시)

## 9. 배포

### 9.1 로컬 실행

```bash
streamlit run app.py
```

### 9.2 향후 배포 옵션

- **Streamlit Cloud**: 무료 호스팅
- **Heroku**: 컨테이너 배포
- **AWS EC2**: 프로덕션 환경
- **Docker**: 컨테이너화

## 10. 테스트

### 10.1 현재 상태

- 수동 테스트만 수행

### 10.2 향후 계획

- Unit tests (pytest)
- Integration tests
- UI tests (Selenium)
- API 모킹 테스트

## 11. 의존성

### 11.1 핵심 패키지

```
yfinance>=0.2.40
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
streamlit>=1.28.0
plotly>=5.17.0
```

### 11.2 Python 버전

- **최소**: Python 3.8
- **권장**: Python 3.13+

## 12. 제한사항

### 12.1 현재 제한사항

- Yahoo Finance API 의존성
  - API 변경 시 영향 받음
  - Rate limiting 가능성
- 실시간 데이터 아님 (15-20분 지연)
- 한정된 재무 지표
- 과거 데이터 시계열 분석 미지원

### 12.2 데이터 정확성

- Yahoo Finance 데이터의 정확성에 의존
- 일부 시장/기업의 데이터 부재 가능
- 환율 변동 미고려 (모두 USD 기준)

## 13. 확장성

### 13.1 수평 확장

- Stateless 디자인
- 캐싱 레이어 분리 가능 (Redis)
- 로드 밸런서 적용 가능

### 13.2 수직 확장

- 더 많은 지표 추가 용이
- 새로운 시장 추가 간단
- 플러그인 아키텍처 가능

## 14. 버전 관리

- **버전 체계**: Semantic Versioning (MAJOR.MINOR.PATCH)
- **변경 이력**: CHANGELOG.md에 기록
- **Git 브랜치 전략**: (향후 정의)

---

**문서 버전**: 1.0.0
**최종 수정**: 2025-10-06
