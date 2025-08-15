import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import custom modules
try:
    from data.sample_data import VehicleSampleDataGenerator
    from data.data_processor import VehicleDataProcessor
    from components.filters import DashboardFilters
    from components.metrics import MetricsCalculator, MetricsDisplayManager
    from config import DashboardConfig
except ImportError as e:
    st.error(f"Module import error: {e}. Using fallback mode.")

# Page configuration
st.set_page_config(
    page_title="Vehicle Registration Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional investor-focused UI
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f4e79 0%, #2e7d32 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f4e79;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .insight-box {
        background-color: #e8f5e8;
        border: 1px solid #4caf50;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Data generation and processing functions
@st.cache_data
def load_and_process_data():
    """Load and process vehicle registration data"""
    try:
        # Generate realistic sample data
        generator = VehicleSampleDataGenerator()
        df = generator.generate_comprehensive_dataset()
        
        # Process the data
        processor = VehicleDataProcessor()
        cleaned_df = processor.clean_raw_data(df)
        processed_df = processor.calculate_growth_metrics(cleaned_df)
        
        return processed_df
    except:
        # Fallback to simple data generation
        return generate_simple_sample_data()

def generate_simple_sample_data():
    """Generate simple sample data as fallback"""
    np.random.seed(42)
    
    dates = pd.date_range(start='2020-01-01', end='2024-12-31', freq='Q')
    categories = ['2W', '3W', '4W']
    manufacturers = {
        '2W': ['Hero MotoCorp', 'Honda', 'Bajaj', 'TVS', 'Royal Enfield'],
        '3W': ['Bajaj', 'Mahindra', 'Piaggio', 'TVS'],
        '4W': ['Maruti Suzuki', 'Hyundai', 'Tata Motors', 'Mahindra', 'Kia']
    }
    
    data = []
    for date in dates:
        year = date.year
        quarter = date.quarter
        
        for category in categories:
            base_volume = 100000 if category == '2W' else 50000 if category == '4W' else 20000
            
            for manufacturer in manufacturers[category]:
                volume = int(base_volume * np.random.uniform(0.8, 1.2))
                
                data.append({
                    'date': date,
                    'year': year,
                    'quarter': f'Q{quarter}',
                    'category': category,
                    'manufacturer': manufacturer,
                    'registrations': volume,
                    'year_quarter': f'{year}-Q{quarter}'
                })
    
    df = pd.DataFrame(data)
    
    # Add growth calculations
    df = df.sort_values(['category', 'manufacturer', 'date'])
    df['prev_year_registrations'] = df.groupby(['category', 'manufacturer'])['registrations'].shift(4)
    df['yoy_growth'] = ((df['registrations'] - df['prev_year_registrations']) / 
                       df['prev_year_registrations'] * 100).round(2)
    
    df['prev_quarter_registrations'] = df.groupby(['category', 'manufacturer'])['registrations'].shift(1)
    df['qoq_growth'] = ((df['registrations'] - df['prev_quarter_registrations']) / 
                       df['prev_quarter_registrations'] * 100).round(2)
    
    return df

def color_code_growth(val):
    """Apply color coding to growth values"""
    if pd.isna(val):
        return ''
    if val > 10:
        return 'background-color: #4CAF50; color: white; font-weight: bold'
    elif val > 5:
        return 'background-color: #8BC34A; color: black; font-weight: bold'
    elif val > 0:
        return 'background-color: #FFF9C4; color: black'
    elif val > -5:
        return 'background-color: #FFE0B2; color: black'
    else:
        return 'background-color: #FFCDD2; color: black; font-weight: bold'

def create_trend_chart(df, title="Vehicle Registration Trends"):
    """Create trend chart for registrations"""
    fig = px.line(df, x='date', y='registrations', color='category',
                  title=title,
                  labels={'date': 'Date', 'registrations': 'Registrations', 'category': 'Vehicle Category'})
    
    fig.update_layout(
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    fig.update_traces(line=dict(width=3))
    return fig

def create_growth_chart(df, growth_type='yoy_growth'):
    """Create growth rate chart"""
    growth_label = 'YoY Growth %' if growth_type == 'yoy_growth' else 'QoQ Growth %'
    
    fig = px.bar(df, x='year_quarter', y=growth_type, color='category',
                 title=f'{growth_label} by Quarter',
                 barmode='group')
    
    fig.update_layout(
        xaxis_title='Quarter',
        yaxis_title=growth_label,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor='rgba(0,0,0,0)',
    )
    fig.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Zero Growth")
    return fig

def create_manufacturer_chart(df, category):
    """Create manufacturer-wise analysis chart"""
    cat_data = df[df['category'] == category].groupby(['manufacturer', 'year'])['registrations'].sum().reset_index()
    
    fig = px.bar(cat_data, x='manufacturer', y='registrations', color='year',
                 title=f'{category} Registrations by Manufacturer',
                 barmode='group')
    
    fig.update_layout(
        xaxis_title='Manufacturer',
        yaxis_title='Total Registrations',
        legend_title='Year',
        xaxis_tickangle=-45
    )
    return fig

# Main application
def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🚗 Vehicle Registration Dashboard</h1>
        <h3>Investor Intelligence Platform</h3>
        <p>Comprehensive analysis of Indian vehicle registration trends</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading vehicle registration data..."):
        df = load_and_process_data()
    
    # Initialize default variables
    categories = []
    manufacturers = []
    start_date = df['date'].min().date()
    end_date = df['date'].max().date()
    filtered_df = df.copy()
    
    # Initialize filters
    try:
        filters = DashboardFilters(df)
        filter_values = filters.render_sidebar_filters()
        filtered_df = filters.apply_filters(filter_values)
        categories = filter_values.get('categories', df['category'].unique().tolist())
        manufacturers = filter_values.get('manufacturers', df['manufacturer'].unique().tolist())
        start_date = filter_values.get('start_date', start_date)
        end_date = filter_values.get('end_date', end_date)
    except Exception as e:
        # Fallback to simple filters
        st.sidebar.title("📊 Dashboard Controls")
        
        # Simple date filter
        min_date = df['date'].min().date()
        max_date = df['date'].max().date()
        start_date, end_date = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        # Category filter
        categories = st.sidebar.multiselect(
            "Vehicle Categories",
            options=df['category'].unique().tolist(),
            default=df['category'].unique().tolist()
        )
        
        # Manufacturer filter
        manufacturers = st.sidebar.multiselect(
            "Manufacturers",
            options=sorted(df['manufacturer'].unique().tolist()),
            default=sorted(df['manufacturer'].unique().tolist())
        )
        
        # Apply filters
        filtered_df = df[
            (df['date'] >= pd.Timestamp(start_date)) &
            (df['date'] <= pd.Timestamp(end_date)) &
            (df['category'].isin(categories)) &
            (df['manufacturer'].isin(manufacturers))
        ]
    
    # Calculate metrics
    try:
        calculator = MetricsCalculator(filtered_df)
        metrics = calculator.calculate_kpi_metrics()
        
        # Display metrics
        display_manager = MetricsDisplayManager(metrics)
        display_manager.display_kpi_overview()
    except Exception as e:
        # Fallback to simple metrics
        st.subheader("📈 Key Performance Indicators")
        
        latest_quarter = filtered_df['year_quarter'].max()
        latest_data = filtered_df[filtered_df['year_quarter'] == latest_quarter]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_reg = latest_data['registrations'].sum()
            avg_qoq = latest_data['qoq_growth'].mean() if 'qoq_growth' in latest_data.columns else 0
            st.metric("Total Registrations", f"{total_reg:,}", f"{avg_qoq:.1f}% QoQ")
        
        with col2:
            avg_yoy = latest_data['yoy_growth'].mean() if 'yoy_growth' in latest_data.columns else 0
            st.metric("YoY Growth Rate", f"{avg_yoy:.1f}%")
        
        with col3:
            if not latest_data.empty:
                dominant_category = latest_data.groupby('category')['registrations'].sum().idxmax()
                st.metric("Dominant Category", dominant_category)
            else:
                st.metric("Dominant Category", "N/A")
        
        with col4:
            market_health = "Healthy" if avg_yoy > 5 else "Stable" if avg_yoy > 0 else "Declining"
            st.metric("Market Health", market_health)
    
    # Main Charts Section
    st.subheader("📊 Trend Analysis")
    
    # Overall trend
    category_trend = filtered_df.groupby(['date', 'category'])['registrations'].sum().reset_index()
    fig_trend = create_trend_chart(category_trend, "Vehicle Registration Trends by Category")
    st.plotly_chart(fig_trend, use_container_width=True)
    
    # Growth analysis
    col1, col2 = st.columns(2)
    
    with col1:
        if 'yoy_growth' in filtered_df.columns:
            growth_data_yoy = filtered_df.groupby(['year_quarter', 'category'])['yoy_growth'].mean().reset_index()
            fig_yoy = create_growth_chart(growth_data_yoy, 'yoy_growth')
            st.plotly_chart(fig_yoy, use_container_width=True)
    
    with col2:
        if 'qoq_growth' in filtered_df.columns:
            growth_data_qoq = filtered_df.groupby(['year_quarter', 'category'])['qoq_growth'].mean().reset_index()
            fig_qoq = create_growth_chart(growth_data_qoq, 'qoq_growth')
            st.plotly_chart(fig_qoq, use_container_width=True)
    
    # Manufacturer Analysis
    st.subheader("🏭 Manufacturer Performance")
    
    # Ensure categories is not empty before using selectbox
    if categories and len(categories) > 0:
        selected_category = st.selectbox("Select Category for Manufacturer Analysis", categories)
        
        if selected_category and selected_category in categories:
            fig_manufacturer = create_manufacturer_chart(filtered_df, selected_category)
            st.plotly_chart(fig_manufacturer, use_container_width=True)
            
            # Top performers table
            st.subheader(f"🏆 Top Performers in {selected_category}")
            
            latest_quarter = filtered_df['year_quarter'].max()
            latest_data = filtered_df[
                (filtered_df['category'] == selected_category) & 
                (filtered_df['year_quarter'] == latest_quarter)
            ].sort_values('yoy_growth', ascending=False) if 'yoy_growth' in filtered_df.columns else filtered_df[
                (filtered_df['category'] == selected_category) & 
                (filtered_df['year_quarter'] == latest_quarter)
            ].sort_values('registrations', ascending=False)
            
            if not latest_data.empty:
                if 'yoy_growth' in latest_data.columns and 'qoq_growth' in latest_data.columns:
                    performance_table = latest_data[['manufacturer', 'registrations', 'yoy_growth', 'qoq_growth']].head(10)
                    performance_table.columns = ['Manufacturer', 'Latest Registrations', 'YoY Growth %', 'QoQ Growth %']
                    
                    styled_table = performance_table.style.format({
                        'Latest Registrations': '{:,}',
                        'YoY Growth %': '{:.2f}%',
                        'QoQ Growth %': '{:.2f}%'
                    }).applymap(color_code_growth, subset=['YoY Growth %', 'QoQ Growth %'])
                    
                    st.dataframe(styled_table, use_container_width=True)
                else:
                    performance_table = latest_data[['manufacturer', 'registrations']].head(10)
                    performance_table.columns = ['Manufacturer', 'Latest Registrations']
                    st.dataframe(performance_table.style.format({'Latest Registrations': '{:,}'}), use_container_width=True)
            else:
                st.warning(f"No data available for {selected_category} in the selected time period.")
    else:
        st.warning("No categories available. Please adjust your filters.")
    
    # Data export
    st.subheader("📥 Data Export")
    
    col1, col2 = st.columns(2)
    
    with col1:
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download Filtered Data (CSV)",
            data=csv,
            file_name=f"vehicle_registrations_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    with col2:
        if st.button("📊 Generate Executive Summary"):
            st.markdown("### Executive Summary Report")
            st.write(f"**Analysis Period**: {start_date} to {end_date}")
            st.write(f"**Total Records**: {len(filtered_df):,}")
            if categories:
                st.write(f"**Categories Analyzed**: {', '.join(categories)}")

if __name__ == "__main__":
    main()
