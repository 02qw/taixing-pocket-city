/**
 * 泰兴 · 掌心小城 — 电子明信片
 * 在浏览器本地把街区插画、文案与日期合成一张 1080 × 1350 的 PNG。
 */
const W = 1080;
const H = 1350;
const FONT = '"Inter", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif';
const POSTCARD_CAPTIONS = {
  yinxing: '把一整个秋天，夹进信封里。',
  huangqiao: '炉火通红，芝麻正香。',
  qinyun: '替我拉一首曲子，寄给远方。',
  jiangan: '江水很长，把距离缩短了。',
  wenmai: '戏台未散，故事还在继续。',
  yanhuo: '记得吃早饭，记得想家。',
  gensi: '有些话，值得一遍遍相信。',
};

const imageCache = new Map();
let noiseCanvas = null;

function loadImage(src) {
  if (imageCache.has(src)) return imageCache.get(src);
  const promise = new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error('image load failed'));
    img.src = src;
  });
  imageCache.set(src, promise);
  return promise;
}

function roundRect(ctx, x, y, w, h, r) {
  const radius = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + radius, y);
  ctx.arcTo(x + w, y, x + w, y + h, radius);
  ctx.arcTo(x + w, y + h, x, y + h, radius);
  ctx.arcTo(x, y + h, x, y, radius);
  ctx.arcTo(x, y, x + w, y, radius);
  ctx.closePath();
}

function tracked(ctx, text, x, y, spacing = 0, align = 'left') {
  const chars = [...text];
  const widths = chars.map((ch) => ctx.measureText(ch).width);
  const total = widths.reduce((a, b) => a + b, 0) + spacing * Math.max(0, chars.length - 1);
  let cx = align === 'right' ? x - total : align === 'center' ? x - total / 2 : x;
  for (let i = 0; i < chars.length; i += 1) {
    ctx.fillText(chars[i], cx, y);
    cx += widths[i] + spacing;
  }
  return total;
}

function drawGinkgo(ctx, x, y, scale, color, rotation = 0, alpha = 1) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rotation);
  ctx.scale(scale, scale);
  ctx.globalAlpha *= alpha;
  // fan
  ctx.beginPath();
  ctx.moveTo(0, 28);
  ctx.bezierCurveTo(-12, 14, -32, -2, -28, -20);
  ctx.bezierCurveTo(-16, -31, -4, -22, 0, -11);
  ctx.bezierCurveTo(4, -22, 16, -31, 28, -20);
  ctx.bezierCurveTo(32, -2, 12, 14, 0, 28);
  ctx.closePath();
  ctx.fillStyle = color;
  ctx.fill();
  // stem
  ctx.beginPath();
  ctx.moveTo(0, 27);
  ctx.quadraticCurveTo(2, 37, -2, 48);
  ctx.strokeStyle = color;
  ctx.lineWidth = 2.8;
  ctx.lineCap = 'round';
  ctx.stroke();
  // veins
  ctx.globalAlpha *= 0.34;
  ctx.lineWidth = 1.1;
  for (const angle of [-0.42, -0.2, 0.02, 0.22, 0.43]) {
    ctx.beginPath();
    ctx.moveTo(0, 24);
    ctx.lineTo(Math.sin(angle) * 32, 24 - Math.cos(angle) * 45);
    ctx.stroke();
  }
  ctx.restore();
}

function getNoisePattern(ctx) {
  if (!noiseCanvas) {
    noiseCanvas = document.createElement('canvas');
    noiseCanvas.width = 180;
    noiseCanvas.height = 180;
    const nctx = noiseCanvas.getContext('2d');
    const image = nctx.createImageData(180, 180);
    let seed = 20261217;
    const rnd = () => {
      seed = (seed * 16807) % 2147483647;
      return seed / 2147483647;
    };
    for (let i = 0; i < image.data.length; i += 4) {
      const v = rnd();
      image.data[i] = 40;
      image.data[i + 1] = 34;
      image.data[i + 2] = 24;
      image.data[i + 3] = v > 0.52 ? Math.floor(rnd() * 26) : 0;
    }
    nctx.putImageData(image, 0, 0);
  }
  return ctx.createPattern(noiseCanvas, 'repeat');
}

function wrapText(ctx, text, maxWidth, maxLines) {
  const chars = [...text];
  const lines = [];
  let current = '';
  const noStart = '，。；：、！？）》」』”’…·';
  for (let i = 0; i < chars.length; i += 1) {
    const ch = chars[i];
    const test = current + ch;
    if (ctx.measureText(test).width > maxWidth && current.length > 0) {
      if (noStart.includes(ch)) {
        current = test;
        continue;
      }
      lines.push(current);
      current = ch;
      if (lines.length === maxLines) break;
    } else {
      current = test;
    }
  }
  if (lines.length < maxLines && current) lines.push(current);
  if (lines.length === maxLines && current && lines[maxLines - 1] !== current) {
    // If there is remaining text, mark truncation on the final line.
    const joined = lines.join('');
    if (joined.length < chars.length) {
      let last = lines[maxLines - 1];
      while (last.length > 1 && ctx.measureText(`${last}…`).width > maxWidth) {
        last = last.slice(0, -1);
      }
      lines[maxLines - 1] = `${last}…`;
    }
  }
  return lines;
}

function formatDate() {
  try {
    return new Intl.DateTimeFormat('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      timeZone: 'Asia/Shanghai',
    }).format(new Date());
  } catch {
    return new Date().toISOString().slice(0, 10);
  }
}

export async function drawPostcard(canvas, district) {
  const ctx = canvas.getContext('2d');
  const art = await loadImage(district.image);
  const [washA, washB] = district.wash;
  const accent = district.accent;
  const ink = '#2a2219';

  ctx.save();
  ctx.clearRect(0, 0, W, H);

  // 1. paper wash
  const bg = ctx.createLinearGradient(0, 0, W * 0.85, H);
  bg.addColorStop(0, washA);
  bg.addColorStop(0.58, washA);
  bg.addColorStop(1, washB);
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // 2. warm light
  const glow = ctx.createRadialGradient(834, 164, 20, 834, 164, 720);
  glow.addColorStop(0, 'rgba(255,255,255,0.9)');
  glow.addColorStop(0.45, 'rgba(255,255,255,0.32)');
  glow.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, W, H);

  // very soft accent reflection at lower-left
  const lower = ctx.createRadialGradient(60, 1315, 10, 60, 1315, 520);
  lower.addColorStop(0, `${accent}24`);
  lower.addColorStop(1, `${accent}00`);
  ctx.fillStyle = lower;
  ctx.fillRect(0, 700, W, 650);

  // 3. grain
  ctx.globalAlpha = 0.5;
  ctx.fillStyle = getNoisePattern(ctx);
  ctx.fillRect(0, 0, W, H);
  ctx.globalAlpha = 1;

  // 4. thin inner frame
  roundRect(ctx, 36, 36, W - 72, H - 72, 44);
  ctx.strokeStyle = 'rgba(45, 35, 20, 0.13)';
  ctx.lineWidth = 1.6;
  ctx.stroke();

  // 5. watermark leaves
  drawGinkgo(ctx, 984, 326, 2.45, accent, 0.42, 0.11);
  drawGinkgo(ctx, 116, 1102, 1.62, accent, -0.56, 0.1);
  drawGinkgo(ctx, 1014, 1174, 0.95, accent, 0.85, 0.13);

  // 6. header
  drawGinkgo(ctx, 92, 88, 0.82, accent, -0.08, 1);
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = ink;
  ctx.font = `700 25px ${FONT}`;
  ctx.textAlign = 'left';
  ctx.fillText('泰兴 · 掌心小城', 128, 95);
  ctx.fillStyle = 'rgba(42,34,25,0.58)';
  ctx.font = `650 14px ${FONT}`;
  tracked(ctx, 'TAIXING  ·  JIANGSU', 1008, 94, 4.2, 'right');

  // 7. ghost index
  ctx.fillStyle = 'rgba(42,34,25,0.065)';
  ctx.font = `700 228px ${FONT}`;
  ctx.textAlign = 'right';
  ctx.fillText(district.index, 1018, 360);

  // 8. title block
  ctx.textAlign = 'left';
  ctx.fillStyle = accent;
  ctx.font = `650 19px ${FONT}`;
  tracked(ctx, `${district.index} / 07   ·   ${district.category}`, 72, 190, 2.2);

  ctx.fillStyle = ink;
  ctx.font = `700 116px ${FONT}`;
  ctx.fillText(district.name, 64, 306);

  ctx.fillStyle = 'rgba(42,34,25,0.82)';
  ctx.font = `600 33px ${FONT}`;
  ctx.fillText(district.tagline, 70, 362);

  // 9. glass shelf
  ctx.save();
  ctx.shadowColor = 'rgba(54, 38, 14, 0.13)';
  ctx.shadowBlur = 44;
  ctx.shadowOffsetY = 22;
  roundRect(ctx, 92, 396, 896, 660, 58);
  ctx.fillStyle = 'rgba(255,255,255,0.34)';
  ctx.fill();
  ctx.restore();
  roundRect(ctx, 92, 396, 896, 660, 58);
  ctx.strokeStyle = 'rgba(255,255,255,0.72)';
  ctx.lineWidth = 2;
  ctx.stroke();

  // 10. generated artwork (transparent, floating)
  const artH = 800;
  const artW = artH * (4 / 5);
  ctx.save();
  ctx.shadowColor = 'rgba(58, 40, 12, 0.26)';
  ctx.shadowBlur = 46;
  ctx.shadowOffsetY = 26;
  ctx.drawImage(art, (W - artW) / 2, 334, artW, artH);
  ctx.restore();

  // 11. credit inside shelf
  ctx.fillStyle = 'rgba(42,34,25,0.45)';
  ctx.font = `500 14px ${FONT}`;
  ctx.textAlign = 'left';
  tracked(ctx, 'AI 概念插画  ·  DOUBAO-SEEDREAM-5.5', 132, 1024, 1.4);

  // 12. caption and summary
  ctx.fillStyle = ink;
  ctx.font = `650 34px ${FONT}`;
  ctx.fillText(POSTCARD_CAPTIONS[district.id] || district.tagline, 72, 1136);

  ctx.fillStyle = 'rgba(42,34,25,0.68)';
  ctx.font = `400 22px ${FONT}`;
  const lines = wrapText(ctx, district.summary, 908, 2);
  lines.forEach((line, i) => {
    ctx.fillText(line, 72, 1182 + i * 35);
  });

  // 13. footer
  ctx.strokeStyle = 'rgba(42,34,25,0.15)';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(72, 1268);
  ctx.lineTo(1008, 1268);
  ctx.stroke();

  ctx.fillStyle = 'rgba(42,34,25,0.72)';
  ctx.font = `650 15px ${FONT}`;
  tracked(ctx, '江苏 · 泰兴  /  掌心小城', 72, 1306, 1.8);

  ctx.fillStyle = 'rgba(42,34,25,0.52)';
  ctx.font = `500 15px ${FONT}`;
  ctx.textAlign = 'right';
  ctx.fillText(formatDate(), 1008, 1306);
  ctx.textAlign = 'center';
  tracked(ctx, 'POSTCARD  № 2026', 540, 1306, 2.4, 'center');

  ctx.restore();
}

export async function downloadPostcard(canvas, district) {
  const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
  if (!blob) throw new Error('canvas export failed');
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `泰兴·掌心小城-${district.name}-明信片.png`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

export function copyTextFor(district) {
  return [
    `【泰兴 · 掌心小城】${district.index} ${district.name}`,
    district.tagline,
    '',
    district.summary,
    '',
    '—— 来自江苏泰兴的一张电子明信片',
  ].join('\n');
}
