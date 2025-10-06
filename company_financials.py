"""
기업 재무 정보 조회 프로그램
- 시가총액
- 매출액 (Revenue)
- 영업이익 (Operating Income)
- 영업이익률
- 매출액 대비 시가총액 (PSR - Price to Sales Ratio)
- 영업이익 대비 시가총액
"""

import yfinance as yf
from typing import Optional, Dict


class CompanyFinancials:
    def __init__(self, ticker: str):
        """
        Args:
            ticker: 기업 티커 심볼 (예: TSLA, AAPL, 005930.KS)
        """
        self.ticker = ticker
        self.stock = yf.Ticker(ticker)
        self.info = self.stock.info
        self.financials = self.stock.financials

    def get_market_cap(self) -> Optional[float]:
        """시가총액 (USD)"""
        return self.info.get('marketCap')

    def get_revenue(self) -> Optional[float]:
        """매출액 - 가장 최근 연도 (USD)"""
        if self.financials is not None and not self.financials.empty:
            if 'Total Revenue' in self.financials.index:
                return self.financials.loc['Total Revenue'].iloc[0]
        return None

    def get_operating_income(self) -> Optional[float]:
        """영업이익 - 가장 최근 연도 (USD)"""
        if self.financials is not None and not self.financials.empty:
            if 'Operating Income' in self.financials.index:
                return self.financials.loc['Operating Income'].iloc[0]
        return None

    def get_operating_margin(self) -> Optional[float]:
        """영업이익률 (%)"""
        revenue = self.get_revenue()
        operating_income = self.get_operating_income()

        if revenue and operating_income and revenue != 0:
            return (operating_income / revenue) * 100
        return None

    def get_price_to_sales(self) -> Optional[float]:
        """매출액 대비 시가총액 (PSR)"""
        market_cap = self.get_market_cap()
        revenue = self.get_revenue()

        if market_cap and revenue and revenue != 0:
            return market_cap / revenue
        return None

    def get_price_to_operating_income(self) -> Optional[float]:
        """영업이익 대비 시가총액"""
        market_cap = self.get_market_cap()
        operating_income = self.get_operating_income()

        if market_cap and operating_income and operating_income != 0:
            return market_cap / operating_income
        return None

    def get_all_metrics(self) -> Dict[str, any]:
        """모든 재무 지표 반환"""
        return {
            '기업명': self.info.get('longName', 'N/A'),
            '티커': self.ticker,
            '시가총액 (USD)': self.format_currency(self.get_market_cap()),
            '매출액 (USD)': self.format_currency(self.get_revenue()),
            '영업이익 (USD)': self.format_currency(self.get_operating_income()),
            '영업이익률 (%)': self.format_percentage(self.get_operating_margin()),
            '매출액 대비 시가총액 (PSR)': self.format_ratio(self.get_price_to_sales()),
            '영업이익 대비 시가총액': self.format_ratio(self.get_price_to_operating_income())
        }

    @staticmethod
    def format_currency(value: Optional[float]) -> str:
        """통화 포맷팅"""
        if value is None:
            return 'N/A'

        if abs(value) >= 1_000_000_000_000:  # 조 단위
            return f'${value / 1_000_000_000_000:.2f}T'
        elif abs(value) >= 1_000_000_000:  # 십억 단위
            return f'${value / 1_000_000_000:.2f}B'
        elif abs(value) >= 1_000_000:  # 백만 단위
            return f'${value / 1_000_000:.2f}M'
        else:
            return f'${value:,.2f}'

    @staticmethod
    def format_percentage(value: Optional[float]) -> str:
        """퍼센트 포맷팅"""
        if value is None:
            return 'N/A'
        return f'{value:.2f}%'

    @staticmethod
    def format_ratio(value: Optional[float]) -> str:
        """비율 포맷팅"""
        if value is None:
            return 'N/A'
        return f'{value:.2f}x'

    def print_metrics(self):
        """재무 지표 출력"""
        metrics = self.get_all_metrics()
        print(f"\n{'='*60}")
        for key, value in metrics.items():
            print(f"{key:30s}: {value}")
        print(f"{'='*60}\n")


def main():
    """메인 함수"""
    print("기업 재무 정보 조회 프로그램")
    print("=" * 60)
    print("티커 예시:")
    print("  - 미국 주식: TSLA (Tesla), AAPL (Apple), MSFT (Microsoft)")
    print("  - 한국 주식: 005930.KS (삼성전자), 000660.KS (SK하이닉스)")
    print("=" * 60)

    while True:
        ticker = input("\n조회할 기업의 티커를 입력하세요 (종료: q): ").strip().upper()

        if ticker == 'Q':
            print("프로그램을 종료합니다.")
            break

        if not ticker:
            print("티커를 입력해주세요.")
            continue

        try:
            company = CompanyFinancials(ticker)
            company.print_metrics()
        except Exception as e:
            print(f"오류 발생: {e}")
            print("티커를 확인하고 다시 시도해주세요.")


if __name__ == "__main__":
    main()
