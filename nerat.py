import json
import urllib.request
import feedparser  # потребуется установить
from datetime import datetime
import re
import os

# ========== НАСТРОЙКИ (ЗАПОЛНИ СВОИМИ ДАННЫМИ) ==========
SITE_TITLE = "Daily AI Pulse"  # Название сайта
SITE_URL = "https://твой-сайт.netlify.app"  # Адрес твоего будущего сайта
AFFILIATE_TAG = "?ref=partner"  # Параметр для партнерских ссылок (если нужен)
AFFILIATE_LINKS = {
    # Ключевые слова -> партнерская ссылка
    "writing": "https://jasper.ai/partner" + AFFILIATE_TAG,
    "copy": "https://copy.ai/partner" + AFFILIATE_TAG,
    "video": "https://pictory.ai/partner" + AFFILIATE_TAG,
    "audio": "https://murf.ai/partner" + AFFILIATE_TAG,
    "code": "https://github.com/partner" + AFFILIATE_TAG,
    "design": "https://canva.com/partner" + AFFILIATE_TAG,
    "default": "https://твоя-основная-партнерка.com" + AFFILIATE_TAG
}
# Email-форма (вставь код формы от своего email-сервиса)
EMAIL_FORM_HTML = """
<!-- Пример формы от MailerLite (замени на свой код) -->
<div class="email-form">
  <h3>🚀 Получай дайджест на почту</h3>
  <form action="https://api.mailerlite.com/forms/123456789" method="post">
    <input type="email" name="email" placeholder="Твой email" required>
    <button type="submit">Подписаться</button>
  </form>
</div>
"""
# ========================================================

def fetch_hacker_news():
    print("Скачиваю Hacker News...")
    url = "https://hacker-news.firebaseio.com/v0/topstories.json"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            story_ids = json.loads(response.read().decode())[:20]  # берем топ 20
        stories = []
        for sid in story_ids:
            item_url = f"https://hacker-news.firebaseio.com/v0/item/{sid}.json"
            try:
                with urllib.request.urlopen(item_url, timeout=5) as item_resp:
                    story = json.loads(item_resp.read().decode())
                    if 'title' in story and 'url' in story and 'score' in story:
                        stories.append({
                            'title': story['title'],
                            'url': story['url'],
                            'score': story.get('score', 0),
                            'source': 'Hacker News'
                        })
            except:
                continue
        return stories
    except Exception as e:
        print(f"Ошибка Hacker News: {e}")
        return []

def fetch_reddit(subreddit='artificial', limit=10):
    print(f"Скачиваю Reddit r/{subreddit}...")
    # Используем RSS (не требует API-ключа)
    rss_url = f"https://www.reddit.com/r/{subreddit}/.rss?t=day&limit={limit}"
    try:
        feed = feedparser.parse(rss_url)
        stories = []
        for entry in feed.entries[:limit]:
            # Извлекаем заголовок и ссылку
            title = entry.title
            # У Reddit в RSS ссылка может быть на комментарии, но нам нужна оригинальная статья
            # Парсим из summary (обычно есть ссылка)
            content = entry.summary
            url_match = re.search(r'href="([^"]+)"', content)
            url = url_match.group(1) if url_match else entry.link
            stories.append({
                'title': title,
                'url': url,
                'score': 0,  # у RSS нет рейтинга
                'source': f'r/{subreddit}'
            })
        return stories
    except Exception as e:
        print(f"Ошибка Reddit: {e}")
        return []

def get_affiliate_link(title):
    """Выбирает партнерскую ссылку по ключевым словам в заголовке"""
    title_lower = title.lower()
    for keyword, link in AFFILIATE_LINKS.items():
        if keyword in title_lower and keyword != 'default':
            return link
    return AFFILIATE_LINKS['default']

def generate_html(stories):
    print("Генерирую HTML...")
    today = datetime.now().strftime("%Y-%m-%d")
    cards = ""
    for story in stories:
        aff_link = get_affiliate_link(story['title'])
        cards += f"""
        <div class="card">
            <h3><a href="{story['url']}" target="_blank">{story['title']}</a></h3>
            <div class="meta">Источник: {story['source']} | Рейтинг: {story['score']}</div>
            <div class="affiliate-note">
                🔍 Рекомендуем инструмент для этой задачи: <a href="{aff_link}" target="_blank">Попробовать</a>
            </div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{SITE_TITLE} | {today}</title>
    <style>
        body {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; background: #f5f7fa; margin: 0; padding: 20px; line-height: 1.6; }}
        .container {{ max-width: 900px; margin: 0 auto; background: white; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); padding: 30px; }}
        h1 {{ font-size: 2.2em; color: #0b1b32; margin-bottom: 5px; }}
        .date {{ color: #64748b; font-size: 1.1em; margin-bottom: 30px; border-bottom: 1px solid #e2e8f0; padding-bottom: 15px; }}
        .card {{ background: #ffffff; border: 1px solid #e9eef2; border-radius: 12px; padding: 20px; margin-bottom: 20px; transition: all 0.2s; }}
        .card:hover {{ box-shadow: 0 5px 15px rgba(0,0,0,0.05); }}
        .card h3 {{ margin: 0 0 8px; font-size: 1.3em; }}
        .card h3 a {{ color: #0b1b32; text-decoration: none; }}
        .card h3 a:hover {{ color: #2563eb; }}
        .meta {{ color: #64748b; font-size: 0.9em; margin-bottom: 12px; }}
        .affiliate-note {{ background: #f0f9ff; border-left: 4px solid #2563eb; padding: 10px 15px; border-radius: 8px; font-size: 0.95em; }}
        .affiliate-note a {{ color: #2563eb; text-decoration: none; font-weight: 500; }}
        .affiliate-note a:hover {{ text-decoration: underline; }}
        .email-section {{ background: #e6f7f0; border-radius: 12px; padding: 25px; margin-top: 30px; text-align: center; }}
        .email-form input, .email-form button {{ padding: 12px 15px; border-radius: 30px; border: 1px solid #cbd5e1; font-size: 1em; }}
        .email-form input {{ width: 60%; max-width: 300px; }}
        .email-form button {{ background: #0b1b32; color: white; border: none; cursor: pointer; margin-left: 10px; }}
        .email-form button:hover {{ background: #1e3a8a; }}
        .footer {{ text-align: center; margin-top: 30px; color: #94a3b8; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 {SITE_TITLE}</h1>
        <div class="date">Дайджест за {today}</div>

        {cards}

        <div class="email-section">
            {EMAIL_FORM_HTML}
        </div>

        <div class="footer">
            Ежедневная подборка новостей искусственного интеллекта.<br>
            <a href="{SITE_URL}">{SITE_URL}</a>
        </div>
    </div>
</body>
</html>"""

    with open("indexz.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ indexz
          .html успешно создан!")

if __name__ == "__main__":
    # Собираем новости из нескольких источников
    all_stories = []
    all_stories.extend(fetch_hacker_news())
    all_stories.extend(fetch_reddit('artificial', 5))
    all_stories.extend(fetch_reddit('singularity', 5))
    
    # Сортируем по рейтингу (у Reddit рейтинг 0, они будут внизу)
    all_stories.sort(key=lambda x: x['score'], reverse=True)
    
    if all_stories:
        generate_html(all_stories)
    else:
        print("❌ Не удалось получить новости. Проверь интернет.")
        # Создадим заглушку, чтобы сайт не сломался
        with open("index.html", "w", encoding="utf-8") as f:
            f.write("<h1>Временные трудности. Зайдите позже.</h1>")
    input("Нажми Enter для выхода...")