import logging
import re
from collections import Counter
from urllib.parse import urljoin

import requests_cache
from requests import RequestException
from tqdm import tqdm

from configs import configure_argument_parser, configure_logging
from constants import BASE_DIR, EXPECTED_STATUS, MAIN_DOC_URL, PEP_URL
from exceptions import ParserFindTagException
from outputs import control_output
from utils import find_tag, get_soup


def whats_new(session):
    """Собирает информацию об изменениях в версиях Python."""
    whats_new_url = urljoin(MAIN_DOC_URL, 'whatsnew/')
    soup = get_soup(session, whats_new_url)
    main_div = find_tag(
        soup, 'section', attrs={'id': 'what-s-new-in-python'}
    )
    div_with_ul = find_tag(
        main_div, 'div', attrs={'class': 'toctree-wrapper'}
    )
    sections_by_python = div_with_ul.find_all(
        'li', attrs={'class': 'toctree-l1'}
    )
    results = [('Ссылка на статью', 'Заголовок', 'Редактор, автор')]
    errors = []

    for section in tqdm(sections_by_python):
        version_link = whats_new_url

        try:
            version_a_tag = find_tag(section, 'a')
            version_link = urljoin(whats_new_url, version_a_tag['href'])
            soup = get_soup(session, version_link)
            h1 = find_tag(soup, 'h1')
            dl = find_tag(soup, 'dl')
        except (RequestException, ParserFindTagException) as error:
            errors.append(f'{version_link}: {error}')
            continue

        dl_text = dl.text.replace('\n', ' ')
        results.append((version_link, h1.text, dl_text))

    for error_message in errors:
        logging.error(error_message)

    return results


def latest_versions(session):
    """Собирает информацию о версиях Python и их статусах."""
    soup = get_soup(session, MAIN_DOC_URL)
    sidebar = find_tag(
        soup, 'div', {'class': 'sphinxsidebarwrapper'}
    )
    ul_tags = sidebar.find_all('ul')

    for ul in ul_tags:
        if 'All versions' in ul.text:
            a_tags = ul.find_all('a')
            break
    else:
        raise ParserFindTagException('Не найден раздел All versions')

    results = [('Ссылка на документацию', 'Версия', 'Статус')]
    pattern = r'Python (?P<version>\d\.\d+) \((?P<status>.*)\)'

    for a_tag in a_tags:
        link = a_tag['href']
        text_match = re.search(pattern, a_tag.text)
        if text_match is not None:
            version, status = text_match.groups()
        else:
            version, status = a_tag.text, ''

        results.append((link, version, status))

    return results


def download(session):
    """Скачивает архив с документацией Python."""
    downloads_url = urljoin(MAIN_DOC_URL, 'download.html')
    soup = get_soup(session, downloads_url)
    table_tag = find_tag(soup, 'table', {'class': 'docutils'})
    pdf_a4_tag = find_tag(
        table_tag, 'a', {'href': re.compile(r'\.zip$')}
    )
    pdf_a4_link = pdf_a4_tag['href']
    archive_url = urljoin(downloads_url, pdf_a4_link)
    filename = archive_url.split('/')[-1]
    downloads_dir = BASE_DIR / 'downloads'
    downloads_dir.mkdir(exist_ok=True)
    archive_path = downloads_dir / filename
    response = session.get(archive_url)

    with open(archive_path, 'wb') as file:
        file.write(response.content)

    logging.info(f'Архив был загружен и сохранён: {archive_path}')


def get_pep_status(session, pep_url):
    """Получает фактический статус документа PEP."""
    pep_soup = get_soup(session, pep_url)

    for dt_tag in pep_soup.find_all('dt'):
        if dt_tag.get_text(strip=True).rstrip(':') == 'Status':
            dd_tag = dt_tag.find_next_sibling('dd')

            if dd_tag is not None:
                return dd_tag.get_text(strip=True)

    raise ParserFindTagException(
        f'Не найден статус PEP: {pep_url}'
    )


def pep(session):
    """Собирает статистику по статусам документов PEP."""
    soup = get_soup(session, PEP_URL)
    index_section = find_tag(
        soup, 'section', attrs={'id': 'index-by-category'}
    )
    tables = index_section.find_all('table')
    status_counts = Counter()
    mismatches = []
    errors = []

    for table in tqdm(tables):
        rows = table.find_all('tr')

        for row in rows:
            columns = row.find_all('td')

            if not columns:
                continue

            pep_number = columns[1].get_text(strip=True)

            if pep_number == '0':
                continue

            try:
                pep_link = find_tag(columns[1], 'a')
                pep_url = urljoin(PEP_URL, pep_link['href'])
                preview_status = columns[0].get_text(strip=True)[1:]
                expected_status = EXPECTED_STATUS[preview_status]
                status = get_pep_status(session, pep_url)
            except (RequestException, ParserFindTagException) as error:
                errors.append(f'PEP {pep_number}: {error}')
                continue

            if status not in expected_status:
                mismatches.append(
                    'Несовпадающие статусы:\n'
                    f'{pep_url}\n'
                    f'Статус в карточке: {status}\n'
                    f'Ожидаемые статусы: {list(expected_status)}'
                )

            status_counts[status] += 1

    for error_message in errors:
        logging.error(error_message)

    for mismatch in mismatches:
        logging.warning(mismatch)

    return [
        ('Статус', 'Количество'),
        *status_counts.items(),
        ('Total', sum(status_counts.values())),
    ]


MODE_TO_FUNCTION = {
    'whats-new': whats_new,
    'latest-versions': latest_versions,
    'download': download,
    'pep': pep,
}


def main():
    """Запускает парсер в выбранном режиме и выводит результаты."""
    try:
        configure_logging()
        logging.info('Парсер запущен!')
        arg_parser = configure_argument_parser(MODE_TO_FUNCTION.keys())
        args = arg_parser.parse_args()
        logging.info(f'Аргументы командной строки: {args}')
        session = requests_cache.CachedSession()

        if args.clear_cache:
            session.cache.clear()

        parser_mode = args.mode
        results = MODE_TO_FUNCTION[parser_mode](session)

        if results is not None:
            control_output(results, args)

    except Exception:
        logging.exception('Ошибка при работе парсера.')

    logging.info('Парсер завершил работу.')


if __name__ == '__main__':
    main()
