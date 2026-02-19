# 个人总结报告
**姓名**：Serene Tang　|　**项目**：Food Rescue Hub　|　**日期**：2026-02-18

---

## 1. 角色与职责（Roles and Responsibilities）

在本项目中，我主要承担**消费者端全栈开发**、**ML 推荐系统实现**、**供应商前端 UI 统一**、**部署配置**以及**多分支整合协调**五个方向的工作。

### 1.1 消费者端 Android App 开发（serene 分支）

**Sprint 1：核心功能搭建**

- 实现消费者首页（`HomeActivity`、`HomeViewModel`、`ListingAdapter`），包含按时间段问候语、分类筛选（Bakery / Dessert / Cafe / Light Meal / All）、Mystery Box / Regular Items 切换、商品卡片（倒计时、价格对比、节省金额标签）
- 实现商品详情页、搜索 / 排序 / 筛选功能
- 实现购物车（`CartManager`、`CartActivity`、`CartAdapter`），基于 LiveData + ViewModel，含实时数量更新、总价计算、删除确认
- 实现用户认证（登录 / 注册 / 游客浏览），修复购物车数量实时更新 Bug
- 修复后端远程数据库启动问题，修复 Android 构建配置问题

**Sprint 2：进阶功能**

- 实现消费者订单管理功能（下单流程、订单状态展示）
- 实现基于地图的位置功能（Google Maps 集成，地图上标注附近商家，支持点击导航）
- 实现 QR Code 取货功能（生成 / 扫描 QR Code 完成取货确认）
- 修复订单序列化问题，优化地图导航逻辑
- **实现 ML 驱动的推荐系统**：LightGBM 模型集成，用户行为埋点收集，推荐接口端点，折扣率计算修复，搜索推荐结果返回优化
- 实现 ML 驱动的搜索（语义搜索 + 推荐分数混合排序）

**Sprint 3 / 最后阶段：UI 统一与功能完善**

- 统一消费者端所有页面为绿色主题（首页、商品详情、购物车、结算、安全支付、订单、搜索结果）
- 修复多个 UI 细节：Buy 按钮渐变背景、RadioButton 颜色、筛选弹窗配色、分类 Chip 位置调整、购物车图标更新、真实用户名显示
- 实现 Session-based 位置后端端点
- 实现地图商家标记点击导航
- 实现完整订单状态管理（消费者 / 商家 / 平台三端联动）
- 实现支付成功后自动检测与跳转

**评价系统**：
- 实现三维评分体系（Listing Review：按时可取率、描述一致率、包装完好率）
- 实现 My Reviews 页面（用户查看自己的历史评价）
- 实现 View Reviews 功能（已完成订单页进入查看）
- 修复 ProfileActivity（将"My Orders"改为"My Reviews"）

### 1.2 供应商端前端 UI 统一

- 重新设计认证页面（分屏布局 + 安全性增强）
- 统一 Dashboard UI（现代设计 + 动画效果）
- 统一 Store Management、Orders、Analytics、Listings、QR Code Decoder 页面风格
- 统一登录 / 注册页为绿色主题
- 实现 Settings 页面（含个人资料展示、邮箱只读、页面跳转）
- 添加 CSS Design System 变量，统一颜色规范
- 实现供应商资料更新功能

### 1.3 Docker 与部署配置

- 更新 `docker-compose.yml`，配置远程数据库连接并设置自定义网络，解决容器间通信问题
- 将服务器 IP 统一更新至新地址（同步更新 `.env`、`SecurityConfig.java` 的 CORS 配置、Android `local.properties`）
- 修复 Android 开发环境 API 端点端口配置错误（dev 环境 8081 → 8080）
- 删除 `AndroidManifest.xml` 中重复的 Activity 声明，解决构建失败问题

### 1.4 后端测试覆盖率

为达到 85% 的 JaCoCo 覆盖率要求：
- 添加 Session-based 位置端点测试
- 添加 PickupTokenController 单元测试，修复 OrderService mock 缺失问题
- 修复 ListingReviewRepository mock 缺失导致的测试失败

### 1.5 ML/AI 模块架构规划

- 梳理平台全部 AI/ML 需求，按消费者端（A1 个性化推荐、A2 搜索排序、A3 购买概率预测、A4 文本分析）/ 商家端（B1–B4）/ 平台端（C1–C2）分模块给出可选模型路径
- 设计 Chatbot RAG + Tool Calling 防幻觉方案（三个工具函数：`search_stores` / `get_store_stats` / `get_recent_feedback`）
- 提出一个月可落地的最小组合：LightGBM 购买概率预测 + LightGBM Ranker 搜索排序 + LLM Chatbot

### 1.6 多分支 API 整合规划

- 分析供应商分支与消费者分支在 `/api/listings` 上的路径冲突
- 撰写 `INTEGRATION_PLAN.md`，提出 API 路径分离方案并制定逐步合并流程

---

## 2. 主要挑战与收获（Major Challenges & Lessons Learned）

### 2.1 技术层面（Technical Aspects）

---

#### Bug 1：购物车数量无法实时更新（可靠性 + 优雅编码）

**问题描述**

在购物车页面点击加 / 减按钮后，**数量不会立即变化**，需要退出页面再返回才能看到正确数字。奇怪的是，总价却能实时更新——说明数据层已正确修改，问题出在 UI 刷新链路上。同时，快速连续点击时还会出现数量计算错误（例如从 3 快速减到 1，最终可能变成 2）。

**排查过程**

首先通过对比现象定位层次：总价能更新 → LiveData 的 `_totalPrice` 赋值了新的 `Double` 值，说明 `CartManager` 内部逻辑执行正常；数量不更新 → `RecyclerView` 的 item 没有重新绑定。随即转向 `DiffUtil` 的比较逻辑，在日志中打印 `oldItem == newItem` 的结果，发现始终为 `true`——确认是对象引用未变导致 DiffUtil 判断"内容相同"。接着检查 `CartAdapter` 的点击回调，加入日志后发现快速点击时回调使用的是旧值，锁定闭包捕获问题。三个原因层层叠加，共同造成了这一故障。

**根本原因（三层叠加）**

**原因一：直接修改可变对象，DiffUtil 感知不到变化**

```kotlin
// ❌ CartManager.kt — 原代码
fun updateQuantity(listingId: Long, newQuantity: Int) {
    val currentItems = _cartItems.value ?: mutableListOf()
    val item = currentItems.find { it.listingId == listingId }
    item?.let {
        it.quantity = newQuantity       // 直接修改原对象
        _cartItems.value = currentItems // 传回同一个列表引用
    }
}
```

`DiffUtil.areContentsTheSame()` 比较的是同一个对象实例，永远返回 `true`，RecyclerView 不触发 UI 更新。而总价之所以能更新，是因为 `_totalPrice` 每次都赋值了一个全新的 `Double`，LiveData 检测到引用变化才会通知观察者——这一对比直接说明了问题所在。

**原因二：传递同一个 MutableList 引用，ListAdapter 不重新计算**

```kotlin
// ❌ CartActivity.kt — 原代码
CartManager.cartItems.observe(this) { items ->
    cartAdapter.submitList(items)   // 传的是可变列表本身，不是副本
}
```

**原因三：闭包捕获了 `bind()` 时的旧 `item` 对象**

```kotlin
// ❌ CartAdapter.kt — 原代码
fun bind(item: CartItem) {
    btnDecrease.setOnClickListener {
        onQuantityChanged(item, item.quantity - 1)  // item 是 bind 时的快照，已过时
    }
}
```

**解决方案**

核心策略：**不可变数据** + **新引用触发** + **ID 传递避免过时闭包** + **Payload 局部更新**。

```kotlin
// ✅ CartManager.kt — 修复后
fun updateQuantity(listingId: Long, newQuantity: Int) {
    val currentItems = _cartItems.value ?: mutableListOf()
    val itemIndex = currentItems.indexOfFirst { it.listingId == listingId }
    if (itemIndex != -1) {
        val item = currentItems[itemIndex]
        if (newQuantity > 0 && newQuantity <= item.maxQuantity) {
            val updatedItem = item.copy(quantity = newQuantity) // ✅ 新对象实例
            currentItems[itemIndex] = updatedItem
            _cartItems.value = currentItems.toMutableList()    // ✅ 新列表引用
            updateTotals()
        }
    }
}
```

```kotlin
// ✅ CartActivity.kt — 传递不可变列表副本
CartManager.cartItems.observe(this) { items ->
    cartAdapter.submitList(items.toList())
}

// ✅ 从 CartManager 实时获取最新数量，不依赖闭包捕获的旧值
private fun handleDecrease(listingId: Long) {
    val currentQuantity = CartManager.getItemQuantity(listingId)
    if (currentQuantity > 1) CartManager.decreaseQuantity(listingId)
    else showRemoveItemDialog(...)
}
```

```kotlin
// ✅ CartAdapter.kt — 只传 ID，监听器移至 init 块（只注册一次，避免重复绑定）
class CartAdapter(
    private val onIncreaseClick: (Long) -> Unit,
    private val onDecreaseClick: (Long) -> Unit,
    ...
) {
    private var currentListingId: Long = -1

    init {
        btnDecrease.setOnClickListener {
            if (currentListingId != -1L) onDecreaseClick(currentListingId)
        }
    }

    // ✅ Payload 局部更新：仅刷新数量文本，不触发完整的 onBindViewHolder，避免图片重载
    override fun onBindViewHolder(holder: CartViewHolder, position: Int,
                                   payloads: MutableList<Any>) {
        if (payloads.isEmpty()) super.onBindViewHolder(holder, position, payloads)
        else if (PAYLOAD_QUANTITY_CHANGED in payloads) holder.updateQuantity(getItem(position))
    }
}
```

**效果**：UI 响应时间从"需退出页面才刷新"降至 < 16ms（60fps）；快速连续点击数量计算准确；数量变化时不再触发图片重载，列表滚动流畅度也得到提升。

**收获**：这个 Bug 让我深刻理解了 Android 响应式 UI 框架的工作原理——**LiveData 和 DiffUtil 的触发条件都依赖引用变化，而不是值变化**。在响应式架构中，"看起来赋值了"和"框架检测到了变化"是两件不同的事。Kotlin data class 的 `copy()` 不只是语法糖，而是在不可变数据模式下维护正确性的关键机制。此外，这次排查过程也让我养成了一个习惯：遇到"部分更新、部分不更新"的症状时，先通过对比"哪个能更新"来定位问题所在的层次，比从头盲目检查代码要高效得多。

---

#### Bug 2：多分支合并时 API 路径冲突（良好编码习惯）

**问题描述**

项目采用多分支并行开发。临近 Sprint 1 合并时，供应商分支（CRUD 功能）和消费者分支（展示功能）都在 `/api/listings` 路径下注册了 `ListingController`，但实现完全不同：

| 冲突点 | 供应商分支 | 消费者分支 |
|--------|---------|----------------------|
| 返回类型 | `List<Listing>`（Entity） | `List<ListingDTO>`（DTO） |
| 架构 | Controller → Repository | Controller → Service → Repository |
| Repository 方法 | 仅基础 JPA | 含自定义 JPQL + Haversine 地理查询 |

若直接合并，Spring 启动时会抛出 `BeanDefinitionOverrideException`（或在某些配置下静默覆盖，后加载的 Controller 覆盖先加载的），导致其中一方的所有接口失效。即使能启动，Android 端也会因 JSON 字段不一致（Entity 含 Hibernate 代理字段，DTO 则是扁平化结构）而解析失败，排查成本极高。此外，直接暴露 JPA Entity 还会引发 Hibernate 懒加载代理的序列化异常，以及双向关联导致的循环引用问题。

**关键冲突代码**

```java
// ❌ 供应商分支 — 直接返回 Entity
@RestController
@RequestMapping("/api/listings")
public class ListingController {
    @GetMapping
    public List<Listing> getAllListings() {
        // findAll() 触发全表扫描 + N+1 查询（每条 Listing 再查关联的 Store、Inventory）
        return listingRepository.findAll();
    }
}

// ❌ 消费者分支 — 同路径，返回类型不同
// Spring 只能注册其中一个，另一个的接口会全部失效
@RestController
@RequestMapping("/api/listings")
public class ListingController {
    @GetMapping
    public List<ListingDTO> getAllListings() {
        return listingService.getAllActiveListings();
    }
}
```

**解决方案：API 路径分离 + Controller 重命名**

```java
// ✅ 供应商端改为独立路径，职责清晰（写操作）
@RestController
@RequestMapping("/api/supplier/listings")
@CrossOrigin(origins = "*")
public class SupplierListingController {
    // POST/GET/PUT/DELETE /api/supplier/listings
}

// ✅ 消费者端保持原路径，只读，统一返回 DTO
@RestController
@RequestMapping("/api/listings")
@CrossOrigin(origins = "*")
public class ConsumerListingController {
    // GET /api/listings
    // GET /api/listings/nearby?lat=X&lng=Y&radius=Z
    // GET /api/listings/category/{category}
}
```

同时将两个分支的 `ListingRepository` 合并，保留 JPA 基础方法并整合消费者端的自定义 JPQL 查询（包含 `JOIN FETCH` 避免 N+1、Haversine 公式做地理距离过滤），避免重复定义。消费者端的 `ListingService` 则负责将 Entity 转换为 DTO，计算 `timeRemaining`、`savingsAmount` 等派生字段，Controller 层只做路由，不含业务逻辑。

**收获**：这次经历让我认识到，**API 路径命名空间是团队协作的隐性契约**——没有显式约定时，每个人都会自然地用最直观的名字，导致命名碰撞。按功能域（`/supplier/`、`/consumer/`、`/admin/`）划分路径不只是架构整洁的问题，更是避免合并时"惊喜"的工程实践。另外，Controller 直接返回 Entity 是我在这个项目中见过的最常见的"欠债"写法——短期省了写 DTO 的时间，但一旦关联关系变复杂，序列化问题就会以各种形式爆发。

---

#### Problem 3：ML 模型训练时的过拟合问题（性能 + 良好编码习惯）

**问题描述**

在 Sprint 2 实现 LightGBM 购买概率预测模型时，发现模型在训练集上表现极好，但在验证集上效果远不理想：

| 指标 | 训练集 | 验证集 |
|------|--------|--------|
| AUC | 0.97 | 0.68 |
| Precision | 0.94 | 0.61 |

如此大的 train/val gap 说明模型"记住了"训练数据，而非学习到可泛化的规律，无法用于真实推荐场景。

**根本原因分析**

**原因一：超参数过于宽松，模型复杂度失控**

```python
# ❌ 初始配置 — 默认参数，无正则化约束
model = lgb.LGBMClassifier(
    n_estimators=500,   # 树太多，模型持续拟合噪声
    max_depth=8,        # 树太深，每棵树都能记住细节
    learning_rate=0.1,  # 学习率偏高，快速过拟合
)
model.fit(X_train, y_train)
# Train AUC: 0.973 | Val AUC: 0.681  ← 差距巨大
```

`max_depth=8` 允许树生长到 256 个叶节点，对于课程项目这种小数据集（数百到数千条记录），模型完全可以为每个训练样本记住一条独立的路径。

**原因二：没有早停机制，训练轮数无上限**

```python
# ❌ 没有 eval_set，也没有 early_stopping
# n_estimators=500 意味着无论验证集是否在提升，都会训练完 500 棵树
model.fit(X_train, y_train)
```

**原因三：数据集规模有限，特征中存在时间泄露风险**

课程项目数据量较小，部分特征（如 `timeRemaining`）在训练时包含了与标签高度相关的时间信息，模型在训练集上能利用这些信息完美拟合，但在真实预测时这些信息的分布与训练期不一致。

**解决方案**

核心策略：**降低模型复杂度** + **引入早停** + **正则化约束** + **特征审查**。

```python
# ✅ 修复后的配置
model = lgb.LGBMClassifier(
    n_estimators=1000,        # 上限放宽，由早停决定实际轮数
    max_depth=4,              # 限制树深，减少记忆能力
    num_leaves=31,            # 与 max_depth 配合，控制叶节点数
    learning_rate=0.05,       # 降低学习率，更平缓地学习
    min_child_samples=20,     # 叶节点至少需要 20 个样本才能分裂
    reg_alpha=0.1,            # L1 正则化，稀疏化特征权重
    reg_lambda=1.0,           # L2 正则化，平滑权重
    subsample=0.8,            # 每棵树随机使用 80% 的行
    colsample_bytree=0.8,     # 每棵树随机使用 80% 的特征
)

model.fit(
    X_train, y_train,
    eval_set=[(X_val, y_val)],
    callbacks=[
        lgb.early_stopping(stopping_rounds=50),  # ✅ 验证集 50 轮不提升则停止
        lgb.log_evaluation(period=50),
    ],
)
# Best iteration: 187
# Train AUC: 0.891 | Val AUC: 0.843  ← gap 显著收窄
```

同时对特征进行了审查，移除了与标签存在时间泄露的高相关特征，并将 `timeRemaining` 改为分桶的离散特征（`time_bucket: urgent / normal / plenty`），降低模型对单次时间值的依赖。

**效果**：Train/Val AUC 差距从 0.29 压缩至 0.05，模型在测试集上的推荐精度也明显提升，最终可在答辩中展示有意义的推荐结果。

**收获**：过拟合不只是"调参问题"，更是**数据、特征、模型复杂度三者匹配度**的问题。Early stopping 是训练 Boosting 模型时最有效的防过拟合手段之一，应该作为默认配置而非可选项。在数据量受限的课程项目中，宁可用更保守的超参数（浅树、强正则）牺牲一点训练集表现，换取更可信的泛化能力。

---

### 2.2 非技术层面（Non-technical Aspects）

---

#### 挑战一：ML 模块边界不清，团队迟迟无法达成共识

**问题描述**

Sprint 2 早期，项目的 ML / AI 组件职责范围始终模糊：部分成员认为直接调用 ChatGPT API 即可，另一些人希望训练推荐模型，但没有人系统梳理过"到底需要哪些智能功能"以及"哪些在一个月内可以真正交付"。每次讨论都很发散，无法落到具体分工。这个问题在项目中段尤为突出，因为 ML 模块是答辩的重要亮点，讨论卡住直接影响其他模块的开发节奏。

**解决方式**

我主动整理了一份 ML 方案全景文档，将所有需求按角色分模块列出，每个模块从"规则基线"到"进阶深度学习"给出梯度选项，并明确标注各选项的训练数据要求、推理延迟预期和评估指标。关键在于文档不只列出"能做什么"，更明确指出"一个月内推荐做什么"，给出了一个最小落地组合。

有了这份文档之后，团队的讨论有了共同的参照物，从"要不要做 ML"具体化为"先实现购买概率预测还是先实现搜索排序"。我随后在 Sprint 2 期间将 LightGBM 推荐系统集成进消费者端，把文档里的方案变成了可演示的功能。

**收获**：面对开放性技术决策，**让讨论"有形化"比让讨论"充分"更重要**。一份列明选项、标注约束、给出推荐的文档，比反复开会更能推动决策。这次经历也让我意识到，在技术团队里主动做"架构规划"这类前置工作，即使不在自己的直接职责范围内，也能显著降低整个团队的摩擦成本。

---

#### 挑战二：并行开发缺乏早期 API 约定，集成阶段产生大量返工

**问题描述**

由于各成员在不同分支独立推进，在路径规范、返回格式、数据类型等方面没有提前对齐，导致集成阶段出现一系列额外工作：除上述 API 路径冲突外，还有 Android 端使用 `Double` 而后端使用 `BigDecimal` 的精度类型不一致、Android 的 HTTP 明文配置和网络权限未提前对齐、版本依赖问题（Spring Boot 与 Java 版本兼容性）等。每一个单独看都是小问题，但叠加在一起占用了大量本可用于功能开发的时间，而且在截止日期临近时才集中爆发，压力倍增。

**解决方式**

在意识到这个模式之后，我主动起草了 `INTEGRATION_PLAN.md` 和 `VERSION_INVENTORY.md`：前者系统梳理了所有冲突点、提出逐步合并方案（含 git 操作步骤和验证清单），后者记录了各端技术栈版本以防止后续环境问题。这两份文档不只解决了当下的冲突，也成为了后续 Sprint 合并时的参考基准。

**收获**：我在这个项目中学到的最重要的团队协作教训是：**集成问题越晚发现，修复成本越高**。理想的做法是在 Sprint 1 第一周就开一次专门的"接口约定会"，用半小时把路径、格式、类型约定写进一份共享文档，后续所有分支都遵守这份约定。这比在 Sprint 3 花几天解决冲突要高效得多。

---

#### 挑战三：超出原定范围的跨模块 UI 统一工作

**问题描述**

项目进入最后阶段时，供应商端前端各页面的视觉风格高度不一致——每个页面由不同成员在不同时间开发，颜色、字体、按钮样式、间距都各自为政。这一问题在演示时会给评审留下"产品不成熟"的印象，但原本并不在我的职责范围内。此时距离答辩只剩不到两天。

**解决方式**

我主动接下了这部分工作。首先建立了 CSS Design System 变量文件，将项目的主色（绿色系）、文字层级、间距规范集中定义为变量，确保后续修改只需改一处。接着按页面依次更新：Dashboard → Store Management → Orders → Analytics → Listings → QR Code Decoder → 登录 / 注册 → Settings，每个页面套用统一的 class 和变量，同时为 Dashboard 添加了动画效果提升交互感。整个过程集中在两天内完成，同步进行的还有消费者端自己的绿色主题统一工作。

**收获**：**Design System 变量化是大规模 UI 统一的前提**，如果一开始就把颜色和间距写成硬编码的字面量，后期统一的代价会成倍放大。这次经历也让我意识到，愿意主动承担"不在自己 ticket 里"但对团队整体交付质量有影响的工作，是推动项目走向高质量呈现的关键。当然，这类工作也需要提前与相关成员沟通，避免改动他人代码时产生误解。

---

#### 挑战四：截止日期前 CI/CD 流水线频繁失败

**问题描述**

在项目最后一天，多名成员同时高频推送代码，CI/CD 流水线出现多次失败。失败原因往往是测试中缺少 mock（例如 `ListingReviewRepository`、`OrderService` 等），而这些 mock 在功能开发阶段被忽视了。每次修复一个失败的测试，又可能引出下一个依赖缺失，形成连锁反应。由于流水线红掉会阻塞所有人的合并，这个问题直接影响到整个团队的最终提交节奏。

**解决方式**

我逐一分析失败的测试，补充缺失的 mock，并通过触发 CI 重跑来验证修复。在修复过程中发现部分测试的问题不只是 mock 缺失，还有测试本身对真实业务逻辑的覆盖不足——于是同步补充了 Session-based 位置端点和 PickupTokenController 的测试用例，最终将覆盖率推到了 85% 以上的要求。

**收获**：**测试是持续维护的基础设施，不是最后一天才补的文档**。在 Sprint 进行过程中，每实现一个新功能就同步写对应的测试，比在截止日期前集中补测要省力得多，也不会在最关键的时刻给整个团队制造阻塞。这次经历让我对 CI/CD 的"流水线绿色"有了更直接的体感——它不只是一个技术指标，而是团队能否顺利协作的信号灯。

---

*作者：Serene Tang　|　提交日期：2026-02-18*
