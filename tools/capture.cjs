const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const baseUrl = process.env.BASE_URL || "http://127.0.0.1:8276";
const screenshotDir = path.join(root, "screenshots");

async function main() {
  fs.mkdirSync(screenshotDir, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));

    const load = async () => {
      await page.goto(`${baseUrl}/index.html`);
      await page.waitForFunction(() => window.__ready);
    };
    const saveShot = async (num, slug, title) => {
      const filename = `${String(num).padStart(2, "0")}-${slug}.png`;
      await page.screenshot({
        path: path.join(screenshotDir, filename),
        fullPage: true,
      });
      console.log("SHOT", filename, title);
    };

    await load();
    await saveShot(1, "dashboard");
    await page.click('[data-view="records"]');
    await saveShot(2, "product-management");
    await page.click("#addRecord");
    await saveShot(3, "product-form");
    await page.click("#modalClose");
    await page.locator('#recordsBody [data-action="view"]').first().click();
    await page.waitForTimeout(300);
    await saveShot(4, "product-detail");
    await page.click("#modalOk");
    await page.fill("#searchInput", "教材");
    await saveShot(5, "search-filter");
    await page.click("#resetFilters");
    await page.click('[data-view="orders"]');
    await saveShot(6, "order-management");
    await page.click("#addOrder");
    await saveShot(7, "order-form");
    await page.click("#modalClose");
    await page.click('[data-view="analytics"]');
    await saveShot(8, "analytics");
    await page.click('[data-view="settings"]');
    await saveShot(9, "settings");
    await page.click("#guideBtn");
    await saveShot(10, "user-guide");
    await page.click("#modalOk");

    await page.setViewportSize({ width: 390, height: 844 });
    await load();
    await saveShot(11, "mobile-dashboard");

    await page.setViewportSize({ width: 1440, height: 1000 });
    await load();
    await page.locator(".dashboard-grid").screenshot({
      path: path.join(screenshotDir, "12-charts.png"),
    });

    if (errors.length) throw new Error(errors.join(" | "));
    const files = fs
      .readdirSync(screenshotDir)
      .filter((name) => name.endsWith(".png"))
      .sort();
    const manifest = [
      {
        project: "campus-secondhand-market",
        school: "浙江工业大学之江学院",
        count: files.length,
        files,
      },
    ];
    fs.writeFileSync(
      path.join(__dirname, "screenshots.json"),
      `${JSON.stringify(manifest, null, 2)}\n`,
    );
    console.log(`TOTAL ${files.length} screenshots saved`);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
