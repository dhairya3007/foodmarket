# Configuration File for Restaurant Promotion Analytics Dashboard
# Modify these values to customize the analysis parameters

# ===== SLOW HOUR DETECTION =====
# What percentile of hourly order volume to consider as "slow"
# Lower value = stricter (fewer hours marked as slow)
# Higher value = more lenient (more hours marked as slow)
# Default: 30 (bottom 30% of hours)
SLOW_HOUR_PERCENTILE = 30

# ===== COMBO SUGGESTIONS =====
# Minimum support: What % of orders must contain an item pair to suggest it
# Lower value = more combo suggestions (may be less meaningful)
# Higher value = fewer combo suggestions (only very popular pairs)
# Default: 0.02 (2% of orders)
COMBO_MIN_SUPPORT = 0.02

# How many top combo suggestions to display
# Default: 10
COMBO_TOP_N = 10

# Combo discount rate (as a decimal)
# Default: 0.15 (15% discount on combos)
COMBO_DISCOUNT_RATE = 0.15

# ===== PROMOTION SIMULATOR =====
# Estimated order increase during promotion period (as a decimal)
# This is how much you expect orders to increase with a promotion
# Default: 0.20 (20% increase in orders)
PROMOTION_ORDER_INCREASE = 0.20

# ===== RECOMMENDATIONS =====
# Recommended discount range for slow hours
# Default: 15-20%
SLOW_HOUR_DISCOUNT_MIN = 15
SLOW_HOUR_DISCOUNT_MAX = 20

# ===== VISUALIZATION =====
# Color scheme for charts (Plotly color scales)
# Options: 'Viridis', 'RdYlGn', 'Blues', 'Reds', 'Greens', 'Purples'
DAILY_PATTERN_COLOR_SCALE = 'Viridis'
REVENUE_HEATMAP_COLOR_SCALE = 'RdYlGn'
SLOW_HOURS_COLOR_SCALE = 'Reds_r'

# ===== DATA VALIDATION =====
# Whether to require all expected columns to be present
# If False, will try to work with missing optional columns
STRICT_VALIDATION = True

# ===== NOTES =====
# After modifying this file:
# 1. Save the changes
# 2. Restart the Streamlit application
# 3. The new settings will take effect
#
# To use these settings in app.py, add at the top:
# import config
# Then replace hardcoded values with config.VARIABLE_NAME
