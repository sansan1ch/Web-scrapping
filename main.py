import requests
from bs4 import BeautifulSoup

KEYWORDS = ['дизайн', 'фото', 'web', 'python']

def main():
    url = 'https://habr.com/ru/articles/'
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/91.0.4472.124 Safari/537.36'
        )
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')

    # Пробуем найти все блоки статей – обычно это <article> внутри списка
    # Иногда они могут быть с классом tm-articles-list__item
    article_cards = soup.find_all('article')
    # Если <article> не нашли, попробуем запасной селектор
    if not article_cards:
        article_cards = soup.find_all('div', class_='tm-articles-list__item')

    print(f'Найдено карточек статей на странице: {len(article_cards)}')

    results = []

    for idx, card in enumerate(article_cards, 1):
        # Заголовок и ссылка
        title_tag = card.find('a', class_='tm-title__link')
        if not title_tag:
            # Иногда заголовок бывает в h2 > a
            title_tag = card.find('h2').find('a') if card.find('h2') else None
            if not title_tag:
                continue
        title = title_tag.get_text(strip=True)
        link = 'https://habr.com' + title_tag['href']

        # Дата
        time_tag = card.find('time')
        date_str = time_tag['datetime'][:10] if (time_tag and time_tag.has_attr('datetime')) else 'дата неизвестна'

        # Собираем ВЕСЬ текст из превью для проверки ключевых слов
        # Включаем заголовок, аннотацию, хабы, теги и любой другой текст внутри карточки
        full_text = card.get_text(separator=' ', strip=True).lower()

        # Проверяем ключевые слова
        if any(keyword.lower() in full_text for keyword in KEYWORDS):
            results.append((date_str, title, link))

    print(f'Найдено статей по ключевым словам: {len(results)}')
    for date, title, link in results:
        print(f"{date} – {title} – {link}")

    if not results:
        print('Ни одна статья не содержит указанных ключевых слов.')

if __name__ == '__main__':
    main()