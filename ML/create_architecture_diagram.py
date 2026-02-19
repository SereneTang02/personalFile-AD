"""
Create an editable SVG architecture diagram
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

fig, ax = plt.subplots(figsize=(20, 14))
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis('off')

# Title
ax.text(50, 95, 'Food Rescue Hub Recommendation System Architecture',
        ha='center', va='top', fontsize=26, fontweight='bold', family='Arial')

# Colors
color_input = '#6BA3D6'
color_feature = '#5CB85C'
color_model = '#E76C6C'
color_output = '#F5A742'
color_business = '#9B7BB9'

# Layer 1: Input Features
y_input = 82

boxes_input = [
    (5, 'User Features\n(10 dimensions)'),
    (28, 'Item Features\n(8 dimensions)'),
    (51, 'Store Features\n(9 dimensions)'),
    (74, 'Context Features\n(14 dimensions)')
]

for x, label in boxes_input:
    box = FancyBboxPatch((x, y_input-5), 18, 5,
                         boxstyle="round,pad=0.3",
                         facecolor=color_input, edgecolor='#2D5F8D',
                         linewidth=2.5, alpha=0.9)
    ax.add_patch(box)
    ax.text(x+9, y_input-2.5, label, ha='center', va='center',
           fontsize=13, fontweight='bold', color='white', family='Arial')

# Arrows to Feature Engineering
y_feature = 65
for x, _ in boxes_input:
    arrow = FancyArrowPatch((x+9, y_input-5), (50, y_feature+6),
                           arrowstyle='-|>', mutation_scale=25, linewidth=3,
                           color='#2C3E50', alpha=0.8)
    ax.add_patch(arrow)

# Layer 2: Feature Engineering
feature_box = FancyBboxPatch((12, y_feature-6), 76, 6,
                            boxstyle="round,pad=0.5",
                            facecolor=color_feature, edgecolor='#3D8B3D',
                            linewidth=3, alpha=0.9)
ax.add_patch(feature_box)
ax.text(50, y_feature-1.5, 'Feature Engineering Layer (48 Dimensions)',
        ha='center', va='center', fontsize=15, fontweight='bold', color='white', family='Arial')
ax.text(50, y_feature-4.5, 'User + Item + Store + Context + Interaction + Search',
        ha='center', va='center', fontsize=11, color='white', style='italic', family='Arial')

# Arrow to Model
y_model = 45
arrow = FancyArrowPatch((50, y_feature-6), (50, y_model+8),
                       arrowstyle='-|>', mutation_scale=30, linewidth=4,
                       color='#2C3E50', alpha=0.85)
ax.add_patch(arrow)

# Layer 3: LightGBM Model
model_box = FancyBboxPatch((18, y_model-8), 64, 8,
                          boxstyle="round,pad=0.5",
                          facecolor=color_model, edgecolor='#C93A3A',
                          linewidth=3, alpha=0.9)
ax.add_patch(model_box)
ax.text(50, y_model-2, 'LightGBM Ensemble Model',
        ha='center', va='center', fontsize=17, fontweight='bold', color='white', family='Arial')
ax.text(50, y_model-4, '248 Decision Trees | Max Depth=3 | Learning Rate=0.026',
        ha='center', va='center', fontsize=12, color='white', family='Arial')
ax.text(50, y_model-6, 'Sequential Training + Error Correction + Gradient Boosting',
        ha='center', va='center', fontsize=10, color='white', style='italic', family='Arial')

# Arrow to Output
y_output = 24
arrow = FancyArrowPatch((50, y_model-8), (50, y_output+5.5),
                       arrowstyle='-|>', mutation_scale=30, linewidth=4,
                       color='#2C3E50', alpha=0.85)
ax.add_patch(arrow)

# Layer 4: Prediction Output
output_box = FancyBboxPatch((25, y_output-5.5), 50, 5.5,
                           boxstyle="round,pad=0.5",
                           facecolor=color_output, edgecolor='#D98C2A',
                           linewidth=3, alpha=0.9)
ax.add_patch(output_box)
ax.text(50, y_output-1.5, 'Click Probability Prediction',
        ha='center', va='center', fontsize=15, fontweight='bold', color='white', family='Arial')
ax.text(50, y_output-4, 'P(click) ∈ [0, 1]',
        ha='center', va='center', fontsize=13, color='white', family='monospace')

# Layer 5: Business Applications
y_business = 8

business_apps = [
    (8, 'Personalized\nRanking'),
    (40, 'Smart\nFiltering'),
    (72, 'Precise Push\nNotifications')
]

for x, label in business_apps:
    box = FancyBboxPatch((x, y_business-3), 20, 3,
                        boxstyle="round,pad=0.3",
                        facecolor=color_business, edgecolor='#7A5D99',
                        linewidth=2, alpha=0.85)
    ax.add_patch(box)
    ax.text(x+10, y_business-1.5, label, ha='center', va='center',
           fontsize=12, fontweight='bold', color='white', family='Arial')

# Arrows to Business Apps
for x, _ in business_apps:
    arrow = FancyArrowPatch((50, y_output-5.5), (x+10, y_business),
                           arrowstyle='-|>', mutation_scale=20, linewidth=2.5,
                           color='#2C3E50', alpha=0.7)
    ax.add_patch(arrow)

# Left: Core Metrics
metrics_text = """Core Metrics
─────────────
AUC:        0.80
Recall:     81%
Precision:  77%
Hit@10:     96%"""
ax.text(5, 45, metrics_text, fontsize=11, verticalalignment='center',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='#F0F0F0',
                 edgecolor='#34495E', linewidth=2.5, alpha=0.95),
        family='monospace', fontweight='bold', color='#2C3E50')

# Right: Training Config
training_text = """Training Config
──────────────
Samples:   10K
Features:  48D
Optimizer: Optuna
Trials:    50"""
ax.text(95, 45, training_text, fontsize=11, verticalalignment='center',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='#F0F0F0',
                 edgecolor='#34495E', linewidth=2.5, alpha=0.95),
        family='monospace', fontweight='bold', color='#2C3E50')

plt.tight_layout()

# Save as SVG (editable in PowerPoint/Illustrator)
plt.savefig('Presentation_Materials/Architecture_Diagram_Editable.svg',
            format='svg', dpi=300, bbox_inches='tight')
print("[OK] Created editable SVG: Architecture_Diagram_Editable.svg")

# Also save as high-res PNG
plt.savefig('Presentation_Materials/Architecture_Diagram_HighRes.png',
            format='png', dpi=300, bbox_inches='tight')
print("[OK] Created high-res PNG: Architecture_Diagram_HighRes.png")

plt.close()

print("\n✅ Files created in Presentation_Materials/")
print("   - Architecture_Diagram_Editable.svg (can edit in PowerPoint/Illustrator)")
print("   - Architecture_Diagram_HighRes.png (high quality for presentation)")
