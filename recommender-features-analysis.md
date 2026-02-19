# 推荐系统特征分析与数据库补充方案

## 📋 目录
- [现有数据库特征分析](#现有数据库特征分析)
- [缺失的关键特征](#缺失的关键特征)
- [需要补充的数据表](#需要补充的数据表)
- [特征工程计算字段](#特征工程计算字段)
- [实施优先级](#实施优先级)
- [快速启动方案](#快速启动方案)

---

## 📊 现有数据库特征分析

### ✅ 已有的核心特征

#### 1. 用户特征 (consumer_profiles)
| 字段 | 类型 | 用途 |
|------|------|------|
| `id` | BIGINT | 用户ID |
| `default_lat`, `default_lng` | DECIMAL | 用户默认位置 |
| `preferences_json` | JSON | 饮食偏好 (dietary) + 搜索半径 (radius) |
| `created_at` | TIMESTAMP | 注册时间 |

#### 2. 店铺特征 (stores + store_types)
| 字段 | 类型 | 用途 |
|------|------|------|
| `id` | BIGINT | 店铺ID |
| `store_name` | VARCHAR | 店铺名称 |
| `lat`, `lng` | DECIMAL | 店铺位置 |
| `type_name` | VARCHAR | 店铺类型 (Bakery, Cafe, Restaurant, etc.) |
| `opening_hours` | VARCHAR | 营业时间 |
| `is_active` | BOOLEAN | 是否营业 |

#### 3. 商品特征 (listings)
| 字段 | 类型 | 用途 |
|------|------|------|
| `id` | BIGINT | 商品ID |
| `store_id` | BIGINT | 所属店铺 |
| `title`, `description` | VARCHAR/TEXT | 商品描述 |
| `original_price`, `rescue_price` | DECIMAL | 原价、折扣价 |
| `pickup_start`, `pickup_end` | TIMESTAMP | 取货时间窗 |
| `expiry_at` | TIMESTAMP | 过期时间 |
| `status` | ENUM | 状态 (ACTIVE, SOLD_OUT, etc.) |

#### 4. 库存特征 (inventory)
| 字段 | 类型 | 用途 |
|------|------|------|
| `listing_id` | BIGINT | 商品ID |
| `qty_available` | INT | 可用数量 |
| `qty_reserved` | INT | 预留数量 |

#### 5. 饮食标签 (dietary_tags + listing_dietary_tags)
- 多对多关系：每个商品可以有多个标签
- 标签类型：Vegetarian, Vegan, Gluten-Free, Halal, Dairy-Free, Nut-Free, Low-Sugar, Organic

#### 6. 交易数据 (orders + order_items)
| 字段 | 类型 | 用途 |
|------|------|------|
| `consumer_id` | BIGINT | 购买用户 |
| `store_id`, `listing_id` | BIGINT | 购买的店铺/商品 |
| `status` | ENUM | 订单状态 (COMPLETED, CANCELLED, etc.) |
| `total_amount` | DECIMAL | 订单金额 |
| `created_at` | TIMESTAMP | 下单时间 |

#### 7. 取货反馈 (pickup_feedback)
| 字段 | 类型 | 用途 |
|------|------|------|
| `order_id` | BIGINT | 订单ID |
| `feedback_review` | TEXT | 文本反馈 |
| `on_time` | BOOLEAN | 是否准时 |

---

## ❌ 缺失的关键特征

### 🔴 高优先级 - 必须补充

#### 问题 1: **缺少用户行为追踪**
- ❌ 没有浏览记录 (views)
- ❌ 没有点击记录 (clicks)
- ❌ 没有搜索记录 (search queries)
- ❌ 没有加入购物车记录

**影响**：
- 无法训练 CTR (Click-Through Rate) 模型
- 无法计算商品流行度
- 搜索排序缺少训练数据

#### 问题 2: **缺少评分系统**
- ❌ 没有店铺评分 (store rating)
- ❌ 没有商品评分 (listing rating)
- ❌ 只有文本反馈，没有量化评分

**影响**：
- 推荐质量难以评估
- 用户信任度低

#### 问题 3: **缺少聚合统计**
- ❌ 用户统计：总订单数、总消费、最后下单时间、偏好类型
- ❌ 商品统计：浏览量、点击量、销量、转化率
- ❌ 店铺统计：总订单数、完成率、准时率、平均评分

**影响**：
- 无法快速获取用户活跃度、商品流行度等特征
- 查询性能低

---

## 🗄️ 需要补充的数据表

### 1. 用户行为追踪表 (user_interactions) 🔴

```sql
CREATE TABLE user_interactions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    consumer_id BIGINT NOT NULL,
    listing_id BIGINT NOT NULL,
    interaction_type ENUM('VIEW', 'CLICK', 'SEARCH', 'ADD_TO_CART') NOT NULL,
    search_query VARCHAR(255),      -- 如果是搜索行为，记录查询词
    session_id VARCHAR(100),        -- 会话 ID
    page_context VARCHAR(50),       -- 'home', 'search', 'store_detail'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (consumer_id) REFERENCES consumer_profiles(id),
    FOREIGN KEY (listing_id) REFERENCES listings(id),
    INDEX idx_consumer_listing (consumer_id, listing_id),
    INDEX idx_search_query (search_query),
    INDEX idx_created_at (created_at)
);
```

**用途**：
- 训练标签：`clicked = 1`, `viewed = 1`
- 计算 CTR：`clicks / views`
- A2 搜索排序：query-listing 相关性
- 用户行为序列建模

**示例数据**：
```sql
INSERT INTO user_interactions (consumer_id, listing_id, interaction_type, search_query, page_context) VALUES
(1, 1, 'VIEW', NULL, 'home'),
(1, 1, 'CLICK', NULL, 'home'),
(2, 3, 'SEARCH', 'breakfast', 'search'),
(2, 3, 'CLICK', 'breakfast', 'search');
```

---

### 2. 店铺评分表 (store_ratings) 🔴

```sql
CREATE TABLE store_ratings (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    store_id BIGINT NOT NULL,
    consumer_id BIGINT NOT NULL,
    order_id BIGINT,                -- 关联订单（可选）
    rating DECIMAL(2,1) CHECK (rating >= 1.0 AND rating <= 5.0),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (store_id) REFERENCES stores(id),
    FOREIGN KEY (consumer_id) REFERENCES consumer_profiles(id),
    FOREIGN KEY (order_id) REFERENCES orders(id),
    INDEX idx_store_avg_rating (store_id, rating),
    UNIQUE KEY unique_order_rating (order_id)  -- 每个订单只能评分一次
);
```

**用途**：
- 计算 `avg_rating`（重要推荐特征）
- 社会认同：高评分店铺优先推荐
- 用户反馈循环

**示例数据**：
```sql
INSERT INTO store_ratings (store_id, consumer_id, order_id, rating, review_text) VALUES
(1, 1, 1, 4.5, 'Great bread, fresh and tasty!'),
(3, 2, 2, 5.0, 'Amazing coffee, will come again'),
(5, 3, 3, 4.0, 'Good dim sum but a bit cold');
```

---

### 3. 商品统计表 (listing_stats) 🔴

```sql
CREATE TABLE listing_stats (
    listing_id BIGINT PRIMARY KEY,
    view_count INT DEFAULT 0,
    click_count INT DEFAULT 0,
    order_count INT DEFAULT 0,
    total_revenue DECIMAL(10,2) DEFAULT 0,
    ctr DECIMAL(5,4),               -- Click-Through Rate
    cvr DECIMAL(5,4),               -- Conversion Rate (orders/clicks)
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (listing_id) REFERENCES listings(id)
);
```

**用途**：
- 流行度特征：`view_count`, `click_count`
- 转化率：`ctr = click_count / view_count`
- 历史销量：`order_count`

**更新触发器**：
```sql
-- 每次有新的 interaction 或 order 时更新统计
-- 可以用定时任务（每小时）批量更新
```

---

### 4. 用户统计表 (consumer_stats) 🔴

```sql
CREATE TABLE consumer_stats (
    consumer_id BIGINT PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_spend DECIMAL(10,2) DEFAULT 0,
    avg_order_value DECIMAL(10,2) DEFAULT 0,
    last_order_at TIMESTAMP,
    favorite_store_type VARCHAR(50),    -- 最常购买的店铺类型
    order_frequency_days DECIMAL(5,2),  -- 平均多少天下一次单
    total_views INT DEFAULT 0,
    total_clicks INT DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (consumer_id) REFERENCES consumer_profiles(id)
);
```

**用途**：
- 用户活跃度：`total_orders`, `last_order_at`
- 用户价值：`total_spend`, `avg_order_value`
- 用户偏好：`favorite_store_type`
- 流失预测：`last_order_at` 太久 → 需要唤回

---

### 5. 店铺统计表 (store_stats) 🟡

```sql
CREATE TABLE store_stats (
    store_id BIGINT PRIMARY KEY,
    total_orders INT DEFAULT 0,
    total_revenue DECIMAL(10,2) DEFAULT 0,
    avg_rating DECIMAL(2,1),
    rating_count INT DEFAULT 0,
    completion_rate DECIMAL(5,2),      -- 订单完成率 %
    on_time_rate DECIMAL(5,2),         -- 准时率 %
    cancellation_rate DECIMAL(5,2),    -- 取消率 %
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (store_id) REFERENCES stores(id)
);
```

**用途**：
- 店铺质量：`avg_rating`, `completion_rate`, `on_time_rate`
- 店铺流行度：`total_orders`, `total_revenue`

---

### 6. 用户-店铺交互表 (user_store_interactions) 🟡

```sql
CREATE TABLE user_store_interactions (
    consumer_id BIGINT NOT NULL,
    store_id BIGINT NOT NULL,
    order_count INT DEFAULT 0,
    total_spend DECIMAL(10,2) DEFAULT 0,
    last_order_at TIMESTAMP,
    avg_rating DECIMAL(2,1),

    PRIMARY KEY (consumer_id, store_id),
    FOREIGN KEY (consumer_id) REFERENCES consumer_profiles(id),
    FOREIGN KEY (store_id) REFERENCES stores(id)
);
```

**用途**：
- 用户-店铺亲和度：`order_count`, `total_spend`
- 回头客识别：`order_count > 0`
- 协同过滤特征

---

### 7. 搜索日志表 (search_logs) 🟢

```sql
CREATE TABLE search_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    consumer_id BIGINT,
    query_text VARCHAR(255) NOT NULL,
    result_count INT,
    clicked_listing_id BIGINT,          -- 用户点击了哪个结果
    click_position INT,                  -- 点击的位置（第几个）
    session_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (consumer_id) REFERENCES consumer_profiles(id),
    FOREIGN KEY (clicked_listing_id) REFERENCES listings(id),
    INDEX idx_query (query_text),
    INDEX idx_created_at (created_at)
);
```

**用途**：
- A2 搜索排序的训练数据
- 点击位置偏差校正
- 搜索热词统计

---

## 🧮 特征工程计算字段

这些特征可以在模型训练时动态计算，不需要存储在数据库中：

### 1. 距离特征
```python
# 使用 Haversine 公式计算距离（单位：km）
from math import radians, cos, sin, asin, sqrt

def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    km = 6371 * c
    return km

distance = haversine(user_lat, user_lng, store_lat, store_lng)
```

### 2. 价格特征
```python
# 折扣率
discount_rate = (original_price - rescue_price) / original_price

# 价格区间（分桶）
price_bucket = '0-5' if rescue_price <= 5 else \
               '5-10' if rescue_price <= 10 else \
               '10-20' if rescue_price <= 20 else '20+'
```

### 3. 时间特征
```python
from datetime import datetime

now = datetime.now()

# 距离取货开始的时间（小时）
time_until_pickup_start = (pickup_start - now).total_seconds() / 3600

# 距离过期的时间（小时）
time_until_expiry = (expiry_at - now).total_seconds() / 3600

# 取货时间窗长度（小时）
pickup_window_duration = (pickup_end - pickup_start).total_seconds() / 3600

# 星期几（0=Monday, 6=Sunday）
day_of_week = now.weekday()

# 是否周末
is_weekend = 1 if day_of_week >= 5 else 0

# 一天中的小时
hour_of_day = now.hour

# 时间段（早餐/午餐/晚餐/夜宵）
time_period = 'breakfast' if 6 <= hour_of_day < 11 else \
              'lunch' if 11 <= hour_of_day < 14 else \
              'dinner' if 17 <= hour_of_day < 21 else \
              'snack'
```

### 4. 用户特征
```python
# 用户注册天数
days_since_registration = (now - user_created_at).days

# 用户最后下单距今天数
days_since_last_order = (now - user_last_order_at).days if user_last_order_at else 999

# 用户活跃度标签
user_activity = 'new' if total_orders == 0 else \
                'active' if days_since_last_order <= 7 else \
                'at_risk' if days_since_last_order <= 30 else \
                'churned'
```

### 5. 饮食偏好匹配
```python
# 用户偏好与商品标签的交集数量
user_dietary_prefs = set(user['preferences_json']['dietary'])
listing_tags = set([tag.tag_name for tag in listing.dietary_tags])
dietary_match_count = len(user_dietary_prefs & listing_tags)

# 匹配得分（归一化）
dietary_match_score = dietary_match_count / len(user_dietary_prefs) if user_dietary_prefs else 0
```

### 6. 距离偏好匹配
```python
# 是否在用户设定的搜索半径内
user_radius = user['preferences_json']['radius']
within_radius = 1 if distance <= user_radius else 0
```

### 7. 交互特征（需要从统计表获取）
```python
# 用户是否曾在该店铺下单
user_has_ordered_from_store = 1 if user_store_order_count > 0 else 0

# 用户在该店铺类型的订单数
user_store_type_order_count = <从 orders + stores 聚合>

# 用户对该店铺的熟悉度
user_store_familiarity = min(user_store_order_count / 10, 1.0)  # 归一化到 [0,1]
```

### 8. A2 搜索特征（仅搜索排序使用）
```python
# 查询词与商品标题的文本相似度
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def text_similarity(query, title):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([query, title])
    return cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

query_title_similarity = text_similarity(search_query, listing_title)

# 查询词是否包含店铺类型
query_store_type_match = 1 if store_type.lower() in search_query.lower() else 0

# 查询词是否包含饮食标签
query_dietary_match = 1 if any(tag.lower() in search_query.lower() for tag in listing_tags) else 0

# BM25 得分（进阶）
# 需要预先建立 listing 的倒排索引
bm25_score = calculate_bm25(search_query, listing_title)
```

---

## 📊 完整特征列表

### A1 (Homepage "For You") 特征

| 类别 | 特征名 | 来源 | 备注 |
|------|--------|------|------|
| **用户特征** | user_id | consumer_profiles | ID特征 |
| | user_lat, user_lng | consumer_profiles | 位置 |
| | user_total_orders | consumer_stats 🔴 | 历史订单数 |
| | user_total_spend | consumer_stats 🔴 | 历史消费 |
| | user_days_since_last_order | consumer_stats 🔴 | 活跃度 |
| | user_favorite_store_type | consumer_stats 🔴 | 偏好 |
| | days_since_registration | 计算 | 新老用户 |
| **商品特征** | listing_id | listings | ID特征 |
| | store_id | listings | ID特征 |
| | store_type | store_types | 类别特征 |
| | rescue_price | listings | 价格 |
| | original_price | listings | 原价 |
| | discount_rate | 计算 | 折扣力度 |
| | qty_available | inventory | 库存 |
| | listing_view_count | listing_stats 🔴 | 流行度 |
| | listing_ctr | listing_stats 🔴 | 点击率 |
| | listing_order_count | listing_stats 🔴 | 销量 |
| | store_avg_rating | store_stats 🟡 | 店铺评分 |
| | store_total_orders | store_stats 🟡 | 店铺流行度 |
| **上下文特征** | distance | 计算 | 距离 |
| | within_radius | 计算 | 是否在半径内 |
| | time_until_pickup_start | 计算 | 距取货时间 |
| | time_until_expiry | 计算 | 距过期时间 |
| | pickup_window_duration | 计算 | 取货窗口长度 |
| | day_of_week | 计算 | 星期 |
| | hour_of_day | 计算 | 小时 |
| | is_weekend | 计算 | 是否周末 |
| | time_period | 计算 | 早/午/晚餐 |
| **交互特征** | dietary_match_count | 计算 | 饮食偏好匹配 |
| | user_has_ordered_from_store | user_store_interactions 🟡 | 是否回头客 |
| | user_store_order_count | user_store_interactions 🟡 | 在该店订单数 |
| | user_store_type_order_count | 聚合计算 | 在该类型店铺订单数 |

### A2 (Search Ranking) 额外特征

| 类别 | 特征名 | 来源 | 备注 |
|------|--------|------|------|
| **搜索特征** | search_query | 用户输入 | 查询词 |
| | query_title_similarity | 计算 | 文本相似度 |
| | query_store_type_match | 计算 | 是否匹配类型 |
| | query_dietary_match | 计算 | 是否匹配标签 |
| | tfidf_score | 计算 | TF-IDF 得分 |
| | bm25_score | 计算（可选） | BM25 得分 |

---

## 🎯 实施优先级

### Phase 1: 最小可行产品 (MVP) - 1周

**目标**：使用现有数据训练基础推荐模型

✅ **无需补充数据，立即可用的特征**：
```python
X_features = [
    # 价格
    'rescue_price', 'original_price', 'discount_rate',

    # 距离
    'distance', 'within_radius',

    # 时间
    'time_until_pickup_start', 'time_until_expiry', 'pickup_window_duration',
    'day_of_week', 'hour_of_day', 'is_weekend',

    # 店铺类型（OneHot Encoding）
    'store_type_bakery', 'store_type_cafe', 'store_type_restaurant',
    'store_type_supermarket', 'store_type_coffee_shop',

    # 库存
    'qty_available',

    # 饮食偏好匹配
    'dietary_match_count',
]

# 标签：用户是否购买（从 orders 表获取）
y = 'purchased'  # 1 if order exists, 0 otherwise
```

**训练策略**：
1. 为每个用户生成候选集（所有 ACTIVE 的 listings）
2. 标记已购买的为正样本 (y=1)
3. 未购买的为负样本 (y=0)
4. 训练 LightGBM 分类器

**评估指标**：
- AUC-ROC
- Precision@K (前 K 个推荐中有多少被点击/购买)
- Recall@K

---

### Phase 2: 增强模型质量 - 2周

**补充数据**：

🔴 **优先 1: 用户行为追踪**
```sql
CREATE TABLE user_interactions (...);
```

**实施**：
- 前端埋点：记录 VIEW, CLICK 事件
- 后端 API：`POST /api/interactions` 接收埋点数据

**新增特征**：
```python
# 从 listing_stats 获取
'listing_view_count',
'listing_click_count',
'listing_ctr',

# 从 user_interactions 获取
'user_viewed_listing',  # 用户是否浏览过该商品
'user_clicked_listing',  # 用户是否点击过该商品
```

**新增标签**：
```python
# 除了 purchased，还可以训练点击预测模型
y_click = 'clicked'  # 1 if clicked, 0 otherwise
```

---

🔴 **优先 2: 用户和商品统计**
```sql
CREATE TABLE consumer_stats (...);
CREATE TABLE listing_stats (...);
```

**实施**：
- 每小时运行定时任务聚合统计
- 或使用 Materialized View（如果数据库支持）

**新增特征**：
```python
# 用户特征
'user_total_orders',
'user_total_spend',
'user_days_since_last_order',

# 商品特征
'listing_order_count',
'listing_total_revenue',
```

---

### Phase 3: 评分系统 - 1周

🟡 **添加评分功能**：
```sql
CREATE TABLE store_ratings (...);
CREATE TABLE store_stats (...);
```

**实施**：
- 订单完成后，提示用户评分
- 前端：星级评分 UI
- 后端：`POST /api/ratings`

**新增特征**：
```python
'store_avg_rating',
'store_rating_count',
'store_completion_rate',
'store_on_time_rate',
```

---

### Phase 4: 搜索优化 (A2) - 2周

🟢 **添加搜索功能**：
```sql
CREATE TABLE search_logs (...);
```

**实施**：
- 前端：搜索框 + 搜索结果页
- 后端：
  - `GET /api/listings/search?q=breakfast`
  - 记录搜索日志
  - 应用搜索排序模型

**新增特征**（A2 专用）：
```python
'query_title_similarity',
'query_store_type_match',
'query_dietary_match',
'tfidf_score',
```

**A2 排序模型**：
- 使用 LightGBM Ranker
- 训练数据：从 search_logs 获取 (query, listing, clicked)
- Loss：LambdaRank 或 RankNet

---

## 🚀 快速启动方案

### 方案 A：用现有数据立即训练

**优点**：
- 无需修改数据库
- 可以立即验证推荐算法

**缺点**：
- 特征有限
- 无法优化点击率

**代码示例**：
```python
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.model_selection import train_test_split
from math import radians, cos, sin, asin, sqrt

# 1. 读取数据
consumers = pd.read_sql("SELECT * FROM consumer_profiles", conn)
listings = pd.read_sql("""
    SELECT l.*, s.lat as store_lat, s.lng as store_lng,
           st.type_name as store_type
    FROM listings l
    JOIN stores s ON l.store_id = s.id
    JOIN store_types st ON s.supplier_id = st.supplier_id
    WHERE l.status = 'ACTIVE'
""", conn)
orders = pd.read_sql("SELECT consumer_id, store_id FROM orders WHERE status = 'COMPLETED'", conn)

# 2. 生成训练样本：用户 x 商品 的笛卡尔积
samples = []
for user in consumers.itertuples():
    for listing in listings.itertuples():
        # 计算距离
        distance = haversine(user.default_lat, user.default_lng,
                            listing.store_lat, listing.store_lng)

        # 标签：是否购买
        purchased = 1 if ((orders['consumer_id'] == user.id) &
                         (orders['store_id'] == listing.store_id)).any() else 0

        samples.append({
            'user_id': user.id,
            'listing_id': listing.id,
            'distance': distance,
            'rescue_price': listing.rescue_price,
            'discount_rate': (listing.original_price - listing.rescue_price) / listing.original_price,
            'store_type': listing.store_type,
            'purchased': purchased
        })

df = pd.DataFrame(samples)

# 3. 特征工程
df = pd.get_dummies(df, columns=['store_type'])

# 4. 训练模型
X = df.drop(['user_id', 'listing_id', 'purchased'], axis=1)
y = df['purchased']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LGBMClassifier(n_estimators=100, max_depth=5)
model.fit(X_train, y_train)

# 5. 评估
from sklearn.metrics import roc_auc_score
y_pred = model.predict_proba(X_test)[:, 1]
print(f"AUC: {roc_auc_score(y_test, y_pred)}")
```

---

### 方案 B：先补充核心表，再训练

**实施步骤**：

1. **Week 1**: 创建 `user_interactions` + `listing_stats` + `consumer_stats`
2. **Week 2**: 前端埋点，收集 1 周数据
3. **Week 3**: 用增强特征训练模型
4. **Week 4**: 上线 A/B 测试

**预期提升**：
- AUC 从 0.65 提升到 0.75+
- CTR 提升 20-30%

---

## 📈 模型训练流程

### 1. 数据准备

```python
# 从数据库获取特征
def prepare_features(consumer_id, listing_id, search_query=None):
    """
    为单个 (user, listing) 对准备特征
    """
    # 用户特征
    user = get_consumer(consumer_id)
    user_stats = get_consumer_stats(consumer_id)

    # 商品特征
    listing = get_listing(listing_id)
    listing_stats = get_listing_stats(listing_id)
    store = get_store(listing.store_id)
    store_stats = get_store_stats(store.id)

    # 计算特征
    features = {
        # 用户
        'user_total_orders': user_stats.total_orders,
        'user_days_since_last_order': (now - user_stats.last_order_at).days,

        # 商品
        'rescue_price': listing.rescue_price,
        'discount_rate': (listing.original_price - listing.rescue_price) / listing.original_price,
        'listing_view_count': listing_stats.view_count,
        'listing_ctr': listing_stats.ctr,
        'store_avg_rating': store_stats.avg_rating,

        # 上下文
        'distance': haversine(user.default_lat, user.default_lng, store.lat, store.lng),
        'time_until_pickup_start': (listing.pickup_start - now).total_seconds() / 3600,
        'day_of_week': now.weekday(),
        'hour_of_day': now.hour,

        # 交互
        'dietary_match_count': len(set(user.preferences['dietary']) & set(listing.dietary_tags)),
    }

    # A2: 搜索特征
    if search_query:
        features['query_title_similarity'] = text_similarity(search_query, listing.title)
        features['query_store_type_match'] = 1 if store.type_name.lower() in search_query.lower() else 0

    return features
```

### 2. 训练数据生成

```python
# 生成训练样本
def generate_training_data(start_date, end_date):
    """
    从历史交互数据生成训练样本
    """
    # 正样本：用户点击/购买的商品
    positive_samples = db.query("""
        SELECT consumer_id, listing_id, 1 as label, created_at
        FROM user_interactions
        WHERE interaction_type IN ('CLICK', 'ADD_TO_CART')
          AND created_at BETWEEN :start AND :end

        UNION

        SELECT o.consumer_id, oi.listing_id, 1 as label, o.created_at
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        WHERE o.status = 'COMPLETED'
          AND o.created_at BETWEEN :start AND :end
    """, start=start_date, end=end_date)

    # 负样本：用户浏览但未点击的商品（随机采样）
    negative_samples = db.query("""
        SELECT v.consumer_id, v.listing_id, 0 as label, v.created_at
        FROM user_interactions v
        LEFT JOIN user_interactions c
          ON v.consumer_id = c.consumer_id
          AND v.listing_id = c.listing_id
          AND c.interaction_type IN ('CLICK', 'ADD_TO_CART')
        WHERE v.interaction_type = 'VIEW'
          AND c.id IS NULL
          AND v.created_at BETWEEN :start AND :end
        ORDER BY RAND()
        LIMIT :limit
    """, start=start_date, end=end_date, limit=len(positive_samples) * 3)

    # 合并
    samples = pd.concat([positive_samples, negative_samples])

    # 为每个样本准备特征
    X = samples.apply(lambda row: prepare_features(row['consumer_id'], row['listing_id']), axis=1)
    y = samples['label']

    return X, y
```

### 3. 模型训练

```python
from lightgbm import LGBMClassifier, LGBMRanker

# A1: 点击预测模型
def train_ctr_model(X_train, y_train):
    model = LGBMClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.05,
        num_leaves=31,
        min_child_samples=20,
        objective='binary',
        metric='auc'
    )
    model.fit(X_train, y_train)
    return model

# A2: 搜索排序模型
def train_ranking_model(X_train, y_train, query_groups):
    """
    query_groups: 每个 query 的样本数量
    例如：[5, 10, 8] 表示前 5 个样本属于 query1，接下来 10 个属于 query2，等等
    """
    model = LGBMRanker(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.05,
        objective='lambdarank',
        metric='ndcg'
    )
    model.fit(X_train, y_train, group=query_groups)
    return model
```

### 4. 在线预测

```python
# A1: Homepage 推荐
def recommend_for_homepage(consumer_id, top_k=20):
    # 获取候选商品
    candidates = get_active_listings()

    # 为每个候选商品准备特征
    features = [prepare_features(consumer_id, listing.id) for listing in candidates]
    X = pd.DataFrame(features)

    # 预测点击概率
    scores = ctr_model.predict_proba(X)[:, 1]

    # 排序并返回 Top-K
    top_indices = scores.argsort()[-top_k:][::-1]
    return [candidates[i] for i in top_indices]

# A2: 搜索排序
def search_and_rank(consumer_id, query, top_k=20):
    # 1. 召回：基于文本相似度筛选候选
    candidates = search_by_text(query, top_n=100)

    # 2. 排序：用 Ranker 模型重排
    features = [prepare_features(consumer_id, listing.id, query) for listing in candidates]
    X = pd.DataFrame(features)

    scores = ranking_model.predict(X)

    # 返回 Top-K
    top_indices = scores.argsort()[-top_k:][::-1]
    return [candidates[i] for i in top_indices]
```

---

## 🧪 A/B 测试方案

### 实验设计

**对照组（Control）**：
- 规则排序：距离 + 取货时间 + 价格

**实验组（Treatment）**：
- ML 排序：LightGBM 模型预测分数

**分流**：
- 按 user_id hash 分流：50% vs 50%

**指标**：
| 指标 | 定义 | 目标 |
|------|------|------|
| CTR | 点击数 / 曝光数 | +10% |
| CVR | 订单数 / 点击数 | +5% |
| GMV | 总交易额 | +15% |
| 人均订单数 | 订单数 / 活跃用户数 | +8% |

---

## 📚 总结

### 立即可做（MVP）
1. ✅ 使用现有数据训练基础模型
2. ✅ 特征：距离、价格、时间、店铺类型、饮食匹配
3. ✅ 标签：是否购买（从 orders 表）

### 短期补充（1-2周）
1. 🔴 `user_interactions` - 记录浏览/点击
2. 🔴 `listing_stats` - 商品统计
3. 🔴 `consumer_stats` - 用户统计

### 中期优化（3-4周）
1. 🟡 `store_ratings` - 评分系统
2. 🟡 `store_stats` - 店铺统计
3. 🟡 `user_store_interactions` - 用户-店铺交互

### 长期规划（1-2月）
1. 🟢 `search_logs` - 搜索优化
2. 🟢 深度学习模型：Two-Tower, DSSM
3. 🟢 实时推荐：Spark Streaming

---

## 🔗 参考资料

- [LightGBM Documentation](https://lightgbm.readthedocs.io/)
- [推荐系统实践（项亮）](https://book.douban.com/subject/10769749/)
- [深度学习推荐系统](https://github.com/shenweichen/DeepCTR)
