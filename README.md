# danarieel.github.io

[Русский](#русский) | [English](#english)

Персональное портфолио и CV на двух языках: адаптивный сайт на HTML, CSS и vanilla JavaScript с генерацией PDF-резюме на русском и английском.

---

## Русский

### Описание

`danarieel.github.io` — персональный сайт-портфолио и резюме. Контент доступен на русском и английском языках, выбор языка сохраняется между посещениями. PDF-версии резюме генерируются из того же HTML-источника, поэтому содержание сайта и документов не приходится поддерживать отдельно.

### Возможности

- Адаптивное портфолио RU/EN с сохранением выбранного языка.
- Разделы опыта, навыков, образования и курсов.
- Доступный аккордеон проектов с управлением клавиатурой и видимыми деталями без JavaScript.
- Генерация одностраничных PDF-резюме на русском и английском.
- Проверки Python-кода, браузерные E2E-тесты и аудит доступности.
- Проверка репозитория и Git-истории на распространённые секреты и чувствительные артефакты.

### Стек

| Компонент | Технологии |
|---|---|
| Frontend | HTML5, CSS3, vanilla JavaScript |
| PDF | Python 3.12, Beautiful Soup, ReportLab, pypdf |
| Тестирование | unittest, Playwright 1.65.2, axe-core 4.14.1 |
| CI/CD | GitHub Actions |
| Деплой | GitHub Pages |

### Структура проекта

```text
danarieel.github.io/
├── index.html                 # Контент портфолио, стили и клиентская логика
├── scripts/
│   ├── make_pdf.py            # Генерация двух PDF-резюме из index.html
│   └── security_audit.py      # Проверка файлов репозитория и Git-истории
├── tests/                     # Python unit- и regression-тесты
│   └── e2e/                   # Playwright и accessibility-тесты
├── .github/workflows/
│   └── ci.yml                 # CI: pytest, аудит, HTML validation и PDF artifact
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Быстрый старт

Требования: Python 3.12, pip и системные шрифты для PDF. Для браузерных тестов дополнительно нужны Node.js 24 и браузеры Playwright.

Создать виртуальное окружение и установить зависимости:

**Linux / macOS**
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Сгенерировать оба PDF-резюме:

```bash
python scripts/make_pdf.py
```

Открыть `index.html` напрямую в браузере можно без локального сервера.

### Проверки

Python-тесты, стиль и аудит:

```bash
python -m pycodestyle --max-line-length=88 scripts tests
python -m pytest -q
python scripts/security_audit.py
python scripts/security_audit.py --history
pip-audit
```

Git-history scan требует полного локального клона. Для shallow clone сначала выполнить `git fetch --unshallow`.

Браузерные тесты:

```bash
npm install --global --no-audit --no-fund @playwright/test@1.65.2 @axe-core/playwright@4.14.1
playwright install chromium firefox webkit
```

**Linux / macOS**
```bash
export NODE_PATH="$(npm root --global)"
playwright test
```

**Windows PowerShell**
```powershell
$env:NODE_PATH = (npm root --global)
playwright test
```

Playwright автоматически запускает локальный HTTP-сервер. Набор проверяет Chromium, Firefox и WebKit, переключение RU/EN и сохранение языка, аккордеон проектов, клавиатурную навигацию, ширины экранов от 320 до 1440 px и доступность через axe-core на обоих языках.

### Конфигурация и окружение

Переменные окружения сайту и генератору PDF не требуются. Для генерации PDF поддерживаются системные шрифты с кириллицей: DejaVu Sans или Liberation Sans на Linux, Arial на Windows. Генерация PDF на macOS не поддерживается.

### Безопасность

- Не коммитить реальные экспорты, логи, дампы, приватные ключи, учётные данные и локальные файлы окружения.
- Сканер использует эвристические шаблоны для распространённых токенов и ключей, а также проверяет локальные хранилища учётных данных. Он снижает риск, но не гарантирует обнаружение всех секретов.
- Сканер выводит пути и названия правил, но не найденные значения.
- Проверка Git-истории анализирует добавленные текстовые строки в достижимых коммитах; исторические бинарные PDF исключены. Текущие PDF проверяются после извлечения текста.
- Контактные данные в CV являются намеренным публичным содержимым. Репозиторий не реализует универсальную систему маскирования персональных данных.

Перед публикацией всё равно проверяйте изменения и историю вручную: автоматический сканер не обладает телепатией и не заменяет ревью.

### Структура контента

`index.html` — единый источник контента сайта и PDF-резюме. Основные секции: профиль, проекты, коммерческий опыт, навыки, образование и курсы. Самостоятельная практика Linux и инфраструктуры указана отдельно от трудового опыта.

Подробности проектов раскрываются на месте: задача, назначение, архитектура или процесс, реализация, инженерные решения и ограничения. Приоритетный порядок: `infra-lab`, `orkestra`, `chat2ctx`, `job-hunter`, `lorequest`, `hh-rtf2pdf` и само портфолио. `job-hunter` описан только на публичном уровне, без приватной конфигурации и внутренних данных.

### Обновление проектов

1. Проверь публичную документацию и код проекта; не добавляй неподтверждённые результаты, production-метрики или скриншоты.
2. Обнови краткое описание и раскрываемые детали карточки в `index.html`.
3. Для каждого видимого текста сохрани английский текст и соответствующий атрибут `data-ru`.
4. Сохрани нативную кнопку, `aria-expanded`, `aria-controls`, `aria-hidden` и `inert` для закрытой панели.
5. Если добавляется скриншот, используй только реальный публичный артефакт без секретов, персональных данных и приватного содержимого.
6. Проверь обе языковые версии, PDF, клавиатурное управление и адаптивные ширины.

### CI

GitHub Actions запускает `python -m pytest -q`, сборку обоих PDF во временный каталог, проверку HTML и сканирование репозитория на push в `main` и для каждого pull request. PDF публикуются как workflow artifact и не коммитятся из CI.

### Деплой

Сайт публикуется через GitHub Pages: https://danarieel.github.io/

---

## English

### Description

`danarieel.github.io` is a personal portfolio and CV website. Content is available in Russian and English, and the selected language persists between visits. Both PDF resumes are generated from the same HTML source, avoiding separate copies of the CV content.

### Features

- Responsive RU/EN portfolio with persistent language preference.
- Experience, skills, education, and courses sections.
- Accessible project accordion with keyboard-operable controls and visible details without JavaScript.
- Single-page English and Russian PDF resume generation.
- Python, browser end-to-end, and accessibility testing.
- Repository and Git-history checks for common secrets and sensitive artifacts.

### Stack

| Component | Technologies |
|---|---|
| Frontend | HTML5, CSS3, vanilla JavaScript |
| PDF | Python 3.12, Beautiful Soup, ReportLab, pypdf |
| Testing | unittest, Playwright 1.65.2, axe-core 4.14.1 |
| CI/CD | GitHub Actions |
| Deployment | GitHub Pages |

### Project structure

```text
danarieel.github.io/
├── index.html                 # Portfolio content, styles, and client-side behavior
├── scripts/
│   ├── make_pdf.py            # Generates both PDF resumes from index.html
│   └── security_audit.py      # Scans repository files and Git history
├── tests/                     # Python unit and regression tests
│   └── e2e/                   # Playwright and accessibility tests
├── .github/workflows/
│   └── ci.yml                 # CI: pytest, security scan, HTML validation, and PDF artifact
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Quick start

Requirements: Python 3.12, pip, and system fonts for PDF generation. Browser tests additionally require Node.js 24 and the Playwright browsers.

Create a virtual environment and install dependencies:

**Linux / macOS**
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Generate both PDF resumes:

```bash
python scripts/make_pdf.py
```

Open `index.html` directly in a browser to view the website without a local server.

### Validation

Run Python tests, style checks, and the security audit:

```bash
python -m pycodestyle --max-line-length=88 scripts tests
python -m unittest discover --start-directory tests --verbose
python scripts/security_audit.py
python scripts/security_audit.py --history
pip-audit
```

The Git-history scan requires a complete local clone. Run `git fetch --unshallow` first if the clone is shallow.

Browser tests:

```bash
npm install --global --no-audit --no-fund @playwright/test@1.65.2 @axe-core/playwright@4.14.1
playwright install chromium firefox webkit
```

**Linux / macOS**
```bash
export NODE_PATH="$(npm root --global)"
playwright test
```

**Windows PowerShell**
```powershell
$env:NODE_PATH = (npm root --global)
playwright test
```

The Playwright configuration starts a local HTTP server automatically. The suite covers Chromium, Firefox, and WebKit, RU/EN switching and language persistence, project accordion behavior, keyboard navigation, viewport widths from 320 to 1440 px, and axe-core accessibility checks in both languages.

### Configuration and environment

No environment variables are required by the website or PDF generator. PDF generation supports system fonts with Cyrillic glyphs: DejaVu Sans or Liberation Sans on Linux, and Arial on Windows. PDF generation is not supported on macOS.

### Security

- Do not commit real exports, logs, database dumps, private keys, credentials, or local environment files.
- The scanner uses heuristic patterns for common tokens and keys and checks local credential stores. It reduces risk but cannot guarantee detection of every secret.
- The scanner reports file paths and rule names only; matched values are never printed.
- The Git-history scan checks added text lines in reachable commits; historical binary PDF blobs are excluded. Current PDFs are scanned after text extraction.
- Public contact details in the CV are intentional portfolio content. This repository does not implement a general-purpose PII masking library.

Review changes and Git history before publishing. Automated scanning is not a substitute for manual review.

### Content structure

`index.html` is the single source of truth for website content and PDF resumes. Main sections cover profile, projects, professional experience, skills, education and courses. Linux and infrastructure self-study is listed separately from employment history.

Project details expand in place and explain the problem, purpose, architecture or workflow, implementation, engineering decisions and limitations. Priority order: `infra-lab`, `orkestra`, `chat2ctx`, `job-hunter`, `lorequest`, `hh-rtf2pdf`, followed by the portfolio itself. `job-hunter` is described only at a sanitized public level, without private configuration or internal data.

### Project updates

1. Review public project documentation and code; do not invent outcomes, production metrics or screenshots.
2. Update the short summary and expandable project details in `index.html`.
3. Keep English text and the matching `data-ru` translation for every visible localized string.
4. Preserve native buttons, `aria-expanded`, `aria-controls`, `aria-hidden` and `inert` on collapsed panels.
5. Add screenshots only when they are real public artifacts with no secrets, personal data or private content.
6. Validate both languages, PDF generation, keyboard interaction and responsive viewport widths.

### CI

GitHub Actions runs `python -m pytest -q`, builds both PDFs in a temporary directory, validates HTML, and scans the repository on pushes to `main` and pull requests. PDFs are uploaded as workflow artifacts and are not committed by CI.

### Deployment

The website is published with GitHub Pages: https://danarieel.github.io/
