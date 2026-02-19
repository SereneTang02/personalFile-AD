# Food Rescue Hub Recommendation System - Presentation Script (2 minutes)

---

## Introduction (15 seconds)

Now let me introduce our intelligent recommendation system. The primary purpose of this system is to predict which food rescue listings users are most likely to click on, helping users quickly find food items they're interested in while reducing food waste.

---

## Model Architecture (30 seconds)

For this recommendation task, we implemented a **LightGBM model**, which is a gradient boosting decision tree algorithm. LightGBM works by building multiple decision trees sequentially, where each new tree learns from the errors of previous trees. It's particularly effective for our use case because it handles both numerical and categorical features well, trains very quickly, and provides excellent interpretability through feature importance analysis.

Our model uses **48 features** across multiple dimensions. We engineered features capturing user behavior such as purchase history and account age, item characteristics including price and discounts, contextual information like distance and time, and interaction patterns between users and stores.

**📊 Key Chart: Feature Importance**
> Show: `07_feature_importance.png`

---

## Model Performance (30 seconds)

The model achieved outstanding results. Our **AUC-ROC score is 0.80**, which indicates excellent ability to distinguish between items users will click versus items they won't. More importantly, the model achieves **81% recall**, meaning it successfully identifies 81% of items users are actually interested in, and **77% precision**, meaning 77% of our recommendations are relevant.

We validated these results with real user testing. When we recommend the top 10 items to users, we see an impressive **96% hit rate** - meaning on average, 9.6 out of 10 recommended items are actually clicked by users. This demonstrates the model's effectiveness in real-world scenarios.

**📊 Key Charts:**
> - `09_roc_curve.png` - ROC Curve showing AUC = 0.80
> - `12_model_comparison_table.png` - Performance metrics comparison

---

## Feature Importance Insights (35 seconds)

Through the decision tree analysis, we discovered what factors matter most to users when choosing food rescue items. The **top three most important features** are distance, price, and time.

**Distance** is the single most important factor - users strongly prefer listings from nearby stores, typically within 2 kilometers. **Rescue price** ranks second, showing that price sensitivity is crucial in user decision-making. The third most critical factor is **time until pickup starts**, which reflects the urgency aspect - users need to plan when they can pick up the food.

These insights directly inform our product strategy. We prioritize showing nearby stores, highlight low-priced items under $5, and dynamically adjust rankings based on pickup urgency to minimize food waste.

**📊 Key Chart: Feature Importance Rankings**
> Show: `07_feature_importance.png` (highlight top 3 bars)

---

## Conclusion (10 seconds)

In summary, our recommendation system leverages LightGBM with optimized hyperparameters to achieve a 96% recommendation hit rate. The model successfully identifies that distance, price, and time are the key drivers of user decisions, enabling us to deliver personalized recommendations that help users find food they want while supporting Food Rescue Hub's mission to reduce food waste.

---

## 📋 Presentation Checklist

### Charts to Display (in order):

1. **`07_feature_importance.png`** - Feature Importance (Top 20)
   - 📍 Location: `train/visualization_output/`
   - ⏱️ When: During "Model Architecture" and "Feature Importance Insights"
   - 💬 Key point: Distance, price, time are the top 3 factors

2. **`09_roc_curve.png`** - ROC Curve
   - 📍 Location: `train/visualization_output/`
   - ⏱️ When: During "Model Performance"
   - 💬 Key point: Green curve shows optimized model, AUC = 0.80

3. **`12_model_comparison_table.png`** - Model Performance Table
   - 📍 Location: `train/visualization_output/`
   - ⏱️ When: During "Model Performance"
   - 💬 Key point: 81% Recall, 77% Precision, 96% hit rate

### Optional Charts (if asked):

4. **`01_label_distribution.png`** - Data distribution
5. **`06_conversion_rates.png`** - Conversion rates by different dimensions

---

## 🎯 Key Numbers to Remember

```
┌──────────────────────────────────────┐
│  Core Metrics (Must Remember)        │
├──────────────────────────────────────┤
│  96% - Top 10 hit rate               │
│  81% - Recall                        │
│  77% - Precision                     │
│  0.80 - AUC-ROC                      │
│  48 - Total features                 │
│  Top 3: Distance, Price, Time        │
└──────────────────────────────────────┘
```

---

## 💡 Potential Q&A

**Q1: Why LightGBM instead of deep learning?**
A: With 10,000 training samples, LightGBM performs better than deep learning, which typically requires hundreds of thousands of samples. LightGBM also provides better interpretability, which is valuable for understanding user behavior.

**Q2: How do you handle the cold start problem for new users?**
A: Our feature engineering includes non-personalized features like distance, price, and store ratings, so even new users can receive relevant recommendations based on location and item quality.

**Q3: What's the training time?**
A: The optimized model trains in just 0.12 seconds, making it very efficient for regular retraining with new user data.

---

## ⏱️ Time Allocation

- 0:00-0:15 - Introduction (purpose)
- 0:15-0:45 - Model architecture (LightGBM explanation + features)
- 0:45-1:15 - Performance (AUC, Recall, Precision, 96% hit rate)
- 1:15-1:50 - Feature importance (distance, price, time insights)
- 1:50-2:00 - Conclusion

---

**Good luck with your presentation! 🎉**
