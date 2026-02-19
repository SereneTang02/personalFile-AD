"""
Create NEW System Architecture Diagram - Focus on LightGBM & Training Strategy
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np

fig, ax = plt.subplots(figsize=(20, 16))
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# Title
ax.text(50, 97, 'LightGBM-Based Recommendation System',
        ha='center', va='top', fontsize=28, fontweight='bold', family='Arial')
ax.text(50, 94, 'Model Architecture & Training Strategy',
        ha='center', va='top', fontsize=18, color='#7f8c8d', style='italic', family='Arial')

# Colors
color_input = '#3498db'
color_feature = '#2ecc71'
color_model = '#e74c3c'
color_strategy = '#f39c12'
color_output = '#9b59b6'

# ============ Top: Input (Simplified) ============
y_input = 88

# Input box (combined)
input_box = FancyBboxPatch((10, y_input-4), 30, 4,
                          boxstyle="round,pad=0.3",
                          facecolor=color_input, edgecolor='#2D5F8D',
                          linewidth=2, alpha=0.85)
ax.add_patch(input_box)
ax.text(25, y_input-2, 'Raw Data Input',
        ha='center', va='center', fontsize=15, fontweight='bold', color='white')
ax.text(25, y_input-3.2, '10K samples\nUser + Item + Store + Context',
        ha='center', va='center', fontsize=10, color='white', style='italic')

# Feature Engineering (Simplified)
feature_box = FancyBboxPatch((48, y_input-4), 32, 4,
                            boxstyle="round,pad=0.3",
                            facecolor=color_feature, edgecolor='#3D8B3D',
                            linewidth=2, alpha=0.85)
ax.add_patch(feature_box)
ax.text(64, y_input-2, 'Feature Engineering',
        ha='center', va='center', fontsize=15, fontweight='bold', color='white')
ax.text(64, y_input-3.2, '48-dimensional feature space\n6 categories: User, Item, Store, Context, Interaction, Search',
        ha='center', va='center', fontsize=9, color='white', style='italic')

# Arrow
arrow = FancyArrowPatch((40, y_input-2), (48, y_input-2),
                       arrowstyle='-|>', mutation_scale=25, linewidth=2.5,
                       color='#2c3e50', alpha=0.7)
ax.add_patch(arrow)

# ============ Main: LightGBM Model (LARGE & CENTERED) ============
y_model = 58
model_width = 70
model_height = 22

# Arrow from features to model
arrow = FancyArrowPatch((64, y_input-4), (50, y_model+model_height),
                       arrowstyle='-|>', mutation_scale=30, linewidth=3.5,
                       color='#2c3e50', alpha=0.8)
ax.add_patch(arrow)

# Main model box (LARGE)
model_box = FancyBboxPatch((15, y_model-model_height), model_width, model_height,
                          boxstyle="round,pad=0.8",
                          facecolor=color_model, edgecolor='#C93A3A',
                          linewidth=4, alpha=0.95)
ax.add_patch(model_box)

# Model title
ax.text(50, y_model-2, 'LightGBM Ensemble Model',
        ha='center', va='center', fontsize=22, fontweight='bold', color='white')

# Model details - Left side
left_x = 22
ax.text(left_x, y_model-7, 'Model Configuration:',
        ha='left', va='top', fontsize=13, fontweight='bold', color='white')
details_left = [
    '• 248 Decision Trees',
    '• Max Depth: 3 levels',
    '• Learning Rate: 0.026',
    '• L1 Regularization: 0.06',
    '• L2 Regularization: 0.44'
]
for i, detail in enumerate(details_left):
    ax.text(left_x, y_model-9.5-i*1.8, detail,
            ha='left', va='top', fontsize=11, color='white')

# Model details - Right side
right_x = 52
ax.text(right_x, y_model-7, 'Key Mechanisms:',
        ha='left', va='top', fontsize=13, fontweight='bold', color='white')
details_right = [
    '• Sequential Training',
    '• Gradient Boosting',
    '• Error Correction',
    '• Feature Subsampling: 63%',
    '• Data Subsampling: 63%'
]
for i, detail in enumerate(details_right):
    ax.text(right_x, y_model-9.5-i*1.8, detail,
            ha='left', va='top', fontsize=11, color='white')

# Visual: Tree ensemble representation
tree_y = y_model - 19
for i in range(5):
    tree_x = 28 + i * 8.5
    # Tree icon
    tree = FancyBboxPatch((tree_x, tree_y), 3, 2.5,
                         boxstyle="round,pad=0.1",
                         facecolor='white', edgecolor='white',
                         linewidth=1, alpha=0.3)
    ax.add_patch(tree)
    ax.text(tree_x+1.5, tree_y+1.25, f'T{i+1}',
            ha='center', va='center', fontsize=9, color='white', fontweight='bold')

ax.text(50, tree_y-1, '... 248 Trees Total ...',
        ha='center', va='top', fontsize=9, color='white', style='italic')

# ============ Right: Training Strategy (DETAILED) ============
strategy_x = 87
strategy_y = 75
strategy_width = 12
strategy_height = 40

# Strategy box
strategy_box = FancyBboxPatch((strategy_x, strategy_y-strategy_height),
                             strategy_width, strategy_height,
                             boxstyle="round,pad=0.5",
                             facecolor=color_strategy, edgecolor='#D98C2A',
                             linewidth=3, alpha=0.9)
ax.add_patch(strategy_box)

# Title
ax.text(strategy_x+strategy_width/2, strategy_y-1.5, 'Training Strategy',
        ha='center', va='center', fontsize=14, fontweight='bold', color='white')

# Strategies
strategies = [
    ('1. Data Preparation', [
        '• 70/30 Train-Val split',
        '• Balanced sampling',
        '• Label distribution preserved'
    ]),
    ('2. Optimization', [
        '• Optuna framework',
        '• 50 trials',
        '• Bayesian search'
    ]),
    ('3. Regularization', [
        '• L1/L2 penalties',
        '• Feature/data subsampling',
        '• Early stopping'
    ]),
    ('4. Validation', [
        '• Holdout set (30%)',
        '• Multiple metrics',
        '• Cross-validation'
    ])
]

current_y = strategy_y - 5
for title, items in strategies:
    # Section title
    ax.text(strategy_x + 0.5, current_y, title,
            ha='left', va='top', fontsize=10, fontweight='bold', color='white')
    current_y -= 1.5

    # Items
    for item in items:
        ax.text(strategy_x + 0.7, current_y, item,
                ha='left', va='top', fontsize=8, color='white')
        current_y -= 1.2

    current_y -= 0.8

# ============ Bottom: Output & Metrics ============
y_output = 28

# Arrow from model to output
arrow = FancyArrowPatch((50, y_model-model_height), (50, y_output+7),
                       arrowstyle='-|>', mutation_scale=30, linewidth=3.5,
                       color='#2c3e50', alpha=0.8)
ax.add_patch(arrow)

# Output box
output_box = FancyBboxPatch((25, y_output-7), 50, 7,
                           boxstyle="round,pad=0.5",
                           facecolor=color_output, edgecolor='#7A5D99',
                           linewidth=3, alpha=0.9)
ax.add_patch(output_box)

ax.text(50, y_output-2, 'Click Probability Prediction',
        ha='center', va='center', fontsize=17, fontweight='bold', color='white')
ax.text(50, y_output-4.5, 'P(click) ∈ [0, 1] for each user-item pair',
        ha='center', va='center', fontsize=12, color='white', family='monospace')

# ============ Bottom: Performance Metrics ============
y_metrics = 16

metrics_box = FancyBboxPatch((15, y_metrics-8), 70, 8,
                            boxstyle="round,pad=0.5",
                            facecolor='#ecf0f1', edgecolor='#34495e',
                            linewidth=2, alpha=0.95)
ax.add_patch(metrics_box)

ax.text(50, y_metrics-1.5, 'Model Performance',
        ha='center', va='center', fontsize=15, fontweight='bold', color='#2c3e50')

# Metrics in boxes
metrics_data = [
    ('AUC', '0.80', '#3498db'),
    ('Recall', '81%', '#2ecc71'),
    ('Precision', '77%', '#e74c3c'),
    ('Hit@10', '96%', '#f39c12')
]

metric_y = y_metrics - 5
for i, (label, value, color) in enumerate(metrics_data):
    metric_x = 22 + i * 15

    # Metric box
    m_box = FancyBboxPatch((metric_x, metric_y), 10, 2.5,
                          boxstyle="round,pad=0.2",
                          facecolor=color, edgecolor=color,
                          linewidth=0, alpha=0.15)
    ax.add_patch(m_box)

    # Value
    ax.text(metric_x+5, metric_y+1.5, value,
            ha='center', va='center', fontsize=16, fontweight='bold', color=color)
    # Label
    ax.text(metric_x+5, metric_y+0.5, label,
            ha='center', va='center', fontsize=10, color='#7f8c8d')

# ============ Top Left: Key Features ============
features_x = 2
features_y = 78

ax.text(features_x, features_y, 'Top 3 Features:',
        ha='left', va='top', fontsize=11, fontweight='bold', color='#2c3e50',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#ecf0f1',
                 edgecolor='#95a5a6', linewidth=1.5, alpha=0.9))

top_features = [
    ('🥇 Distance', '388'),
    ('🥈 Price', '301'),
    ('🥉 Pickup Time', '292')
]

for i, (feature, score) in enumerate(top_features):
    ax.text(features_x, features_y-2-i*2.5, f'{feature}: {score}',
            ha='left', va='top', fontsize=9, color='#2c3e50',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                     edgecolor='#bdc3c7', linewidth=1, alpha=0.85))

# Footer note
ax.text(50, 2, 'Training Time: 0.12s | Framework: Python + LightGBM | Optimization: Optuna',
        ha='center', va='center', fontsize=9, color='#7f8c8d', style='italic')

plt.tight_layout()
plt.savefig('Presentation_Materials/Architecture_LightGBM_Focus.png',
            dpi=300, bbox_inches='tight', facecolor='white')
print("[OK] Created: Architecture_LightGBM_Focus.png")

# Also create SVG version
plt.savefig('Presentation_Materials/Architecture_LightGBM_Focus.svg',
            format='svg', bbox_inches='tight', facecolor='white')
print("[OK] Created: Architecture_LightGBM_Focus.svg")

plt.close()

print("\nNew architecture diagram created!")
print("Focus: LightGBM model + Training strategy")
print("Highlights:")
print("  - Enlarged LightGBM section (70% of space)")
print("  - Detailed model configuration")
print("  - Complete training strategy (4 stages)")
print("  - Performance metrics at bottom")
print("  - Top 3 features callout")
