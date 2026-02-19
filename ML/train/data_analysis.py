"""
推荐系统训练数据分析脚本
分析 train_data_combined_2000.csv 的数据分布和特征
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体（Windows）
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

# 设置绘图风格
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

print("=" * 80)
print("推荐系统训练数据分析")
print("=" * 80)
print()

# ============================================
# 1. 加载数据
# ============================================
data_path = Path("../data/trainData/train_data_combined_2000.csv")
print(f"[1/8] 加载数据: {data_path}")
df = pd.read_csv(data_path)
print(f"数据形状: {df.shape}")
print(f"特征数量: {df.shape[1]}")
print(f"样本数量: {df.shape[0]}")
print()

# ============================================
# 2. 基本信息
# ============================================
print("=" * 80)
print("[2/8] 数据基本信息")
print("=" * 80)
print("\n数据类型:")
print(df.dtypes)
print("\n缺失值统计:")
missing = df.isnull().sum()
if missing.sum() > 0:
    print(missing[missing > 0])
else:
    print("无缺失值")
print()

# ============================================
# 3. 标签分布分析
# ============================================
print("=" * 80)
print("[3/8] 标签分布分析")
print("=" * 80)

# 标签统计
labels = ['viewed', 'clicked', 'purchased']
for label in labels:
    count = df[label].sum()
    ratio = df[label].mean()
    print(f"{label:12s}: {count:4d} ({ratio:6.2%})")

print("\n标签层级关系验证:")
# 检查层级关系
purchased_rows = df[df['purchased'] == 1]
clicked_rows = df[df['clicked'] == 1]
viewed_rows = df[df['viewed'] == 1]

print(f"purchased=1 的样本中，clicked=1 的比例: {purchased_rows['clicked'].mean():.2%}")
print(f"clicked=1 的样本中，viewed=1 的比例: {clicked_rows['viewed'].mean():.2%}")

# 页面上下文分布
print("\n页面上下文分布:")
context_dist = df['page_context'].value_counts()
print(context_dist)
print(f"Home: {context_dist.get('home', 0) / len(df):.2%}")
print(f"Search: {context_dist.get('search', 0) / len(df):.2%}")
print()

# ============================================
# 4. 用户特征分析
# ============================================
print("=" * 80)
print("[4/8] 用户特征分析")
print("=" * 80)

user_features = [
    'user_total_orders', 'user_total_spend', 'user_avg_order_value',
    'user_days_since_last_order', 'user_days_since_registration'
]

print("\n用户特征统计:")
print(df[user_features].describe())

# 用户活跃度分布
print("\n用户活跃度分布:")
print(df['user_total_orders'].value_counts().sort_index())

# 用户类型分布
print("\n用户类型分布:")
user_type_bins = [0, 1, 5, 15, 100]
user_type_labels = ['新用户(0单)', '普通用户(1-5单)', '活跃用户(5-15单)', '超级用户(>15单)']
df['user_type'] = pd.cut(df['user_total_orders'], bins=user_type_bins, labels=user_type_labels, right=False)
print(df['user_type'].value_counts())

# 最喜欢的店铺类型分布
print("\n用户最喜欢的店铺类型:")
print(df['user_favorite_store_type'].value_counts())
print()

# ============================================
# 5. 商品/店铺特征分析
# ============================================
print("=" * 80)
print("[5/8] 商品/店铺特征分析")
print("=" * 80)

item_features = [
    'rescue_price', 'original_price', 'discount_rate',
    'store_avg_rating', 'qty_available'
]

print("\n商品特征统计:")
print(df[item_features].describe())

# 店铺类型分布
print("\n店铺类型分布:")
print(df['store_type'].value_counts())

# 价格区间分布
print("\n救援价格区间分布:")
price_bins = [0, 5, 10, 15, 20, 100]
price_labels = ['$0-5', '$5-10', '$10-15', '$15-20', '$20+']
df['price_range'] = pd.cut(df['rescue_price'], bins=price_bins, labels=price_labels)
print(df['price_range'].value_counts().sort_index())

# 评分分布
print("\n店铺评分分布:")
rating_dist = df['store_avg_rating'].value_counts().sort_index()
print(rating_dist)
print()

# ============================================
# 6. 上下文特征分析
# ============================================
print("=" * 80)
print("[6/8] 上下文特征分析")
print("=" * 80)

# 距离统计
print("\n距离统计:")
print(f"平均距离: {df['distance'].mean():.2f} km")
print(f"中位数距离: {df['distance'].median():.2f} km")
print(f"5km内的比例: {(df['distance'] <= 5).mean():.2%}")
print(f"10km内的比例: {(df['distance'] <= 10).mean():.2%}")

# 时间段分布
print("\n时间段分布:")
print(df['time_period'].value_counts())

# 星期分布
print("\n星期分布:")
day_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
day_dist = df['day_of_week'].value_counts().sort_index()
for day, count in day_dist.items():
    if 0 <= day <= 6:
        day_name = day_names[day]
    else:
        day_name = f"无效值({day})"
    print(f"{day_name}: {count} ({count/len(df):.1%})")

# 是否周末
print(f"\n周末样本比例: {df['is_weekend'].mean():.2%}")

# 小时分布
print("\n小时分布:")
hour_dist = df['hour_of_day'].value_counts().sort_index()
print(hour_dist)
print()

# ============================================
# 7. 相关性分析
# ============================================
print("=" * 80)
print("[7/8] 特征相关性分析")
print("=" * 80)

# 选择数值特征
numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
# 移除 ID 类特征
id_features = ['user_id', 'listing_id', 'store_id', 'batch_id']
numeric_features = [f for f in numeric_features if f not in id_features]

# 计算与标签的相关性
print("\n与 clicked 标签的相关性 (Top 15):")
corr_clicked = df[numeric_features].corr()['clicked'].sort_values(ascending=False)
print(corr_clicked.head(15))

print("\n与 purchased 标签的相关性 (Top 15):")
corr_purchased = df[numeric_features].corr()['purchased'].sort_values(ascending=False)
print(corr_purchased.head(15))
print()

# ============================================
# 8. 交叉分析
# ============================================
print("=" * 80)
print("[8/8] 交叉分析")
print("=" * 80)

# 不同用户类型的转化率
print("\n不同用户类型的转化率:")
user_type_conversion = df.groupby('user_type')[labels].mean()
print(user_type_conversion)

# 不同店铺类型的转化率
print("\n不同店铺类型的转化率:")
store_type_conversion = df.groupby('store_type')[labels].mean()
print(store_type_conversion)

# 不同价格区间的转化率
print("\n不同价格区间的转化率:")
price_conversion = df.groupby('price_range')[labels].mean()
print(price_conversion)

# Home vs Search 的转化率
print("\n不同页面场景的转化率:")
context_conversion = df.groupby('page_context')[labels].mean()
print(context_conversion)

# 距离对转化率的影响
print("\n距离对转化率的影响:")
distance_bins = [0, 2, 5, 10, 50]
distance_labels = ['<2km', '2-5km', '5-10km', '>10km']
df['distance_range'] = pd.cut(df['distance'], bins=distance_bins, labels=distance_labels)
distance_conversion = df.groupby('distance_range')[labels].mean()
print(distance_conversion)

print()

# ============================================
# 9. 保存分析报告
# ============================================
print("=" * 80)
print("保存分析报告")
print("=" * 80)

# 创建输出目录
output_dir = Path("analysis_output")
output_dir.mkdir(exist_ok=True)

# 保存统计摘要
with open(output_dir / "data_analysis_summary.txt", "w", encoding="utf-8") as f:
    f.write("=" * 80 + "\n")
    f.write("推荐系统训练数据分析报告\n")
    f.write("=" * 80 + "\n\n")

    f.write(f"数据集: {data_path}\n")
    f.write(f"样本数量: {len(df)}\n")
    f.write(f"特征数量: {df.shape[1]}\n\n")

    f.write("标签分布:\n")
    for label in labels:
        count = df[label].sum()
        ratio = df[label].mean()
        f.write(f"  {label:12s}: {count:4d} ({ratio:6.2%})\n")

    f.write(f"\n页面场景:\n")
    f.write(f"  Home: {context_dist.get('home', 0)} ({context_dist.get('home', 0) / len(df):.2%})\n")
    f.write(f"  Search: {context_dist.get('search', 0)} ({context_dist.get('search', 0) / len(df):.2%})\n")

    f.write(f"\n用户类型分布:\n")
    for user_type, count in df['user_type'].value_counts().items():
        f.write(f"  {user_type}: {count} ({count/len(df):.1%})\n")

    f.write(f"\n店铺类型分布:\n")
    for store_type, count in df['store_type'].value_counts().items():
        f.write(f"  {store_type}: {count} ({count/len(df):.1%})\n")

print(f"分析摘要已保存: {output_dir / 'data_analysis_summary.txt'}")

# 保存详细统计
df[user_features + item_features].describe().to_csv(output_dir / "feature_statistics.csv")
print(f"特征统计已保存: {output_dir / 'feature_statistics.csv'}")

# 保存相关性矩阵
corr_matrix = df[numeric_features].corr()
corr_matrix.to_csv(output_dir / "correlation_matrix.csv")
print(f"相关性矩阵已保存: {output_dir / 'correlation_matrix.csv'}")

print()
print("=" * 80)
print("[完成] 数据分析完成！")
print("=" * 80)
print(f"输出目录: {output_dir.absolute()}")
print()
print("关键发现:")
print(f"1. 样本数量: {len(df)} 条")
print(f"2. Viewed 比例: {df['viewed'].mean():.2%}")
print(f"3. Clicked 比例: {df['clicked'].mean():.2%}")
print(f"4. Purchased 比例: {df['purchased'].mean():.2%}")
print(f"5. 数据来源: 混合（LLM + 本地代码）")
print(f"6. 标签层级关系: {'正确' if purchased_rows['clicked'].mean() == 1.0 else '存在问题'}")
print()
