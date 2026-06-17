import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const outDir = path.join(root, "screenshots");
const edgePath = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";

const targets = [
  {
    name: "arena_overview_glm52.png",
    url: "https://arena.ai/leaderboard",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_overall_glm52.png",
    url: "https://arena.ai/leaderboard/text",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_coding_glm52.png",
    url: "https://arena.ai/leaderboard/text/coding",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_hard_prompts_glm52.png",
    url: "https://arena.ai/leaderboard/text/hard-prompts",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_expert_glm52.png",
    url: "https://arena.ai/leaderboard/text/expert",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_creative_writing_glm52.png",
    url: "https://arena.ai/leaderboard/text/creative-writing",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_instruction_following_glm52.png",
    url: "https://arena.ai/leaderboard/text/instruction-following",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_text_longer_query_glm52.png",
    url: "https://arena.ai/leaderboard/text/longer-query",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_webdev_glm52.png",
    url: "https://arena.ai/leaderboard/code/webdev",
    text: "glm-5.2 (max)",
  },
  {
    name: "arena_agent_glm52.png",
    url: "https://arena.ai/leaderboard/agent",
    text: "GLM 5.2 (Max)",
  },
  {
    name: "arena_agent_signals_glm52.png",
    url: "https://arena.ai/leaderboard/agent",
    text: "Confirmed Success",
  },
];

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function scrollToText(page, needle) {
  const found = await page.evaluate((needleText) => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      if (node.nodeValue && node.nodeValue.includes(needleText)) {
        const element = node.parentElement;
        element.scrollIntoView({ block: "center", inline: "nearest" });
        return true;
      }
    }
    return false;
  }, needle);
  await sleep(1200);
  return found;
}

async function main() {
  await fs.mkdir(outDir, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: edgePath,
    headless: "new",
    args: ["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1600, height: 1000, deviceScaleFactor: 1 });

  for (const target of targets) {
    await page.goto(target.url, { waitUntil: "networkidle2", timeout: 90000 });
    await sleep(2500);
    const found = await scrollToText(page, target.text);
    if (!found) {
      console.warn(`Text not found for ${target.name}: ${target.text}`);
    }
    await page.screenshot({ path: path.join(outDir, target.name), fullPage: false });
    console.log(`${target.name}\t${found ? "matched" : "fallback"}`);
  }

  await browser.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
