"""
Business Sales Analyzer
Author: Talha Kiris
Description: Analyzes business sales data to provide insights, trends,
             forecasting, and actionable recommendations.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')


class SalesAnalyzer:
    """
    A comprehensive business sales analyzer that provides:
    - Sales trend analysis
    - Product performance ranking
    - Revenue forecasting
    - Inventory optimization
    - Discount impact analysis
    - Actionable business recommendations
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize with sales data.
        
        Args:
            data: DataFrame with columns like date, product, quantity, 
                  price, cost, category, etc.
        """
        self.data = data.copy()
        self.data['date'] = pd.to_datetime(self.data['date'])
        self.data['revenue'] = self.data['quantity'] * self.data['price']
        self.data['profit'] = self.data['revenue'] - (self.data['quantity'] * self.data['cost'])
        self.data['margin'] = (self.data['profit'] / self.data['revenue'] * 100).round(1)
        self.data['month'] = self.data['date'].dt.to_period('M')
        self.data['quarter'] = self.data['date'].dt.to_period('Q')
        print(f"[+] Loaded {len(self.data)} sales records")
        print(f"[+] Date range: {self.data['date'].min().date()} to {self.data['date'].max().date()}")
    
    def monthly_trends(self) -> pd.DataFrame:
        """Calculate monthly sales trends."""
        monthly = self.data.groupby('month').agg({
            'revenue': 'sum',
            'profit': 'sum',
            'quantity': 'sum',
            'product': 'count'
        }).rename(columns={'product': 'transactions'})
        
        monthly['avg_order_value'] = (monthly['revenue'] / monthly['transactions']).round(2)
        monthly['revenue_growth'] = monthly['revenue'].pct_change() * 100
        
        return monthly.round(2)
    
    def product_performance(self) -> pd.DataFrame:
        """Rank products by revenue and profit."""
        products = self.data.groupby('product').agg({
            'revenue': 'sum',
            'profit': 'sum',
            'quantity': 'sum',
            'margin': 'mean',
            'price': 'mean'
        }).round(2)
        
        products = products.sort_values('revenue', ascending=False)
        products['revenue_share'] = (products['revenue'] / products['revenue'].sum() * 100).round(1)
        products['cumulative_share'] = products['revenue_share'].cumsum().round(1)
        
        return products
    
    def category_analysis(self) -> pd.DataFrame:
        """Analyze performance by category."""
        categories = self.data.groupby('category').agg({
            'revenue': 'sum',
            'profit': 'sum',
            'quantity': 'sum',
            'margin': 'mean',
            'product': 'nunique'
        }).rename(columns={'product': 'unique_products'})
        
        categories = categories.sort_values('revenue', ascending=False)
        categories['avg_margin'] = categories['margin'].round(1)
        
        return categories.round(2)
    
    def inventory_recommendations(self) -> pd.DataFrame:
        """
        Analyze stock levels and recommend actions.
        Products with high sales velocity should be restocked.
        Slow-moving products may need discounts.
        """
        recent = self.data[self.data['date'] >= self.data['date'].max() - timedelta(days=90)]
        
        product_velocity = recent.groupby('product').agg({
            'quantity': 'sum',
            'revenue': 'sum',
            'margin': 'mean',
            'stock': 'last'
        }).round(2)
        
        product_velocity['monthly_velocity'] = (product_velocity['quantity'] / 3).round(0)
        product_velocity['months_of_stock'] = (
            product_velocity['stock'] / product_velocity['monthly_velocity'].replace(0, 1)
        ).round(1)
        
        def get_action(row):
            if row['months_of_stock'] < 1:
                return 'URGENT RESTOCK'
            elif row['months_of_stock'] < 2:
                return 'RESTOCK SOON'
            elif row['months_of_stock'] > 6 and row['margin'].iloc[0] if isinstance(row['margin'], pd.Series) else row['margin'] < 20:
                return 'APPLY DISCOUNT'
            elif row['months_of_stock'] > 6:
                return 'REDUCE ORDERS'
            else:
                return 'OPTIMAL'
        
        product_velocity['action'] = product_velocity.apply(
            lambda row: 'URGENT RESTOCK' if row['months_of_stock'] < 1
            else 'RESTOCK SOON' if row['months_of_stock'] < 2
            else 'APPLY DISCOUNT' if row['months_of_stock'] > 6 and row['margin'] < 20
            else 'REDUCE ORDERS' if row['months_of_stock'] > 6
            else 'OPTIMAL', axis=1
        )
        
        return product_velocity.sort_values('months_of_stock')
    
    def discount_analysis(self) -> Dict if False else pd.DataFrame:
        """Analyze the impact of discounts on sales volume."""
        if 'discount' not in self.data.columns:
            return pd.DataFrame()
        
        discount_impact = self.data.groupby('discount').agg({
            'quantity': 'mean',
            'revenue': 'mean',
            'margin': 'mean',
            'product': 'count'
        }).rename(columns={'product': 'transactions'})
        
        return discount_impact.round(2)
    
    def forecast_revenue(self, months_ahead: int = 3) -> pd.DataFrame:
        """
        Simple revenue forecast based on trend analysis.
        Uses weighted moving average for prediction.
        """
        monthly = self.monthly_trends()
        revenues = monthly['revenue'].values
        
        # Weighted moving average (recent months weighted more)
        weights = np.array([0.1, 0.15, 0.2, 0.25, 0.3])
        if len(revenues) >= 5:
            base = np.average(revenues[-5:], weights=weights)
        else:
            base = revenues[-3:].mean()
        
        # Calculate trend
        if len(revenues) >= 6:
            recent_avg = revenues[-3:].mean()
            older_avg = revenues[-6:-3].mean()
            trend = (recent_avg - older_avg) / older_avg
        else:
            trend = 0.02  # Default 2% growth
        
        forecasts = []
        last_period = monthly.index[-1]
        
        for i in range(1, months_ahead + 1):
            forecast_value = base * (1 + trend) ** i
            forecast_period = last_period + i
            forecasts.append({
                'period': str(forecast_period),
                'forecast_revenue': round(forecast_value, 2),
                'confidence_low': round(forecast_value * 0.85, 2),
                'confidence_high': round(forecast_value * 1.15, 2)
            })
        
        return pd.DataFrame(forecasts)
    
    def generate_recommendations(self) -> list:
        """Generate actionable business recommendations."""
        recommendations = []
        
        monthly = self.monthly_trends()
        products = self.product_performance()
        categories = self.category_analysis()
        
        # Revenue trend
        recent_growth = monthly['revenue_growth'].dropna().tail(3).mean()
        if recent_growth > 5:
            recommendations.append(
                f"POSITIVE: Revenue growing at {recent_growth:.1f}% monthly. "
                f"Consider expanding inventory for top sellers."
            )
        elif recent_growth < -5:
            recommendations.append(
                f"WARNING: Revenue declining at {recent_growth:.1f}% monthly. "
                f"Review pricing strategy and marketing efforts."
            )
        
        # Top products
        top_products = products.head(3).index.tolist()
        recommendations.append(
            f"TOP SELLERS: {', '.join(top_products)} generate "
            f"{products.head(3)['revenue_share'].sum():.1f}% of total revenue. "
            f"Ensure these are always in stock."
        )
        
        # Low margin products
        low_margin = products[products['margin'] < 15]
        if len(low_margin) > 0:
            recommendations.append(
                f"LOW MARGIN: {len(low_margin)} products have margins below 15%. "
                f"Consider price increases or finding cheaper suppliers."
            )
        
        # Category insights
        best_category = categories.index[0]
        recommendations.append(
            f"BEST CATEGORY: '{best_category}' leads in revenue. "
            f"Focus marketing budget on this category."
        )
        
        return recommendations
    
    def plot_monthly_revenue(self, filename: str = 'output/monthly_revenue.png'):
        """Create monthly revenue chart."""
        monthly = self.monthly_trends()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        months = [str(m) for m in monthly.index]
        revenues = monthly['revenue'].values
        
        bars = ax.bar(months, revenues, color='#0ea5e9', alpha=0.8, edgecolor='white')
        
        # Highlight max
        max_idx = revenues.argmax()
        bars[max_idx].set_color('#10b981')
        
        ax.set_title('Monthly Revenue', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Revenue ($)', fontsize=12)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        plt.xticks(rotation=45, ha='right')
        ax.grid(axis='y', alpha=0.3)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"[+] Chart saved: {filename}")
    
    def plot_category_breakdown(self, filename: str = 'output/category_breakdown.png'):
        """Create category breakdown pie chart."""
        categories = self.category_analysis()
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Pie chart
        colors = ['#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        ax1.pie(categories['revenue'], labels=categories.index, autopct='%1.1f%%',
                colors=colors[:len(categories)], startangle=90)
        ax1.set_title('Revenue by Category', fontsize=14, fontweight='bold')
        
        # Bar chart for margins
        ax2.barh(categories.index, categories['avg_margin'], color=colors[:len(categories)], alpha=0.8)
        ax2.set_title('Average Margin by Category', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Margin (%)')
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"[+] Chart saved: {filename}")
    
    def plot_product_ranking(self, filename: str = 'output/product_ranking.png', top_n: int = 10):
        """Create product ranking chart."""
        products = self.product_performance().head(top_n)
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        colors = ['#10b981' if m > 25 else '#0ea5e9' if m > 15 else '#ef4444' 
                  for m in products['margin']]
        
        bars = ax.barh(products.index[::-1], products['revenue'][::-1], color=colors[::-1], alpha=0.85)
        
        ax.set_title(f'Top {top_n} Products by Revenue', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Revenue ($)', fontsize=12)
        ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.3)
        
        # Add margin labels
        for bar, margin in zip(bars, products['margin'][::-1]):
            ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height()/2,
                    f'{margin:.0f}%', va='center', fontsize=10, color='#666')
        
        plt.tight_layout()
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"[+] Chart saved: {filename}")
    
    def generate_report(self, output_dir: str = 'output'):
        """Generate a complete analysis report."""
        print("\n" + "=" * 60)
        print("   BUSINESS SALES ANALYSIS REPORT")
        print(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print(f"   Author: Talha Kiris")
        print("=" * 60)
        
        # Monthly trends
        monthly = self.monthly_trends()
        total_revenue = self.data['revenue'].sum()
        total_profit = self.data['profit'].sum()
        
        print(f"\n   OVERVIEW")
        print("-" * 60)
        print(f"   Total Revenue:     ${total_revenue:,.2f}")
        print(f"   Total Profit:      ${total_profit:,.2f}")
        print(f"   Overall Margin:    {(total_profit/total_revenue*100):.1f}%")
        print(f"   Total Transactions: {len(self.data):,}")
        print(f"   Unique Products:   {self.data['product'].nunique()}")
        
        # Top products
        products = self.product_performance()
        print(f"\n   TOP 5 PRODUCTS")
        print("-" * 60)
        for i, (name, row) in enumerate(products.head(5).iterrows()):
            print(f"   {i+1}. {name}")
            print(f"      Revenue: ${row['revenue']:,.2f} | Margin: {row['margin']:.1f}% | Share: {row['revenue_share']:.1f}%")
        
        # Category analysis
        categories = self.category_analysis()
        print(f"\n   CATEGORY PERFORMANCE")
        print("-" * 60)
        for cat, row in categories.iterrows():
            print(f"   {cat}: ${row['revenue']:,.2f} revenue | {row['avg_margin']:.1f}% margin")
        
        # Forecast
        forecast = self.forecast_revenue()
        print(f"\n   REVENUE FORECAST (Next 3 Months)")
        print("-" * 60)
        for _, row in forecast.iterrows():
            print(f"   {row['period']}: ${row['forecast_revenue']:,.2f} "
                  f"(range: ${row['confidence_low']:,.2f} - ${row['confidence_high']:,.2f})")
        
        # Recommendations
        recommendations = self.generate_recommendations()
        print(f"\n   RECOMMENDATIONS")
        print("-" * 60)
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
        
        # Generate charts
        print(f"\n   GENERATING CHARTS...")
        print("-" * 60)
        self.plot_monthly_revenue(f'{output_dir}/monthly_revenue.png')
        self.plot_category_breakdown(f'{output_dir}/category_breakdown.png')
        self.plot_product_ranking(f'{output_dir}/product_ranking.png')
        
        # Export data
        products.to_csv(f'{output_dir}/product_performance.csv')
        categories.to_csv(f'{output_dir}/category_analysis.csv')
        forecast.to_csv(f'{output_dir}/revenue_forecast.csv', index=False)
        monthly.to_csv(f'{output_dir}/monthly_trends.csv')
        
        print(f"\n[+] All reports and charts saved to '{output_dir}/' folder")
        print("=" * 60)


def generate_sample_data() -> pd.DataFrame:
    """Generate realistic sample sales data for demonstration."""
    np.random.seed(42)
    
    products = {
        'Wireless Earbuds Pro': {'price': 89.99, 'cost': 35.00, 'category': 'Audio', 'base_qty': 45},
        'Smart Watch X200': {'price': 299.99, 'cost': 150.00, 'category': 'Wearables', 'base_qty': 25},
        'USB-C Hub 7-in-1': {'price': 49.99, 'cost': 18.00, 'category': 'Accessories', 'base_qty': 60},
        'Mechanical Keyboard RGB': {'price': 129.99, 'cost': 55.00, 'category': 'Peripherals', 'base_qty': 30},
        'Portable SSD 1TB': {'price': 109.99, 'cost': 60.00, 'category': 'Storage', 'base_qty': 35},
        'Webcam 4K Pro': {'price': 149.99, 'cost': 65.00, 'category': 'Peripherals', 'base_qty': 20},
        'Bluetooth Speaker': {'price': 69.99, 'cost': 28.00, 'category': 'Audio', 'base_qty': 40},
        'Laptop Stand Adjustable': {'price': 39.99, 'cost': 12.00, 'category': 'Accessories', 'base_qty': 55},
        'Gaming Mouse Pro': {'price': 79.99, 'cost': 30.00, 'category': 'Peripherals', 'base_qty': 35},
        'Power Bank 20000mAh': {'price': 44.99, 'cost': 15.00, 'category': 'Accessories', 'base_qty': 50},
    }
    
    records = []
    start_date = datetime(2025, 1, 1)
    
    for month in range(12):
        month_date = start_date + timedelta(days=30 * month)
        seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * (month - 3) / 12)
        growth_factor = 1 + month * 0.02
        
        for product_name, info in products.items():
            num_transactions = max(1, int(np.random.poisson(
                info['base_qty'] * seasonal_factor * growth_factor / 10
            )))
            
            for _ in range(num_transactions):
                day_offset = np.random.randint(0, 28)
                sale_date = month_date + timedelta(days=day_offset)
                quantity = max(1, int(np.random.exponential(3) + 1))
                
                discount = np.random.choice([0, 5, 10, 15, 20], p=[0.5, 0.2, 0.15, 0.1, 0.05])
                actual_price = info['price'] * (1 - discount / 100)
                
                stock = max(0, int(np.random.normal(100, 30)))
                
                records.append({
                    'date': sale_date,
                    'product': product_name,
                    'category': info['category'],
                    'quantity': quantity,
                    'price': round(actual_price, 2),
                    'cost': info['cost'],
                    'discount': discount,
                    'stock': stock
                })
    
    return pd.DataFrame(records)


if __name__ == "__main__":
    import os
    os.makedirs('output', exist_ok=True)
    
    print("=" * 60)
    print("   BUSINESS SALES ANALYZER - DEMO")
    print("   Author: Talha Kiris")
    print("=" * 60)
    
    # Generate sample data
    print("\n[+] Generating sample sales data...")
    data = generate_sample_data()
    data.to_csv('output/sample_sales_data.csv', index=False)
    print(f"[+] Sample data saved: output/sample_sales_data.csv")
    
    # Run analysis
    analyzer = SalesAnalyzer(data)
    analyzer.generate_report()
