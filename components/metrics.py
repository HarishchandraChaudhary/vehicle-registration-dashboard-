"""
Metrics calculation and display components
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from config import DashboardConfig
import logging

logger = logging.getLogger(__name__)

class MetricsCalculator:
    """Advanced metrics calculation class"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.config = DashboardConfig()
        self.thresholds = self.config.PERFORMANCE_THRESHOLDS
        
    def calculate_kpi_metrics(self, period: str = 'latest') -> dict:
        """Calculate key performance indicators"""
        
        if period == 'latest':
            current_data = self.df[self.df['date'] == self.df['date'].max()]
        else:
            current_data = self.df
        
        metrics = {
            'total_registrations': self._calculate_total_registrations(current_data),
            'growth_metrics': self._calculate_growth_metrics(current_data),
            'market_metrics': self._calculate_market_metrics(current_data),
            'performance_metrics': self._calculate_performance_metrics(current_data)
        }
        
        return metrics
    
    def _calculate_total_registrations(self, df: pd.DataFrame) -> dict:
        """Calculate total registration metrics"""
        
        total_metrics = {
            'overall_total': df['registrations'].sum(),
            'category_totals': df.groupby('category')['registrations'].sum().to_dict(),
            'manufacturer_totals': df.groupby('manufacturer')['registrations'].sum().to_dict(),
            'avg_per_manufacturer': df.groupby('manufacturer')['registrations'].sum().mean(),
        }
        
        return total_metrics
    
    def _calculate_growth_metrics(self, df: pd.DataFrame) -> dict:
        """Calculate comprehensive growth metrics"""
        
        growth_metrics = {}
        
        # YoY Growth metrics
        if 'yoy_growth' in df.columns:
            yoy_data = df.dropna(subset=['yoy_growth'])
            
            growth_metrics['yoy'] = {
                'average': yoy_data['yoy_growth'].mean(),
                'median': yoy_data['yoy_growth'].median(),
                'positive_count': (yoy_data['yoy_growth'] > 0).sum(),
                'negative_count': (yoy_data['yoy_growth'] < 0).sum(),
                'by_category': yoy_data.groupby('category')['yoy_growth'].mean().to_dict()
            }
        
        # QoQ Growth metrics
        if 'qoq_growth' in df.columns:
            qoq_data = df.dropna(subset=['qoq_growth'])
            
            growth_metrics['qoq'] = {
                'average': qoq_data['qoq_growth'].mean(),
                'median': qoq_data['qoq_growth'].median(),
                'positive_count': (qoq_data['qoq_growth'] > 0).sum(),
                'negative_count': (qoq_data['qoq_growth'] < 0).sum(),
                'by_category': qoq_data.groupby('category')['qoq_growth'].mean().to_dict()
            }
        
        return growth_metrics
    
    def _calculate_market_metrics(self, df: pd.DataFrame) -> dict:
        """Calculate market share and concentration metrics"""
        
        market_metrics = {}
        
        # Category concentration
        category_totals = df.groupby('category')['registrations'].sum()
        total_market = category_totals.sum()
        
        market_metrics['category_concentration'] = {
            'dominant_category': category_totals.idxmax(),
            'dominant_share': category_totals.max() / total_market * 100,
            'category_distribution': (category_totals / total_market * 100).to_dict()
        }
        
        return market_metrics
    
    def _calculate_performance_metrics(self, df: pd.DataFrame) -> dict:
        """Calculate performance-based metrics"""
        
        performance_metrics = {}
        
        # Performance categorization
        if 'yoy_growth' in df.columns:
            yoy_data = df.dropna(subset=['yoy_growth'])
            
            performance_categories = {
                'excellent': (yoy_data['yoy_growth'] > self.thresholds['growth_categories']['excellent']).sum(),
                'good': ((yoy_data['yoy_growth'] > self.thresholds['growth_categories']['good']) & 
                        (yoy_data['yoy_growth'] <= self.thresholds['growth_categories']['excellent'])).sum(),
                'moderate': ((yoy_data['yoy_growth'] > self.thresholds['growth_categories']['moderate']) & 
                            (yoy_data['yoy_growth'] <= self.thresholds['growth_categories']['good'])).sum(),
                'concern': ((yoy_data['yoy_growth'] > self.thresholds['growth_categories']['concern']) & 
                           (yoy_data['yoy_growth'] <= self.thresholds['growth_categories']['moderate'])).sum(),
                'alert': (yoy_data['yoy_growth'] <= self.thresholds['growth_categories']['concern']).sum()
            }
            
            performance_metrics['growth_distribution'] = performance_categories
        
        return performance_metrics

class MetricsDisplayManager:
    """Manage metrics display in Streamlit"""
    
    def __init__(self, metrics: dict):
        self.metrics = metrics
        self.config = DashboardConfig()
    
    def display_kpi_overview(self, container=None):
        """Display main KPI overview"""
        
        if container is None:
            container = st
        
        with container:
            st.subheader("📈 Key Performance Indicators")
            
            self._display_main_kpis()
            self._display_performance_distribution()
    
    def _display_main_kpis(self):
        """Display main KPIs in columns"""
        
        total_metrics = self.metrics.get('total_registrations', {})
        growth_metrics = self.metrics.get('growth_metrics', {})
        market_metrics = self.metrics.get('market_metrics', {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_reg = total_metrics.get('overall_total', 0)
            avg_qoq = growth_metrics.get('qoq', {}).get('average', 0)
            
            st.metric(
                "Total Registrations",
                f"{total_reg:,}",
                f"{avg_qoq:.1f}% QoQ"
            )
        
        with col2:
            avg_yoy = growth_metrics.get('yoy', {}).get('average', 0)
            
            st.metric(
                "YoY Growth Rate",
                f"{avg_yoy:.1f}%",
                delta_color="normal" if avg_yoy >= 0 else "inverse"
            )
        
        with col3:
            dominant_category = market_metrics.get('category_concentration', {}).get('dominant_category', 'N/A')
            dominant_share = market_metrics.get('category_concentration', {}).get('dominant_share', 0)
            
            st.metric(
                "Dominant Category",
                dominant_category,
                f"{dominant_share:.1f}% market share"
            )
        
        with col4:
            market_health = self._determine_market_health(avg_yoy)
            
            st.metric(
                "Market Health",
                market_health,
                f"Based on {avg_yoy:.1f}% YoY"
            )
    
    def _display_performance_distribution(self):
        """Display performance distribution chart"""
        
        st.subheader("🏆 Performance Distribution")
        
        performance_metrics = self.metrics.get('performance_metrics', {})
        growth_distribution = performance_metrics.get('growth_distribution', {})
        
        if growth_distribution:
            categories = list(growth_distribution.keys())
            values = list(growth_distribution.values())
            colors = ['#4CAF50', '#8BC34A', '#FFC107', '#FF9800', '#F44336']
            
            fig = go.Figure(data=[
                go.Bar(
                    x=categories,
                    y=values,
                    marker_color=colors[:len(categories)],
                    text=values,
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title="Performance Categories Distribution",
                xaxis_title="Performance Category",
                yaxis_title="Number of Companies",
                showlegend=False,
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def _determine_market_health(self, avg_yoy_growth: float) -> str:
        """Determine market health based on growth"""
        
        thresholds = self.config.PERFORMANCE_THRESHOLDS['market_health']
        
        if avg_yoy_growth > thresholds['healthy']:
            return "Healthy"
        elif avg_yoy_growth > thresholds['stable']:
            return "Stable"
        else:
            return "Declining"
