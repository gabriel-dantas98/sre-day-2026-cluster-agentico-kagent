#!/usr/bin/env node
/**
 * Crawl every file in Category:Medarot_sprites_from_Medabots_AX
 * and save it under art/refs/medabots-ax/all/ (gitignored).
 *
 * Uses the MediaWiki API (categorymembers + imageinfo). Polite delay,
 * retries, skips files already on disk, writes manifest.json
 * ({ name, url, sha256, bytes, width, height }).
 *
 * Usage: node art/tools/fetch-ax-sprites.mjs
 */
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");
const OUT = join(ROOT, "refs", "medabots-ax", "all");
const API = "https://medarot.meowcorp.us/w/api.php";
const CATEGORY = "Category:Medarot_sprites_from_Medabots_AX";
const UA =
  "SREDayResearch/1.0 (local style reference; not for redistribution; polite crawl)";
const DELAY_MS = 400;
const MAX_RETRIES = 4;

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function safeName(title) {
  // MediaWiki titles use spaces; files on disk use underscores.
  return title.replace(/^File:/, "").replaceAll(" ", "_");
}

async function api(params, attempt = 1) {
  const url = new URL(API);
  url.search = new URLSearchParams({ format: "json", formatversion: "2", ...params }).toString();
  try {
    const res = await fetch(url, {
      headers: { "User-Agent": UA, Accept: "application/json" },
      signal: AbortSignal.timeout(30_000),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText} for ${url}`);
    return await res.json();
  } catch (err) {
    if (attempt >= MAX_RETRIES) throw err;
    const wait = DELAY_MS * 2 ** attempt;
    console.warn(`  api retry ${attempt}/${MAX_RETRIES} in ${wait}ms: ${err.message}`);
    await sleep(wait);
    return api(params, attempt + 1);
  }
}

async function listCategoryFiles() {
  const files = [];
  let cont = {};
  do {
    const data = await api({
      action: "query",
      generator: "categorymembers",
      gcmtitle: CATEGORY,
      gcmtype: "file",
      gcmlimit: "500",
      prop: "imageinfo",
      iiprop: "url|size|sha1|mime",
      ...cont,
    });
    const pages = data?.query?.pages ?? [];
    for (const page of pages) {
      const ii = (page.imageinfo && page.imageinfo[0]) || null;
      if (!ii?.url) {
        console.warn(`  missing imageinfo: ${page.title}`);
        continue;
      }
      files.push({
        title: page.title,
        name: safeName(page.title),
        url: ii.url,
        bytes: ii.size ?? null,
        width: ii.width ?? null,
        height: ii.height ?? null,
        sha1: ii.sha1 ?? null,
        mime: ii.mime ?? null,
      });
    }
    cont = {};
    const c = data.continue;
    if (c) {
      for (const [k, v] of Object.entries(c)) cont[k] = String(v);
    }
    await sleep(DELAY_MS);
  } while (Object.keys(cont).length);
  // unique by name (API can theoretically repeat on continue glitches)
  const seen = new Map();
  for (const f of files) seen.set(f.name, f);
  return [...seen.values()].sort((a, b) => a.name.localeCompare(b.name));
}

async function download(file, dest) {
  for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
    try {
      const res = await fetch(file.url, {
        headers: { "User-Agent": UA, Referer: "https://medarot.meowcorp.us/" },
        signal: AbortSignal.timeout(30_000),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText}`);
      const buf = Buffer.from(await res.arrayBuffer());
      await writeFile(dest, buf);
      return buf;
    } catch (err) {
      if (attempt >= MAX_RETRIES) throw err;
      const wait = DELAY_MS * 2 ** attempt;
      console.warn(`  download retry ${attempt} ${file.name}: ${err.message}`);
      await sleep(wait);
    }
  }
}

function sha256(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

async function main() {
  await mkdir(OUT, { recursive: true });
  console.log(`listing ${CATEGORY} …`);
  const files = await listCategoryFiles();
  console.log(`found ${files.length} unique files`);

  const manifest = [];
  let downloaded = 0;
  let skipped = 0;
  let bytesTotal = 0;

  for (const file of files) {
    const dest = join(OUT, file.name);
    let buf;
    let skippedThis = false;
    try {
      const st = await stat(dest);
      if (st.isFile() && st.size > 0) {
        buf = await readFile(dest);
        skippedThis = true;
        skipped++;
      }
    } catch {
      // not on disk
    }
    if (!buf) {
      buf = await download(file, dest);
      downloaded++;
      await sleep(DELAY_MS);
    }
    const rec = {
      name: file.name,
      title: file.title,
      url: file.url,
      sha256: sha256(buf),
      bytes: buf.length,
      width: file.width,
      height: file.height,
    };
    manifest.push(rec);
    bytesTotal += rec.bytes;
    const flag = skippedThis ? "skip" : "get ";
    console.log(`  ${flag} ${file.name}  ${rec.bytes}B  ${file.width}x${file.height}`);
  }

  const manifestPath = join(OUT, "manifest.json");
  const payload = {
    source: `https://medarot.meowcorp.us/wiki/${CATEGORY.replaceAll(" ", "_")}`,
    api: API,
    fetched_at: new Date().toISOString(),
    count: manifest.length,
    bytes: bytesTotal,
    downloaded,
    skipped,
    files: manifest,
  };
  await writeFile(manifestPath, JSON.stringify(payload, null, 2) + "\n");
  console.log(
    `done  count=${manifest.length}  downloaded=${downloaded}  skipped=${skipped}  bytes=${bytesTotal}  → ${OUT}`,
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
