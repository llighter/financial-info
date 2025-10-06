# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-06

### Added
- 🎉 초기 릴리스
- 기업 재무 정보 조회 기능 (`company_financials.py`)
  - 시가총액 조회
  - 매출액 조회
  - 영업이익 조회
  - 영업이익률 계산
  - PSR (Price-to-Sales Ratio) 계산
  - 영업이익 대비 시가총액 계산
- CLI 기반 단일 기업 조회 프로그램
- CLI 기반 여러 기업 비교 프로그램 (`compare_companies.py`)
- HTML 리포트 생성 기능 (`generate_report.py`)
  - 시가총액 비교 차트
  - 매출액 비교 차트
  - 영업이익 비교 차트
  - 영업이익률 비교 차트
  - PSR 비교 차트
  - 종합 비교 차트 (정규화)
  - 스타일링된 HTML 리포트
- Streamlit 웹 애플리케이션 (`app.py`)
  - 반응형 웹 인터페이스
  - 실시간 데이터 로딩
  - 인터랙티브 Plotly 차트
  - 데이터 캐싱 (1시간 TTL)
  - CSV 내보내기 기능
  - 탭 기반 UI
  - 주요 지표 요약 카드
- 다국적 시장 지원
  - 미국 (NASDAQ, NYSE)
  - 한국 (KOSPI, KOSDAQ)
  - 일본 (TSE)
  - 독일 (DAX)
  - Yahoo Finance 지원 모든 시장

### Technical
- Python 3.13+ 지원
- yfinance API 통합
- pandas 데이터 처리
- matplotlib/seaborn 정적 시각화
- plotly 인터랙티브 시각화
- streamlit 웹 프레임워크
- 한글 폰트 지원 (AppleGothic)

### Documentation
- README.md 작성
- CHANGELOG.md 작성
- 기술 명세서 작성 예정
- 추가 기능 로드맵 작성 예정

## [Unreleased]

### Planned Features
- 시계열 데이터 분석
- 업종별 비교 분석
- 알림 기능
- 포트폴리오 관리
- 더 많은 재무 지표
- 데이터베이스 연동
- 사용자 인증
- 다국어 지원

---

## Version History

### Legend
- `Added` - 새로운 기능
- `Changed` - 기존 기능 변경
- `Deprecated` - 곧 제거될 기능
- `Removed` - 제거된 기능
- `Fixed` - 버그 수정
- `Security` - 보안 관련 변경

---

Last updated: 2025-10-06
