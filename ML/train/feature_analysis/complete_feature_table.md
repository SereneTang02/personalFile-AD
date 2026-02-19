# Complete Feature Table - Food Rescue Hub Recommendation System

**Total Features**: 48

---

## Context Features

**Count**: 14 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 1 | distance | Numeric | 388 | Distance between user and store (km) |
| 4 | time_until_pickup_start | Numeric | 292 | Hours until pickup window starts |
| 6 | pickup_window_duration | Numeric | 275 | Duration of pickup window (hours) |
| 8 | time_until_expiry | Numeric | 255 | Hours until item expires |
| 22 | day_of_week | Numeric | 123 | Day of week (0=Monday, 6=Sunday) |
| 23 | hour_of_day | Numeric | 121 | Hour of day (0-23) |
| 29 | within_radius | Numeric | 62 | Whether within user's preferred radius (0/1) |
| 30 | page_context_home | Categorical (One-Hot) | 28 | Page context (home/search) = home |
| 31 | time_period_snack | Categorical (One-Hot) | 25 | Time period (breakfast/lunch/dinner/snack) = snack |
| 38 | time_period_lunch | Categorical (One-Hot) | 10 | Time period (breakfast/lunch/dinner/snack) = lunch |
| 39 | time_period_breakfast | Categorical (One-Hot) | 9 | Time period (breakfast/lunch/dinner/snack) = breakfast |
| 43 | time_period_dinner | Categorical (One-Hot) | 6 | Time period (breakfast/lunch/dinner/snack) = dinner |
| 45 | page_context_search | Categorical (One-Hot) | 5 | Page context (home/search) = search |
| 48 | is_weekend | Numeric | 2 | Whether it's weekend (0/1) |

## User Features

**Count**: 10 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 2 | user_days_since_registration | Numeric | 315 | Days since user registration |
| 11 | user_total_spend | Numeric | 228 | Total amount spent by user ($) |
| 15 | user_avg_order_value | Numeric | 197 | Average order value per transaction ($) |
| 18 | user_total_orders | Numeric | 167 | Total number of orders placed by user |
| 21 | user_days_since_last_order | Numeric | 150 | Days since user's last order |
| 32 | user_favorite_store_type_Cafe | Categorical (One-Hot) | 18 | User's favorite store type = Cafe |
| 33 | user_favorite_store_type_Bakery | Categorical (One-Hot) | 16 | User's favorite store type = Bakery |
| 34 | user_favorite_store_type_Coffee Shop | Categorical (One-Hot) | 16 | User's favorite store type = Coffee Shop |
| 36 | user_favorite_store_type_Restaurant | Categorical (One-Hot) | 15 | User's favorite store type = Restaurant |
| 46 | user_favorite_store_type_Supermarket | Categorical (One-Hot) | 2 | User's favorite store type = Supermarket |

## Item Features

**Count**: 8 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 3 | rescue_price | Numeric | 301 | Rescue/discounted price ($) |
| 9 | original_price | Numeric | 251 | Original price of the item ($) |
| 12 | discount_rate | Numeric | 221 | Discount percentage (0-1) |
| 13 | listing_ctr | Numeric | 214 | Click-through rate of this listing |
| 16 | listing_order_count | Numeric | 186 | Number of orders for this listing |
| 17 | listing_view_count | Numeric | 181 | Number of times this listing was viewed |
| 19 | listing_click_count | Numeric | 150 | Number of clicks on this listing |
| 20 | qty_available | Numeric | 150 | Quantity available for this listing |

## Search Features

**Count**: 3 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 5 | query_title_similarity | Numeric | 278 | Similarity between query and item title (0-1) |
| 40 | query_store_type_match | Numeric | 8 | Whether query matches store type (0/1) |
| 41 | query_dietary_match | Numeric | 7 | Whether query matches dietary tags (0/1) |

## Store Features

**Count**: 9 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 7 | store_avg_rating | Numeric | 258 | Average rating of the store (1-5) |
| 10 | store_total_orders | Numeric | 251 | Total orders completed by store |
| 24 | store_on_time_rate | Numeric | 107 | On-time delivery rate (0-1) |
| 25 | store_completion_rate | Numeric | 102 | Order completion rate (0-1) |
| 35 | store_type_Coffee Shop | Categorical (One-Hot) | 16 | Type of store (Bakery/Cafe/etc.) = Coffee Shop |
| 37 | store_type_Supermarket | Categorical (One-Hot) | 11 | Type of store (Bakery/Cafe/etc.) = Supermarket |
| 42 | store_type_Restaurant | Categorical (One-Hot) | 6 | Type of store (Bakery/Cafe/etc.) = Restaurant |
| 44 | store_type_Cafe | Categorical (One-Hot) | 5 | Type of store (Bakery/Cafe/etc.) = Cafe |
| 47 | store_type_Bakery | Categorical (One-Hot) | 2 | Type of store (Bakery/Cafe/etc.) = Bakery |

## Interaction Features

**Count**: 4 features

| Rank | Feature Name | Type | Importance | Description |
|------|--------------|------|------------|-------------|
| 14 | dietary_match_count | Numeric | 208 | Number of dietary preference matches |
| 26 | user_has_ordered_from_store | Numeric | 98 | Whether user ordered from this store (0/1) |
| 27 | user_store_order_count | Numeric | 77 | Number of orders from this specific store |
| 28 | user_store_type_order_count | Numeric | 68 | Orders from this type of store |

