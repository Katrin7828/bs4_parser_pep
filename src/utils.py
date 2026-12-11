from bs4 import BeautifulSoup
from requests import RequestException

from exceptions import ParserFindTagException


def get_response(session, url):
    """Загружает страницу по URL."""
    try:
        response = session.get(url)
        response.encoding = 'utf-8'
        return response
    except RequestException as error:
        raise RequestException(
            f'Возникла ошибка при загрузке страницы {url}'
        ) from error


def get_soup(session, url):
    """Загружает страницу и создаёт объект BeautifulSoup."""
    response = get_response(session, url)
    return BeautifulSoup(response.text, features='lxml')


def find_tag(soup, tag, attrs=None):
    """Находит HTML-тег или вызывает исключение при его отсутствии."""
    searched_tag = soup.find(tag, attrs=(attrs or {}))

    if searched_tag is None:
        raise ParserFindTagException(f'Не найден тег {tag} {attrs}')

    return searched_tag
