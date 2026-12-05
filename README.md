# danarieel.github.io

[EN](#english) | [RU](#russian)

<a id="english"></a>

A bilingual personal portfolio and CV built with HTML, CSS, vanilla JavaScript, and Python-generated PDF resumes.

## Features

- Responsive portfolio with RU/EN language switching and saved preference.
- Experience, skills, education, courses, and expandable project details.
- English and Russian one-page PDF resumes generated from the same HTML source.
- Focused Python and Chromium browser tests.

## Stack

HTML5 · CSS3 · JavaScript · Python 3.12 · Beautiful Soup · ReportLab · pypdf · pytest · Playwright · GitHub Actions · GitHub Pages

## Quick start

Requirements: Python 3.12 and system fonts with Cyrillic support.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python scripts/make_pdf.py
```

Open `index.html` in a browser. PDF generation is supported on Linux and Windows.

## Checks

```bash
python -m pytest -q
python -m pycodestyle --max-line-length=88 scripts tests
```

Browser tests additionally require Node.js 24 and Chromium:

```bash
npm install --global @playwright/test@1.65.2
playwright install chromium
NODE_PATH="$(npm root --global)" playwright test
```

GitHub Actions runs Python tests, style checks, verifies generated PDFs against the committed resumes, and runs the Chromium end-to-end suite.

## Project structure

```text
index.html
scripts/make_pdf.py
tests/
tests/e2e/
playwright.config.cjs
requirements.txt
requirements-dev.txt
.github/workflows/ci.yml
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
- Целевые Python-тесты и браузерные проверки в Chromium.

## Стек

HTML5 · CSS3 · JavaScript · Python 3.12 · Beautiful Soup · ReportLab · pypdf · pytest · Playwright · GitHub Actions · GitHub Pages

## Быстрый старт

Требования: Python 3.12 и системный шрифт с поддержкой кириллицы.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python scripts/make_pdf.py
```

Откройте `index.html` в браузере. Генерация PDF поддерживается на Linux и Windows.

## Проверки

```bash
python -m pytest -q
python -m pycodestyle --max-line-length=88 scripts tests
```

Для браузерных тестов дополнительно нужны Node.js 24 и Chromium:

```bash
npm install --global @playwright/test@1.65.2
playwright install chromium
NODE_PATH="$(npm root --global)" playwright test
```

GitHub Actions запускает Python-тесты и проверку стиля, сверяет сгенерированные PDF с версиями в репозитории и выполняет браузерные тесты в Chromium.

## Структура проекта

```text
index.html
scripts/make_pdf.py
tests/
tests/e2e/
playwright.config.cjs
requirements.txt
requirements-dev.txt
.github/workflows/ci.yml
```

## Публикация

Сайт опубликован через GitHub Pages: https://danarieel.github.io/
