"""
生成完整的特征表格和可视化
包含所有48个特征的详细信息
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

print("=" * 80)
print("生成完整特征表格")
print("=" * 80)
print()

# 加载数据
with open('models/feature_columns.json', 'r', encoding='utf-8') as f:
    feature_config = json.load(f)

feature_importance = pd.read_csv('models/feature_importance.csv')

# 创建特征详细信息字典
feature_details = {
    # 用户特征
    'user_total_orders': {
        'category': 'User Features',
        'type': 'Numeric',
        'description': 'Total number of orders placed by user'
    },
    'user_total_spend': {
        'category': 'User Features',
        'type': 'Numeric',
        'description': 'Total amount spent by user ($)'
    },
    'user_avg_order_value': {
        'category': 'User Features',
        'type': 'Numeric',
        'description': 'Average order value per transaction ($)'
    },
    'user_days_since_last_order': {
        'category': 'User Features',
        'type': 'Numeric',
        'description': 'Days since user\'s last order'
    },
    'user_days_since_registration': {
        'category': 'User Features',
        'type': 'Numeric',
        'description': 'Days since user registration'
    },

    # 商品特征
    'original_price': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Original price of the item ($)'
    },
    'rescue_price': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Rescue/discounted price ($)'
    },
    'discount_rate': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Discount percentage (0-1)'
    },
    'qty_available': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Quantity available for this listing'
    },
    'listing_view_count': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Number of times this listing was viewed'
    },
    'listing_click_count': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Number of clicks on this listing'
    },
    'listing_order_count': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Number of orders for this listing'
    },
    'listing_ctr': {
        'category': 'Item Features',
        'type': 'Numeric',
        'description': 'Click-through rate of this listing'
    },

    # 店铺特征
    'store_avg_rating': {
        'category': 'Store Features',
        'type': 'Numeric',
        'description': 'Average rating of the store (1-5)'
    },
    'store_total_orders': {
        'category': 'Store Features',
        'type': 'Numeric',
        'description': 'Total orders completed by store'
    },
    'store_completion_rate': {
        'category': 'Store Features',
        'type': 'Numeric',
        'description': 'Order completion rate (0-1)'
    },
    'store_on_time_rate': {
        'category': 'Store Features',
        'type': 'Numeric',
        'description': 'On-time delivery rate (0-1)'
    },

    # 上下文特征 - 距离
    'distance': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Distance between user and store (km)'
    },
    'within_radius': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Whether within user\'s preferred radius (0/1)'
    },

    # 上下文特征 - 时间
    'day_of_week': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Day of week (0=Monday, 6=Sunday)'
    },
    'hour_of_day': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Hour of day (0-23)'
    },
    'is_weekend': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Whether it\'s weekend (0/1)'
    },
    'time_until_pickup_start': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Hours until pickup window starts'
    },
    'time_until_expiry': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Hours until item expires'
    },
    'pickup_window_duration': {
        'category': 'Context Features',
        'type': 'Numeric',
        'description': 'Duration of pickup window (hours)'
    },

    # 交互特征
    'dietary_match_count': {
        'category': 'Interaction Features',
        'type': 'Numeric',
        'description': 'Number of dietary preference matches'
    },
    'user_has_ordered_from_store': {
        'category': 'Interaction Features',
        'type': 'Numeric',
        'description': 'Whether user ordered from this store (0/1)'
    },
    'user_store_order_count': {
        'category': 'Interaction Features',
        'type': 'Numeric',
        'description': 'Number of orders from this specific store'
    },
    'user_store_type_order_count': {
        'category': 'Interaction Features',
        'type': 'Numeric',
        'description': 'Orders from this type of store'
    },

    # 搜索特征
    'query_title_similarity': {
        'category': 'Search Features',
        'type': 'Numeric',
        'description': 'Similarity between query and item title (0-1)'
    },
    'query_store_type_match': {
        'category': 'Search Features',
        'type': 'Numeric',
        'description': 'Whether query matches store type (0/1)'
    },
    'query_dietary_match': {
        'category': 'Search Features',
        'type': 'Numeric',
        'description': 'Whether query matches dietary tags (0/1)'
    },
}

# 为one-hot编码的类别特征添加信息
categorical_mapping = {
    'user_favorite_store_type': {
        'category': 'User Features',
        'type': 'Categorical',
        'description': 'User\'s favorite store type'
    },
    'store_type': {
        'category': 'Store Features',
        'type': 'Categorical',
        'description': 'Type of store (Bakery/Cafe/etc.)'
    },
    'time_period': {
        'category': 'Context Features',
        'type': 'Categorical',
        'description': 'Time period (breakfast/lunch/dinner/snack)'
    },
    'page_context': {
        'category': 'Context Features',
        'type': 'Categorical',
        'description': 'Page context (home/search)'
    }
}

# 为所有编码后的特征添加详细信息
for feature in feature_importance['feature']:
    if feature not in feature_details:
        # 检查是否是编码后的类别特征
        for cat_name, cat_info in categorical_mapping.items():
            if feature.startswith(cat_name + '_'):
                value = feature.replace(cat_name + '_', '')
                feature_details[feature] = {
                    'category': cat_info['category'],
                    'type': 'Categorical (One-Hot)',
                    'description': f"{cat_info['description']} = {value}"
                }
                break

# 创建完整的特征表格
feature_table = []
for idx, row in feature_importance.iterrows():
    feature_name = row['feature']
    importance = row['importance']

    if feature_name in feature_details:
        details = feature_details[feature_name]
        feature_table.append({
            'Rank': idx + 1,
            'Feature Name': feature_name,
            'Category': details['category'],
            'Type': details['type'],
            'Importance Score': importance,
            'Description': details['description']
        })

df_table = pd.DataFrame(feature_table)

# 保存为CSV
output_dir = Path('feature_analysis')
output_dir.mkdir(exist_ok=True)

csv_path = output_dir / 'complete_feature_table.csv'
df_table.to_csv(csv_path, index=False)
print(f"[OK] CSV table saved: {csv_path}")

# 保存为Markdown
md_path = output_dir / 'complete_feature_table.md'
with open(md_path, 'w', encoding='utf-8') as f:
    f.write("# Complete Feature Table - Food Rescue Hub Recommendation System\n\n")
    f.write(f"**Total Features**: {len(df_table)}\n\n")
    f.write("---\n\n")

    # 按类别分组
    for category in df_table['Category'].unique():
        cat_df = df_table[df_table['Category'] == category].sort_values('Importance Score', ascending=False)
        f.write(f"## {category}\n\n")
        f.write(f"**Count**: {len(cat_df)} features\n\n")
        f.write("| Rank | Feature Name | Type | Importance | Description |\n")
        f.write("|------|--------------|------|------------|-------------|\n")
        for _, row in cat_df.iterrows():
            f.write(f"| {row['Rank']} | {row['Feature Name']} | {row['Type']} | {row['Importance Score']} | {row['Description']} |\n")
        f.write("\n")

print(f"[OK] Markdown table saved: {md_path}")

# 统计信息
print("\n" + "=" * 80)
print("特征统计")
print("=" * 80)
print(f"\n总特征数: {len(df_table)}")
print("\n按类别分布:")
category_stats = df_table.groupby('Category').agg({
    'Feature Name': 'count',
    'Importance Score': ['sum', 'mean']
}).round(1)
category_stats.columns = ['Count', 'Total Importance', 'Avg Importance']
category_stats = category_stats.sort_values('Total Importance', ascending=False)
print(category_stats)

print("\n按类型分布:")
type_stats = df_table.groupby('Type')['Feature Name'].count().sort_values(ascending=False)
print(type_stats)

# 可视化1: 按类别的特征数量和重要性
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# 特征数量
category_counts = df_table.groupby('Category')['Feature Name'].count().sort_values(ascending=True)
colors1 = plt.cm.Set3(range(len(category_counts)))
axes[0].barh(range(len(category_counts)), category_counts.values, color=colors1)
axes[0].set_yticks(range(len(category_counts)))
axes[0].set_yticklabels(category_counts.index, fontsize=11)
axes[0].set_xlabel('Number of Features', fontsize=12, fontweight='bold')
axes[0].set_title('Feature Count by Category', fontsize=14, fontweight='bold')
axes[0].grid(axis='x', alpha=0.3)

# 添加数值标签
for i, v in enumerate(category_counts.values):
    axes[0].text(v, i, f'  {v}', va='center', fontsize=10, fontweight='bold')

# 总重要性
category_importance = df_table.groupby('Category')['Importance Score'].sum().sort_values(ascending=True)
colors2 = plt.cm.Set3(range(len(category_importance)))
axes[1].barh(range(len(category_importance)), category_importance.values, color=colors2)
axes[1].set_yticks(range(len(category_importance)))
axes[1].set_yticklabels(category_importance.index, fontsize=11)
axes[1].set_xlabel('Total Importance Score', fontsize=12, fontweight='bold')
axes[1].set_title('Total Importance by Category', fontsize=14, fontweight='bold')
axes[1].grid(axis='x', alpha=0.3)

# 添加数值标签
for i, v in enumerate(category_importance.values):
    axes[1].text(v, i, f'  {int(v)}', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig(output_dir / 'feature_category_analysis.png', dpi=300, bbox_inches='tight')
plt.close()
print(f"[OK] Visualization saved: {output_dir / 'feature_category_analysis.png'}")

# 可视化2: Top 20特征详细表格（图片形式）
fig, ax = plt.subplots(figsize=(16, 12))
ax.axis('tight')
ax.axis('off')

top_20 = df_table.head(20)
table_data = []
for _, row in top_20.iterrows():
    # 截断过长的描述
    desc = row['Description']
    if len(desc) > 50:
        desc = desc[:47] + '...'
    table_data.append([
        str(row['Rank']),
        row['Feature Name'],
        row['Category'].replace(' Features', ''),
        row['Type'],
        str(int(row['Importance Score']))
    ])

columns = ['Rank', 'Feature Name', 'Category', 'Type', 'Importance']
table = ax.table(cellText=table_data, colLabels=columns, cellLoc='left',
                 loc='center', bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2.2)

# 设置表头样式
for i in range(len(columns)):
    table[(0, i)].set_facecolor('#3498db')
    table[(0, i)].set_text_props(weight='bold', color='white', ha='center')

# 设置数据行样式
for i in range(1, len(table_data) + 1):
    # 交替颜色
    if i % 2 == 0:
        for j in range(len(columns)):
            table[(i, j)].set_facecolor('#ecf0f1')

    # Rank列居中
    table[(i, 0)].set_text_props(ha='center')
    # Importance列居中
    table[(i, 4)].set_text_props(ha='center', weight='bold')

    # 根据重要性高亮
    importance = int(table_data[i-1][4])
    if importance >= 300:
        table[(i, 4)].set_facecolor('#2ecc71')
        table[(i, 4)].set_text_props(color='white')
    elif importance >= 200:
        table[(i, 4)].set_facecolor('#f39c12')
        table[(i, 4)].set_text_props(color='white')

# 设置列宽
table.auto_set_column_width([0, 1, 2, 3, 4])

plt.title('Top 20 Most Important Features',
          fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(output_dir / 'top_20_features_table.png', dpi=300, bbox_inches='tight')
plt.close()
print(f"[OK] Top 20 features table saved: {output_dir / 'top_20_features_table.png'}")

# 可视化3: 特征类型分布饼图
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# 按类别
category_counts_sorted = df_table.groupby('Category')['Feature Name'].count().sort_values(ascending=False)
colors_cat = plt.cm.Set3(range(len(category_counts_sorted)))
wedges1, texts1, autotexts1 = axes[0].pie(
    category_counts_sorted.values,
    labels=category_counts_sorted.index,
    autopct='%1.1f%%',
    colors=colors_cat,
    startangle=90,
    textprops={'fontsize': 11, 'fontweight': 'bold'}
)
axes[0].set_title('Feature Distribution by Category', fontsize=14, fontweight='bold', pad=20)

# 添加图例显示数量
legend_labels = [f"{cat} ({count})" for cat, count in zip(category_counts_sorted.index, category_counts_sorted.values)]
axes[0].legend(legend_labels, loc='upper left', bbox_to_anchor=(1, 1), fontsize=10)

# 按类型
type_counts = df_table.groupby('Type')['Feature Name'].count().sort_values(ascending=False)
colors_type = plt.cm.Pastel1(range(len(type_counts)))
wedges2, texts2, autotexts2 = axes[1].pie(
    type_counts.values,
    labels=type_counts.index,
    autopct='%1.1f%%',
    colors=colors_type,
    startangle=45,
    textprops={'fontsize': 11, 'fontweight': 'bold'}
)
axes[1].set_title('Feature Distribution by Type', fontsize=14, fontweight='bold', pad=20)

# 添加图例显示数量
legend_labels2 = [f"{t} ({count})" for t, count in zip(type_counts.index, type_counts.values)]
axes[1].legend(legend_labels2, loc='upper left', bbox_to_anchor=(1, 1), fontsize=10)

plt.tight_layout()
plt.savefig(output_dir / 'feature_distribution_pie.png', dpi=300, bbox_inches='tight')
plt.close()
print(f"[OK] Feature distribution pie chart saved: {output_dir / 'feature_distribution_pie.png'}")

print("\n" + "=" * 80)
print("[完成] 特征表格生成完成")
print("=" * 80)
print(f"\n输出目录: {output_dir.absolute()}")
print("\n生成的文件:")
print("  1. complete_feature_table.csv - 完整CSV表格")
print("  2. complete_feature_table.md - Markdown格式表格")
print("  3. feature_category_analysis.png - 类别统计图")
print("  4. top_20_features_table.png - Top 20特征表格图")
print("  5. feature_distribution_pie.png - 特征分布饼图")
print()
