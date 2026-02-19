"""
Create Complete Presentation Visualizations - English Version
All text in English, optimized layouts and arrows
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.patches import Rectangle, Polygon
import os

# Set English font and style
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# Create output directory
output_dir = "Presentation_Materials"
os.makedirs(output_dir, exist_ok=True)

# Read data
print("Reading data...")
df = pd.read_csv('data/trainData/train_data_combined_2000.csv')

print(f"Dataset shape: {df.shape}")
print(f"Number of columns: {len(df.columns)}")

# ============================================================================
# 1. Dataset Overview - 4 Quadrant Layout
# ============================================================================
def create_dataset_overview():
    """Create dataset overview with 4 key visualizations"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Food Rescue Hub Dataset Overview', fontsize=20, fontweight='bold', y=0.98)

    # 1.1 Dataset Scale Statistics
    ax1 = axes[0, 0]
    stats = {
        'Total Samples': len(df),
        'Feature Dimensions': len(df.columns) - 3,  # Exclude label columns
        'Unique Users': df['user_id'].nunique(),
        'Product Listings': df['listing_id'].nunique(),
        'Partner Stores': df['store_id'].nunique()
    }

    bars = ax1.barh(list(stats.keys()), list(stats.values()),
                    color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6'])
    ax1.set_xlabel('Count', fontsize=12, fontweight='bold')
    ax1.set_title('Dataset Scale Statistics', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(axis='x', alpha=0.3)

    # Add value labels
    for bar, value in zip(bars, stats.values()):
        ax1.text(value, bar.get_y() + bar.get_height()/2,
                f' {value:,}', va='center', fontsize=11, fontweight='bold')

    # 1.2 Label Distribution (Conversion Funnel)
    ax2 = axes[0, 1]
    label_stats = {
        'Viewed': df['viewed'].sum(),
        'Clicked': df['clicked'].sum(),
        'Purchased': df['purchased'].sum()
    }

    colors = ['#3498db', '#2ecc71', '#e74c3c']
    wedges, texts, autotexts = ax2.pie(label_stats.values(), labels=label_stats.keys(),
                                        autopct='%1.1f%%', startangle=90, colors=colors,
                                        textprops={'fontsize': 12, 'fontweight': 'bold'})

    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(11)
        autotext.set_fontweight('bold')

    ax2.set_title('User Behavior Label Distribution', fontsize=14, fontweight='bold', pad=15)

    # Add legend with counts
    legend_labels = [f'{k}: {v:,} ({v/len(df)*100:.1f}%)'
                    for k, v in label_stats.items()]
    ax2.legend(legend_labels, loc='best', fontsize=10)

    # 1.3 Price and Distance Distribution
    ax3 = axes[1, 0]

    # Create dual Y-axis
    ax3_twin = ax3.twinx()

    # Price distribution (bars)
    price_bins = [0, 5, 10, 15, 20, 30, 50]
    price_labels = ['$0-5', '$5-10', '$10-15', '$15-20', '$20-30', '$30+']
    df['price_range'] = pd.cut(df['rescue_price'], bins=price_bins, labels=price_labels)
    price_counts = df['price_range'].value_counts().sort_index()

    bars = ax3.bar(range(len(price_counts)), price_counts.values,
                   color='#3498db', alpha=0.7, label='Price Distribution')
    ax3.set_xticks(range(len(price_counts)))
    ax3.set_xticklabels(price_counts.index, rotation=0)
    ax3.set_ylabel('Number of Items', fontsize=11, fontweight='bold', color='#3498db')
    ax3.tick_params(axis='y', labelcolor='#3498db')

    # Distance distribution (line)
    distance_bins = [0, 2, 5, 10, 20, 100]
    distance_labels = ['<2km', '2-5km', '5-10km', '10-20km', '>20km']
    df['distance_range'] = pd.cut(df['distance'], bins=distance_bins, labels=distance_labels)
    distance_counts = df['distance_range'].value_counts().sort_index()

    line = ax3_twin.plot(range(len(distance_counts)), distance_counts.values,
                        color='#e74c3c', marker='o', linewidth=2.5, markersize=8,
                        label='Distance Distribution')
    ax3_twin.set_ylabel('Number of Interactions', fontsize=11, fontweight='bold', color='#e74c3c')
    ax3_twin.tick_params(axis='y', labelcolor='#e74c3c')

    ax3.set_xlabel('Price Range / Distance Range', fontsize=11, fontweight='bold')
    ax3.set_title('Price & Distance Distribution', fontsize=14, fontweight='bold', pad=15)
    ax3.grid(alpha=0.3)

    # Add legend
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=10)

    # 1.4 Store Type Distribution with CTR
    ax4 = axes[1, 1]
    store_type_counts = df['store_type'].value_counts()

    # Calculate click-through rate
    store_click_rates = df.groupby('store_type')['clicked'].mean() * 100

    x = range(len(store_type_counts))
    bars = ax4.bar(x, store_type_counts.values, color='#2ecc71', alpha=0.7)
    ax4.set_xticks(x)
    ax4.set_xticklabels(store_type_counts.index, rotation=45, ha='right')
    ax4.set_ylabel('Number of Stores', fontsize=11, fontweight='bold')
    ax4.set_title('Store Type Distribution & Click-Through Rate', fontsize=14, fontweight='bold', pad=15)
    ax4.grid(axis='y', alpha=0.3)

    # Add CTR labels
    for i, (bar, store_type) in enumerate(zip(bars, store_type_counts.index)):
        click_rate = store_click_rates[store_type]
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                f'{click_rate:.1f}%\nCTR',
                ha='center', va='bottom', fontsize=9, fontweight='bold', color='#e74c3c')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/01_dataset_overview.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 01_dataset_overview.png")
    plt.close()


# ============================================================================
# 2. User Behavior Analysis
# ============================================================================
def create_user_behavior_analysis():
    """Create user behavior deep dive analysis"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('User Behavior Deep Dive Analysis', fontsize=20, fontweight='bold', y=0.98)

    # 2.1 User Activity Segmentation
    ax1 = axes[0, 0]
    order_bins = [0, 1, 5, 10, 20, 100]
    order_labels = ['New Users\n(0 orders)', '1-4\norders', '5-9\norders', '10-19\norders', '20+\norders']
    df['user_activity'] = pd.cut(df['user_total_orders'], bins=order_bins, labels=order_labels)
    activity_counts = df['user_activity'].value_counts().sort_index()

    colors_gradient = ['#e74c3c', '#f39c12', '#f1c40f', '#2ecc71', '#27ae60']
    bars = ax1.bar(range(len(activity_counts)), activity_counts.values, color=colors_gradient)
    ax1.set_xticks(range(len(activity_counts)))
    ax1.set_xticklabels(activity_counts.index, fontsize=10)
    ax1.set_ylabel('Number of Users', fontsize=12, fontweight='bold')
    ax1.set_title('User Activity Segmentation', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, height,
                f'{int(height):,}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # 2.2 Time Period Distribution
    ax2 = axes[0, 1]
    time_period_counts = df['time_period'].value_counts()
    time_order = ['breakfast', 'lunch', 'snack', 'dinner']
    time_period_counts = time_period_counts.reindex(time_order)

    colors_time = ['#f39c12', '#3498db', '#e67e22', '#9b59b6']
    bars = ax2.bar(range(len(time_period_counts)), time_period_counts.values, color=colors_time)
    ax2.set_xticks(range(len(time_period_counts)))
    ax2.set_xticklabels(['Breakfast', 'Lunch', 'Snack', 'Dinner'], fontsize=11)
    ax2.set_ylabel('Number of Views', fontsize=12, fontweight='bold')
    ax2.set_title('User Browsing by Time Period', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, height,
                f'{int(height):,}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # 2.3 Weekday vs Weekend Behavior
    ax3 = axes[1, 0]
    weekend_data = df.groupby('is_weekend').agg({
        'viewed': 'sum',
        'clicked': 'sum',
        'purchased': 'sum'
    })

    x = np.arange(2)
    width = 0.25

    bars1 = ax3.bar(x - width, weekend_data['viewed'], width, label='Viewed', color='#3498db')
    bars2 = ax3.bar(x, weekend_data['clicked'], width, label='Clicked', color='#2ecc71')
    bars3 = ax3.bar(x + width, weekend_data['purchased'], width, label='Purchased', color='#e74c3c')

    ax3.set_xticks(x)
    ax3.set_xticklabels(['Weekday', 'Weekend'], fontsize=12)
    ax3.set_ylabel('Behavior Count', fontsize=12, fontweight='bold')
    ax3.set_title('Weekday vs Weekend User Behavior', fontsize=14, fontweight='bold', pad=15)
    ax3.legend(fontsize=11)
    ax3.grid(axis='y', alpha=0.3)

    # 2.4 Distance Impact on Conversion Rate
    ax4 = axes[1, 1]
    distance_ranges = df['distance_range'].value_counts().sort_index()

    conversion_by_distance = df.groupby('distance_range').agg({
        'viewed': 'sum',
        'clicked': lambda x: (x.sum() / len(x)) * 100,
        'purchased': lambda x: (x.sum() / len(x)) * 100
    })

    x = range(len(conversion_by_distance))
    width = 0.35

    bars1 = ax4.bar([i - width/2 for i in x], conversion_by_distance['clicked'],
                    width, label='Click Rate', color='#2ecc71', alpha=0.8)
    bars2 = ax4.bar([i + width/2 for i in x], conversion_by_distance['purchased'],
                    width, label='Purchase Rate', color='#e74c3c', alpha=0.8)

    ax4.set_xticks(x)
    ax4.set_xticklabels(conversion_by_distance.index, fontsize=10)
    ax4.set_ylabel('Conversion Rate (%)', fontsize=12, fontweight='bold')
    ax4.set_xlabel('Distance Range', fontsize=12, fontweight='bold')
    ax4.set_title('Distance Impact on Conversion Rate', fontsize=14, fontweight='bold', pad=15)
    ax4.legend(fontsize=11)
    ax4.grid(axis='y', alpha=0.3)

    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2, height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/02_user_behavior_analysis.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 02_user_behavior_analysis.png")
    plt.close()


# ============================================================================
# 3. Model Architecture Diagram - OPTIMIZED
# ============================================================================
def create_model_architecture_diagram():
    """Create optimized model architecture flow diagram"""
    fig, ax = plt.subplots(figsize=(18, 11))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Title
    ax.text(50, 96, 'Food Rescue Hub Recommendation System Architecture',
            ha='center', va='top', fontsize=24, fontweight='bold')

    # Color scheme
    color_input = '#3498db'
    color_feature = '#2ecc71'
    color_model = '#e74c3c'
    color_output = '#f39c12'
    color_business = '#9b59b6'

    # ============ Layer 1: Input Features ============
    y_input = 80

    # User Features
    user_box = FancyBboxPatch((3, y_input-6), 18, 6,
                             boxstyle="round,pad=0.5",
                             facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.85)
    ax.add_patch(user_box)
    ax.text(12, y_input-3, 'User Features\n(10 dimensions)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Item Features
    item_box = FancyBboxPatch((27, y_input-6), 18, 6,
                             boxstyle="round,pad=0.5",
                             facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.85)
    ax.add_patch(item_box)
    ax.text(36, y_input-3, 'Item Features\n(8 dimensions)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Store Features
    store_box = FancyBboxPatch((51, y_input-6), 18, 6,
                              boxstyle="round,pad=0.5",
                              facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.85)
    ax.add_patch(store_box)
    ax.text(60, y_input-3, 'Store Features\n(9 dimensions)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Context Features
    context_box = FancyBboxPatch((75, y_input-6), 18, 6,
                                boxstyle="round,pad=0.5",
                                facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.85)
    ax.add_patch(context_box)
    ax.text(84, y_input-3, 'Context Features\n(14 dimensions)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # ============ Arrows: Input → Feature Engineering ============
    y_feature = 60
    for x_pos in [12, 36, 60, 84]:
        arrow = FancyArrowPatch((x_pos, y_input-6), (50, y_feature+8),
                               arrowstyle='-|>', mutation_scale=30, linewidth=3,
                               color='#2c3e50', alpha=0.8, zorder=5)
        ax.add_patch(arrow)

    # ============ Layer 2: Feature Engineering ============
    feature_box = FancyBboxPatch((15, y_feature-8), 70, 8,
                                boxstyle="round,pad=0.8",
                                facecolor=color_feature, edgecolor='black',
                                linewidth=2.5, alpha=0.9)
    ax.add_patch(feature_box)
    ax.text(50, y_feature-2.5, 'Feature Engineering Layer (48 Dimensions)',
            ha='center', va='center', fontsize=14, fontweight='bold', color='white')
    ax.text(50, y_feature-5.5, 'User + Item + Store + Context + Interaction + Search',
            ha='center', va='center', fontsize=10, color='white', style='italic')

    # ============ Arrow: Feature Engineering → Model ============
    y_model = 38
    arrow = FancyArrowPatch((50, y_feature-8), (50, y_model+10),
                           arrowstyle='-|>', mutation_scale=35, linewidth=4,
                           color='#2c3e50', alpha=0.85, zorder=5)
    ax.add_patch(arrow)

    # ============ Layer 3: LightGBM Model ============
    model_box = FancyBboxPatch((20, y_model-10), 60, 10,
                              boxstyle="round,pad=0.8",
                              facecolor=color_model, edgecolor='black',
                              linewidth=3, alpha=0.9)
    ax.add_patch(model_box)
    ax.text(50, y_model-2.5, 'LightGBM Ensemble Model',
            ha='center', va='center', fontsize=16, fontweight='bold', color='white')
    ax.text(50, y_model-5, '248 Decision Trees | Max Depth=3 | Learning Rate=0.026',
            ha='center', va='center', fontsize=11, color='white')
    ax.text(50, y_model-7.5, 'Sequential Training + Error Correction + Gradient Boosting',
            ha='center', va='center', fontsize=10, color='white', style='italic')

    # ============ Arrow: Model → Output ============
    y_output = 18
    arrow = FancyArrowPatch((50, y_model-10), (50, y_output+7),
                           arrowstyle='-|>', mutation_scale=35, linewidth=4,
                           color='#2c3e50', alpha=0.85, zorder=5)
    ax.add_patch(arrow)

    # ============ Layer 4: Prediction Output ============
    output_box = FancyBboxPatch((25, y_output-7), 50, 7,
                               boxstyle="round,pad=0.8",
                               facecolor=color_output, edgecolor='black',
                               linewidth=2.5, alpha=0.9)
    ax.add_patch(output_box)
    ax.text(50, y_output-2, 'Click Probability Prediction',
            ha='center', va='center', fontsize=14, fontweight='bold', color='white')
    ax.text(50, y_output-5, 'P(click) ∈ [0, 1]',
            ha='center', va='center', fontsize=12, color='white', family='monospace')

    # ============ Layer 5: Business Applications ============
    y_business = 5

    # Personalized Ranking
    ranking_box = FancyBboxPatch((5, y_business-2.5), 25, 2.5,
                                boxstyle="round,pad=0.3",
                                facecolor=color_business, edgecolor='black', linewidth=1.5, alpha=0.85)
    ax.add_patch(ranking_box)
    ax.text(17.5, y_business-1.25, 'Personalized Ranking', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Smart Filtering
    filter_box = FancyBboxPatch((35, y_business-2.5), 25, 2.5,
                               boxstyle="round,pad=0.3",
                               facecolor=color_business, edgecolor='black', linewidth=1.5, alpha=0.85)
    ax.add_patch(filter_box)
    ax.text(47.5, y_business-1.25, 'Smart Filtering', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Precise Push
    push_box = FancyBboxPatch((65, y_business-2.5), 25, 2.5,
                             boxstyle="round,pad=0.3",
                             facecolor=color_business, edgecolor='black', linewidth=1.5, alpha=0.85)
    ax.add_patch(push_box)
    ax.text(77.5, y_business-1.25, 'Precise Push Notifications', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # Arrows: Output → Business Applications
    for x_pos in [17.5, 47.5, 77.5]:
        arrow = FancyArrowPatch((50, y_output-7), (x_pos, y_business),
                               arrowstyle='-|>', mutation_scale=25, linewidth=2.5,
                               color='#2c3e50', alpha=0.7, zorder=5)
        ax.add_patch(arrow)

    # ============ Side Annotations ============
    # Left: Core Metrics
    metrics_text = """Core Metrics
━━━━━━━━━━━━
AUC:      0.80
Recall:   81%
Precision: 77%
Hit@10:   96%"""
    ax.text(4, 38, metrics_text, fontsize=10, verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#ecf0f1',
                     edgecolor='#2c3e50', linewidth=2, alpha=0.95),
            family='monospace', fontweight='bold')

    # Right: Training Info
    training_text = """Training Config
━━━━━━━━━━━━━━
Samples: 10K
Features: 48D
Optimizer: Optuna
Trials: 50"""
    ax.text(96, 38, training_text, fontsize=10, verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#ecf0f1',
                     edgecolor='#2c3e50', linewidth=2, alpha=0.95),
            family='monospace', fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/03_model_architecture_diagram.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 03_model_architecture_diagram.png")
    plt.close()


# ============================================================================
# 4. Data Quality Assessment
# ============================================================================
def create_data_quality_assessment():
    """Create data quality assessment visualizations"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Data Quality Assessment', fontsize=20, fontweight='bold', y=0.98)

    # 4.1 Feature Completeness
    ax1 = axes[0, 0]
    missing_counts = df.isnull().sum()
    completeness = (1 - missing_counts / len(df)) * 100

    # Only show numeric features
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    completeness_numeric = completeness[numeric_cols].head(15)

    bars = ax1.barh(range(len(completeness_numeric)), completeness_numeric.values, color='#2ecc71')
    ax1.set_yticks(range(len(completeness_numeric)))
    ax1.set_yticklabels(completeness_numeric.index, fontsize=9)
    ax1.set_xlabel('Completeness (%)', fontsize=12, fontweight='bold')
    ax1.set_title('Feature Completeness Analysis (Top 15)', fontsize=14, fontweight='bold', pad=15)
    ax1.set_xlim(0, 105)
    ax1.grid(axis='x', alpha=0.3)

    for bar, value in zip(bars, completeness_numeric.values):
        ax1.text(value + 1, bar.get_y() + bar.get_height()/2,
                f'{value:.1f}%', va='center', fontsize=9, fontweight='bold')

    # 4.2 Label Balance
    ax2 = axes[0, 1]
    label_balance = {
        'Viewed': df['viewed'].mean() * 100,
        'Clicked': df['clicked'].mean() * 100,
        'Purchased': df['purchased'].mean() * 100
    }

    bars = ax2.bar(range(len(label_balance)), label_balance.values(),
                   color=['#3498db', '#2ecc71', '#e74c3c'])
    ax2.set_xticks(range(len(label_balance)))
    ax2.set_xticklabels(label_balance.keys(), fontsize=12)
    ax2.set_ylabel('Positive Sample Ratio (%)', fontsize=12, fontweight='bold')
    ax2.set_title('Label Balance', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(axis='y', alpha=0.3)

    for bar, (key, value) in zip(bars, label_balance.items()):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                f'{value:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

    # Add ideal balance line
    ax2.axhline(y=50, color='red', linestyle='--', linewidth=2, alpha=0.5, label='Ideal Balance (50%)')
    ax2.legend(fontsize=10)

    # 4.3 Key Feature Distributions (Boxplot)
    ax3 = axes[1, 0]
    key_features = ['distance', 'rescue_price', 'discount_rate', 'store_avg_rating']
    feature_labels = ['Distance\n(km)', 'Price\n($)', 'Discount\nRate', 'Store\nRating']

    positions = range(len(key_features))
    bp = ax3.boxplot([df[feat].dropna() for feat in key_features],
                      positions=positions, widths=0.6,
                      patch_artist=True, showmeans=True)

    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax3.set_xticks(positions)
    ax3.set_xticklabels(feature_labels, fontsize=11)
    ax3.set_ylabel('Value Range', fontsize=12, fontweight='bold')
    ax3.set_title('Key Feature Distributions (Boxplot)', fontsize=14, fontweight='bold', pad=15)
    ax3.grid(axis='y', alpha=0.3)

    # 4.4 Sample Distribution by Day of Week
    ax4 = axes[1, 1]
    day_counts = df['day_of_week'].value_counts().sort_index()
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    # Ensure all 7 days are included
    all_days = pd.Series(0, index=range(7))
    all_days.update(day_counts)
    day_counts = all_days

    bars = ax4.bar(range(len(day_counts)), day_counts.values,
                   color=['#3498db' if i < 5 else '#e74c3c' for i in range(7)])
    ax4.set_xticks(range(len(day_counts)))
    ax4.set_xticklabels(days, fontsize=11)
    ax4.set_ylabel('Number of Samples', fontsize=12, fontweight='bold')
    ax4.set_title('Sample Distribution by Day of Week', fontsize=14, fontweight='bold', pad=15)
    ax4.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax4.text(bar.get_x() + bar.get_width()/2, height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/04_data_quality_assessment.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 04_data_quality_assessment.png")
    plt.close()


# ============================================================================
# Main Function
# ============================================================================
def main():
    print("=" * 70)
    print("Starting presentation visualization generation (English)...")
    print("=" * 70)

    create_dataset_overview()
    create_user_behavior_analysis()
    create_model_architecture_diagram()
    create_data_quality_assessment()

    print("\n" + "=" * 70)
    print("[SUCCESS] All visualizations generated!")
    print(f"Output directory: {output_dir}/")
    print("=" * 70)

    # List all generated files
    import glob
    files = glob.glob(f'{output_dir}/*.png')
    print("\nGenerated files:")
    for i, file in enumerate(sorted(files), 1):
        if os.path.basename(file).startswith(('01_', '02_', '03_', '04_')):
            print(f"  {i}. {os.path.basename(file)}")


if __name__ == "__main__":
    main()
