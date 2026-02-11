# 🍽️ Restaurant Promotion Analytics Dashboard

A comprehensive Streamlit-based dashboard for analyzing restaurant order patterns and generating data-driven promotion strategies.

## Features

### 📊 Demand Analysis
- **Hourly Patterns**: Visualize order volume and revenue by hour
- **Daily Patterns**: Track performance across days of the week
- **Revenue Heatmap**: Identify peak and slow periods at a glance

### ⏰ Slow Hour Detection
- Automatically identifies low-demand time periods
- Provides targeted discount recommendations
- Suggests optimal promotion windows

### 🎯 Promotion Simulator
- Test different discount strategies before implementation
- Configure promotion time windows and discount percentages
- Get projected impact on orders and revenue
- Estimates assume 20% order increase during promotional hours

### 🍔 Smart Combo Suggestions
- Analyzes item co-occurrence patterns
- Identifies frequently ordered item pairs
- Calculates optimal combo pricing (15% discount)
- Shows potential savings for customers

### 💰 Profitability Analysis (when using cost tracking)
- **Profit Margin by Item**: Visual breakdown of margins across menu
- **Profit Per Item**: Dollar profit for each item sold
- **Category Profitability**: Compare margins across different categories
- **Key Insights**: Highlight highest/lowest margin items
- **Cost vs. Selling Price**: Track pricing strategy effectiveness

### 📈 Visual Analytics
- Interactive charts using Plotly
- Real-time dashboard updates
- Mobile-responsive design
- Professional business dashboard layout

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   streamlit run app.py
   ```

3. **Access the dashboard:**
   - The app will open automatically in your browser
   - Default URL: `http://localhost:8501`

## Usage

### Option 1: Load Sample Data
1. Click "📥 Load Sample Data" in the sidebar
2. Explore all features with pre-loaded restaurant data

### Option 2: Upload Your Own Data
1. Prepare your CSV files according to the format below
2. Upload orders CSV
3. Upload menu CSV
4. Dashboard will update automatically

## Data Format

### Orders Dataset (CSV)
Required columns:
- `order_id`: Unique identifier for each order (e.g., "ORD001")
- `timestamp`: Date and time of order (format: "YYYY-MM-DD HH:MM:SS")
- `items`: Comma-separated list of items (e.g., "Burger, Fries, Coke")
- `total_price`: Total order amount (numeric, e.g., 15.47)

Example:
```csv
order_id,timestamp,items,total_price
ORD001,2024-01-15 12:30:00,"Burger, Fries, Coke",15.47
ORD002,2024-01-15 13:00:00,"Pizza, Salad",19.98
```

### Menu Dataset (CSV)

The dashboard supports **two menu formats**:

**Format 1: With Cost Tracking (Recommended)**
```csv
item_name,original_price,selling_price,category
Burger,5.50,8.99,Main
Fries,1.50,3.99,Side
Coke,0.80,2.49,Beverage
```

This format enables:
- Profit margin analysis
- Cost tracking
- ROI insights
- Category profitability comparison

**Format 2: Simple (Basic functionality)**
```csv
item_name,price,category
Burger,8.99,Main
Fries,3.99,Side
```

Required columns:
- Format 1: `item_name`, `original_price`, `selling_price`, `category`
- Format 2: `item_name`, `price`, `category`

## Sample Data

Sample datasets are included:
- `sample_orders.csv`: 100 orders with realistic patterns
- `sample_menu.csv`: 8 menu items across different categories

## Dashboard Sections

### 1. Business Overview
- Total orders, revenue, average order value
- Quick snapshot of business performance

### 2. Demand Analysis
- **Hourly Patterns**: Order volume and revenue by hour
- **Daily Patterns**: Performance by day of week
- **Revenue Breakdown**: Heatmap showing revenue by hour and day

### 3. Slow Hours & Promotion Opportunities
- Identifies bottom 30% of hours by order volume
- Recommends 15-20% discounts for slow periods
- Visual representation of low-demand periods

### 4. Promotion Simulator
- Configure start/end hours for promotion
- Set discount percentage (5-50%)
- View projected impact on orders and revenue
- Assumes 20% increase in orders during promotion

### 5. Smart Combo Suggestions
- Shows top 10 item pairs frequently ordered together
- Displays regular price vs. combo price (15% discount)
- Includes frequency and support metrics

### 6. Profitability Analysis (when using Format 1 menu data)
- **Profit Margin Charts**: Visual comparison of margins
- **Profit Per Item**: Dollar profitability breakdown
- **Key Insights Cards**: Highlights best and worst performing items
- **Category Analysis**: Compare profitability across categories
- Enables data-driven pricing decisions

## Technical Details

### Technologies Used
- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computations
- **Plotly**: Interactive visualizations

### Analysis Algorithms

**Slow Hour Detection:**
- Calculates 30th percentile of hourly order volume
- Hours below threshold flagged as slow periods

**Combo Suggestions:**
- Uses association analysis on item pairs
- Minimum support threshold: 2% of orders
- Ranks by frequency of co-occurrence

**Promotion Simulation:**
- Assumes 20% increase in order volume with promotion
- Applies discount to affected hours
- Calculates net revenue impact

## Customization

### Adjust Slow Hour Threshold
In `app.py`, modify the `identify_slow_hours` function:
```python
slow_hours = identify_slow_hours(hourly_demand, threshold_percentile=30)
# Change 30 to desired percentile (e.g., 25 for stricter, 40 for more lenient)
```

### Modify Combo Discount Rate
In `app.py`, modify the `generate_combo_suggestions` function:
```python
suggested_combo_price = regular_price * 0.85  # 15% discount
# Change 0.85 to desired rate (e.g., 0.80 for 20% discount)
```

### Adjust Promotion Impact Estimate
In `app.py`, modify the `simulate_promotion` function:
```python
estimated_order_increase = 0.20  # 20% increase
# Change to your estimated impact (e.g., 0.25 for 25% increase)
```

## Tips for Best Results

1. **Data Quality**: Ensure timestamps are accurate and consistent
2. **Data Volume**: More data = better insights (minimum 1 week recommended)
3. **Item Names**: Keep consistent spelling in orders and menu datasets
4. **Categories**: Use consistent category names for better analysis

## Troubleshooting

### CSV Upload Errors
- Ensure column names exactly match requirements
- Check timestamp format: "YYYY-MM-DD HH:MM:SS"
- Verify numeric columns don't contain text

### No Combo Suggestions
- Need orders with 2+ items
- Increase data volume
- Lower minimum support threshold in code

### Chart Not Displaying
- Check browser console for errors
- Ensure Plotly is installed correctly
- Try refreshing the page

## Future Enhancements

Potential features for expansion:
- Customer segmentation analysis
- Seasonal trend detection
- Inventory optimization
- A/B testing framework
- Real-time order integration
- Email/SMS promotion campaigns

## License

This project is open source and available for personal and commercial use.

## Support

For questions or issues, please check:
1. Data format requirements
2. Sample data files for reference
3. Console error messages

## Author

Built with ❤️ using Streamlit for restaurant owners who want to make data-driven decisions.

---

**Version**: 1.0.0  
**Last Updated**: February 2024
