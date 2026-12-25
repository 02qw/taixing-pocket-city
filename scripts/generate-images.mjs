/**
 * 用 Doubao-Seedream-5.5 生成「泰兴 · 掌心小城」的原创图像资产。
 *
 * 用法（PowerShell）：
 *   $env:ARK_API_KEY = "<你的方舟 API Key>"; npm run generate
 *   node scripts/generate-images.mjs --force        # 覆盖已存在的图
 *   node scripts/generate-images.mjs --only yinxing # 只生成一张
 *
 * 安全约定：
 *   - API Key 只从环境变量 ARK_API_KEY 读取；
 *   - 不在代码、输出目录、manifest 或任何产品文件中保存 Key；
 *   - 生成请求使用 b64_json，图片直接写入 assets-src/raw/，不依赖临时 URL。
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { IMAGE_MODEL, IMAGES } from './image-prompts.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const outDir = path.join(root, 'assets-src', 'raw');
const apiKey = process.env.ARK_API_KEY;
const args = new Set(process.argv.slice(2));
const force = args.has('--force');
const onlyIndex = process.argv.indexOf('--only');
const only = onlyIndex > -1 ? process.argv[onlyIndex + 1] : null;
const endpoint = 'https://ark.cn-beijing.volces.com/api/v3/images/generations';

if (!apiKey) {
  console.error('缺少 ARK_API_KEY。请先在当前终端设置环境变量，再运行；不要把 Key 写进任何文件。');
  process.exit(1);
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function generateOne(item) {
  const outPath = path.join(outDir, item.filename);
  if (!force) {
    try {
      const stat = await fs.stat(outPath);
      if (stat.size > 10000) {
        console.log(`↷ 跳过 ${item.id}（已存在 ${(stat.size / 1024).toFixed(0)} KB）`);
        return { skipped: true, id: item.id };
      }
    } catch {
      /* not exists */
    }
  }

  const body = {
    model: IMAGE_MODEL,
    prompt: item.prompt,
    size: item.size,
    output_format: 'png',
    background: 'transparent',
    response_format: 'b64_json',
    watermark: false,
  };
  if (item.reference) {
    const refPath = path.join(outDir, item.reference);
    const refBytes = await fs.readFile(refPath);
    const ext = path.extname(item.reference).slice(1).toLowerCase();
    body.image = `data:image/${ext === 'jpg' ? 'jpeg' : ext};base64,${refBytes.toString('base64')}`;
  }

  const started = Date.now();
  let lastError;
  for (let attempt = 1; attempt <= 3; attempt += 1) {
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 240000);
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      clearTimeout(timer);
      const text = await res.text();
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}: ${text.slice(0, 500)}`);
      }
      const json = JSON.parse(text);
      const data = json.data?.[0];
      if (!data?.b64_json) {
        throw new Error(`响应中没有 b64_json: ${text.slice(0, 300)}`);
      }
      const buf = Buffer.from(data.b64_json, 'base64');
      await fs.writeFile(outPath, buf);
      const seconds = ((Date.now() - started) / 1000).toFixed(1);
      console.log(
        `✓ ${item.id} → ${path.relative(root, outPath)} (${(buf.length / 1024).toFixed(0)} KB, ${data.size || item.size}, ${data.background || 'n/a'}, ${seconds}s)`,
      );
      return {
        id: item.id,
        size: data.size,
        background: data.background,
        output_format: data.output_format,
        usage: json.usage,
        seconds: Number(seconds),
        model: json.model,
      };
    } catch (error) {
      lastError = error;
      console.warn(`! ${item.id} 第 ${attempt} 次失败：${error.message}`);
      if (attempt < 3) await sleep(2000 * attempt);
    }
  }
  throw lastError;
}

await fs.mkdir(outDir, { recursive: true });
const items = only ? IMAGES.filter((item) => item.id === only) : IMAGES;
if (!items.length) {
  console.error(`没有找到图像：${only}`);
  process.exit(1);
}

const manifestPath = path.join(outDir, 'manifest.json');
let manifest = { model: IMAGE_MODEL, generatedAt: null, results: [] };
try {
  manifest = JSON.parse(await fs.readFile(manifestPath, 'utf8'));
} catch {
  /* first run */
}

const results = [];
const queue = [...items];
const concurrency = 2;
async function worker() {
  while (queue.length) {
    const item = queue.shift();
    try {
      const result = await generateOne(item);
      results.push({ ...result, label: item.label, filename: item.filename });
    } catch (error) {
      console.error(`✗ ${item.id} 最终失败：${error.message}`);
      results.push({ id: item.id, error: error.message, label: item.label, filename: item.filename });
    }
  }
}

await Promise.all(Array.from({ length: Math.min(concurrency, queue.length) }, worker));

for (const result of results) {
  const prev = manifest.results.findIndex((entry) => entry.id === result.id);
  if (prev >= 0) manifest.results[prev] = result;
  else manifest.results.push(result);
}
manifest.model = IMAGE_MODEL;
manifest.generatedAt = new Date().toISOString();
await fs.writeFile(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`, 'utf8');
const failed = results.filter((result) => result.error);
if (failed.length) {
  console.error(`有 ${failed.length} 张生成失败：${failed.map((f) => f.id).join(', ')}`);
  process.exitCode = 1;
} else {
  console.log('全部图像任务完成。');
}
