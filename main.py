import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

KEYWORDS = ['дизайн', 'фото', 'web', 'python']
BASE_URL = 'https://habr.com/ru/articles/'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def fetch_and_parse():
    """Загружает страницу, парсит статьи и возвращает строки для вывода."""
    try:
        response = requests.get(BASE_URL, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        return []

    soup = BeautifulSoup(response.text, 'html.parser')

    # Ищем карточки статей: сначала <article>, потом запасные селекторы
    cards = soup.select('article.tm-articles-list__item, div.tm-articles-list__item')
    results = []

    for card in cards:
        # Заголовок и ссылка
        title_tag = card.select_one('a.tm-title__link') or card.select_one('h2 a')
        if not title_tag:
            continue
        title = title_tag.get_text(strip=True)
        raw_href = title_tag.get('href')
        if not raw_href:
            continue
        # Абсолютная ссылка
        link = urljoin(BASE_URL, raw_href)

        # Дата
        time_tag = card.find('time')
        if time_tag and time_tag.has_attr('datetime'):
            date = time_tag['datetime'][:10]  # YYYY-MM-DD
        else:
            date = 'дата неизвестна'

        # Текст превью: ищем блок с классом, содержащим "article-formatted-body"
        preview_block = card.select_one('[class*="article-formatted-body"]')
        if preview_block:
            preview_text = preview_block.get_text(separator=' ', strip=True).lower()
        else:
            preview_text = ''

        # Ключевые слова ищем в заголовке и превью (без учёта регистра)
        search_text = f"{title.lower()} {preview_text}"
        if any(kw.lower() in search_text for kw in KEYWORDS):
            results.append(f"{date} – {title} – {link}")



    return results

if __name__ == '__main__':
    matched = fetch_and_parse()
    if matched:
        for line in matched:
            print(line)