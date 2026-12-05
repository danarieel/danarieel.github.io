# danarieel.github.io

[EN](#english) | [RU](#russian)

<a id="english"></a>

A bilingual personal portfolio and CV built with HTML, CSS, vanilla JavaScript, and Python-generated PDF resumes.

## Features

- Responsive portfolio with RU/EN language switching and saved preference.
- Experience, skills, education, courses, and expandable project details.
- English and Russian one-page PDF resumes generated from the same HTML source.

## Stack

HTML5 · CSS3 · JavaScript · Python 3.12 · Beautiful Soup · ReportLab · pypdf · GitHub Pages

## Quick start

Requirements: Python 3.12 and system fonts with Cyrillic support.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/make_pdf.py
```

Open `index.html` in a browser. PDF generation is supported on Linux and Windows.

## Project structure

```text
index.html
scripts/make_pdf.py
requirements.txt
```

## Deployment

Published with GitHub Pages: https://danarieel.github.io/

---

<a id="russian"></a>

## Описание

Персональное портфолио и резюме на HTML, CSS и vanilla JavaScript. Русская и английская версии PDF генерируются на Python из того же HTML-источника.

## Возможности

- Адаптивное портфолио с переключением RU/EN и сохранением выбранного языка.
- Опыт, навыки, образование, курсы и раскрывающиеся карточки проектов.
- Одностраничные PDF-резюме на русском и английском.

## Стек

HTML5 · CSS3 · JavaScript · Python 3.12 · Beautiful Soup · ReportLab · pypdf · GitHub Pages

## Быстрый старт

Требования: Python 3.12 и системный шрифт с поддержкой кириллицы.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/make_pdf.py
```

Откройте `index.html` в браузере. Генерация PDF поддерживается на Linux и Windows.

## Структура проекта

```text
index.html
scripts/make_pdf.py
requirements.txt
```

## Публикация

Сайт опубликован через GitHub Pages: https://danarieel.github.io/
