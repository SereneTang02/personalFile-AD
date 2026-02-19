"""
推荐系统模型训练脚本
A1 (Homepage) + A2 (Search) 统一模型训练
使用 LightGBM 进行 CTR 预测
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    roc_auc_score, accuracy_score, precision_score, recall_score, f1_score,
    classification_report, confusion_matrix
)
from lightgbm import LGBMClassifier
import joblib
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("推荐系统模型训练 - A1 + A2 统一模型")
print("=" * 80)
print()

# ============================================
# 1. 配置参数
# ============================================
print("[1/10] 配置参数")
print("-" * 80)

CONFIG = {
    # 数据路径
    'data_path': '../data/trainData/train_data_balanced_10000.csv',  # 使用平衡数据
    'output_dir': 'models',

    # 数据分割
    'test_size': 0.3,  # 30% 验证集
    'random_state': 42,

    # 模型参数
    'model_params': {
        'n_estimators': 200,
        'max_depth': 6,
        'learning_rate': 0.05,
        'num_leaves': 31,
        'min_child_samples': 20,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'reg_alpha': 0.1,
        'reg_lambda': 0.1,
        'random_state': 42,
        'n_jobs': -1,
        'verbose': -1
    },

    # 训练目标（可选：'clicked' 或 'purchased'）
    'target': 'clicked',  # 优化点击率

    # 特征列
    'numeric_features': [
        # 用户特征
        'user_total_orders', 'user_total_spend', 'user_avg_order_value',
        'user_days_since_last_order', 'user_days_since_registration',

        # 商品特征
        'original_price', 'rescue_price', 'discount_rate',
        'qty_available', 'listing_view_count', 'listing_click_count',
        'listing_order_count', 'listing_ctr',
        'store_avg_rating', 'store_total_orders',
        'store_completion_rate', 'store_on_time_rate',

        # 上下文特征
        'distance', 'within_radius',
        'day_of_week', 'hour_of_day', 'is_weekend',
        'time_until_pickup_start', 'time_until_expiry', 'pickup_window_duration',

        # 交互特征
        'dietary_match_count', 'user_has_ordered_from_store',
        'user_store_order_count', 'user_store_type_order_count',

        # 搜索特征（A2，home场景下为0）
        'query_title_similarity', 'query_store_type_match', 'query_dietary_match'
    ],

    'categorical_features': [
        'user_favorite_store_type', 'store_type', 'time_period', 'page_context'
    ]
}

print(f"数据路径: {CONFIG['data_path']}")
print(f"训练集比例: {1 - CONFIG['test_size']:.0%}")
print(f"验证集比例: {CONFIG['test_size']:.0%}")
print(f"训练目标: {CONFIG['target']}")
print(f"数值特征数量: {len(CONFIG['numeric_features'])}")
print(f"类别特征数量: {len(CONFIG['categorical_features'])}")
print()

# ============================================
# 2. 加载数据
# ============================================
print("[2/10] 加载数据")
print("-" * 80)

data_path = Path(CONFIG['data_path'])
df = pd.read_csv(data_path)

print(f"数据形状: {df.shape}")
print(f"样本数量: {len(df)}")
print(f"特征数量: {df.shape[1]}")
print()

# ============================================
# 3. 数据预处理
# ============================================
print("[3/10] 数据预处理")
print("-" * 80)

# 处理缺失值（如果有）
missing_before = df.isnull().sum().sum()
if missing_before > 0:
    print(f"处理前缺失值: {missing_before}")
    df = df.fillna(0)
    print(f"处理后缺失值: {df.isnull().sum().sum()}")
else:
    print("无缺失值")

# 标签分布
target = CONFIG['target']
print(f"\n目标标签 ({target}) 分布:")
print(f"  正样本 (=1): {df[target].sum()} ({df[target].mean():.2%})")
print(f"  负样本 (=0): {(df[target] == 0).sum()} ({(df[target] == 0).mean():.2%})")

# 检查类别不平衡程度
imbalance_ratio = (df[target] == 0).sum() / max(df[target].sum(), 1)
print(f"  类别不平衡比例: {imbalance_ratio:.1f}:1")

if imbalance_ratio > 10:
    print(f"  [警告] 类别严重不平衡，建议使用 scale_pos_weight 或采样技术")
print()

# ============================================
# 4. 特征工程
# ============================================
print("[4/10] 特征工程")
print("-" * 80)

# 类别特征编码（One-Hot Encoding）
print("对类别特征进行 One-Hot 编码...")
df_encoded = pd.get_dummies(df, columns=CONFIG['categorical_features'], drop_first=False)

# 获取编码后的特征列
encoded_cat_features = [col for col in df_encoded.columns
                        if any(col.startswith(cat + '_') for cat in CONFIG['categorical_features'])]

print(f"编码后新增特征: {len(encoded_cat_features)}")

# 合并所有特征列
all_features = CONFIG['numeric_features'] + encoded_cat_features
print(f"总特征数: {len(all_features)}")

# 准备 X 和 y
X = df_encoded[all_features]
y = df_encoded[target]

print(f"\nX 形状: {X.shape}")
print(f"y 形状: {y.shape}")
print()

# ============================================
# 5. 数据分割
# ============================================
print("[5/10] 数据分割")
print("-" * 80)

X_train, X_val, y_train, y_val = train_test_split(
    X, y,
    test_size=CONFIG['test_size'],
    random_state=CONFIG['random_state'],
    stratify=y  # 保持标签分布一致
)

print(f"训练集大小: {len(X_train)} ({len(X_train)/len(X):.1%})")
print(f"验证集大小: {len(X_val)} ({len(X_val)/len(X):.1%})")
print(f"\n训练集标签分布: {y_train.mean():.2%}")
print(f"验证集标签分布: {y_val.mean():.2%}")
print()

# ============================================
# 6. 模型训练
# ============================================
print("[6/10] 模型训练")
print("-" * 80)

# 计算类别权重（处理不平衡）
scale_pos_weight = (y_train == 0).sum() / max(y_train.sum(), 1)
print(f"计算 scale_pos_weight: {scale_pos_weight:.2f}")

# 更新模型参数
model_params = CONFIG['model_params'].copy()
model_params['scale_pos_weight'] = scale_pos_weight

print(f"\n模型参数:")
for key, value in model_params.items():
    print(f"  {key}: {value}")

# 初始化模型
model = LGBMClassifier(**model_params)

# 训练模型
print(f"\n开始训练...")
start_time = datetime.now()

model.fit(
    X_train, y_train,
    eval_set=[(X_train, y_train), (X_val, y_val)],
    eval_names=['train', 'val'],
    eval_metric='auc'
)

training_time = (datetime.now() - start_time).total_seconds()
print(f"训练完成，耗时: {training_time:.2f} 秒")
print()

# ============================================
# 7. 模型评估
# ============================================
print("[7/10] 模型评估")
print("-" * 80)

# 预测
y_train_pred = model.predict(X_train)
y_train_pred_proba = model.predict_proba(X_train)[:, 1]

y_val_pred = model.predict(X_val)
y_val_pred_proba = model.predict_proba(X_val)[:, 1]

# 评估指标
def evaluate_model(y_true, y_pred, y_pred_proba, dataset_name):
    print(f"\n{dataset_name} 评估结果:")
    print(f"  AUC-ROC: {roc_auc_score(y_true, y_pred_proba):.4f}")
    print(f"  Accuracy: {accuracy_score(y_true, y_pred):.4f}")
    print(f"  Precision: {precision_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"  Recall: {recall_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"  F1-Score: {f1_score(y_true, y_pred, zero_division=0):.4f}")

    # 混淆矩阵
    cm = confusion_matrix(y_true, y_pred)
    print(f"\n  混淆矩阵:")
    print(f"    TN={cm[0,0]}, FP={cm[0,1]}")
    print(f"    FN={cm[1,0]}, TP={cm[1,1]}")

    return {
        'auc_roc': roc_auc_score(y_true, y_pred_proba),
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, zero_division=0),
        'recall': recall_score(y_true, y_pred, zero_division=0),
        'f1_score': f1_score(y_true, y_pred, zero_division=0),
        'confusion_matrix': cm.tolist()
    }

train_metrics = evaluate_model(y_train, y_train_pred, y_train_pred_proba, "训练集")
val_metrics = evaluate_model(y_val, y_val_pred, y_val_pred_proba, "验证集")

print()

# ============================================
# 8. 特征重要性分析
# ============================================
print("[8/10] 特征重要性分析")
print("-" * 80)

feature_importance = pd.DataFrame({
    'feature': X_train.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 20 重要特征:")
print(feature_importance.head(20).to_string(index=False))
print()

# ============================================
# 9. 保存模型和结果
# ============================================
print("[9/10] 保存模型和结果")
print("-" * 80)

# 创建输出目录
output_dir = Path(CONFIG['output_dir'])
output_dir.mkdir(exist_ok=True)

# 保存模型
model_path = output_dir / f"lightgbm_{target}_model.pkl"
joblib.dump(model, model_path)
print(f"模型已保存: {model_path}")

# 保存特征列表
features_path = output_dir / "feature_columns.json"
with open(features_path, 'w', encoding='utf-8') as f:
    json.dump({
        'numeric_features': CONFIG['numeric_features'],
        'categorical_features': CONFIG['categorical_features'],
        'all_features': all_features
    }, f, indent=2, ensure_ascii=False)
print(f"特征列表已保存: {features_path}")

# 保存特征重要性
importance_path = output_dir / "feature_importance.csv"
feature_importance.to_csv(importance_path, index=False)
print(f"特征重要性已保存: {importance_path}")

# 保存训练配置和结果
results = {
    'config': {
        'data_path': CONFIG['data_path'],
        'target': CONFIG['target'],
        'test_size': CONFIG['test_size'],
        'model_params': model_params
    },
    'data_info': {
        'total_samples': len(df),
        'train_samples': len(X_train),
        'val_samples': len(X_val),
        'num_features': len(all_features),
        'target_distribution': {
            'overall': float(df[target].mean()),
            'train': float(y_train.mean()),
            'val': float(y_val.mean())
        }
    },
    'training_info': {
        'training_time_seconds': training_time,
        'timestamp': datetime.now().isoformat()
    },
    'metrics': {
        'train': train_metrics,
        'val': val_metrics
    },
    'top_10_features': feature_importance.head(10).to_dict('records')
}

results_path = output_dir / "training_results.json"
with open(results_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"训练结果已保存: {results_path}")
print()

# ============================================
# 10. 总结
# ============================================
print("[10/10] 训练总结")
print("=" * 80)
print(f"\n模型类型: LightGBM Classifier")
print(f"训练目标: {target}")
print(f"数据集: {len(df)} 条样本")
print(f"特征数量: {len(all_features)}")
print(f"训练时间: {training_time:.2f} 秒")
print()
print("性能指标:")
print(f"  验证集 AUC-ROC: {val_metrics['auc_roc']:.4f}")
print(f"  验证集 F1-Score: {val_metrics['f1_score']:.4f}")
print()
print("输出文件:")
print(f"  - 模型文件: {model_path}")
print(f"  - 特征列表: {features_path}")
print(f"  - 特征重要性: {importance_path}")
print(f"  - 训练结果: {results_path}")
print()
print("=" * 80)
print("[完成] 模型训练成功！")
print("=" * 80)
print()

# ============================================
# 使用建议
# ============================================
print("使用建议:")
print("1. 加载模型进行预测:")
print("   ```python")
print("   import joblib")
print(f"   model = joblib.load('{model_path}')")
print("   predictions = model.predict_proba(X_new)[:, 1]")
print("   ```")
print()
print("2. 如果验证集性能不理想，可以尝试:")
print("   - 调整模型参数（learning_rate, max_depth, n_estimators）")
print("   - 增加训练数据量")
print("   - 使用特征工程创建更多特征")
print("   - 处理类别不平衡（SMOTE, 欠采样等）")
print()
