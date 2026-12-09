# Парсер документации Python

Парсер предназначен для сбора и обработки информации
с официальных сайтов документации Python и PEP.

## Возможности проекта

Парсер поддерживает четыре режима работы:

- `whats-new` — сбор информации об изменениях в версиях Python.
- `latest-versions` — сбор информации о версиях Python
  и их статусах.
- `download` — скачивание архива с документацией Python.
- `pep` — сбор статистики по статусам документов PEP,
  сравнение статусов в общем списке и на отдельных страницах.

В режиме `pep` парсер подсчитывает количество документов
в каждом статусе и общее количество PEP.
Документ PEP 0 не учитывается.
Информация о несовпадающих статусах записывается в лог.

## Используемые технологии

- Python
- BeautifulSoup4
- Requests
- Requests-cache
- lxml
- tqdm
- PrettyTable
- argparse
- logging
- pytest

## Установка и запуск проекта

Клонировать репозиторий:

```bash
git clone https://github.com/Katrin7828/bs4_parser_pep.git
```

Перейти в директорию проекта:

```bash
cd bs4_parser_pep
```

Создать виртуальное окружение:

```bash
python -m venv venv
```

Активировать виртуальное окружение (Windows, Git Bash):

```bash
source venv/Scripts/activate
```

Обновить менеджер пакетов pip:

```bash
python -m pip install --upgrade pip
```

Установить зависимости:

```bash
pip install -r requirements.txt
```

## Режимы работы

Все команды выполняются из корневой директории проекта.

Сбор информации об изменениях в версиях Python:

```bash
python src/main.py whats-new
```

Сбор информации о версиях Python:

```bash
python src/main.py latest-versions
```

Скачивание архива с документацией Python:

```bash
python src/main.py download
```

Сбор статистики по документам PEP:

```bash
python src/main.py pep
```

## Дополнительные аргументы

| Аргумент | Описание |
|---|---|
| `-h`, `--help` | Вывод справочной информации |
| `-c`, `--clear-cache` | Очистка кеша |
| `-o pretty`, `--output pretty` | Вывод результатов в виде таблицы |
| `-o file`, `--output file` | Сохранение результатов в CSV-файл |

### Примеры использования

Вывод статистики PEP в виде таблицы:

```bash
python src/main.py pep -o pretty
```

Сохранение статистики PEP в CSV-файл:

```bash
python src/main.py pep -o file
```

Запуск парсера с очисткой кеша:

```bash
python src/main.py pep -c
```

Получение справочной информации:

```bash
python src/main.py -h
```

## Сохранение результатов

CSV-файлы сохраняются в директории `src/results/`.

Загруженные архивы с документацией сохраняются
в директории `src/downloads/`.

Логи работы программы записываются
в файл `src/logs/parser.log`.

## Источники данных

- Документация Python: https://docs.python.org/3/
- Документы PEP: https://peps.python.org/
