import argparse
import json
from datetime import date, timedelta

from crawler import DormCrawler
from image_splitter import ImageSplitter, PNG_MARGINS
from ai_parser import AiParser

SCHOOL = "인하대학교"
CAFETERIA = "생활관식당"
PRICE = 5800
DAY_NAMES = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
IMAGE_DIR = './gishiks/images'


def main(dry_run: bool):
    print("🚀 기숙사 식단 크롤러 시작" + (" (dry-run: DB 저장 안 함)" if dry_run else ""))

    found = DormCrawler().download_latest_menu()
    if not found:
        raise SystemExit(1)
    week_start, path, kind = found

    splitter = ImageSplitter()
    if kind == 'png':
        day_images = splitter.crop_and_compose(path, IMAGE_DIR, **PNG_MARGINS)
    else:  # PNG가 없을 때만 PDF 경로
        day_images = splitter.crop_and_compose(splitter.convert_pdf_to_image(path, IMAGE_DIR), IMAGE_DIR)

    parser = AiParser()
    monday = date.fromisoformat(week_start)
    meals = []
    for i, (img, day) in enumerate(zip(day_images, DAY_NAMES)):
        day_date = (monday + timedelta(days=i)).isoformat()  # 날짜는 게시글 제목 기준
        items = parser.parse_image_to_meals(img, day)
        print(f"{'✅' if items else '❌'} {day} {day_date}: {len(items)}건")
        meals += [{"date": day_date, "school": SCHOOL, "cafeteria_name": CAFETERIA,
                   "price": PRICE, **m} for m in items]

    if dry_run:
        print(json.dumps(meals, indent=2, ensure_ascii=False))
        return
    if not meals:
        raise SystemExit("⚠️ 저장할 데이터가 없어 DB 작업을 건너뜁니다.")

    from db_manager import MealDatabaseManager  # dry-run에서는 DB 드라이버가 필요 없도록 지연 임포트
    db = MealDatabaseManager()
    try:
        for m in meals:
            db.upsert_meal(**m)
    finally:
        db.close()
    print(f"🎉 {len(meals)}건 저장 완료")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="DB에 쓰지 않고 JSON만 출력")
    main(ap.parse_args().dry_run)
