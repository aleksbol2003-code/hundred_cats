import os
from datetime import datetime
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).parent
URL = 'https://api.thecatapi.com/v1/images/search'
CATS_DIR = CATS_DIR = BASE_DIR / 'cats'

session = requests.Session()
retry = Retry(total=5, backoff_factor=1,
              status_forcelist=[500, 502, 503, 504])
session.mount('https://', HTTPAdapter(max_retries=retry))


def get_new_image_url():
    print('Get')
    response = session.get(URL, timeout=(5, 30))
    response.raise_for_status()
    random_cat = response.json()[0].get('url')
    return random_cat


def download_file(url):
    print('Down')
    filename = url.split('/')[-1]
    print('Down1')
    response = session.get(url, timeout=(5, 30), stream=True)
    print('Down2')
    response.raise_for_status()  # Проверка, что запрос выполнен успешно
    print('Down3')
    content = b''.join(response.iter_content(chunk_size=16384))
    if not content:  # защита от пустого ответа
        raise requests.RequestException('Пустой ответ сервера')
    with open(CATS_DIR / filename, 'wb') as file:
        file.write(content)


def download_new_cat_image(attempt):
    try:
        url = get_new_image_url()
        download_file(url)
        return True
    except requests.RequestException as error:
        print(f'[{attempt}/100] Не удалось скачать: {error}')
        return False


def create_dir(dir_name):
    print('Dir')
    os.makedirs(dir_name, exist_ok=True)


def list_dir(dir_name):
    print(
        *os.listdir(dir_name),
        sep='\n'
    )


def main():
    create_dir(CATS_DIR)
    ok = 0
    for attempt in range(1, 101):
        if download_new_cat_image(attempt):
            ok += 1
    print(f'Успешно скачано: {ok} из 100')


if __name__ == '__main__':
    start_time = datetime.now()
    main()
    end_time = datetime.now()
    print(f'Время выполнения программы: {end_time - start_time}.')
    list_dir(CATS_DIR)
