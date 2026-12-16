import os
import re
import requests
from bs4 import BeautifulSoup

SAVE_DIR = './gishiks'
# 영문판 첨부는 파일명이 "1221 영어.pdf", "0309(영문).pdf" 등으로 제각각이다
ENGLISH_NAME = re.compile(r'영문|영어|eng', re.I)


class DormCrawler:
    def __init__(self):
        self.base_url = 'https://dorm.inha.ac.kr'
        self.board_url = f'{self.base_url}/bbs/dorm/2533/artclList.do'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'
        }

    def _get(self, url: str) -> requests.Response:
        res = requests.get(url, headers=self.headers, timeout=30)
        res.raise_for_status()
        return res

    def download_latest_menu(self):
        """최신 주간 식단을 받아 (주 시작일 'YYYY-MM-DD', 파일 경로, 'png'|'pdf')를 반환한다.
        본문 PNG가 있으면 PNG, 없을 때만 한글 PDF 첨부를 쓴다. 실패하면 None."""
        os.makedirs(SAVE_DIR, exist_ok=True)
        try:
            soup = BeautifulSoup(self._get(self.board_url).content, 'html.parser')
            link = soup.find('a', class_='artclLinkView')
            if not link:
                print("🚨 최신 식단글을 찾을 수 없습니다.")
                return None

            # 제목 "2026.12.21 ~ 2026.12.27" 의 앞 날짜가 주 시작일 (Gemini에게 날짜를 맡기지 않는다)
            m = re.search(r'(\d{4})\.(\d{2})\.(\d{2})\s*~', link.get_text())
            if not m:
                print(f"🚨 제목에서 주간 날짜를 읽지 못했습니다: {link.get_text(strip=True)}")
                return None
            week_start = '-'.join(m.groups())

            detail = BeautifulSoup(self._get(f"{self.base_url}{link['href']}").content, 'html.parser')

            # shortcut: 본문 PNG 중 첫 번째를 한글판으로 간주(현재 게시글은 한글→영문 순), 순서가 바뀌면 영문판을 받게 됨
            imgs = [i['src'] for i in detail.find_all('img') if '/CrossEditor/binary/images/' in i.get('src', '')]
            if imgs:
                url = imgs[0] if imgs[0].startswith('http') else f"{self.base_url}{imgs[0]}"
                ext, kind = 'png', 'png'
            else:
                tags = [t for t in detail.select('a[href*="download.do"]')
                        if not ENGLISH_NAME.search(t.get_text())]
                if not tags:
                    print("🚨 본문 PNG도, 한글 식단표 PDF도 찾을 수 없습니다.")
                    return None
                url = f"{self.base_url}{tags[0]['href']}"
                ext, kind = 'pdf', 'pdf'

            path = os.path.join(SAVE_DIR, f'gishik_{week_start}.{ext}')
            with open(path, 'wb') as f:
                f.write(self._get(url).content)
            print(f"✅ {kind.upper()} 다운로드 완료: {path}")
            return week_start, path, kind

        except Exception as e:
            print(f"❌ 다운로드 에러: {e}")
            return None
