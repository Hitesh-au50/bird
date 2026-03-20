import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------
# PAGE CONFIG
# -----------------------------------
# Sets the Streamlit app's title, icon, and layout
st.set_page_config(
    page_title="Bird Analytics Pro",
    page_icon="🐦",
    layout="wide"
)

# -----------------------------------
# CUSTOM CSS
# -----------------------------------
# Custom styles for background, KPI cards, and sidebar
st.markdown("""
<style>
body {background-color: #0E1117;}  /* Dark background for entire app */

.kpi-card {
    padding: 20px;
    border-radius: 12px;
    color: white;
    text-align: center;
    font-weight: bold;
}

/* Gradient backgrounds for KPIs */
.kpi1 {background: linear-gradient(135deg, #1f77b4, #17becf);}
.kpi2 {background: linear-gradient(135deg, #2ca02c, #98df8a);}
.kpi3 {background: linear-gradient(135deg, #ff7f0e, #ffbb78);}
.kpi4 {background: linear-gradient(135deg, #d62728, #ff9896);}

/* Sidebar color */
section[data-testid="stSidebar"] {
    background-color: #111827;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# LOAD DATA
# -----------------------------------
# Load CSV data and cache it for performance
@st.cache_data
def load_data():
    return pd.read_csv("cleaned_bird_data.csv")

df = load_data()

# -----------------------------------
# SIDEBAR FILTERS
# -----------------------------------
st.sidebar.title("🔍 Filters")

# Location filter
with st.sidebar.expander("📍 Location"):
    location = st.multiselect("Habitat", df['Location_Type'].unique())

# Time filters: season and year
with st.sidebar.expander("📅 Time"):
    season = st.multiselect("Season", df['Season'].unique())
    year = st.multiselect("Year", sorted(df['Year'].dropna().unique()))

# Advanced filters: species search and watchlist status
with st.sidebar.expander("🔎 Advanced"):
    species = st.text_input("Search Species")
    watchlist_filter = st.radio("Watchlist", ["All", "At Risk Only"])

# -----------------------------------
# FILTER LOGIC
# -----------------------------------
# Apply filters based on user selections
filtered_df = df.copy()

if location:
    filtered_df = filtered_df[filtered_df['Location_Type'].isin(location)]

if season:
    filtered_df = filtered_df[filtered_df['Season'].isin(season)]

if year:
    filtered_df = filtered_df[filtered_df['Year'].isin(year)]

if species:
    filtered_df = filtered_df[
        filtered_df['Common_Name'].str.contains(species, case=False, na=False)
    ]

if watchlist_filter == "At Risk Only":
    filtered_df = filtered_df[filtered_df['PIF_Watchlist_Status'] == True]

# Stop app if no data after filtering
if filtered_df.empty:
    st.warning("No data available")
    st.stop()

# -----------------------------------
# NAVIGATION TABS
# -----------------------------------
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Deep Insights", "🌍 Map", "🚀 App"])

# -----------------------------------
# CHART STYLE FUNCTION
# -----------------------------------
# Standardizes Plotly charts to dark theme
def style(fig):
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="#0E1117",
        paper_bgcolor="#0E1117",
        font=dict(color="white"),
        margin=dict(l=10, r=10, t=40, b=10)
    )
    return fig

# ===================================
# 📊 OVERVIEW TAB
# ===================================
with tab1:
    st.title("📊 Bird Analytics Dashboard")

    # KPI CARDS: Observations, Species, Observers, Avg Temperature
    c1, c2, c3, c4 = st.columns(4)

    c1.markdown(f'<div class="kpi-card kpi1">Observations<br><h2>{len(filtered_df)}</h2></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card kpi2">Species<br><h2>{filtered_df["Scientific_Name"].nunique()}</h2></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card kpi3">Observers<br><h2>{filtered_df["Observer"].nunique()}</h2></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card kpi4">Avg Temp<br><h2>{round(filtered_df["Temperature"].mean(),2)}</h2></div>', unsafe_allow_html=True)

    # ROW 1: Top species and Location Type distribution
    col1, col2 = st.columns(2)

    with col1:
        top_species = filtered_df['Common_Name'].value_counts().head(10).reset_index()
        top_species.columns = ['Species', 'Count']
        fig1 = px.bar(top_species, x='Count', y='Species', orientation='h')
        st.plotly_chart(style(fig1), use_container_width=True)

    with col2:
        fig2 = px.pie(filtered_df, names='Location_Type')
        st.plotly_chart(style(fig2), use_container_width=True)

    # ROW 2: Seasonal and yearly trends
    col3, col4 = st.columns(2)

    with col3:
        seasonal = filtered_df.groupby('Season')['Common_Name'].count().reset_index()
        fig3 = px.line(seasonal, x='Season', y='Common_Name', markers=True)
        st.plotly_chart(style(fig3), use_container_width=True)

    with col4:
        filtered_df['Year'] = pd.to_numeric(filtered_df['Year'], errors='coerce')
        yearly = (
            filtered_df.dropna(subset=['Year'])
            .groupby('Year')['Common_Name']
            .count()
            .reset_index(name='Observations')
            .sort_values('Year')
        )
        if yearly.empty:
            st.warning("No yearly data available")
        else:
            fig4 = px.area(yearly, x='Year', y='Observations', markers=True)
            st.plotly_chart(style(fig4), use_container_width=True)

# ===================================
# 📈 DEEP INSIGHTS TAB
# ===================================
with tab2:
    st.title("📈 Advanced Insights")

    # ROW 1: Temperature distribution & Activity vs Distance
    col5, col6 = st.columns(2)

    with col5:
        fig5 = px.histogram(filtered_df, x="Temperature", nbins=30)
        st.plotly_chart(style(fig5), use_container_width=True)

    with col6:
        fig6 = px.box(filtered_df, x="Distance", y="Initial_Three_Min_Cnt")
        st.plotly_chart(style(fig6), use_container_width=True)

    # ROW 2: Heatmap & Top observers
    col7, col8 = st.columns(2)

    with col7:
        heat = filtered_df.groupby(['Season', 'Location_Type']).size().reset_index(name='Count')
        fig7 = px.density_heatmap(heat, x='Season', y='Location_Type', z='Count')
        st.plotly_chart(style(fig7), use_container_width=True)

    with col8:
        obs = filtered_df['Observer'].value_counts().head(10).reset_index()
        obs.columns = ['Observer', 'Count']
        fig8 = px.bar(obs, x='Observer', y='Count')
        st.plotly_chart(style(fig8), use_container_width=True)

    # ROW 3: Species diversity analysis by location
    st.subheader("🔬 Species Diversity Analysis")
    diversity = filtered_df.groupby('Location_Type')['Scientific_Name'].nunique().reset_index(name='Unique Species')
    fig9 = px.bar(diversity, x='Location_Type', y='Unique Species')
    st.plotly_chart(style(fig9), use_container_width=True)

# ===================================
# 🌍 MAP TAB
# ===================================
with tab3:
    st.title("🌍 Bird Intelligence Map")

    map_df = filtered_df.dropna(subset=['Latitude', 'Longitude']).copy()

    # Fix boolean size column for mapping
    map_df['Initial_Three_Min_Cnt'] = map_df['Initial_Three_Min_Cnt'].replace({True: 1, False: 0})
    map_df['Initial_Three_Min_Cnt'] = pd.to_numeric(map_df['Initial_Three_Min_Cnt'], errors='coerce').fillna(1)
    map_df['size_scaled'] = (map_df['Initial_Three_Min_Cnt'] / map_df['Initial_Three_Min_Cnt'].max()) * 30

    # Map view controls
    colA, colB = st.columns([2, 1])
    with colA:
        map_type = st.radio("Select Map View", ["🟢 Scatter Map", "🔥 Density Heatmap"], horizontal=True)
    with colB:
        map_style = st.selectbox("Map Style", ["carto-positron", "open-street-map", "carto-darkmatter"])

    # Scatter Map
    if map_type == "🟢 Scatter Map":
        fig_map = px.scatter_mapbox(
            map_df,
            lat="Latitude",
            lon="Longitude",
            color="Location_Type",
            size="size_scaled",
            hover_name="Common_Name",
            hover_data={"Location_Type": True, "Season": True, "Temperature": True, "Initial_Three_Min_Cnt": True},
            zoom=4,
            height=650
        )
        fig_map.update_traces(marker=dict(opacity=0.7))
    # Heatmap
    else:
        fig_map = px.density_mapbox(
            map_df,
            lat="Latitude",
            lon="Longitude",
            z="Initial_Three_Min_Cnt",
            radius=25,
            center=dict(lat=28.6, lon=77.2),
            zoom=4,
            height=650
        )

    fig_map.update_layout(mapbox_style=map_style, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig_map, use_container_width=True)

    # Geographic KPIs
    st.markdown("### 📊 Geographic Insights")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📍 Total Points", len(map_df))
    col2.metric("🌿 Habitats", map_df['Location_Type'].nunique())
    col3.metric("🐦 Species", map_df['Common_Name'].nunique())
    col4.metric("🔥 Max Activity", int(map_df['Initial_Three_Min_Cnt'].max()))

    # Highlight top location
    top_loc = map_df['Location_Type'].value_counts().idxmax()
    st.success(f"""
    🌍 Bird observations are highly concentrated in **{top_loc}** regions.
    🔥 The heatmap highlights biodiversity hotspots and activity clusters.
    📊 This interactive map enables spatial analysis across habitats, seasons, and environmental conditions.
    """)

# ===================================
# 🚀 APP TAB
# ===================================
with tab4:
    st.title("🚀 Bird Analytics App")

    # About section
    st.markdown("### 📌 About This Dashboard")
    st.write("""
This is a **professional bird analytics dashboard** to track species diversity,
analyze trends, and generate smart insights using data visualization techniques.
             It helps researchers, analysts, and environmentalists understand:
- Bird population trends
- Seasonal activity patterns
- Habitat distribution
- Conservation priorities
""")

    # Features
    st.markdown("### ⚡ Key Features")
    f1, f2, f3 = st.columns(3)
    f1.success("📊 Interactive Dashboard")
    f2.success("🔍 Smart Filters")
    f3.success("🤖 AI Insights")
    f4, f5, f6 = st.columns(3)
    f4.success("📈 Trend Analysis")
    f5.success("🌿 Habitat Insights")
    f6.success("📥 Data Export")

    # Data preview
    st.markdown("### 📂 Dataset Preview")
    st.dataframe(filtered_df.head(10), use_container_width=True)

    # Map summary
    st.markdown("### 🌍 Map Highlights")
    map_df = filtered_df.dropna(subset=['Latitude', 'Longitude']).copy()
    if map_df.empty:
        st.warning("No location data available")
    else:
        map_df['Initial_Three_Min_Cnt'] = map_df['Initial_Three_Min_Cnt'].replace({True: 1, False: 0})
        map_df['Initial_Three_Min_Cnt'] = pd.to_numeric(map_df['Initial_Three_Min_Cnt'], errors='coerce').fillna(1)
        m1, m2, m3 = st.columns(3)
        m1.metric("📍 Mapped Points", len(map_df))
        m2.metric("🌿 Habitats Covered", map_df['Location_Type'].nunique())
        m3.metric("🔥 Max Activity", int(map_df['Initial_Three_Min_Cnt'].max()))
        top_loc = map_df['Location_Type'].value_counts().idxmax()
        st.info(f"""
🌍 Bird activity is highest in **{top_loc}** regions.

📊 Location-based analysis helps identify biodiversity hotspots  
and supports environmental monitoring and conservation planning.
""")

    # Project highlights
    st.markdown("### 🏆 Project Highlights")
    st.info(f"""
- Total Records Analyzed: {len(filtered_df)}
- Unique Species Identified: {filtered_df['Scientific_Name'].nunique()}
- Top Habitat: {filtered_df['Location_Type'].value_counts().idxmax()}
- Built using: Streamlit + Python + Plotly
""")

    # Use case
    st.markdown("### 💡 Use Case")
    st.write("""
This dashboard can be used for:
- Wildlife research
- Environmental monitoring
- Academic projects
- Data analytics portfolio
""")
    st.success("🚀 Ready for Portfolio & Deployment!")

# -----------------------------------
# DOWNLOAD BUTTON
# -----------------------------------
st.download_button(
    "📥 Download Filtered Data",
    filtered_df.to_csv(index=False),
    "bird_data.csv"
)

# -----------------------------------
# FOOTER
# -----------------------------------
st.markdown("---")
st.caption("🚀 Developed by Hitesh")

