import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, time
from itertools import combinations
from collections import Counter
import io

# Page configuration
st.set_page_config(
    page_title="Restaurant Promotion Analytics",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #4ECDC4;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .insight-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #FF6B6B;
        margin: 1rem 0;
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'orders_data' not in st.session_state:
    st.session_state.orders_data = None
if 'menu_data' not in st.session_state:
    st.session_state.menu_data = None

def validate_orders_data(df):
    """Validate orders dataset structure"""
    required_columns = ['order_id', 'timestamp', 'items', 'total_price']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        return False, f"Missing required columns: {', '.join(missing_columns)}"
    
    # Try to parse timestamp
    try:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    except:
        return False, "Invalid timestamp format. Please use format like '2024-01-01 14:30:00'"
    
    # Validate numeric price
    if not pd.api.types.is_numeric_dtype(df['total_price']):
        try:
            df['total_price'] = pd.to_numeric(df['total_price'])
        except:
            return False, "total_price must be numeric"
    
    return True, "Valid"

def validate_menu_data(df):
    """Validate menu dataset structure"""
    required_columns = ['item_name', 'price', 'category']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        return False, f"Missing required columns: {', '.join(missing_columns)}"
    
    # Validate numeric price
    if not pd.api.types.is_numeric_dtype(df['price']):
        try:
            df['price'] = pd.to_numeric(df['price'])
        except:
            return False, "price must be numeric"
    
    return True, "Valid"

def analyze_demand_patterns(orders_df):
    """Analyze hourly demand patterns"""
    orders_df['hour'] = orders_df['timestamp'].dt.hour
    orders_df['day_of_week'] = orders_df['timestamp'].dt.day_name()
    orders_df['date'] = orders_df['timestamp'].dt.date
    
    # Hourly demand
    hourly_demand = orders_df.groupby('hour').agg({
        'order_id': 'count',
        'total_price': 'sum'
    }).reset_index()
    hourly_demand.columns = ['hour', 'order_count', 'revenue']
    
    # Add average revenue per order
    hourly_demand['avg_order_value'] = hourly_demand['revenue'] / hourly_demand['order_count']
    
    # Daily patterns
    daily_demand = orders_df.groupby('day_of_week').agg({
        'order_id': 'count',
        'total_price': 'sum'
    }).reset_index()
    daily_demand.columns = ['day', 'order_count', 'revenue']
    
    return hourly_demand, daily_demand

def identify_slow_hours(hourly_demand, threshold_percentile=30):
    """Identify slow hours based on order volume"""
    threshold = np.percentile(hourly_demand['order_count'], threshold_percentile)
    slow_hours = hourly_demand[hourly_demand['order_count'] <= threshold].copy()
    slow_hours = slow_hours.sort_values('order_count')
    
    return slow_hours

def generate_combo_suggestions(orders_df, menu_df, min_support=0.05, top_n=10):
    """Generate combo suggestions based on item co-occurrence"""
    # Parse items from orders
    all_item_pairs = []
    
    for items_str in orders_df['items'].dropna():
        # Split items (assuming comma-separated)
        items = [item.strip() for item in str(items_str).split(',')]
        # Generate pairs
        if len(items) >= 2:
            pairs = list(combinations(sorted(items), 2))
            all_item_pairs.extend(pairs)
    
    # Count pair occurrences
    pair_counts = Counter(all_item_pairs)
    total_orders = len(orders_df)
    
    # Calculate support and create combo suggestions
    combo_suggestions = []
    for (item1, item2), count in pair_counts.most_common(top_n * 3):
        support = count / total_orders
        if support >= min_support:
            # Get prices from menu
            price1 = menu_df[menu_df['item_name'] == item1]['price'].values
            price2 = menu_df[menu_df['item_name'] == item2]['price'].values
            
            if len(price1) > 0 and len(price2) > 0:
                regular_price = float(price1[0]) + float(price2[0])
                suggested_combo_price = regular_price * 0.85  # 15% discount
                
                combo_suggestions.append({
                    'item1': item1,
                    'item2': item2,
                    'frequency': count,
                    'support': support,
                    'regular_price': regular_price,
                    'combo_price': suggested_combo_price,
                    'savings': regular_price - suggested_combo_price
                })
    
    combo_df = pd.DataFrame(combo_suggestions)
    if not combo_df.empty:
        combo_df = combo_df.sort_values('frequency', ascending=False).head(top_n)
    
    return combo_df

def simulate_promotion(orders_df, promotion_hours, discount_percent):
    """Simulate impact of time-based promotion"""
    orders_df['hour'] = orders_df['timestamp'].dt.hour
    
    # Orders affected by promotion
    affected_orders = orders_df[orders_df['hour'].isin(promotion_hours)]
    
    # Calculate metrics
    current_revenue = affected_orders['total_price'].sum()
    current_orders = len(affected_orders)
    
    # Estimate new metrics (assuming 20% increase in orders due to promotion)
    estimated_order_increase = 0.20
    estimated_new_orders = int(current_orders * (1 + estimated_order_increase))
    
    # Revenue with discount but more orders
    discounted_price = current_revenue * (1 - discount_percent / 100)
    estimated_revenue = discounted_price * (1 + estimated_order_increase)
    
    return {
        'current_orders': current_orders,
        'estimated_orders': estimated_new_orders,
        'current_revenue': current_revenue,
        'estimated_revenue': estimated_revenue,
        'revenue_change': estimated_revenue - current_revenue,
        'revenue_change_percent': ((estimated_revenue - current_revenue) / current_revenue * 100) if current_revenue > 0 else 0
    }

# Header
st.markdown('<div class="main-header">🍽️ Restaurant Promotion Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown("### Data-driven insights for smarter promotions and higher profits")

# Sidebar - Data Upload
with st.sidebar:
    st.header("📊 Data Upload")
    
    st.subheader("Orders Dataset")
    orders_file = st.file_uploader(
        "Upload Orders CSV",
        type=['csv'],
        help="Required columns: order_id, timestamp, items, total_price",
        key="orders"
    )
    
    st.subheader("Menu Dataset")
    menu_file = st.file_uploader(
        "Upload Menu CSV",
        type=['csv'],
        help="Required columns: item_name, price, category",
        key="menu"
    )
    
    st.markdown("---")
    
    # Sample data option
    if st.button("📥 Load Sample Data"):
        st.session_state.load_sample = True

# Load sample data if requested
if 'load_sample' in st.session_state and st.session_state.load_sample:
    # Create sample orders
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', '2024-01-31', freq='H')
    sample_orders = []
    
    items_pool = ['Burger', 'Pizza', 'Pasta', 'Salad', 'Fries', 'Coke', 'Coffee', 'Ice Cream']
    
    for i, dt in enumerate(dates):
        # More orders during lunch (12-14) and dinner (18-21)
        hour = dt.hour
        if 12 <= hour <= 14 or 18 <= hour <= 21:
            num_orders = np.random.randint(3, 8)
        else:
            num_orders = np.random.randint(0, 3)
        
        for j in range(num_orders):
            num_items = np.random.randint(1, 4)
            items = np.random.choice(items_pool, num_items, replace=False)
            price = sum(np.random.uniform(5, 15) for _ in items)
            
            sample_orders.append({
                'order_id': f'ORD{i}_{j}',
                'timestamp': dt,
                'items': ', '.join(items),
                'total_price': round(price, 2)
            })
    
    st.session_state.orders_data = pd.DataFrame(sample_orders)
    
    # Create sample menu
    sample_menu = pd.DataFrame({
        'item_name': ['Burger', 'Pizza', 'Pasta', 'Salad', 'Fries', 'Coke', 'Coffee', 'Ice Cream'],
        'price': [8.99, 12.99, 10.99, 6.99, 3.99, 2.49, 3.49, 4.99],
        'category': ['Main', 'Main', 'Main', 'Appetizer', 'Side', 'Beverage', 'Beverage', 'Dessert']
    })
    
    st.session_state.menu_data = sample_menu
    st.session_state.load_sample = False
    st.rerun()

# Process uploaded files
if orders_file is not None:
    try:
        orders_df = pd.read_csv(orders_file)
        is_valid, message = validate_orders_data(orders_df)
        
        if is_valid:
            st.session_state.orders_data = orders_df
            st.sidebar.success("✅ Orders data loaded successfully!")
        else:
            st.sidebar.error(f"❌ {message}")
    except Exception as e:
        st.sidebar.error(f"❌ Error loading orders: {str(e)}")

if menu_file is not None:
    try:
        menu_df = pd.read_csv(menu_file)
        is_valid, message = validate_menu_data(menu_df)
        
        if is_valid:
            st.session_state.menu_data = menu_df
            st.sidebar.success("✅ Menu data loaded successfully!")
        else:
            st.sidebar.error(f"❌ {message}")
    except Exception as e:
        st.sidebar.error(f"❌ Error loading menu: {str(e)}")

# Main Dashboard
if st.session_state.orders_data is not None and st.session_state.menu_data is not None:
    orders_df = st.session_state.orders_data.copy()
    menu_df = st.session_state.menu_data.copy()
    
    # Ensure timestamp is datetime
    orders_df['timestamp'] = pd.to_datetime(orders_df['timestamp'])
    
    # Overview Metrics
    st.markdown('<div class="sub-header">📈 Business Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", f"{len(orders_df):,}")
    
    with col2:
        total_revenue = orders_df['total_price'].sum()
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    
    with col3:
        avg_order = orders_df['total_price'].mean()
        st.metric("Avg Order Value", f"${avg_order:.2f}")
    
    with col4:
        st.metric("Menu Items", len(menu_df))
    
    # Analyze demand patterns
    hourly_demand, daily_demand = analyze_demand_patterns(orders_df)
    
    # Demand Analysis Section
    st.markdown('<div class="sub-header">📊 Demand Analysis</div>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Hourly Patterns", "Daily Patterns", "Revenue Breakdown"])
    
    with tab1:
        fig_hourly = go.Figure()
        
        fig_hourly.add_trace(go.Bar(
            x=hourly_demand['hour'],
            y=hourly_demand['order_count'],
            name='Orders',
            marker_color='#667eea',
            yaxis='y'
        ))
        
        fig_hourly.add_trace(go.Scatter(
            x=hourly_demand['hour'],
            y=hourly_demand['revenue'],
            name='Revenue',
            marker_color='#FF6B6B',
            yaxis='y2',
            mode='lines+markers'
        ))
        
        fig_hourly.update_layout(
            title='Hourly Order Volume and Revenue',
            xaxis=dict(title='Hour of Day'),
            yaxis=dict(title='Number of Orders', side='left'),
            yaxis2=dict(title='Revenue ($)', side='right', overlaying='y'),
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig_hourly, use_container_width=True)
    
    with tab2:
        # Reorder days
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_demand['day'] = pd.Categorical(daily_demand['day'], categories=day_order, ordered=True)
        daily_demand = daily_demand.sort_values('day')
        
        fig_daily = px.bar(
            daily_demand,
            x='day',
            y='order_count',
            title='Order Volume by Day of Week',
            color='revenue',
            color_continuous_scale='Viridis',
            labels={'order_count': 'Number of Orders', 'day': 'Day of Week', 'revenue': 'Revenue ($)'}
        )
        
        fig_daily.update_layout(height=400)
        st.plotly_chart(fig_daily, use_container_width=True)
    
    with tab3:
        # Revenue by hour heatmap
        orders_df['hour'] = orders_df['timestamp'].dt.hour
        orders_df['day_of_week'] = orders_df['timestamp'].dt.day_name()
        
        revenue_pivot = orders_df.pivot_table(
            values='total_price',
            index='day_of_week',
            columns='hour',
            aggfunc='sum',
            fill_value=0
        )
        
        # Reorder days
        revenue_pivot = revenue_pivot.reindex(day_order)
        
        fig_heatmap = px.imshow(
            revenue_pivot,
            labels=dict(x="Hour of Day", y="Day of Week", color="Revenue ($)"),
            title="Revenue Heatmap",
            color_continuous_scale='RdYlGn',
            aspect='auto'
        )
        
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Slow Hours Detection
    st.markdown('<div class="sub-header">⏰ Slow Hours & Promotion Opportunities</div>', unsafe_allow_html=True)
    
    slow_hours = identify_slow_hours(hourly_demand, threshold_percentile=30)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### 🔍 Identified Slow Hours")
        
        fig_slow = px.bar(
            slow_hours,
            x='hour',
            y='order_count',
            title='Low-Demand Time Periods',
            color='order_count',
            color_continuous_scale='Reds_r',
            labels={'hour': 'Hour of Day', 'order_count': 'Order Count'}
        )
        
        fig_slow.update_layout(height=350)
        st.plotly_chart(fig_slow, use_container_width=True)
    
    with col2:
        st.markdown("#### 💡 Recommended Discount Windows")
        
        for idx, row in slow_hours.head(5).iterrows():
            hour = int(row['hour'])
            orders = int(row['order_count'])
            revenue = row['revenue']
            
            st.markdown(f"""
            <div class="insight-card">
                <strong>🕐 {hour:02d}:00 - {hour+1:02d}:00</strong><br/>
                Current: {orders} orders, ${revenue:.2f} revenue<br/>
                <span style="color: #FF6B6B;">Recommended: 15-20% discount</span>
            </div>
            """, unsafe_allow_html=True)
    
    # Promotion Simulator
    st.markdown('<div class="sub-header">🎯 Promotion Simulator</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### Configure Promotion")
        
        start_hour = st.slider("Start Hour", 0, 23, 14, key="start_hour")
        end_hour = st.slider("End Hour", 0, 23, 17, key="end_hour")
        discount = st.slider("Discount %", 5, 50, 20, 5, key="discount")
        
        promotion_hours = list(range(start_hour, end_hour + 1))
    
    with col2:
        st.markdown("#### Projected Impact")
        
        simulation = simulate_promotion(orders_df, promotion_hours, discount)
        
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            st.metric(
                "Current Orders",
                f"{simulation['current_orders']:,}",
                delta=f"+{simulation['estimated_orders'] - simulation['current_orders']}"
            )
        
        with col_b:
            st.metric(
                "Current Revenue",
                f"${simulation['current_revenue']:,.2f}",
                delta=f"${simulation['revenue_change']:,.2f}"
            )
        
        with col_c:
            st.metric(
                "Revenue Change",
                f"{simulation['revenue_change_percent']:.1f}%",
                delta="Projected"
            )
        
        if simulation['revenue_change'] > 0:
            st.success(f"✅ This promotion could increase revenue by ${simulation['revenue_change']:,.2f}!")
        else:
            st.warning(f"⚠️ This promotion might decrease revenue by ${abs(simulation['revenue_change']):,.2f}")
    
    # Combo Suggestions
    st.markdown('<div class="sub-header">🍔🍟 Smart Combo Suggestions</div>', unsafe_allow_html=True)
    
    with st.spinner("Analyzing item purchase patterns..."):
        combo_df = generate_combo_suggestions(orders_df, menu_df, min_support=0.02, top_n=10)
    
    if not combo_df.empty:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Top Combo Opportunities")
            
            for idx, row in combo_df.iterrows():
                st.markdown(f"""
                <div class="insight-card">
                    <strong>{row['item1']} + {row['item2']}</strong><br/>
                    Ordered together {int(row['frequency'])} times ({row['support']*100:.1f}% of orders)<br/>
                    Regular: ${row['regular_price']:.2f} → Combo: <strong style="color: #FF6B6B;">${row['combo_price']:.2f}</strong> 
                    (Save ${row['savings']:.2f})
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("#### Combo Performance")
            
            fig_combo = px.bar(
                combo_df.head(5),
                y=['item1', 'item2'],
                x='frequency',
                title='Most Frequent Item Pairs',
                orientation='h',
                labels={'value': 'Item', 'frequency': 'Times Ordered Together'}
            )
            
            fig_combo.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_combo, use_container_width=True)
    else:
        st.info("Not enough data to generate combo suggestions. Need at least 2 items per order.")
    
    # Data Preview
    with st.expander("📋 View Data"):
        tab1, tab2 = st.tabs(["Orders Data", "Menu Data"])
        
        with tab1:
            st.dataframe(orders_df.head(100), use_container_width=True)
        
        with tab2:
            st.dataframe(menu_df, use_container_width=True)

else:
    # Welcome screen
    st.info("👈 Please upload your orders and menu datasets to begin analysis, or load sample data to explore features.")
    
    st.markdown("""
    ### 📋 Data Format Requirements
    
    **Orders Dataset (CSV):**
    - `order_id`: Unique identifier for each order
    - `timestamp`: Date and time of order (e.g., '2024-01-01 14:30:00')
    - `items`: Comma-separated list of items (e.g., 'Burger, Fries, Coke')
    - `total_price`: Total order amount (numeric)
    
    **Menu Dataset (CSV):**
    - `item_name`: Name of the menu item
    - `price`: Price of the item (numeric)
    - `category`: Item category (e.g., 'Main', 'Side', 'Beverage')
    
    ### 🎯 Features
    - **Demand Analysis**: Understand peak and slow hours
    - **Smart Promotions**: Get data-driven discount recommendations
    - **Promotion Simulator**: Test promotion strategies before implementing
    - **Combo Suggestions**: Discover profitable item combinations
    - **Visual Analytics**: Interactive charts and insights
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>Built with ❤️ using Streamlit | Restaurant Promotion Analytics Dashboard</div>",
    unsafe_allow_html=True
)
