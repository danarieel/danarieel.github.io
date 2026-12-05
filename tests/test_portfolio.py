"""Regression tests for the static portfolio HTML."""

from __future__ import annotations

import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "index.html"
EXPECTED_ROLE = "L1–L2 Support → Linux & Infrastructure → Automation"


class PortfolioHtmlTests(unittest.TestCase):
    """Validate the structure and accessibility contracts of index.html."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.html = HTML_PATH.read_text(encoding="utf-8")
        cls.soup = BeautifulSoup(cls.html, "html.parser")

    def test_main_landmark_is_programmatically_focusable(self) -> None:
        main = self.soup.select_one("main#main-content")
        self.assertIsNotNone(main)
        self.assertEqual(main.get("tabindex"), "-1")

    def test_document_has_main_landmark_and_skip_link(self) -> None:
        main = self.soup.select("main#main-content")
        skip_link = self.soup.select_one('a.skip-link[href="#main-content"]')
        self.assertEqual(len(main), 1)
        self.assertIsNotNone(skip_link)

    def test_page_metadata_matches_role_positioning(self) -> None:
        self.assertIn(
            "L2 Support → Linux & Infrastructure",
            self.soup.title.get_text(),
        )
        self.assertIsNotNone(self.soup.select_one('meta[name="theme-color"]'))

    def test_role_headline_is_preserved(self) -> None:
        role = self.soup.select_one("header.hero .role")
        self.assertIsNotNone(role)
        self.assertEqual(role.get_text(strip=True), EXPECTED_ROLE)

    def test_all_project_cards_have_accessible_toggle_controls(self) -> None:
        cards = self.soup.select("article.project-card")
        self.assertEqual(len(cards), 7)
        self.assertEqual(
            [card.get("data-project") for card in cards],
            [
                "infra-lab",
                "orkestra",
                "chat2ctx",
                "job-hunter",
                "lorequest",
                "hh-rtf2pdf",
                "site",
            ],
        )

        for card in cards:
            toggle = card.select_one("button.project-toggle")
            details = card.select_one(".details")
            self.assertIsNotNone(toggle)
            self.assertIsNotNone(details)
            self.assertEqual(
                toggle.get("aria-labelledby", "").split(),
                [
                    f"project-name-{card.get('data-project')}",
                    f"project-toggle-label-{card.get('data-project')}",
                ],
            )
            self.assertEqual(toggle.get("aria-expanded"), "false")
            self.assertEqual(toggle.get("aria-controls"), details.get("id"))
            self.assertIsNone(details.get("aria-hidden"))
            self.assertNotIn("inert", details.attrs)

    def test_project_details_are_hidden_only_after_javascript_enhancement(self) -> None:
        script = self.soup.find("script")
        self.assertIsNotNone(script)
        script_text = script.get_text()
        self.assertIn("document.documentElement.classList.add('js')", script_text)
        self.assertIn("details.setAttribute('aria-hidden', 'true')", script_text)
        self.assertIn("details.setAttribute('inert', '')", script_text)

    def test_self_study_is_not_listed_as_employment(self) -> None:
        sections = self.soup.select("section")
        experience = next(
            section
            for section in sections
            if section.find("h2")
            and section.find("h2").get_text(strip=True) == "Experience"
        )
        self.assertIsNone(
            experience.find(string=re.compile("Self-Study|Самообразование"))
        )

        courses = next(
            section
            for section in sections
            if section.find("h2")
            and section.find("h2").get_text(strip=True) == "Courses"
        )
        self.assertIsNotNone(
            courses.find(
                string=re.compile("Self-study labs|Самостоятельная практика")
            )
        )

    def test_ai_ops_is_not_claimed_as_commercial_positioning(self) -> None:
        role = self.soup.select_one("header.hero .role")
        profile = self.soup.select_one(".profile")
        self.assertNotIn("AI Ops", role.get_text(" ", strip=True))
        self.assertIn("personal project work", profile.get_text(" ", strip=True))
        self.assertIn("личные практические проекты", profile.get("data-ru", ""))

    def test_all_local_links_resolve(self) -> None:
        for anchor in self.soup.select("a[href]"):
            href = anchor["href"].strip()
            parsed = urlsplit(href)
            if parsed.scheme or href.startswith(("#", "/")):
                continue
            self.assertTrue(
                (ROOT / parsed.path).is_file(),
                f"Broken local link: {href}",
            )

    def test_external_new_tab_links_are_protected(self) -> None:
        for anchor in self.soup.select('a[target="_blank"]'):
            rel = set(anchor.get("rel", []))
            self.assertTrue({"noopener", "noreferrer"}.issubset(rel))

    def test_translations_are_non_empty_and_do_not_wrap_markup(self) -> None:
        for element in self.soup.select("[data-ru]"):
            self.assertTrue(
                element.get("data-ru", "").strip(),
                f"Empty RU translation on {element.name}",
            )
            self.assertIsNone(
                element.find(True),
                f"Translated element {element.name} contains nested markup",
            )

    def test_images_do_not_reference_missing_assets(self) -> None:
        for image in self.soup.select("img[src]"):
            source = image["src"]
            parsed = urlsplit(source)
            if parsed.scheme or source.startswith("/"):
                continue
            self.assertTrue((ROOT / parsed.path).is_file(), source)

    def test_no_inline_event_handler_attributes(self) -> None:
        for element in self.soup.find_all(True):
            for attribute in element.attrs:
                self.assertFalse(
                    re.fullmatch(r"on[a-z]+", attribute, flags=re.IGNORECASE),
                    f"Inline event handler found: {element.name}[{attribute}]",
                )

    def test_source_has_no_corrupt_or_unexpected_cjk_characters(self) -> None:
        self.assertNotIn("\ufffd", self.html)
        self.assertIsNone(re.search(r"[\u3400-\u9fff]", self.html))

    def test_reduced_motion_support_is_present(self) -> None:
        self.assertIn("prefers-reduced-motion: reduce", self.html)

    def test_document_ids_are_unique(self) -> None:
        identifiers = [element["id"] for element in self.soup.select("[id]")]
        self.assertEqual(
            len(identifiers),
            len(set(identifiers)),
            "Duplicate HTML id attributes make fragment and ARIA references ambiguous.",
        )

    def test_same_page_fragment_links_resolve(self) -> None:
        for anchor in self.soup.select("a[href]"):
            parsed = urlsplit(anchor["href"].strip())
            if parsed.scheme or parsed.netloc or parsed.path or not parsed.fragment:
                continue
            self.assertIsNotNone(
                self.soup.find(id=parsed.fragment),
                f"Broken same-page fragment: #{parsed.fragment}",
            )

    def test_buttons_have_accessible_names(self) -> None:
        for button in self.soup.select("button"):
            accessible_name = (
                button.get("aria-label")
                or button.get_text(" ", strip=True)
            )
            self.assertTrue(
                accessible_name,
                f"Button has no accessible name: {button}",
            )

    def test_opengraph_title_matches_document_title(self) -> None:
        document_title = self.soup.title.get_text(" ", strip=True)
        social_title = self.soup.select_one('meta[property="og:title"]')
        self.assertIsNotNone(social_title)
        self.assertEqual(social_title.get("content"), document_title)

    def test_status_is_inside_banner_landmark(self) -> None:
        status = self.soup.select_one(".top .status")
        self.assertIsNotNone(status)
        self.assertIsNotNone(status.find_parent("header"))

    def test_language_switcher_uses_navigation_landmark(self) -> None:
        navigation = self.soup.select_one('nav.lang[aria-label="Language"]')
        self.assertIsNotNone(navigation)
        self.assertEqual(
            {button.get("data-l") for button in navigation.select("button")},
            {"en", "ru"},
        )

    def test_links_have_non_empty_accessible_names(self) -> None:
        for anchor in self.soup.select("a[href]"):
            accessible_name = (
                anchor.get("aria-label")
                or anchor.get_text(" ", strip=True)
            )
            self.assertTrue(accessible_name, f"Empty link: {anchor}")

    def test_links_use_only_safe_explicit_schemes(self) -> None:
        allowed_schemes = {"", "http", "https", "mailto", "tel"}
        for anchor in self.soup.select("a[href]"):
            scheme = urlsplit(anchor["href"].strip()).scheme.lower()
            self.assertIn(scheme, allowed_schemes, anchor["href"])


if __name__ == "__main__":
    unittest.main()
