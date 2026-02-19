"""
推荐系统模型测试脚本
生成测试案例并评估推荐效果
"""

import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("推荐系统模型测试")
print("=" * 80)
print()

# ============================================
# 配置
# ============================================
CONFIG = {
    'model_path': 'models/lightgbm_clicked_model.pkl',
    'optimized_model_path': 'models_optimized/lightgbm_clicked_optimized.pkl',
    'features_path': 'models/feature_columns.json',
    'test_data_path': '../data/trainData/train_data_balanced_10000.csv',  # 使用新的平衡数据
    'output_dir': 'test_results',
    'random_state': 42
}

# 创建输出目录
output_dir = Path(CONFIG['output_dir'])
output_dir.mkdir(exist_ok=True)

# ============================================
# 1. 加载模型和数据
# ============================================
print("[1/5] 加载模型和数据")
print("-" * 80)

# 加载模型
model = joblib.load(CONFIG['model_path'])
print(f"原始模型已加载: {CONFIG['model_path']}")

try:
    optimized_model = joblib.load(CONFIG['optimized_model_path'])
    print(f"优化模型已加载: {CONFIG['optimized_model_path']}")
    has_optimized = True
except:
    print("未找到优化模型")
    has_optimized = False

# 加载特征配置
with open(CONFIG['features_path'], 'r', encoding='utf-8') as f:
    feature_config = json.load(f)

# 加载数据
df_all = pd.read_csv(CONFIG['test_data_path'])
print(f"数据已加载: {len(df_all)} 条样本")
print()

# ============================================
# 2. 准备测试数据
# ============================================
print("[2/5] 准备测试数据")
print("-" * 80)

# 选择有点击行为的用户作为测试用户
np.random.seed(CONFIG['random_state'])

# 找出有点击行为的用户
users_with_clicks = df_all[df_all['clicked'] == 1]['user_id'].unique()

if len(users_with_clicks) >= 5:
    test_user_ids = np.random.choice(users_with_clicks, size=5, replace=False)
    print(f"选择了 {len(test_user_ids)} 个有点击行为的测试用户:")
else:
    # 如果点击用户不足5个，选择所有有点击的用户
    test_user_ids = users_with_clicks
    print(f"选择了所有 {len(test_user_ids)} 个有点击行为的用户:")

for user_id in test_user_ids:
    user_data = df_all[df_all['user_id'] == user_id]
    clicked = user_data['clicked'].sum()
    total = len(user_data)
    print(f"  用户 {user_id}: {total} 个候选商品, {clicked} 次点击 ({clicked/total:.1%})")
print()

# ============================================
# 3. 模型预测和推荐
# ============================================
print("[3/5] 生成推荐并对比")
print("-" * 80)

def preprocess_data(df, feature_config):
    """预处理数据"""
    df_encoded = pd.get_dummies(df, columns=feature_config['categorical_features'], drop_first=False)

    # 确保所有特征都存在
    missing_features = set(feature_config['all_features']) - set(df_encoded.columns)
    for feature in missing_features:
        df_encoded[feature] = 0

    return df_encoded[feature_config['all_features']]

def get_recommendations(user_id, df, model, top_k=10):
    """为用户生成推荐"""
    user_data = df[df['user_id'] == user_id].copy()

    if len(user_data) == 0:
        return pd.DataFrame()

    # 预处理
    X = preprocess_data(user_data, feature_config)

    # 预测
    pred_proba = model.predict_proba(X)[:, 1]
    user_data['pred_score'] = pred_proba

    # 排序
    recommendations = user_data.sort_values('pred_score', ascending=False).head(top_k)

    return recommendations

# 为每个测试用户生成推荐
results = []

for user_id in test_user_ids:
    print(f"\n用户 {user_id} 的推荐:")
    print("-" * 60)

    # 原始模型推荐
    recs_orig = get_recommendations(user_id, df_all, model, top_k=10)

    if len(recs_orig) == 0:
        print("  没有候选商品")
        continue

    print("\n原始模型 Top 10 推荐:")
    print(recs_orig[['listing_id', 'store_type', 'rescue_price', 'distance',
                      'store_avg_rating', 'clicked', 'pred_score']].to_string(index=False))

    # 计算原始模型的命中率
    hits_orig = recs_orig['clicked'].sum()
    print(f"\n命中数: {hits_orig}/10 ({hits_orig/10:.0%})")

    # 如果有优化模型，也生成推荐
    if has_optimized:
        recs_opt = get_recommendations(user_id, df_all, optimized_model, top_k=10)

        print("\n优化模型 Top 10 推荐:")
        print(recs_opt[['listing_id', 'store_type', 'rescue_price', 'distance',
                        'store_avg_rating', 'clicked', 'pred_score']].to_string(index=False))

        hits_opt = recs_opt['clicked'].sum()
        print(f"\n命中数: {hits_opt}/10 ({hits_opt/10:.0%})")

        # 对比
        if hits_opt > hits_orig:
            print(f"优化模型更好! (+{hits_opt - hits_orig})")
        elif hits_opt < hits_orig:
            print(f"原始模型更好! (+{hits_orig - hits_opt})")
        else:
            print("两个模型命中数相同")

    # 保存结果
    results.append({
        'user_id': user_id,
        'total_candidates': len(df_all[df_all['user_id'] == user_id]),
        'actual_clicks': df_all[df_all['user_id'] == user_id]['clicked'].sum(),
        'original_hits': hits_orig,
        'optimized_hits': hits_opt if has_optimized else None
    })

print()

# ============================================
# 4. 评估推荐质量
# ============================================
print("[4/5] 评估推荐质量")
print("-" * 80)

# 汇总统计
results_df = pd.DataFrame(results)

print("\n测试用户推荐效果汇总:")
print(results_df.to_string(index=False))

print("\n整体统计:")
print(f"  平均候选商品数: {results_df['total_candidates'].mean():.1f}")
print(f"  平均实际点击数: {results_df['actual_clicks'].mean():.1f}")
print(f"  原始模型平均命中数: {results_df['original_hits'].mean():.2f}")

if has_optimized:
    print(f"  优化模型平均命中数: {results_df['optimized_hits'].mean():.2f}")

    # 计算提升
    improvement = results_df['optimized_hits'].mean() - results_df['original_hits'].mean()
    print(f"  提升: {improvement:+.2f}")

print()

# ============================================
# 5. 生成不同场景的测试案例
# ============================================
print("[5/5] 测试不同场景")
print("-" * 80)

# 场景1: Home页面推荐
print("\n场景1: Home页面推荐")
print("-" * 60)
home_data = df_all[df_all['page_context'] == 'home'].head(20)
if len(home_data) > 0:
    X_home = preprocess_data(home_data, feature_config)
    pred_home = model.predict_proba(X_home)[:, 1]
    home_data = home_data.copy()
    home_data['pred_score'] = pred_home

    top_home = home_data.sort_values('pred_score', ascending=False).head(5)
    print("\nTop 5 Home推荐:")
    print(top_home[['listing_id', 'store_type', 'rescue_price', 'distance',
                    'clicked', 'pred_score']].to_string(index=False))

    hits = top_home['clicked'].sum()
    print(f"\n命中数: {hits}/5 ({hits/5:.0%})")

# 场景2: Search页面推荐
print("\n\n场景2: Search页面推荐")
print("-" * 60)
search_data = df_all[df_all['page_context'] == 'search'].head(20)
if len(search_data) > 0:
    X_search = preprocess_data(search_data, feature_config)
    pred_search = model.predict_proba(X_search)[:, 1]
    search_data = search_data.copy()
    search_data['pred_score'] = pred_search

    top_search = search_data.sort_values('pred_score', ascending=False).head(5)
    print("\nTop 5 Search推荐:")
    print(top_search[['listing_id', 'store_type', 'rescue_price', 'distance',
                      'clicked', 'pred_score']].to_string(index=False))

    hits = top_search['clicked'].sum()
    print(f"\n命中数: {hits}/5 ({hits/5:.0%})")

# 场景3: 近距离推荐
print("\n\n场景3: 近距离商品推荐 (<2km)")
print("-" * 60)
nearby_data = df_all[df_all['distance'] < 2].head(20)
if len(nearby_data) > 0:
    X_nearby = preprocess_data(nearby_data, feature_config)
    pred_nearby = model.predict_proba(X_nearby)[:, 1]
    nearby_data = nearby_data.copy()
    nearby_data['pred_score'] = pred_nearby

    top_nearby = nearby_data.sort_values('pred_score', ascending=False).head(5)
    print("\nTop 5 近距离推荐:")
    print(top_nearby[['listing_id', 'store_type', 'rescue_price', 'distance',
                      'clicked', 'pred_score']].to_string(index=False))

    hits = top_nearby['clicked'].sum()
    print(f"\n命中数: {hits}/5 ({hits/5:.0%})")

# 场景4: 低价商品推荐
print("\n\n场景4: 低价商品推荐 (<$5)")
print("-" * 60)
cheap_data = df_all[df_all['rescue_price'] < 5].head(20)
if len(cheap_data) > 0:
    X_cheap = preprocess_data(cheap_data, feature_config)
    pred_cheap = model.predict_proba(X_cheap)[:, 1]
    cheap_data = cheap_data.copy()
    cheap_data['pred_score'] = pred_cheap

    top_cheap = cheap_data.sort_values('pred_score', ascending=False).head(5)
    print("\nTop 5 低价推荐:")
    print(top_cheap[['listing_id', 'store_type', 'rescue_price', 'distance',
                     'clicked', 'pred_score']].to_string(index=False))

    hits = top_cheap['clicked'].sum()
    print(f"\n命中数: {hits}/5 ({hits/5:.0%})")

print()

# ============================================
# 保存测试结果
# ============================================
print("保存测试结果")
print("-" * 80)

# 保存推荐结果
results_df.to_csv(output_dir / 'test_recommendations.csv', index=False)
print(f"推荐结果已保存: {output_dir / 'test_recommendations.csv'}")

# 保存测试报告
with open(output_dir / 'test_report.txt', 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("推荐系统模型测试报告\n")
    f.write("=" * 80 + "\n\n")

    f.write("## 测试配置\n")
    f.write("-" * 80 + "\n")
    f.write(f"测试用户数: {len(test_user_ids)}\n")
    f.write(f"每用户推荐数: 10\n")
    f.write(f"测试场景数: 4 (Home, Search, 近距离, 低价)\n\n")

    f.write("## 测试结果\n")
    f.write("-" * 80 + "\n")
    f.write(results_df.to_string(index=False))
    f.write("\n\n")

    f.write("## 整体统计\n")
    f.write("-" * 80 + "\n")
    f.write(f"平均候选商品数: {results_df['total_candidates'].mean():.1f}\n")
    f.write(f"平均实际点击数: {results_df['actual_clicks'].mean():.1f}\n")
    f.write(f"原始模型平均命中数: {results_df['original_hits'].mean():.2f}\n")

    if has_optimized:
        f.write(f"优化模型平均命中数: {results_df['optimized_hits'].mean():.2f}\n")
        improvement = results_df['optimized_hits'].mean() - results_df['original_hits'].mean()
        f.write(f"提升: {improvement:+.2f}\n")

    f.write("\n")
    f.write("## 关键发现\n")
    f.write("-" * 80 + "\n")
    f.write(f"1. Top 10推荐的平均命中率: {results_df['original_hits'].mean()/10:.1%}\n")
    f.write(f"2. 实际点击率: {results_df['actual_clicks'].sum()/results_df['total_candidates'].sum():.1%}\n")

    # 计算提升倍数
    baseline_precision = results_df['actual_clicks'].sum()/results_df['total_candidates'].sum()
    model_precision = results_df['original_hits'].mean()/10
    lift = model_precision / baseline_precision if baseline_precision > 0 else 0
    f.write(f"3. 推荐提升倍数: {lift:.2f}x\n")

    if has_optimized:
        opt_precision = results_df['optimized_hits'].mean()/10
        opt_lift = opt_precision / baseline_precision if baseline_precision > 0 else 0
        f.write(f"4. 优化模型提升倍数: {opt_lift:.2f}x\n")

print(f"测试报告已保存: {output_dir / 'test_report.txt'}")
print()

# ============================================
# 总结
# ============================================
print("=" * 80)
print("[完成] 模型测试完成")
print("=" * 80)
print()

print("测试总结:")
print(f"  测试用户数: {len(test_user_ids)}")
print(f"  原始模型平均命中率: {results_df['original_hits'].mean()/10:.1%}")

if has_optimized:
    print(f"  优化模型平均命中率: {results_df['optimized_hits'].mean()/10:.1%}")

# 计算提升倍数
baseline_precision = results_df['actual_clicks'].sum()/results_df['total_candidates'].sum()
model_precision = results_df['original_hits'].mean()/10
lift = model_precision / baseline_precision if baseline_precision > 0 else 0

print(f"  基线点击率: {baseline_precision:.1%}")
print(f"  推荐提升: {lift:.2f}x")

print()
print("输出文件:")
print(f"  - {output_dir / 'test_recommendations.csv'}")
print(f"  - {output_dir / 'test_report.txt'}")
print()

print("结论:")
if lift > 2:
    print("模型推荐效果很好，相比随机推荐有显著提升!")
elif lift > 1.5:
    print("模型推荐效果不错，有明显的提升效果。")
elif lift > 1:
    print("模型有一定的推荐效果，但还有优化空间。")
else:
    print("模型效果需要改进，建议检查特征工程或增加训练数据。")
print()
