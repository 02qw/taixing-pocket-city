/**
 * 生成 Blender 建模参考图（不透明背景，3:2 横幅）。
 * 用法：$env:ARK_API_KEY="..."; node scripts/generate-references.mjs [--force] [--only ref-01-hero]
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { REF_MODEL, REF_IMAGES } from './modeling-reference-prompts.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'docs', 'assets', 'refs');
const KEY = process.env.ARK_API_KEY;
const args = new Set(process.argv.slice(2));
const force = args.has('--force');
const onlyIdx = process.argv.indexOf('--only');
const only = onlyIdx > -1 ? process.argv[onlyIdx + 1] : null;
const endpoint = 'https://ark.cn-beijing.volces.com/api/v3/images/generations';
if (!KEY) {
  console.error('缺少 ARK_API_KEY（只通过本地环境变量传入）');
  process.exit(1);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await fs.mkdir(OUT, { recursive: true });

async function one(item) {
  const out = path.join(OUT, item.filename);
  if (!force) {
    try {
      if ((await fs.stat(out)).size > 20000) {
        console.log(`↷ 跳过 ${item.id}`);
        return;
      }
    } catch {}
  }
  const body = {
    model: REF_MODEL,
    prompt: item.prompt,
    size: '1920x1280',
    output_format: 'png',
    background: 'opaque',
    response_format: 'b64_json',
    watermark: false,
  };
  let last;
  for (let attempt = 1; attempt <= 3; attempt += 1) {
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${KEY}` },
        body: JSON.stringify(body),
      });
      const text = await res.text();
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${text.slice(0, 300)}`);
      const json = JSON.parse(text);
      const data = json.data?.[0];
      if (!data?.b64_json) throw new Error('no b64_json');
      const buf = Buffer.from(data.b64_json, 'base64');
      await fs.writeFile(out, buf);
      console.log(`✓ ${item.id} → ${path.relative(ROOT, out)} (${(buf.length / 1024).toFixed(0)} KB, ${data.size})`);
      return;
    } catch (e) {
      last = e;
      console.warn(`! ${item.id} attempt ${attempt}: ${e.message}`);
      if (attempt < 3) await sleep(2500 * attempt);
    }
  }
  throw last;
}

const items = only ? REF_IMAGES.filter((i) => i.id === only) : REF_IMAGES;
const queue = [...items];
const results = [];
async function worker() {
  while (queue.length) {
    const item = queue.shift();
    try {
      await one(item);
      results.push({ id: item.id, ok: true });
    } catch (e) {
      console.error(`✗ ${item.id}: ${e.message}`);
      results.push({ id: item.id, error: e.message });
    }
  }
}
await Promise.all(Array.from({ length: Math.min(2, queue.length) }, worker));
if (results.some((r) => r.error)) process.exitCode = 1;
