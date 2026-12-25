/**
 * 生成其余六个街区的「进入街区」制作参考板。
 *
 * 安全：API Key 只从当前终端环境变量 ARK_API_KEY 读取；
 * 不打印请求头，不把 Key 写入任何文件或日志。
 *
 * 用法：
 *   $env:ARK_API_KEY = "<本地方舟 API Key>"
 *   node scripts/generate-district-interiors.mjs
 *   node scripts/generate-district-interiors.mjs --only yinxing --force
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { INTERIOR_MODEL, DISTRICT_INTERIOR_BOARDS } from './district-interior-prompts.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const outDir = path.join(root, 'docs', 'assets', 'interior');
const apiKey = process.env.ARK_API_KEY;
const force = process.argv.includes('--force');
const onlyArg = process.argv.findIndex((a) => a === '--only');
const only = onlyArg >= 0 ? process.argv[onlyArg + 1] : null;
const endpoint = 'https://ark.cn-beijing.volces.com/api/v3/images/generations';

if (!apiKey) {
  console.error('缺少 ARK_API_KEY。请先在当前终端设置环境变量，再运行；不要把 Key 写进任何文件。');
  process.exit(1);
}

await fs.mkdir(outDir, { recursive: true });
const boards = DISTRICT_INTERIOR_BOARDS.filter((b) => !only || b.id === only);

for (const board of boards) {
  const outPath = path.join(outDir, board.filename);
  const metaPath = path.join(outDir, `${board.id}-board.meta.json`);
  if (!force) {
    try {
      const stat = await fs.stat(outPath);
      if (stat.size > 20000) {
        console.log(`↷ ${board.id} 已存在（${(stat.size / 1024).toFixed(0)} KB）；加 --force 可覆盖`);
        continue;
      }
    } catch {
      /* first run */
    }
  }

  const body = {
    model: INTERIOR_MODEL,
    prompt: board.prompt,
    size: '1536x1024',
    output_format: 'png',
    background: 'opaque',
    response_format: 'b64_json',
    watermark: false,
  };

  const started = Date.now();
  let result = null;
  let lastError = null;
  for (let attempt = 1; attempt <= 3; attempt += 1) {
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 240000);
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${apiKey}` },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      clearTimeout(timer);
      const text = await res.text();
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${text.slice(0, 600)}`);
      const json = JSON.parse(text);
      const data = json.data?.[0];
      if (!data?.b64_json) throw new Error(`响应中没有 b64_json: ${text.slice(0, 300)}`);
      const buf = Buffer.from(data.b64_json, 'base64');
      await fs.writeFile(outPath, buf);
      const seconds = ((Date.now() - started) / 1000).toFixed(1);
      const meta = {
        id: board.id,
        label: board.label,
        model: json.model || INTERIOR_MODEL,
        requestedSize: '1536x1024',
        returnedSize: data.size || '1536x1024',
        outputFormat: data.output_format || body.output_format,
        background: data.background || body.background,
        promptChars: board.prompt.length,
        generatedAt: new Date().toISOString(),
        seconds: Number(seconds),
        bytes: buf.length,
        usage: json.usage || null,
        note: '单张制作参考板；同一张图同时指导 Blender 建模与 WebGPU/TSL 着色器；不做变体、不额外生成材质板，以控制生图 token。',
      };
      await fs.writeFile(metaPath, `${JSON.stringify(meta, null, 2)}\n`, 'utf8');
      result = { ...meta, metaPath };
      console.log(`✓ ${board.id} → ${path.relative(root, outPath)}（${(buf.length / 1024).toFixed(0)} KB，${meta.returnedSize}，${seconds}s，prompt ${meta.promptChars} 字符）`);
      console.log(`  usage: ${JSON.stringify(meta.usage)}`);
      break;
    } catch (error) {
      lastError = error;
      console.warn(`! ${board.id} 第 ${attempt} 次失败：${String(error.message).slice(0, 240)}`);
      if (attempt < 3) await new Promise((resolve) => setTimeout(resolve, attempt * 2500));
    }
  }
  if (!result) {
    console.error(`✗ ${board.id} 生成失败：${String(lastError?.message).slice(0, 300)}`);
    process.exitCode = 1;
  }
}
