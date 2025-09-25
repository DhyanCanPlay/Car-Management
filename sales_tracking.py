"""
Car Showroom Management System - Sales Tracking
This module provides comprehensive sales tracking and analysis functionality.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Union
from car_models import CarInventory, SalesManager, CustomerManager


class SalesAnalytics:
    """Advanced sales analytics and performance tracking."""
    
    def __init__(self, sales: SalesManager, inventory: CarInventory, customers: CustomerManager):
        self.sales = sales
        self.inventory = inventory
        self.customers = customers
    
    def get_sales_performance_metrics(self, start_date: datetime = None, end_date: datetime = None) -> Dict:
        """Calculate comprehensive sales performance metrics."""
        if start_date is None:
            start_date = datetime.now() - timedelta(days=30)
        if end_date is None:
            end_date = datetime.now()
        
        period_sales = self.sales.get_sales_by_date_range(start_date.date(), end_date.date())
        
        if period_sales.empty:
            return {
                'period': f"{start_date.date()} to {end_date.date()}",
                'total_sales': 0,
                'total_revenue': 0,
                'average_sale_price': 0,
                'total_commission': 0,
                'conversion_rate': 0,
                'sales_per_day': 0
            }
        
        days_in_period = (end_date - start_date).days + 1
        
        return {
            'period': f"{start_date.date()} to {end_date.date()}",
            'total_sales': len(period_sales),
            'total_revenue': period_sales['final_price'].sum(),
            'average_sale_price': period_sales['final_price'].mean(),
            'total_commission': period_sales['commission'].sum(),
            'sales_per_day': len(period_sales) / days_in_period,
            'highest_sale': period_sales['final_price'].max(),
            'lowest_sale': period_sales['final_price'].min(),
            'total_discounts_given': period_sales['discount'].sum()
        }
    
    def get_salesperson_performance(self) -> pd.DataFrame:
        """Analyze performance by salesperson."""
        if self.sales.sales_df.empty:
            return pd.DataFrame()
        
        return self.sales.sales_df.groupby('salesperson').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean'],
            'commission': 'sum',
            'discount': 'sum'
        }).round(2)
    
    def get_monthly_sales_trend(self, months: int = 12) -> pd.DataFrame:
        """Get monthly sales trend for the specified number of months."""
        if self.sales.sales_df.empty:
            return pd.DataFrame()
        
        # Create date range for the last 'months' months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        sales_in_period = self.sales.sales_df[
            self.sales.sales_df['sale_date'] >= start_date
        ].copy()
        
        if sales_in_period.empty:
            return pd.DataFrame()
        
        # Extract year-month for grouping
        sales_in_period['year_month'] = sales_in_period['sale_date'].dt.to_period('M')
        
        monthly_trend = sales_in_period.groupby('year_month').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean'],
            'commission': 'sum'
        }).round(2)
        
        return monthly_trend
    
    def get_payment_method_analysis(self) -> pd.DataFrame:
        """Analyze sales by payment method."""
        if self.sales.sales_df.empty:
            return pd.DataFrame()
        
        return self.sales.sales_df.groupby('payment_method').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean'],
            'discount': 'mean'
        }).round(2)
    
    def get_customer_purchase_analysis(self) -> pd.DataFrame:
        """Analyze customer purchase patterns."""
        if self.sales.sales_df.empty or self.customers.customers_df.empty:
            return pd.DataFrame()
        
        # Join sales with customer data
        sales_with_customers = self.sales.sales_df.merge(
            self.customers.customers_df[['customer_id', 'first_name', 'last_name', 'city', 'state']],
            on='customer_id',
            how='left'
        )
        
        customer_analysis = sales_with_customers.groupby('customer_id').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean'],
            'first_name': 'first',
            'last_name': 'first',
            'city': 'first',
            'state': 'first'
        }).round(2)
        
        return customer_analysis
    
    def identify_high_value_customers(self, min_purchase_amount: float = 50000) -> pd.DataFrame:
        """Identify customers with high-value purchases."""
        customer_analysis = self.get_customer_purchase_analysis()
        
        if customer_analysis.empty:
            return pd.DataFrame()
        
        # Filter customers with total purchases above threshold
        high_value = customer_analysis[
            customer_analysis[('final_price', 'sum')] >= min_purchase_amount
        ]
        
        return high_value.sort_values(('final_price', 'sum'), ascending=False)


class SalesForecasting:
    """Sales forecasting and predictive analytics."""
    
    def __init__(self, sales: SalesManager):
        self.sales = sales
    
    def predict_monthly_sales(self, months_ahead: int = 3) -> Dict:
        """Simple sales prediction based on historical trends."""
        if self.sales.sales_df.empty:
            return {'error': 'No sales data available for prediction'}
        
        # Get monthly sales data
        monthly_data = self.sales.sales_df.copy()
        monthly_data['year_month'] = monthly_data['sale_date'].dt.to_period('M')
        
        monthly_summary = monthly_data.groupby('year_month').agg({
            'sale_id': 'count',
            'final_price': 'sum'
        })
        
        if len(monthly_summary) < 3:
            return {'error': 'Insufficient data for prediction (need at least 3 months)'}
        
        # Simple linear trend calculation
        recent_months = monthly_summary.tail(6)  # Use last 6 months for trend
        
        # Calculate average growth rate
        sales_counts = recent_months['sale_id'].values
        revenues = recent_months['final_price'].values
        
        if len(sales_counts) > 1:
            count_growth = np.mean(np.diff(sales_counts))
            revenue_growth = np.mean(np.diff(revenues))
        else:
            count_growth = 0
            revenue_growth = 0
        
        # Generate predictions
        predictions = []
        last_count = sales_counts[-1] if len(sales_counts) > 0 else 0
        last_revenue = revenues[-1] if len(revenues) > 0 else 0
        
        for i in range(1, months_ahead + 1):
            predicted_count = max(0, last_count + (count_growth * i))
            predicted_revenue = max(0, last_revenue + (revenue_growth * i))
            
            predictions.append({
                'month_ahead': i,
                'predicted_sales_count': round(predicted_count),
                'predicted_revenue': round(predicted_revenue, 2)
            })
        
        return {
            'predictions': predictions,
            'trend_analysis': {
                'average_monthly_sales_growth': round(count_growth, 2),
                'average_monthly_revenue_growth': round(revenue_growth, 2),
                'recent_monthly_average_sales': round(np.mean(sales_counts), 2),
                'recent_monthly_average_revenue': round(np.mean(revenues), 2)
            }
        }
    
    def seasonal_analysis(self) -> Dict:
        """Analyze seasonal patterns in sales."""
        if self.sales.sales_df.empty:
            return {'error': 'No sales data available for seasonal analysis'}
        
        sales_data = self.sales.sales_df.copy()
        sales_data['month'] = sales_data['sale_date'].dt.month
        sales_data['quarter'] = sales_data['sale_date'].dt.quarter
        sales_data['day_of_week'] = sales_data['sale_date'].dt.day_name()
        
        # Monthly analysis
        monthly_pattern = sales_data.groupby('month').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean']
        }).round(2)
        
        # Quarterly analysis
        quarterly_pattern = sales_data.groupby('quarter').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean']
        }).round(2)
        
        # Day of week analysis
        weekly_pattern = sales_data.groupby('day_of_week').agg({
            'sale_id': 'count',
            'final_price': ['sum', 'mean']
        }).round(2)
        
        return {
            'monthly_patterns': monthly_pattern.to_dict(),
            'quarterly_patterns': quarterly_pattern.to_dict(),
            'weekly_patterns': weekly_pattern.to_dict()
        }


class SalesTargetTracker:
    """Track sales targets and goals."""
    
    def __init__(self, sales: SalesManager):
        self.sales = sales
        self.targets = {}  # Store monthly/quarterly targets
    
    def set_monthly_target(self, year: int, month: int, sales_count_target: int, revenue_target: float):
        """Set sales targets for a specific month."""
        key = f"{year}-{month:02d}"
        self.targets[key] = {
            'sales_count_target': sales_count_target,
            'revenue_target': revenue_target,
            'type': 'monthly'
        }
    
    def set_quarterly_target(self, year: int, quarter: int, sales_count_target: int, revenue_target: float):
        """Set sales targets for a specific quarter."""
        key = f"{year}-Q{quarter}"
        self.targets[key] = {
            'sales_count_target': sales_count_target,
            'revenue_target': revenue_target,
            'type': 'quarterly'
        }
    
    def check_monthly_progress(self, year: int, month: int) -> Dict:
        """Check progress against monthly targets."""
        key = f"{year}-{month:02d}"
        
        if key not in self.targets:
            return {'error': f'No target set for {key}'}
        
        target = self.targets[key]
        
        # Get actual sales for the month
        start_date = datetime(year, month, 1).date()
        if month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        monthly_sales = self.sales.get_sales_by_date_range(start_date, end_date)
        
        actual_count = len(monthly_sales)
        actual_revenue = monthly_sales['final_price'].sum() if not monthly_sales.empty else 0
        
        return {
            'period': key,
            'targets': target,
            'actual_sales_count': actual_count,
            'actual_revenue': round(actual_revenue, 2),
            'sales_count_progress': round((actual_count / target['sales_count_target']) * 100, 1) if target['sales_count_target'] > 0 else 0,
            'revenue_progress': round((actual_revenue / target['revenue_target']) * 100, 1) if target['revenue_target'] > 0 else 0,
            'sales_count_remaining': max(0, target['sales_count_target'] - actual_count),
            'revenue_remaining': max(0, target['revenue_target'] - actual_revenue)
        }
    
    def get_all_targets_status(self) -> List[Dict]:
        """Get status of all set targets."""
        status_list = []
        current_date = datetime.now()
        
        for key, target in self.targets.items():
            if target['type'] == 'monthly':
                year, month = map(int, key.split('-'))
                if year <= current_date.year and month <= current_date.month:
                    status = self.check_monthly_progress(year, month)
                    if 'error' not in status:
                        status_list.append(status)
        
        return status_list