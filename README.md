# danarieel.github.io

Static bilingual portfolio and CV website built with HTML, CSS, and vanilla JavaScript. English and Russian CV PDFs are generated from the site content with Python.

## Stack

- HTML5, CSS3, vanilla JavaScript
- Python 3
- Beautiful Soup, ReportLab, pypdf

## Features

- Responsive portfolio with EN/RU language switching
- Expandable project cards
- Experience, skills, education, and course sections
- Dark-themed, single-page PDF CV generation in English and Russian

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

Install dependencies and generate both CV PDFs:

```bash
python -m pip install -r requirements.txt
python make_pdf.py
```

Open `index.html` in a browser to view the site.

## Environment

No environment variables are required. The PDF generator needs a system font with Cyrillic support. It checks common DejaVu Sans, Liberation Sans, and Windows Arial locations.

## Deployment

The repository is published through GitHub Pages:

https://danarieel.github.io/
