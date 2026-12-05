# danarieel.github.io

A bilingual personal portfolio and CV website built with semantic HTML, CSS, and vanilla JavaScript. English and Russian PDF resumes are generated from the same HTML source.

## Stack

- HTML5, CSS3, vanilla JavaScript
- Python 3.12
- Beautiful Soup, ReportLab, pypdf
- Playwright and axe-core for browser and accessibility tests
- GitHub Pages and GitHub Actions

## Features

- Responsive RU/EN portfolio with persistent language preference
- Accessible project accordion with keyboard-operable controls
- Experience, skills, education, and course sections
- Single-page English and Russian PDF resume generation
- Repository and Git-history checks for common secrets and sensitive artifacts
- Automated Python, browser end-to-end, accessibility, security, and PDF build validation

## Repository Layout

- `index.html` - portfolio content, styles, and client-side behavior
- `scripts/make_pdf.py` - generates both PDF resumes from `index.html`
- `scripts/security_audit.py` - scans repository files and Git history
- `tests/` - Python unit and regression tests
- `tests/e2e/` - Playwright browser and accessibility tests
- `.github/workflows/validate.yml` - CI validation and PDF build workflow

## Quick Start

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install runtime and development dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Generate both PDF resumes:

```bash
python scripts/make_pdf.py
```

Run Python tests and repository security checks:

```bash
python -m pycodestyle --max-line-length=88 scripts tests
pip-audit
python -m unittest discover --start-directory tests --verbose
python scripts/security_audit.py
python scripts/security_audit.py --history
```

The Git-history scan requires a complete local clone. Use `git fetch --unshallow` if the repository was cloned with limited history.

## Browser Tests

Browser tests require Node.js 24 and the Chromium, Firefox, and WebKit browsers. Install the pinned test dependencies globally:

```bash
npm install --global --no-audit --no-fund @playwright/test@1.65.2 @axe-core/playwright@4.14.1
playwright install chromium firefox webkit
```

On Linux or macOS, set `NODE_PATH` and run the suite:

```bash
export NODE_PATH="$(npm root --global)"
playwright test
```

On Windows PowerShell:

```powershell
$env:NODE_PATH = (npm root --global)
playwright test
```

The Playwright configuration starts a local HTTP server automatically. The suite covers Chromium, Firefox, and WebKit, RU/EN switching, language persistence, project accordion behavior, keyboard navigation, responsive widths from 320px to 1440px, and axe-core accessibility checks in both languages.

Open `index.html` directly in a browser to view the website without running the test server.

## Environment

No environment variables are required by the website or PDF generator. The PDF generator requires a system font with Cyrillic support. It checks common DejaVu Sans, Liberation Sans, and Windows Arial locations.

## Security

Do not commit real exports, logs, database dumps, private keys, credentials, or local environment files. The security scanner reports file paths and rule names only; it never prints matched secret values.

The scanner uses heuristic patterns for common GitHub, GitLab, AWS, Slack, Telegram, npm, Stripe, Google, and database credentials, as well as private-key markers. It also flags local credential stores such as `.ssh/`, `.aws/`, `.kube/`, and `.docker/config.json`. These checks reduce risk but do not guarantee detection of every secret format or replace a dedicated secrets-management or DLP system.

The public contact details in the CV are intentional portfolio content. This repository does not implement a general-purpose PII masking library.

The Git-history scan checks added text lines in reachable commits; historical binary PDF blobs are excluded. Current PDFs are scanned after text extraction. GitHub Actions checks the complete reachable history.

## Deployment

The repository is published with GitHub Pages:

https://danarieel.github.io/
