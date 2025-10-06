"""
여러 기업의 재무 정보를 그래프로 비교하고 HTML 리포트를 생성하는 프로그램
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
from datetime import datetime
from pathlib import Path
from company_financials import CompanyFinancials
from typing import List
import base64
from io import BytesIO

# 한글 폰트 설정
matplotlib.rcParams['font.family'] = 'AppleGothic'  # macOS
matplotlib.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지

# 스타일 설정
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class CompanyReportGenerator:
    def __init__(self, tickers: List[str]):
        """
        Args:
            tickers: 비교할 기업들의 티커 리스트
        """
        self.tickers = tickers
        self.companies = {}
        self.df = None
        self.report_dir = Path('reports')
        self.report_dir.mkdir(exist_ok=True)

    def load_data(self):
        """모든 기업의 데이터 로드"""
        print("\n데이터를 가져오는 중...\n")
        for ticker in self.tickers:
            try:
                print(f"  - {ticker} 조회 중...")
                self.companies[ticker] = CompanyFinancials(ticker)
            except Exception as e:
                print(f"  ✗ {ticker} 오류: {e}")

        self._create_dataframe()

    def _create_dataframe(self):
        """데이터프레임 생성"""
        data = []
        for ticker, company in self.companies.items():
            row = {
                '티커': ticker,
                '기업명': company.info.get('longName', 'N/A'),
                '시가총액': company.get_market_cap(),
                '매출액': company.get_revenue(),
                '영업이익': company.get_operating_income(),
                '영업이익률': company.get_operating_margin(),
                'PSR': company.get_price_to_sales(),
                '영업이익_대비_시총': company.get_price_to_operating_income()
            }
            data.append(row)

        self.df = pd.DataFrame(data)
        # N/A 값을 가진 행 제거
        self.df = self.df[self.df['기업명'] != 'N/A']

    def create_market_cap_chart(self) -> str:
        """시가총액 비교 막대 그래프"""
        fig, ax = plt.subplots(figsize=(10, 6))

        data = self.df.dropna(subset=['시가총액']).copy()
        data['시가총액_B'] = data['시가총액'] / 1e9  # 십억 단위로 변환

        colors = sns.color_palette("husl", len(data))
        bars = ax.bar(data['기업명'], data['시가총액_B'], color=colors)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('시가총액 (Billion USD)', fontsize=12, fontweight='bold')
        ax.set_title('기업별 시가총액 비교', fontsize=14, fontweight='bold', pad=20)

        # 값 표시
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.1f}B',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return self._fig_to_base64(fig)

    def create_revenue_chart(self) -> str:
        """매출액 비교 막대 그래프"""
        fig, ax = plt.subplots(figsize=(10, 6))

        data = self.df.dropna(subset=['매출액']).copy()
        data['매출액_B'] = data['매출액'] / 1e9

        colors = sns.color_palette("coolwarm", len(data))
        bars = ax.bar(data['기업명'], data['매출액_B'], color=colors)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('매출액 (Billion USD)', fontsize=12, fontweight='bold')
        ax.set_title('기업별 매출액 비교', fontsize=14, fontweight='bold', pad=20)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.1f}B',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return self._fig_to_base64(fig)

    def create_operating_income_chart(self) -> str:
        """영업이익 비교 막대 그래프"""
        fig, ax = plt.subplots(figsize=(10, 6))

        data = self.df.dropna(subset=['영업이익']).copy()
        data['영업이익_B'] = data['영업이익'] / 1e9

        colors = sns.color_palette("viridis", len(data))
        bars = ax.bar(data['기업명'], data['영업이익_B'], color=colors)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('영업이익 (Billion USD)', fontsize=12, fontweight='bold')
        ax.set_title('기업별 영업이익 비교', fontsize=14, fontweight='bold', pad=20)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.1f}B',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return self._fig_to_base64(fig)

    def create_operating_margin_chart(self) -> str:
        """영업이익률 비교 막대 그래프"""
        fig, ax = plt.subplots(figsize=(10, 6))

        data = self.df.dropna(subset=['영업이익률']).copy()

        colors = sns.color_palette("RdYlGn", len(data))
        bars = ax.bar(data['기업명'], data['영업이익률'], color=colors)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('영업이익률 (%)', fontsize=12, fontweight='bold')
        ax.set_title('기업별 영업이익률 비교', fontsize=14, fontweight='bold', pad=20)
        ax.axhline(y=data['영업이익률'].mean(), color='r', linestyle='--',
                   label=f'평균: {data["영업이익률"].mean():.2f}%', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}%',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax.legend()
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return self._fig_to_base64(fig)

    def create_psr_chart(self) -> str:
        """PSR (매출액 대비 시가총액) 비교 그래프"""
        fig, ax = plt.subplots(figsize=(10, 6))

        data = self.df.dropna(subset=['PSR']).copy()

        colors = sns.color_palette("muted", len(data))
        bars = ax.bar(data['기업명'], data['PSR'], color=colors)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('PSR (배)', fontsize=12, fontweight='bold')
        ax.set_title('매출액 대비 시가총액 비교 (PSR)', fontsize=14, fontweight='bold', pad=20)
        ax.axhline(y=data['PSR'].mean(), color='r', linestyle='--',
                   label=f'평균: {data["PSR"].mean():.2f}x', linewidth=2)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}x',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax.legend()
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        return self._fig_to_base64(fig)

    def create_comprehensive_comparison(self) -> str:
        """종합 비교 차트 (정규화된 값)"""
        fig, ax = plt.subplots(figsize=(12, 8))

        # 비교할 지표들
        metrics = ['시가총액', '매출액', '영업이익', '영업이익률']
        data = self.df.dropna(subset=metrics).copy()

        # 정규화 (0-100 스케일)
        normalized_data = data.copy()
        for metric in metrics:
            if metric != '영업이익률':  # 영업이익률은 이미 퍼센트
                max_val = data[metric].max()
                if max_val > 0:
                    normalized_data[metric] = (data[metric] / max_val) * 100

        # 그래프 그리기
        x = range(len(data))
        width = 0.2

        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']

        for i, metric in enumerate(metrics):
            offset = width * (i - len(metrics)/2 + 0.5)
            ax.bar([xi + offset for xi in x], normalized_data[metric],
                   width, label=metric, color=colors[i], alpha=0.8)

        ax.set_xlabel('기업명', fontsize=12, fontweight='bold')
        ax.set_ylabel('정규화된 값 (0-100)', fontsize=12, fontweight='bold')
        ax.set_title('기업별 종합 재무 지표 비교 (정규화)', fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(data['기업명'], rotation=45, ha='right')
        ax.legend(loc='upper left')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        return self._fig_to_base64(fig)

    def _fig_to_base64(self, fig) -> str:
        """matplotlib figure를 base64 문자열로 변환"""
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode()
        plt.close(fig)
        return image_base64

    def _create_html_table(self) -> str:
        """데이터 테이블 HTML 생성"""
        display_df = self.df.copy()

        # 포맷팅
        display_df['시가총액'] = display_df['시가총액'].apply(
            lambda x: CompanyFinancials.format_currency(x) if pd.notna(x) else 'N/A'
        )
        display_df['매출액'] = display_df['매출액'].apply(
            lambda x: CompanyFinancials.format_currency(x) if pd.notna(x) else 'N/A'
        )
        display_df['영업이익'] = display_df['영업이익'].apply(
            lambda x: CompanyFinancials.format_currency(x) if pd.notna(x) else 'N/A'
        )
        display_df['영업이익률'] = display_df['영업이익률'].apply(
            lambda x: f'{x:.2f}%' if pd.notna(x) else 'N/A'
        )
        display_df['PSR'] = display_df['PSR'].apply(
            lambda x: f'{x:.2f}x' if pd.notna(x) else 'N/A'
        )
        display_df['영업이익_대비_시총'] = display_df['영업이익_대비_시총'].apply(
            lambda x: f'{x:.2f}x' if pd.notna(x) else 'N/A'
        )

        # 컬럼명 변경
        display_df = display_df.rename(columns={
            '영업이익_대비_시총': '영업이익 대비 시총'
        })

        return display_df.to_html(index=False, classes='table table-striped table-hover',
                                   border=0, escape=False)

    def generate_html_report(self) -> str:
        """HTML 리포트 생성"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>기업 재무 비교 리포트</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica', 'Arial', sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }}

        header {{
            text-align: center;
            margin-bottom: 40px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }}

        h1 {{
            color: #667eea;
            font-size: 2.5em;
            margin-bottom: 10px;
        }}

        .subtitle {{
            color: #666;
            font-size: 1.1em;
        }}

        .timestamp {{
            color: #999;
            font-size: 0.9em;
            margin-top: 10px;
        }}

        .section {{
            margin: 40px 0;
            padding: 30px;
            background: #f8f9fa;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }}

        h2 {{
            color: #667eea;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e0e0e0;
        }}

        .chart {{
            text-align: center;
            margin: 20px 0;
            padding: 20px;
            background: white;
            border-radius: 8px;
        }}

        .chart img {{
            max-width: 100%;
            height: auto;
            border-radius: 5px;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }}

        th {{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}

        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }}

        tr:hover {{
            background: #f5f5f5;
        }}

        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #999;
            font-size: 0.9em;
        }}

        .highlight {{
            background: #fff3cd;
            padding: 15px;
            border-left: 4px solid #ffc107;
            margin: 20px 0;
            border-radius: 5px;
        }}

        @media print {{
            body {{
                background: white;
                padding: 0;
            }}

            .container {{
                box-shadow: none;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 기업 재무 비교 리포트</h1>
            <div class="subtitle">다국적 기업 재무제표 분석</div>
            <div class="timestamp">생성 시간: {timestamp}</div>
        </header>

        <div class="section">
            <h2>📋 재무 데이터 요약</h2>
            {self._create_html_table()}
        </div>

        <div class="section">
            <h2>💰 시가총액 비교</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_market_cap_chart()}" alt="시가총액 비교">
            </div>
        </div>

        <div class="section">
            <h2>💵 매출액 비교</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_revenue_chart()}" alt="매출액 비교">
            </div>
        </div>

        <div class="section">
            <h2>📈 영업이익 비교</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_operating_income_chart()}" alt="영업이익 비교">
            </div>
        </div>

        <div class="section">
            <h2>📊 영업이익률 비교</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_operating_margin_chart()}" alt="영업이익률 비교">
            </div>
        </div>

        <div class="section">
            <h2>🏷️ PSR (매출액 대비 시가총액) 비교</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_psr_chart()}" alt="PSR 비교">
            </div>
            <div class="highlight">
                <strong>💡 PSR이란?</strong> Price-to-Sales Ratio는 주가가 매출 대비 몇 배로 거래되는지를 나타냅니다.
                낮을수록 저평가되어 있을 가능성이 높습니다.
            </div>
        </div>

        <div class="section">
            <h2>🎯 종합 비교 (정규화)</h2>
            <div class="chart">
                <img src="data:image/png;base64,{self.create_comprehensive_comparison()}" alt="종합 비교">
            </div>
            <div class="highlight">
                <strong>💡 참고:</strong> 모든 지표를 0-100 스케일로 정규화하여 한눈에 비교할 수 있도록 표현했습니다.
            </div>
        </div>

        <div class="footer">
            <p>이 리포트는 yfinance API를 통해 수집된 데이터를 기반으로 자동 생성되었습니다.</p>
            <p>투자 결정 시 참고 자료로만 활용하시기 바랍니다.</p>
        </div>
    </div>
</body>
</html>
"""
        return html_content

    def save_report(self, filename: str = None):
        """리포트를 HTML 파일로 저장"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'company_comparison_report_{timestamp}.html'

        filepath = self.report_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.generate_html_report())

        return filepath


def main():
    """메인 함수"""
    print("=" * 120)
    print("기업 재무 비교 리포트 생성 프로그램")
    print("=" * 120)
    print("\n티커 예시:")
    print("  - 미국: TSLA (Tesla), AAPL (Apple), MSFT (Microsoft)")
    print("  - 한국: 005380.KS (현대차), 005930.KS (삼성전자), 000660.KS (SK하이닉스)")
    print("  - 일본: TM (Toyota), SONY (Sony)")
    print("\n※ 여러 티커를 쉼표(,)로 구분하여 입력하세요.")
    print("=" * 120)

    ticker_input = input("\n비교할 기업들의 티커를 입력하세요: ").strip()

    if not ticker_input:
        print("티커를 입력해주세요.")
        return

    tickers = [t.strip().upper() for t in ticker_input.split(',')]

    if len(tickers) < 2:
        print("비교를 위해 최소 2개 이상의 티커를 입력해주세요.")
        return

    try:
        print(f"\n분석 대상: {', '.join(tickers)}")

        generator = CompanyReportGenerator(tickers)
        generator.load_data()

        print("\n리포트를 생성하는 중...")
        filepath = generator.save_report()

        print(f"\n✅ 리포트가 생성되었습니다!")
        print(f"📁 파일 위치: {filepath.absolute()}")
        print(f"\n브라우저에서 열려면: open {filepath}")

    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
