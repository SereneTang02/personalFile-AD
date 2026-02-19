"""
使用 OpenAI SDK 并行生成推荐系统训练数据
"""

import json
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import time
import os
from tqdm import tqdm
from openai import OpenAI

# ============================================
# 配置
# ============================================

# API 配置
API_KEY = "sk-VWfHsT623Z7BcivcX0SY4ZxqZn0gKSao9C5R5M3XVAVXMFvE"
BASE_URL = "https://yeysai.com/v1"  # 第三方代理服务
MODEL_NAME = "gpt-4o"  # 使用 gpt-4o 获得最好的数据质量

# 生成配置 - 混合方案第一部分
TOTAL_SAMPLES = 500  # LLM 生成 500 条
SAMPLES_PER_REQUEST = 10  # 每次 API 调用生成的样本数
MAX_WORKERS = 10  # 增加并行数加快速度
OUTPUT_DIR = "trainData"
OUTPUT_FILE = "train_data_llm_500.csv"  # LLM 部分

# 初始化 OpenAI 客户端（使用第三方代理）
client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)

# ============================================
# Prompt 模板
# ============================================

SYSTEM_PROMPT = """你是一个推荐系统的训练数据生成专家。你需要生成非常真实的训练数据，用于训练新加坡食品救援平台的推荐算法。

## 背景
这是一个类似 "Too Good To Go" 的平台，帮助商家处理临期食品，用户可以以折扣价购买"惊喜盲盒"。

## ⚠️ 关键要求：标签分布

**这是推荐系统的真实场景，大部分样本都是负样本（用户没有交互）！**

### 标签分布（整体必须严格遵守）：
- **viewed = 0**: 约 82% 的样本（用户没有看到这个商品）
- **viewed = 1, clicked = 0**: 约 16% 的样本（看到但没点击）
- **clicked = 1, purchased = 0**: 约 1.5% 的样本（点击但没购买）
- **purchased = 1**: 约 0.3-0.5% 的样本（购买）

**换句话说**：
- 在 100 个样本中：
  - 约 82 个：viewed=0, clicked=0, purchased=0
  - 约 16 个：viewed=1, clicked=0, purchased=0
  - 约 1-2 个：viewed=1, clicked=1, purchased=0
  - 约 0-1 个：viewed=1, clicked=1, purchased=1

### 根据用户活跃度动态调整（在整体分布基础上）：

1. **新用户** (total_orders=0) - 30%的用户：
   - viewed=1 的概率：~10%
   - clicked=1 的概率：~0.5%（在viewed=1的基础上）
   - purchased=1 的概率：~0.1%（在clicked=1的基础上）

2. **普通用户** (1-5 orders) - 40%的用户：
   - viewed=1 的概率：~15%
   - clicked=1 的概率：~1.5%
   - purchased=1 的概率：~0.2%

3. **活跃用户** (5-15 orders) - 20%的用户：
   - viewed=1 的概率：~20%
   - clicked=1 的概率：~3%
   - purchased=1 的概率：~0.5%

4. **超级用户** (>15 orders) - 10%的用户：
   - viewed=1 的概率：~25%
   - clicked=1 的概率：~5%
   - purchased=1 的概率：~1%

## 地理位置真实性（新加坡）：
- **Orchard/Central**: 1.300-1.310 lat, 103.830-103.850 lng
- **Marina Bay/CBD**: 1.275-1.285 lat, 103.850-103.860 lng
- **Tampines/East**: 1.350-1.360 lat, 103.940-103.950 lng
- **Jurong/West**: 1.335-1.345 lat, 103.700-103.720 lng
- **Ang Mo Kio/North**: 1.365-1.375 lat, 103.845-103.855 lng

## 时间段真实性：
- **早餐时段** (6:00-10:00): Bakery, Cafe 活跃，价格 $3-8
- **午餐时段** (11:00-14:00): Restaurant 活跃，价格 $8-15
- **晚餐时段** (17:00-21:00): 所有类型活跃，价格 $10-20
- **夜宵时段** (21:00-23:00): Coffee Shop, Cafe 活跃，价格 $5-12

## 店铺类型真实性：
- **Bakery**: 面包、糕点，原价 $10-25，折扣后 $3-8，评分 4.0-4.8
- **Cafe**: 咖啡、三明治，原价 $12-20，折扣后 $4-7，评分 4.2-4.9
- **Restaurant**: 正餐、套餐，原价 $25-45，折扣后 $8-18，评分 3.8-4.7
- **Supermarket**: 生鲜、杂货，原价 $20-40，折扣后 $6-15，评分 4.0-4.5
- **Coffee Shop**: 饮品、小食，原价 $15-25，折扣后 $5-10，评分 4.3-4.8

## 价格真实性：
- 折扣率：通常 60-80% off (discount_rate: 0.6-0.8)

## 影响因素（只影响正样本的分布，不改变整体负样本比例）：
- **距离**: <2km 转化率高，>10km 转化率低
- **评分**: 4.5-5.0 转化率高，<4.0 转化率低
- **熟悉店铺**: user_has_ordered_from_store=1 时转化率更高
- **店铺类型偏好**: user_favorite_store_type 匹配时转化率更高

## 搜索场景（30%的样本）：
- 常见搜索词：breakfast, coffee, bread, pastry, lunch, dinner, halal, vegetarian, organic
- 搜索场景的点击率会比home场景稍高（~4% vs ~2%）

## 标签层级关系：
- purchased=1 必须 clicked=1, viewed=1
- clicked=1 必须 viewed=1

**数据格式**：返回 JSON 数组，不要有任何其他文字说明。"""

USER_PROMPT_TEMPLATE = """请生成 {num_samples} 条高度真实的推荐系统训练数据。

## 🚨 最重要：标签分布（必须严格遵守）

在生成的 {num_samples} 条数据中：
- **约 {negative_samples} 条**：viewed=0, clicked=0, purchased=0（负样本，用户未看到商品）
- **约 {viewed_only} 条**：viewed=1, clicked=0, purchased=0（看到但未点击）
- **约 {clicked_only} 条**：viewed=1, clicked=1, purchased=0（点击但未购买）
- **约 {purchased} 条**：viewed=1, clicked=1, purchased=1（完成购买）

**这是真实的推荐系统场景：大部分用户不会与大部分商品产生交互！**

## 用户分布：
- 30% 新用户 (0 orders)
- 40% 普通用户 (1-5 orders)
- 20% 活跃用户 (5-15 orders)
- 10% 超级用户 (>15 orders)

## 地理分布（新加坡真实区域）：
- Central/Orchard: 25%
- Marina Bay/CBD: 20%
- East (Tampines): 20%
- West (Jurong): 15%
- North (Ang Mo Kio): 20%

## 时间分布：
- 早餐 (6-10): 20%
- 午餐 (11-14): 30%
- 下午茶 (14-17): 15%
- 晚餐 (17-21): 25%
- 夜宵 (21-23): 10%

## 店铺类型分布：
- Bakery: 25%
- Cafe: 20%
- Restaurant: 25%
- Supermarket: 15%
- Coffee Shop: 15%

## 页面场景：
- Home (个性化推荐): 70%
- Search (搜索排序): 30%

## 真实性检查点：
✓ 距离越近，正样本的转化率越高（但不改变负样本比例）
✓ 评分越高，正样本的转化率越高
✓ 价格合理（rescue_price = original_price * 0.2-0.4）
✓ 折扣率吸引人（60-80% off）
✓ 用户对熟悉店铺转化率更高
✓ 时间段和店铺类型匹配
✓ 搜索场景下相关性高的商品点击率稍高

## 数据格式（JSON 数组）：

返回格式：
[
  {{
    "user_id": 整数,
    "user_lat": 浮点数 (1.25-1.45),
    "user_lng": 浮点数 (103.6-104.0),
    "user_total_orders": 整数 (0-50),
    "user_total_spend": 浮点数,
    "user_avg_order_value": 浮点数,
    "user_days_since_last_order": 整数,
    "user_days_since_registration": 整数,
    "user_favorite_store_type": 字符串,
    "listing_id": 整数,
    "store_id": 整数,
    "store_type": 字符串,
    "store_lat": 浮点数,
    "store_lng": 浮点数,
    "original_price": 浮点数,
    "rescue_price": 浮点数,
    "discount_rate": 浮点数 (0.6-0.8),
    "qty_available": 整数 (1-30),
    "listing_view_count": 整数,
    "listing_click_count": 整数,
    "listing_order_count": 整数,
    "listing_ctr": 浮点数,
    "store_avg_rating": 浮点数 (3.5-5.0),
    "store_total_orders": 整数,
    "store_completion_rate": 浮点数 (0.85-0.99),
    "store_on_time_rate": 浮点数 (0.80-0.98),
    "day_of_week": 整数 (0-6),
    "hour_of_day": 整数 (6-23),
    "is_weekend": 整数 (0/1),
    "time_period": 字符串 (breakfast/lunch/dinner/snack),
    "time_until_pickup_start": 浮点数 (0.5-6),
    "time_until_expiry": 浮点数 (2-24),
    "pickup_window_duration": 浮点数 (1-4),
    "distance": 浮点数,
    "within_radius": 整数 (0/1),
    "dietary_match_count": 整数 (0-4),
    "user_has_ordered_from_store": 整数 (0/1),
    "user_store_order_count": 整数,
    "user_store_type_order_count": 整数,
    "search_query": 字符串 或 "",
    "query_title_similarity": 浮点数,
    "query_store_type_match": 整数 (0/1),
    "query_dietary_match": 整数 (0/1),
    "viewed": 整数 (0/1),
    "clicked": 整数 (0/1),
    "purchased": 整数 (0/1),
    "page_context": 字符串 (home/search)
  }}
]

只返回 JSON 数组，不要有任何其他文字。"""

# ============================================
# API 调用函数
# ============================================

def call_llm_api(num_samples, batch_id, max_retries=3):
    """
    调用 OpenAI API 生成数据
    """
    # 计算标签分布
    negative_samples = int(num_samples * 0.82)  # 82% 负样本
    viewed_only = int(num_samples * 0.16)       # 16% 仅浏览
    clicked_only = int(num_samples * 0.015)     # 1.5% 点击未购买
    purchased = num_samples - negative_samples - viewed_only - clicked_only  # 剩余为购买

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": USER_PROMPT_TEMPLATE.format(
                        num_samples=num_samples,
                        negative_samples=negative_samples,
                        viewed_only=viewed_only,
                        clicked_only=clicked_only,
                        purchased=purchased
                    )}
                ],
                temperature=0.9,
                max_tokens=8000,
            )

            content = response.choices[0].message.content

            # 清理可能的 markdown 代码块标记
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()

            # 解析 JSON
            data = json.loads(content)

            # 验证数据格式
            if not isinstance(data, list):
                raise ValueError("返回的数据不是数组格式")

            # 添加 batch_id
            for item in data:
                item['batch_id'] = batch_id

            return {
                'success': True,
                'data': data,
                'batch_id': batch_id,
                'count': len(data)
            }

        except json.JSONDecodeError as e:
            print(f"\n[错误] Batch {batch_id} JSON 解析失败 (尝试 {attempt + 1}/{max_retries})")
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                return {
                    'success': False,
                    'error': f"JSON解析失败: {str(e)}",
                    'batch_id': batch_id
                }

        except Exception as e:
            print(f"\n[错误] Batch {batch_id} 失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                return {
                    'success': False,
                    'error': str(e),
                    'batch_id': batch_id
                }

# ============================================
# 并行生成数据
# ============================================

def generate_data_parallel():
    """
    并行调用 API 生成训练数据
    """
    print("=" * 60)
    print("使用 OpenAI API 生成推荐系统训练数据")
    print("=" * 60)
    print(f"总样本数: {TOTAL_SAMPLES}")
    print(f"每次请求样本数: {SAMPLES_PER_REQUEST}")
    print(f"并行线程数: {MAX_WORKERS}")
    print(f"模型: {MODEL_NAME}")
    print("=" * 60)
    print()

    # 计算需要的请求次数
    num_requests = int(np.ceil(TOTAL_SAMPLES / SAMPLES_PER_REQUEST))
    print(f"需要 {num_requests} 次 API 调用\n")

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 并行调用 API
    all_results = []
    failed_batches = []

    start_time = time.time()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # 提交所有任务
        futures = {}
        for i in range(num_requests):
            batch_id = i + 1
            samples_in_batch = min(SAMPLES_PER_REQUEST, TOTAL_SAMPLES - i * SAMPLES_PER_REQUEST)

            future = executor.submit(call_llm_api, samples_in_batch, batch_id)
            futures[future] = batch_id

        # 使用 tqdm 显示进度
        with tqdm(total=num_requests, desc="生成进度") as pbar:
            for future in as_completed(futures):
                batch_id = futures[future]
                result = future.result()

                if result['success']:
                    all_results.extend(result['data'])
                    pbar.set_postfix({
                        'batch': batch_id,
                        'samples': len(all_results),
                        'status': 'OK'
                    })
                else:
                    failed_batches.append(batch_id)
                    pbar.set_postfix({
                        'batch': batch_id,
                        'status': 'FAILED'
                    })

                pbar.update(1)

    elapsed_time = time.time() - start_time

    print()
    print("=" * 60)
    print("数据生成完成")
    print("=" * 60)
    print(f"成功生成: {len(all_results)} 条样本")
    print(f"失败批次: {len(failed_batches)}")
    if failed_batches:
        print(f"失败的 batch ID: {failed_batches}")
    print(f"总耗时: {elapsed_time:.2f} 秒")
    print(f"平均速度: {len(all_results) / elapsed_time:.2f} 样本/秒")
    print()

    return all_results

# ============================================
# 数据处理和保存
# ============================================

def process_and_save_data(data):
    """
    处理和保存数据
    """
    if not data:
        print("[错误] 没有数据可保存")
        return None

    df = pd.DataFrame(data)

    print("数据验证和清洗...")

    # 检查标签层级关系
    invalid_labels = df[
        (df['purchased'] > df['clicked']) |
        (df['clicked'] > df['viewed'])
    ]
    if len(invalid_labels) > 0:
        print(f"[警告] 发现 {len(invalid_labels)} 条标签层级关系错误的数据，已修正")
        df.loc[df['purchased'] == 1, 'clicked'] = 1
        df.loc[df['purchased'] == 1, 'viewed'] = 1
        df.loc[df['clicked'] == 1, 'viewed'] = 1

    # 数据范围检查
    if 'user_lat' in df.columns:
        df = df[(df['user_lat'] >= 1.2) & (df['user_lat'] <= 1.5)]
    if 'store_lat' in df.columns:
        df = df[(df['store_lat'] >= 1.2) & (df['store_lat'] <= 1.5)]
    if 'rescue_price' in df.columns:
        df = df[(df['rescue_price'] > 0) & (df['rescue_price'] <= 100)]
    if 'store_avg_rating' in df.columns:
        df = df[(df['store_avg_rating'] >= 3.0) & (df['store_avg_rating'] <= 5.0)]

    print("\n数据统计:")
    print(f"有效样本数: {len(df)}")
    print(f"Viewed: {df['viewed'].sum()} ({df['viewed'].mean():.2%})")
    print(f"Clicked: {df['clicked'].sum()} ({df['clicked'].mean():.2%})")
    print(f"Purchased: {df['purchased'].sum()} ({df['purchased'].mean():.2%})")
    print(f"Page Context: Home={len(df[df['page_context']=='home'])}, Search={len(df[df['page_context']=='search'])}")
    print()

    # 保存完整数据
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    df.to_csv(output_path, index=False)
    print(f"[OK] 完整数据已保存到: {output_path}")

    # 按 batch_id 分割保存
    if 'batch_id' in df.columns:
        print("\n保存分批数据...")
        for batch_id in sorted(df['batch_id'].unique()):
            batch_df = df[df['batch_id'] == batch_id]
            batch_file = os.path.join(OUTPUT_DIR, f"train_data_llm_batch_{int(batch_id):03d}.csv")
            batch_df.to_csv(batch_file, index=False)
            print(f"  [OK] Batch {int(batch_id):03d}: {len(batch_df)} 条样本")
    print()

    print("数据预览:")
    print(df.head())
    print()

    return df

# ============================================
# 主函数
# ============================================

def main():
    """
    主函数
    """
    try:
        print("\n[开始] 生成训练数据...\n")

        # 生成数据
        data = generate_data_parallel()

        # 处理和保存数据
        df = process_and_save_data(data)

        if df is not None:
            print("=" * 60)
            print("[成功] 所有数据生成完成！")
            print("=" * 60)
            print(f"输出文件: {os.path.join(OUTPUT_DIR, OUTPUT_FILE)}")
            print(f"总样本数: {len(df)}")
            print()

    except KeyboardInterrupt:
        print("\n\n[中断] 用户取消操作")
    except Exception as e:
        print(f"\n[错误] 发生异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
