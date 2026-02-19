"""
Regenerate Feature Wall with Better Spacing
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# Read feature importance data
print("Reading feature importance data...")

# Create sample feature importance data (you can replace with actual data)
features = {
    'distance': 388, 'user_days_since_registration': 315, 'rescue_price': 301,
    'time_until_pickup_start': 292, 'query_title_similarity': 278,
    'pickup_window_duration': 275, 'store_avg_rating': 258,
    'time_until_expiry': 255, 'original_price': 251, 'store_total_orders': 251,
    'user_total_orders': 228, 'discount_rate': 221, 'user_total_spend': 214,
    'listing_ctr': 214, 'user_days_since_last_order': 208,
    'dietary_match_count': 207, 'user_avg_order_value': 197,
    'listing_order_count': 186, 'listing_view_count': 181,
    'user_total_orders_2': 167, 'listing_click_count': 150,
    'qty_available': 150, 'user_days_since_last_order_2': 150,
    'day_of_week': 123, 'hour_of_day': 121, 'store_on_time_rate': 107,
    'store_completion_rate': 102, 'user_has_ordered_from_store': 98,
    'user_store_order_count': 77, 'user_store_type_order_count': 68,
    'within_radius': 62, 'page_home': 28, 'time_snack': 25,
    'user_favorite_store_Bakery': 18, 'user_favorite_store_Cafe': 18,
    'store_type_Coffee_Shop': 16, 'user_favorite_store_Coffee_Shop': 16,
    'user_favorite_store_Restaurant': 16, 'user_favorite_store_Supermarket': 15,
    'store_type_Restaurant': 8, 'time_dinner': 6,
    'store_type_Cafe': 3, 'page_search': 3,
    'user_favorite_store_Cafe_2': 2, 'store_type_Bakery': 2,
    'is_weekend': 1, 'time_lunch': 0, 'time_breakfast': 0,
    'query_dietary_match': 0
}

# Sort by importance
features_sorted = dict(sorted(features.items(), key=lambda x: x[1], reverse=True))

# Feature categories
feature_categories = {
    'User Features': ['user_days_since_registration', 'user_total_orders', 'user_total_spend',
                      'user_days_since_last_order', 'user_avg_order_value', 'user_total_orders_2',
                      'user_days_since_last_order_2', 'user_has_ordered_from_store',
                      'user_store_order_count', 'user_store_type_order_count',
                      'user_favorite_store_Bakery', 'user_favorite_store_Cafe',
                      'user_favorite_store_Coffee_Shop', 'user_favorite_store_Restaurant',
                      'user_favorite_store_Supermarket', 'user_favorite_store_Cafe_2'],

    'Item Features': ['rescue_price', 'original_price', 'discount_rate',
                      'qty_available', 'listing_ctr', 'listing_order_count',
                      'listing_view_count', 'listing_click_count'],

    'Store Features': ['store_avg_rating', 'store_total_orders', 'store_on_time_rate',
                       'store_completion_rate', 'store_type_Coffee_Shop',
                       'store_type_Restaurant', 'store_type_Cafe', 'store_type_Bakery'],

    'Context Features': ['distance', 'time_until_pickup_start', 'time_until_expiry',
                         'pickup_window_duration', 'day_of_week', 'hour_of_day',
                         'within_radius', 'time_snack', 'time_dinner', 'time_lunch',
                         'time_breakfast', 'is_weekend', 'page_home', 'page_search'],

    'Interaction Features': ['dietary_match_count'],

    'Search Features': ['query_title_similarity', 'query_dietary_match']
}

# Assign SOFT PASTEL colors to categories (what user actually wants!)
category_colors = {
    'User Features': '#b3d9ff',        # Soft blue
    'Item Features': '#ffb3ba',        # Soft pink/coral
    'Store Features': '#b3ffb3',       # Soft green
    'Context Features': '#ffd9b3',     # Soft orange/peach
    'Interaction Features': '#e6b3ff', # Soft purple
    'Search Features': '#b3f0e6'       # Soft teal/cyan
}

# Get category for each feature
def get_feature_category(feature_name):
    for category, feature_list in feature_categories.items():
        if feature_name in feature_list:
            return category
    return 'Other'

# Create figure with MORE HEIGHT and better spacing
fig, ax = plt.subplots(figsize=(20, 16))  # Increased height from 12 to 16
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# Title with more top margin
fig.suptitle('Complete Feature Set (48 Dimensions) - Ranked by Importance',
             fontsize=22, fontweight='bold', y=0.98)

# Create legend showing feature categories (CORRECT VERSION!)
legend_y = 94
legend_x_start = 5
legend_spacing = 15

for i, (category, color) in enumerate(category_colors.items()):
    legend_x = legend_x_start + i * legend_spacing

    # Legend box
    legend_box = FancyBboxPatch((legend_x, legend_y - 1), 2.5, 1.5,
                               boxstyle="round,pad=0.1",
                               facecolor=color, edgecolor='black',
                               linewidth=1, alpha=0.8)
    ax.add_patch(legend_box)

    # Legend text
    ax.text(legend_x + 3.5, legend_y - 0.25, category,
           fontsize=10, fontweight='bold', va='center')

# Layout features in grid with MORE VERTICAL SPACING
features_per_row = 8
card_width = 11
card_height = 3.5  # Increased from 3 to 3.5
horizontal_spacing = 1.2
vertical_spacing = 1.0  # Increased from 0.8 to 1.0

start_x = 2
start_y = 88  # Start lower to avoid legend

row = 0
col = 0

for i, (feature_name, importance) in enumerate(features_sorted.items()):
    # Calculate position
    x = start_x + col * (card_width + horizontal_spacing)
    y = start_y - row * (card_height + vertical_spacing)

    # Get color based on CATEGORY (not importance!)
    category = get_feature_category(feature_name)
    color = category_colors.get(category, '#d3d3d3')

    # Create feature card
    card = FancyBboxPatch((x, y - card_height), card_width, card_height,
                         boxstyle="round,pad=0.3",
                         facecolor=color, edgecolor='black',
                         linewidth=1.5, alpha=0.75)
    ax.add_patch(card)

    # Feature name (truncate if too long)
    display_name = feature_name
    if len(display_name) > 20:
        display_name = display_name[:17] + '...'

    # Add text with better positioning (darker text for pastel background)
    ax.text(x + card_width/2, y - card_height/2 + 0.5,
           display_name,
           ha='center', va='center',
           fontsize=9, fontweight='bold',
           color='#2c3e50')

    # Importance score (darker text for pastel background)
    ax.text(x + card_width/2, y - card_height/2 - 0.7,
           f'{int(importance)}',
           ha='center', va='center',
           fontsize=11, fontweight='bold',
           color='#34495e', family='monospace')

    # Add rank badge for top 10
    if i < 10:
        rank_circle = plt.Circle((x + card_width - 1, y - 0.8), 0.6,
                                color='gold', ec='black', linewidth=1.5, zorder=10)
        ax.add_patch(rank_circle)
        ax.text(x + card_width - 1, y - 0.8, f'{i+1}',
               ha='center', va='center',
               fontsize=9, fontweight='bold', zorder=11)

    # Move to next position
    col += 1
    if col >= features_per_row:
        col = 0
        row += 1

# Add footer note
ax.text(50, 1, 'Top 10 features are marked with gold badges | Higher importance score = Greater impact on predictions',
       ha='center', va='center', fontsize=10, style='italic', color='#7f8c8d')

plt.tight_layout()
plt.savefig('Presentation_Materials/all_features_compact.png', dpi=300, bbox_inches='tight')
print("[OK] Regenerated: all_features_compact.png with better spacing")
plt.close()

print("\n✅ Feature wall regenerated successfully!")
print("📏 New dimensions: 20x16 inches (increased height)")
print("📐 Better vertical spacing: 1.0 units between rows")
print("🎨 Card height increased: 3.5 units (from 3.0)")
