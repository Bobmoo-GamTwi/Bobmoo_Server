import base64
import io
import os
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image
from pydantic import BaseModel


class MealItem(BaseModel):
    meal_time: Literal["BREAKFAST", "LUNCH", "DINNER"]
    course: str
    main_menu: str


class ParsedMeal(BaseModel):
    meal_time: Literal["BREAKFAST", "LUNCH", "DINNER"]
    course: str
    menu_lines: list[str]


class DayMenu(BaseModel):
    meals: list[ParsedMeal]


# Information Extract에는 프롬프트 자리가 없어 추출 규칙을 스키마 description에 넣는다.
# $ref 지원이 문서에 없어 DayMenu.model_json_schema() 대신 펼쳐서 쓴다.
SCHEMA = {
    "type": "object",
    "properties": {
        "meals": {
            "type": "array",
            "description": (
                "대학교 기숙사 식단표에서 특정 요일만 자른 이미지입니다. 왼쪽 열은 식사 구분(아침/점심/저녁), "
                "오른쪽 열이 해당 요일 메뉴입니다. 식사 시간대의 코스마다 항목 하나를 만드세요. "
                "'미운영'이거나 메뉴가 비어 있는 시간대는 넣지 마세요. "
                "간편식, 비빔코너, 식간 라면은 항목으로 만들지 마세요."
            ),
            "items": {
                "type": "object",
                "properties": {
                    "meal_time": {
                        "type": "string",
                        "description": "아침=BREAKFAST, 점심=LUNCH, 저녁=DINNER. 이 세 값 중 하나만 쓰세요.",
                    },
                    "course": {
                        "type": "string",
                        "description": (
                            "같은 식사 시간에 메뉴가 2개 이상 나뉘어 있으면 위에서부터 A, B, C. 하나뿐이면 A."
                        ),
                    },
                    "menu_lines": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "표의 한 줄이 배열 항목 하나입니다. 위에서부터 한 줄도 빠뜨리거나 순서를 바꾸거나 합치지 마세요. "
                            "각 줄은 '*', '&', 'S', 'D' 같은 기호와 뒷부분까지 적힌 그대로 쓰세요. "
                            "메뉴 옆 아이콘 배지의 글자(덮밥, 누들, 직화, 양식, 일품 Day)와 "
                            "'American style' 머리표는 메뉴가 아니므로 제외. "
                            "'쌀밥', '잡곡밥', '추가밥', '배추김치', '백김치', '깍두기', '단무지' 같은 기본 밥과 김치류는 제외. "
                            "단, '볶음밥', '덮밥', '비빔밥', '콩나물밥'처럼 밥 자체가 메인 요리면 반드시 포함. "
                            "간편식, 비빔코너, 식간 라면, 후식(음료·차·요구르트 등), 칼로리(kcal) 표기는 제외."
                        ),
                    },
                },
            },
        }
    },
}


class AiParser:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv('UPSTAGE_API_KEY')
        if not api_key:
            raise ValueError("🚨 UPSTAGE_API_KEY가 .env 파일에 없습니다!")
        # 429·5xx 재시도(backoff)는 SDK가 처리한다
        self.client = OpenAI(api_key=api_key, base_url="https://api.upstage.ai/v1/information-extraction",
                             max_retries=3, timeout=120)

    def parse_image_to_meals(self, image_path: str, day_name: str) -> list[dict]:
        """요일 이미지 한 장 → [{meal_time, course, main_menu}]. 실패하면 빈 리스트."""
        print(f"🤖 Upstage 파싱 요청 중... ({day_name})")
        # 원본 크롭(약 290x640)은 작아서 줄이 뭉쳐 읽힌다. 3배 확대하면 줄 단위로 읽는다.
        buf = io.BytesIO()
        with Image.open(image_path) as im:
            im.resize((im.width * 3, im.height * 3), Image.LANCZOS).save(buf, 'PNG')
        data = base64.b64encode(buf.getvalue()).decode()

        try:
            response = self.client.chat.completions.create(
                model='information-extract',
                messages=[{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": f"data:application/octet-stream;base64,{data}"}},
                ]}],
                response_format={"type": "json_schema", "json_schema": {"name": "day_menu", "schema": SCHEMA}},
                extra_body={"mode": "enhanced"},  # 베타, 추가 과금. standard는 줄바꿈을 자주 놓쳤다
            )
            menu = DayMenu.model_validate_json(response.choices[0].message.content)
            return [MealItem(meal_time=m.meal_time, course=m.course, main_menu=", ".join(m.menu_lines).replace(", &", " &")).model_dump()
                    for m in menu.meals if m.menu_lines]
        except Exception as e:
            print(f"❌ Upstage 파싱 에러 ({day_name}): {e}")
            return []
