# Food Rescue Hub Recommendation System
## Complete Presentation Script - Paragraph Style

---

## Part 2: Dataset Introduction & Analysis (40 seconds)

First, let me introduce our dataset. We collected ten thousand user-item interaction samples, containing unique users, product listings, and partner stores. Each sample is described by 48-dimensional features covering users, items, stores, and contextual information.

**[VISUAL: Show 01_dataset_overview.png]**

**[VISUAL: Show all_features_compact.png - the complete feature wall]**

---

## Part 4: LightGBM Model Architecture & Training Strategy (40 seconds)

For this recommendation task, we selected LightGBM, a gradient boosting decision tree algorithm. 

Our optimized model consists of 248 decision trees with carefully tuned parameters. Each tree has a maximum depth of three levels, keeping them simple to prevent overfitting. We use a learning rate of 0.026, which means small steps for stable learning and better generalization. The model incorporates L2 regularization to prevent overfitting through weight penalties. 

**[VISUAL: Show Architecture_LightGBM_Focus.png - the comprehensive diagram highlighting model configuration and 4-stage training strategy]**

---

## Part 5: Training & Optimization (30 seconds)

To further improve performance, we introduced hyperparameter optimization. We employed the Optuna automated optimization framework with 50 trials. Optuna systematically tested different parameter combinations, including learning rate, tree depth, and regularization strength. After optimization, recall improved by 10.3 percent, meaning we can now discover significantly more items that users are interested in.

**[VISUAL: Show model_comparison_simple.png - the three-stage performance comparison table]**

---

## Part 6: Model Performance Evaluation (25 seconds)

The model achieved outstanding performance across all metrics. Our AUC-ROC score is 0.80, which indicates excellent ability to distinguish between items users will click versus those they won't. 

**[VISUAL: Show 09_roc_curve.png - the ROC curve demonstrating AUC of 0.80]**

---

## Part 7: Feature Importance Insights (30 seconds)

Through decision tree analysis, we discovered the key factors influencing user decisions. The top three most important features are distance, price and pickup time.

These insights directly guide our product optimization strategy. We prioritize nearby stores within two kilometers, highlight low-priced items especially under five dollars, and dynamically adjust ranking based on pickup urgency, giving higher priority to items with imminent pickup windows.

**[VISUAL: Show 07_feature_importance.png - Top 20 feature importance bar chart, highlight the top 3 with a box or pointer]**
