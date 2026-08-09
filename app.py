"""
Machine Learning based Buyer Segmentation and Investment Profiling
for Real Estate Market Intelligence — Streamlit Dashboard
Parcl Co. Limited x Unified Mentor
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Parcl Buyer Segmentation Intelligence",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent / "data"

SEGMENT_COLORS = {
    "Elite Portfolio Investors": "#B8860B",
    "Growth Investors": "#2E86AB",
    "Premium Unit Buyers": "#7B2D8B",
    "Value-Conscious Buyers": "#3A9679",
}


@st.cache_data
def load_data():
    clients = pd.read_csv(DATA_DIR / "clients_clustered.csv")
    props = pd.read_csv(DATA_DIR / "properties_with_segment.csv")
    props["transaction_date_clean"] = pd.to_datetime(props["transaction_date_clean"])
    return clients, props


clients, props = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.title("🏢 Parcl Intelligence")
st.sidebar.caption("Buyer Segmentation & Investment Profiling")
st.sidebar.divider()
st.sidebar.subheader("Filters")

countries = st.sidebar.multiselect("Country", sorted(clients["country"].unique()))
regions = st.sidebar.multiselect("Region", sorted(clients["region"].unique()))
purposes = st.sidebar.multiselect("Acquisition Purpose", sorted(clients["acquisition_purpose"].unique()))
ctypes = st.sidebar.multiselect("Client Type", sorted(clients["client_type"].unique()))

filtered = clients.copy()
if countries:
    filtered = filtered[filtered["country"].isin(countries)]
if regions:
    filtered = filtered[filtered["region"].isin(regions)]
if purposes:
    filtered = filtered[filtered["acquisition_purpose"].isin(purposes)]
if ctypes:
    filtered = filtered[filtered["client_type"].isin(ctypes)]

filtered_props = props[props["client_ref"].isin(filtered["client_id"])]

st.sidebar.divider()
st.sidebar.caption(f"Showing **{len(filtered):,}** of {len(clients):,} clients")

# ---------------- Header ----------------
st.title("Buyer Segmentation & Investment Profiling")
st.caption("Machine Learning–based buyer intelligence for Parcl Co. Limited")

if filtered.empty:
    st.warning("No clients match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ---------------- KPI row ----------------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Clients", f"{len(filtered):,}")
k2.metric("Total Portfolio Value", f"${filtered['total_spend'].sum():,.0f}")
k3.metric("Avg Spend / Client", f"${filtered['total_spend'].mean():,.0f}")
k4.metric("Avg Satisfaction", f"{filtered['satisfaction_score'].mean():.2f} / 5")
k5.metric("Segments", f"{filtered['segment_name'].nunique()}")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Segmentation Overview", "💰 Investor Behavior", "🌍 Geographic Analysis", "🔍 Segment Insights"
])

# ================= TAB 1: Segmentation Overview =================
with tab1:
    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.subheader("Cluster Distribution")
        seg_counts = filtered["segment_name"].value_counts().reset_index()
        seg_counts.columns = ["segment_name", "count"]
        fig = px.pie(
            seg_counts, names="segment_name", values="count", hole=0.45,
            color="segment_name", color_discrete_map=SEGMENT_COLORS,
        )
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, width='stretch')

    with c2:
        st.subheader("Segment Profile Comparison")
        profile_features = ["num_properties", "total_spend", "avg_price", "num_towers", "satisfaction_score"]
        profile = filtered.groupby("segment_name")[profile_features].mean().reset_index()
        norm = profile.copy()
        for f in profile_features:
            rng = profile[f].max() - profile[f].min()
            norm[f] = (profile[f] - profile[f].min()) / rng if rng > 0 else 0.5

        fig = go.Figure()
        for _, row in norm.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row[f] for f in profile_features] + [row[profile_features[0]]],
                theta=profile_features + [profile_features[0]],
                fill="toself",
                name=row["segment_name"],
                line_color=SEGMENT_COLORS.get(row["segment_name"], "#888"),
            ))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), showlegend=True, height=420)
        st.plotly_chart(fig, width='stretch')

    st.subheader("Segment Sizes at a Glance")
    bar = px.bar(
        seg_counts.sort_values("count"), x="count", y="segment_name", orientation="h",
        color="segment_name", color_discrete_map=SEGMENT_COLORS, text="count",
    )
    bar.update_layout(showlegend=False, yaxis_title="", xaxis_title="Number of Clients", height=320)
    st.plotly_chart(bar, width='stretch')

# ================= TAB 2: Investor Behavior =================
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Spend vs. Portfolio Size")
        fig = px.scatter(
            filtered, x="num_properties", y="total_spend", color="segment_name",
            size="avg_price", hover_data=["client_id", "country", "avg_price"],
            color_discrete_map=SEGMENT_COLORS, opacity=0.7,
        )
        fig.update_layout(xaxis_title="Number of Properties Owned", yaxis_title="Total Spend ($)")
        st.plotly_chart(fig, width='stretch')

    with c2:
        st.subheader("Avg Spend by Segment & Acquisition Purpose")
        grp = filtered.groupby(["segment_name", "acquisition_purpose"])["total_spend"].mean().reset_index()
        fig = px.bar(
            grp, x="segment_name", y="total_spend", color="acquisition_purpose",
            barmode="group", labels={"total_spend": "Avg Spend ($)"},
        )
        st.plotly_chart(fig, width='stretch')

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Financing Behavior by Segment")
        loan_grp = filtered.groupby(["segment_name", "loan_applied"]).size().reset_index(name="count")
        fig = px.bar(
            loan_grp, x="segment_name", y="count", color="loan_applied", barmode="stack",
        )
        fig.update_layout(yaxis_title="Clients")
        st.plotly_chart(fig, width='stretch')

    with c4:
        st.subheader("Monthly Transaction Volume")
        trend = filtered_props.groupby("transaction_month").agg(
            volume=("sale_price_clean", "sum"), deals=("listing_id", "count")
        ).reset_index().sort_values("transaction_month")
        fig = px.line(trend, x="transaction_month", y="volume", markers=True,
                      labels={"volume": "Sales Volume ($)", "transaction_month": "Month"})
        st.plotly_chart(fig, width='stretch')

    st.subheader("Referral Channel Effectiveness")
    ref_grp = filtered.groupby(["referral_channel", "segment_name"]).size().reset_index(name="count")
    fig = px.bar(ref_grp, x="referral_channel", y="count", color="segment_name",
                 barmode="stack", color_discrete_map=SEGMENT_COLORS)
    st.plotly_chart(fig, width='stretch')

# ================= TAB 3: Geographic Analysis =================
with tab3:
    st.subheader("Buyer Segments by Country")
    geo = filtered.groupby(["country", "segment_name"]).size().reset_index(name="count")
    fig = px.bar(
        geo, x="country", y="count", color="segment_name", barmode="stack",
        color_discrete_map=SEGMENT_COLORS,
    )
    fig.update_layout(xaxis_title="", yaxis_title="Clients")
    st.plotly_chart(fig, width='stretch')

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Total Spend by Country (World Map)")
        country_spend = filtered.groupby("country")["total_spend"].sum().reset_index()
        fig = px.choropleth(
            country_spend, locations="country", locationmode="country names",
            color="total_spend", color_continuous_scale="Tealgrn",
            labels={"total_spend": "Total Spend ($)"},
        )
        fig.update_layout(height=420, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, width='stretch')

    with c2:
        st.subheader("Top Regions by Client Count")
        region_counts = filtered["region"].value_counts().head(10).reset_index()
        region_counts.columns = ["region", "count"]
        fig = px.bar(region_counts.sort_values("count"), x="count", y="region", orientation="h")
        fig.update_layout(height=420, yaxis_title="", xaxis_title="Clients")
        st.plotly_chart(fig, width='stretch')

# ================= TAB 4: Segment Insights =================
with tab4:
    st.subheader("Descriptive Statistics per Segment")
    stats_cols = ["age", "satisfaction_score", "num_properties", "total_spend", "avg_price",
                  "num_towers", "purchase_span_days"]
    stats = filtered.groupby("segment_name")[stats_cols].agg(["mean", "median", "std"]).round(1)
    st.dataframe(stats, width='stretch')

    st.divider()
    selected_segment = st.selectbox("Explore a segment in detail", sorted(filtered["segment_name"].unique()))
    seg_df = filtered[filtered["segment_name"] == selected_segment]

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Clients", f"{len(seg_df):,}")
    s2.metric("Avg Total Spend", f"${seg_df['total_spend'].mean():,.0f}")
    s3.metric("Avg Properties Owned", f"{seg_df['num_properties'].mean():.1f}")
    s4.metric("Avg Satisfaction", f"{seg_df['satisfaction_score'].mean():.2f} / 5")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Client Type Mix**")
        fig = px.pie(seg_df, names="client_type", hole=0.5)
        st.plotly_chart(fig, width='stretch')
    with c2:
        st.markdown("**Acquisition Purpose Mix**")
        fig = px.pie(seg_df, names="acquisition_purpose", hole=0.5)
        st.plotly_chart(fig, width='stretch')

    st.markdown("**Top Countries in this Segment**")
    top_countries = seg_df["country"].value_counts().head(8).reset_index()
    top_countries.columns = ["country", "count"]
    fig = px.bar(top_countries, x="country", y="count")
    st.plotly_chart(fig, width='stretch')

    with st.expander("View raw client records for this segment"):
        st.dataframe(seg_df, width='stretch')

st.divider()
st.caption("Built with K-Means & Hierarchical Clustering · Unified Mentor x Parcl Co. Limited")
