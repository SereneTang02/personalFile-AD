# 推荐系统训练数据集说明

## 📂 文件结构

```
trainData/
├── train_data_batch_01.csv    # 批次 1 训练数据 (249 样本)
├── train_data_batch_02.csv    # 批次 2 训练数据 (256 样本)
├── train_data_batch_03.csv    # 批次 3 训练数据 (256 样本)
├── train_data_batch_04.csv    # 批次 4 训练数据 (256 样本)
├── train_data_batch_05.csv    # 批次 5 训练数据 (200 样本)
├── train_data_batch_06.csv    # 批次 6 训练数据 (233 样本)
├── train_data_batch_07.csv    # 批次 7 训练数据 (210 样本)
├── train_data_batch_08.csv    # 批次 8 训练数据 (297 样本)
├── train_data_batch_09.csv    # 批次 9 训练数据 (251 样本)
├── train_data_batch_10.csv    # 批次 10 训练数据 (283 样本)
└── train_data_all.csv         # 所有数据合集 (2491 样本)
```

## 📊 数据统计

- **总样本数**: 2,491 条
- **用户数**: 100 个独立用户
- **商品数**: 200 个独立商品
- **标签分布**:
  - Viewed: 441 (17.70%)
  - Clicked: 47 (1.89%)
  - Purchased: 3 (0.12%)
- **页面上下文**:
  - Home (个性化推荐): ~70%
  - Search (搜索排序): ~30%

## 🗂️ 数据格式

每一行代表一个 **(用户, 商品)** 对，包含以下 48 列：

### 1. 用户特征 (User Features) - 9 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `user_id` | int | 用户ID | 82 |
| `user_lat` | float | 用户纬度 | 1.32684 |
| `user_lng` | float | 用户经度 | 103.89484 |
| `user_total_orders` | int | 历史总订单数 | 12 |
| `user_total_spend` | float | 历史总消费 (SGD) | 85.62 |
| `user_avg_order_value` | float | 平均订单金额 | 7.14 |
| `user_days_since_last_order` | int | 距上次下单天数 | 52 |
| `user_days_since_registration` | int | 注册天数 | 330 |
| `user_favorite_store_type` | str | 最喜欢的店铺类型 | Supermarket |

### 2. 商品/店铺特征 (Item/Store Features) - 17 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `listing_id` | int | 商品ID | 29 |
| `store_id` | int | 店铺ID | 22 |
| `store_type` | str | 店铺类型 | Restaurant |
| `store_lat` | float | 店铺纬度 | 1.430114 |
| `store_lng` | float | 店铺经度 | 103.876489 |
| `original_price` | float | 原价 (SGD) | 26.87 |
| `rescue_price` | float | 折扣价 (SGD) | 6.44 |
| `discount_rate` | float | 折扣率 | 0.76 |
| `qty_available` | int | 可用库存 | 5 |
| `listing_view_count` | int | 商品浏览量 | 74 |
| `listing_click_count` | int | 商品点击量 | 4 |
| `listing_order_count` | int | 商品销量 | 69 |
| `listing_ctr` | float | 商品点击率 | 0.0634 |
| `store_avg_rating` | float | 店铺平均评分 (1-5) | 4.9 |
| `store_total_orders` | int | 店铺总订单数 | 350 |
| `store_completion_rate` | float | 订单完成率 | 0.96 |
| `store_on_time_rate` | float | 准时率 | 0.89 |

### 3. 上下文特征 (Context Features) - 9 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `distance` | float | 用户到店铺距离 (km) | 11.66 |
| `within_radius` | int | 是否在用户半径内 (0/1) | 0 |
| `day_of_week` | int | 星期几 (0=Mon, 6=Sun) | 4 |
| `hour_of_day` | int | 一天中的小时 (0-23) | 21 |
| `is_weekend` | int | 是否周末 (0/1) | 0 |
| `time_period` | str | 时间段 | snack |
| `time_until_pickup_start` | float | 距取货开始时间 (小时) | 5.0 |
| `time_until_expiry` | float | 距过期时间 (小时) | 6.0 |
| `pickup_window_duration` | float | 取货窗口长度 (小时) | 2.1 |

**时间段说明**:
- `breakfast`: 6:00 - 11:00
- `lunch`: 11:00 - 14:00
- `dinner`: 17:00 - 21:00
- `snack`: 其他时间

### 4. 交互特征 (Interaction Features) - 4 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `dietary_match_count` | int | 用户饮食偏好匹配数 | 2 |
| `user_has_ordered_from_store` | int | 是否在该店铺下过单 (0/1) | 1 |
| `user_store_order_count` | int | 在该店铺的订单数 | 4 |
| `user_store_type_order_count` | int | 在该类型店铺的订单数 | 4 |

### 5. 搜索特征 (Search Features) - 4 列 [仅 A2 使用]

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `search_query` | str | 搜索查询词 | halal |
| `query_title_similarity` | float | 查询与标题相似度 | 0.4 |
| `query_store_type_match` | int | 是否匹配店铺类型 (0/1) | 0 |
| `query_dietary_match` | int | 是否匹配饮食标签 (0/1) | 1 |

**注意**: 对于 `page_context == 'home'` 的样本，这些列为空或 0

### 6. 标签 (Labels) - 3 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `viewed` | int | 是否浏览 (0/1) | 0 |
| `clicked` | int | 是否点击 (0/1) | 0 |
| `purchased` | int | 是否购买 (0/1) | 0 |

**层级关系**: `purchased` ⊆ `clicked` ⊆ `viewed`

### 7. 元数据 (Metadata) - 2 列

| 列名 | 类型 | 说明 | 示例值 |
|------|------|------|--------|
| `page_context` | str | 页面上下文 | search |
| `batch_id` | int | 批次ID (1-10) | 1 |

**页面上下文说明**:
- `home`: A1 场景 - 个性化推荐 (Homepage "For You")
- `search`: A2 场景 - 搜索结果排序

## 🎯 使用方法

### 加载数据

```python
import pandas as pd

# 加载所有数据
df = pd.read_csv('train_data_all.csv')

# 或者加载单个批次
df_batch_1 = pd.read_csv('train_data_batch_01.csv')
```

### 分离 A1 和 A2 数据

```python
# A1: Homepage 推荐
df_home = df[df['page_context'] == 'home'].copy()

# A2: 搜索排序
df_search = df[df['page_context'] == 'search'].copy()
```

### 准备训练数据

#### 方案 1: 统一模型 (A1 + A2)

```python
# 特征列（包含所有特征）
feature_cols = [
    # 用户特征
    'user_total_orders', 'user_total_spend', 'user_avg_order_value',
    'user_days_since_last_order', 'user_days_since_registration',

    # 商品特征
    'original_price', 'rescue_price', 'discount_rate', 'qty_available',
    'listing_view_count', 'listing_click_count', 'listing_order_count', 'listing_ctr',
    'store_avg_rating', 'store_total_orders', 'store_completion_rate', 'store_on_time_rate',

    # 上下文特征
    'distance', 'within_radius', 'day_of_week', 'hour_of_day', 'is_weekend',
    'time_until_pickup_start', 'time_until_expiry', 'pickup_window_duration',

    # 交互特征
    'dietary_match_count', 'user_has_ordered_from_store',
    'user_store_order_count', 'user_store_type_order_count',

    # 搜索特征 (A1 场景下为 0)
    'query_title_similarity', 'query_store_type_match', 'query_dietary_match',
]

# 类别特征需要编码
categorical_cols = ['user_favorite_store_type', 'store_type', 'time_period']

# OneHot 编码
df_encoded = pd.get_dummies(df, columns=categorical_cols)

# 更新特征列（加上编码后的列）
encoded_feature_cols = [col for col in df_encoded.columns
                       if col.startswith(tuple(categorical_cols)) or col in feature_cols]

X = df_encoded[encoded_feature_cols]
y = df_encoded['purchased']  # 或 'clicked', 'viewed'

# 训练测试分割
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
```

#### 方案 2: 分离模型 (A1 独立 / A2 独立)

```python
# A1 模型特征（不包括搜索特征）
a1_feature_cols = [col for col in feature_cols
                   if not col.startswith('query_')]

# A2 模型特征（包括所有特征）
a2_feature_cols = feature_cols  # 使用全部特征

# 准备 A1 数据
df_home_encoded = pd.get_dummies(df_home, columns=categorical_cols)
X_home = df_home_encoded[a1_feature_cols + [col for col in df_home_encoded.columns
                                             if col.startswith(tuple(categorical_cols))]]
y_home = df_home_encoded['clicked']  # A1 优化点击率

# 准备 A2 数据
df_search_encoded = pd.get_dummies(df_search, columns=categorical_cols)
X_search = df_search_encoded[a2_feature_cols + [col for col in df_search_encoded.columns
                                                 if col.startswith(tuple(categorical_cols))]]
y_search = df_search_encoded['clicked']  # A2 优化搜索点击
```

### 训练模型

#### LightGBM 分类器 (CTR 预测)

```python
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score, classification_report

# 训练模型
model = LGBMClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.05,
    num_leaves=31,
    min_child_samples=20,
    objective='binary',
    metric='auc',
    random_state=42
)

model.fit(X_train, y_train)

# 预测
y_pred_proba = model.predict_proba(X_test)[:, 1]
y_pred = model.predict(X_test)

# 评估
print(f"AUC-ROC: {roc_auc_score(y_test, y_pred_proba):.4f}")
print(classification_report(y_test, y_pred))

# 特征重要性
import matplotlib.pyplot as plt
feature_importance = pd.DataFrame({
    'feature': X_train.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n特征重要性 Top 20:")
print(feature_importance.head(20))
```

#### LightGBM Ranker (搜索排序)

```python
from lightgbm import LGBMRanker

# 准备 Ranker 数据（需要 group 信息）
# 每个 search_query 是一个 group
df_search['group'] = df_search.groupby('search_query').ngroup()
groups = df_search.groupby('group').size().values

# 训练 Ranker
ranker = LGBMRanker(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.05,
    objective='lambdarank',
    metric='ndcg',
    random_state=42
)

ranker.fit(X_search, y_search, group=groups)
```

## 🔍 数据探索

### 查看数据分布

```python
# 用户活跃度分布
df['user_total_orders'].value_counts().sort_index().plot(kind='bar')
plt.title('用户订单数分布')
plt.xlabel('订单数')
plt.ylabel('用户数')
plt.show()

# 价格分布
df['rescue_price'].hist(bins=30)
plt.title('Rescue Price 分布')
plt.xlabel('价格 (SGD)')
plt.ylabel('频次')
plt.show()

# 距离分布
df['distance'].hist(bins=30)
plt.title('用户到店铺距离分布')
plt.xlabel('距离 (km)')
plt.ylabel('频次')
plt.show()
```

### 标签相关性分析

```python
# 点击率 vs 特征的相关性
correlation = df[feature_cols + ['clicked']].corr()['clicked'].sort_values(ascending=False)
print("与点击率最相关的特征:")
print(correlation.head(15))
```

## ⚠️ 注意事项

1. **类别不平衡**: `purchased` 标签严重不平衡 (0.12%)
   - 建议使用 `clicked` 作为主要训练目标
   - 或者使用过采样 (SMOTE) / 欠采样技术
   - 或者调整 `scale_pos_weight` 参数

2. **搜索特征缺失**: `page_context == 'home'` 的样本中，搜索特征为 0
   - 模型会自动学习在不同场景下忽略不相关特征
   - 或者分别训练 A1 和 A2 模型

3. **特征缩放**: 数值特征范围差异较大
   - LightGBM/XGBoost 不需要特征缩放
   - 如果使用神经网络，需要进行标准化

4. **数据泄露**: 训练时注意不要使用未来信息
   - `listing_view_count`, `listing_click_count` 等统计特征应该基于历史数据

## 📝 建议的训练流程

### Step 1: 探索性数据分析 (EDA)
```python
# 查看数据分布、缺失值、异常值
df.info()
df.describe()
df.isnull().sum()
```

### Step 2: 特征工程
```python
# 创建新特征
df['price_per_qty'] = df['rescue_price'] / df['qty_available']
df['user_activity_level'] = pd.cut(df['user_total_orders'], bins=[0, 2, 5, 10, 100], labels=['new', 'medium', 'active', 'power'])
```

### Step 3: 训练基础模型
```python
# 先用所有特征训练，观察特征重要性
```

### Step 4: 特征选择
```python
# 移除重要性低的特征，减少过拟合
```

### Step 5: 超参数调优
```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [5, 6, 7],
    'learning_rate': [0.01, 0.05, 0.1],
}

grid_search = GridSearchCV(model, param_grid, cv=5, scoring='roc_auc')
grid_search.fit(X_train, y_train)
```

### Step 6: 模型评估
```python
# 除了 AUC，还要看 Precision@K, Recall@K
```

## 📚 参考资料

- [推荐系统特征分析文档](../../recommender-features-analysis.md)
- [LightGBM 文档](https://lightgbm.readthedocs.io/)
- [推荐系统实践](https://book.douban.com/subject/10769749/)
