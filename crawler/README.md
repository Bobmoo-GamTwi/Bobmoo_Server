# 기숙사 식단 크롤러

```
pip install -r requirements.txt
python main.py --dry-run   # DB에 쓰지 않고 JSON만 출력
python main.py             # DB에 upsert
```

## 환경변수 (.env)
`.env.example`을 `.env`로 복사해 값을 채운다.
| 키 | 용도 |
|---|---|
| `UPSTAGE_API_KEY` | Upstage API 키, Information Extract 호출용 (필수) |
| `DB_HOST` `DB_USER` `DB_PASSWORD` `DB_NAME` | MySQL 접속 (dry-run에서는 불필요) |
| `POPPLER_PATH` | (선택) 윈도우에서 PDF 경로를 쓸 때 poppler `bin` 폴더 |

## 시스템 의존성
- PNG 경로(기본): 없음
- PDF 경로(본문에 PNG가 없을 때만): `poppler-utils` (`apt install poppler-utils`)
- Python 3.10+ (`list[dict]` 등 타입 힌트 사용)
