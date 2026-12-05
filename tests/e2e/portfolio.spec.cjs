const { test, expect } = require("@playwright/test");

test.describe("portfolio language switcher", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test("switches between English and Russian", async ({ page }) => {
    const languageNav = page.getByRole("navigation", { name: "Language" });
    const english = languageNav.getByRole("button", { name: "EN" });
    const russian = languageNav.getByRole("button", { name: "RU" });

    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    await expect(english).toHaveAttribute("aria-pressed", "true");
    await expect(russian).toHaveAttribute("aria-pressed", "false");

    await russian.click();

    await expect(page.locator("html")).toHaveAttribute("lang", "ru");
    await expect(page.getByRole("heading", {
      name: "Виталий Васильченко",
    })).toBeVisible();
    await expect(russian).toHaveAttribute("aria-pressed", "true");

    await english.click();

    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    await expect(page.getByRole("heading", {
      name: "Vitaly Vasilchenko",
    })).toBeVisible();
  });

  test("persists the selected language after reload", async ({ page }) => {
    await page.getByRole("navigation", { name: "Language" })
      .getByRole("button", { name: "RU" }).click();

    await page.reload();

    await expect(page.locator("html")).toHaveAttribute("lang", "ru");
    await expect(page.getByRole("heading", {
      name: "Виталий Васильченко",
    })).toBeVisible();
  });
});

test.describe("project accordion", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/");
  });

  test("gives each project toggle a project-specific accessible name", async ({ page }) => {
    await expect(page.getByRole("button", { name: "orkestra Details" }))
      .toBeVisible();

    await page.getByRole("navigation", { name: "Language" })
      .getByRole("button", { name: "RU" }).click();

    await expect(page.getByRole("button", { name: "orkestra Подробнее" }))
      .toBeVisible();
  });

  test("opens one project and closes the previously expanded project", async ({ page }) => {
    const cards = page.locator("article.project-card");
    const first = cards.nth(0);
    const second = cards.nth(1);
    const firstToggle = first.locator("button.project-toggle");
    const secondToggle = second.locator("button.project-toggle");
    const firstDetails = first.locator(".details");
    const secondDetails = second.locator(".details");

    await expect(firstToggle).toHaveAttribute("aria-expanded", "false");
    await expect(firstDetails).toHaveAttribute("aria-hidden", "true");
    await expect(firstDetails).toHaveAttribute("inert", "");
    await firstToggle.click();
    await expect(firstToggle).toHaveAttribute("aria-expanded", "true");
    await expect(firstDetails).toHaveAttribute("aria-hidden", "false");
    await expect(firstDetails).not.toHaveAttribute("inert", "");

    await secondToggle.click();
    await expect(firstToggle).toHaveAttribute("aria-expanded", "false");
    await expect(firstDetails).toHaveAttribute("aria-hidden", "true");
    await expect(firstDetails).toHaveAttribute("inert", "");
    await expect(secondToggle).toHaveAttribute("aria-expanded", "true");
    await expect(secondDetails).toHaveAttribute("aria-hidden", "false");

    await secondToggle.click();
    await expect(secondToggle).toHaveAttribute("aria-expanded", "false");
    await expect(secondDetails).toHaveAttribute("inert", "");
  });

  test("supports keyboard activation", async ({ page }) => {
    const toggle = page.locator("article.project-card")
      .first().locator("button.project-toggle");

    await toggle.focus();
    await page.keyboard.press("Enter");
    await expect(toggle).toHaveAttribute("aria-expanded", "true");
    await expect(toggle).toHaveText("Hide details");

    await page.keyboard.press("Space");
    await expect(toggle).toHaveAttribute("aria-expanded", "false");
    await expect(toggle).toHaveText("Details");
  });

  test("keeps project details visible when JavaScript is disabled", async ({ browser }) => {
    const context = await browser.newContext({ javaScriptEnabled: false });
    const page = await context.newPage();
    await page.goto("/");

    const card = page.locator("article.project-card").first();
    await expect(page.locator("html")).not.toHaveClass(/js/);
    await expect(card.locator(".details")).toBeVisible();
    await expect(card.locator(".details li").first()).toBeVisible();
    await expect(card.locator(".project-toggle")).toBeHidden();

    await context.close();
  });
});

test("skip link moves keyboard focus to the main landmark", async ({ page }) => {
  await page.goto("/");
  const skipLink = page.locator("a.skip-link");

  await page.keyboard.press("Tab");
  await expect(skipLink).toBeFocused();
  await page.keyboard.press("Enter");

  await expect(page.locator("main#main-content")).toBeFocused();
  await expect(page).toHaveURL(/#main-content$/);
});

test("does not introduce horizontal overflow at common viewport widths", async ({ page }) => {
  await page.goto("/");

  for (const width of [320, 360, 375, 390, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 });

    const dimensions = await page.evaluate(() => {
      const viewport = document.documentElement.clientWidth;
      const content = document.documentElement.scrollWidth;
      const offenders = Array.from(document.querySelectorAll("body *"))
        .map((element) => {
          const rect = element.getBoundingClientRect();
          return {
            tag: element.tagName.toLowerCase(),
            id: element.id,
            className: typeof element.className === "string" ? element.className : "",
            left: Math.round(rect.left),
            right: Math.round(rect.right),
            width: Math.round(rect.width),
          };
        })
        .filter((element) => element.right > viewport + 1 && element.left < viewport)
        .slice(0, 8);
      return { viewport, content, offenders };
    });

    expect(
      dimensions.content,
      `Unexpected horizontal overflow at ${width}px: ${dimensions.content}px content in ${dimensions.viewport}px viewport. Offenders: ${JSON.stringify(dimensions.offenders)}`,
    ).toBeLessThanOrEqual(dimensions.viewport);
  }
});
