# Debug Report - Food Rescue Hub

## Issues Encountered & Solutions

### 1. Android Build Failed - Duplicate Activity Declarations

**Problem**: Manifest merger failed with multiple errors
```
Error: Element activity#HomeActivity duplicated
```

**Solution**: Removed duplicate activity declarations in `AndroidManifest.xml` (lines 54-84)
- Kept only the first declaration of each activity
- Removed duplicate entries for: HomeActivity, ProductDetailActivity, CartActivity, LoginActivity, ProfileActivity, MainActivity

**File**: `android/app/src/main/AndroidManifest.xml`

---

### 2. Android Build Failed - File Lock Issue

**Problem**: `IOException: Couldn't delete build files`

**Solution**:
```bash
./gradlew --stop  # Stop all Gradle daemons
./gradlew clean   # Clean build directory
./gradlew app:assembleDevDebug  # Rebuild
```

---

### 3. Login Failed - Empty Database

**Problem**: Login returned `401 Unauthorized: Invalid email or password`
- Docker MySQL container was empty (0 records)
- IDE connected to remote database (13.228.183.177:33306) with data
- Backend connected to wrong database

**Solution**: Modified `docker-compose.yml` to connect backend to remote database

**Changed in `.env`**:
```bash
# Before
SPRING_DATASOURCE_URL="jdbc:mysql://47.129.223.141:33306/..."

# After
SPRING_DATASOURCE_URL="jdbc:mysql://13.228.183.177:33306/..."
```

**Changed in `docker-compose.yml`**:
```yaml
# Before
SPRING_DATASOURCE_URL: jdbc:mysql://mysql:3306/${MYSQL_DATABASE}...

# After
SPRING_DATASOURCE_URL: ${SPRING_DATASOURCE_URL}  # Use remote DB from .env
```

---

### 4. Docker Network Issue - Container Communication Failed

**Problem**:
- Nginx error: `host not found in upstream "frontend"`
- Changed to `bridge` network mode, but containers couldn't communicate by service name

**Solution**: Created custom Docker network

**Changed in `docker-compose.yml`**:
```yaml
# Before
network_mode: bridge

# After
networks:
  - app-network

# Added at bottom
networks:
  app-network:
    driver: bridge
```

Also commented out local MySQL service (no longer needed):
```yaml
# mysql:
#   image: mysql:8.0
#   ...
```

---

### 5. Frontend Login - Network Error

**Problem**: Frontend couldn't connect to backend API

**Solution**: Fixed by creating custom network (see issue #4)
- Backend and frontend can now communicate through nginx proxy
- Test: `curl http://localhost/api/auth/login` - works ✅

---

### 6. Android App Login - Invalid Email Error

**Problem**: App showed "Please enter a valid email" even with valid email

**Root Cause**: Wrong API endpoint configuration
- Dev build pointed to `http://10.0.2.2:8081/` (wrong port)
- Prod build pointed to old server `http://47.129.223.141:8080/`

**Solution**: Fixed `build.gradle.kts` API endpoints

**Changed in `android/app/build.gradle.kts`**:
```kotlin
// Before
create("dev") {
    buildConfigField("String", "BASE_URL", "\"http://10.0.2.2:8081/\"")
}
create("prod") {
    buildConfigField("String", "BASE_URL", "\"http://47.129.223.141:8080/\"")
}

// After
create("dev") {
    buildConfigField("String", "BASE_URL", "\"http://10.0.2.2:8080/\"")  // Fixed port
}
create("prod") {
    buildConfigField("String", "BASE_URL", "\"http://13.228.183.177:8080/\"")  // New server
}
```

Then rebuilt app:
```bash
./gradlew clean assembleDevDebug
```

---

## Test Credentials

Database contains these consumer accounts:
- Email: `alice.tan@email.com` | Password: `password123`
- Email: `bob.lim@email.com` | Password: `password123`
- Email: `charlie.wong@email.com` | Password: `password123`

---

## Final Status

✅ Backend: Connected to remote database (13.228.183.177:33306)
✅ Frontend: Accessible at http://localhost
✅ Android App: Dev build connects to localhost:8080
✅ Login: Working on both frontend and mobile app

## Services Running

```bash
docker-compose ps
# backend - 13.228.183.177:33306 -> localhost:8080
# frontend - localhost:80
# nginx - localhost:80 (proxy)
```
