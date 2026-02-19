Below is the **full English translation** of your document
**“推荐系统特征分析与数据库补充方案”**, based on the uploaded file
`recommender-features.md`

------

# Recommendation System Feature Analysis and Database Extension Plan

## 📋 Table of Contents

- [Analysis of Existing Database Features](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#analysis-of-existing-database-features)
- [Missing Critical Features](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#missing-critical-features)
- [Additional Tables Required](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#additional-tables-required)
- [Feature Engineering Computed Fields](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#feature-engineering-computed-fields)
- [Implementation Priorities](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#implementation-priorities)
- [Quick Start Options](https://chatgpt.com/c/697d5583-9a80-839e-bfe3-bbd1b6d3c7f7#quick-start-options)

------

## 📊 Analysis of Existing Database Features

### ✅ Existing Core Features

#### 1. User Features (`consumer_profiles`)

| Field                        | Type      | Purpose                             |
| ---------------------------- | --------- | ----------------------------------- |
| `id`                         | BIGINT    | User ID                             |
| `default_lat`, `default_lng` | DECIMAL   | User default location               |
| `preferences_json`           | JSON      | Dietary preferences + search radius |
| `created_at`                 | TIMESTAMP | Registration time                   |

------

#### 2. Store Features (`stores` + `store_types`)

| Field           | Type    | Purpose                                     |
| --------------- | ------- | ------------------------------------------- |
| `id`            | BIGINT  | Store ID                                    |
| `store_name`    | VARCHAR | Store name                                  |
| `lat`, `lng`    | DECIMAL | Store location                              |
| `type_name`     | VARCHAR | Store type (Bakery, Cafe, Restaurant, etc.) |
| `opening_hours` | VARCHAR | Business hours                              |
| `is_active`     | BOOLEAN | Whether the store is active                 |

------

#### 3. Item Features (`listings`)

| Field                            | Type           | Purpose                         |
| -------------------------------- | -------------- | ------------------------------- |
| `id`                             | BIGINT         | Listing ID                      |
| `store_id`                       | BIGINT         | Associated store                |
| `title`, `description`           | VARCHAR / TEXT | Item description                |
| `original_price`, `rescue_price` | DECIMAL        | Original and discounted price   |
| `pickup_start`, `pickup_end`     | TIMESTAMP      | Pickup time window              |
| `expiry_at`                      | TIMESTAMP      | Expiry time                     |
| `status`                         | ENUM           | Status (ACTIVE, SOLD_OUT, etc.) |

------

#### 4. Inventory Features (`inventory`)

| Field           | Type   | Purpose            |
| --------------- | ------ | ------------------ |
| `listing_id`    | BIGINT | Listing ID         |
| `qty_available` | INT    | Available quantity |
| `qty_reserved`  | INT    | Reserved quantity  |

------

#### 5. Dietary Tags (`dietary_tags` + `listing_dietary_tags`)

- Many-to-many relationship: each listing can have multiple tags
- Tag types include: Vegetarian, Vegan, Gluten-Free, Halal, Dairy-Free, Nut-Free, Low-Sugar, Organic

------

#### 6. Transaction Data (`orders` + `order_items`)

| Field                    | Type      | Purpose                                   |
| ------------------------ | --------- | ----------------------------------------- |
| `consumer_id`            | BIGINT    | Purchasing user                           |
| `store_id`, `listing_id` | BIGINT    | Purchased store / item                    |
| `status`                 | ENUM      | Order status (COMPLETED, CANCELLED, etc.) |
| `total_amount`           | DECIMAL   | Order amount                              |
| `created_at`             | TIMESTAMP | Order time                                |

------

#### 7. Pickup Feedback (`pickup_feedback`)

| Field             | Type    | Purpose                    |
| ----------------- | ------- | -------------------------- |
| `order_id`        | BIGINT  | Order ID                   |
| `feedback_review` | TEXT    | Text feedback              |
| `on_time`         | BOOLEAN | Whether pickup was on time |

------

## ❌ Missing Critical Features

### 🔴 High Priority – Must Be Added

#### Issue 1: **Lack of User Behavior Tracking**

- ❌ No view logs
- ❌ No click logs
- ❌ No search queries
- ❌ No add-to-cart records

**Impact**:

- CTR (Click-Through Rate) models cannot be trained
- Item popularity cannot be computed
- Search ranking lacks training data

------

#### Issue 2: **Lack of a Rating System**

- ❌ No store ratings
- ❌ No item ratings
- ❌ Only textual feedback, no numerical scores

**Impact**:

- Recommendation quality is difficult to evaluate
- User trust signals are missing

------

#### Issue 3: **Lack of Aggregated Statistics**

- ❌ User-level stats: total orders, total spend, last order time, preferences
- ❌ Item-level stats: views, clicks, sales, conversion rates
- ❌ Store-level stats: total orders, completion rate, on-time rate, average rating

**Impact**:

- Key signals such as user activity and item popularity are unavailable
- Query performance is inefficient

------

## 🗄️ Additional Tables Required

### 1. User Interaction Tracking Table (`user_interactions`) 🔴

```sql
CREATE TABLE user_interactions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    consumer_id BIGINT NOT NULL,
    listing_id BIGINT NOT NULL,
    interaction_type ENUM('VIEW', 'CLICK', 'SEARCH', 'ADD_TO_CART') NOT NULL,
    search_query VARCHAR(255),
    session_id VARCHAR(100),
    page_context VARCHAR(50),   -- 'home', 'search', 'store_detail'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ...
);
```

**Purpose**:

- Training labels: `clicked = 1`, `viewed = 1`
- CTR computation: `clicks / views`
- A2 search ranking (query–listing relevance)
- User behavior sequence modeling

------

### 2. Store Ratings Table (`store_ratings`) 🔴

**Purpose**:

- Compute `avg_rating` (critical recommendation feature)
- Social proof: prioritize highly rated stores
- Feedback loop from users

------

### 3. Listing Statistics Table (`listing_stats`) 🔴

**Purpose**:

- Popularity features: `view_count`, `click_count`
- Conversion metrics: `ctr`, `cvr`
- Historical sales volume

------

### 4. Consumer Statistics Table (`consumer_stats`) 🔴

**Purpose**:

- User activity: `total_orders`, `last_order_at`
- User value: `total_spend`, `avg_order_value`
- Preference inference and churn prediction

------

### 5. Store Statistics Table (`store_stats`) 🟡

**Purpose**:

- Store quality signals: ratings, completion rate, on-time rate
- Store popularity: total orders, total revenue

------

### 6. User–Store Interaction Table (`user_store_interactions`) 🟡

**Purpose**:

- User–store affinity modeling
- Returning customer identification
- Collaborative filtering features

------

### 7. Search Logs Table (`search_logs`) 🟢

**Purpose**:

- Training data for A2 search ranking
- Position bias correction
- Popular query statistics

------

## 🧮 Feature Engineering – Computed Fields

The following features can be computed dynamically during training or inference and do not need to be stored in the database.

### Examples

- Distance (Haversine formula)
- Discount rate and price buckets
- Time-based features (hour, weekday, time period)
- User activity level (new / active / at-risk / churned)
- Dietary preference matching
- Radius preference matching
- Interaction-based familiarity scores
- Search relevance features (TF-IDF, BM25, cosine similarity)

------

## 🎯 Implementation Priorities

### Phase 1: Minimum Viable Product (MVP) – 1 Week

**Goal**: Train a baseline recommender using existing data only.

- Core features: price, distance, time, store type, dietary match
- Label: `purchased` (from orders table)
- Model: LightGBM Classifier
- Metrics: AUC-ROC, Precision@K, Recall@K

------

### Phase 2: Model Quality Enhancement – 2 Weeks

**Add**:

- User interaction tracking (`user_interactions`)
- User and item aggregated statistics (`consumer_stats`, `listing_stats`)

**New labels**:

- `clicked` (CTR prediction)

------

### Phase 3: Rating System – 1 Week

**Add**:

- Store ratings and statistics

**New features**:

- Average rating, rating count, completion rate, on-time rate

------

### Phase 4: Search Optimization (A2) – 2 Weeks

**Add**:

- Search logs
- Learning-to-Rank model (LightGBM Ranker)
- Loss: LambdaRank / RankNet
- Metric: NDCG

------

## 🚀 Quick Start Options

### Option A: Train Immediately with Existing Data

- No database changes required
- Quickly validates recommendation logic
- Limited feature richness

### Option B: Add Core Tables First, Then Train

- Higher engineering cost
- Significantly better model quality
- Suitable for A/B testing and production rollout

------

## 📚 Summary

### What Can Be Done Immediately (MVP)

- Train a basic recommender with existing data
- Features: distance, price, time, store type, dietary match
- Label: purchase behavior

### Short-Term Enhancements (1–2 Weeks)

- User interaction tracking
- Item and user statistics

### Mid-Term Improvements (3–4 Weeks)

- Rating system
- Store and user–store interaction modeling

### Long-Term Roadmap (1–2 Months)

- Search optimization
- Deep learning recommenders (Two-Tower, DSSM)
- Real-time recommendations

------

If you want, I can next help you:

- ✨ condense this into a **1–2 page technical design doc**,
- ✨ rewrite it as a **product/architecture proposal**, or
- ✨ turn it into **presentation slides for demo or defense**.