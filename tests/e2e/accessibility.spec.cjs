const { test, expect } = require("@playwright/test");
const AxeBuilder = require("@axe-core/playwright").default;

const WCAG_TAGS = [
  "wcag2a",
  "wcag2aa",
  "wcag21a",
  "wcag21aa",
  "wcag22aa",
  "best-practice",
];

test("has no automated accessibility violations in English or Russian", async ({ page }) => {
  await page.goto("/");

  for (const language of ["en", "ru"]) {
    if (language === "ru") {
      await page.getByRole("navigation", { name: "Language" })
        .getByRole("button", { name: "RU" }).click();
    }

    const results = await new AxeBuilder({ page })
      .withTags(WCAG_TAGS)
      .analyze();

    expect(
      results.violations,
      `Accessibility violations in ${language}: ${JSON.stringify(results.violations, null, 2)}`,
    ).toEqual([]);
  }
});
