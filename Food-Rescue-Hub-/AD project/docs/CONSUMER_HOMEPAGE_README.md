# Food Rescue Hub - Consumer Homepage

消费者商品首页功能实现

## 功能特性

### 已实现功能
✅ 后端 API
- GET /api/listings - 获取所有活跃商品
- GET /api/listings/nearby - 根据位置获取附近商品
- GET /api/listings/category/{category} - 按类别筛选商品

✅ Android 端
- 根据设计图实现的 UI 布局
- 问候语（根据时间自动显示 Good morning/afternoon/evening）
- 搜索栏（搜索商店或商品）
- Mystery Boxes / Regular Items 标签切换
- 类别筛选（Bakery, Dessert, Cafe, Light Meal, All）
- 位置显示（Near Bukit Timah • 2 km radius）
- 商品列表展示：
  - 商店名称和类别
  - 原价 vs 优惠价
  - 节省金额标签（Worth $XX+）
  - 取货时间
  - 剩余时间倒计时
  - 商品图片
  - Buy 按钮
- 底部导航栏（Home, Location, Orders, Profile）

## 项目结构

```
backend/
├── controller/
│   └── ListingController.java      # REST API endpoints
├── service/
│   └── ListingService.java         # Business logic
├── repository/
│   ├── ListingRepository.java      # Data access for listings
│   ├── StoreRepository.java        # Data access for stores
│   └── StoreTypeRepository.java    # Data access for store types
├── dto/
│   └── ListingDTO.java             # Data transfer object
└── Model/
    ├── Listing.java
    ├── Store.java
    └── StoreType.java

android/app/src/main/
├── java/com/example/foodrescuehub/
│   ├── data/
│   │   ├── model/
│   │   │   └── Listing.kt          # Data model
│   │   ├── api/
│   │   │   ├── ApiService.kt       # Retrofit API interface
│   │   │   └── RetrofitClient.kt   # Retrofit configuration
│   │   └── repository/
│   │       └── ListingRepository.kt # Data repository
│   └── ui/
│       └── home/
│           ├── HomeActivity.kt      # Main activity
│           ├── HomeViewModel.kt     # ViewModel
│           └── ListingAdapter.kt    # RecyclerView adapter
└── res/
    ├── layout/
    │   ├── activity_home.xml        # Home page layout
    │   └── item_listing_card.xml    # Listing card layout
    └── menu/
        └── bottom_nav_menu.xml      # Bottom navigation menu
```

## 配置说明

### 后端配置

后端已经配置完成，dummy data 会在启动时自动加载到数据库。

**启动后端服务器：**
```bash
cd backend
mvn spring-boot:run
```

默认端口：8080

### Android 配置

**1. 配置服务器地址**

打开文件：`android/app/src/main/java/com/example/foodrescuehub/data/api/RetrofitClient.kt`

修改 `BASE_URL` 常量：

```kotlin
// 本地开发（使用 Android 模拟器）
private const val BASE_URL = "http://10.0.2.2:8080/"

// 使用真机连接本地电脑
private const val BASE_URL = "http://YOUR_COMPUTER_IP:8080/"

// EC2 服务器
private const val BASE_URL = "http://YOUR_EC2_IP:8080/"
```

**2. 同步项目依赖**

打开 Android Studio，点击 "Sync Project with Gradle Files"

**3. 运行应用**

- 连接 Android 设备或启动模拟器
- 点击 Run 按钮或按 Shift+F10

## API 端点说明

### 1. 获取所有活跃商品
```
GET /api/listings
```

### 2. 获取附近商品
```
GET /api/listings/nearby?lat=1.3431&lng=103.7764&radius=2.0
```
参数：
- `lat` - 纬度
- `lng` - 经度
- `radius` - 搜索半径（公里，默认 5km）

### 3. 按类别筛选
```
GET /api/listings/category/Bakery
```
支持的类别：
- Bakery
- Cafe
- Restaurant
- Supermarket
- Coffee Shop
- All

## 技术栈

### 后端
- Spring Boot 3.x
- Spring Data JPA
- MySQL
- Lombok

### Android
- Kotlin
- MVVM 架构
- Retrofit 2 - HTTP client
- Glide - 图片加载
- Kotlin Coroutines - 异步处理
- LiveData & ViewModel - 响应式编程
- Material Design 3 - UI 组件
- RecyclerView - 列表展示

## 默认数据

应用默认使用 Bukit Timah 地区的位置：
- 纬度：1.3431
- 经度：103.7764
- 搜索半径：2km

可以在 `HomeViewModel.kt` 中修改：
```kotlin
private var userLat = 1.3431
private var userLng = 103.7764
private var searchRadius = 2.0
```

## 待实现功能

🔲 登录功能（等待 supplier 同学完成）
🔲 位置权限和 GPS 定位
🔲 购买流程（订单创建）
🔲 订单管理
🔲 用户资料
🔲 支付集成

## 注意事项

1. **网络权限**：已在 AndroidManifest.xml 中添加
2. **HTTP 连接**：已启用 `usesCleartextTraffic` 以支持 HTTP（开发环境）
3. **最低 SDK**：Android 8.0 (API 26)
4. **时间格式**：使用 ISO 8601 格式
5. **图片加载**：使用 Unsplash 图片（来自 dummy data）

## 问题排查

### 无法连接后端
- 检查后端服务是否运行（端口 8080）
- 检查 BASE_URL 配置是否正确
- 如使用模拟器，确保使用 10.0.2.2
- 如使用真机，确保手机和电脑在同一网络

### 图片无法加载
- 检查网络连接
- 图片来自 Unsplash，需要互联网连接

### 数据为空
- 检查后端是否正确加载了 dummy data
- 查看 Logcat 中的错误信息
- 检查 API 响应是否正常

## 联系方式

如有问题，请查看项目 GitHub Issues。
