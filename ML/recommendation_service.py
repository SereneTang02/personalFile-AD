"""
Food Rescue Hub - 推荐系统 Flask API
为Android应用提供商家推荐服务
使用优化的LightGBM模型
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# ============================================
# 全局加载模型(启动时加载一次)
# ============================================

class StoreRecommender:
    """商家推荐器"""

    def __init__(self, model_dir='train/models_optimized'):
        """初始化推荐模型"""
        self.model_dir = Path(model_dir)
        self.model = None
        self.features = None
        self.categorical_features = None

        # 加载模型和配置
        self._load_model()
        self._load_features()

        print(f"[OK] 商家推荐器初始化完成")

    def _load_model(self):
        """加载优化后的模型"""
        model_path = self.model_dir / 'lightgbm_clicked_optimized.pkl'
        if not model_path.exists():
            raise FileNotFoundError(f"优化模型不存在: {model_path}")

        self.model = joblib.load(model_path)
        print(f"[OK] 优化模型已加载: {model_path}")

    def _load_features(self):
        """加载特征配置"""
        features_path = self.model_dir / 'feature_columns.json'
        if not features_path.exists():
            raise FileNotFoundError(f"特征配置不存在: {features_path}")

        with open(features_path, 'r', encoding='utf-8') as f:
            feature_config = json.load(f)

        self.features = feature_config['all_features']
        self.categorical_features = feature_config['categorical_features']
        print(f"[OK] 特征配置已加载: {len(self.features)} 个特征")

    def preprocess(self, df):
        """预处理输入数据"""
        # 1. 类别特征编码
        df_encoded = pd.get_dummies(
            df,
            columns=self.categorical_features,
            drop_first=False
        )

        # 2. 确保所有特征都存在
        missing_features = set(self.features) - set(df_encoded.columns)
        if missing_features:
            for feature in missing_features:
                df_encoded[feature] = 0

        # 3. 只保留模型需要的特征,按正确顺序
        df_encoded = df_encoded[self.features]

        return df_encoded

    def predict_proba(self, df):
        """预测点击概率"""
        X = self.preprocess(df)
        probas = self.model.predict_proba(X)[:, 1]
        return probas

    def recommend_stores(self, candidates_df, top_k=5, user_id=None):
        """
        推荐商家(按店铺聚合)

        Args:
            candidates_df: 候选商品DataFrame
            top_k: 返回前k个商家
            user_id: 用户ID

        Returns:
            推荐的商家列表
        """
        if len(candidates_df) == 0:
            return []

        # 预测所有候选商品的点击概率
        click_probas = self.predict_proba(candidates_df)
        candidates_df['predicted_score'] = click_probas

        # 按店铺聚合:每个店铺取最高分的商品
        store_recommendations = (
            candidates_df
            .sort_values('predicted_score', ascending=False)
            .groupby('store_id')
            .first()
            .reset_index()
            .sort_values('predicted_score', ascending=False)
            .head(top_k)
        )

        # 构造返回结果
        results = []
        for _, row in store_recommendations.iterrows():
            results.append({
                'store_id': int(row['store_id']),
                'store_name': row.get('store_name', ''),
                'store_type': row.get('store_type', ''),
                'listing_id': int(row['listing_id']),
                'listing_title': row.get('listing_title', ''),
                'rescue_price': float(row['rescue_price']),
                'original_price': float(row['original_price']),
                'discount_rate': float(row.get('discount_rate', 0)),
                'distance': float(row.get('distance', 0)),
                'store_avg_rating': float(row.get('store_avg_rating', 0)),
                'predicted_score': float(row['predicted_score']),
                'photo_url': row.get('photo_url', '')
            })

        return results


# 全局推荐器实例
recommender = None

@app.before_request
def initialize_recommender():
    """在第一次请求前初始化推荐器"""
    global recommender
    if recommender is None:
        try:
            recommender = StoreRecommender()
        except Exception as e:
            print(f"[ERROR] 推荐器初始化失败: {e}")
            return jsonify({'error': '推荐服务初始化失败'}), 500


# ============================================
# API 端点
# ============================================

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'service': 'FRH Recommendation Service',
        'model': 'LightGBM Optimized',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/recommend/stores', methods=['POST'])
def recommend_stores():
    """
    推荐商家API

    Request Body:
    {
        "user_id": 1,
        "candidates": [
            {
                "listing_id": 1,
                "store_id": 1,
                "store_name": "BreadTalk Orchard",
                "store_type": "Bakery",
                "listing_title": "Bread Bundle",
                "rescue_price": 5.0,
                "original_price": 15.0,
                "discount_rate": 0.67,
                "distance": 2.5,
                "store_avg_rating": 4.5,
                ...其他特征...
            },
            ...
        ],
        "top_k": 5
    }

    Response:
    {
        "user_id": 1,
        "recommendations": [
            {
                "store_id": 1,
                "store_name": "BreadTalk Orchard",
                "store_type": "Bakery",
                "listing_id": 1,
                "listing_title": "Bread Bundle",
                "rescue_price": 5.0,
                "original_price": 15.0,
                "predicted_score": 0.85,
                ...
            },
            ...
        ],
        "total_candidates": 100,
        "recommended_count": 5
    }
    """
    try:
        # 解析请求
        data = request.json
        user_id = data.get('user_id')
        candidates_data = data.get('candidates', [])
        top_k = data.get('top_k', 5)

        if not candidates_data:
            return jsonify({
                'error': '候选列表为空',
                'user_id': user_id,
                'recommendations': []
            }), 400

        # 转换为DataFrame
        candidates_df = pd.DataFrame(candidates_data)

        # 推荐商家
        recommendations = recommender.recommend_stores(
            candidates_df,
            top_k=top_k,
            user_id=user_id
        )

        # 返回结果
        return jsonify({
            'user_id': user_id,
            'recommendations': recommendations,
            'total_candidates': len(candidates_data),
            'recommended_count': len(recommendations),
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        print(f"[ERROR] 推荐失败: {e}")
        import traceback
        traceback.print_exc()

        return jsonify({
            'error': str(e),
            'user_id': data.get('user_id') if 'data' in locals() else None,
            'recommendations': []
        }), 500


@app.route('/api/recommend/batch', methods=['POST'])
def recommend_batch():
    """
    批量推荐(多个用户)

    Request Body:
    {
        "requests": [
            {
                "user_id": 1,
                "candidates": [...],
                "top_k": 5
            },
            {
                "user_id": 2,
                "candidates": [...],
                "top_k": 5
            }
        ]
    }
    """
    try:
        data = request.json
        requests_list = data.get('requests', [])

        results = []
        for req in requests_list:
            user_id = req.get('user_id')
            candidates_data = req.get('candidates', [])
            top_k = req.get('top_k', 5)

            if candidates_data:
                candidates_df = pd.DataFrame(candidates_data)
                recommendations = recommender.recommend_stores(
                    candidates_df,
                    top_k=top_k,
                    user_id=user_id
                )
            else:
                recommendations = []

            results.append({
                'user_id': user_id,
                'recommendations': recommendations,
                'recommended_count': len(recommendations)
            })

        return jsonify({
            'results': results,
            'total_users': len(requests_list),
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        print(f"[ERROR] 批量推荐失败: {e}")
        return jsonify({'error': str(e)}), 500


# ============================================
# 启动服务
# ============================================

if __name__ == '__main__':
    print("=" * 80)
    print("Food Rescue Hub - 推荐服务启动中...")
    print("=" * 80)
    print()

    # 预先初始化推荐器
    try:
        recommender = StoreRecommender()
        print()
        print("[OK] 推荐服务准备就绪")
        print()
    except Exception as e:
        print(f"[ERROR] 初始化失败: {e}")
        exit(1)

    # 启动Flask服务
    print("启动Flask服务...")
    print("监听地址: http://0.0.0.0:5000")
    print("健康检查: http://localhost:5000/health")
    print("推荐API: http://localhost:5000/api/recommend/stores")
    print()
    print("=" * 80)
    print()

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # 避免重复加载模型
    )
