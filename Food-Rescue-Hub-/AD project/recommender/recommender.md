------

# A. 用户端 App（Customer-facing）

## A1 个性化推荐（Homepage “For You”）

**你可以用的模型：**

- 规则/基线：距离 + 取货时间窗 + 店铺类型偏好（无模型但必须有）
- 经典推荐：**Item-based CF** / **User-based CF**
- 隐式反馈推荐：**Implicit ALS**（适合 click/purchase 这种）
- CTR/购买概率：**Logistic Regression** / **LightGBM** / **XGBoost**
- 深度推荐（进阶）：**Two-Tower / DSSM**（用户塔+商品塔）

------

## A2 搜索结果排序（Ranking）

**你可以用的模型：**

- 规则排序：距离、取货截止时间、价格、店铺类型
- 机器学习排序：**LightGBM Ranker（强烈推荐）** / **XGBoost Ranker**
- 两阶段检索（进阶）：
  - 召回：向量检索（店铺类型/文本 embedding）
  - 重排：**LightGBM Ranker** 或 **Cross-Encoder（小型 BERT）**

------

## A3 购买/领取概率预测（Claim / Purchase Likelihood）

**你可以用的模型：**

- **Logistic Regression**（最简单可解释）
- **LightGBM / XGBoost**（课程项目最稳）
- 深度（可选）：MLP（不推荐当主打，除非你们很熟）

> 这个分数可以同时用于：排序、推荐、推送优先级、商家洞察

------

# B. 商家端 Web（Supplier-facing）

## B1 商家洞察 Dashboard：哪些容易滞销（Unsold Risk Insights）

**你可以用的模型：**

- 统计基线：按店铺类型/盲盒类型/发布时间段的成交率、滞销率
- 预测模型（更像 ML）：用 **LightGBM / XGBoost / LR** 预测 `P(卖不掉)` 或 `P(能卖掉)`
- 异常检测（可选）：**Isolation Forest**（发现异常低成交的店铺/时段）

------

## B2 最佳发布时间建议（Optimal Posting Time Suggestions）

**你可以用的模型：**

- 简单有效：历史统计 + 分桶（哪个时间段成交率最高）
- 预测驱动：用 **LightGBM / XGBoost** 预测成交概率，然后对不同发布时间做模拟取最大
- 时间序列（店铺级、数据多才用）：**Prophet / ARIMA**
