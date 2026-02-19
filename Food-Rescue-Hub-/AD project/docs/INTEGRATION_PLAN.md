# Listing API 整合方案

## 📋 总结概况

### 当前状态
- **lj分支**：实现了Supplier创建和管理Listing的CRUD功能
- **consumer_homepage分支**：实现了Consumer查看Listing列表的功能

### 核心问题
两个分支都在 `/api/listings` 路径下定义了控制器，但实现方式和返回数据格式不同，直接合并会产生冲突。

### 整合目标
统一后端API结构，使Supplier和Consumer功能共存，各自独立但共享底层数据模型。

---

## ⚠️ 主要冲突点

### 1. Controller路径冲突
| 冲突项 | lj分支 | consumer_homepage分支 |
|--------|--------|----------------------|
| 路径 | `/api/listings` | `/api/listings` |
| GET方法 | 返回 `List<Listing>` (Entity) | 返回 `List<ListingDTO>` (DTO) |
| 架构 | Controller → Repository | Controller → Service → Repository |

### 2. Repository冲突
两个分支都定义了 `ListingRepository.java`：
- **lj分支**：只有基础的 `JpaRepository<Listing, Long>` 方法
- **consumer_homepage分支**：添加了自定义JPQL查询（`findAllActiveListingsWithDetails()`, `findNearbyListings()`）

### 3. 数据返回格式差异
- **lj分支**：直接返回Entity，包含Hibernate代理和循环引用
- **consumer_homepage分支**：返回DTO，包含计算字段（timeRemaining、savingsAmount等）和扁平化的关联数据

---

## 🎯 整合方案：API路径分离

### 方案说明
将Supplier和Consumer的API分离到不同路径下：
- **Supplier API**：`/api/supplier/listings/*` - 用于CRUD操作
- **Consumer API**：`/api/listings/*` - 用于查询展示（只读）

### 方案优势
✅ 清晰的职责分离（Supplier写，Consumer读）
✅ 避免路径冲突
✅ 各自可以独立优化和扩展
✅ 符合RESTful最佳实践
✅ 便于权限控制（未来可以基于路径添加认证）

---

## 🔧 具体改动方案

### 一、lj分支需要的改动

#### 1. 重命名Controller
**文件**：`backend/src/main/java/com/frh/backend/controller/ListingController.java`

```java
// 修改前
@RestController
@RequestMapping("/api/listings")
public class ListingController {
    // ...
}

// 修改后
@RestController
@RequestMapping("/api/supplier/listings")
@CrossOrigin(origins = "*")
public class SupplierListingController {

    @Autowired
    private ListingRepository listingRepository;

    // 保留所有现有方法，路径自动变更：
    // POST   /api/supplier/listings          - createListing()
    // GET    /api/supplier/listings          - getAllListings()
    // GET    /api/supplier/listings/{id}     - getListingById()
    // PUT    /api/supplier/listings/{id}     - updateListing()
    // DELETE /api/supplier/listings/{id}     - deleteListing()
}
```

**改动内容**：
- 类名改为 `SupplierListingController`
- `@RequestMapping` 改为 `"/api/supplier/listings"`
- 添加 `@CrossOrigin` 允许跨域请求
- 方法内容保持不变

#### 2. 扩展Repository（合并查询方法）
**文件**：`backend/src/main/java/com/frh/backend/repository/ListingRepository.java`

```java
@Repository
public interface ListingRepository extends JpaRepository<Listing, Long> {

    // ========== lj分支原有方法（保留） ==========
    // JpaRepository 提供的基础方法：save(), findById(), findAll(), deleteById() 等

    // ========== consumer_homepage分支新增方法 ==========

    // 查找指定状态的listings
    List<Listing> findByStatus(String status);

    // 查找所有active且有库存的listings（带完整关联数据）
    @Query("SELECT l FROM Listing l " +
           "JOIN FETCH l.store s " +
           "JOIN FETCH l.inventory i " +
           "LEFT JOIN FETCH l.photos " +
           "LEFT JOIN FETCH s.supplierProfile sp " +
           "LEFT JOIN FETCH sp.storeType " +
           "WHERE l.status = 'ACTIVE' AND i.qtyAvailable > 0 " +
           "ORDER BY l.createdAt DESC")
    List<Listing> findAllActiveListingsWithDetails();

    // 查找附近的listings（基于经纬度和半径）
    @Query("SELECT l FROM Listing l " +
           "JOIN FETCH l.store s " +
           "JOIN FETCH l.inventory i " +
           "LEFT JOIN FETCH l.photos " +
           "LEFT JOIN FETCH s.supplierProfile sp " +
           "LEFT JOIN FETCH sp.storeType " +
           "WHERE l.status = 'ACTIVE' AND i.qtyAvailable > 0 " +
           "AND (6371 * acos(cos(radians(:lat)) * cos(radians(s.lat)) * " +
           "cos(radians(s.lng) - radians(:lng)) + sin(radians(:lat)) * " +
           "sin(radians(s.lat)))) <= :radius " +
           "ORDER BY l.createdAt DESC")
    List<Listing> findNearbyListings(
        @Param("lat") Double lat,
        @Param("lng") Double lng,
        @Param("radius") Double radius
    );
}
```

**改动内容**：
- 保留JpaRepository基础功能
- 添加consumer_homepage分支的三个自定义查询方法
- 这些方法不影响lj分支的CRUD功能

#### 3. 可选：添加Service层（推荐）
**新文件**：`backend/src/main/java/com/frh/backend/service/SupplierListingService.java`

```java
package com.frh.backend.service;

import com.frh.backend.Model.Listing;
import com.frh.backend.repository.ListingRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * Service for Supplier Listing operations
 */
@Service
public class SupplierListingService {

    @Autowired
    private ListingRepository listingRepository;

    /**
     * Create a new listing with validation
     */
    @Transactional
    public Listing createListing(Listing listing) {
        validateListing(listing);
        return listingRepository.save(listing);
    }

    /**
     * Update existing listing
     */
    @Transactional
    public Listing updateListing(Long id, Listing listingDetails) {
        Listing existingListing = listingRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Listing not found with id: " + id));

        validateListing(listingDetails);

        existingListing.setTitle(listingDetails.getTitle());
        existingListing.setDescription(listingDetails.getDescription());
        existingListing.setOriginalPrice(listingDetails.getOriginalPrice());
        existingListing.setRescuePrice(listingDetails.getRescuePrice());
        existingListing.setPickupStart(listingDetails.getPickupStart());
        existingListing.setPickupEnd(listingDetails.getPickupEnd());
        existingListing.setExpiryAt(listingDetails.getExpiryAt());

        return listingRepository.save(existingListing);
    }

    /**
     * Delete listing
     */
    @Transactional
    public void deleteListing(Long id) {
        if (!listingRepository.existsById(id)) {
            throw new RuntimeException("Listing not found with id: " + id);
        }
        listingRepository.deleteById(id);
    }

    /**
     * Validation logic (from original controller)
     */
    private void validateListing(Listing listing) {
        List<String> errors = new ArrayList<>();

        if (listing.getTitle() == null || listing.getTitle().trim().isEmpty()) {
            errors.add("Title is required");
        }
        if (listing.getOriginalPrice() == null) {
            errors.add("Original price is required");
        } else if (listing.getOriginalPrice().doubleValue() <= 0) {
            errors.add("Original price must be greater than 0");
        }
        if (listing.getRescuePrice() == null) {
            errors.add("Rescue price is required");
        } else if (listing.getRescuePrice().doubleValue() < 0) {
            errors.add("Rescue price cannot be negative");
        }
        if (listing.getPickupStart() == null) {
            errors.add("Pickup start time is required");
        }
        if (listing.getPickupEnd() == null) {
            errors.add("Pickup end time is required");
        }

        if (!errors.isEmpty()) {
            throw new IllegalArgumentException(String.join(", ", errors));
        }

        if (listing.getRescuePrice().compareTo(listing.getOriginalPrice()) >= 0) {
            throw new IllegalArgumentException("Rescue price must be lower than original price");
        }

        if (listing.getPickupStart().isBefore(LocalDateTime.now())) {
            throw new IllegalArgumentException("Pickup start time must be in the future");
        }

        if (listing.getPickupEnd().isBefore(listing.getPickupStart())) {
            throw new IllegalArgumentException("Pickup end time cannot be before start time");
        }
    }
}
```

**说明**：将验证逻辑从Controller移到Service层，让Controller更简洁。

---

### 二、consumer_homepage分支需要的改动

#### 1. 重命名Controller（建议）
**文件**：`backend/src/main/java/com/frh/backend/controller/ListingController.java`

```java
// 修改前
@RestController
@RequestMapping("/api/listings")
@CrossOrigin(origins = "*")
public class ListingController {
    // ...
}

// 修改后
@RestController
@RequestMapping("/api/listings")
@CrossOrigin(origins = "*")
public class ConsumerListingController {

    @Autowired
    private ListingService listingService;

    // 保留所有现有方法：
    // GET /api/listings                    - getAllListings()
    // GET /api/listings/nearby             - getNearbyListings()
    // GET /api/listings/category/{category} - getListingsByCategory()
}
```

**改动内容**：
- 类名改为 `ConsumerListingController`（可选，为了清晰）
- 路径保持 `/api/listings`（这是consumer使用的主要路径）
- 所有方法保持不变

#### 2. 确保Service和DTO存在
**文件**：
- `backend/src/main/java/com/frh/backend/service/ListingService.java` ✅ (已存在)
- `backend/src/main/java/com/frh/backend/dto/ListingDTO.java` ✅ (已存在)

**无需改动**，保持现有实现。

#### 3. Repository确认
**文件**：`backend/src/main/java/com/frh/backend/repository/ListingRepository.java`

确保包含consumer需要的查询方法（在上面lj分支改动中已整合）。

---

### 三、整合后的目录结构

```
backend/src/main/java/com/frh/backend/
├── controller/
│   ├── SupplierListingController.java    # Supplier CRUD API
│   ├── ConsumerListingController.java    # Consumer 只读 API
│   └── ...其他controllers
├── service/
│   ├── SupplierListingService.java       # Supplier业务逻辑（新增，可选）
│   ├── ListingService.java               # Consumer业务逻辑（已存在）
│   └── ...
├── repository/
│   ├── ListingRepository.java            # 整合后的Repository
│   └── ...
├── dto/
│   └── ListingDTO.java                   # Consumer使用的DTO
└── Model/
    ├── Listing.java
    ├── Store.java
    ├── Inventory.java
    └── ...
```

---

## 📊 整合后的API端点总览

### Supplier API（`/api/supplier/listings`）
| 方法 | 路径 | 功能 | 返回类型 |
|------|------|------|----------|
| POST | `/api/supplier/listings` | 创建新listing | `Listing` |
| GET | `/api/supplier/listings` | 获取所有listings（管理用） | `List<Listing>` |
| GET | `/api/supplier/listings/{id}` | 获取单个listing详情 | `Listing` |
| PUT | `/api/supplier/listings/{id}` | 更新listing | `Listing` |
| DELETE | `/api/supplier/listings/{id}` | 删除listing | String |

### Consumer API（`/api/listings`）
| 方法 | 路径 | 功能 | 返回类型 |
|------|------|------|----------|
| GET | `/api/listings` | 获取所有active listings（含详细信息） | `List<ListingDTO>` |
| GET | `/api/listings/nearby?lat=X&lng=Y&radius=Z` | 获取附近listings | `List<ListingDTO>` |
| GET | `/api/listings/category/{category}` | 按分类筛选listings | `List<ListingDTO>` |

---

## 🔄 合并流程建议

### Step 1: 在lj分支上进行改动
```bash
# 1. 切换到lj分支
git checkout lj

# 2. 重命名Controller
# 修改 ListingController.java -> SupplierListingController.java

# 3. 更新Repository，添加自定义查询方法

# 4. 提交改动
git add .
git commit -m "Refactor: Rename to SupplierListingController and add custom queries"
```

### Step 2: 将consumer_homepage合并到lj
```bash
# 1. 合并consumer_homepage分支
git merge consumer_homepage

# 2. 解决冲突（主要是Repository和可能的配置文件）
# - Repository: 保留所有方法（JpaRepository + 自定义查询）
# - Controller: 两个都保留，路径不同不会冲突

# 3. 测试两边功能
# - 测试Supplier API: POST/PUT/DELETE到 /api/supplier/listings
# - 测试Consumer API: GET到 /api/listings

# 4. 提交合并
git add .
git commit -m "Merge: Integrate supplier and consumer listing APIs"
```

### Step 3: 合并到main分支
```bash
# 1. 切换到main
git checkout main

# 2. 合并lj分支
git merge lj

# 3. 运行测试，确保一切正常

# 4. 推送到远程
git push origin main
```

---

## ✅ 验证清单

### 功能验证
- [ ] Supplier可以创建listing（POST /api/supplier/listings）
- [ ] Supplier可以更新listing（PUT /api/supplier/listings/{id}）
- [ ] Supplier可以删除listing（DELETE /api/supplier/listings/{id}）
- [ ] Supplier可以查看自己的listings（GET /api/supplier/listings）
- [ ] Consumer可以查看所有active listings（GET /api/listings）
- [ ] Consumer可以查看附近listings（GET /api/listings/nearby）
- [ ] Consumer可以按分类筛选（GET /api/listings/category/Bakery）

### 数据验证
- [ ] Supplier创建的listing能被Consumer看到（状态为ACTIVE且有库存）
- [ ] ListingDTO包含所有必要字段（storeName, category, photoUrls等）
- [ ] 计算字段正确（timeRemaining, savingsAmount）

### Android App验证
- [ ] Android app能正常获取并显示listings
- [ ] 搜索功能正常
- [ ] 分类筛选正常
- [ ] 图片正常加载

---

## 🚨 注意事项

### 1. 数据类型统一
目前Android代码使用`Double`，后端使用`BigDecimal`：
- **建议**：保持后端使用`BigDecimal`（金融精度）
- Android端Retrofit会自动转换`BigDecimal`到`Double`
- 或者在DTO中提供Double getter：
  ```java
  public Double getRescuePriceAsDouble() {
      return rescuePrice.doubleValue();
  }
  ```

### 2. 跨域配置
确保两个Controller都有`@CrossOrigin`注解，允许Android app访问。

### 3. 错误处理
建议添加统一的异常处理器：
```java
@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<String> handleValidation(IllegalArgumentException e) {
        return ResponseEntity.badRequest().body(e.getMessage());
    }
}
```

### 4. 权限控制（未来）
目前两边API都是公开的，未来需要：
- Supplier API需要认证（检查supplier身份）
- Consumer API保持公开（或只需要consumer认证）

---

## 📝 总结

### 关键改动
1. **lj分支**：`ListingController` → `SupplierListingController`，路径改为 `/api/supplier/listings`
2. **consumer_homepage分支**：保持现有实现，路径仍为 `/api/listings`
3. **Repository**：合并两边的查询方法
4. **文件冲突**：只有`ListingRepository.java`有实际冲突，需要手动合并

### 预期结果
- ✅ 两边功能共存，互不干扰
- ✅ 清晰的职责分离
- ✅ 便于后续扩展和维护
- ✅ Android app无需修改（API路径未变）

---

## 📌 实施进度

### ✅ 已完成
- [x] **2026-01-28 14:20** - consumer_homepage分支修改完成
  - Controller重命名为 `ConsumerListingController`
  - Repository包含所有必要的查询方法
  - Service和DTO确认无误

### 🔄 进行中
- [ ] lj分支修改（待进行）
  - Controller重命名为 `SupplierListingController`
  - 路径改为 `/api/supplier/listings`
  - Repository整合查询方法

### ⏳ 待进行
- [ ] 合并两个分支
- [ ] 功能测试
- [ ] 合并到main分支

---

**文档创建时间**：2026-01-28
**创建者**：Claude (Assistant)
**版本**：v1.1
**最后更新**：2026-01-28 14:20
