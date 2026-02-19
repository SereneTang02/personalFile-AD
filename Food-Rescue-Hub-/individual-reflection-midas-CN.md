# Individual Reflection — Midas（中文版）

**项目：** Food Rescue Hub
**姓名：** Midas
**日期：** 2026 年 2 月

---

## 1. 角色与职责（Roles and Responsibilities）

在 Food Rescue Hub 项目中，我主要承担以下两个核心职责：

### 1.1 后端功能开发（midas 分支）

我负责项目的多个核心后端功能模块，具体包括：

- **订单系统（Order CRUD）**：设计并实现了完整的订单创建、查询、更新和删除 API，包括对应的 Service 层、Repository 层，以及与前端的联调。
- **QR Code 功能**：实现了二维码生成与实时摄像头扫码解码功能，支持订单与 QR Code 的绑定，方便线下核销。
- **Analytics 与 Listing 修复**：修复了 analytics 与 listing 相关接口的数据错误，保证了数据展示的准确性。
- **数据库映射**：负责 SQL 实体映射与 JPA Entity 的对接配置。

### 1.2 云服务部署（AWS 全栈部署）

我全程负责项目的云端基础设施搭建与运维，使用 AWS 将整个系统部署至生产环境：

- **AWS EC2**：配置并管理生产服务器实例（IP: `13.228.183.177`），通过 SSH 密钥进行安全访问。
- **数据库部署**：在 EC2 上通过 Docker 运行 MySQL 8.0（端口映射 33306:3306），并通过 Docker Volume 持久化数据。
- **AI 大模型服务部署**：部署了基于 Python FastAPI + OpenAI + ChromaDB 的 AI 推荐服务（端口 8000），集成 Vector Database 实现语义化商品推荐。
- **Nginx 反向代理 + SSL**：配置 Nginx 1.27 作为反向代理，申请并配置 Let's Encrypt SSL 证书，实现 HTTP → HTTPS 自动跳转。
- **自定义域名**：完成域名 `midas.cyou` 的 DNS 解析配置，使系统可通过 `https://midas.cyou` 公开访问。
- **Docker Compose 编排**：编写生产环境 `docker-compose.yml`，统一编排 MySQL、Spring Boot Backend、React Frontend、AI Service、Nginx 五个服务，配置服务间依赖（`depends_on` + `healthcheck`）和共享网络（`app-network`）。
- **CI/CD 流水线集成**：在 GitHub Actions (`ci-cd.yml`) 中配置了 Stage 4 的 AWS EC2 自动部署步骤，通过 SSH 拉取最新代码并重启容器服务，实现代码推送后的自动部署。

---

## 2. 主要挑战与经验总结（Major Challenges & Lesson Learned）

### 2.1 技术层面（Technical Aspects）

#### Bug 1：端口配置不一致导致服务无法访问（可靠性问题）

**问题描述：**

在项目初期的 `Sprint2/midas` 分支开发阶段，后端 Spring Boot 应用启动正常，但前端与后端始终无法通信。经过排查，发现是 Spring Boot 应用配置的监听端口为 `8081`，而 `docker-compose.yml` 与前端 API 请求的基础 URL、Nginx 反向代理规则均指向端口 `8080`，导致请求全部失败。

**相关代码（问题版本）：**

```yaml
# docker-compose.yml（错误配置）
backend:
  ports:
    - "8080:8081"   # 容器内是 8081，但外部期望 8080
```

```properties
# application.properties（错误配置）
server.port=8081
```

此时 SecurityConfig.java 中的 CORS 配置也使用了硬编码的 IP + 错误端口：

```java
config.setAllowedOrigins(Arrays.asList(
    "http://13.228.183.177:8080",  // 外部认为是 8080
    ...
));
```

由于端口不一致，所有 API 请求均返回连接拒绝，CI/CD 的健康检查也持续失败。

**解决方案：**

统一将后端端口改为 `8080`，修改 `application.properties`、`docker-compose.yml` 以及 Nginx 上游配置，确保内外端口一致。对应 commit: `36f161c 8081-》8080`。

**经验总结：**

端口配置应在项目初始化阶段统一定义为环境变量（如 `SERVER_PORT=8080`），避免在多个文件中硬编码，减少不一致问题。这是一个典型的可靠性（Reliability）问题——单一配置值分散在多处，任何一处遗漏都会导致整体崩溃。

---

#### Bug 2：Spring Security 中 `anyRequest().permitAll()` 造成安全配置隐患（编码规范问题）

**问题描述：**

在 `SecurityConfig.java` 的授权配置中，为了快速联调各接口，我使用了 `.anyRequest().permitAll()` 将所有请求设置为无需认证即可访问：

```java
// SecurityConfig.java（问题代码）
.authorizeHttpRequests(auth ->
    auth.requestMatchers("/api/auth/**").permitAll()
        .requestMatchers("/error").permitAll()
        .anyRequest().permitAll()  // ← 问题：所有请求均放行
)
```

这意味着即使是需要登录保护的接口（如订单详情、用户信息、分析数据）也可以在未登录状态下被访问，与业务安全要求不符。虽然 CSRF 保护对 `/api/**` 路径豁免，但无认证拦截让整个应用暴露在未授权访问风险中，不符合良好的编码习惯（Good Coding Habits）。

**解决过程：**

起初是为了方便前后端联调，临时将权限全部放开。后来在代码评审和部署测试中发现该问题后，讨论了正确的权限设计方案：应当将需要保护的路由明确加上 `.authenticated()`，仅对公开路由使用 `permitAll()`。

```java
// 改进思路（应有的配置方向）
.authorizeHttpRequests(auth ->
    auth.requestMatchers("/api/auth/**").permitAll()
        .requestMatchers("/error").permitAll()
        .requestMatchers("/api/admin/**").hasRole("ADMIN")
        .anyRequest().authenticated()  // ← 其余接口需要登录
)
```

**经验总结：**

在开发阶段为了方便调试而"临时"放开权限是常见的做法，但必须在进入集成测试或生产部署前及时收紧。`anyRequest().permitAll()` 是一个典型的"技术债"——它在开发期降低了摩擦，但在生产环境中是严重的安全漏洞。应养成"最小权限原则"的编码习惯，从一开始就明确每个接口的访问控制要求。

---

### 2.2 非技术层面（Non-Technical Aspects）

#### 挑战：云部署与团队开发节奏不同步

**问题描述：**

在项目的 Sprint 2 阶段，我负责维护 AWS 云上的生产环境，同时团队其他成员持续在各自的 feature 分支上开发。由于缺乏明确的分支合并规范，时常出现以下情况：

1. **合并冲突频繁**：多人同时向 `main` 分支提交代码，导致 `docker-compose.yml`、`application.properties` 等配置文件反复产生合并冲突。
2. **部署与代码不同步**：某次团队成员直接推送了未经测试的代码到 `main`，导致 CI/CD 流水线触发的自动部署将有问题的代码推送到生产环境，造成 `midas.cyou` 短暂不可访问。对应修复 commit: `65cf9c3 fix login in midas.cyou`。
3. **环境变量缺失**：团队成员在本地开发时未在 `.env` 文件中添加新的环境变量，推送后 CI/CD 因缺少密钥失败，需要我手动在 GitHub Secrets 和 EC2 的 `.env` 中同步更新。

**解决方案：**

- 与团队商定了"保护 main 分支"策略：所有功能开发必须通过 PR 合并，`main` 分支不允许直接 push。
- 建立了部署检查清单（Deploy Checklist），要求所有影响部署的配置变更（端口、环境变量、服务新增）必须同步通知负责部署的人员。
- 在 CI/CD 流水线中增加了分支保护逻辑，仅当 push 到 `main` 且所有测试通过后才触发部署步骤（Stage 4），避免有问题的代码直接上线。

**经验总结：**

云部署不仅是技术工作，更是一项需要与团队紧密协作的协调工作。"我搭好了环境"并不代表"大家都能顺利使用这个环境"。建立清晰的分支策略、部署流程规范，以及及时的跨角色沟通，是保证生产环境稳定的关键。这次经历让我深刻体会到 DevOps 文化的核心：技术工具（CI/CD）只是手段，团队的流程共识才是根本。
