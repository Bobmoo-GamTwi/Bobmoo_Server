-- 기존 meal 테이블에 중복 방지 키를 추가한다. 빈 DB에서 ddl-auto=update로 만들면 필요 없다.
-- 먼저 아래 두 조회가 0건인지 확인한다. 0건이 아니면 ALTER가 실패하므로 행을 정리한 뒤 실행한다.
SELECT date, school, cafeteria_name, meal_time, course, COUNT(*) AS cnt
FROM meal GROUP BY date, school, cafeteria_name, meal_time, course HAVING cnt > 1;
SELECT * FROM meal WHERE meal_time IS NULL OR course IS NULL;

ALTER TABLE meal
    MODIFY meal_time ENUM('BREAKFAST','DINNER','LUNCH') NOT NULL,
    MODIFY course VARCHAR(255) NOT NULL,
    ADD CONSTRAINT uk_meal_slot UNIQUE (date, school, cafeteria_name, meal_time, course);
