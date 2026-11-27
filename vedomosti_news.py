import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import escape

RSS_URL = "https://www.vedomosti.ru/rss/articles.xml"
OUTPUT_FILE = "news.html"
NEWS_COUNT = 5


def download_rss(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; RSS-reader/1.0)"},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read()


def parse_rss(data: bytes, limit: int) -> list[dict]:
    root = ET.fromstring(data)
    news = []
    for item in root.iter("item"):
        pub_date = (item.findtext("pubDate") or "").strip()
        try:
            pub_date = parsedate_to_datetime(pub_date).strftime("%d.%m.%Y %H:%M")
        except (TypeError, ValueError):
            pass 

        news.append({
            "title": (item.findtext("title") or "").strip(),
            "link": (item.findtext("link") or "").strip(),
            "date": pub_date,
            "description": (item.findtext("description") or "").strip(),
        })
        if len(news) == limit:
            break
    return news


def build_html(news: list[dict]) -> str:
    parts = ["<h1>Последние новости</h1>", "<dl>"]
    for n in news:
        parts.append(
            "    <dt>\n"
            f"      <a href='{escape(n['link'], quote=True)}'>{escape(n['title'])}</a>\n"
            f"      ({escape(n['date'])})\n"
            "    </dt>\n"
            f"        <dd>{escape(n['description'])}</dd>"
        )
    parts.append("</dl>")
    return "\n".join(parts) + "\n"


def main() -> None:
    data = download_rss(RSS_URL)
    news = parse_rss(data, NEWS_COUNT)
    html = build_html(news)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Сохранено новостей: {len(news)} → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
