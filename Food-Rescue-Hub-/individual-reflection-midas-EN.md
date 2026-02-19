# Individual Reflection

---

## 1. Roles and Responsibilities

In the Food Rescue Hub project, I took on two primary responsibilities throughout the development lifecycle.

### 1.1 Backend Feature Development (midas Branch)

I was responsible for developing several core backend modules, including:

- **Order Management System (Order CRUD):** Designed and implemented a complete REST API for order creation, retrieval, update, and deletion, including the Service layer, Repository layer, and frontend integration.
- **QR Code Feature:** Implemented QR code generation and real-time camera-based decoding, enabling orders to be linked with QR codes for in-person verification and pickup.
- **Analytics & Listing Bug Fixes:** Diagnosed and resolved data inconsistencies in analytics and listing-related API endpoints to ensure accurate data presentation.
- **Database Entity Mapping:** Configured SQL schema and JPA entity mappings to align the relational database structure with the application domain model.

### 1.2 Cloud Infrastructure & Deployment (Full AWS Stack)

I was solely responsible for architecting, deploying, and maintaining the project's cloud infrastructure on AWS, bringing the entire system into production:

- **AWS EC2 Instance:** Provisioned and managed the production server (IP: `13.228.183.177`), configured security groups, and established secure SSH access using key pairs.
- **Database Deployment:** Ran MySQL 8.0 in Docker on EC2 with port mapping (`33306:3306`) and persistent data volumes to ensure database durability across container restarts.
- **AI / LLM Service Deployment:** Deployed a Python FastAPI-based AI recommendation service (port `8000`) integrating OpenAI GPT and ChromaDB as a vector database, enabling semantic food listing recommendations.
- **Nginx Reverse Proxy + SSL/TLS:** Configured Nginx 1.27 as a reverse proxy for all services, obtained and configured Let's Encrypt SSL certificates, and set up automatic HTTP-to-HTTPS redirection.
- **Custom Domain Setup:** Configured DNS resolution for `midas.cyou`, making the full application publicly accessible at `https://midas.cyou`.
- **Docker Compose Orchestration:** Authored the production `docker-compose.yml` to orchestrate five services — MySQL, Spring Boot backend, React frontend, AI service, and Nginx — with proper `depends_on` conditions, health checks, and a shared `app-network`.
- **CI/CD Pipeline Integration:** Configured Stage 4 of the GitHub Actions pipeline (`ci-cd.yml`) for automated deployment to AWS EC2 via SSH, pulling the latest code from `main` and restarting Docker services upon successful build and test stages.

---

## 2. Major Challenges & Lessons Learned

### 2.1 Technical Aspects

#### Bug 1: Port Mismatch Causing Service Inaccessibility (Reliability Issue)

**Description of the Situation:**

During the early development of the `Sprint2/midas` branch, the Spring Boot backend started successfully, but the frontend was unable to communicate with it at all. After investigation, I discovered a port mismatch: the Spring Boot application was configured to listen on port `8081`, while the `docker-compose.yml`, frontend API base URL, and Nginx upstream rules all expected port `8080`. This caused every API request to fail with a connection refused error.

**The Problematic Code:**

```yaml
# docker-compose.yml (incorrect)
backend:
  ports:
    - "8080:8081"   # External 8080 mapped to internal 8081 — misleading
```

```properties
# application.properties (incorrect)
server.port=8081
```

The CORS configuration in `SecurityConfig.java` also referenced the hardcoded external IP with port `8080`, creating a further inconsistency:

```java
config.setAllowedOrigins(Arrays.asList(
    "http://13.228.183.177:8080",
    // ...
));
```

Because the actual service was on 8081 internally but the CORS policy listed 8080, browsers rejected the responses even when requests managed to reach the server. The CI/CD health check endpoint (`/api/hello`) also continuously failed, blocking the full pipeline.

**How I Resolved It:**

I standardised the port to `8080` across all configuration files — `application.properties`, `docker-compose.yml`, Nginx upstream blocks, and the frontend environment variables. This was captured in commit `36f161c: 8081->8080`.

**Lesson Learned:**

Port numbers and service addresses should be defined once as environment variables (e.g., `SERVER_PORT=8080`) and referenced consistently, rather than hardcoded in multiple files. This is a classic **reliability** anti-pattern: a single logical value scattered across multiple locations means any one mismatch can silently break the entire system. In a CI/CD context, such misconfigurations are particularly costly because they block the pipeline at the earliest stage.

---

#### Bug 2: `anyRequest().permitAll()` in Spring Security — A Security/Good Coding Habit Issue

**Description of the Situation:**

In `SecurityConfig.java`, to unblock rapid frontend-backend integration testing during development, I set all HTTP requests to be permitted without authentication:

```java
// SecurityConfig.java (problematic code)
.authorizeHttpRequests(auth ->
    auth.requestMatchers("/api/auth/**").permitAll()
        .requestMatchers("/error").permitAll()
        .anyRequest().permitAll()  // ← All endpoints are open — no authentication required
)
```

This meant that sensitive endpoints — including order details, user profile data, and analytics dashboards — were accessible to anyone without logging in. While CSRF protection was retained for non-API routes, the absence of authentication guards left the application exposed to unauthorised access, which is a violation of the **principle of least privilege** and poor production coding practice.

**How I Resolved / Tackled the Issue:**

The configuration was initially adopted as a temporary measure to remove friction during integration. During code review and deployment testing, the team identified this as a risk. We discussed the correct access control strategy: public endpoints like `/api/auth/**` should use `permitAll()`, while all other endpoints should require authentication:

```java
// Intended direction for improvement
.authorizeHttpRequests(auth ->
    auth.requestMatchers("/api/auth/**").permitAll()
        .requestMatchers("/error").permitAll()
        .requestMatchers("/api/admin/**").hasRole("ADMIN")
        .anyRequest().authenticated()  // ← Require login for all other routes
)
```

This reflects the proper design: explicitly declaring what is public, and protecting everything else by default.

**Lesson Learned:**

"Temporary" open configurations in development are a common source of technical debt. It is easy to add `.permitAll()` for convenience and forget to tighten it before production deployment. This taught me the importance of treating security configuration as a first-class concern — not something to be bolted on at the end of a sprint. A good CI/CD habit would be to include a security configuration review checklist as part of the PR merge requirements.

---

### 2.2 Non-Technical Aspects

#### Challenge: Misalignment Between Cloud Deployment Pace and Team Development Rhythm

**Description of the Problem:**

Throughout Sprint 2, I maintained the live production environment on AWS while the rest of the team developed features concurrently across their own branches. Without a clearly agreed branching and release strategy, several coordination problems emerged:

1. **Frequent Merge Conflicts:** Multiple team members pushed to `main` simultaneously, causing repeated conflicts in shared configuration files such as `docker-compose.yml` and `application.properties`.

2. **Untested Code Reaching Production:** On one occasion, a team member pushed code directly to `main` without going through the PR review process. The automated CI/CD pipeline triggered a deployment to the live EC2 instance, which caused `midas.cyou` to become temporarily inaccessible. This required an emergency fix (commit `65cf9c3: fix login in midas.cyou`).

3. **Missing Environment Variables:** Team members occasionally introduced new environment variables locally without updating the shared `.env.example` or notifying the team. This caused CI/CD pipeline failures due to missing secrets, requiring me to manually synchronise both GitHub Actions Secrets and the EC2 `.env` file.

**How I Resolved the Issues:**

- Proposed and gained team agreement on a **branch protection policy**: all changes to `main` must go through a pull request; direct pushes are disallowed.
- Introduced a **deployment checklist**: any change affecting deployment configuration (port changes, new services, new environment variables) must be communicated to the person responsible for infrastructure before merging.
- Refined the CI/CD pipeline so that the deployment stage (Stage 4) only triggers when changes are merged to `main` **and** all prior test and security scan stages have passed, ensuring broken builds cannot reach production.

**Lesson Learned:**

Managing a cloud deployment in a team project is as much a coordination challenge as it is a technical one. Having the infrastructure running is only half the job; the other half is ensuring the team understands and respects the processes that keep it stable. This experience reinforced the value of DevOps culture: CI/CD tooling provides the guardrails, but shared team conventions and communication are what make those guardrails effective. I learned to be more proactive in documenting deployment requirements and communicating infrastructure changes to the team early, rather than after problems arise.
