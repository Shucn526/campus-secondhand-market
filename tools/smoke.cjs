const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawn } = require("node:child_process");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const projectName = "campus-secondhand-market";
const testPort = Number(process.env.TEST_PORT || 18276);
const externalBaseUrl = process.env.BASE_URL;
const baseUrl = externalBaseUrl || `http://127.0.0.1:${testPort}`;

async function waitForServer(url, serverProcess) {
  const deadline = Date.now() + 15000;
  while (Date.now() < deadline) {
    if (serverProcess?.exitCode !== null) {
      throw new Error(
        `Backend exited early with code ${serverProcess.exitCode}`,
      );
    }
    try {
      const response = await fetch(`${url}/api/status`);
      if (response.ok && (await response.json()).ready) return;
    } catch {
      // Server is still starting.
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error(`Server did not become ready at ${url}`);
}

async function startServer() {
  if (externalBaseUrl) {
    await waitForServer(baseUrl, null);
    return { process: null, tempDir: null };
  }

  const pythonBin = process.env.PYTHON || "python3";
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), "campus-market-test-"));
  const serverProcess = spawn(
    pythonBin,
    ["app.py", "--host", "127.0.0.1", "--port", String(testPort)],
    {
      cwd: root,
      env: { ...process.env, COURSE_DB: path.join(tempDir, "test.db") },
      stdio: ["ignore", "pipe", "pipe"],
    },
  );
  let output = "";
  serverProcess.stdout.on("data", (chunk) => {
    output += chunk;
  });
  serverProcess.stderr.on("data", (chunk) => {
    output += chunk;
  });

  try {
    await waitForServer(baseUrl, serverProcess);
  } catch (error) {
    serverProcess.kill("SIGKILL");
    fs.rmSync(tempDir, { recursive: true, force: true });
    throw new Error(`${error.message}\n${output}`);
  }
  return { process: serverProcess, tempDir };
}

async function stopServer(server) {
  if (server.process && server.process.exitCode === null) {
    server.process.kill("SIGTERM");
    await new Promise((resolve) => {
      const timer = setTimeout(() => server.process.kill("SIGKILL"), 3000);
      server.process.once("exit", () => {
        clearTimeout(timer);
        resolve();
      });
    });
  }
  if (server.tempDir) {
    fs.rmSync(server.tempDir, { recursive: true, force: true });
  }
}

async function run() {
  const server = await startServer();
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
    });
    const pageErrors = [];
    page.on("pageerror", (error) => pageErrors.push(error.message));

    await page.goto(`${baseUrl}/index.html`);
    await page.waitForFunction(() => window.__ready);

    const initialCount = await page.evaluate(
      () => window.__course.state.records.length,
    );
    assert.ok(initialCount > 0, "Seed records should exist");
    assert.equal(await page.evaluate(() => window.__course.state.online), true);

    await page.click('[data-view="records"]');
    await page.click("#addRecord");
    await page.fill("#f-title", "课程测试新增记录");
    await page.fill("#f-person", "测试同学");
    await page.fill("#f-value", "66");
    await page.click("#modalOk");
    await page.waitForFunction(
      (count) => window.__course.state.records.length === count,
      initialCount + 1,
    );

    await page.fill("#searchInput", "课程测试新增记录");
    await page.locator('#recordsBody [data-action="edit"]').first().click();
    await page.fill("#f-title", "课程测试修改记录");
    await page.click("#modalOk");
    await page.waitForFunction(() =>
      window.__course.state.records.some(
        (item) => item.title === "课程测试修改记录",
      ),
    );

    await page.fill("#searchInput", "课程测试修改");
    assert.equal(await page.locator("#recordsBody tr").count(), 1);
    await page.click("#resetFilters");
    await page.click("#nextPage");
    assert.equal(await page.evaluate(() => window.__course.state.page), 2);
    await page.click("#prevPage");

    await page.locator('#recordsBody [data-action="view"]').first().click();
    await page.click("#modalOk");

    await page.fill("#searchInput", "课程测试修改");
    await page.locator('#recordsBody [data-action="delete"]').first().click();
    await page.click("#modalOk");
    await page.waitForFunction(
      (count) => window.__course.state.records.length === count,
      initialCount,
    );

    let downloadPromise = page.waitForEvent("download");
    await page.click("#exportBtn");
    assert.ok((await downloadPromise).suggestedFilename().endsWith(".csv"));

    await page.click('[data-view="orders"]');
    const initialOrderCount = await page.evaluate(
      () => window.__course.state.orders.length,
    );
    await page.click("#addOrder");
    await page.selectOption("#o-record", { index: 0 });
    const orderedRecordId = Number(
      await page.locator("#o-record").inputValue(),
    );
    await page.fill("#o-buyer", "测试买家");
    await page.click("#modalOk");
    await page.waitForFunction(
      (count) => window.__course.state.orders.length === count,
      initialOrderCount + 1,
    );
    await page.locator('[data-order-act="已完成"]').first().click();
    await page.waitForFunction(
      (id) =>
        window.__course.state.records.find((item) => item.id === id)?.status ===
        "已售出",
      orderedRecordId,
    );

    await page.click('[data-view="analytics"]');
    await page.click('[data-view="settings"]');
    downloadPromise = page.waitForEvent("download");
    await page.click("#backupBtn");
    assert.ok((await downloadPromise).suggestedFilename().endsWith(".json"));

    assert.deepEqual(
      pageErrors,
      [],
      `Browser errors: ${pageErrors.join("; ")}`,
    );
    console.log(`PASS ${projectName}`);
    console.log("RESULT 1 / 1");
  } finally {
    if (browser) await browser.close();
    await stopServer(server);
  }
}

run().catch((error) => {
  console.error(error);
  process.exit(1);
});
