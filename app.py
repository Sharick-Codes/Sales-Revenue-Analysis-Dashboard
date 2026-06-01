import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import os

# --- PAGE CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="Enterprise Sales & Revenue Intelligence", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# Custom CSS for polished metric boxes and spacing
st.markdown("""
    <style>
    .metric-box {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #0066cc;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }
    .metric-title { font-size: 14px; color: #6c757d; font-weight: bold; }
    .metric-value { font-size: 24px; color: #212529; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# --- DATABASE HELPER (For Key Feature: Database Import) ---
DB_NAME = "company_sales.db"

def init_mock_database():
    """Creates a local database with mock data if it doesn't exist."""
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                date TEXT,
                quantity INTEGER,
                revenue REAL,
                product TEXT,
                region TEXT
            )
        """)
        # Mock Data including an extra business dimension (Region)
        mock_data = [
            ('2026-05-01', 5, 7500.00, 'Laptop', 'North'),
            ('2026-05-01', 14, 350.00, 'Mouse', 'South'),
            ('2026-05-02', 3, 1800.00, 'Monitor', 'East'),
            ('2026-05-02', 8, 400.00, 'Keyboard', 'West'),
            ('2026-05-03', 12, 300.00, 'Mouse', 'North'),
            ('2026-05-03', 4, 6000.00, 'Laptop', 'East'),
            ('2026-05-04', 6, 3600.00, 'Monitor', 'West'),
            ('2026-05-04', 10, 500.00, 'Keyboard', 'South'),
        ]
        cursor.executemany("INSERT INTO sales VALUES (?, ?, ?, ?, ?)", mock_data)
        conn.commit()
        conn.close()

init_mock_database()

# --- SIDEBAR: DATA IMPORT (Excel, CSV, or Database) ---
st.sidebar.header("📁 Data Source Manager")
source_type = st.sidebar.radio("Select Input Method:", ["Upload File (CSV/Excel)", "Connect Live SQL Database"])

df = pd.DataFrame()

if source_type == "Upload File (CSV/Excel)":
    uploaded_file = st.sidebar.file_uploader("Upload Dataset", type=["csv", "xlsx"])
    if uploaded_file is not None:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
else:
    st.sidebar.info(f"Connected to Database: `{DB_NAME}`")
    query = "SELECT * FROM sales"
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(query, conn)
    conn.close()

# --- MAIN APP LOGIC ---
if not df.empty:
    # Standardize column names
    df.columns = df.columns.str.strip().str.lower()
    
    # Ensure date column is datetime objects
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    else:
        st.error("Dataset must contain a 'date' column.")
        st.stop()

    # --- SIDEBAR: INTERACTIVE FILTERS & SLICERS ---
    st.sidebar.header("🎛️ Interactive Slicers")
    
    # Date Range Slicer
    min_date, max_date = df['date'].min().to_pydatetime(), df['date'].max().to_pydatetime()
    start_date, end_date = st.sidebar.slider("Global Date Range", min_date, max_date, (min_date, max_date))
    
    # Dynamic Product Slicer
    all_products = sorted(df['product'].unique().tolist())
    selected_products = st.sidebar.multiselect("Filter by Product(s)", all_products, default=all_products)
    
    # Dynamic Region Slicer (if available)
    if 'region' in df.columns:
        all_regions = sorted(df['region'].unique().tolist())
        selected_regions = st.sidebar.multiselect("Filter by Region(s)", all_regions, default=all_regions)
    
    # Apply Filters to Master DataFrame
    mask = (df['date'] >= start_date) & (df['date'] <= end_date) & (df['product'].isin(selected_products))
    if 'region' in df.columns:
        mask = mask & (df['region'].isin(selected_regions))
    
    filtered_df = df[mask]

    # --- MAIN DASHBOARD LAYOUT ---
    st.title("💼 Enterprise Sales Performance Engine")
    st.markdown("Automated KPI tracking, interactive historical trends, and market basket insights.")
    st.markdown("---")

    # 1. VISUALIZE KPIs (Advanced Metrics Layout)
    st.subheader("📊 Executive Key Performance Indicators")
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    
    total_rev = filtered_df['revenue'].sum() if 'revenue' in filtered_df.columns else 0
    total_qty = filtered_df['quantity'].sum() if 'quantity' in filtered_df.columns else 0
    aov = total_rev / total_qty if total_qty > 0 else 0
    unique_skus = filtered_df['product'].nunique()

    with kpi_col1:
        st.markdown(f'<div class="metric-box"><p class="metric-title">TOTAL REVENUE</p><p class="metric-value">${total_rev:,.2f}</p></div>', unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(f'<div class="metric-box"><p class="metric-title">UNITS SOLD</p><p class="metric-value">{total_qty:,}</p></div>', unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(f'<div class="metric-box"><p class="metric-title">AVG ORDER VALUE (AOV)</p><p class="metric-value">${aov:,.2f}</p></div>', unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(f'<div class="metric-box"><p class="metric-title">ACTIVE PRODUCT SKUs</p><p class="metric-value">{unique_skus}</p></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. CHARTS & VISUALIZATIONS (Interactive Analytics Section)
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("📈 Revenue Trends Over Time")
        # Aggregating values to clean up time-series spikes
        trend_df = filtered_df.groupby('date')['revenue'].sum().reset_index()
        fig_trend = px.area(
            trend_df, x='date', y='revenue', 
            labels={'revenue': 'Revenue ($)', 'date': 'Timeline'},
            color_discrete_sequence=['#0066cc']
        )
        fig_trend.update_layout(margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_trend, use_container_width=True)

    with chart_col2:
        st.subheader("🏆 Top-Performing Products")
        prod_df = filtered_df.groupby('product')['revenue'].sum().reset_index()
        prod_df = prod_df.sort_values(by='revenue', ascending=True) # Ascending for correct horizontal ranking order
        
        fig_prod = px.bar(
            prod_df, x='revenue', y='product', 
            orientation='h',
            labels={'revenue': 'Total Revenue ($)', 'product': 'Product Item'},
            color='revenue', color_continuous_scale='Blues'
        )
        fig_prod.update_layout(margin=dict(l=20, r=20, t=30, b=20), coloraxis_showscale=False)
        st.plotly_chart(fig_prod, use_container_width=True)

    # 3. EXTRA BUSINESS INSIGHT (Regional Breakdown or Data Export)
    st.markdown("---")
    extra_col1, extra_col2 = st.columns([2, 1])
    
    with extra_col1:
        st.subheader("🗺️ Geographic Revenue Contribution")
        if 'region' in filtered_df.columns:
            region_df = filtered_df.groupby('region')['revenue'].sum().reset_index()
            fig_pie = px.pie(region_df, values='revenue', names='region', hole=0.4, color_discrete_sequence=px.colors.sequential.Blues_r)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Upload a dataset containing a 'Region' column to unlock geographic distribution charts.")

    with extra_col2:
        st.subheader("💾 Export & Auditing")
        st.markdown("Download your curated slices for administrative reviews or reporting pipelines.")
        
        # Convert filtered dataframe back into an exportable CSV format string
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Dataset (.CSV)",
            data=csv_data,
            file_name="filtered_sales_report.csv",
            mime="text/csv",
            use_container_width=True
        )

else:
    # High-quality Empty State View
    st.info("👋 Welcome! Please upload your dataset using the sidebar file portal or toggle the Live SQL Database configuration to begin parsing analytics data.")