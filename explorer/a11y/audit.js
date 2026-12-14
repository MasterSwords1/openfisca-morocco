// Audit pages of the Legislation Explorer against WCAG 2.1 AA with axe-core.
//
// Usage (the Explorer must be running):
//   node audit.js home=http://127.0.0.1:2020/ parameter=http://127.0.0.1:2020/impot_revenu.bareme
//
// Each argument is <label>=<url>. Exits with 1 when a page has a critical or
// serious violation, which is the bar the project holds itself to.
const fs = require("fs");
const puppeteer = require("puppeteer-core");

const axeSource = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");

function chromePath() {
  const candidates = [
    process.env.CHROME_PATH,
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ].filter(Boolean);
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error(`No Chrome found; set CHROME_PATH (tried ${candidates.join(", ")})`);
}

async function audit(page, label, url) {
  const response = await page.goto(url, { waitUntil: "networkidle0", timeout: 60000 });
  await page.evaluate(axeSource);
  const results = await page.evaluate(async () =>
    await axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"] },
    })
  );
  const order = { critical: 0, serious: 1, moderate: 2, minor: 3 };
  const violations = results.violations
    .map((v) => ({ id: v.id, impact: v.impact, help: v.help, count: v.nodes.length, targets: v.nodes.map((n) => n.target) }))
    .sort((a, b) => (order[a.impact] ?? 9) - (order[b.impact] ?? 9));
  console.log(`# ${label} (${url}) status=${response.status()} passes=${results.passes.length}`);
  for (const v of violations) {
    console.log(`- [${v.impact}] ${v.id}: ${v.help} (${v.count} node(s))`);
    for (const target of v.targets.slice(0, 6)) console.log(`    ${target.join(" ")}`);
  }
  if (!violations.length) console.log("- no WCAG 2.1 AA violations");
  return violations.some((v) => v.impact === "critical" || v.impact === "serious");
}

(async () => {
  const pages = process.argv.slice(2).map((arg) => {
    const index = arg.indexOf("=");
    if (index < 0) throw new Error(`Expected <label>=<url>, got: ${arg}`);
    return [arg.slice(0, index), arg.slice(index + 1)];
  });
  if (!pages.length) throw new Error("Give at least one <label>=<url> argument");

  const browser = await puppeteer.launch({
    executablePath: chromePath(),
    args: ["--headless=new", "--no-sandbox", "--disable-gpu"],
  });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 900 });
    let failed = false;
    for (const [label, url] of pages) {
      failed = (await audit(page, label, url)) || failed;
    }
    process.exitCode = failed ? 1 : 0;
  } finally {
    await browser.close();
  }
})();
