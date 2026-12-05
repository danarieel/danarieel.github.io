from __future__ import annotations

import unittest
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "index.html"
EXPECTED_ROLE = "L2 Support → Infrastructure / AI Ops"


class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = HTML_PATH.read_text(encoding="utf-8")
        cls.soup = BeautifulSoup(cls.html, "html.parser")

    def test_role_headline_is_preserved(self) -> None:
        role = self.soup.select_one("header.hero .role")
        self.assertIsNotNone(role)
        self.assertEqual(role.get_text(strip=True), EXPECTED_ROLE)

    def test_all_project_cards_have_repository_links(self) -> None:
        cards = self.soup.select("article.project-card")
        self.assertEqual(len(cards), 6)
        for card in cards:
            link = card.select_one(".project-head h3 a[href]")
            self.assertIsNotNone(link, f"Missing repository link in {card.get('data-project')}")

    def test_local_download_links_exist(self) -> None:
        for anchor in self.soup.select("a[href]"):
            href = anchor["href"].strip()
            parsed = urlparse(href)
            if parsed.scheme or href.startswith(("#", "/")):
                continue
            self.assertTrue((ROOT / parsed.path).is_file(), f"Broken local link: {href}")

    def test_translation_attributes_are_populated(self) -> None:
        for element in self.soup.select("[data-ru]"):
            self.assertTrue(element.get("data-ru", "").strip(), f"Empty RU translation on {element.name}")

    def test_source_has_no_corrupt_or_unexpected_cjk_characters(self) -> None:
        self.assertNotIn("\ufffd", self.html)
        self.assertIsNone(__import__("re").search(r"[\u3400-\u9fff]", self.html))


if __name__ == "__main__":
    unittest.main()
