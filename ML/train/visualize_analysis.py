"""
推荐系统数据和模型可视化分析
生成完整的可视化报告
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import joblib
import json
from sklearn.metrics import (
    roc_curve, auc, precision_recall_curve, confusion_matrix,
    classification_report
)
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")
sns.set_palette("husl")

print("=" * 80)
print("推荐系统可视化分析")
print("=" * 80)
print()

# 配置
CONFIG = {
    'data_path': '../data/trainData/train_data_balanced_10000.csv',  # 使用新的平衡数据
    'model_path': 'models/lightgbm_clicked_model.pkl',
    'optimized_model_path': 'models_optimized/lightgbm_clicked_optimized.pkl',
    'features_path': 'models/feature_columns.json',
    'output_dir': 'visualization_output',
    'test_size': 0.3,
    'random_state': 42,
    'target': 'clicked'
}

# 创建输出目录
output_dir = Path(CONFIG['output_dir'])
output_dir.mkdir(exist_ok=True)

# ============================================
# 1. 加载数据
# ============================================
print("[1/4] 加载数据和模型")
print("-" * 80)

df = pd.read_csv(CONFIG['data_path'])
print(f"数据形状: {df.shape}")

# 加载特征配置
with open(CONFIG['features_path'], 'r', encoding='utf-8') as f:
    feature_config = json.load(f)

# 数据预处理
df_encoded = pd.get_dummies(df, columns=feature_config['categorical_features'], drop_first=False)
X = df_encoded[feature_config['all_features']]
y = df_encoded[CONFIG['target']]

# 分割数据
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=CONFIG['test_size'],
    random_state=CONFIG['random_state'], stratify=y
)

# 加载模型
model = joblib.load(CONFIG['model_path'])
print(f"原始模型已加载: {CONFIG['model_path']}")

# 尝试加载优化模型
try:
    optimized_model = joblib.load(CONFIG['optimized_model_path'])
    print(f"优化模型已加载: {CONFIG['optimized_model_path']}")
    has_optimized = True
except:
    print("未找到优化模型，只分析原始模型")
    has_optimized = False

print()

# ============================================
# 2. 数据可视化
# ============================================
print("[2/4] 生成数据可视化")
print("-" * 80)

# 2.1 标签分布
fig, axes = plt.subplots(1, 3, figsize=(15, 4))

labels = ['viewed', 'clicked', 'purchased']
colors = ['#3498db', '#e74c3c', '#2ecc71']

for i, label in enumerate(labels):
    counts = df[label].value_counts().sort_index()
    axes[i].bar(['No', 'Yes'], counts.values, color=[colors[i], colors[i]], alpha=0.7)
    axes[i].set_title(f'{label.capitalize()} Distribution', fontsize=12, fontweight='bold')
    axes[i].set_ylabel('Count')

    # 添加百分比标签
    total = counts.sum()
    for j, v in enumerate(counts.values):
        axes[i].text(j, v + 10, f'{v}\n({v/total:.1%})', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig(output_dir / '01_label_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 01_label_distribution.png")

# 2.2 用户特征分布
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

user_features = [
    'user_total_orders', 'user_total_spend', 'user_avg_order_value',
    'user_days_since_last_order', 'user_days_since_registration'
]

for i, feature in enumerate(user_features):
    if i < len(axes):
        axes[i].hist(df[feature], bins=30, color='#3498db', alpha=0.7, edgecolor='black')
        axes[i].set_title(feature.replace('_', ' ').title(), fontweight='bold')
        axes[i].set_xlabel('Value')
        axes[i].set_ylabel('Frequency')
        axes[i].axvline(df[feature].mean(), color='red', linestyle='--', label=f'Mean: {df[feature].mean():.1f}')
        axes[i].legend()

# 用户最喜欢的店铺类型
fav_store = df['user_favorite_store_type'].value_counts()
axes[5].bar(range(len(fav_store)), fav_store.values, color='#9b59b6', alpha=0.7)
axes[5].set_xticks(range(len(fav_store)))
axes[5].set_xticklabels(fav_store.index, rotation=45, ha='right')
axes[5].set_title('User Favorite Store Type', fontweight='bold')
axes[5].set_ylabel('Count')

plt.tight_layout()
plt.savefig(output_dir / '02_user_features.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 02_user_features.png")

# 2.3 商品特征分布
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

item_features = [
    'rescue_price', 'discount_rate', 'store_avg_rating',
    'qty_available', 'distance', 'listing_ctr'
]

for i, feature in enumerate(item_features):
    axes[i].hist(df[feature].dropna(), bins=30, color='#e74c3c', alpha=0.7, edgecolor='black')
    axes[i].set_title(feature.replace('_', ' ').title(), fontweight='bold')
    axes[i].set_xlabel('Value')
    axes[i].set_ylabel('Frequency')
    axes[i].axvline(df[feature].mean(), color='blue', linestyle='--',
                    label=f'Mean: {df[feature].mean():.2f}')
    axes[i].legend()

plt.tight_layout()
plt.savefig(output_dir / '03_item_features.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 03_item_features.png")

# 2.4 类别特征分布
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

# 店铺类型
store_type = df['store_type'].value_counts()
axes[0].bar(range(len(store_type)), store_type.values, color='#1abc9c', alpha=0.7)
axes[0].set_xticks(range(len(store_type)))
axes[0].set_xticklabels(store_type.index, rotation=45, ha='right')
axes[0].set_title('Store Type Distribution', fontweight='bold')
axes[0].set_ylabel('Count')

# 时间段
time_period = df['time_period'].value_counts()
axes[1].bar(range(len(time_period)), time_period.values, color='#f39c12', alpha=0.7)
axes[1].set_xticks(range(len(time_period)))
axes[1].set_xticklabels(time_period.index, rotation=45, ha='right')
axes[1].set_title('Time Period Distribution', fontweight='bold')
axes[1].set_ylabel('Count')

# 页面场景
page_context = df['page_context'].value_counts()
axes[2].pie(page_context.values, labels=page_context.index, autopct='%1.1f%%',
            colors=['#3498db', '#e74c3c'], startangle=90)
axes[2].set_title('Page Context Distribution', fontweight='bold')

# 星期分布
day_dist = df['day_of_week'].value_counts().sort_index()
day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
axes[3].bar(range(len(day_dist)), day_dist.values, color='#9b59b6', alpha=0.7)
axes[3].set_xticks(range(len(day_dist)))
axes[3].set_xticklabels([day_names[i] if i < 7 else f'Day{i}' for i in day_dist.index], rotation=0)
axes[3].set_title('Day of Week Distribution', fontweight='bold')
axes[3].set_ylabel('Count')

plt.tight_layout()
plt.savefig(output_dir / '04_categorical_features.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 04_categorical_features.png")

# 2.5 特征相关性热图（Top 20特征）
numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
id_features = ['user_id', 'listing_id', 'store_id', 'batch_id']
numeric_features = [f for f in numeric_features if f not in id_features]

# 计算与clicked的相关性，选择Top 20
corr_with_target = df[numeric_features].corr()[CONFIG['target']].abs().sort_values(ascending=False)
top_features = corr_with_target.head(21).index.tolist()  # 包括target自己

# 绘制热图
plt.figure(figsize=(14, 12))
corr_matrix = df[top_features].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='coolwarm',
            center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
plt.title('Top 20 Features Correlation Heatmap', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(output_dir / '05_correlation_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 05_correlation_heatmap.png")

# 2.6 不同维度的转化率对比
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

# 不同店铺类型的转化率
store_conversion = df.groupby('store_type')[labels].mean() * 100
store_conversion.plot(kind='bar', ax=axes[0], alpha=0.7)
axes[0].set_title('Conversion Rate by Store Type', fontweight='bold')
axes[0].set_ylabel('Conversion Rate (%)')
axes[0].set_xlabel('Store Type')
axes[0].legend(title='Label')
axes[0].tick_params(axis='x', rotation=45)

# 不同价格区间的转化率
price_bins = [0, 5, 10, 15, 20, 100]
price_labels = ['$0-5', '$5-10', '$10-15', '$15-20', '$20+']
df['price_range'] = pd.cut(df['rescue_price'], bins=price_bins, labels=price_labels)
price_conversion = df.groupby('price_range')[labels].mean() * 100
price_conversion.plot(kind='bar', ax=axes[1], alpha=0.7)
axes[1].set_title('Conversion Rate by Price Range', fontweight='bold')
axes[1].set_ylabel('Conversion Rate (%)')
axes[1].set_xlabel('Price Range')
axes[1].legend(title='Label')
axes[1].tick_params(axis='x', rotation=0)

# 不同距离的转化率
distance_bins = [0, 2, 5, 10, 50]
distance_labels = ['<2km', '2-5km', '5-10km', '>10km']
df['distance_range'] = pd.cut(df['distance'], bins=distance_bins, labels=distance_labels)
distance_conversion = df.groupby('distance_range')[labels].mean() * 100
distance_conversion.plot(kind='bar', ax=axes[2], alpha=0.7)
axes[2].set_title('Conversion Rate by Distance', fontweight='bold')
axes[2].set_ylabel('Conversion Rate (%)')
axes[2].set_xlabel('Distance Range')
axes[2].legend(title='Label')
axes[2].tick_params(axis='x', rotation=0)

# Home vs Search转化率
context_conversion = df.groupby('page_context')[labels].mean() * 100
context_conversion.plot(kind='bar', ax=axes[3], alpha=0.7, width=0.6)
axes[3].set_title('Conversion Rate by Page Context', fontweight='bold')
axes[3].set_ylabel('Conversion Rate (%)')
axes[3].set_xlabel('Page Context')
axes[3].legend(title='Label')
axes[3].tick_params(axis='x', rotation=0)

plt.tight_layout()
plt.savefig(output_dir / '06_conversion_rates.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 06_conversion_rates.png")

print()

# ============================================
# 3. 模型性能可视化
# ============================================
print("[3/4] 生成模型性能可视化")
print("-" * 80)

# 预测
y_train_pred_proba = model.predict_proba(X_train)[:, 1]
y_test_pred_proba = model.predict_proba(X_test)[:, 1]
y_test_pred = model.predict(X_test)

# 如果有优化模型，也预测
if has_optimized:
    y_test_pred_proba_opt = optimized_model.predict_proba(X_test)[:, 1]
    y_test_pred_opt = optimized_model.predict(X_test)

# 3.1 特征重要性 (Top 20)
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

plt.figure(figsize=(12, 8))
top_20 = feature_importance.head(20)
plt.barh(range(len(top_20)), top_20['importance'].values, color='#3498db', alpha=0.7)
plt.yticks(range(len(top_20)), top_20['feature'].values)
plt.xlabel('Importance Score', fontweight='bold')
plt.title('Top 20 Feature Importances', fontsize=14, fontweight='bold', pad=20)
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(output_dir / '07_feature_importance.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 07_feature_importance.png")

# 3.2 混淆矩阵
fig, axes = plt.subplots(1, 2 if has_optimized else 1, figsize=(12 if has_optimized else 7, 5))

if has_optimized:
    axes = [axes[0], axes[1]]
else:
    axes = [axes]

# 原始模型混淆矩阵
cm = confusion_matrix(y_test, y_test_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0],
            cbar_kws={'label': 'Count'})
axes[0].set_title('Original Model - Confusion Matrix', fontweight='bold')
axes[0].set_ylabel('True Label')
axes[0].set_xlabel('Predicted Label')
axes[0].set_xticklabels(['Not Clicked', 'Clicked'])
axes[0].set_yticklabels(['Not Clicked', 'Clicked'])

# 优化模型混淆矩阵
if has_optimized:
    cm_opt = confusion_matrix(y_test, y_test_pred_opt)
    sns.heatmap(cm_opt, annot=True, fmt='d', cmap='Greens', ax=axes[1],
                cbar_kws={'label': 'Count'})
    axes[1].set_title('Optimized Model - Confusion Matrix', fontweight='bold')
    axes[1].set_ylabel('True Label')
    axes[1].set_xlabel('Predicted Label')
    axes[1].set_xticklabels(['Not Clicked', 'Clicked'])
    axes[1].set_yticklabels(['Not Clicked', 'Clicked'])

plt.tight_layout()
plt.savefig(output_dir / '08_confusion_matrix.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 08_confusion_matrix.png")

# 3.3 ROC曲线
plt.figure(figsize=(10, 8))

# 原始模型
fpr, tpr, _ = roc_curve(y_test, y_test_pred_proba)
roc_auc = auc(fpr, tpr)
plt.plot(fpr, tpr, color='#3498db', lw=2,
         label=f'Original Model (AUC = {roc_auc:.4f})')

# 优化模型
if has_optimized:
    fpr_opt, tpr_opt, _ = roc_curve(y_test, y_test_pred_proba_opt)
    roc_auc_opt = auc(fpr_opt, tpr_opt)
    plt.plot(fpr_opt, tpr_opt, color='#2ecc71', lw=2,
             label=f'Optimized Model (AUC = {roc_auc_opt:.4f})')

# 对角线
plt.plot([0, 1], [0, 1], color='gray', lw=1, linestyle='--', label='Random (AUC = 0.5000)')

plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate', fontweight='bold')
plt.ylabel('True Positive Rate', fontweight='bold')
plt.title('ROC Curve Comparison', fontsize=14, fontweight='bold', pad=20)
plt.legend(loc="lower right", fontsize=11)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / '09_roc_curve.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 09_roc_curve.png")

# 3.4 Precision-Recall曲线
plt.figure(figsize=(10, 8))

# 原始模型
precision, recall, _ = precision_recall_curve(y_test, y_test_pred_proba)
pr_auc = auc(recall, precision)
plt.plot(recall, precision, color='#e74c3c', lw=2,
         label=f'Original Model (AUC = {pr_auc:.4f})')

# 优化模型
if has_optimized:
    precision_opt, recall_opt, _ = precision_recall_curve(y_test, y_test_pred_proba_opt)
    pr_auc_opt = auc(recall_opt, precision_opt)
    plt.plot(recall_opt, precision_opt, color='#f39c12', lw=2,
             label=f'Optimized Model (AUC = {pr_auc_opt:.4f})')

# Baseline
baseline = y_test.mean()
plt.axhline(y=baseline, color='gray', linestyle='--', lw=1,
            label=f'Baseline (y={baseline:.4f})')

plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('Recall', fontweight='bold')
plt.ylabel('Precision', fontweight='bold')
plt.title('Precision-Recall Curve Comparison', fontsize=14, fontweight='bold', pad=20)
plt.legend(loc="best", fontsize=11)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / '10_precision_recall_curve.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 10_precision_recall_curve.png")

# 3.5 预测分数分布
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# 原始模型
axes[0].hist(y_test_pred_proba[y_test == 0], bins=50, alpha=0.6,
             color='#3498db', label='Not Clicked', edgecolor='black')
axes[0].hist(y_test_pred_proba[y_test == 1], bins=50, alpha=0.6,
             color='#e74c3c', label='Clicked', edgecolor='black')
axes[0].set_xlabel('Predicted Probability', fontweight='bold')
axes[0].set_ylabel('Frequency', fontweight='bold')
axes[0].set_title('Original Model - Prediction Score Distribution', fontweight='bold')
axes[0].legend()
axes[0].grid(alpha=0.3)

# 优化模型
if has_optimized:
    axes[1].hist(y_test_pred_proba_opt[y_test == 0], bins=50, alpha=0.6,
                 color='#3498db', label='Not Clicked', edgecolor='black')
    axes[1].hist(y_test_pred_proba_opt[y_test == 1], bins=50, alpha=0.6,
                 color='#e74c3c', label='Clicked', edgecolor='black')
    axes[1].set_xlabel('Predicted Probability', fontweight='bold')
    axes[1].set_ylabel('Frequency', fontweight='bold')
    axes[1].set_title('Optimized Model - Prediction Score Distribution', fontweight='bold')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
else:
    fig.delaxes(axes[1])

plt.tight_layout()
plt.savefig(output_dir / '11_prediction_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 11_prediction_distribution.png")

# 3.6 模型性能对比表
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score, accuracy_score

metrics_data = {
    'Metric': ['AUC-ROC', 'Accuracy', 'Precision', 'Recall', 'F1-Score'],
    'Original Model': [
        roc_auc_score(y_test, y_test_pred_proba),
        accuracy_score(y_test, y_test_pred),
        precision_score(y_test, y_test_pred, zero_division=0),
        recall_score(y_test, y_test_pred, zero_division=0),
        f1_score(y_test, y_test_pred, zero_division=0)
    ]
}

if has_optimized:
    metrics_data['Optimized Model'] = [
        roc_auc_score(y_test, y_test_pred_proba_opt),
        accuracy_score(y_test, y_test_pred_opt),
        precision_score(y_test, y_test_pred_opt, zero_division=0),
        recall_score(y_test, y_test_pred_opt, zero_division=0),
        f1_score(y_test, y_test_pred_opt, zero_division=0)
    ]
    metrics_data['Improvement'] = [
        metrics_data['Optimized Model'][i] - metrics_data['Original Model'][i]
        for i in range(5)
    ]

metrics_df = pd.DataFrame(metrics_data)

# 绘制对比图
fig, ax = plt.subplots(figsize=(12, 6))
ax.axis('tight')
ax.axis('off')

# 格式化数据
table_data = []
for i, row in metrics_df.iterrows():
    if has_optimized:
        table_data.append([
            row['Metric'],
            f"{row['Original Model']:.4f}",
            f"{row['Optimized Model']:.4f}",
            f"{row['Improvement']:+.4f}" if row['Improvement'] >= 0 else f"{row['Improvement']:.4f}"
        ])
    else:
        table_data.append([
            row['Metric'],
            f"{row['Original Model']:.4f}"
        ])

columns = ['Metric', 'Original Model', 'Optimized Model', 'Improvement'] if has_optimized else ['Metric', 'Original Model']
table = ax.table(cellText=table_data, colLabels=columns, cellLoc='center',
                 loc='center', bbox=[0, 0, 1, 1])

table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1, 2.5)

# 设置表头样式
for i in range(len(columns)):
    table[(0, i)].set_facecolor('#3498db')
    table[(0, i)].set_text_props(weight='bold', color='white')

# 设置数据行样式
for i in range(1, len(table_data) + 1):
    for j in range(len(columns)):
        if i % 2 == 0:
            table[(i, j)].set_facecolor('#ecf0f1')

        # Improvement列用颜色标识
        if has_optimized and j == 3:
            val = metrics_df.iloc[i-1]['Improvement']
            if val > 0:
                table[(i, j)].set_text_props(color='green', weight='bold')
            elif val < 0:
                table[(i, j)].set_text_props(color='red', weight='bold')

plt.title('Model Performance Comparison', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(output_dir / '12_model_comparison_table.png', dpi=150, bbox_inches='tight')
plt.close()
print(f"保存: 12_model_comparison_table.png")

print()

# ============================================
# 4. 生成分析报告
# ============================================
print("[4/4] 生成分析报告")
print("-" * 80)

report_path = output_dir / 'analysis_report.txt'
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("推荐系统数据和模型可视化分析报告\n")
    f.write("=" * 80 + "\n\n")

    f.write("## 数据概览\n")
    f.write("-" * 80 + "\n")
    f.write(f"总样本数: {len(df)}\n")
    f.write(f"特征数量: {df.shape[1]}\n")
    f.write(f"训练集: {len(X_train)} ({len(X_train)/len(df):.1%})\n")
    f.write(f"测试集: {len(X_test)} ({len(X_test)/len(df):.1%})\n\n")

    f.write("## 标签分布\n")
    f.write("-" * 80 + "\n")
    for label in labels:
        count = df[label].sum()
        ratio = df[label].mean()
        f.write(f"{label:12s}: {count:4d} ({ratio:6.2%})\n")
    f.write("\n")

    f.write("## 关键发现\n")
    f.write("-" * 80 + "\n")
    f.write(f"1. 点击率最高的店铺类型: {store_conversion['clicked'].idxmax()}\n")
    f.write(f"2. 点击率最高的价格区间: {price_conversion['clicked'].idxmax()}\n")
    f.write(f"3. 点击率最高的距离范围: {distance_conversion['clicked'].idxmax()}\n")
    f.write(f"4. 平均距离: {df['distance'].mean():.2f} km\n")
    f.write(f"5. 平均救援价格: ${df['rescue_price'].mean():.2f}\n")
    f.write(f"6. 平均折扣率: {df['discount_rate'].mean():.1%}\n\n")

    f.write("## 模型性能\n")
    f.write("-" * 80 + "\n")
    f.write("原始模型:\n")
    for i, metric in enumerate(metrics_data['Metric']):
        f.write(f"  {metric:12s}: {metrics_data['Original Model'][i]:.4f}\n")

    if has_optimized:
        f.write("\n优化模型:\n")
        for i, metric in enumerate(metrics_data['Metric']):
            f.write(f"  {metric:12s}: {metrics_data['Optimized Model'][i]:.4f}\n")

        f.write("\n性能提升:\n")
        for i, metric in enumerate(metrics_data['Metric']):
            improvement = metrics_data['Improvement'][i]
            f.write(f"  {metric:12s}: {improvement:+.4f} ({improvement/metrics_data['Original Model'][i]*100:+.2f}%)\n")

    f.write("\n## Top 10 重要特征\n")
    f.write("-" * 80 + "\n")
    for i, row in feature_importance.head(10).iterrows():
        f.write(f"{row['feature']:40s}: {row['importance']:.4f}\n")

print(f"分析报告已保存: {report_path}")
print()

# ============================================
# 总结
# ============================================
print("=" * 80)
print("[完成] 可视化分析完成")
print("=" * 80)
print()
print(f"输出目录: {output_dir.absolute()}")
print()
print("生成的可视化图表:")
print("  数据分析 (6张):")
print("    01. 标签分布")
print("    02. 用户特征分布")
print("    03. 商品特征分布")
print("    04. 类别特征分布")
print("    05. 特征相关性热图")
print("    06. 不同维度转化率对比")
print()
print("  模型分析 (6张):")
print("    07. 特征重要性")
print("    08. 混淆矩阵")
print("    09. ROC曲线")
print("    10. Precision-Recall曲线")
print("    11. 预测分数分布")
print("    12. 模型性能对比表")
print()
print(f"  文本报告: analysis_report.txt")
print()
