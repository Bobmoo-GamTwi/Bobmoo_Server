import pymysql
import os
from dotenv import load_dotenv

class MealDatabaseManager:
    def __init__(self):
        load_dotenv()
        self.conn = pymysql.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            db=os.getenv('DB_NAME'),
            charset='utf8mb4'
        )

    def upsert_meal(self, date, school, cafeteria_name, meal_time, course, main_menu, price):
        """(date, school, cafeteria_name, meal_time, course)가 같은 행이 있으면 갱신, 없으면 삽입.
        shortcut: meal 테이블에 UNIQUE 키가 없어 SELECT 후 분기한다. 동시 실행엔 약함, 키를 추가하면 ON DUPLICATE KEY UPDATE로 교체."""
        key = (date, school, cafeteria_name, meal_time, course)
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM meal WHERE date=%s AND school=%s AND cafeteria_name=%s AND meal_time=%s AND course=%s",
                    key)
                rows = cursor.fetchall()
                if rows:
                    cursor.execute("UPDATE meal SET main_menu=%s, price=%s WHERE id=%s",
                                   (main_menu, price, rows[0][0]))
                else:
                    cursor.execute(
                        "INSERT INTO meal (date, school, cafeteria_name, meal_time, course, main_menu, price) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (*key, main_menu, price))
            self.conn.commit()
            print(f"✅ DB {'갱신' if rows else '삽입'}: {date} [{meal_time}] {course}코스")
        except Exception as e:
            print(f"❌ DB upsert 실패: {e}")
            self.conn.rollback()
            raise

    def close(self):
        self.conn.close()
