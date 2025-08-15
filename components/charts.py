"""
Chart components for Vehicle Registration Dashboard
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def create_advanced_trend_chart(df, title="Vehicle Registration Trends"):
    """Create advanced trend chart with multiple metrics"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Registration Volume', 'Growth Rate %'),
        vertical_spacing=0.1,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
    )
    
    categories = df['category'].unique()
    colors = px.colors.qualitative.Set2
    
    # Volume chart
    for i, category in enumerate(categories):
        cat_data = df[df['category'] == category]
        fig.add_trace(
            go.Scatter(
                x=cat_data['date'],
                y=cat_data['registrations'],
                mode='lines+markers',
                name=f'{category} Volume',
                line=dict(color=colors[i], width=3),
                marker=dict(size=6)
            ),
            row=1, col=1
        )
    
    # Growth rate chart
    if 'yoy_growth' in df.columns:
        for i, category in enumerate(categories):
            cat_data = df[df['category'] == category]
            fig.add_trace(
                go.Scatter(
                    x=cat_data['date'],
                    y=cat_data['yoy_growth'],
                    mode='lines+markers',
                    name=f'{category} Growth',
                    line=dict(color=colors[i], width=2, dash='dash'),
                    marker=dict(size=4),
                    showlegend=False
                ),
                row=2, col=1
            )
    
    # Add zero line for growth
    fig.add_hline(y=0, row=2, col=1, line_dash="solid", line_color="red", line_width=1)
    
    fig.update_layout(
        title=title,
        height=600,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    return fig

def create_market_share_chart(df, category):
    """Create market share pie chart for manufacturers"""
    cat_data = df[df['category'] == category]
    latest_data = cat_data[cat_data['date'] == cat_data['date'].max()]
    
    manufacturer_totals = latest_data.groupby('manufacturer')['registrations'].sum().reset_index()
    manufacturer_totals = manufacturer_totals.sort_values('registrations', ascending=False)
    
    fig = px.pie(
        manufacturer_totals,
        values='registrations',
        names='manufacturer',
        title=f'{category} Market Share - Latest Quarter'
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(showlegend=True, legend=dict(orientation="v", yanchor="middle", y=0.5))
    
    return fig
