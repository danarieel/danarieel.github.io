"""PDF generation regression tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from pypdf import PdfReader

from scripts.make_pdf import (
    FontNotFoundError,
    PortfolioStructureError,
    build_fit,
    build_pdf,
    load_document,
    register_fonts,
    require_section,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "index.html"


@pytest.fixture(scope="module", autouse=True)
def pdf_fonts() -> None:
    """Fail clearly when the required system fonts are unavailable."""
    try:
        register_fonts()
    except FontNotFoundError as error:
        pytest.fail(
            "PDF regression tests require DejaVu Sans or Liberation Sans "
            "with Cyrillic glyphs installed. "
            f"Font registration failed: {error}",
            pytrace=False,
        )


@pytest.mark.parametrize(
    ("language", "expected_name", "section_headings"),
    [
        (
            "en",
            "Vasilchenko",
            ("PROFILE", "EXPERIENCE", "SKILLS", "EDUCATION", "COURSES"),
        ),
        (
            "ru",
            "Васильченко",
            ("О СЕБЕ", "ОПЫТ РАБОТЫ", "НАВЫКИ", "ОБРАЗОВАНИЕ", "КУРСЫ"),
        ),
    ],
)
def test_generated_cv_is_single_page_and_contains_expected_content(
    tmp_path: Path,
    language: str,
    expected_name: str,
    section_headings: tuple[str, ...],
) -> None:
    """Generate each language into a temporary directory and inspect its text."""
    soup = load_document(SOURCE)
    output_path = tmp_path / f"vitalyv_cv_{language}.pdf"

    build_fit(soup, language, output_path)

    reader = PdfReader(str(output_path))
    assert len(reader.pages) == 1

    extracted_text = reader.pages[0].extract_text() or ""
    assert expected_name in extracted_text
    assert "qbwrkr@gmail.com" in extracted_text
    for heading in section_headings:
        assert heading in extracted_text

    assert "PROJECTS" not in extracted_text
    assert "ПРОЕКТЫ" not in extracted_text


def test_missing_profile_paragraph_has_a_clear_error(tmp_path: Path) -> None:
    """Reject a missing Profile paragraph with a specific structure error."""
    soup = load_document(SOURCE)
    profile_section = require_section(soup, "Profile")
    profile_paragraph = profile_section.find("p", class_="profile")
    assert profile_paragraph is not None
    profile_paragraph.decompose()

    with pytest.raises(
        PortfolioStructureError,
        match="Profile section must contain a non-empty profile paragraph",
    ):
        build_pdf(soup, "en", tmp_path / "invalid.pdf", 1.0)
