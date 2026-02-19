# 🚀 GPT-4 生成高质量训练数据 - 运行指南

## ✅ 已优化配置

### 模型配置
- **模型**: GPT-4 (更真实的数据生成)
- **温度**: 0.9 (高度多样性)
- **Max Tokens**: 8000 (充足的生成空间)

### 数据配置
- **总样本数**: 2000 条
- **每次请求**: 10 条 (确保质量)
- **并行线程**: 15 个 (加快速度)
- **批次数**: 200 次 API 调用

### 数据真实性优化

已添加以下真实场景规则：

1. **用户行为分层**
   - 新用户 (30%): viewed ~10%, clicked ~0.5%
   - 普通用户 (40%): viewed ~15%, clicked ~1.5%
   - 活跃用户 (20%): viewed ~20%, clicked ~3%
   - 超级用户 (10%): viewed ~25%, clicked ~5%

2. **新加坡真实地理位置**
   - Central/Orchard (购物中心区)
   - Marina Bay/CBD (办公区)
   - Tampines (东部居民区)
   - Jurong (西部居民区)
   - Ang Mo Kio (北部居民区)

3. **时间段行为模式**
   - 早餐: Bakery/Cafe 活跃
   - 午餐: Restaurant 活跃
   - 晚餐: 所有类型活跃
   - 夜宵: Coffee Shop 活跃

4. **店铺类型真实定价**
   - Bakery: $3-8 (折扣后)
   - Cafe: $4-7
   - Restaurant: $8-18
   - Supermarket: $6-15
   - Coffee Shop: $5-10

5. **距离和评分影响转化率**
   - 距离越近 → 转化率越高
   - 评分越高 → 转化率越高
   - 熟悉的店铺 → 转化率 +100%

## 📦 安装依赖

```bash
pip install pandas numpy requests tqdm
```

## 🎯 运行脚本

### 步骤 1: 确认配置

打开 `generate_data_with_llm.py`，确认：

```python
# 第 15 行 - API Key (已配置)
API_KEY = "sk-VWfHsT623Z7BcivcX0SY4ZxqZn0gKSao9C5R5M3XVAVXMFvE"

# 第 16 行 - API Base URL (如果是其他服务需要修改)
API_BASE_URL = "https://api.openai.com/v1"

# 第 17 行 - 模型
MODEL_NAME = "gpt-4"  # ✅ 已设置为 GPT-4

# 第 20 行 - 样本数
TOTAL_SAMPLES = 2000  # ✅ 已设置为 2000

# 第 21 行 - 每次生成数量
SAMPLES_PER_REQUEST = 10  # GPT-4 质量优先

# 第 22 行 - 并行数
MAX_WORKERS = 15  # 加快速度
```

### 步骤 2: 运行脚本

```bash
cd D:\personalFile\AD\ML\data
python generate_data_with_llm.py
```

### 步骤 3: 查看输出

生成的文件：
```
trainData/
├── train_data_llm_generated.csv          # 完整的 2000 条数据
├── train_data_llm_batch_01.csv          # 分批数据
├── train_data_llm_batch_02.csv
├── ...
└── train_data_llm_batch_XX.csv
```

## ⏱️ 预计耗时

- **总 API 调用**: 200 次 (2000 / 10)
- **并行线程**: 15 个
- **预计耗时**: 3-5 分钟
- **预计费用**: $3-5 USD (GPT-4 定价)

## 📊 输出示例

运行时会显示实时进度：

```
============================================================
使用大语言模型 API 生成推荐系统训练数据
============================================================
总样本数: 2000
每次请求样本数: 10
并行线程数: 15
API: https://api.openai.com/v1
模型: gpt-4
============================================================

需要 200 次 API 调用

生成进度: 100%|████████████| 200/200 [03:45<00:00, 1.12s/batch]

============================================================
数据生成完成
============================================================
成功生成: 2000 条样本
失败批次: 0
总耗时: 225.34 秒
平均速度: 8.88 样本/秒

数据统计:
有效样本数: 2000
Viewed: 360 (18.00%)
Clicked: 40 (2.00%)
Purchased: 6 (0.30%)
Page Context: Home=1400, Search=600

[OK] 完整数据已保存到: trainData/train_data_llm_generated.csv

保存分批数据...
  [OK] Batch 01: 10 条样本 -> trainData/train_data_llm_batch_01.csv
  [OK] Batch 02: 10 条样本 -> trainData/train_data_llm_batch_02.csv
  ...
```

## 🔧 调整参数

### 如果想生成更多数据

修改第 20 行：
```python
TOTAL_SAMPLES = 5000  # 生成 5000 条
```

### 如果遇到 API 限流

修改第 22 行：
```python
MAX_WORKERS = 5  # 减少并行数
```

### 如果想要更高质量

修改第 21 行：
```python
SAMPLES_PER_REQUEST = 5  # 每次生成更少，但质量更高
```

## ⚠️ 可能的问题

### 问题 1: API Key 无效

**错误**: `401 Unauthorized`

**解决**: 检查 API Key 是否正确，是否有 GPT-4 访问权限

### 问题 2: 余额不足

**错误**: `429 Insufficient quota`

**解决**: 充值或使用 GPT-3.5-turbo

```python
MODEL_NAME = "gpt-3.5-turbo"  # 改用 GPT-3.5
```

### 问题 3: 速率限制

**错误**: `429 Rate limit exceeded`

**解决**: 减少并行数

```python
MAX_WORKERS = 3  # 减少到 3
```

### 问题 4: JSON 解析失败

**现象**: 部分批次生成失败

**原因**: GPT-4 偶尔返回格式不正确

**解决**: 脚本会自动重试 3 次，失败的批次会记录

## 💡 使用建议

### 推荐流程

1. **先小规模测试**
   ```python
   TOTAL_SAMPLES = 100  # 先生成 100 条测试
   ```

2. **检查数据质量**
   - 查看生成的 CSV 文件
   - 确认数据真实性
   - 检查标签分布

3. **扩大规模**
   ```python
   TOTAL_SAMPLES = 2000  # 正式生成
   ```

### 数据质量检查

生成后运行：
```python
import pandas as pd

df = pd.read_csv('trainData/train_data_llm_generated.csv')

# 检查标签分布
print(f"Viewed: {df['viewed'].mean():.2%}")
print(f"Clicked: {df['clicked'].mean():.2%}")
print(f"Purchased: {df['purchased'].mean():.2%}")

# 检查价格分布
print(f"\n价格统计:")
print(df['rescue_price'].describe())

# 检查评分分布
print(f"\n评分统计:")
print(df['store_avg_rating'].describe())
```

## 🎉 生成完成后

生成完成后，你可以：

1. **直接训练模型**
   ```python
   df = pd.read_csv('trainData/train_data_llm_generated.csv')
   # 开始特征工程和模型训练
   ```

2. **合并之前的数据**
   ```python
   df_old = pd.read_csv('trainData/train_data_all.csv')
   df_new = pd.read_csv('trainData/train_data_llm_generated.csv')
   df_combined = pd.concat([df_old, df_new], ignore_index=True)
   ```

3. **数据探索分析**
   - 查看用户行为分布
   - 分析店铺类型偏好
   - 研究时间段影响

---

## 📞 遇到问题？

查看日志输出，脚本会显示：
- 每个批次的状态
- 失败的批次 ID
- 详细的错误信息

如有问题可以：
1. 检查 API Key 和配置
2. 查看错误日志
3. 尝试减少并行数或样本数

Good luck! 🚀
