import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ページ設定
st.set_page_config(
    page_title="銀行中期経営計画比較分析ツール",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# カスタムCSS
st.markdown(
    """
<style>
    .stApp {
        background-color: #0e1117;
    }
    .main-header {
        text-align: center;
        padding: 2rem 0;
        border-bottom: 2px solid #262730;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #262730;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #ff6b6b;
        text-align: center;
    }
    .info-card {
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    .info-card-success {
        background-color: rgba(0, 212, 170, 0.1);
        border-left: 4px solid #00d4aa;
    }
    .info-card-warning {
        background-color: rgba(255, 107, 107, 0.1);
        border-left: 4px solid #ff6b6b;
    }
    .info-card-info {
        background-color: rgba(52, 152, 219, 0.1);
        border-left: 4px solid #3498db;
    }
</style>
""",
    unsafe_allow_html=True,
)

# データ定義
bank_data = {
    "bank": [
        "三菱UFJ",
        "みずほ",
        "SMBC",
        "千葉銀行",
        "横浜銀行",
        "静岡銀行",
        "福岡銀行",
    ],
    "category": [
        "メガバンク",
        "メガバンク",
        "メガバンク",
        "地方銀行",
        "地方銀行",
        "地方銀行",
        "地方銀行",
    ],
    "roe_target": [8.0, 8.5, 8.0, 4.5, 5.2, 4.8, 4.6],
    "capital_ratio": [12.0, 12.5, 11.8, 9.8, 10.2, 10.0, 9.5],
    "ohr_target": [55.0, 57.0, 52.0, 68.0, 65.0, 66.0, 67.0],
    "dx_investment": [6000, 4000, 5000, 150, 200, 120, 100],
    "total_assets": [386.8, 224.2, 249.7, 17.8, 19.8, 15.9, 13.5],
    "employees": [138, 55, 101, 4.2, 4.8, 3.5, 3.2],
    "color": [
        "#e74c3c",
        "#3498db",
        "#2ecc71",
        "#f39c12",
        "#9b59b6",
        "#1abc9c",
        "#e67e22",
    ],
}

df_banks = pd.DataFrame(bank_data)

# ヘッダー
st.markdown(
    """
<div class="main-header">
    <h1 style="color: #ff6b6b; font-size: 2.5rem;">🏦 銀行中期経営計画比較分析ツール</h1>
    <p style="color: #fafafa; opacity: 0.8;">メガバンク・地方銀行の戦略・財務目標を横断比較分析</p>
</div>
""",
    unsafe_allow_html=True,
)

# サイドバー
with st.sidebar:
    st.markdown("## 📊 分析設定")

    # 対象計画期間
    plan_period = st.selectbox(
        "対象計画期間", ["2024-2026年度 中期経営計画", "2021-2023年度 中期経営計画"]
    )

    # 銀行カテゴリ選択
    st.markdown("### 銀行カテゴリ選択")
    category_filter = st.radio(
        "", ["全選択", "メガバンク", "地方銀行"], horizontal=True
    )

    # 比較対象銀行
    st.markdown("### 比較対象銀行（複数選択可）")

    # メガバンク
    st.markdown("**メガバンク**")
    mega_banks = {}
    for bank in df_banks[df_banks["category"] == "メガバンク"]["bank"]:
        default = True if category_filter in ["全選択", "メガバンク"] else False
        mega_banks[bank] = st.checkbox(bank, value=default, key=f"mega_{bank}")

    # 地方銀行
    st.markdown("**地方銀行**")
    regional_banks = {}
    for bank in df_banks[df_banks["category"] == "地方銀行"]["bank"]:
        default = True if category_filter in ["全選択", "地方銀行"] else False
        regional_banks[bank] = st.checkbox(bank, value=default, key=f"regional_{bank}")

    # 選択された銀行のリスト
    selected_banks = [
        bank for bank, selected in {**mega_banks, **regional_banks}.items() if selected
    ]
    st.info(f"選択中: {len(selected_banks)}銀行")

# フィルタリングされたデータ
df_filtered = df_banks[df_banks["bank"].isin(selected_banks)]

# メトリクスカード
col1, col2, col3 = st.columns(3)

with col1:
    avg_roe = df_filtered["roe_target"].mean()
    mega_roe = df_filtered[df_filtered["category"] == "メガバンク"]["roe_target"].mean()
    regional_roe = df_filtered[df_filtered["category"] == "地方銀行"][
        "roe_target"
    ].mean()
    st.metric(
        "平均ROE目標",
        f"{avg_roe:.1f}%",
        f"メガ: {mega_roe:.1f}% / 地方: {regional_roe:.1f}%",
    )

with col2:
    total_dx = df_filtered["dx_investment"].sum() * 3 / 10000
    st.metric("DX投資総額", f"{total_dx:.1f}兆円", "全選択銀行合計（3年間）")

with col3:
    mega_count = len(df_filtered[df_filtered["category"] == "メガバンク"])
    regional_count = len(df_filtered[df_filtered["category"] == "地方銀行"])
    st.metric(
        "分析対象銀行数",
        f"{len(selected_banks)}行",
        f"メガ{mega_count}行 + 地方{regional_count}行",
    )

# メインタブ
main_tabs = st.tabs(
    ["財務目標比較", "戦略分析", "規模別比較", "地域戦略", "リスク分析"]
)

# 財務目標比較タブ
with main_tabs[0]:
    col1, col2 = st.columns(2)

    with col1:
        # ROE目標値比較
        fig_roe = go.Figure()
        df_sorted = df_filtered.sort_values("roe_target", ascending=True)

        for _, row in df_sorted.iterrows():
            fig_roe.add_trace(
                go.Bar(
                    x=[row["roe_target"]],
                    y=[row["bank"]],
                    orientation="h",
                    name=row["bank"],
                    marker_color=row["color"],
                    text=f"{row['roe_target']}%",
                    textposition="inside",
                    textfont=dict(color="white", size=14),
                )
            )

        fig_roe.update_layout(
            title="ROE目標値比較",
            xaxis_title="ROE (%)",
            yaxis_title="",
            showlegend=False,
            height=400,
            plot_bgcolor="#0e1117",
            paper_bgcolor="#0e1117",
            font=dict(color="#fafafa"),
        )
        st.plotly_chart(fig_roe, use_container_width=True)

    with col2:
        # OHR目標比較
        fig_ohr = go.Figure()
        df_sorted = df_filtered.sort_values("ohr_target", ascending=False)

        for _, row in df_sorted.iterrows():
            fig_ohr.add_trace(
                go.Bar(
                    x=[row["ohr_target"]],
                    y=[row["bank"]],
                    orientation="h",
                    name=row["bank"],
                    marker_color=row["color"],
                    text=f"{row['ohr_target']}%",
                    textposition="inside",
                    textfont=dict(color="white", size=14),
                )
            )

        fig_ohr.update_layout(
            title="OHR（経費率）目標比較",
            xaxis_title="OHR (%)",
            yaxis_title="",
            showlegend=False,
            height=400,
            plot_bgcolor="#0e1117",
            paper_bgcolor="#0e1117",
            font=dict(color="#fafafa"),
        )
        st.plotly_chart(fig_ohr, use_container_width=True)

    # 主要KPI一覧
    st.subheader("主要KPI目標値一覧")
    kpi_df = df_filtered[
        ["bank", "roe_target", "capital_ratio", "ohr_target", "dx_investment"]
    ].copy()
    kpi_df.columns = [
        "銀行名",
        "ROE目標(%)",
        "自己資本比率(%)",
        "OHR目標(%)",
        "年間DX投資(億円)",
    ]

    # 業界平均を追加
    avg_row = pd.DataFrame(
        {
            "銀行名": ["業界平均"],
            "ROE目標(%)": [kpi_df["ROE目標(%)"].mean()],
            "自己資本比率(%)": [kpi_df["自己資本比率(%)"].mean()],
            "OHR目標(%)": [kpi_df["OHR目標(%)"].mean()],
            "年間DX投資(億円)": [kpi_df["年間DX投資(億円)"].mean()],
        }
    )
    kpi_df = pd.concat([kpi_df, avg_row], ignore_index=True)

    st.dataframe(kpi_df, use_container_width=True)

# 戦略分析タブ
with main_tabs[1]:
    # 戦略マッピング
    st.subheader("戦略重点分野マッピング")

    # 戦略ポジションデータ
    strategy_data = {
        "三菱UFJ": {"x": 85, "y": 80, "strategy": "グローバル×デジタル戦略"},
        "SMBC": {"x": 70, "y": 75, "strategy": "バランス型成長戦略"},
        "みずほ": {"x": 35, "y": 65, "strategy": "国内デジタル強化"},
        "千葉銀行": {"x": 20, "y": 25, "strategy": "地域密着型戦略"},
        "横浜銀行": {"x": 30, "y": 30, "strategy": "首都圏特化戦略"},
        "静岡銀行": {"x": 25, "y": 35, "strategy": "地域産業支援戦略"},
        "福岡銀行": {"x": 40, "y": 20, "strategy": "アジアゲートウェイ戦略"},
    }

    fig_strategy = go.Figure()

    # 軸線
    fig_strategy.add_shape(
        type="line", x0=0, x1=100, y0=50, y1=50, line=dict(color="#464852", width=1)
    )
    fig_strategy.add_shape(
        type="line", x0=50, x1=50, y0=0, y1=100, line=dict(color="#464852", width=1)
    )

    # 戦略ポイント
    for bank in selected_banks:
        if bank in strategy_data:
            pos = strategy_data[bank]
            color = df_banks[df_banks["bank"] == bank]["color"].iloc[0]

            fig_strategy.add_trace(
                go.Scatter(
                    x=[pos["x"]],
                    y=[pos["y"]],
                    mode="markers+text",
                    name=bank,
                    text=[bank],
                    textposition="top center",
                    marker=dict(size=30, color=color),
                    hovertext=pos["strategy"],
                )
            )

    fig_strategy.update_layout(
        title="",
        xaxis=dict(range=[0, 100], showgrid=False, title="国内重視 ← → グローバル重視"),
        yaxis=dict(
            range=[0, 100], showgrid=False, title="伝統業務重視 ← → デジタル化重視"
        ),
        showlegend=False,
        height=500,
        plot_bgcolor="#1a1d23",
        paper_bgcolor="#0e1117",
        font=dict(color="#fafafa"),
    )

    st.plotly_chart(fig_strategy, use_container_width=True)

    # 戦略詳細
    st.subheader("各銀行の重点戦略")

    strategy_details = {
        "三菱UFJ": {
            "score": 85,
            "strategies": [
                ("🌏 アジア戦略", "ASEANでの買収加速、現地法人化推進"),
                ("💻 デジタルシフト", "次世代バンキングアプリへ1.8兆円投資"),
                ("🏢 法人ソリューション", "大企業向け決済・CMS強化"),
            ],
        },
        "SMBC": {
            "score": 91,
            "strategies": [
                ("⚡ 業務効率化", "AI活用でOHR52%達成（業界最高水準）"),
                ("🏦 リテール変革", "店舗削減×デジタルチャネル強化"),
                ("🌱 サステナブル金融", "グリーンファイナンス10兆円目標"),
            ],
        },
        "みずほ": {
            "score": 78,
            "strategies": [
                ("🔧 基盤再構築", "次期システム移行完了後の攻勢"),
                ("👥 One MIZUHO戦略", "銀信証一体でのソリューション提供"),
                ("💳 キャッシュレス", "J-Coin Pay拡大、決済プラットフォーム構築"),
            ],
        },
    }

    cols = st.columns(3)
    for i, (bank, details) in enumerate(strategy_details.items()):
        if bank in selected_banks:
            with cols[i % 3]:
                st.markdown(f"### {bank}")
                st.markdown(f"**戦略スコア: {details['score']}/100**")
                for icon_title, desc in details["strategies"]:
                    st.markdown(f"{icon_title}")
                    st.caption(desc)

# 規模別比較タブ
with main_tabs[2]:
    # メガバンクグループ
    if any(bank in selected_banks for bank in ["三菱UFJ", "みずほ", "SMBC"]):
        st.subheader("🏢 メガバンクグループ")

        mega_data = df_filtered[df_filtered["category"] == "メガバンク"]

        col1, col2 = st.columns(2)

        with col1:
            # 総資産規模
            fig_assets = go.Figure()
            for _, row in mega_data.iterrows():
                fig_assets.add_trace(
                    go.Bar(
                        x=[row["total_assets"]],
                        y=[row["bank"]],
                        orientation="h",
                        marker_color=row["color"],
                        text=f"{row['total_assets']:.1f}",
                        textposition="inside",
                    )
                )

            fig_assets.update_layout(
                title="総資産規模（兆円）",
                showlegend=False,
                height=300,
                plot_bgcolor="#262730",
                paper_bgcolor="#0e1117",
            )
            st.plotly_chart(fig_assets, use_container_width=True)

        with col2:
            # 従業員数
            fig_emp = go.Figure()
            for _, row in mega_data.iterrows():
                fig_emp.add_trace(
                    go.Bar(
                        x=[row["employees"]],
                        y=[row["bank"]],
                        orientation="h",
                        marker_color=row["color"],
                        text=f"{row['employees']:.0f}",
                        textposition="inside",
                    )
                )

            fig_emp.update_layout(
                title="従業員数（千人）",
                showlegend=False,
                height=300,
                plot_bgcolor="#262730",
                paper_bgcolor="#0e1117",
            )
            st.plotly_chart(fig_emp, use_container_width=True)

    # 地方銀行グループ
    if any(
        bank in selected_banks
        for bank in ["千葉銀行", "横浜銀行", "静岡銀行", "福岡銀行"]
    ):
        st.subheader("🏪 地方銀行グループ")

        regional_data = df_filtered[df_filtered["category"] == "地方銀行"]

        col1, col2 = st.columns(2)

        with col1:
            # 総資産規模
            fig_assets_r = go.Figure()
            for _, row in regional_data.iterrows():
                fig_assets_r.add_trace(
                    go.Bar(
                        x=[row["total_assets"]],
                        y=[row["bank"]],
                        orientation="h",
                        marker_color=row["color"],
                        text=f"{row['total_assets']:.1f}",
                        textposition="inside",
                    )
                )

            fig_assets_r.update_layout(
                title="総資産規模（兆円）",
                showlegend=False,
                height=300,
                plot_bgcolor="#262730",
                paper_bgcolor="#0e1117",
            )
            st.plotly_chart(fig_assets_r, use_container_width=True)

# 地域戦略タブ
with main_tabs[3]:
    st.subheader("地域別展開戦略")

    regional_strategies = {
        "三菱UFJ": {
            "region": "🏙️ 東京都",
            "metrics": {
                "都内シェア": "28.5%",
                "法人取引先数": "185,000社",
                "店舗数": "312店",
                "重点戦略": "スタートアップ支援",
            },
        },
        "千葉銀行": {
            "region": "🏖️ 千葉県",
            "metrics": {
                "県内シェア": "41.2%",
                "農業融資": "850億円",
                "店舗数": "182店",
                "重点戦略": "成田空港周辺開発",
            },
        },
        "横浜銀行": {
            "region": "🌊 神奈川県",
            "metrics": {
                "県内シェア": "35.8%",
                "住宅ローン残高": "3.2兆円",
                "店舗数": "205店",
                "重点戦略": "みなとみらい開発",
            },
        },
    }

    cols = st.columns(3)
    for i, (bank, data) in enumerate(regional_strategies.items()):
        if bank in selected_banks:
            with cols[i % 3]:
                st.markdown(f"### {data['region']} - {bank}")
                for metric, value in data["metrics"].items():
                    st.metric(metric, value)

# リスク分析タブ
with main_tabs[4]:
    st.subheader("リスクマトリクス分析")

    # リスクマトリクス
    risk_categories = [
        ("🛡️ 信用リスク", "低リスク", "low"),
        ("💹 市場リスク", "中リスク", "medium"),
        ("💻 システムリスク", "高リスク", "high"),
        ("🌍 地政学リスク", "中リスク", "medium"),
        ("💰 流動性リスク", "低リスク", "low"),
        ("🌡️ 気候変動リスク", "高リスク", "high"),
        ("⚖️ コンプライアンス", "低リスク", "low"),
        ("🏭 オペレーショナル", "中リスク", "medium"),
        ("🔐 サイバーセキュリティ", "高リスク", "high"),
    ]

    cols = st.columns(3)
    for i, (risk, level, category) in enumerate(risk_categories):
        with cols[i % 3]:
            color = (
                "#00d4aa"
                if category == "low"
                else "#f39c12"
                if category == "medium"
                else "#ff6b6b"
            )
            st.markdown(
                f"""<div style="background: {color}; padding: 1rem; border-radius: 8px; text-align: center; margin: 0.5rem 0;">
                <h4>{risk}</h4>
                <p>{level}</p>
                </div>""",
                unsafe_allow_html=True,
            )

    # リスク管理体制成熟度
    st.subheader("リスク管理体制成熟度")

    risk_scores = {
        "三菱UFJ": 92,
        "SMBC": 89,
        "みずほ": 78,
        "静岡銀行": 75,
        "横浜銀行": 72,
        "千葉銀行": 70,
        "福岡銀行": 68,
    }

    fig_risk = go.Figure()

    for bank in selected_banks:
        if bank in risk_scores:
            score = risk_scores[bank]
            color = (
                "#00d4aa" if score >= 85 else "#f39c12" if score >= 70 else "#ff6b6b"
            )

            fig_risk.add_trace(
                go.Bar(
                    x=[score],
                    y=[bank],
                    orientation="h",
                    marker_color=color,
                    text=f"{score}点",
                    textposition="inside",
                )
            )

    fig_risk.update_layout(
        xaxis_title="スコア",
        showlegend=False,
        height=400,
        plot_bgcolor="#0e1117",
        paper_bgcolor="#0e1117",
    )

    st.plotly_chart(fig_risk, use_container_width=True)

# AI詳細分析セクション
st.markdown("---")
st.markdown("## 🤖 AI詳細分析レポート")

analysis_tabs = st.tabs(
    ["戦略比較", "財務分析", "リスク評価", "ESG・持続性", "デジタル戦略"]
)

# 戦略比較タブ
with analysis_tabs[0]:
    st.subheader("戦略比較分析")
    st.caption("各銀行の戦略明確度と実現可能性を多角的に評価")

    strategy_scores = {
        "三菱UFJ": {"clarity": 88, "feasibility": 82},
        "みずほ": {"clarity": 75, "feasibility": 81},
        "SMBC": {"clarity": 92, "feasibility": 90},
    }

    cols = st.columns(3)
    for i, (bank, scores) in enumerate(strategy_scores.items()):
        if bank in selected_banks:
            with cols[i]:
                st.markdown(f"### {bank}")
                st.metric("戦略明確度", f"{scores['clarity']}%")
                st.progress(scores["clarity"] / 100)
                st.metric("実現可能性", f"{scores['feasibility']}%")
                st.progress(scores["feasibility"] / 100)

    # 分析サマリー
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
        <div class="info-card info-card-success">
        <h6>戦略的強み</h6>
        <p>SMBCが効率化目標で最も明確。三菱UFJはグローバル展開に優位性</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
        <div class="info-card info-card-warning">
        <h6>課題</h6>
        <p>みずほのシステム統合リスクが懸念材料。収益目標の実現可能性に疑問</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
        <div class="info-card info-card-info">
        <h6>差別化ポイント</h6>
        <p>各行とも独自戦略を明確化。ESG・DXで差別化図る</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

# デジタル戦略タブ
with analysis_tabs[4]:
    st.subheader("デジタル変革戦略比較")
    st.caption("DX投資規模・人材戦略・技術成熟度の多角的評価")

    # DX投資規模
    st.markdown("### 💰 DX投資規模（3年間）")

    dx_data = {
        "三菱UFJ": {
            "amount": 1.8,
            "breakdown": "システム刷新60%、AI・データ25%、新規事業15%",
        },
        "SMBC": {
            "amount": 1.5,
            "breakdown": "デジタルバンク50%、業務効率化30%、新技術20%",
        },
        "横浜銀行": {"amount": 0.06, "breakdown": "基幹系更改70%、デジタルチャネル30%"},
    }

    for bank, data in dx_data.items():
        if bank in selected_banks:
            st.markdown(f"**{bank}: {data['amount']}兆円**")
            st.caption(data["breakdown"])
            st.progress(min(data["amount"] / 2, 1))

# レポート出力セクション
st.markdown("---")
st.markdown("## 📄 分析レポート出力")
st.caption("選択した銀行の比較分析結果を各種形式でダウンロード")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📈 Excel形式", use_container_width=True):
        # Excelファイルの生成
        from io import BytesIO
        import xlsxwriter

        output = BytesIO()

        # ExcelWriterを使用してExcelファイルを作成
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            # 基本データ
            df_filtered.to_excel(writer, sheet_name="銀行データ", index=False)

            # KPIサマリー
            kpi_summary = pd.DataFrame(
                {
                    "指標": [
                        "平均ROE目標",
                        "平均OHR目標",
                        "平均自己資本比率",
                        "DX投資総額",
                    ],
                    "値": [
                        f"{df_filtered['roe_target'].mean():.1f}%",
                        f"{df_filtered['ohr_target'].mean():.1f}%",
                        f"{df_filtered['capital_ratio'].mean():.1f}%",
                        f"{df_filtered['dx_investment'].sum() * 3 / 10000:.1f}兆円",
                    ],
                }
            )
            kpi_summary.to_excel(writer, sheet_name="KPIサマリー", index=False)

            # ワークブックとワークシートの取得
            workbook = writer.book

            # フォーマット設定
            header_format = workbook.add_format(
                {
                    "bold": True,
                    "text_wrap": True,
                    "valign": "top",
                    "fg_color": "#ff6b6b",
                    "font_color": "white",
                    "border": 1,
                }
            )

            # 各シートのヘッダーフォーマット
            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                worksheet.set_row(0, None, header_format)

        output.seek(0)

        st.download_button(
            label="📥 Excelファイルをダウンロード",
            data=output,
            file_name=f"bank_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

with col2:
    if st.button("📋 CSV形式", use_container_width=True):
        csv = df_filtered.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 CSVファイルをダウンロード",
            data=csv,
            file_name=f"bank_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
        )

with col3:
    if st.button("📄 PDF形式", use_container_width=True):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.platypus import (
            SimpleDocTemplate,
            Table,
            TableStyle,
            Paragraph,
            Spacer,
            PageBreak,
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from io import BytesIO

        # 日本語フォントの登録
        pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))

        # PDFバッファー
        pdf_buffer = BytesIO()

        # PDF文書の作成
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=landscape(A4),
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30,
        )

        # スタイル設定
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontName="HeiseiMin-W3",
            fontSize=24,
            textColor=colors.HexColor("#ff6b6b"),
            alignment=1,  # 中央揃え
        )

        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            fontName="HeiseiMin-W3",
            fontSize=16,
            textColor=colors.HexColor("#ff6b6b"),
        )

        normal_style = ParagraphStyle(
            "CustomNormal",
            parent=styles["Normal"],
            fontName="HeiseiMin-W3",
            fontSize=12,
        )

        # PDFコンテンツ
        elements = []

        # タイトル
        elements.append(Paragraph("銀行中期経営計画比較分析レポート", title_style))
        elements.append(Spacer(1, 0.5 * inch))

        # 生成日時
        elements.append(
            Paragraph(
                f"生成日時: {pd.Timestamp.now().strftime('%Y年%m月%d日 %H:%M')}",
                normal_style,
            )
        )
        elements.append(Spacer(1, 0.3 * inch))

        # 選択銀行
        elements.append(Paragraph("分析対象銀行", heading_style))
        elements.append(Paragraph(f"選択銀行数: {len(selected_banks)}行", normal_style))
        elements.append(Paragraph("・" + "、".join(selected_banks), normal_style))
        elements.append(Spacer(1, 0.3 * inch))

        # KPIサマリー
        elements.append(Paragraph("主要KPIサマリー", heading_style))

        # テーブルデータ
        table_data = [["指標", "値"]]
        table_data.append(["平均ROE目標", f"{df_filtered['roe_target'].mean():.1f}%"])
        table_data.append(["平均OHR目標", f"{df_filtered['ohr_target'].mean():.1f}%"])
        table_data.append(
            ["平均自己資本比率", f"{df_filtered['capital_ratio'].mean():.1f}%"]
        )
        table_data.append(
            [
                "DX投資総額（3年間）",
                f"{df_filtered['dx_investment'].sum() * 3 / 10000:.1f}兆円",
            ]
        )

        # テーブル作成
        t = Table(table_data, colWidths=[3 * inch, 2 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ff6b6b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, -1), "HeiseiMin-W3"),
                    ("FONTSIZE", (0, 0), (-1, -1), 12),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                    ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                ]
            )
        )

        elements.append(t)
        elements.append(PageBreak())

        # 詳細データ
        elements.append(Paragraph("銀行別詳細データ", heading_style))

        # 詳細テーブルデータ
        detail_data = [
            ["銀行名", "カテゴリ", "ROE目標", "OHR目標", "自己資本比率", "DX投資"]
        ]
        for _, row in df_filtered.iterrows():
            detail_data.append(
                [
                    row["bank"],
                    row["category"],
                    f"{row['roe_target']}%",
                    f"{row['ohr_target']}%",
                    f"{row['capital_ratio']}%",
                    f"{row['dx_investment']:,}億円",
                ]
            )

        # 詳細テーブル作成
        detail_table = Table(detail_data)
        detail_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ff6b6b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, -1), "HeiseiMin-W3"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                ]
            )
        )

        elements.append(detail_table)

        # PDF生成
        doc.build(elements)

        pdf_buffer.seek(0)

        st.download_button(
            label="📥 PDFファイルをダウンロード",
            data=pdf_buffer,
            file_name=f"bank_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf",
        )

with col4:
    if st.button("📊 PowerPoint形式", use_container_width=True):
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.dml.color import RGBColor
        from pptx.enum.text import PP_ALIGN
        from io import BytesIO

        # プレゼンテーション作成
        prs = Presentation()

        # タイトルスライド
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        title = slide.shapes.title
        subtitle = slide.placeholders[1]

        title.text = "銀行中期経営計画比較分析"
        subtitle.text = f"生成日: {pd.Timestamp.now().strftime('%Y年%m月%d日')}"

        # サマリースライド
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        title = slide.shapes.title
        title.text = "エグゼクティブサマリー"

        # テキストボックスを追加
        left = Inches(0.5)
        top = Inches(1.5)
        width = Inches(9)
        height = Inches(5)

        textbox = slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame

        # サマリー内容
        p = text_frame.add_paragraph()
        p.text = f"分析対象銀行数: {len(selected_banks)}行"
        p.font.size = Pt(16)

        p = text_frame.add_paragraph()
        p.text = f"\n平均ROE目標: {df_filtered['roe_target'].mean():.1f}%"
        p.font.size = Pt(14)

        p = text_frame.add_paragraph()
        p.text = f"平均OHR目標: {df_filtered['ohr_target'].mean():.1f}%"
        p.font.size = Pt(14)

        p = text_frame.add_paragraph()
        p.text = f"DX投資総額（3年間）: {df_filtered['dx_investment'].sum() * 3 / 10000:.1f}兆円"
        p.font.size = Pt(14)

        # 銀行別詳細スライド
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        title = slide.shapes.title
        title.text = "銀行別KPI比較"

        # テーブルを追加
        rows = len(df_filtered) + 1
        cols = 5
        left = Inches(0.5)
        top = Inches(1.5)
        width = Inches(9)
        height = Inches(4)

        table = slide.shapes.add_table(rows, cols, left, top, width, height).table

        # ヘッダー行
        headers = [
            "銀行名",
            "ROE目標(%)",
            "OHR目標(%)",
            "自己資本比率(%)",
            "DX投資(億円)",
        ]
        for i, header in enumerate(headers):
            cell = table.cell(0, i)
            cell.text = header
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(255, 107, 107)

            # テキストの色を白に設定
            paragraph = cell.text_frame.paragraphs[0]
            font = paragraph.font
            font.color.rgb = RGBColor(255, 255, 255)
            font.bold = True

        # データ行
        for i, (_, row) in enumerate(df_filtered.iterrows(), 1):
            table.cell(i, 0).text = row["bank"]
            table.cell(i, 1).text = f"{row['roe_target']}"
            table.cell(i, 2).text = f"{row['ohr_target']}"
            table.cell(i, 3).text = f"{row['capital_ratio']}"
            table.cell(i, 4).text = f"{row['dx_investment']:,}"

        # PowerPoint保存
        pptx_buffer = BytesIO()
        prs.save(pptx_buffer)
        pptx_buffer.seek(0)

        st.download_button(
            label="📥 PowerPointファイルをダウンロード",
            data=pptx_buffer,
            file_name=f"bank_analysis_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )
