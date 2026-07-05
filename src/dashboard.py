"""Streamlit可视化Dashboard：电商用户分层与复购预测。"""
import os
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BASE_DIR = os.path.dirname(os.path.dirname(__file__))


@st.cache_data
def load_transactions():
    path = os.path.join(BASE_DIR, "data", "raw", "transactions.csv")
    df = pd.read_csv(path, parse_dates=["invoice_date"], encoding="utf-8-sig")
    df = df.dropna(subset=["customer_id"])
    df["amount"] = df["quantity"] * df["unit_price"]
    return df


@st.cache_data
def load_customer_rfm():
    path = os.path.join(BASE_DIR, "data", "processed", "customer_rfm.csv")
    return pd.read_csv(path, encoding="utf-8-sig")


@st.cache_data
def load_segment_profiles():
    path = os.path.join(BASE_DIR, "output", "segment_profiles.csv")
    return pd.read_csv(path, encoding="utf-8-sig", index_col=0)


@st.cache_data
def load_roi_data():
    path = os.path.join(BASE_DIR, "output", "roi_simulation.csv")
    return pd.read_csv(path, encoding="utf-8-sig")


SEGMENT_COLORS = {
    "冠军用户": "#2ecc71",
    "忠诚用户": "#3498db",
    "潜力用户": "#9b59b6",
    "新用户": "#1abc9c",
    "沉睡用户": "#f39c12",
    "流失风险": "#e74c3c",
    "已流失": "#95a5a6",
    "其他": "#bdc3c7",
}


def render_overview(transactions):
    st.header("数据概览")

    valid = transactions[transactions["quantity"] > 0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("总交易量", f"{len(valid):,}")
    col2.metric("客户数", f"{valid['customer_id'].nunique():,}")
    col3.metric("总收入", f"{valid['amount'].sum():,.0f}元")
    col4.metric("平均客单价", f"{valid.groupby('invoice_no')['amount'].sum().mean():,.0f}元")

    st.subheader("月度交易趋势")
    monthly = valid.set_index("invoice_date").resample("ME").agg(
        订单数=("invoice_no", "nunique"),
        交易额=("amount", "sum"),
        客户数=("customer_id", "nunique"),
    ).reset_index()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["invoice_date"], y=monthly["交易额"], name="交易额", marker_color="#3498db", opacity=0.7), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["invoice_date"], y=monthly["客户数"], name="活跃客户数", mode="lines+markers", line=dict(color="#e74c3c", width=2)), secondary_y=True)
    fig.update_layout(height=400, legend=dict(orientation="h", y=1.12))
    fig.update_yaxes(title_text="交易额(元)", secondary_y=False)
    fig.update_yaxes(title_text="活跃客户数", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("品类销售分布")
        cat_sales = valid.groupby("category")["amount"].sum().sort_values(ascending=True)
        fig = px.bar(x=cat_sales.values, y=cat_sales.index, orientation="h", labels={"x": "销售额(元)", "y": "品类"}, color_discrete_sequence=["#3498db"])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("客户地域分布")
        country_counts = valid.groupby("country")["customer_id"].nunique().sort_values(ascending=False)
        fig = px.pie(values=country_counts.values, names=country_counts.index, hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)


def render_rfm(customers, profiles):
    st.header("RFM用户分层")

    segments = customers["segment"].value_counts()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("用户分群分布")
        colors = [SEGMENT_COLORS.get(s, "#bdc3c7") for s in segments.index]
        fig = px.pie(values=segments.values, names=segments.index, hole=0.4, color_discrete_sequence=colors)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("各分群消费贡献")
        seg_monetary = customers.groupby("segment")["monetary"].sum().sort_values(ascending=False)
        colors = [SEGMENT_COLORS.get(s, "#bdc3c7") for s in seg_monetary.index]
        fig = px.bar(x=seg_monetary.index, y=seg_monetary.values, labels={"x": "分群", "y": "总消费(元)"}, color=seg_monetary.index, color_discrete_map=SEGMENT_COLORS)
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("分群画像与运营策略")
    for seg_name in profiles.index:
        row = profiles.loc[seg_name]
        color = SEGMENT_COLORS.get(seg_name, "#bdc3c7")
        with st.expander(f"{seg_name} ({int(row['客户数'])}人, 占{row['占比']}%)", expanded=(seg_name == "冠军用户")):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("平均R(天)", f"{row['平均R']:.0f}")
            c2.metric("平均F(次)", f"{row['平均F']:.1f}")
            c3.metric("平均M(元)", f"{row['平均M']:,.0f}")
            c4.metric("复购率", f"{row['复购率']:.0%}")
            st.markdown(f"**运营策略**: {row['运营策略']}")

    st.subheader("RFM散点图")
    fig = px.scatter(customers, x="recency", y="monetary", color="segment", size="frequency",
                     hover_data=["customer_id", "r_score", "f_score", "m_score"],
                     labels={"recency": "Recency(天)", "monetary": "Monetary(元)", "frequency": "Frequency(次)"},
                     color_discrete_map=SEGMENT_COLORS, opacity=0.6)
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)


def render_model(customers, roi_data):
    st.header("复购预测模型")

    model_img = os.path.join(BASE_DIR, "output", "model_comparison.png")
    if os.path.exists(model_img):
        st.subheader("模型效果对比")
        st.image(model_img, use_column_width=True)

    st.subheader("ROI模拟：精准发券 vs 全量发券")
    st.markdown("假设：每张优惠券成本20元，每个复购用户带来200元收入")

    n_total = len(customers)
    n_repurchase = customers["repurchased"].sum()
    blanket_cost = n_total * 20
    blanket_revenue = n_repurchase * 200
    blanket_profit = blanket_revenue - blanket_cost

    col1, col2 = st.columns(2)
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=roi_data["threshold"], y=roi_data["precision"], mode="lines+markers", name="精准率", line=dict(color="#e74c3c")))
        fig.add_trace(go.Scatter(x=roi_data["threshold"], y=roi_data["coverage"], mode="lines+markers", name="覆盖率", line=dict(color="#3498db")))
        fig.update_layout(title="精准率 vs 覆盖率", xaxis_title="概率阈值", yaxis_title="比率", height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=roi_data["threshold"], y=roi_data["profit"], name="精准发券利润", marker_color="#2ecc71"))
        fig.add_hline(y=blanket_profit, line_dash="dash", line_color="#e74c3c", annotation_text=f"全量发券利润({blanket_profit:,.0f})")
        fig.update_layout(title="利润对比", xaxis_title="概率阈值", yaxis_title="利润(元)", height=400)
        st.plotly_chart(fig, use_container_width=True)

    best = roi_data.loc[roi_data["profit"].idxmax()]
    st.success(f"最优阈值 {best['threshold']}：精准发券利润 {best['profit']:,.0f}元，"
               f"相比全量发券多赚 {best['profit'] - blanket_profit:,.0f}元，"
               f"节省 {(1 - best['targeted'] / n_total) * 100:.0f}% 的发券量")


def main():
    st.set_page_config(page_title="电商用户分层与复购预测", layout="wide", page_icon="📊")
    st.title("电商用户分层与复购预测")

    transactions = load_transactions()
    customers = load_customer_rfm()
    profiles = load_segment_profiles()
    roi_data = load_roi_data()

    with st.sidebar:
        st.header("筛选条件")
        countries = ["全部"] + sorted(customers["country"].dropna().unique().tolist())
        selected_country = st.selectbox("国家/地区", countries)

        if "segment" in customers.columns:
            segments = ["全部"] + sorted(customers["segment"].dropna().unique().tolist())
            selected_segment = st.selectbox("用户分群", segments)

        st.markdown("---")
        st.markdown("**项目信息**")
        st.markdown(f"- 客户总数: {len(customers):,}")
        st.markdown(f"- 交易记录: {len(transactions):,}")
        st.markdown(f"- 用户分群: {customers['segment'].nunique()}")

    if selected_country != "全部":
        customers = customers[customers["country"] == selected_country]
        transactions = transactions[transactions["country"] == selected_country]
    if selected_segment != "全部":
        customers = customers[customers["segment"] == selected_segment]

    tab1, tab2, tab3 = st.tabs(["📈 数据概览", "👥 RFM分层", "🎯 复购预测"])

    with tab1:
        render_overview(transactions)
    with tab2:
        render_rfm(customers, profiles)
    with tab3:
        render_model(customers, roi_data)


if __name__ == "__main__":
    main()
