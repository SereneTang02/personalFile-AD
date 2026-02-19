"""
推荐系统模型推理脚本
用于实际生产环境中的推荐排序
"""

import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

class RecommenderModel:
    """推荐模型封装类"""

    def __init__(self, model_dir='models'):
        """
        初始化推荐模型

        Args:
            model_dir: 模型文件目录
        """
        self.model_dir = Path(model_dir)
        self.model = None
        self.features = None
        self.categorical_features = None

        # 加载模型和配置
        self._load_model()
        self._load_features()

    def _load_model(self):
        """加载训练好的模型"""
        model_path = self.model_dir / 'lightgbm_clicked_model.pkl'
        if not model_path.exists():
            raise FileNotFoundError(f"模型文件不存在: {model_path}")

        self.model = joblib.load(model_path)
        print(f"[OK] 模型已加载: {model_path}")

    def _load_features(self):
        """加载特征配置"""
        features_path = self.model_dir / 'feature_columns.json'
        if not features_path.exists():
            raise FileNotFoundError(f"特征配置文件不存在: {features_path}")

        with open(features_path, 'r', encoding='utf-8') as f:
            feature_config = json.load(f)

        self.features = feature_config['all_features']
        self.categorical_features = feature_config['categorical_features']
        print(f"[OK] 特征配置已加载: {len(self.features)} 个特征")

    def preprocess(self, df):
        """
        预处理输入数据

        Args:
            df: 原始数据 DataFrame

        Returns:
            处理后的 DataFrame，包含所有必需特征
        """
        # 1. 类别特征编码
        df_encoded = pd.get_dummies(
            df,
            columns=self.categorical_features,
            drop_first=False
        )

        # 2. 确保所有特征都存在
        missing_features = set(self.features) - set(df_encoded.columns)
        if missing_features:
            # 添加缺失的特征（填充为0）
            for feature in missing_features:
                df_encoded[feature] = 0

        # 3. 只保留模型需要的特征，按正确顺序
        df_encoded = df_encoded[self.features]

        return df_encoded

    def predict_proba(self, df):
        """
        预测点击概率

        Args:
            df: 输入数据 DataFrame

        Returns:
            点击概率数组
        """
        # 预处理
        X = self.preprocess(df)

        # 预测
        probas = self.model.predict_proba(X)[:, 1]

        return probas

    def recommend(self, df, top_k=20, user_id=None):
        """
        为用户推荐商品

        Args:
            df: 候选商品 DataFrame
            top_k: 返回前 k 个推荐
            user_id: 用户ID（用于过滤）

        Returns:
            推荐结果 DataFrame，按预测分数排序
        """
        # 如果指定了用户，只保留该用户的候选
        if user_id is not None:
            df = df[df['user_id'] == user_id].copy()

        if len(df) == 0:
            print(f"[警告] 用户 {user_id} 没有候选商品")
            return pd.DataFrame()

        # 预测点击概率
        click_probas = self.predict_proba(df)

        # 添加预测分数
        df = df.copy()
        df['predicted_click_proba'] = click_probas

        # 排序并返回 Top-K
        df_sorted = df.sort_values('predicted_click_proba', ascending=False)

        return df_sorted.head(top_k)

    def batch_recommend(self, df, top_k=20):
        """
        为多个用户批量推荐

        Args:
            df: 候选商品 DataFrame（包含多个用户）
            top_k: 每个用户返回前 k 个推荐

        Returns:
            所有用户的推荐结果 DataFrame
        """
        results = []

        # 按用户分组
        for user_id, user_df in df.groupby('user_id'):
            user_recommendations = self.recommend(user_df, top_k=top_k)
            results.append(user_recommendations)

        if results:
            return pd.concat(results, ignore_index=True)
        else:
            return pd.DataFrame()


# ============================================
# 使用示例
# ============================================

def example_usage():
    """使用示例"""
    print("=" * 80)
    print("推荐系统模型推理 - 使用示例")
    print("=" * 80)
    print()

    # 1. 初始化模型
    print("[1/4] 初始化模型")
    print("-" * 80)
    recommender = RecommenderModel(model_dir='models')
    print()

    # 2. 加载测试数据（这里使用训练数据的一部分作为示例）
    print("[2/4] 加载测试数据")
    print("-" * 80)
    data_path = Path('../data/trainData/train_data_combined_2000.csv')
    df = pd.read_csv(data_path)

    # 选择一个用户的候选商品
    test_user_id = df['user_id'].iloc[0]
    print(f"测试用户ID: {test_user_id}")

    # 获取该用户的所有候选商品（这里简化为随机选择20个）
    user_candidates = df[df['user_id'] == test_user_id].head(20)
    print(f"候选商品数量: {len(user_candidates)}")
    print()

    # 3. 单用户推荐
    print("[3/4] 为单个用户推荐")
    print("-" * 80)
    recommendations = recommender.recommend(
        user_candidates,
        top_k=10,
        user_id=test_user_id
    )

    print(f"推荐结果 (Top 10):")
    print(recommendations[[
        'listing_id', 'store_type', 'rescue_price',
        'distance', 'store_avg_rating', 'predicted_click_proba'
    ]].to_string(index=False))
    print()

    # 4. 批量推荐（多个用户）
    print("[4/4] 批量推荐（多个用户）")
    print("-" * 80)

    # 选择前3个不同的用户
    test_users = df['user_id'].unique()[:3]
    batch_candidates = df[df['user_id'].isin(test_users)].head(60)

    print(f"测试用户数: {len(test_users)}")
    print(f"候选商品总数: {len(batch_candidates)}")

    batch_recommendations = recommender.batch_recommend(
        batch_candidates,
        top_k=5
    )

    print(f"\n批量推荐结果:")
    for user_id in test_users:
        user_recs = batch_recommendations[batch_recommendations['user_id'] == user_id]
        print(f"\n用户 {user_id} 的推荐 (Top 5):")
        print(user_recs[[
            'listing_id', 'store_type', 'rescue_price', 'predicted_click_proba'
        ]].to_string(index=False))

    print()
    print("=" * 80)
    print("[完成] 推理示例完成")
    print("=" * 80)


# ============================================
# API 集成示例
# ============================================

def api_integration_example():
    """
    API 集成示例代码
    展示如何在后端 API 中使用推荐模型
    """
    code = '''
# Flask API 集成示例

from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)

# 全局加载模型（启动时加载一次）
recommender = RecommenderModel(model_dir='path/to/models')

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """
    推荐 API

    Request Body:
    {
        "user_id": 123,
        "candidates": [
            {
                "listing_id": 1,
                "store_type": "Bakery",
                "rescue_price": 5.0,
                "distance": 2.5,
                ...
            },
            ...
        ],
        "top_k": 10
    }

    Response:
    {
        "recommendations": [
            {
                "listing_id": 1,
                "predicted_score": 0.85,
                ...
            },
            ...
        ]
    }
    """
    data = request.json
    user_id = data['user_id']
    candidates_data = data['candidates']
    top_k = data.get('top_k', 10)

    # 转换为 DataFrame
    candidates_df = pd.DataFrame(candidates_data)

    # 推荐
    recommendations = recommender.recommend(
        candidates_df,
        top_k=top_k,
        user_id=user_id
    )

    # 返回结果
    return jsonify({
        'user_id': user_id,
        'recommendations': recommendations.to_dict('records')
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
    '''

    print("\n" + "=" * 80)
    print("API 集成示例代码")
    print("=" * 80)
    print(code)


# ============================================
# 主函数
# ============================================

if __name__ == "__main__":
    # 运行使用示例
    example_usage()

    # 打印 API 集成示例
    api_integration_example()

    print("\n使用说明:")
    print("1. 在生产环境中，初始化一次 RecommenderModel 并重复使用")
    print("2. 对于实时推荐，使用 recommend() 方法")
    print("3. 对于批量离线推荐，使用 batch_recommend() 方法")
    print("4. 预测分数越高，推荐优先级越高")
    print()
