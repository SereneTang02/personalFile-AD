"""
生成推荐系统训练数据的脚本
包含 A1 (Homepage) 和 A2 (Search) 的所有特征
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# 设置随机种子
np.random.seed(42)
random.seed(42)

# 常量定义
STORE_TYPES = ['Bakery', 'Cafe', 'Restaurant', 'Supermarket', 'Coffee Shop']
TIME_PERIODS = ['breakfast', 'lunch', 'dinner', 'snack']
SEARCH_QUERIES = ['breakfast', 'coffee', 'bread', 'dim sum', 'vegetarian', 'halal',
                  'bakery', 'pastry', 'lunch', 'dinner', 'organic', 'grocery']

# 新加坡中心位置（大致范围）
SG_LAT_RANGE = (1.25, 1.45)
SG_LNG_RANGE = (103.6, 104.0)

def haversine_distance(lat1, lon1, lat2, lon2):
    """计算两点之间的距离（km）"""
    from math import radians, cos, sin, asin, sqrt

    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    km = 6371 * c
    return round(km, 2)

def generate_user_features(num_users=100):
    """生成用户特征"""
    users = []
    for user_id in range(1, num_users + 1):
        user = {
            'user_id': user_id,
            'user_lat': round(np.random.uniform(*SG_LAT_RANGE), 6),
            'user_lng': round(np.random.uniform(*SG_LNG_RANGE), 6),
            'user_total_orders': np.random.choice([0, 1, 2, 3, 5, 8, 12, 20, 30], p=[0.15, 0.15, 0.15, 0.15, 0.15, 0.1, 0.08, 0.05, 0.02]),
            'user_days_since_registration': np.random.randint(1, 365),
            'user_favorite_store_type': np.random.choice(STORE_TYPES),
        }
        user['user_total_spend'] = round(user['user_total_orders'] * np.random.uniform(5, 25), 2)
        user['user_avg_order_value'] = round(user['user_total_spend'] / user['user_total_orders'], 2) if user['user_total_orders'] > 0 else 0
        user['user_days_since_last_order'] = np.random.randint(0, min(user['user_days_since_registration'], 60)) if user['user_total_orders'] > 0 else 999
        users.append(user)
    return users

def generate_listing_features(num_listings=200):
    """生成商品/店铺特征"""
    listings = []
    for listing_id in range(1, num_listings + 1):
        store_id = np.random.randint(1, 51)  # 假设有 50 个店铺
        store_type = np.random.choice(STORE_TYPES)
        original_price = round(np.random.uniform(10, 50), 2)
        rescue_price = round(original_price * np.random.uniform(0.2, 0.5), 2)

        listing = {
            'listing_id': listing_id,
            'store_id': store_id,
            'store_type': store_type,
            'store_lat': round(np.random.uniform(*SG_LAT_RANGE), 6),
            'store_lng': round(np.random.uniform(*SG_LNG_RANGE), 6),
            'original_price': original_price,
            'rescue_price': rescue_price,
            'discount_rate': round((original_price - rescue_price) / original_price, 2),
            'qty_available': np.random.randint(1, 30),
            'listing_view_count': np.random.randint(0, 500),
            'listing_click_count': 0,  # 稍后根据 CTR 计算
            'listing_order_count': np.random.randint(0, 100),
            'store_avg_rating': round(np.random.uniform(3.5, 5.0), 1),
            'store_total_orders': np.random.randint(10, 500),
            'store_completion_rate': round(np.random.uniform(0.85, 0.99), 2),
            'store_on_time_rate': round(np.random.uniform(0.80, 0.98), 2),
        }
        # 计算 CTR（点击率）
        listing['listing_ctr'] = round(np.random.uniform(0.05, 0.25), 4)
        listing['listing_click_count'] = int(listing['listing_view_count'] * listing['listing_ctr'])

        listings.append(listing)
    return listings

def generate_context_features():
    """生成上下文特征"""
    day_of_week = np.random.randint(0, 7)
    hour_of_day = np.random.randint(6, 23)  # 早上6点到晚上11点

    # 根据小时确定时间段
    if 6 <= hour_of_day < 11:
        time_period = 'breakfast'
    elif 11 <= hour_of_day < 14:
        time_period = 'lunch'
    elif 17 <= hour_of_day < 21:
        time_period = 'dinner'
    else:
        time_period = 'snack'

    context = {
        'day_of_week': day_of_week,
        'hour_of_day': hour_of_day,
        'is_weekend': 1 if day_of_week >= 5 else 0,
        'time_period': time_period,
        'time_until_pickup_start': round(np.random.uniform(0.5, 6), 1),
        'time_until_expiry': round(np.random.uniform(2, 24), 1),
        'pickup_window_duration': round(np.random.uniform(1, 4), 1),
    }
    return context

def generate_interaction_features(user, listing):
    """生成交互特征"""
    # 用户是否偏好该店铺类型
    type_match = 1 if user['user_favorite_store_type'] == listing['store_type'] else 0

    interaction = {
        'dietary_match_count': np.random.randint(0, 4),
        'user_has_ordered_from_store': np.random.choice([0, 1], p=[0.7, 0.3]),
        'user_store_order_count': 0,
        'user_store_type_order_count': 0,
    }

    if interaction['user_has_ordered_from_store']:
        max_orders = max(min(user['user_total_orders'], 10), 1)
        interaction['user_store_order_count'] = np.random.randint(1, max_orders + 1)
    else:
        interaction['user_store_order_count'] = 0

    # 用户在该类型店铺的订单数
    if type_match and user['user_total_orders'] > 0:
        interaction['user_store_type_order_count'] = np.random.randint(0, user['user_total_orders'] + 1)
    elif user['user_total_orders'] > 0:
        max_type_orders = max(user['user_total_orders'] // 3, 1)
        interaction['user_store_type_order_count'] = np.random.randint(0, max_type_orders + 1)
    else:
        interaction['user_store_type_order_count'] = 0

    return interaction

def generate_search_features(listing, page_context):
    """生成搜索特征（仅用于 search 场景）"""
    if page_context == 'search':
        search_query = np.random.choice(SEARCH_QUERIES)

        # 查询与店铺类型的匹配
        query_store_type_match = 1 if search_query.lower() in listing['store_type'].lower() else 0

        # 查询与标题的相似度（模拟）
        query_title_similarity = round(np.random.uniform(0.3, 0.95) if query_store_type_match else np.random.uniform(0.1, 0.6), 2)

        # 查询与饮食标签的匹配
        query_dietary_match = 1 if search_query in ['vegetarian', 'vegan', 'halal', 'organic', 'gluten-free'] else 0

        return {
            'search_query': search_query,
            'query_title_similarity': query_title_similarity,
            'query_store_type_match': query_store_type_match,
            'query_dietary_match': query_dietary_match,
        }
    else:
        return {
            'search_query': '',
            'query_title_similarity': 0.0,
            'query_store_type_match': 0,
            'query_dietary_match': 0,
        }

def generate_labels(user, listing, context, interaction, search_features, page_context):
    """生成标签（viewed, clicked, purchased）"""
    # 计算基础概率
    base_view_prob = 0.3
    base_click_prob = 0.15
    base_purchase_prob = 0.05

    # 影响因素
    # 1. 距离
    distance_factor = 1.0 if context['distance'] <= 3 else 0.7 if context['distance'] <= 5 else 0.4

    # 2. 价格
    price_factor = 1.2 if listing['rescue_price'] <= 10 else 1.0 if listing['rescue_price'] <= 20 else 0.8

    # 3. 评分
    rating_factor = 1.0 if listing['store_avg_rating'] >= 4.5 else 0.9

    # 4. 折扣
    discount_factor = 1.0 if listing['discount_rate'] >= 0.6 else 0.9

    # 5. 用户活跃度
    activity_factor = 1.2 if user['user_total_orders'] >= 5 else 1.0

    # 6. 交互历史
    history_factor = 1.5 if interaction['user_has_ordered_from_store'] else 1.0

    # 7. 饮食匹配
    dietary_factor = 1.0 + interaction['dietary_match_count'] * 0.1

    # 8. 搜索相关性（A2）
    search_factor = 1.0
    if page_context == 'search':
        search_factor = 0.5 + search_features['query_title_similarity'] * 0.5

    # 综合因素
    total_factor = (distance_factor * price_factor * rating_factor * discount_factor *
                   activity_factor * history_factor * dietary_factor * search_factor)

    # 最终概率
    view_prob = min(base_view_prob * total_factor, 0.95)
    click_prob = min(base_click_prob * total_factor * 1.2, 0.80) if view_prob > 0.5 else base_click_prob * total_factor
    purchase_prob = min(base_purchase_prob * total_factor * 1.5, 0.50) if click_prob > 0.5 else base_purchase_prob * total_factor

    # 生成标签（层级关系：purchased -> clicked -> viewed）
    viewed = np.random.choice([0, 1], p=[1 - view_prob, view_prob])
    clicked = np.random.choice([0, 1], p=[1 - click_prob, click_prob]) if viewed else 0
    purchased = np.random.choice([0, 1], p=[1 - purchase_prob, purchase_prob]) if clicked else 0

    return {
        'viewed': viewed,
        'clicked': clicked,
        'purchased': purchased,
    }

def generate_training_samples(num_samples, users, listings, output_file, batch_id):
    """生成训练样本"""
    samples = []

    for i in range(num_samples):
        # 随机选择用户和商品
        user = random.choice(users)
        listing = random.choice(listings)

        # 决定页面上下文（70% home, 30% search）
        page_context = np.random.choice(['home', 'search'], p=[0.7, 0.3])

        # 生成特征
        context = generate_context_features()

        # 计算距离
        distance = haversine_distance(user['user_lat'], user['user_lng'],
                                      listing['store_lat'], listing['store_lng'])
        context['distance'] = distance
        context['within_radius'] = 1 if distance <= 5 else 0

        # 交互特征
        interaction = generate_interaction_features(user, listing)

        # 搜索特征
        search_features = generate_search_features(listing, page_context)

        # 生成标签
        labels = generate_labels(user, listing, context, interaction, search_features, page_context)

        # 合并所有特征
        sample = {
            **user,
            **listing,
            **context,
            **interaction,
            **search_features,
            **labels,
            'page_context': page_context,
            'batch_id': batch_id,
        }

        samples.append(sample)

    # 转换为 DataFrame
    df = pd.DataFrame(samples)

    # 保存为 CSV
    df.to_csv(output_file, index=False)
    print(f"[OK] 已生成 {output_file}，包含 {len(df)} 条样本")
    print(f"   - Viewed: {df['viewed'].sum()} ({df['viewed'].mean():.2%})")
    print(f"   - Clicked: {df['clicked'].sum()} ({df['clicked'].mean():.2%})")
    print(f"   - Purchased: {df['purchased'].sum()} ({df['purchased'].mean():.2%})")
    print(f"   - Page Context: Home={df[df['page_context']=='home'].shape[0]}, Search={df[df['page_context']=='search'].shape[0]}")
    print()

    return df

def main():
    """主函数：生成 10 个训练数据文件"""
    print("=" * 60)
    print("开始生成推荐系统训练数据")
    print("=" * 60)
    print()

    # 生成用户和商品库
    print("[INFO] 生成用户和商品特征库...")
    users = generate_user_features(num_users=150)  # 增加用户数
    listings = generate_listing_features(num_listings=300)  # 增加商品数
    print(f"[OK] 用户数: {len(users)}, 商品数: {len(listings)}")
    print()

    # 创建输出目录
    output_dir = "trainData"
    os.makedirs(output_dir, exist_ok=True)

    # 生成 15 个训练数据文件（总共 1500 条，混合方案的本地部分）
    all_samples = []
    for i in range(1, 16):  # 15 个批次
        output_file = os.path.join(output_dir, f"train_data_local_batch_{i:02d}.csv")
        num_samples = 100  # 每个文件 100 条样本，15 批 = 1500 条

        df = generate_training_samples(num_samples, users, listings, output_file, batch_id=i)
        all_samples.append(df)

    # 合并所有数据并保存
    print("=" * 60)
    print("合并所有数据...")
    all_data = pd.concat(all_samples, ignore_index=True)
    all_data_file = os.path.join(output_dir, "train_data_local_1500.csv")
    all_data.to_csv(all_data_file, index=False)

    print(f"[OK] 已生成总数据文件: {all_data_file}")
    print(f"   - 总样本数: {len(all_data)}")
    print(f"   - Viewed 总数: {all_data['viewed'].sum()} ({all_data['viewed'].mean():.2%})")
    print(f"   - Clicked 总数: {all_data['clicked'].sum()} ({all_data['clicked'].mean():.2%})")
    print(f"   - Purchased 总数: {all_data['purchased'].sum()} ({all_data['purchased'].mean():.2%})")
    print()

    # 数据统计
    print("=" * 60)
    print("数据统计信息")
    print("=" * 60)
    print(f"特征总数: {len(all_data.columns) - 3}")  # 减去 3 个标签列
    print(f"特征列: {', '.join([col for col in all_data.columns if col not in ['viewed', 'clicked', 'purchased']])}")
    print()
    print("数据分布:")
    print(all_data.describe())
    print()

    print("=" * 60)
    print("[OK] 所有训练数据生成完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
