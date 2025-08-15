"""
Filter components for Vehicle Registration Dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
from config import DashboardConfig
import logging

logger = logging.getLogger(__name__)

class DashboardFilters:
    """Main filter management class"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.config = DashboardConfig()
        
    def render_sidebar_filters(self, container=None) -> dict:
        """Render all filters in the sidebar"""
        
        if container is None:
            container = st.sidebar
        
        with container:
            st.title("📊 Dashboard Filters")
            
            filter_values = {}
            
            # Date Range Filter
            filter_values.update(self._render_date_filter())
            
            # Category Filter
            filter_values.update(self._render_category_filter())
            
            # Manufacturer Filter
            filter_values.update(self._render_manufacturer_filter(filter_values.get('categories', [])))
            
            # Advanced Filters
            with st.expander("🔧 Advanced Filters", expanded=False):
                filter_values.update(self._render_advanced_filters())
            
        return filter_values
    
    def _render_date_filter(self) -> dict:
        """Render date range filter"""
        st.subheader("📅 Date Range")
        
        min_date = self.df['date'].min().date()
        max_date = self.df['date'].max().date()
        
        # Predefined date ranges
        date_presets = {
            "Last Quarter": (max_date - timedelta(days=90), max_date),
            "Last 6 Months": (max_date - timedelta(days=180), max_date),
            "Last Year": (max_date - timedelta(days=365), max_date),
            "All Time": (min_date, max_date)
        }
        
        preset_selection = st.selectbox(
            "Quick Date Selection",
            options=["Custom"] + list(date_presets.keys()),
            index=0
        )
        
        if preset_selection != "Custom":
            start_date, end_date = date_presets[preset_selection]
        else:
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input(
                    "Start Date",
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date
                )
            with col2:
                end_date = st.date_input(
                    "End Date",
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date
                )
        
        if start_date > end_date:
            st.error("Start date must be before end date")
            start_date, end_date = end_date, start_date
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'date_preset': preset_selection
        }
    
    def _render_category_filter(self) -> dict:
        """Render vehicle category filter"""
        st.subheader("🚗 Vehicle Categories")
        
        available_categories = sorted(self.df['category'].unique())
        
        select_all_categories = st.checkbox("Select All Categories", value=True)
        
        if select_all_categories:
            selected_categories = available_categories
        else:
            selected_categories = st.multiselect(
                "Choose Categories",
                options=available_categories,
                default=available_categories
            )
        
        return {
            'categories': selected_categories,
            'select_all_categories': select_all_categories
        }
    
    def _render_manufacturer_filter(self, selected_categories: list) -> dict:
        """Render manufacturer filter"""
        st.subheader("🏭 Manufacturers")
        
        if selected_categories:
            available_manufacturers = sorted(
                self.df[self.df['category'].isin(selected_categories)]['manufacturer'].unique()
            )
        else:
            available_manufacturers = sorted(self.df['manufacturer'].unique())
        
        manufacturer_filter_type = st.radio(
            "Manufacturer Selection",
            options=["All", "Select Specific", "Top Performers"],
            horizontal=True
        )
        
        if manufacturer_filter_type == "All":
            selected_manufacturers = available_manufacturers
        elif manufacturer_filter_type == "Select Specific":
            selected_manufacturers = st.multiselect(
                "Choose Manufacturers",
                options=available_manufacturers,
                default=available_manufacturers[:10] if len(available_manufacturers) > 10 else available_manufacturers
            )
        else:  # Top Performers
            top_count = st.slider("Number of Top Performers", 3, 20, 10)
            latest_quarter_data = self.df[self.df['date'] == self.df['date'].max()]
            if selected_categories:
                latest_quarter_data = latest_quarter_data[latest_quarter_data['category'].isin(selected_categories)]
            
            top_performers = latest_quarter_data.nlargest(top_count, 'registrations')['manufacturer'].tolist()
            selected_manufacturers = [m for m in top_performers if m in available_manufacturers]
        
        return {
            'manufacturers': selected_manufacturers,
            'manufacturer_filter_type': manufacturer_filter_type
        }
    
    def _render_advanced_filters(self) -> dict:
        """Render advanced filtering options"""
        
        advanced_filters = {}
        
        # Registration volume filter
        st.subheader("📊 Registration Volume")
        
        min_registrations = int(self.df['registrations'].min())
        max_registrations = int(self.df['registrations'].max())
        
        registration_range = st.slider(
            "Registration Volume Range",
            min_value=min_registrations,
            max_value=max_registrations,
            value=(min_registrations, max_registrations)
        )
        
        advanced_filters['registration_range'] = registration_range
        
        # Growth filter
        if 'yoy_growth' in self.df.columns:
            st.subheader("📈 Growth Filters")
            
            yoy_growth_filter = st.selectbox(
                "YoY Growth Filter",
                options=["All", "Positive Growth", "Negative Growth", "High Growth (>10%)", "Custom Range"]
            )
            
            custom_yoy_range = None
            if yoy_growth_filter == "Custom Range":
                min_yoy = float(self.df['yoy_growth'].min()) if not pd.isna(self.df['yoy_growth']).all() else -50.0
                max_yoy = float(self.df['yoy_growth'].max()) if not pd.isna(self.df['yoy_growth']).all() else 50.0
                
                custom_yoy_range = st.slider(
                    "YoY Growth Range (%)",
                    min_value=min_yoy,
                    max_value=max_yoy,
                    value=(min_yoy, max_yoy),
                    step=0.1
                )
            
            advanced_filters['yoy_growth_filter'] = yoy_growth_filter
            advanced_filters['custom_yoy_range'] = custom_yoy_range
        
        return advanced_filters
    
    def apply_filters(self, filter_values: dict) -> pd.DataFrame:
        """Apply all filters to the dataset"""
        
        filtered_df = self.df.copy()
        
        # Apply date filter
        if 'start_date' in filter_values and 'end_date' in filter_values:
            filtered_df = filtered_df[
                (filtered_df['date'] >= pd.Timestamp(filter_values['start_date'])) &
                (filtered_df['date'] <= pd.Timestamp(filter_values['end_date']))
            ]
        
        # Apply category filter
        if filter_values.get('categories'):
            filtered_df = filtered_df[filtered_df['category'].isin(filter_values['categories'])]
        
        # Apply manufacturer filter
        if filter_values.get('manufacturers'):
            filtered_df = filtered_df[filtered_df['manufacturer'].isin(filter_values['manufacturers'])]
        
        # Apply registration range filter
        if 'registration_range' in filter_values:
            min_reg, max_reg = filter_values['registration_range']
            filtered_df = filtered_df[
                (filtered_df['registrations'] >= min_reg) &
                (filtered_df['registrations'] <= max_reg)
            ]
        
        # Apply YoY growth filter
        if 'yoy_growth_filter' in filter_values and 'yoy_growth' in filtered_df.columns:
            yoy_filter = filter_values['yoy_growth_filter']
            
            if yoy_filter == "Positive Growth":
                filtered_df = filtered_df[filtered_df['yoy_growth'] > 0]
            elif yoy_filter == "Negative Growth":
                filtered_df = filtered_df[filtered_df['yoy_growth'] < 0]
            elif yoy_filter == "High Growth (>10%)":
                filtered_df = filtered_df[filtered_df['yoy_growth'] > 10]
            elif yoy_filter == "Custom Range" and filter_values.get('custom_yoy_range'):
                min_yoy, max_yoy = filter_values['custom_yoy_range']
                filtered_df = filtered_df[
                    (filtered_df['yoy_growth'] >= min_yoy) &
                    (filtered_df['yoy_growth'] <= max_yoy)
                ]
        
        logger.info(f"Filters applied. Reduced data from {len(self.df)} to {len(filtered_df)} records")
        
        return filtered_df
