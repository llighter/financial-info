# 📊 기업 재무 비교 분석 시스템

다국적 기업의 재무 정보를 실시간으로 수집하고 비교 분석할 수 있는 웹 애플리케이션입니다.

## 📸 스크린샷

### 메인 대시보드
![메인 대시보드](screenshot/CleanShot%202025-10-06%20at%2019.22.59@2x.png)

### 종합 비교 차트
![종합 비교 차트](screenshot/CleanShot%202025-10-06%20at%2019.23.51@2x.png)

## ✨ 주요 기능

### 📈 재무 지표 분석
- **시가총액** - 기업의 시장 가치
- **매출액** - 총 수익
- **영업이익** - 영업 활동으로 얻은 이익
- **영업이익률** - 수익성 지표 (%)
- **PSR (Price-to-Sales Ratio)** - 매출액 대비 시가총액 (저평가 지표)
- **영업이익 대비 시가총액** - 수익성 대비 밸류에이션

### 🌍 다국적 시장 지원
- 🇺🇸 **미국** - NASDAQ, NYSE (예: TSLA, AAPL, MSFT)
- 🇰🇷 **한국** - KOSPI, KOSDAQ (예: 005380.KS, 005930.KS)
- 🇯🇵 **일본** - TSE (예: TM, SONY)
- 🇩🇪 **독일** - DAX (예: VOW3.DE)
- 기타 Yahoo Finance가 지원하는 모든 시장

### 📊 시각화
- **인터랙티브 차트** - Plotly 기반 동적 그래프
- **비교 분석** - 여러 기업의 지표를 한눈에 비교
- **정규화 비교** - 서로 다른 스케일의 지표를 통합 비교
- **평균선 표시** - 업계 평균 대비 위치 파악

### 🎯 웹 인터페이스 (Streamlit)
- 사용자 친화적인 UI/UX
- 실시간 데이터 로딩
- 데이터 캐싱으로 빠른 응답
- CSV 내보내기 기능
- 반응형 레이아웃

## 🚀 시작하기

### 1. 환경 설정

```bash
# 저장소 클론
git clone <repository-url>
cd finance-info

# 가상환경 생성 및 활성화
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

### 2. 프로그램 실행

#### 웹 애플리케이션 (Streamlit) - 추천
```bash
streamlit run app.py
```
브라우저에서 http://localhost:8501 접속

#### CLI 버전 - 단일 기업 조회
```bash
python company_financials.py
```

#### CLI 버전 - 여러 기업 비교
```bash
python compare_companies.py
```

#### HTML 리포트 생성
```bash
python generate_report.py
```

## 📖 사용 방법

### 웹 애플리케이션 사용법

1. **Streamlit 앱 실행**
   ```bash
   streamlit run app.py
   ```

2. **사이드바에서 티커 입력**
   - 쉼표(,)로 구분하여 여러 기업 입력
   - 예: `TSLA, AAPL, MSFT` 또는 `005380.KS, TSLA, TM`

3. **분석 시작 버튼 클릭**
   - 데이터가 자동으로 로드됩니다
   - 프로그레스 바로 진행 상황 확인

4. **결과 확인**
   - 탭을 통해 다양한 차트 확인
   - 데이터 테이블에서 상세 정보 조회
   - CSV 다운로드 가능

### 주요 티커 예시

#### 🇺🇸 미국
- **Tesla**: TSLA
- **Apple**: AAPL
- **Microsoft**: MSFT
- **NVIDIA**: NVDA
- **Google**: GOOGL
- **Amazon**: AMZN

#### 🇰🇷 한국
- **삼성전자**: 005930.KS
- **현대차**: 005380.KS
- **SK하이닉스**: 000660.KS
- **NAVER**: 035420.KS
- **카카오**: 035720.KS
- **기아**: 000270.KS

#### 🇯🇵 일본
- **Toyota (ADR)**: TM
- **Toyota (도쿄)**: 7203.T
- **Sony**: SONY

## 🏗️ 프로젝트 구조

```
finance-info/
├── app.py                      # Streamlit 웹 애플리케이션
├── company_financials.py       # 기업 재무 데이터 클래스
├── compare_companies.py        # CLI 비교 프로그램
├── generate_report.py          # HTML 리포트 생성
├── requirements.txt            # 패키지 의존성
├── README.md                   # 프로젝트 문서
├── CHANGELOG.md                # 변경 이력
├── docs/                       # 문서 폴더
│   ├── TECH_SPEC.md           # 기술 명세서
│   └── FUTURE_FEATURES.md     # 추가 예정 기능
├── reports/                    # 생성된 리포트 저장
└── venv/                       # 가상환경 (gitignore)
```

## 🛠️ 기술 스택

- **Python 3.13+**
- **yfinance** - Yahoo Finance API 클라이언트
- **pandas** - 데이터 처리 및 분석
- **matplotlib** - 정적 차트 생성
- **seaborn** - 고급 시각화
- **plotly** - 인터랙티브 차트
- **streamlit** - 웹 애플리케이션 프레임워크

## 📊 제공 분석

### 1. 주요 지표 요약
- 최대 시가총액 기업
- 최대 매출액 기업
- 최고 영업이익률 기업
- 최저 PSR (저평가 가능성) 기업

### 2. 비교 차트
- **시가총액 비교** - 기업 규모 비교
- **매출액 비교** - 수익 규모 비교
- **영업이익 비교** - 수익성 비교
- **영업이익률 비교** - 효율성 비교 (평균선 포함)
- **PSR 비교** - 밸류에이션 비교
- **종합 비교** - 모든 지표 정규화 비교

### 3. 데이터 내보내기
- CSV 포맷으로 다운로드
- HTML 리포트 생성

## 🔧 고급 기능

### 데이터 캐싱
- 1시간 TTL 캐싱으로 API 호출 최소화
- 동일한 티커 재조회 시 즉시 응답

### 오류 처리
- 잘못된 티커 입력 시 친절한 오류 메시지
- 일부 기업 조회 실패 시에도 나머지 기업 분석 계속 진행

### 반응형 디자인
- 모바일, 태블릿, 데스크톱 모두 지원
- 다크 모드 호환

## 🤝 기여하기

버그 리포트나 기능 제안은 이슈로 등록해주세요.

## 📝 라이선스

MIT License

## ⚠️ 면책 조항

이 프로그램은 교육 및 정보 제공 목적으로만 사용되어야 합니다.
투자 결정 시 참고 자료로만 활용하시고, 모든 투자 결정은 본인의 책임 하에 이루어져야 합니다.

데이터는 Yahoo Finance API를 통해 제공되며, 정확성을 보장하지 않습니다.

## 📞 문의

문제가 발생하거나 질문이 있으시면 이슈를 등록해주세요.

---

Made with ❤️ using Python and Streamlit
