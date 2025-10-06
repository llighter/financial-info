"""
여러 기업의 재무 정보를 비교하는 프로그램
"""

import pandas as pd
from company_financials import CompanyFinancials
from typing import List, Dict


class CompanyComparison:
    def __init__(self, tickers: List[str]):
        """
        Args:
            tickers: 비교할 기업들의 티커 리스트
        """
        self.tickers = tickers
        self.companies = {}
        self.load_data()

    def load_data(self):
        """모든 기업의 데이터 로드"""
        print("\n데이터를 가져오는 중...\n")
        for ticker in self.tickers:
            try:
                print(f"  - {ticker} 조회 중...")
                self.companies[ticker] = CompanyFinancials(ticker)
            except Exception as e:
                print(f"  ✗ {ticker} 오류: {e}")

    def create_comparison_table(self) -> pd.DataFrame:
        """비교 테이블 생성"""
        data = []

        for ticker, company in self.companies.items():
            row = {
                '티커': ticker,
                '기업명': company.info.get('longName', 'N/A'),
                '시가총액 (USD)': company.get_market_cap(),
                '매출액 (USD)': company.get_revenue(),
                '영업이익 (USD)': company.get_operating_income(),
                '영업이익률 (%)': company.get_operating_margin(),
                'PSR (매출액대비)': company.get_price_to_sales(),
                '영업이익 대비 시총': company.get_price_to_operating_income()
            }
            data.append(row)

        df = pd.DataFrame(data)
        return df

    def format_for_display(self, df: pd.DataFrame) -> pd.DataFrame:
        """표시용 포맷팅"""
        display_df = df.copy()

        # 통화 포맷팅
        for col in ['시가총액 (USD)', '매출액 (USD)', '영업이익 (USD)']:
            display_df[col] = display_df[col].apply(
                lambda x: CompanyFinancials.format_currency(x) if pd.notna(x) else 'N/A'
            )

        # 퍼센트 포맷팅
        display_df['영업이익률 (%)'] = display_df['영업이익률 (%)'].apply(
            lambda x: CompanyFinancials.format_percentage(x) if pd.notna(x) else 'N/A'
        )

        # 비율 포맷팅
        for col in ['PSR (매출액대비)', '영업이익 대비 시총']:
            display_df[col] = display_df[col].apply(
                lambda x: CompanyFinancials.format_ratio(x) if pd.notna(x) else 'N/A'
            )

        return display_df

    def print_comparison(self):
        """비교 결과 출력"""
        df = self.create_comparison_table()
        display_df = self.format_for_display(df)

        print("\n" + "=" * 120)
        print("기업 재무 정보 비교")
        print("=" * 120)

        # pandas 출력 옵션 설정
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', None)

        print(display_df.to_string(index=False))
        print("=" * 120 + "\n")

        # 간단한 분석
        self.print_analysis(df)

    def print_analysis(self, df: pd.DataFrame):
        """간단한 비교 분석"""
        print("📊 주요 지표 비교\n")

        # 시가총액 최대
        max_cap_idx = df['시가총액 (USD)'].idxmax()
        if pd.notna(max_cap_idx):
            print(f"  • 최대 시가총액: {df.loc[max_cap_idx, '기업명']} "
                  f"({CompanyFinancials.format_currency(df.loc[max_cap_idx, '시가총액 (USD)'])})")

        # 매출액 최대
        max_revenue_idx = df['매출액 (USD)'].idxmax()
        if pd.notna(max_revenue_idx):
            print(f"  • 최대 매출액: {df.loc[max_revenue_idx, '기업명']} "
                  f"({CompanyFinancials.format_currency(df.loc[max_revenue_idx, '매출액 (USD)'])})")

        # 영업이익률 최대
        max_margin_idx = df['영업이익률 (%)'].idxmax()
        if pd.notna(max_margin_idx):
            print(f"  • 최고 영업이익률: {df.loc[max_margin_idx, '기업명']} "
                  f"({CompanyFinancials.format_percentage(df.loc[max_margin_idx, '영업이익률 (%)'])})")

        # PSR 최저 (저평가)
        min_psr_idx = df['PSR (매출액대비)'].idxmin()
        if pd.notna(min_psr_idx):
            print(f"  • 최저 PSR (저평가 가능성): {df.loc[min_psr_idx, '기업명']} "
                  f"({CompanyFinancials.format_ratio(df.loc[min_psr_idx, 'PSR (매출액대비)'])})")

        print()

    def export_to_csv(self, filename: str = 'company_comparison.csv'):
        """CSV 파일로 내보내기"""
        df = self.create_comparison_table()
        display_df = self.format_for_display(df)
        display_df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"✓ 비교 결과를 '{filename}' 파일로 저장했습니다.\n")


def main():
    """메인 함수"""
    print("=" * 120)
    print("기업 재무 정보 비교 프로그램")
    print("=" * 120)
    print("\n티커 예시:")
    print("  - 미국: TSLA (Tesla), AAPL (Apple), MSFT (Microsoft)")
    print("  - 한국: 005380.KS (현대차), 005930.KS (삼성전자), 000660.KS (SK하이닉스)")
    print("  - 일본: TM (Toyota), 7203.T (Toyota-도쿄), SONY (Sony)")
    print("  - 독일: VOW3.DE (Volkswagen)")
    print("\n※ 여러 티커를 쉼표(,)로 구분하여 입력하세요.")
    print("=" * 120)

    while True:
        ticker_input = input("\n비교할 기업들의 티커를 입력하세요 (종료: q): ").strip()

        if ticker_input.upper() == 'Q':
            print("프로그램을 종료합니다.")
            break

        if not ticker_input:
            print("티커를 입력해주세요.")
            continue

        # 쉼표로 구분된 티커들을 리스트로 변환
        tickers = [t.strip().upper() for t in ticker_input.split(',')]

        if len(tickers) < 2:
            print("비교를 위해 최소 2개 이상의 티커를 입력해주세요.")
            continue

        try:
            comparison = CompanyComparison(tickers)
            comparison.print_comparison()

            # CSV 저장 여부 확인
            save = input("결과를 CSV 파일로 저장하시겠습니까? (y/n): ").strip().lower()
            if save == 'y':
                comparison.export_to_csv()

        except Exception as e:
            print(f"오류 발생: {e}")


if __name__ == "__main__":
    main()
