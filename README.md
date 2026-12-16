# Bobmoo_Server
서버입이다


## 로컬 실행

MySQL 8과 JDK 21이 필요합니다. 접속 정보는 환경변수로 넘깁니다(파일에 비밀번호를 커밋하지 않습니다).

```bash
export SPRING_DATASOURCE_URL='jdbc:mysql://127.0.0.1:3307/bobmoo?serverTimezone=Asia/Seoul&characterEncoding=utf8'
export SPRING_DATASOURCE_USERNAME=... SPRING_DATASOURCE_PASSWORD=...
export SPRING_JPA_HIBERNATE_DDL_AUTO=update   # 빈 DB에 테이블을 만들 때만
cd backend && ./gradlew bootRun
```

기존 DB에는 `backend/db/001_meal_unique.sql`을 한 번 적용합니다.
