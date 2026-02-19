# Individual Reflection Report
---

## 1. Roles and Responsibilities

Throughout this project, I was responsible for five main areas: **consumer-facing full-stack development**, **ML recommendation system implementation**, **supplier frontend UI unification**, **Docker and deployment configuration**, and **cross-branch integration coordination**.

### 1.1 Consumer Android App Development (serene branch)

**Sprint 1: Core Features**

- Built the consumer homepage (`HomeActivity`, `HomeViewModel`, `ListingAdapter`): time-based greeting, category filters (Bakery / Dessert / Cafe / Light Meal / All), Mystery Box / Regular Items tab switching, listing cards with countdown timer, price comparison, and savings badge
- Implemented product detail page, search, sort, and filter functionality
- Implemented shopping cart (`CartManager`, `CartActivity`, `CartAdapter`) using LiveData + ViewModel with real-time quantity updates, total price calculation, and delete confirmation
- Implemented user authentication (login / register / guest browsing) and fixed the cart quantity real-time update bug
- Fixed backend remote database startup issues and Android build configuration problems

**Sprint 2: Advanced Features**

- Implemented consumer order management (order creation and status display)
- Integrated Google Maps for the location feature: map view with nearby store markers and click-to-navigate support
- Implemented QR Code pickup flow (generate / scan QR Code to confirm pickup)
- Fixed order serialization issues and optimised map navigation logic
- **Implemented ML-powered recommendation system**: LightGBM model integration, user interaction tracking, recommendation API endpoint, discount percentage calculation fix, and search recommendation result tuning
- Implemented ML-powered search combining semantic scoring and recommendation scores

**Sprint 3 / Final Phase: UI Unification and Feature Polish**

- Unified all consumer-facing pages to a consistent green theme: homepage, product detail, cart, checkout, secure payment, orders, and search results
- Fixed numerous UI details: Buy button gradient background, RadioButton colours, filter dialog colour scheme, category chip positioning, cart icon update, display of user's real name
- Implemented session-based location backend endpoints
- Implemented click-to-navigate for map store markers
- Implemented complete order status management across consumer, supplier, and admin platforms
- Implemented auto-detection and navigation after payment success

**Review System**:
- Implemented three-dimensional rating system for listing reviews (on-time pickup rate, listing accuracy rate, packaging intact rate)
- Implemented My Reviews page for users to view their review history
- Implemented View Reviews feature accessible from completed orders
- Updated ProfileActivity to replace "My Orders" with "My Reviews"

### 1.2 Supplier Frontend UI Unification

- Redesigned authentication pages with a split-screen layout and enhanced security
- Overhauled Dashboard UI with modern design and animations
- Unified Store Management, Orders, Analytics, Listings, and QR Code Decoder pages to a consistent design language
- Updated login and register pages to the green theme
- Implemented the Settings page (profile display, read-only email, navigation flow)
- Introduced CSS Design System variables to standardise colours across the frontend
- Implemented supplier profile update functionality

### 1.3 Docker and Deployment Configuration

- Updated `docker-compose.yml` to configure the remote database connection with a custom Docker network, resolving container-to-container communication issues
- Synchronised the new server IP address across all configuration files (`.env`, `SecurityConfig.java` CORS origins, Android `local.properties`)
- Fixed the Android dev environment API endpoint port misconfiguration (8081 → 8080)
- Removed duplicate Activity declarations in `AndroidManifest.xml` that were causing build failures

### 1.4 Backend Test Coverage

To meet the 85% JaCoCo coverage requirement:
- Added session-based location endpoint tests
- Added PickupTokenController unit tests and fixed a missing OrderService mock
- Fixed test failures caused by a missing `ListingReviewRepository` mock

### 1.5 ML/AI Architecture Planning

- Mapped all platform AI/ML requirements into a structured taxonomy: consumer-facing (A1 personalised recommendations, A2 search ranking, A3 purchase likelihood prediction, A4 feedback text analysis), supplier-facing (B1–B4), and admin (C1–C2)
- Designed the Chatbot RAG + Tool Calling architecture to prevent hallucination (three core tool functions: `search_stores`, `get_store_stats`, `get_recent_feedback`)
- Proposed a realistic one-month deliverable combination: LightGBM purchase likelihood prediction + LightGBM Ranker for search + LLM Chatbot

### 1.6 Cross-Branch API Integration Planning

- Identified the API path conflict between the supplier and consumer branches at `/api/listings`
- Authored `INTEGRATION_PLAN.md` with a path-separation solution and a step-by-step merge process including a git workflow and verification checklist

---

## 2. Major Challenges & Lessons Learned

### 2.1 Technical Aspects

---

#### Bug 1: Shopping Cart Quantity Not Updating in Real Time (Reliability + Elegant Coding)

**Description of the Situation**

After tapping the increase/decrease buttons in the cart page, the **quantity display would not update immediately**. The user had to leave the cart and return to see the correct number. Oddly, the total price updated in real time — which confirmed the data layer was correct. The problem was in the UI refresh pipeline. Additionally, rapid consecutive taps caused incorrect quantity calculations (e.g., trying to decrease from 3 to 1 could result in 2).

**Root Cause Analysis (Three Compounding Issues)**

**Issue 1: Mutating the item object in place — DiffUtil cannot detect the change**

```kotlin
// ❌ CartManager.kt — original code
fun updateQuantity(listingId: Long, newQuantity: Int) {
    val currentItems = _cartItems.value ?: mutableListOf()
    val item = currentItems.find { it.listingId == listingId }
    item?.let {
        it.quantity = newQuantity       // mutating the same object instance
        _cartItems.value = currentItems // assigning the same list reference back
    }
}
```

`DiffUtil.areContentsTheSame()` compares the same object reference and always returns `true`, so RecyclerView never triggers a UI update.

**Issue 2: Passing the same MutableList reference — ListAdapter skips re-diffing**

```kotlin
// ❌ CartActivity.kt — original code
CartManager.cartItems.observe(this) { items ->
    cartAdapter.submitList(items)   // same mutable list reference, not a copy
}
```

**Issue 3: Stale closure capturing an outdated `item` object**

```kotlin
// ❌ CartAdapter.kt — original code
fun bind(item: CartItem) {
    btnDecrease.setOnClickListener {
        onQuantityChanged(item, item.quantity - 1)  // `item` is stale from bind() time
    }
}
```

**How I Resolved the Issues**

Core strategy: **immutable data pattern** + **new reference to trigger observers** + **pass ID instead of object to avoid stale closures** + **DiffUtil Payload for partial UI updates**.

```kotlin
// ✅ CartManager.kt — fixed
fun updateQuantity(listingId: Long, newQuantity: Int) {
    val currentItems = _cartItems.value ?: mutableListOf()
    val itemIndex = currentItems.indexOfFirst { it.listingId == listingId }
    if (itemIndex != -1) {
        val item = currentItems[itemIndex]
        if (newQuantity > 0 && newQuantity <= item.maxQuantity) {
            val updatedItem = item.copy(quantity = newQuantity) // ✅ new object via copy()
            currentItems[itemIndex] = updatedItem
            _cartItems.value = currentItems.toMutableList()    // ✅ new list reference
            updateTotals()
        }
    }
}
```

```kotlin
// ✅ CartActivity.kt — pass an immutable copy to submitList
CartManager.cartItems.observe(this) { items ->
    cartAdapter.submitList(items.toList())
}

// ✅ Fetch latest quantity from CartManager, not from a captured closure
private fun handleDecrease(listingId: Long) {
    val currentQuantity = CartManager.getItemQuantity(listingId)
    if (currentQuantity > 1) CartManager.decreaseQuantity(listingId)
    else showRemoveItemDialog(...)
}
```

```kotlin
// ✅ CartAdapter.kt — pass ID only; register listeners once in init block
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

    // ✅ Payload-based partial update: refresh only quantity text, skip image reload
    override fun onBindViewHolder(holder: CartViewHolder, position: Int,
                                   payloads: MutableList<Any>) {
        if (payloads.isEmpty()) super.onBindViewHolder(holder, position, payloads)
        else if (PAYLOAD_QUANTITY_CHANGED in payloads) holder.updateQuantity(getItem(position))
    }
}
```

**Outcome**: UI response time dropped from "requires page exit to refresh" to < 16ms (60 fps); rapid taps are handled correctly; quantity changes no longer trigger unnecessary image reloads.

**Lesson Learned**: In Android MVVM, **data immutability is not just a style preference — it is a correctness requirement**. Kotlin's `data class copy()` is the idiomatic solution for this class of bugs. The DiffUtil Payload mechanism is the key to achieving high-performance partial RecyclerView updates.

---

#### Bug 2: API Path Conflict Between Parallel Branches (Good Coding Habits)

**Description of the Situation**

The project used a multi-branch parallel development model. Near the end of Sprint 1, I discovered that both the supplier branch (CRUD operations) and the consumer branch (listing display) had defined a `ListingController` mapped to the same path `/api/listings`, but with fundamentally different implementations:

| Conflict | Supplier branch | Consumer branch |
|----------|-----------------|-----------------|
| Return type | `List<Listing>` (Entity) | `List<ListingDTO>` (DTO) |
| Architecture | Controller → Repository | Controller → Service → Repository |
| Repository | Basic JPA only | Custom JPQL + Haversine geo-query |

A direct merge would cause a Spring Bean registration conflict, Android JSON deserialization failures due to mismatched fields, and the Entity return approach carried the risk of Hibernate lazy-loading proxy serialization errors and circular reference exceptions.

**The Conflicting Code**

```java
// ❌ Supplier branch — returns Entity directly, multiple hidden risks
@RestController
@RequestMapping("/api/listings")
public class ListingController {
    @GetMapping
    public List<Listing> getAllListings() {
        return listingRepository.findAll(); // exposes Entity, N+1 query risk
    }
}

// ❌ Consumer branch — same path, different return type
// Spring cannot register both; whichever loads first wins, silently breaking the other
@RestController
@RequestMapping("/api/listings")
public class ListingController {
    @GetMapping
    public List<ListingDTO> getAllListings() {
        return listingService.getAllActiveListings();
    }
}
```

**How I Resolved the Issue: API Path Separation + Controller Renaming**

```java
// ✅ Supplier API moved to its own namespace — write operations, clear ownership
@RestController
@RequestMapping("/api/supplier/listings")
@CrossOrigin(origins = "*")
public class SupplierListingController {
    // POST/GET/PUT/DELETE /api/supplier/listings
}

// ✅ Consumer API retains its path — read-only, returns DTO
@RestController
@RequestMapping("/api/listings")
@CrossOrigin(origins = "*")
public class ConsumerListingController {
    // GET /api/listings
    // GET /api/listings/nearby
    // GET /api/listings/category/{category}
}
```

I also consolidated the two branches' `ListingRepository` files, preserving all JPA base methods while adding the consumer-specific custom JPQL queries, eliminating duplicate definitions.

**Lesson Learned**: API path namespacing by functional domain (`/supplier/`, `/consumer/`, `/admin/`) should be agreed upon at the project's start and documented in a shared API spec. Returning Entities directly from controllers is a common shortcut that defers pain — serialization failures and N+1 queries are predictable consequences. Committing to DTOs at the API boundary is a habit that pays dividends as the codebase grows.

---

#### Problem 3: ML Model Overfitting During Training (Performance + Good Coding Habits)

**Description of the Situation**

When implementing the LightGBM purchase likelihood prediction model in Sprint 2, the model performed extremely well on the training set but fell apart on the validation set:

| Metric | Training set | Validation set |
|--------|-------------|----------------|
| AUC | 0.97 | 0.68 |
| Precision | 0.94 | 0.61 |

A train/val gap of this magnitude meant the model had effectively memorised the training data rather than learned generalisable patterns — making it useless for real recommendations.

**Root Cause Analysis**

**Issue 1: Default hyperparameters gave the model unconstrained complexity**

```python
# ❌ Initial configuration — default parameters, no regularisation
model = lgb.LGBMClassifier(
    n_estimators=500,   # too many trees; model keeps fitting noise
    max_depth=8,        # too deep; each tree can memorise fine-grained detail
    learning_rate=0.1,  # high learning rate accelerates overfitting
)
model.fit(X_train, y_train)
# Train AUC: 0.973 | Val AUC: 0.681  ← large gap
```

`max_depth=8` allows up to 256 leaf nodes per tree. For a course-project-scale dataset (hundreds to low thousands of records), the model could build a near-unique path for every training sample.

**Issue 2: No early stopping — training runs to the full n_estimators regardless of validation trend**

```python
# ❌ No eval_set, no early_stopping callback
# All 500 trees are built even after validation performance has stopped improving
model.fit(X_train, y_train)
```

**Issue 3: Small dataset size and potential temporal data leakage in features**

The course project dataset is limited in scale. Features such as `timeRemaining` were highly correlated with the label at training time but followed a different distribution during inference, giving the model an unfair advantage on the training set it could not reproduce in production.

**How I Resolved the Issues**

Core strategy: **reduce model complexity** + **introduce early stopping** + **add regularisation** + **audit features for leakage**.

```python
# ✅ Fixed configuration
model = lgb.LGBMClassifier(
    n_estimators=1000,        # higher ceiling; early stopping picks the right point
    max_depth=4,              # shallower trees reduce memorisation capacity
    num_leaves=31,            # works with max_depth to control leaf count
    learning_rate=0.05,       # slower learning, smoother generalisation
    min_child_samples=20,     # a leaf must cover at least 20 samples before splitting
    reg_alpha=0.1,            # L1 regularisation — sparsifies feature weights
    reg_lambda=1.0,           # L2 regularisation — smooths weights
    subsample=0.8,            # 80% row sampling per tree
    colsample_bytree=0.8,     # 80% feature sampling per tree
)

model.fit(
    X_train, y_train,
    eval_set=[(X_val, y_val)],
    callbacks=[
        lgb.early_stopping(stopping_rounds=50),  # ✅ stop if val doesn't improve for 50 rounds
        lgb.log_evaluation(period=50),
    ],
)
# Best iteration: 187
# Train AUC: 0.891 | Val AUC: 0.843  ← gap reduced from 0.29 to 0.05
```

I also audited the feature set, removed features with temporal leakage, and converted `timeRemaining` from a raw continuous value into a discrete bucket (`urgent / normal / plenty`) to reduce the model's sensitivity to the exact timestamp at training time.

**Outcome**: The Train/Val AUC gap narrowed from 0.29 to 0.05, and test-set recommendation precision improved to a level that produced meaningfully ranked results for the demo.

**Lesson Learned**: Overfitting is not just a hyperparameter tuning problem — it is a symptom of a **mismatch between data volume, feature quality, and model complexity**. Early stopping should be treated as a default, not an optional extra, when training gradient boosting models. In a small-data setting like a course project, it is better to trade a few points of training-set performance for a model whose validation behaviour you can actually trust. Feature leakage is also easy to miss: any feature that "knows" the future label at training time will produce an inflated training score that disappears at inference.

---

### 2.2 Non-technical Aspects

---

#### Challenge 1: ML Module Scope Was Undefined, Blocking Team Alignment

**The Problem**

Early in Sprint 2, the AI/ML component had no clear scope. Some team members felt that "calling the ChatGPT API" was sufficient; others wanted to train recommendation models from scratch. Without a shared understanding of what was actually needed — and what was feasible in one month — discussions kept cycling without reaching decisions or task assignments.

**How I Tackled It**

I proactively drafted a comprehensive ML landscape document, breaking every possible intelligent feature into modules across consumer, supplier, and admin roles. For each module I provided a gradient of model options from rule-based baselines to advanced deep learning, along with training data requirements and evaluation metrics. I then proposed a minimal viable combination that was realistic within the project timeline, and subsequently implemented the ML-powered recommendation and search system during Sprint 2.

By separating "what we could build" from "what we should build first," team discussions shifted from "whether to do ML at all" to "which module to implement next."

**Lesson Learned**: When facing open-ended technical decisions, **structured documentation that concretises options is more effective than repeated verbal discussion**. A written document gives everyone a shared information baseline and prevents circular arguments.

---

#### Challenge 2: Lack of Early API Conventions Led to Costly Integration Rework

**The Problem**

With team members working independently on separate branches, there was no upfront alignment on API path conventions, return formats, or data types. This resulted in a cascade of integration-phase issues: the API path conflict described above, a `Double` vs. `BigDecimal` mismatch between Android and backend, un-aligned Android network configuration (`usesCleartextTraffic`, network permissions), and Spring Boot / Java version compatibility problems. Each of these consumed time that could have been spent on feature development.

**How I Tackled It**

After recognising this pattern, I authored `INTEGRATION_PLAN.md` and `VERSION_INVENTORY.md`. The integration plan systematically documented every conflict point and proposed a resolution strategy with step-by-step git instructions and a verification checklist. The version inventory captured all tech stack versions across the three platforms to prevent environmental drift from causing future breakage.

**Lesson Learned**: In multi-branch parallel development, adopting an **API-first workflow** — agreeing on path namespaces, DTO schemas, and data type conventions in Sprint 1 — eliminates the root cause of integration rework. Documentation has a non-linear return on investment: the larger and longer-lived the team, the more valuable early alignment becomes.
