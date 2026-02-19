"""
推荐系统模型优化脚本
包含超参数调优、类别不平衡处理、交叉验证
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score
from lightgbm import LGBMClassifier
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import RandomUnderSampler
from imblearn.pipeline import Pipeline as ImbPipeline
import optuna
import joblib
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("推荐系统模型优化 - 超参数调优 + 不平衡处理")
print("=" * 80)
print()

# ============================================
# 配置
# ============================================

CONFIG = {
    'data_path': '../data/trainData/train_data_balanced_10000.csv',  # 使用新的平衡数据
    'output_dir': 'models_optimized',
    'test_size': 0.3,
    'random_state': 42,
    'target': 'clicked',

    # Optuna 配置
    'n_trials': 50,  # 优化次数（可以根据时间调整）
    'cv_folds': 3,   # 交叉验证折数

    # 不平衡处理策略
    'imbalance_strategy': 'none',  # 'smote', 'undersample', 'both', 'none' - 新数据已平衡，不需要处理

    'numeric_features': [
        'user_total_orders', 'user_total_spend', 'user_avg_order_value',
        'user_days_since_last_order', 'user_days_since_registration',
        'original_price', 'rescue_price', 'discount_rate',
        'qty_available', 'listing_view_count', 'listing_click_count',
        'listing_order_count', 'listing_ctr',
        'store_avg_rating', 'store_total_orders',
        'store_completion_rate', 'store_on_time_rate',
        'distance', 'within_radius',
        'day_of_week', 'hour_of_day', 'is_weekend',
        'time_until_pickup_start', 'time_until_expiry', 'pickup_window_duration',
        'dietary_match_count', 'user_has_ordered_from_store',
        'user_store_order_count', 'user_store_type_order_count',
        'query_title_similarity', 'query_store_type_match', 'query_dietary_match'
    ],

    'categorical_features': [
        'user_favorite_store_type', 'store_type', 'time_period', 'page_context'
    ]
}

print(f"优化配置:")
print(f"  - Optuna trials: {CONFIG['n_trials']}")
print(f"  - CV folds: {CONFIG['cv_folds']}")
print(f"  - 不平衡策略: {CONFIG['imbalance_strategy']}")
print()

# ============================================
# 1. 加载和预处理数据
# ============================================

print("[1/6] 加载和预处理数据")
print("-" * 80)

df = pd.read_csv(CONFIG['data_path'])
print(f"数据形状: {df.shape}")

# 填充缺失值
df = df.fillna(0)

# 类别特征编码
df_encoded = pd.get_dummies(df, columns=CONFIG['categorical_features'], drop_first=False)

# 获取编码后的特征
encoded_cat_features = [col for col in df_encoded.columns
                        if any(col.startswith(cat + '_') for cat in CONFIG['categorical_features'])]
all_features = CONFIG['numeric_features'] + encoded_cat_features

# 准备 X, y
X = df_encoded[all_features]
y = df_encoded[CONFIG['target']]

print(f"特征数量: {len(all_features)}")
print(f"标签分布: {y.mean():.2%}")
print()

# 数据分割
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=CONFIG['test_size'],
    random_state=CONFIG['random_state'],
    stratify=y
)

print(f"训练集: {len(X_train)}")
print(f"测试集: {len(X_test)}")
print()

# ============================================
# 2. 处理类别不平衡
# ============================================

print("[2/6] 处理类别不平衡")
print("-" * 80)

def apply_imbalance_strategy(X_train, y_train, strategy='smote'):
    """应用不平衡处理策略"""

    if strategy == 'none':
        print("不使用任何不平衡处理")
        return X_train, y_train

    elif strategy == 'smote':
        print("使用 SMOTE 过采样...")
        smote = SMOTE(random_state=CONFIG['random_state'])
        X_resampled, y_resampled = smote.fit_resample(X_train, y_train)

    elif strategy == 'undersample':
        print("使用随机欠采样...")
        rus = RandomUnderSampler(random_state=CONFIG['random_state'])
        X_resampled, y_resampled = rus.fit_resample(X_train, y_train)

    elif strategy == 'both':
        print("使用 SMOTE + 欠采样组合...")
        # 先过采样，再欠采样
        smote = SMOTE(random_state=CONFIG['random_state'])
        rus = RandomUnderSampler(random_state=CONFIG['random_state'])
        pipeline = ImbPipeline([
            ('smote', smote),
            ('rus', rus)
        ])
        X_resampled, y_resampled = pipeline.fit_resample(X_train, y_train)

    else:
        raise ValueError(f"未知的策略: {strategy}")

    print(f"处理前样本数: {len(y_train)} (正样本: {y_train.sum()})")
    print(f"处理后样本数: {len(y_resampled)} (正样本: {y_resampled.sum()})")
    print(f"处理后正样本比例: {y_resampled.mean():.2%}")
    print()

    return X_resampled, y_resampled

X_train_resampled, y_train_resampled = apply_imbalance_strategy(
    X_train, y_train,
    strategy=CONFIG['imbalance_strategy']
)

# ============================================
# 3. 定义优化目标函数
# ============================================

print("[3/6] 定义 Optuna 优化目标")
print("-" * 80)

def objective(trial):
    """Optuna 优化目标函数"""

    # 定义超参数搜索空间
    params = {
        'n_estimators': trial.suggest_int('n_estimators', 100, 500),
        'max_depth': trial.suggest_int('max_depth', 3, 10),
        'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
        'num_leaves': trial.suggest_int('num_leaves', 20, 100),
        'min_child_samples': trial.suggest_int('min_child_samples', 10, 100),
        'subsample': trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
        'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 1.0),
        'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 1.0),
        'random_state': CONFIG['random_state'],
        'n_jobs': -1,
        'verbose': -1
    }

    # 交叉验证
    cv = StratifiedKFold(n_splits=CONFIG['cv_folds'], shuffle=True, random_state=CONFIG['random_state'])

    cv_scores = []
    for train_idx, val_idx in cv.split(X_train_resampled, y_train_resampled):
        X_cv_train = X_train_resampled.iloc[train_idx]
        X_cv_val = X_train_resampled.iloc[val_idx]
        y_cv_train = y_train_resampled.iloc[train_idx]
        y_cv_val = y_train_resampled.iloc[val_idx]

        # 训练模型
        model = LGBMClassifier(**params)
        model.fit(X_cv_train, y_cv_train)

        # 预测和评估
        y_pred_proba = model.predict_proba(X_cv_val)[:, 1]
        auc = roc_auc_score(y_cv_val, y_pred_proba)
        cv_scores.append(auc)

    # 返回平均 AUC
    return np.mean(cv_scores)

print("优化目标: 最大化交叉验证 AUC-ROC")
print()

# ============================================
# 4. 运行超参数优化
# ============================================

print("[4/6] 运行 Optuna 超参数优化")
print("-" * 80)
print(f"开始优化... (共 {CONFIG['n_trials']} 次试验)")
print()

# 创建 Optuna study
study = optuna.create_study(
    direction='maximize',
    sampler=optuna.samplers.TPESampler(seed=CONFIG['random_state'])
)

# 运行优化
study.optimize(objective, n_trials=CONFIG['n_trials'], show_progress_bar=True)

print()
print("优化完成！")
print(f"最佳 AUC: {study.best_value:.4f}")
print(f"\n最佳超参数:")
for key, value in study.best_params.items():
    print(f"  {key}: {value}")
print()

# ============================================
# 5. 使用最佳参数训练最终模型
# ============================================

print("[5/6] 使用最佳参数训练最终模型")
print("-" * 80)

# 最佳参数
best_params = study.best_params.copy()
best_params['random_state'] = CONFIG['random_state']
best_params['n_jobs'] = -1
best_params['verbose'] = -1

# 训练最终模型
print("训练最终模型...")
start_time = datetime.now()

optimized_model = LGBMClassifier(**best_params)
optimized_model.fit(X_train_resampled, y_train_resampled)

training_time = (datetime.now() - start_time).total_seconds()
print(f"训练完成，耗时: {training_time:.2f} 秒")
print()

# ============================================
# 6. 评估优化后的模型
# ============================================

print("[6/6] 评估优化后的模型")
print("-" * 80)

# 在测试集上评估
y_test_pred_proba = optimized_model.predict_proba(X_test)[:, 1]
y_test_pred = optimized_model.predict(X_test)

test_auc = roc_auc_score(y_test, y_test_pred_proba)
test_f1 = f1_score(y_test, y_test_pred)
test_precision = precision_score(y_test, y_test_pred, zero_division=0)
test_recall = recall_score(y_test, y_test_pred, zero_division=0)

print("\n优化后模型在测试集的表现:")
print(f"  AUC-ROC: {test_auc:.4f}")
print(f"  F1-Score: {test_f1:.4f}")
print(f"  Precision: {test_precision:.4f}")
print(f"  Recall: {test_recall:.4f}")
print()

# 加载原始模型进行对比
print("对比原始模型:")
try:
    original_model = joblib.load('models/lightgbm_clicked_model.pkl')
    y_test_pred_proba_orig = original_model.predict_proba(X_test)[:, 1]
    test_auc_orig = roc_auc_score(y_test, y_test_pred_proba_orig)

    print(f"  原始模型 AUC: {test_auc_orig:.4f}")
    print(f"  优化后模型 AUC: {test_auc:.4f}")
    print(f"  提升: {(test_auc - test_auc_orig):.4f} ({(test_auc / test_auc_orig - 1) * 100:+.2f}%)")
except:
    print("  无法加载原始模型进行对比")

print()

# ============================================
# 保存优化后的模型
# ============================================

print("保存优化后的模型")
print("-" * 80)

# 创建输出目录
output_dir = Path(CONFIG['output_dir'])
output_dir.mkdir(exist_ok=True)

# 保存模型
model_path = output_dir / "lightgbm_clicked_optimized.pkl"
joblib.dump(optimized_model, model_path)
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

# 保存优化结果
results = {
    'optimization': {
        'n_trials': CONFIG['n_trials'],
        'best_cv_auc': study.best_value,
        'best_params': study.best_params
    },
    'imbalance_handling': {
        'strategy': CONFIG['imbalance_strategy'],
        'original_samples': len(y_train),
        'resampled_samples': len(y_train_resampled),
        'positive_ratio_after': float(y_train_resampled.mean())
    },
    'test_performance': {
        'auc_roc': test_auc,
        'f1_score': test_f1,
        'precision': test_precision,
        'recall': test_recall
    },
    'training_info': {
        'training_time_seconds': training_time,
        'timestamp': datetime.now().isoformat()
    }
}

results_path = output_dir / "optimization_results.json"
with open(results_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"优化结果已保存: {results_path}")

# 保存 Optuna 优化历史
import matplotlib
matplotlib.use('Agg')  # 非交互式后端
import matplotlib.pyplot as plt

# 绘制优化历史
fig = optuna.visualization.matplotlib.plot_optimization_history(study)
history_path = output_dir / "optimization_history.png"
plt.savefig(history_path, dpi=150, bbox_inches='tight')
print(f"优化历史图已保存: {history_path}")
plt.close()

# 绘制参数重要性
fig = optuna.visualization.matplotlib.plot_param_importances(study)
importance_path = output_dir / "param_importances.png"
plt.savefig(importance_path, dpi=150, bbox_inches='tight')
print(f"参数重要性图已保存: {importance_path}")
plt.close()

print()
print("=" * 80)
print("[完成] 模型优化完成！")
print("=" * 80)
print()
print("优化总结:")
print(f"  - 测试集 AUC: {test_auc:.4f}")
print(f"  - 测试集 F1-Score: {test_f1:.4f}")
print(f"  - 不平衡处理策略: {CONFIG['imbalance_strategy']}")
print(f"  - 优化次数: {CONFIG['n_trials']}")
print()
print("输出文件:")
print(f"  - 优化模型: {model_path}")
print(f"  - 特征列表: {features_path}")
print(f"  - 优化结果: {results_path}")
print(f"  - 优化历史图: {history_path}")
print(f"  - 参数重要性图: {importance_path}")
print()

print("使用建议:")
print("1. 如果优化后的模型表现更好，替换原模型:")
print(f"   cp {model_path} models/lightgbm_clicked_model.pkl")
print()
print("2. 如果表现不理想，可以尝试:")
print("   - 增加 n_trials (更多优化次数)")
print("   - 更改 imbalance_strategy")
print("   - 调整特征工程")
print()
