# 📋 Project Version Inventory

## 🖥️ System Environment

| Tool | Version | Status |
|------|---------|--------|
| **Operating System** | Windows 11 | ✅ |
| **Java** | 21.0.8 LTS | ✅ Latest |
| **Node.js** | 22.20.0 | ✅ Latest |
| **npm** | 10.9.3 | ✅ Latest |
| **Maven** | 3.9.11 | ✅ Latest |
| **Gradle** | 8.13 | ✅ Latest |

---

## 🔧 Backend (Spring Boot)

| Component | Version | File Location | Notes |
|-----------|---------|---------------|-------|
| **Spring Boot** | 4.0.2 | pom.xml:8 | ⚠️ Very new version, may be unstable |
| **Java** | 17 | pom.xml:30 | ⚠️ Configured as 17, but system has 21 |
| **JUnit** | 5.10.0 | pom.xml:42 | ✅ |
| **Lombok** | 1.18.30 | pom.xml:77 | ✅ |
| **JaCoCo** | 0.8.13 | pom.xml:86 | ✅ Code coverage tool |
| **MySQL Connector** | (Managed by Spring Boot) | pom.xml:61 | ✅ |
| **H2 Database** | (Managed by Spring Boot) | pom.xml:47 | ✅ For testing |

### Spring Boot Dependencies
- `spring-boot-starter-actuator` - Monitoring and management
- `spring-boot-starter-data-jpa` - JPA data access
- `spring-boot-starter-webmvc` - Web MVC
- `spring-boot-starter-data-jpa-test` - JPA testing
- `spring-boot-starter-webmvc-test` - Web testing

---

## 🌐 Frontend (React + Vite)

| Component | Version | File Location | Notes |
|-----------|---------|---------------|-------|
| **React** | 18.2.0 | package.json:11 | ✅ Stable version |
| **React DOM** | 18.2.0 | package.json:12 | ✅ |
| **Vite** | 4.3.9 | package.json:15 | ⚠️ Can upgrade to 5.x |
| **@vitejs/plugin-react** | 3.1.0 | package.json:16 | ✅ |

---

## 📱 Android Application

| Component | Version | File Location | Notes |
|-----------|---------|---------------|-------|
| **Android Gradle Plugin (AGP)** | 8.13.1 | libs.versions.toml:2 | ✅ Latest |
| **Kotlin** | 1.9.20 | libs.versions.toml:3 | ⚠️ Can upgrade to 2.x |
| **Compile SDK** | 34 (Android 14) | build.gradle.kts:8 | ✅ |
| **Min SDK** | 26 (Android 8.0) | build.gradle.kts:12 | ✅ |
| **Target SDK** | 34 (Android 14) | build.gradle.kts:13 | ✅ |
| **Java Compatibility** | 11 | build.gradle.kts:30-31 | ✅ |
| **Kotlin JVM Target** | 11 | build.gradle.kts:34 | ✅ |

### Android Main Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| **AndroidX Core KTX** | 1.12.0 | Kotlin extensions |
| **AppCompat** | 1.6.1 | Backward compatibility |
| **Material** | 1.11.0 | Material Design components |
| **Activity KTX** | 1.8.2 | Activity extensions |
| **ConstraintLayout** | 2.1.4 | Layout system |
| **Lifecycle** | 2.7.0 | ViewModel/LiveData |
| **Retrofit** | 2.9.0 | HTTP client |
| **OkHttp** | 4.12.0 | HTTP engine |
| **Gson** | 2.10.1 | JSON parsing |
| **Glide** | 4.16.0 | Image loading |
| **Coroutines** | 1.7.3 | Coroutines support |
| **RecyclerView** | 1.3.2 | List component |
| **ViewPager2** | 1.0.0 | Page sliding |
| **CardView** | 1.0.0 | Card component |

### Android Testing Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| **JUnit** | 4.13.2 | Unit testing |
| **AndroidX JUnit** | 1.1.5 | Android testing |
| **Espresso** | 3.5.1 | UI testing |

---

## 🗄️ Database & Docker

| Component | Version | File Location | Notes |
|-----------|---------|---------------|-------|
| **MySQL** | 8.0 | docker-compose.yml:3 | ✅ |
| **Nginx** | 1.27-alpine | docker-compose.yml:43 | ✅ |
| **Running MySQL** | 8.0.45 | (From startup logs) | ✅ |

### Docker Configuration
- **MySQL Port**: 33306:3306
- **Nginx Port**: 8080:80
- **Timezone**: Asia/Singapore
- **Network**: frh-net

---

## ⚠️ Issues That Need Attention

### 1. **Spring Boot 4.0.2** - High Risk
- ❌ This version is very new, possibly a preview or RC version
- ❌ Not recommended for production environments
- ✅ **Recommended**: Downgrade to Spring Boot 3.2.x or 3.3.x

### 2. **Java Version Mismatch**
- ⚠️ System has **Java 21** installed
- ⚠️ But pom.xml is configured for **Java 17**
- ✅ **Recommendation**: Unify to Java 17 or upgrade pom.xml to Java 21

### 3. **Vite Version Outdated**
- ⚠️ Current version 4.3.9
- ✅ **Recommended**: Upgrade to Vite 5.x (better performance)

### 4. **Kotlin Version**
- ⚠️ Current version 1.9.20
- ✅ **Can upgrade to**: Kotlin 2.0.x (better performance and features)

---

## ✅ Good Configurations

1. **Node.js 22.20.0** - Latest LTS version
2. **Maven 3.9.11** - Latest stable version
3. **Gradle 8.13** - Latest version
4. **Android Dependencies** - Relatively new and stable versions
5. **MySQL 8.0** - Stable and widely used

---

## 📝 Recommended Upgrade Priority

### 🔴 High Priority (Critical)
1. **Downgrade Spring Boot** 4.0.2 → 3.2.x or 3.3.x
2. **Unify Java Version** - Update config to 21 or downgrade system to 17

### 🟡 Medium Priority (Recommended)
3. **Upgrade Vite** 4.3.9 → 5.x
4. **Upgrade Kotlin** 1.9.20 → 2.0.x

### 🟢 Low Priority (Optional)
5. Other dependencies can remain at current versions

---

## 🔍 Version Compatibility Matrix

| Component | Current | Recommended | Compatibility |
|-----------|---------|-------------|---------------|
| Spring Boot | 4.0.2 | 3.2.x / 3.3.x | ⚠️ May have compatibility issues |
| Java (System) | 21 | 17 or 21 | ⚠️ Mismatch with config |
| Java (Config) | 17 | 17 or 21 | ⚠️ Mismatch with system |
| React | 18.2.0 | 18.2.x | ✅ Good |
| Kotlin | 1.9.20 | 2.0.x | ✅ Good, upgradable |
| Android SDK | 34 | 34 | ✅ Good |

---

## 📚 Version References

### Spring Boot
- Official Docs: https://spring.io/projects/spring-boot
- Release Notes: https://github.com/spring-projects/spring-boot/releases
- Current Stable: 3.2.x / 3.3.x

### React
- Official Docs: https://react.dev/
- Release Notes: https://github.com/facebook/react/releases

### Android
- Developer Guide: https://developer.android.com/
- SDK Platform Notes: https://developer.android.com/studio/releases/platforms

### Kotlin
- Official Site: https://kotlinlang.org/
- Release Notes: https://github.com/JetBrains/kotlin/releases

---

## 🛠️ How to Check Versions

### Backend
```bash
# Check Java version
java -version

# Check Maven version
mvn --version

# Check Spring Boot version
cat backend/pom.xml | grep -A 2 "<parent>"
```

### Frontend
```bash
# Check Node.js version
node --version

# Check npm version
npm --version

# Check dependencies
cat frontend/package.json
```

### Android
```bash
# Check Gradle version
cd android && ./gradlew --version

# Check Android dependencies
cat android/gradle/libs.versions.toml
```

