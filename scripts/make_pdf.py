"""Build the English and Russian CV PDFs from the portfolio HTML."""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Final
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

from bs4 import BeautifulSoup, Tag
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus.doctemplate import BaseDocTemplate, LayoutError
from reportlab.platypus.flowables import Flowable

ROOT: Final[Path] = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE: Final[Path] = ROOT / "index.html"
DEFAULT_OUTPUT_DIR: Final[Path] = ROOT
FONT_SETS: Final[tuple[tuple[Path, Path], ...]] = (
    (
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ),
    (
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ),
    (
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
    ),
)

WHITE = HexColor("#E8E6E1")
DIM = HexColor("#9AA0A6")
ACCENT = HexColor("#E0A030")
BACKGROUND = HexColor("#0D0F12")
LINE = HexColor("#2A2E35")
FONT_REGULAR = "CVRegular"
FONT_BOLD = "CVBold"
LANGUAGES: Final[tuple[str, ...]] = ("en", "ru")
ALLOWED_LINK_SCHEMES: Final[frozenset[str]] = frozenset(
    {"http", "https", "mailto", "tel"}
)


class PortfolioStructureError(ValueError):
    """Raised when the source HTML does not contain required CV elements."""


class FontNotFoundError(RuntimeError):
    """Raised when no supported font with Cyrillic glyphs is available."""


def register_fonts() -> None:
    """Register the first available regular and bold font pair."""
    if FONT_REGULAR in pdfmetrics.getRegisteredFontNames():
        return

    for regular_path, bold_path in FONT_SETS:
        if regular_path.is_file() and bold_path.is_file():
            pdfmetrics.registerFont(TTFont(FONT_REGULAR, str(regular_path)))
            pdfmetrics.registerFont(TTFont(FONT_BOLD, str(bold_path)))
            return

    checked_paths = "\n".join(
        f"- {regular} / {bold}" for regular, bold in FONT_SETS
    )
    raise FontNotFoundError(
        "No supported font with Cyrillic glyphs was found. Checked:\n"
        f"{checked_paths}"
    )


def load_document(source_path: Path) -> BeautifulSoup:
    """Load the portfolio HTML using strict UTF-8 decoding."""
    try:
        source = source_path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise FileNotFoundError(f"HTML source file not found: {source_path}") from error
    except UnicodeDecodeError as error:
        raise ValueError(f"HTML source is not valid UTF-8: {source_path}") from error

    return BeautifulSoup(source, "html.parser")


def plain_text(
    element: Tag | None,
    language: str,
    separator: str = " ",
) -> str:
    """Return translated text without HTML markup."""
    if element is None:
        raise PortfolioStructureError("A required HTML element is missing.")
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    if language == "ru" and element.has_attr("data-ru"):
        value = str(element.get("data-ru", ""))
    else:
        value = element.get_text(separator, strip=True)

    return value.strip()


def paragraph_text(element: Tag | None, language: str) -> str:
    """Return escaped translated text suitable for ReportLab Paragraph markup."""
    return escape(plain_text(element, language))


def find_section(soup: BeautifulSoup, *headings: str) -> Tag | None:
    """Find a section by its untranslated heading text."""
    for section in soup.find_all("section"):
        heading = section.find("h2")
        if heading and heading.get_text(" ", strip=True) in headings:
            return section
    return None


def require_section(soup: BeautifulSoup, heading: str) -> Tag:
    """Return a required section or raise a descriptive structure error."""
    section = find_section(soup, heading)
    if section is None:
        raise PortfolioStructureError(
            f"Required section '{heading}' is missing from index.html."
        )
    return section


def validate_document(soup: BeautifulSoup) -> None:
    """Validate all HTML structures consumed by the PDF generator."""
    title = soup.find("h1")
    if title is None or not plain_text(title, "en"):
        raise PortfolioStructureError("The page must contain a non-empty h1.")

    role = soup.find("p", class_="role")
    if role is None or any(
        not plain_text(role, language) for language in LANGUAGES
    ):
        raise PortfolioStructureError(
            "The page must contain a non-empty translated p.role."
        )

    profile = require_section(soup, "Profile")
    profile_text = profile.find("p", class_="profile")
    if profile_text is None or any(
        not plain_text(profile_text, language) for language in LANGUAGES
    ):
        raise PortfolioStructureError(
            "The Profile section must contain non-empty EN and RU text."
        )

    experience = require_section(soup, "Experience")
    articles = experience.find_all("article")
    if not articles:
        raise PortfolioStructureError(
            "The Experience section must contain at least one article."
        )
    for article_index, article in enumerate(articles, start=1):
        heading = article.find("h3")
        if heading is None or not plain_text(heading, "en"):
            raise PortfolioStructureError(
                f"Experience article {article_index} has no non-empty h3 heading."
            )

    skills = require_section(soup, "Skills")
    skill_rows = skills.find_all("div", class_="kv")
    if not skill_rows:
        raise PortfolioStructureError(
            "The Skills section must contain at least one .kv row."
        )
    for row_index, row in enumerate(skill_rows, start=1):
        if len(row.find_all("span", recursive=False)) != 2:
            raise PortfolioStructureError(
                f"Skills row {row_index} must contain exactly two direct span elements."
            )

    for section_name in ("Education", "Courses"):
        section = require_section(soup, section_name)
        rows = section.find_all("div", class_="kv")
        if not rows:
            raise PortfolioStructureError(
                f"The {section_name} section must contain at least one .kv row."
            )
        for row_index, row in enumerate(rows, start=1):
            if len(row.find_all("span", recursive=False)) != 3:
                raise PortfolioStructureError(
                    f"{section_name} row {row_index} must contain exactly "
                    "three direct span elements."
                )


def safe_link_markup(label: str, href: str) -> str:
    """Build ReportLab link markup while rejecting unsafe URL schemes."""
    parsed = urlsplit(href.strip())
    if parsed.scheme.lower() not in ALLOWED_LINK_SCHEMES:
        raise PortfolioStructureError(
            f"Unsupported link scheme in PDF source: {parsed.scheme or 'relative'}"
        )

    safe_href = escape(href.strip(), {'"': "&quot;"})
    safe_label = escape(label.strip())
    return f'<link href="{safe_href}"><font color="#E0A030">{safe_label}</font></link>'


def _styles(scale: float) -> dict[str, ParagraphStyle]:
    """Create the paragraph styles used by one PDF build attempt."""
    def style(
        name: str,
        *,
        font_name: str = FONT_REGULAR,
        font_size: float = 9.3,
        leading: float = 12.4,
        text_color: Color = WHITE,
        **kwargs: Any,
    ) -> ParagraphStyle:
        return ParagraphStyle(
            name,
            fontName=font_name,
            fontSize=font_size * scale,
            leading=leading * scale,
            textColor=text_color,
            **kwargs,
        )

    return {
        "small": style("small", text_color=DIM, font_size=9, leading=12),
        "heading": style(
            "heading",
            font_name=FONT_BOLD,
            font_size=8,
            leading=10,
            text_color=ACCENT,
            spaceBefore=14,
            spaceAfter=4,
        ),
        "bullet": style(
            "bullet",
            font_size=9.3,
            leading=12.2,
            leftIndent=10,
            bulletIndent=0,
            bulletFontName=FONT_REGULAR,
            spaceBefore=2.5,
        ),
        "job": style("job", font_name=FONT_BOLD),
        "date": style("date", text_color=DIM, font_size=8.5, alignment=2),
        "key": style(
            "key",
            text_color=DIM,
            font_size=8,
            leading=10,
            spaceBefore=3,
        ),
        "value": style("value", font_size=9.1, leading=11.8),
        "profile": style(
            "profile",
            font_size=9.0,
            leading=11.8,
            spaceAfter=1.5,
        ),
        "name": style(
            "name",
            font_name=FONT_BOLD,
            font_size=22,
            leading=25,
            text_color=WHITE,
        ),
        "role": style(
            "role",
            text_color=DIM,
            font_size=10,
            leading=13,
            spaceBefore=2,
        ),
        "contact": style(
            "contact",
            text_color=DIM,
            font_size=8,
            spaceBefore=3,
        ),
    }


def _section_header(
    label: str,
    styles: dict[str, ParagraphStyle],
) -> list[Flowable]:
    """Create a section heading and separator."""
    return [
        Paragraph(label.upper(), styles["heading"]),
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=LINE,
            spaceAfter=6,
        ),
    ]


def _job_entries(
    section: Tag,
    language: str,
    styles: dict[str, ParagraphStyle],
) -> list[Flowable]:
    """Convert experience articles into ReportLab flowables."""
    flowables = []

    for article_index, article in enumerate(section.find_all("article")):
        if article_index:
            flowables.append(Spacer(1, 8))

        heading = article.find("h3")
        heading_text = plain_text(heading, language)
        heading_link = heading.find("a") if heading else None

        if heading_link is not None:
            href = heading_link.get("href", "")
            link_text = plain_text(heading_link, language)
            heading_markup = safe_link_markup(link_text, href)
        else:
            heading_markup = escape(heading_text)

        date = article.find("span", class_="date")
        heading_cell = Paragraph(heading_markup, styles["job"])

        if date is not None:
            date_text = plain_text(date, language)
            if language == "ru":
                date_text = date_text.replace("настоящее время", "н.в.")

            heading_row = Table(
                [[
                    heading_cell,
                    Paragraph(escape(date_text), styles["date"]),
                ]],
                colWidths=[None, 40 * mm],
            )
        else:
            heading_row = Table([[heading_cell]], colWidths=[None])

        heading_row.setStyle(
            TableStyle(
                [
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        flowables.append(heading_row)

        company = article.find("p", class_="co")
        if company is not None:
            flowables.append(
                Paragraph(paragraph_text(company, language), styles["small"])
            )

        for item in article.find_all("li"):
            flowables.append(
                Paragraph(
                    paragraph_text(item, language),
                    styles["bullet"],
                    bulletText="–",
                )
            )

    return flowables


def _contact_markup(soup: BeautifulSoup, language: str) -> str:
    """Build PDF contact links from the canonical HTML profile links."""
    links = []
    link_container = soup.select_one(".links")

    if link_container is not None:
        for anchor in link_container.find_all("a", href=True):
            if anchor.has_attr("download"):
                continue

            href = str(anchor["href"]).strip()
            if urlsplit(href).scheme.lower() not in ALLOWED_LINK_SCHEMES:
                continue

            links.append(
                safe_link_markup(plain_text(anchor, language), href)
            )

    canonical = soup.find("link", rel="canonical")
    if canonical is not None and canonical.get("href"):
        href = str(canonical["href"]).strip()
        site_label = "Сайт:" if language == "ru" else "Site:"
        links.append(safe_link_markup(f"{site_label} danarieel.github.io", href))

    if not links:
        raise PortfolioStructureError(
            "No valid contact links were found in .links or the canonical URL."
        )

    return "  |  ".join(links)


def _invariant_canvas(*args: Any, **kwargs: Any) -> Canvas:
    """Create a deterministic PDF canvas with fixed metadata timestamps."""
    kwargs["invariant"] = 1
    return Canvas(*args, **kwargs)


def _dark_background(canvas: Canvas, _document: BaseDocTemplate) -> None:
    """Paint the PDF page background."""
    canvas.saveState()
    canvas.setFillColor(BACKGROUND)
    canvas.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
    canvas.restoreState()


def build_pdf(
    soup: BeautifulSoup,
    language: str,
    output_path: Path,
    scale: float,
) -> None:
    """Build one PDF document at the requested font scale."""
    styles = _styles(scale)
    name_element = soup.find("h1")
    name = " ".join(
        plain_text(span, language)
        for span in name_element.find_all("span")
    ) if name_element else ""

    role = soup.find("p", class_="role")
    header = [
        Paragraph(escape(name), styles["name"]),
        Paragraph(paragraph_text(role, language), styles["role"]),
        Paragraph(_contact_markup(soup, language), styles["contact"]),
        Spacer(1, 5),
        HRFlowable(width="100%", thickness=1.6, color=ACCENT),
        Spacer(1, 4),
    ]

    profile_section = require_section(soup, "Profile")
    profile_element = profile_section.find("p", class_="profile")
    if profile_element is None:
        raise PortfolioStructureError(
            "The Profile section must contain a non-empty profile paragraph."
        )
    profile_text = plain_text(profile_element, language, separator="\\n")
    profile_flowables = [
        Paragraph(
            "<br/>".join(
                escape(line.strip())
                for line in paragraph.splitlines()
                if line.strip()
            ),
            styles["profile"],
        )
        for paragraph in profile_text.split("\n\n")
        if paragraph.strip()
    ]
    profile_flowables = (
        _section_header(
            plain_text(profile_section.find("h2"), language),
            styles,
        )
        + profile_flowables
    )

    experience_section = require_section(soup, "Experience")
    experience_flowables = _section_header(
        plain_text(experience_section.find("h2"), language),
        styles,
    ) + _job_entries(experience_section, language, styles)

    skills_section = require_section(soup, "Skills")
    sidebar_flowables = _section_header(
        plain_text(skills_section.find("h2"), language),
        styles,
    )
    for row in skills_section.find_all("div", class_="kv"):
        key, value = row.find_all("span", recursive=False)
        sidebar_flowables.extend(
            [
                Paragraph(paragraph_text(key, language), styles["key"]),
                Paragraph(paragraph_text(value, language), styles["value"]),
            ]
        )

    for section_name in ("Education", "Courses"):
        section = require_section(soup, section_name)
        sidebar_flowables.extend(
            _section_header(plain_text(section.find("h2"), language), styles)
        )
        for row in section.find_all("div", class_="kv"):
            first, second, third = row.find_all("span", recursive=False)
            if section_name == "Education":
                sidebar_flowables.extend(
                    [
                        Paragraph(paragraph_text(first, language), styles["key"]),
                        Paragraph(paragraph_text(second, language), styles["value"]),
                        Paragraph(paragraph_text(third, language), styles["small"]),
                    ]
                )
            else:
                sidebar_flowables.extend(
                    [
                        Paragraph(
                            f"{paragraph_text(first, language)} · "
                            f"{paragraph_text(third, language)}",
                            styles["key"],
                        ),
                        Paragraph(paragraph_text(second, language), styles["value"]),
                    ]
                )

    available_width = A4[0] - 28 * mm - 12
    profile_table = Table([[profile_flowables]], colWidths=[available_width])
    profile_table.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    body_table = Table(
        [[experience_flowables, sidebar_flowables]],
        colWidths=[available_width - 54 * mm, 54 * mm],
        hAlign="LEFT",
    )
    body_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 14),
                ("RIGHTPADDING", (1, 0), (1, 0), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=12 * mm,
        bottomMargin=10 * mm,
        title=f"{name} — CV",
        author=name,
    )
    document.build(
        header + [profile_table, Spacer(1, 8), body_table],
        onFirstPage=_dark_background,
        onLaterPages=_dark_background,
        canvasmaker=_invariant_canvas,
    )


def build_fit(
    soup: BeautifulSoup,
    language: str,
    output_path: Path,
    minimum_scale: float = 0.80,
    scale_step: float = 0.02,
) -> float:
    """Build a single-page PDF atomically, reducing font size when necessary."""
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")
    if not 0 < minimum_scale <= 1:
        raise ValueError("minimum_scale must be greater than 0 and at most 1.")
    if not 0 < scale_step < 1:
        raise ValueError("scale_step must be greater than 0 and less than 1.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 1.0

    while scale >= minimum_scale:
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                prefix=f".{output_path.stem}-",
                suffix=".pdf",
                dir=output_path.parent,
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)

            build_pdf(soup, language, temporary_path, scale)
            with temporary_path.open("rb") as pdf_file:
                page_count = len(PdfReader(pdf_file).pages)

            if page_count == 1:
                os.replace(temporary_path, output_path)
                print(
                    f"{output_path.name}: {page_count} page, "
                    f"font scale {scale:.2f}"
                )
                return scale

        except LayoutError:
            page_count = 2
        except PdfReadError as error:
            raise RuntimeError(
                f"Generated PDF is invalid: {output_path.name}"
            ) from error
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

        scale = round(scale - scale_step, 2)

    raise RuntimeError(
        f"{output_path.name} does not fit on one page at minimum "
        f"font scale {minimum_scale:.2f}. Shorten the content or adjust layout."
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate English and Russian CV PDFs from index.html."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="Path to the source HTML file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for generated PDF files.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Validate the source document and generate both CV PDFs."""
    args = parse_args(argv)

    try:
        soup = load_document(args.source)
        validate_document(soup)
        register_fonts()

        for language in LANGUAGES:
            output_name = f"vitalyv_cv_{language}.pdf"
            build_fit(soup, language, args.output_dir / output_name)

    except (
        FileNotFoundError,
        FontNotFoundError,
        OSError,
        PortfolioStructureError,
        PdfReadError,
        RuntimeError,
        ValueError,
    ) as error:
        print(f"PDF generation failed: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
