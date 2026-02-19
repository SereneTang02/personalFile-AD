# 使用 LLM API 生成训练数据 - 使用说明

## ⚠️ 重要提醒

### 1. API 配置确认

你提供的 API key 格式是：`sk-VWfHsT623Z7BcivcX0SY4ZxqZn0gKSao9C5R5M3XVAVXMFvE`

请确认：
- **API 服务商**: OpenAI? 其他兼容服务? 国内大模型?
- **API Base URL**: 默认设置为 `https://api.openai.com/v1`
- **模型名称**: 默认设置为 `gpt-3.5-turbo`

**如果是其他服务（如国内大模型），需要修改脚本中的：**
```python
API_BASE_URL = "https://api.openai.com/v1"  # 修改为实际的 API 地址
MODEL_NAME = "gpt-3.5-turbo"  # 修改为实际的模型名称
```

常见 API 地址：
- OpenAI: `https://api.openai.com/v1`
- Azure OpenAI: `https://{your-resource}.openai.azure.com/`
- 智谱 AI (GLM): `https://open.bigmodel.cn/api/paas/v4/`
- 通义千问: `https://dashscope.aliyuncs.com/api/v1/`
- 文心一言: `https://aip.baidubce.com/rpc/2.0/ai_custom/v1/`

### 2. 费用估算

生成 2000 条样本的预估费用：
- **GPT-3.5-turbo**: ~$0.50 - $1.00 USD
- **GPT-4**: ~$5.00 - $10.00 USD
- 国内大模型通常更便宜

计算方式：
- 每次请求生成 20 条样本
- 总共需要 100 次请求 (2000 / 20)
- 每次请求约消耗 ~500 input tokens + ~2000 output tokens

### 3. 速度对比

**LLM API 方式 (并行)**:
- 10 个并行线程
- 每次请求 ~3-5 秒
- 总耗时: ~30-50 秒
- ⚠️ 需要付费

**原始代码生成方式**:
- 纯本地计算
- 2000 条样本: ~2-3 秒
- ✅ 免费
- ✅ 数据格式完全可控

## 📦 安装依赖

```bash
pip install pandas numpy requests tqdm
```

## 🚀 运行方式

### 方式 1: 直接运行（使用你的 API key）

```bash
cd D:\personalFile\AD\ML\data
python generate_data_with_llm.py
```

### 方式 2: 修改配置后运行

如果你的 API 不是 OpenAI，需要先修改 `generate_data_with_llm.py` 中的：

```python
# 第 15-17 行
API_BASE_URL = "你的实际 API 地址"
MODEL_NAME = "你的模型名称"
```

## 🔧 可调参数

在脚本开头可以调整：

```python
TOTAL_SAMPLES = 2000          # 总样本数
SAMPLES_PER_REQUEST = 20      # 每次生成数量（不建议超过 30）
MAX_WORKERS = 10              # 并行线程数（根据 API 限流调整）
```

## 📊 输出

生成的数据会保存到：
```
trainData/train_data_llm_generated.csv
```

## ⚡ 我的建议

### 建议 1: 使用原始代码生成（推荐）✅

**优点**：
- 免费
- 快速（2-3 秒生成 2000 条）
- 数据质量可控
- 格式完全一致

**运行方式**：
```bash
cd D:\personalFile\AD\ML\data
python generate_fake_data.py
```

然后修改脚本第 287 行：
```python
# 原来
num_samples = np.random.randint(200, 301)

# 改为
num_samples = 200  # 每批固定 200 条，10 批 = 2000 条
```

### 建议 2: 混合方式

1. 用原始代码生成 80% 的数据（1600 条）
2. 用 LLM API 生成 20% 的数据（400 条），增加多样性
3. 合并两份数据

### 建议 3: 先测试小规模

如果你坚持用 LLM API，建议先测试：

```python
# 修改第 20 行
TOTAL_SAMPLES = 100  # 先生成 100 条测试

# 修改第 22 行
MAX_WORKERS = 2  # 减少并行数，避免触发限流
```

看看效果和费用，再决定是否生成 2000 条。

## 🐛 可能的问题

### 问题 1: API 限流

**错误信息**: `Rate limit exceeded`

**解决方案**:
- 减少 `MAX_WORKERS` (如改为 3-5)
- 增加 `SAMPLES_PER_REQUEST` (如改为 30-50)

### 问题 2: API endpoint 不正确

**错误信息**: `404 Not Found` 或 `Connection error`

**解决方案**:
- 确认你的 API 服务商
- 修改 `API_BASE_URL`
- 检查 API key 是否有效

### 问题 3: 返回格式不符合

**错误信息**: `JSON 解析失败`

**解决方案**:
- 不同的大模型返回格式可能不同
- 可能需要调整解析逻辑
- 建议先用原始代码生成

### 问题 4: 生成的数据质量不稳定

**原因**: LLM 生成的数据随机性较大

**解决方案**:
- 降低 temperature (第 77 行)
- 使用原始代码生成更可控

## 💰 费用对比

| 方式 | 时间 | 费用 | 数据质量 | 推荐度 |
|------|------|------|----------|--------|
| 原始代码 | 2-3秒 | 免费 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| LLM API (GPT-3.5) | 30-50秒 | $0.5-1 | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| LLM API (GPT-4) | 60-90秒 | $5-10 | ⭐⭐⭐⭐⭐ | ⭐⭐ |

## 🎯 最终建议

**对于你的需求（2000条训练数据）**:

我强烈建议使用**原始代码生成**，原因：
1. ✅ 免费
2. ✅ 更快（3秒 vs 30-50秒）
3. ✅ 数据格式完全可控
4. ✅ 不需要担心 API 限流
5. ✅ 可以随时调整数据分布

如果你确实想用 LLM API，建议：
- 先确认你的 API 服务商和费用
- 先测试 100 条
- 确认效果后再扩大规模

---

你想使用哪种方式？我可以帮你：
1. 修改原始代码生成 2000 条（推荐）
2. 确认你的 API 配置并调整 LLM 脚本
3. 其他方案
