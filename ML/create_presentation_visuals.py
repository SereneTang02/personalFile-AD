"""
创建完整的答辩演示可视化图表
包括：数据集分析、架构图、整合现有图表
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.patches import Rectangle
import os

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# 创建输出目录
output_dir = "presentation_visuals"
os.makedirs(output_dir, exist_ok=True)

# 读取数据
print("Reading data...")
df = pd.read_csv('data/trainData/train_data_combined_2000.csv')

print(f"数据集大小: {df.shape}")
print(f"列数: {len(df.columns)}")

# ============================================================================
# 1. 数据集概览 - 总体统计
# ============================================================================
def create_dataset_overview():
    """创建数据集概览图表"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Food Rescue Hub 数据集概览', fontsize=20, fontweight='bold', y=0.98)

    # 1.1 数据集规模
    ax1 = axes[0, 0]
    stats = {
        '总样本数': len(df),
        '特征维度': len(df.columns) - 3,  # 减去标签列
        '用户数': df['user_id'].nunique(),
        '商品数': df['listing_id'].nunique(),
        '店铺数': df['store_id'].nunique()
    }

    bars = ax1.barh(list(stats.keys()), list(stats.values()),
                    color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6'])
    ax1.set_xlabel('数量', fontsize=12, fontweight='bold')
    ax1.set_title('📊 数据集规模统计', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(axis='x', alpha=0.3)

    # 添加数值标签
    for bar, value in zip(bars, stats.values()):
        ax1.text(value, bar.get_y() + bar.get_height()/2,
                f' {value:,}', va='center', fontsize=11, fontweight='bold')

    # 1.2 标签分布
    ax2 = axes[0, 1]
    label_stats = {
        'Viewed': df['viewed'].sum(),
        'Clicked': df['clicked'].sum(),
        'Purchased': df['purchased'].sum()
    }

    colors = ['#3498db', '#2ecc71', '#e74c3c']
    wedges, texts, autotexts = ax2.pie(label_stats.values(), labels=label_stats.keys(),
                                        autopct='%1.1f%%', startangle=90, colors=colors,
                                        textprops={'fontsize': 12, 'fontweight': 'bold'})

    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(11)
        autotext.set_fontweight('bold')

    ax2.set_title('👆 用户行为标签分布', fontsize=14, fontweight='bold', pad=15)

    # 添加图例说明
    legend_labels = [f'{k}: {v:,} ({v/len(df)*100:.1f}%)'
                    for k, v in label_stats.items()]
    ax2.legend(legend_labels, loc='best', fontsize=10)

    # 1.3 价格和距离分布
    ax3 = axes[1, 0]

    # 创建双Y轴
    ax3_twin = ax3.twinx()

    # 价格分布（柱状图）
    price_bins = [0, 5, 10, 15, 20, 30, 50]
    price_labels = ['$0-5', '$5-10', '$10-15', '$15-20', '$20-30', '$30+']
    df['price_range'] = pd.cut(df['rescue_price'], bins=price_bins, labels=price_labels)
    price_counts = df['price_range'].value_counts().sort_index()

    bars = ax3.bar(range(len(price_counts)), price_counts.values,
                   color='#3498db', alpha=0.7, label='价格分布')
    ax3.set_xticks(range(len(price_counts)))
    ax3.set_xticklabels(price_counts.index, rotation=0)
    ax3.set_ylabel('商品数量', fontsize=11, fontweight='bold', color='#3498db')
    ax3.tick_params(axis='y', labelcolor='#3498db')

    # 距离分布（折线图）
    distance_bins = [0, 2, 5, 10, 20, 100]
    distance_labels = ['<2km', '2-5km', '5-10km', '10-20km', '>20km']
    df['distance_range'] = pd.cut(df['distance'], bins=distance_bins, labels=distance_labels)
    distance_counts = df['distance_range'].value_counts().sort_index()

    line = ax3_twin.plot(range(len(distance_counts)), distance_counts.values,
                        color='#e74c3c', marker='o', linewidth=2, markersize=8,
                        label='距离分布')
    ax3_twin.set_ylabel('用户-店铺对数', fontsize=11, fontweight='bold', color='#e74c3c')
    ax3_twin.tick_params(axis='y', labelcolor='#e74c3c')

    ax3.set_xlabel('价格区间 / 距离区间', fontsize=11, fontweight='bold')
    ax3.set_title('💰 价格与距离分布', fontsize=14, fontweight='bold', pad=15)
    ax3.grid(alpha=0.3)

    # 添加图例
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=10)

    # 1.4 店铺类型分布
    ax4 = axes[1, 1]
    store_type_counts = df['store_type'].value_counts()

    # 计算点击率
    store_click_rates = df.groupby('store_type')['clicked'].mean() * 100

    x = range(len(store_type_counts))
    bars = ax4.bar(x, store_type_counts.values, color='#2ecc71', alpha=0.7)
    ax4.set_xticks(x)
    ax4.set_xticklabels(store_type_counts.index, rotation=45, ha='right')
    ax4.set_ylabel('店铺数量', fontsize=11, fontweight='bold')
    ax4.set_title('🏪 店铺类型分布与点击率', fontsize=14, fontweight='bold', pad=15)
    ax4.grid(axis='y', alpha=0.3)

    # 添加点击率标签
    for i, (bar, store_type) in enumerate(zip(bars, store_type_counts.index)):
        click_rate = store_click_rates[store_type]
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                f'{click_rate:.1f}%\n点击率',
                ha='center', va='bottom', fontsize=9, fontweight='bold', color='#e74c3c')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/01_dataset_overview.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 01_dataset_overview.png")
    plt.close()


# ============================================================================
# 2. 用户行为分析
# ============================================================================
def create_user_behavior_analysis():
    """创建用户行为分析图表"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('用户行为深度分析', fontsize=20, fontweight='bold', y=0.98)

    # 2.1 用户活跃度分布
    ax1 = axes[0, 0]
    order_bins = [0, 1, 5, 10, 20, 100]
    order_labels = ['新用户\n(0单)', '1-4单', '5-9单', '10-19单', '20+单']
    df['user_activity'] = pd.cut(df['user_total_orders'], bins=order_bins, labels=order_labels)
    activity_counts = df['user_activity'].value_counts().sort_index()

    colors_gradient = ['#e74c3c', '#f39c12', '#f1c40f', '#2ecc71', '#27ae60']
    bars = ax1.bar(range(len(activity_counts)), activity_counts.values, color=colors_gradient)
    ax1.set_xticks(range(len(activity_counts)))
    ax1.set_xticklabels(activity_counts.index, fontsize=10)
    ax1.set_ylabel('用户数', fontsize=12, fontweight='bold')
    ax1.set_title('👥 用户活跃度分布', fontsize=14, fontweight='bold', pad=15)
    ax1.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, height,
                f'{int(height):,}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # 2.2 时间段分布
    ax2 = axes[0, 1]
    time_period_counts = df['time_period'].value_counts()
    time_order = ['breakfast', 'lunch', 'snack', 'dinner']
    time_period_counts = time_period_counts.reindex(time_order)

    colors_time = ['#f39c12', '#3498db', '#e67e22', '#9b59b6']
    bars = ax2.bar(range(len(time_period_counts)), time_period_counts.values, color=colors_time)
    ax2.set_xticks(range(len(time_period_counts)))
    ax2.set_xticklabels(['早餐', '午餐', '下午茶', '晚餐'], fontsize=11)
    ax2.set_ylabel('浏览次数', fontsize=12, fontweight='bold')
    ax2.set_title('⏰ 用户浏览时间段分布', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, height,
                f'{int(height):,}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    # 2.3 周内/周末分布
    ax3 = axes[1, 0]
    weekend_data = df.groupby('is_weekend').agg({
        'viewed': 'sum',
        'clicked': 'sum',
        'purchased': 'sum'
    })

    x = np.arange(2)
    width = 0.25

    bars1 = ax3.bar(x - width, weekend_data['viewed'], width, label='浏览', color='#3498db')
    bars2 = ax3.bar(x, weekend_data['clicked'], width, label='点击', color='#2ecc71')
    bars3 = ax3.bar(x + width, weekend_data['purchased'], width, label='购买', color='#e74c3c')

    ax3.set_xticks(x)
    ax3.set_xticklabels(['工作日', '周末'], fontsize=12)
    ax3.set_ylabel('行为数量', fontsize=12, fontweight='bold')
    ax3.set_title('📅 工作日 vs 周末用户行为', fontsize=14, fontweight='bold', pad=15)
    ax3.legend(fontsize=11)
    ax3.grid(axis='y', alpha=0.3)

    # 2.4 距离对转化率的影响
    ax4 = axes[1, 1]
    distance_ranges = df['distance_range'].value_counts().sort_index()

    conversion_by_distance = df.groupby('distance_range').agg({
        'viewed': 'sum',
        'clicked': lambda x: (x.sum() / len(x)) * 100,
        'purchased': lambda x: (x.sum() / len(x)) * 100
    })

    x = range(len(conversion_by_distance))
    width = 0.35

    bars1 = ax4.bar([i - width/2 for i in x], conversion_by_distance['clicked'],
                    width, label='点击率', color='#2ecc71', alpha=0.8)
    bars2 = ax4.bar([i + width/2 for i in x], conversion_by_distance['purchased'],
                    width, label='购买率', color='#e74c3c', alpha=0.8)

    ax4.set_xticks(x)
    ax4.set_xticklabels(conversion_by_distance.index, fontsize=10)
    ax4.set_ylabel('转化率 (%)', fontsize=12, fontweight='bold')
    ax4.set_xlabel('距离区间', fontsize=12, fontweight='bold')
    ax4.set_title('📍 距离对转化率的影响', fontsize=14, fontweight='bold', pad=15)
    ax4.legend(fontsize=11)
    ax4.grid(axis='y', alpha=0.3)

    # 添加数值标签
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2, height,
                    f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/02_user_behavior_analysis.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 02_user_behavior_analysis.png")
    plt.close()


# ============================================================================
# 3. 模型架构流程图
# ============================================================================
def create_model_architecture_diagram():
    """创建模型架构流程图"""
    fig, ax = plt.subplots(figsize=(16, 10))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # 标题
    ax.text(50, 95, 'Food Rescue Hub 推荐系统架构',
            ha='center', va='top', fontsize=22, fontweight='bold')

    # 颜色方案
    color_input = '#3498db'
    color_feature = '#2ecc71'
    color_model = '#e74c3c'
    color_output = '#f39c12'

    # ============ 第1层：输入数据 ============
    y_start = 80

    # 用户特征
    user_box = FancyBboxPatch((5, y_start-8), 20, 8,
                             boxstyle="round,pad=0.5",
                             facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.8)
    ax.add_patch(user_box)
    ax.text(15, y_start-4, '👤 用户特征\n(10维)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # 商品特征
    item_box = FancyBboxPatch((30, y_start-8), 20, 8,
                             boxstyle="round,pad=0.5",
                             facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.8)
    ax.add_patch(item_box)
    ax.text(40, y_start-4, '🍕 商品特征\n(8维)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # 店铺特征
    store_box = FancyBboxPatch((55, y_start-8), 20, 8,
                              boxstyle="round,pad=0.5",
                              facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.8)
    ax.add_patch(store_box)
    ax.text(65, y_start-4, '🏪 店铺特征\n(9维)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # 上下文特征
    context_box = FancyBboxPatch((80, y_start-8), 20, 8,
                                boxstyle="round,pad=0.5",
                                facecolor=color_input, edgecolor='black', linewidth=2, alpha=0.8)
    ax.add_patch(context_box)
    ax.text(90, y_start-4, '📍 上下文特征\n(14维)', ha='center', va='center',
            fontsize=11, fontweight='bold', color='white')

    # ============ 箭头：输入 → 特征工程 ============
    y_feature = 60
    for x_pos in [15, 40, 65, 90]:
        arrow = FancyArrowPatch((x_pos, y_start-8), (50, y_feature+10),
                               arrowstyle='->', mutation_scale=30, linewidth=2.5,
                               color='gray', alpha=0.6)
        ax.add_patch(arrow)

    # ============ 第2层：特征工程 ============
    feature_box = FancyBboxPatch((20, y_feature-10), 60, 10,
                                boxstyle="round,pad=0.8",
                                facecolor=color_feature, edgecolor='black',
                                linewidth=2.5, alpha=0.9)
    ax.add_patch(feature_box)
    ax.text(50, y_feature-5, '⚙️ 特征工程层 (48维特征)',
            ha='center', va='center', fontsize=13, fontweight='bold', color='white')
    ax.text(50, y_feature-8, 'User + Item + Store + Context + Interaction + Search',
            ha='center', va='top', fontsize=10, color='white', style='italic')

    # ============ 箭头：特征工程 → 模型 ============
    y_model = 40
    arrow = FancyArrowPatch((50, y_feature-10), (50, y_model+12),
                           arrowstyle='->', mutation_scale=35, linewidth=3,
                           color='gray', alpha=0.7)
    ax.add_patch(arrow)

    # ============ 第3层：LightGBM模型 ============
    model_box = FancyBboxPatch((25, y_model-12), 50, 12,
                              boxstyle="round,pad=0.8",
                              facecolor=color_model, edgecolor='black',
                              linewidth=3, alpha=0.9)
    ax.add_patch(model_box)
    ax.text(50, y_model-3, '🌳 LightGBM 集成模型',
            ha='center', va='center', fontsize=14, fontweight='bold', color='white')
    ax.text(50, y_model-6.5, '248 棵决策树 | 深度=3 | 学习率=0.026',
            ha='center', va='center', fontsize=10, color='white')
    ax.text(50, y_model-9.5, '序列训练 + 误差修正 + 梯度提升',
            ha='center', va='center', fontsize=9, color='white', style='italic')

    # ============ 箭头：模型 → 输出 ============
    y_output = 18
    arrow = FancyArrowPatch((50, y_model-12), (50, y_output+8),
                           arrowstyle='->', mutation_scale=35, linewidth=3,
                           color='gray', alpha=0.7)
    ax.add_patch(arrow)

    # ============ 第4层：预测输出 ============
    output_box = FancyBboxPatch((30, y_output-8), 40, 8,
                               boxstyle="round,pad=0.8",
                               facecolor=color_output, edgecolor='black',
                               linewidth=2.5, alpha=0.9)
    ax.add_patch(output_box)
    ax.text(50, y_output-4, '📊 点击概率预测',
            ha='center', va='center', fontsize=13, fontweight='bold', color='white')
    ax.text(50, y_output-6.5, 'P(click) ∈ [0, 1]',
            ha='center', va='center', fontsize=11, color='white', family='monospace')

    # ============ 第5层：业务应用 ============
    y_business = 5

    ranking_box = FancyBboxPatch((5, y_business-3), 25, 3,
                                boxstyle="round,pad=0.3",
                                facecolor='#9b59b6', edgecolor='black', linewidth=1.5, alpha=0.8)
    ax.add_patch(ranking_box)
    ax.text(17.5, y_business-1.5, '🎯 个性化排序', ha='center', va='center',
            fontsize=10, fontweight='bold', color='white')

    filter_box = FancyBboxPatch((35, y_business-3), 25, 3,
                               boxstyle="round,pad=0.3",
                               facecolor='#9b59b6', edgecolor='black', linewidth=1.5, alpha=0.8)
    ax.add_patch(filter_box)
    ax.text(47.5, y_business-1.5, '🔍 智能过滤', ha='center', va='center',
            fontsize=10, fontweight='bold', color='white')

    push_box = FancyBboxPatch((65, y_business-3), 25, 3,
                             boxstyle="round,pad=0.3",
                             facecolor='#9b59b6', edgecolor='black', linewidth=1.5, alpha=0.8)
    ax.add_patch(push_box)
    ax.text(77.5, y_business-1.5, '📱 精准推送', ha='center', va='center',
            fontsize=10, fontweight='bold', color='white')

    # 箭头：输出 → 业务应用
    for x_pos in [17.5, 47.5, 77.5]:
        arrow = FancyArrowPatch((50, y_output-8), (x_pos, y_business),
                               arrowstyle='->', mutation_scale=20, linewidth=2,
                               color='gray', alpha=0.5)
        ax.add_patch(arrow)

    # ============ 侧边标注 ============
    # 性能指标
    metrics_text = """
    核心指标
    ─────────
    AUC: 0.80
    Recall: 81%
    Precision: 77%
    Hit@10: 96%
    """
    ax.text(4, 40, metrics_text, fontsize=10, verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#ecf0f1',
                     edgecolor='#34495e', linewidth=2, alpha=0.9),
            family='monospace', fontweight='bold')

    # 训练信息
    training_text = """
    训练配置
    ─────────
    样本: 10K
    特征: 48维
    优化: Optuna
    迭代: 50次
    """
    ax.text(96, 40, training_text, fontsize=10, verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#ecf0f1',
                     edgecolor='#34495e', linewidth=2, alpha=0.9),
            family='monospace', fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/03_model_architecture_diagram.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 03_model_architecture_diagram.png")
    plt.close()


# ============================================================================
# 4. 数据集质量评估
# ============================================================================
def create_data_quality_assessment():
    """创建数据质量评估图表"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('数据集质量评估', fontsize=20, fontweight='bold', y=0.98)

    # 4.1 特征完整性
    ax1 = axes[0, 0]
    missing_counts = df.isnull().sum()
    completeness = (1 - missing_counts / len(df)) * 100

    # 只显示数值型特征
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    completeness_numeric = completeness[numeric_cols].head(15)

    bars = ax1.barh(range(len(completeness_numeric)), completeness_numeric.values, color='#2ecc71')
    ax1.set_yticks(range(len(completeness_numeric)))
    ax1.set_yticklabels(completeness_numeric.index, fontsize=9)
    ax1.set_xlabel('完整度 (%)', fontsize=12, fontweight='bold')
    ax1.set_title('✅ 特征完整性分析（Top 15）', fontsize=14, fontweight='bold', pad=15)
    ax1.set_xlim(0, 105)
    ax1.grid(axis='x', alpha=0.3)

    for bar, value in zip(bars, completeness_numeric.values):
        ax1.text(value + 1, bar.get_y() + bar.get_height()/2,
                f'{value:.1f}%', va='center', fontsize=9, fontweight='bold')

    # 4.2 标签平衡性
    ax2 = axes[0, 1]
    label_balance = {
        'Viewed': df['viewed'].mean() * 100,
        'Clicked': df['clicked'].mean() * 100,
        'Purchased': df['purchased'].mean() * 100
    }

    bars = ax2.bar(range(len(label_balance)), label_balance.values(),
                   color=['#3498db', '#2ecc71', '#e74c3c'])
    ax2.set_xticks(range(len(label_balance)))
    ax2.set_xticklabels(label_balance.keys(), fontsize=12)
    ax2.set_ylabel('正样本比例 (%)', fontsize=12, fontweight='bold')
    ax2.set_title('⚖️ 标签平衡性', fontsize=14, fontweight='bold', pad=15)
    ax2.grid(axis='y', alpha=0.3)

    for bar, (key, value) in zip(bars, label_balance.items()):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                f'{value:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

    # 添加平衡线
    ax2.axhline(y=50, color='red', linestyle='--', linewidth=2, alpha=0.5, label='理想平衡线 (50%)')
    ax2.legend(fontsize=10)

    # 4.3 特征分布正态性检验（部分关键特征）
    ax3 = axes[1, 0]
    key_features = ['distance', 'rescue_price', 'discount_rate', 'store_avg_rating']

    positions = range(len(key_features))
    bp = ax3.boxplot([df[feat].dropna() for feat in key_features],
                      positions=positions, widths=0.6,
                      patch_artist=True, showmeans=True)

    colors = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax3.set_xticks(positions)
    ax3.set_xticklabels(['距离(km)', '价格($)', '折扣率', '店铺评分'], fontsize=11)
    ax3.set_ylabel('数值范围', fontsize=12, fontweight='bold')
    ax3.set_title('📦 关键特征分布（箱线图）', fontsize=14, fontweight='bold', pad=15)
    ax3.grid(axis='y', alpha=0.3)

    # 4.4 样本时间分布
    ax4 = axes[1, 1]
    day_counts = df['day_of_week'].value_counts().sort_index()
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    # 确保包含所有7天
    all_days = pd.Series(0, index=range(7))
    all_days.update(day_counts)
    day_counts = all_days

    bars = ax4.bar(range(len(day_counts)), day_counts.values,
                   color=['#3498db' if i < 5 else '#e74c3c' for i in range(7)])
    ax4.set_xticks(range(len(day_counts)))
    ax4.set_xticklabels(days, fontsize=11)
    ax4.set_ylabel('Samples', fontsize=12, fontweight='bold')
    ax4.set_title('Sample Distribution by Day of Week', fontsize=14, fontweight='bold', pad=15)
    ax4.grid(axis='y', alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax4.text(bar.get_x() + bar.get_width()/2, height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/04_data_quality_assessment.png', dpi=300, bbox_inches='tight')
    print("[OK] Generated: 04_data_quality_assessment.png")
    plt.close()


# ============================================================================
# 主函数
# ============================================================================
def main():
    print("=" * 70)
    print("Starting presentation visualization generation...")
    print("=" * 70)

    create_dataset_overview()
    create_user_behavior_analysis()
    create_model_architecture_diagram()
    create_data_quality_assessment()

    print("\n" + "=" * 70)
    print("[SUCCESS] All visualizations generated!")
    print(f"Output directory: {output_dir}/")
    print("=" * 70)

    # List all generated files
    import glob
    files = glob.glob(f'{output_dir}/*.png')
    print("\nGenerated files:")
    for i, file in enumerate(sorted(files), 1):
        print(f"  {i}. {os.path.basename(file)}")


if __name__ == "__main__":
    main()
