"""
生成美观的特征展示图
所有48个特征可视化展示
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
import json
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

print("=" * 80)
print("Generating Beautiful Feature Visualization")
print("=" * 80)
print()

# 加载数据
with open('models/feature_columns.json', 'r', encoding='utf-8') as f:
    feature_config = json.load(f)

feature_importance = pd.read_csv('models/feature_importance.csv')

# 定义特征分类
def categorize_feature(feature_name):
    """根据特征名称分类"""
    if any(x in feature_name for x in ['user_']):
        return 'User Features'
    elif any(x in feature_name for x in ['store_']):
        return 'Store Features'
    elif any(x in feature_name for x in ['listing_']):
        return 'Item Features'
    elif any(x in feature_name for x in ['distance', 'within_radius']):
        return 'Context Features'
    elif any(x in feature_name for x in ['price', 'discount', 'qty_available', 'original_price']):
        return 'Item Features'
    elif any(x in feature_name for x in ['time_', 'day_', 'hour_', 'is_weekend', 'pickup', 'expiry']):
        return 'Context Features'
    elif any(x in feature_name for x in ['query_', 'page_context']):
        return 'Search Features'
    elif any(x in feature_name for x in ['dietary_match', 'user_has_ordered', 'user_store']):
        return 'Interaction Features'
    else:
        return 'Context Features'

feature_importance['category'] = feature_importance['feature'].apply(categorize_feature)

# 创建美观的特征展示图
fig = plt.figure(figsize=(20, 14))
gs = fig.add_gridspec(3, 2, hspace=0.4, wspace=0.3)

# 定义类别和颜色
categories = ['User Features', 'Item Features', 'Store Features',
              'Context Features', 'Interaction Features', 'Search Features']
colors = {
    'User Features': '#3498db',      # 蓝色
    'Item Features': '#e74c3c',      # 红色
    'Store Features': '#2ecc71',     # 绿色
    'Context Features': '#f39c12',   # 橙色
    'Interaction Features': '#9b59b6', # 紫色
    'Search Features': '#1abc9c'     # 青色
}

# 为每个类别创建一个面板
positions = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]

for idx, (category, pos) in enumerate(zip(categories, positions)):
    ax = fig.add_subplot(gs[pos[0], pos[1]])

    # 获取该类别的特征
    cat_features = feature_importance[feature_importance['category'] == category].sort_values('importance', ascending=False)

    if len(cat_features) == 0:
        ax.axis('off')
        continue

    # 设置标题
    ax.text(0.5, 0.95, category,
            transform=ax.transAxes,
            fontsize=16, fontweight='bold',
            ha='center', va='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor=colors[category], alpha=0.3, edgecolor=colors[category], linewidth=2))

    # 特征数量和总重要性
    total_importance = cat_features['importance'].sum()
    count = len(cat_features)
    ax.text(0.5, 0.87, f'{count} features | Total Importance: {int(total_importance)}',
            transform=ax.transAxes,
            fontsize=10, ha='center', va='top',
            style='italic', color='#555')

    # 计算特征的位置和大小
    y_start = 0.80
    y_spacing = 0.80 / (len(cat_features) + 1)

    for i, (_, row) in enumerate(cat_features.iterrows()):
        feature_name = row['feature']
        importance = row['importance']

        # 计算字体大小（基于重要性）
        max_imp = feature_importance['importance'].max()
        min_imp = feature_importance['importance'].min()
        # 字体大小范围：7-12
        font_size = 7 + 5 * (importance - min_imp) / (max_imp - min_imp)

        # 计算透明度（重要性越高越不透明）
        alpha = 0.5 + 0.5 * (importance - cat_features['importance'].min()) / (cat_features['importance'].max() - cat_features['importance'].min() + 1)

        y_pos = y_start - i * y_spacing

        # 绘制特征名称
        ax.text(0.05, y_pos, feature_name,
                transform=ax.transAxes,
                fontsize=font_size,
                ha='left', va='center',
                color=colors[category],
                alpha=alpha,
                fontweight='bold' if i < 3 else 'normal',
                bbox=dict(boxstyle='round,pad=0.3',
                         facecolor=colors[category],
                         alpha=0.1 if i >= 3 else 0.2,
                         edgecolor='none'))

        # 绘制重要性得分
        ax.text(0.95, y_pos, f'{int(importance)}',
                transform=ax.transAxes,
                fontsize=font_size * 0.9,
                ha='right', va='center',
                color=colors[category],
                alpha=alpha,
                fontweight='bold' if i < 3 else 'normal')

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

# 总标题
fig.suptitle('Complete Feature Set - Food Rescue Hub Recommendation System\n48 Features Across 6 Categories',
             fontsize=20, fontweight='bold', y=0.98)

# 添加图例说明
legend_text = "Feature Importance Score: Larger font = Higher importance | Top 3 features per category are highlighted"
fig.text(0.5, 0.02, legend_text,
         ha='center', fontsize=10, style='italic', color='#666')

plt.savefig('feature_analysis/all_features_beautiful.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"[OK] Beautiful feature visualization saved: feature_analysis/all_features_beautiful.png")

# ===================================================================
# 第二种风格：紧凑型特征墙
# ===================================================================

fig, ax = plt.subplots(figsize=(20, 12), facecolor='white')

# 按重要性排序所有特征
all_features_sorted = feature_importance.sort_values('importance', ascending=False)

# 计算网格布局
n_features = len(all_features_sorted)
n_cols = 8
n_rows = int(np.ceil(n_features / n_cols))

# 绘制特征卡片
for idx, (_, row) in enumerate(all_features_sorted.iterrows()):
    feature_name = row['feature']
    importance = row['importance']
    category = row['category']

    # 计算位置
    col = idx % n_cols
    row_idx = idx // n_cols

    x = col * 1.25 + 0.1
    y = 11 - row_idx * 0.9  # 从上往下

    # 计算卡片高度（基于重要性）
    max_imp = all_features_sorted['importance'].max()
    min_imp = all_features_sorted['importance'].min()
    card_height = 0.6 + 0.2 * (importance - min_imp) / (max_imp - min_imp)

    # 绘制卡片背景
    rect = mpatches.FancyBboxPatch((x, y), 1.1, card_height,
                                    boxstyle="round,pad=0.05",
                                    facecolor=colors[category],
                                    edgecolor=colors[category],
                                    alpha=0.3 if idx >= 10 else 0.5,
                                    linewidth=2 if idx < 3 else 1)
    ax.add_patch(rect)

    # 特征名称（简化显示）
    display_name = feature_name.replace('user_', 'u_').replace('store_', 's_').replace('listing_', 'l_')
    display_name = display_name.replace('time_period_', 't_').replace('page_context_', 'p_')
    display_name = display_name.replace('user_favorite_store_type_', 'fav_')
    display_name = display_name.replace('store_type_', 'st_')
    display_name = display_name.replace('query_', 'q_')

    if len(display_name) > 15:
        display_name = display_name[:12] + '...'

    # 绘制特征名
    ax.text(x + 0.55, y + card_height * 0.6, display_name,
            ha='center', va='center',
            fontsize=8 if idx >= 20 else 9,
            fontweight='bold' if idx < 10 else 'normal',
            color=colors[category])

    # 绘制重要性得分
    ax.text(x + 0.55, y + card_height * 0.25, f'{int(importance)}',
            ha='center', va='center',
            fontsize=10 if idx < 10 else 8,
            fontweight='bold',
            color=colors[category],
            alpha=0.8)

    # 绘制排名（Top 10）
    if idx < 10:
        ax.text(x + 0.05, y + card_height - 0.1, f'#{idx+1}',
                ha='left', va='top',
                fontsize=7,
                fontweight='bold',
                color='white',
                bbox=dict(boxstyle='circle,pad=0.1', facecolor=colors[category], alpha=0.9))

# 设置坐标轴
ax.set_xlim(0, n_cols * 1.25)
ax.set_ylim(0, 12)
ax.axis('off')

# 标题
ax.text(n_cols * 1.25 / 2, 11.8, 'All 48 Features Ranked by Importance',
        ha='center', va='top',
        fontsize=22, fontweight='bold')

# 添加图例
legend_elements = [mpatches.Patch(facecolor=color, edgecolor=color, label=cat, alpha=0.5)
                   for cat, color in colors.items()]
ax.legend(handles=legend_elements, loc='upper left',
          bbox_to_anchor=(0, 1), ncol=6, fontsize=10, frameon=True)

# 添加说明
ax.text(n_cols * 1.25 / 2, 0.3,
        'Card height and color intensity indicate importance | Top 10 features are numbered',
        ha='center', va='top',
        fontsize=10, style='italic', color='#666')

plt.savefig('feature_analysis/all_features_compact.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"[OK] Compact feature wall saved: feature_analysis/all_features_compact.png")

# ===================================================================
# 第三种风格：树状图风格
# ===================================================================

fig, ax = plt.subplots(figsize=(18, 12), facecolor='white')

# 按类别分组
category_groups = feature_importance.groupby('category').apply(
    lambda x: x.sort_values('importance', ascending=False)
).reset_index(drop=True)

# 绘制树状结构
y_start = 11
x_positions = {
    'User Features': 1.5,
    'Item Features': 6,
    'Store Features': 10.5,
    'Context Features': 15,
    'Interaction Features': 3.75,
    'Search Features': 8.25
}

for category in categories:
    cat_data = feature_importance[feature_importance['category'] == category].sort_values('importance', ascending=False)

    if len(cat_data) == 0:
        continue

    x_center = x_positions[category]

    # 绘制类别标题框
    title_box = mpatches.FancyBboxPatch(
        (x_center - 1.5, y_start - 0.3), 3, 0.6,
        boxstyle="round,pad=0.1",
        facecolor=colors[category],
        edgecolor=colors[category],
        linewidth=2,
        alpha=0.8
    )
    ax.add_patch(title_box)

    ax.text(x_center, y_start, category.replace(' Features', ''),
            ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # 统计信息
    ax.text(x_center, y_start - 0.7, f'{len(cat_data)} features',
            ha='center', va='top',
            fontsize=8, style='italic', color=colors[category])

    # 绘制特征列表
    y_pos = y_start - 1.2
    for i, (_, row) in enumerate(cat_data.iterrows()):
        feature_name = row['feature']
        importance = row['importance']

        # 简化名称
        display_name = feature_name.replace(category.lower().replace(' features', '') + '_', '')
        display_name = display_name.replace('user_', '').replace('store_', '').replace('listing_', '')
        display_name = display_name.replace('time_period_', '').replace('page_context_', '')
        display_name = display_name.replace('user_favorite_store_type_', '').replace('store_type_', '')
        display_name = display_name.replace('query_', '')

        if len(display_name) > 18:
            display_name = display_name[:15] + '...'

        # 字体大小基于重要性
        font_size = 7 + 2 * (importance / feature_importance['importance'].max())
        alpha = 0.5 + 0.5 * (importance / cat_data['importance'].max())

        # 绘制连接线
        ax.plot([x_center, x_center], [y_start - 0.6, y_pos + 0.1],
                color=colors[category], linewidth=0.5, alpha=0.3)

        # 绘制特征点
        circle = plt.Circle((x_center, y_pos), 0.08,
                           color=colors[category],
                           alpha=alpha)
        ax.add_patch(circle)

        # 绘制特征名称和重要性
        ax.text(x_center + 0.15, y_pos, display_name,
                ha='left', va='center',
                fontsize=font_size,
                color=colors[category],
                alpha=alpha,
                fontweight='bold' if i < 2 else 'normal')

        ax.text(x_center - 0.15, y_pos, f'{int(importance)}',
                ha='right', va='center',
                fontsize=font_size * 0.9,
                color=colors[category],
                alpha=alpha,
                fontweight='bold' if i < 2 else 'normal')

        y_pos -= 0.35

ax.set_xlim(0, 17)
ax.set_ylim(0, 12)
ax.axis('off')

# 标题
ax.text(8.5, 11.8, 'Feature Hierarchy - 48 Features Organized by Category',
        ha='center', va='top',
        fontsize=20, fontweight='bold')

plt.savefig('feature_analysis/all_features_tree.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"[OK] Tree-style feature visualization saved: feature_analysis/all_features_tree.png")

print("\n" + "=" * 80)
print("[Complete] Generated 3 beautiful feature visualizations!")
print("=" * 80)
print("\nGenerated files:")
print("  1. all_features_beautiful.png - 6-panel categorized view")
print("  2. all_features_compact.png - Compact card wall (RECOMMENDED for presentation)")
print("  3. all_features_tree.png - Tree hierarchy view")
print()
