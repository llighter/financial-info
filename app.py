"""
기업 재무 정보 비교 웹 애플리케이션 (Streamlit)
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from company_financials import CompanyFinancials
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="기업 재무 비교 분석",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_company_data(ticker: str):
    """기업 데이터 로드 (캐싱)"""
    try:
        company = CompanyFinancials(ticker)
        # 직렬화 가능한 데이터만 반환
        return {
            'success': True,
            'ticker': ticker,
            'name': company.info.get('longName', 'N/A'),
            'market_cap': company.get_market_cap(),
            'revenue': company.get_revenue(),
            'operating_income': company.get_operating_income(),
            'operating_margin': company.get_operating_margin(),
            'psr': company.get_price_to_sales(),
            'price_to_oi': company.get_price_to_operating_income()
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def format_currency(value):
    """통화 포맷팅"""
    if value is None:
        return 'N/A'
    if abs(value) >= 1_000_000_000_000:
        return f'${value / 1_000_000_000_000:.2f}T'
    elif abs(value) >= 1_000_000_000:
        return f'${value / 1_000_000_000:.2f}B'
    elif abs(value) >= 1_000_000:
        return f'${value / 1_000_000:.2f}M'
    else:
        return f'${value:,.2f}'


def create_comparison_dataframe(companies_data):
    """비교 데이터프레임 생성"""
    data = []
    for company_data in companies_data:
        if company_data['success']:
            data.append({
                '티커': company_data['ticker'],
                '기업명': company_data['name'],
                '시가총액': company_data['market_cap'],
                '매출액': company_data['revenue'],
                '영업이익': company_data['operating_income'],
                '영업이익률 (%)': company_data['operating_margin'],
                'PSR': company_data['psr'],
                '영업이익 대비 시총': company_data['price_to_oi']
            })
    return pd.DataFrame(data)


def create_bar_chart(df, column, title, y_label):
    """막대 그래프 생성"""
    data = df.dropna(subset=[column]).copy()

    if column in ['시가총액', '매출액', '영업이익']:
        data[f'{column}_B'] = data[column] / 1e9
        y_col = f'{column}_B'
    else:
        y_col = column

    fig = px.bar(
        data,
        x='기업명',
        y=y_col,
        color='기업명',
        title=title,
        labels={y_col: y_label},
        text=y_col
    )

    fig.update_traces(
        texttemplate='%{text:.2f}',
        textposition='outside'
    )

    fig.update_layout(
        showlegend=False,
        height=500,
        title_font_size=20,
        title_x=0.5,
        xaxis_title="",
        yaxis_title=y_label
    )

    return fig


def create_comparison_chart(df):
    """종합 비교 차트"""
    metrics = ['시가총액', '매출액', '영업이익', '영업이익률 (%)']
    data = df.dropna(subset=metrics).copy()

    # 정규화
    normalized_data = data.copy()
    for metric in metrics:
        if metric != '영업이익률 (%)':
            max_val = data[metric].max()
            if max_val > 0:
                normalized_data[metric] = (data[metric] / max_val) * 100
        else:
            normalized_data[metric] = data[metric]

    fig = go.Figure()

    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']

    for i, metric in enumerate(metrics):
        fig.add_trace(go.Bar(
            name=metric,
            x=data['기업명'],
            y=normalized_data[metric],
            marker_color=colors[i],
            text=normalized_data[metric].round(2),
            textposition='outside'
        ))

    fig.update_layout(
        title='기업별 종합 재무 지표 비교 (정규화)',
        title_font_size=20,
        title_x=0.5,
        barmode='group',
        height=600,
        xaxis_title="기업명",
        yaxis_title="정규화된 값 (0-100)",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def main():
    """메인 애플리케이션"""

    # 헤더
    st.markdown('<h1 class="main-header">📊 기업 재무 비교 분석</h1>', unsafe_allow_html=True)
    st.markdown("---")

    # 사이드바
    with st.sidebar:
        st.header("🔍 기업 검색")
        st.markdown("### 티커 입력")

        st.markdown("""
        **티커 예시:**
        - 🇺🇸 미국: TSLA, AAPL, MSFT, NVDA
        - 🇰🇷 한국: 005380.KS (현대차), 005930.KS (삼성전자)
        - 🇯🇵 일본: TM (도요타), SONY (소니)
        """)

        # 티커 입력
        ticker_input = st.text_area(
            "티커 입력 (쉼표로 구분)",
            value="TSLA, AAPL, MSFT",
            height=100,
            help="여러 기업을 비교하려면 쉼표(,)로 구분하여 입력하세요"
        )

        analyze_button = st.button("🚀 분석 시작", use_container_width=True)

        st.markdown("---")
        st.markdown(f"**생성 시간:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 분석 시작
    if analyze_button and ticker_input:
        tickers = [t.strip().upper() for t in ticker_input.split(',')]

        if len(tickers) < 1:
            st.error("최소 1개 이상의 티커를 입력해주세요.")
            return

        # 데이터 로드
        with st.spinner('📥 데이터를 가져오는 중...'):
            companies_data = []
            progress_bar = st.progress(0)

            for i, ticker in enumerate(tickers):
                data = load_company_data(ticker)
                companies_data.append(data)
                progress_bar.progress((i + 1) / len(tickers))

            progress_bar.empty()

        # 오류 체크
        failed = [d for d in companies_data if not d['success']]
        if failed:
            st.warning(f"⚠️ {len(failed)}개 기업의 데이터를 가져오지 못했습니다.")
            for f in failed:
                st.error(f"오류: {f.get('error', 'Unknown error')}")

        successful = [d for d in companies_data if d['success']]

        if not successful:
            st.error("조회 가능한 기업이 없습니다. 티커를 확인해주세요.")
            return

        # 데이터프레임 생성
        df = create_comparison_dataframe(successful)

        # 요약 메트릭
        st.header("📈 주요 지표 요약")
        cols = st.columns(4)

        with cols[0]:
            max_cap_idx = df['시가총액'].idxmax()
            if pd.notna(max_cap_idx):
                st.metric(
                    "최대 시가총액",
                    df.loc[max_cap_idx, '기업명'],
                    format_currency(df.loc[max_cap_idx, '시가총액'])
                )

        with cols[1]:
            max_revenue_idx = df['매출액'].idxmax()
            if pd.notna(max_revenue_idx):
                st.metric(
                    "최대 매출액",
                    df.loc[max_revenue_idx, '기업명'],
                    format_currency(df.loc[max_revenue_idx, '매출액'])
                )

        with cols[2]:
            max_margin_idx = df['영업이익률 (%)'].idxmax()
            if pd.notna(max_margin_idx):
                st.metric(
                    "최고 영업이익률",
                    df.loc[max_margin_idx, '기업명'],
                    f"{df.loc[max_margin_idx, '영업이익률 (%)']:.2f}%"
                )

        with cols[3]:
            min_psr_idx = df['PSR'].idxmin()
            if pd.notna(min_psr_idx):
                st.metric(
                    "최저 PSR (저평가)",
                    df.loc[min_psr_idx, '기업명'],
                    f"{df.loc[min_psr_idx, 'PSR']:.2f}x"
                )

        st.markdown("---")

        # 탭으로 구분된 차트
        tabs = st.tabs([
            "📋 데이터 테이블",
            "💰 시가총액",
            "💵 매출액",
            "📈 영업이익",
            "📊 영업이익률",
            "🏷️ PSR",
            "🎯 종합 비교"
        ])

        with tabs[0]:
            st.subheader("📋 재무 데이터 상세")
            display_df = df.copy()

            # 포맷팅
            display_df['시가총액'] = display_df['시가총액'].apply(format_currency)
            display_df['매출액'] = display_df['매출액'].apply(format_currency)
            display_df['영업이익'] = display_df['영업이익'].apply(format_currency)
            display_df['영업이익률 (%)'] = display_df['영업이익률 (%)'].apply(
                lambda x: f'{x:.2f}%' if pd.notna(x) else 'N/A'
            )
            display_df['PSR'] = display_df['PSR'].apply(
                lambda x: f'{x:.2f}x' if pd.notna(x) else 'N/A'
            )
            display_df['영업이익 대비 시총'] = display_df['영업이익 대비 시총'].apply(
                lambda x: f'{x:.2f}x' if pd.notna(x) else 'N/A'
            )

            st.dataframe(display_df, use_container_width=True, hide_index=True)

            # CSV 다운로드
            csv = display_df.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 CSV 다운로드",
                data=csv,
                file_name=f"company_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

        with tabs[1]:
            st.plotly_chart(
                create_bar_chart(df, '시가총액', '기업별 시가총액 비교', 'Billion USD'),
                use_container_width=True
            )

        with tabs[2]:
            st.plotly_chart(
                create_bar_chart(df, '매출액', '기업별 매출액 비교', 'Billion USD'),
                use_container_width=True
            )

        with tabs[3]:
            st.plotly_chart(
                create_bar_chart(df, '영업이익', '기업별 영업이익 비교', 'Billion USD'),
                use_container_width=True
            )

        with tabs[4]:
            fig = create_bar_chart(df, '영업이익률 (%)', '기업별 영업이익률 비교', '영업이익률 (%)')

            # 평균선 추가
            avg_margin = df['영업이익률 (%)'].mean()
            fig.add_hline(
                y=avg_margin,
                line_dash="dash",
                line_color="red",
                annotation_text=f"평균: {avg_margin:.2f}%",
                annotation_position="top right"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.info("💡 **영업이익률이란?** 매출액 대비 영업이익의 비율로, 기업의 수익성을 나타냅니다.")

        with tabs[5]:
            fig = create_bar_chart(df, 'PSR', 'PSR (매출액 대비 시가총액) 비교', 'PSR (배)')

            # 평균선 추가
            avg_psr = df['PSR'].mean()
            fig.add_hline(
                y=avg_psr,
                line_dash="dash",
                line_color="red",
                annotation_text=f"평균: {avg_psr:.2f}x",
                annotation_position="top right"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.info("💡 **PSR이란?** Price-to-Sales Ratio는 주가가 매출 대비 몇 배로 거래되는지를 나타냅니다. 낮을수록 저평가되어 있을 가능성이 높습니다.")

        with tabs[6]:
            st.plotly_chart(create_comparison_chart(df), use_container_width=True)
            st.info("💡 **참고:** 모든 지표를 0-100 스케일로 정규화하여 한눈에 비교할 수 있도록 표현했습니다.")

        st.markdown("---")
        st.caption("📌 이 분석은 yfinance API를 통해 수집된 데이터를 기반으로 자동 생성되었습니다. 투자 결정 시 참고 자료로만 활용하시기 바랍니다.")


if __name__ == "__main__":
    main()
