# danarieel.github.io

A bilingual personal portfolio and CV website built with semantic HTML, CSS, and vanilla JavaScript. English and Russian PDF resumes are generated from the same HTML source.

## Stack

- HTML5, CSS3, vanilla JavaScript
- Python 3.12
- Beautiful Soup, ReportLab, pypdf
- GitHub Pages and GitHub Actions

## Features

- Responsive RU/EN portfolio with persistent language preference
- Accessible project accordion with keyboard-operable controls
- Experience, skills, education, and course sections
- Single-page English and Russian PDF resume generation
- Repository and Git-history checks for common secrets and sensitive artifacts
- Automated Python, browser end-to-end, security, and PDF build validation

## Quick Start

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Install development checks when contributing:

```bash
python -m pip install -r requirements-dev.txt
```

Generate both PDF resumes:

```bash
python scripts/make_pdf.py
```

Run tests, browser checks, and repository security checks:

```bash
python -m pycodestyle --max-line-length=88 scripts tests
pip-audit
python -m unittest discover --start-directory tests --verbose
python scripts/security_audit.py
python scripts/security_audit.py --history
```

Run browser end-to-end tests (requires Node.js 24 and Chromium, Firefox, and WebKit):

```bash
npm install --global @playwright/test@1.65.2 @axe-core/playwright@4.14.1
playwright install chromium firefox webkit
NODE_PATH="$(npm root --global)" playwright test
```

Open `index.html` in a browser to view the website.

## Environment

No environment variables are required. The PDF generator requires a system font with Cyrillic support. It checks common DejaVu Sans, Liberation Sans, and Windows Arial locations.

## Security

Do not commit real exports, logs, database dumps, private keys, credentials, or local environment files. The security scanner reports file paths and rule names only; it never prints matched secret values.

The scanner uses heuristic patterns for common GitHub, GitLab, AWS, Slack, Telegram, npm, Stripe, Google, and database credentials, as well as private-key markers. It also flags local credential stores such as `.ssh/`, `.aws/`, `.kube/`, and `.docker/config.json`. These checks reduce risk but do not guarantee detection of every secret format or replace a dedicated secrets-management or DLP system.

The public contact details in the CV are intentional portfolio content. This repository does not implement a general-purpose PII masking library.

The Git-history scan requires a complete local clone. It checks added text lines in reachable commits; historical binary PDF blobs are excluded. Current PDFs are scanned after text extraction. GitHub Actions checks the complete reachable history.

## Deployment

The repository is published with GitHub Pages:

https://danarieel.github.io/
