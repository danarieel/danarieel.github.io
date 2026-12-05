"""Tests for PDF source validation and safe markup generation."""

from __future__ import annotations

import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from scripts.make_pdf import (
    PortfolioStructureError,
    load_document,
    plain_text,
    require_section,
    safe_link_markup,
    validate_document,
)

ROOT = Path(__file__).resolve().parents[1]


class PdfGeneratorTests(unittest.TestCase):
    """Cover source parsing, translation and markup edge cases."""

    def test_real_portfolio_document_passes_validation(self) -> None:
        soup = load_document(ROOT / "index.html")
        validate_document(soup)

    def test_russian_translation_uses_data_attribute(self) -> None:
        soup = BeautifulSoup(
            '<p data-ru="Привет">Hello</p>',
            "html.parser",
        )
        self.assertEqual(plain_text(soup.p, "ru"), "Привет")

    def test_english_translation_uses_visible_text(self) -> None:
        soup = BeautifulSoup(
            '<p data-ru="Привет">Hello <b>world</b></p>',
            "html.parser",
        )
        self.assertEqual(plain_text(soup.p, "en"), "Hello world")

    def test_missing_element_raises_descriptive_error(self) -> None:
        with self.assertRaises(PortfolioStructureError):
            plain_text(None, "en")

    def test_unknown_language_is_rejected(self) -> None:
        soup = BeautifulSoup("<p>Text</p>", "html.parser")
        with self.assertRaises(ValueError):
            plain_text(soup.p, "de")

    def test_missing_required_section_is_rejected(self) -> None:
        soup = BeautifulSoup("<html><body></body></html>", "html.parser")
        with self.assertRaisesRegex(PortfolioStructureError, "Profile"):
            require_section(soup, "Profile")

    def test_unsafe_link_scheme_is_rejected(self) -> None:
        with self.assertRaises(PortfolioStructureError):
            safe_link_markup("unsafe", "javascript:alert(1)")

    def test_malformed_skills_row_is_rejected(self) -> None:
        html = """
        <h1>Name</h1>
        <p class="role">Role</p>
        <section><h2>Profile</h2><p class="profile">Summary</p></section>
        <section><h2>Experience</h2><article><h3>Engineer</h3></article></section>
        <section>
          <h2>Skills</h2>
          <div class="kv"><span>Only one cell</span></div>
        </section>
        <section>
          <h2>Education</h2>
          <div class="kv">
            <span>Year</span><span>Degree</span><span>School</span>
          </div>
        </section>
        <section>
          <h2>Courses</h2>
          <div class="kv">
            <span>Year</span><span>Course</span><span>Provider</span>
          </div>
        </section>
        """
        soup = BeautifulSoup(html, "html.parser")
        with self.assertRaisesRegex(PortfolioStructureError, "Skills row 1"):
            validate_document(soup)

    def test_https_link_markup_escapes_attribute_values(self) -> None:
        markup = safe_link_markup(
            "Project & source",
            "https://example.com/?a=1&b=2",
        )
        self.assertIn("Project &amp; source", markup)
        self.assertIn("a=1&amp;b=2", markup)

    def test_mailto_links_are_allowed(self) -> None:
        markup = safe_link_markup("Contact", "mailto:person@example.com")
        self.assertIn("mailto:person@example.com", markup)


if __name__ == "__main__":
    unittest.main()
