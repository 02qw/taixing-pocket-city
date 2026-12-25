import { DISTRICTS, IMAGES, PROMPT_EXAMPLES, SOURCES } from './content.js';
import { IMAGE_MODEL, IMAGES as PROMPT_IMAGES, STYLE_SYSTEM } from '../scripts/image-prompts.mjs';
import blenderCity from './assets/notes/blender-city.webp';
import refHero from './assets/notes/ref-hero.webp';
import refAssets from './assets/notes/ref-assets.webp';
import refModules from './assets/notes/ref-modules.webp';
import interiorBoard from './assets/interior/qinyun-board.webp';
import interiorHero from './assets/interior/qinyun-hero.webp';
import interiorGate from './assets/interior/qinyun-gate.webp';

const esc = (value) =>
  String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');

export function notesHTML() {
  const method = [
    {
      title: '先说「不要什么」',
      text: '不要旅游宣传册，不要国潮拼贴，不要赛博朋克。负向约束能迅速把 AI 从平均值里拉出来。',
    },
    {
      title: '把形容词变成参数',
      text: '「高级感」是无效的；奶油白陶瓷、45° 等距、柔和晨光、低饱和、透明背景，才是可执行的。',
    },
    {
      title: '先让 AI 提方案',
      text: '先要 3 种叙事方案和验收标准，再收敛到「七处街区 + 一张可寄出的明信片」。',
    },
    {
      title: '事实要带出处',
      text: '涉及家乡的数字与年份，必须向 AI 要来源；查不到就说查不到，不用「听起来很对」补全。',
    },
    {
      title: '把惊艳拆成动作',
      text: '相机聚焦、街区抬升、图像揭示、水面着色器、信息面板——每个都能单独验收。',
    },
    {
      title: '切换成评审身份',
      text: '让 AI 用设计评审而非创作者的口吻，按桌面与手机截图逐项挑错，再决定改什么。',
    },
  ];

  const promptCards = PROMPT_EXAMPLES.map(
    (item) => `
      <div class="prompt-card">
        <div class="prompt-head">
          <span class="prompt-stage">${esc(item.stage)}</span>
          <h3>${esc(item.title)}</h3>
        </div>
        <p class="prompt-quote">“${esc(item.quote)}”</p>
        <p class="prompt-insight"><b>当时学到：</b>${esc(item.insight)}</p>
      </div>`,
  ).join('');

  const artTiles = [
    ...DISTRICTS.map(
      (d) => `
      <figure class="art-tile">
        <img src="${d.image}" alt="${esc(d.alt)}" loading="lazy" draggable="false">
        <figcaption>${esc(d.index)} · ${esc(d.name)}</figcaption>
      </figure>`,
    ),
    `<figure class="art-tile">
        <img src="${IMAGES.mascotWave}" alt="银杏叶精灵银小杏" loading="lazy" draggable="false">
        <figcaption>银小杏 · 向导</figcaption>
      </figure>`,
  ].join('');

  const districtPromptDetails = PROMPT_IMAGES.filter((item) => item.district)
    .map(
      (item) => `
      <details class="art-prompt">
        <summary>${esc(item.label)} · 定稿提示词</summary>
        <pre>${esc(item.prompt)}</pre>
      </details>`,
    )
    .join('');

  const mascotPrompt = PROMPT_IMAGES.find((item) => item.id === 'mascot-wave');
  const mascotRef = PROMPT_IMAGES.find((item) => item.id === 'mascot-letter');

  const sourceRows = [
    {
      fact: '置县与城市名片',
      detail: '南唐昇元元年置县，一千多年历史；「教育之乡」「银杏之乡」「建筑之乡」「提琴之乡」「减速机之乡」；面积 1172 km²。',
      source: '泰兴市人民政府《泰兴概况》',
      url: SOURCES[0].url,
    },
    {
      fact: '宣堡古银杏',
      detail: '银杏村 9 处古银杏群落；2 株千年、108 株五百年以上、140 株三百年以上、510 株百年以上；「聚仙峰」主干高约 17.3 米。',
      source: '泰州市住建局《千年古村 银杏飘香》',
      url: SOURCES[1].url,
    },
    {
      fact: '常泰长江大桥',
      detail: '2025 年 9 月 9 日通车；主跨 1208 米；跨江段全长 10.03 公里；常泰通行约 20 分钟。',
      source: '泰州市人民政府《常泰长江大桥正式通车》',
      url: SOURCES[2].url,
    },
    {
      fact: '黄桥提琴',
      detail: '220 余家乐器企业、年产提琴 100 万只；占全国 70% 以上、全球约 30%；「东方克雷莫纳」。',
      source: '泰兴市人民政府《黄桥镇：从乐器之都走向爱乐之城》（2026-06）',
      url: SOURCES[4].url,
    },
    {
      fact: '黄桥古镇与烧饼',
      detail: '北宋元丰年间建镇；2000 余间明清建筑、24 条古街巷；1940 年 12 家磨坊、63 家烧饼店；八道工序、地理标志证明商标。',
      source: '央广网《听黄桥故事，品黄桥烧饼》（2025-07）',
      url: SOURCES[5].url,
    },
    {
      fact: '非遗与文脉',
      detail: '泰兴花鼓为国家级非遗（2021 年入选）；杖头木偶戏为省级非遗；泰兴非遗馆展示 71 项非遗。',
      source: '中国江苏网《江苏泰兴：文化「兴」生代 非遗有新人》',
      url: SOURCES[6].url,
    },
    {
      fact: '杨根思',
      detail: '1922 年出生，1944 年参加新四军；1950 年 11 月长津湖小高岭战斗牺牲；1952 年被追授「特级英雄」；「三个不相信」。',
      source: '泰州市人民政府《杨根思烈士陵园》、新华日报',
      url: SOURCES[7].url,
    },
  ]
    .map(
      (row) => `
      <tr>
        <td>${esc(row.fact)}</td>
        <td>${esc(row.detail)}</td>
        <td><a href="${esc(row.url)}" target="_blank" rel="noopener noreferrer">${esc(row.source)}</a></td>
      </tr>`,
    )
    .join('');

  return `
    <section class="notes-hero">
      <p class="notes-kicker">PROCESS NOTES / 2026</p>
      <h1>我如何向 AI 提问，<br>才得到这座小城。</h1>
      <p>这不是一份「AI 工具清单」，而是一次和机器打交道的完整记录：怎样把「宣传家乡」这种大命题，拆成 AI 能执行、我能验收的小任务；怎样让一组图片、一座 3D 城市和一张明信片，长成同一种气质。</p>
      <div class="notes-tags">
        <span class="notes-tag">目标先行</span>
        <span class="notes-tag">约束即审美</span>
        <span class="notes-tag">事实可追溯</span>
        <span class="notes-tag">逐项验收</span>
        <span class="notes-tag">关键信息不入库</span>
      </div>
    </section>

    <section class="notes-section">
      <h2><span>01 / METHOD</span>和机器说话的六条原则</h2>
      <p>AI 不会读心，但它非常擅长在约束中工作。提问的本质，是把脑海里的「感觉」翻译成它可以处理的条件，再给自己留一套验收标准。</p>
      <div class="method-grid">
        ${method
          .map(
            (m) => `<div class="method-card"><b>${esc(m.title)}</b><p>${esc(m.text)}</p></div>`,
          )
          .join('')}
      </div>
    </section>

    <section class="notes-section">
      <h2><span>02 / DIALOGUE</span>六个关键提问</h2>
      <p>下面是这次创作中真正起作用的六轮提问（经过整理，保留原意）。每一轮都只解决一件事：方向、结构、事实、图像、实现、验收。</p>
      <div class="prompt-list">${promptCards}</div>
    </section>

    <section class="notes-section">
      <h2><span>03 / IMAGE</span>把审美写成参数</h2>
      <p>七张街区插画全部由 Doubao-Seedream-5.5 生成（Model ID：${esc(IMAGE_MODEL)}）。固定一套系统，而不是每张都重新描述「高级感」：</p>
      <pre class="prompt-quote" style="white-space:pre-wrap;border-radius:0 12px 12px 0">${esc(STYLE_SYSTEM)}</pre>
      <div class="art-strip">${artTiles}</div>
      <div class="art-prompt-list">${districtPromptDetails}</div>
      <details class="art-prompt" style="margin-top:10px">
        <summary>银小杏 · 角色生成与一致性</summary>
        <pre>${esc(mascotPrompt.prompt)}</pre>
        <pre>${esc(mascotRef.referenceNote || '')}${'\n'}${esc(mascotRef.prompt)}</pre>
      </details>
      <p class="notes-insight" style="margin-top:14px;font-size:11.5px;line-height:1.75;color:#7b7b80">每次请求均使用 4:5 竖幅（角色为 1:1）、PNG、<code>background: transparent</code>、<code>watermark: false</code>，图片以 base64 直接保存到本地。API Key 只在生成时通过环境变量注入，不写入源码、不进入产品文件；它是仅供本地生成使用的凭据，请妥善保管，不要随成品一起分发。</p>
    </section>

    <section class="notes-section">
      <h2><span>04 / FACT-CHECK</span>让每一个数字都有出处</h2>
      <p>AI 查找资料很快，但也会把不同年份、不同口径混在一起。我的做法是：要求给出来源；对同一指标优先采用最新官方口径；把「年份」和「范围」写进文案。例如黄桥提琴产业采用 2026 年 6 月泰兴市融媒体中心的数据（全球约 30%）而非 2024 年的旧口径。</p>
      <table class="notes-table">
        <thead><tr><th>内容</th><th>采用的说法</th><th>核对来源</th></tr></thead>
        <tbody>${sourceRows}</tbody>
      </table>
      <p style="margin-top:14px;font-size:11px;line-height:1.7;color:#959599">完整来源清单（${SOURCES.length} 项）与链接见随附 PDF 文档。所有数据为创作时点（2026 年 12 月）核对结果；出行前请以官方最新发布为准。</p>
    </section>

    <section class="notes-section">
      <h2><span>05 / BUILD</span>从提示词到可运行的作品</h2>
      <p>技术实现同样由提问推动：先用 Blender 把等距九宫格、七处街区、中央银杏广场与一条江建成真实几何，导出 glTF 2.0（GLB），再交给 Three.js 加载、交互与添加动态层。</p>
      <div class="method-grid">
        <div class="method-card"><b>一座可旋转的小城</b><p>静态城市由 Blender MCP 建模并导出为 GLB（约 20.8 万三角面）；Three.js 用 GLTFLoader 加载，等距正交相机、拖动旋转、滚轮/双指缩放、街区点击聚焦。</p></div>
        <div class="method-card"><b>四个着色器</b><p>背景是带颗粒与双色柔光的 GLSL 渐变；江面用世界坐标驱动的波纹高光；图像浮卡用「自下而上揭示 + 细扫描线」把生成图接入 3D 场景；软影贴着底板。</p></div>
        <div class="method-card"><b>一张可带走的明信片</b><p>Canvas 本地合成 1080 × 1350 的电子明信片，当前街区插画、文案与日期自动排版，可保存、可复制文案，不上传任何数据。</p></div>
      </div>
      <p style="margin-top:14px">整个作品最终被打包成一个 HTML 文件：无外部请求、无需安装任何依赖、离线双击即可打开。双击小城可回到初始视角；按 Esc 关闭面板与弹窗；开启「声音」后会有合成的江风与五声音阶拨弦。</p>
    </section>

    <section class="notes-section">
      <h2><span>06 / BLENDER MCP</span>先测试工具，再让城市成为真的</h2>
      <p>图像只能当城市的「记忆层」，城市本身需要真实几何。我先测试本地 Blender MCP：初始没有 addon、9876 端口也未监听；安装 mcp-for-blender 2.6.7 与 Blender 5.2 addon，写一个 stdio 客户端，验证 get_scene_info 与 execute_blender_code 之后，才开始建模。</p>
      <div class="method-grid">
        <div class="method-card"><b>先测试</b><p>没有工具就先安装、连通与验证；不假设它可用，也不在它不可用时硬往下做。最终通过 MCP 执行建城脚本约 87 秒。</p></div>
        <div class="method-card"><b>先参考</b><p>先用 Doubao-Seedream-5.5 生成 3 张建模参考：主视觉、资产分解、材质与模块，确定「粉墙黛瓦、起翘屋面、青瓷水、银杏金」。</p></div>
        <div class="method-card"><b>再建模</b><p>约 2,500 行 Blender 脚本交给 MCP 执行，生成 7 个街区、中央广场、公园与江面，并导出 glTF 2.0（GLB，约 4.99 MB）。</p></div>
      </div>
      <figure class="blender-build">
        <img src="${blenderCity}" alt="Blender 建模的泰兴掌心小城" loading="lazy" draggable="false">
        <figcaption><span><b>Blender 5.2 · EEVEE 预览</b>　208,128 三角面 / 51 种材质 / 58 个节点</span><span>glTF 2.0 → Three.js</span></figcaption>
      </figure>
      <div class="blender-refs">
        <figure><img src="${refHero}" alt="Seedream 建模参考：主视觉设定" loading="lazy" draggable="false"><figcaption>参考 01 · 主视觉设定</figcaption></figure>
        <figure><img src="${refAssets}" alt="Seedream 建模参考：资产分解板" loading="lazy" draggable="false"><figcaption>参考 02 · 资产分解板</figcaption></figure>
        <figure><img src="${refModules}" alt="Seedream 建模参考：材质与模块" loading="lazy" draggable="false"><figcaption>参考 03 · 材质与模块</figcaption></figure>
      </div>
      <p class="notes-insight" style="margin-top:14px;font-size:11.5px;line-height:1.75;color:#7b7b80">GLB 是标准 glTF 2.0 资产：Three.js 的 WebGLRenderer 可以直接加载，也可被 WebGPURenderer 等 WebGPU 引擎读取。主城市当前使用 WebGL 2 渲染；新加的琴韵坊内景则优先使用 WebGPURenderer（缺少 WebGPU 时回退 WebGL 2）。Seedream 的 API Key 只在本地生成时通过环境变量读取，不写入源码、素材、文档或产品。</p>
    </section>

    <section class="notes-section">
      <h2><span>07 / ENTER</span>让第二下点击，走进街区</h2>
      <p>新增的「走进街区」不是再画一张海报：第一次点击街区是聚焦与信息卡，第二次点击（或点信息卡里的「走进街区」）才进入加载页，随后看到 Blender 建出的街景与当地特色产物。第一处是琴韵坊（黄桥提琴）；同一套工序随后复用到银杏里、黄桥镇、江岸、文脉巷、烟火集、根思里，七处现在都能走进去。</p>
      <div class="method-grid">
        <div class="method-card"><b>建模需要体块，不是氛围</b><p>生图前先限定严格正交等距 / 平行投影、中央偏右工坊、前方提琴、左侧提琴湖、右侧木棚与底部六个材质球；禁止文字与人物。这样一张图可以被拆成 496 个 Blender 网格，再合并为静态场景与可替换水面。</p></div>
        <div class="method-card"><b>着色需要参数，不是滤镜</b><p>同一张图固定了左上晨光、柔和长阴影、暖窗与灯笼自发光、琥珀清漆高光、青瓷水面涟漪与尘埃光束。实现时分别落到方向光 / 阴影、三种自发光材质、TSL 水面节点与 Bloom 后处理。</p></div>
        <div class="method-card"><b>省 Token：一街只生一张</b><p>每个街区用 1 张 1536×1024 制作参考板完成建模 + 着色两份任务；一次生成（408 字符提示词、6,144 output tokens），不生成海报、不生成多变体，也不重新生成既有插画。其余六处沿用同样标准，各生成一张。</p></div>
      </div>
      <figure class="blender-build">
        <img src="${interiorBoard}" alt="琴韵坊进入街区制作参考板：正交等距工坊与六个材质球" loading="lazy" draggable="false">
        <figcaption><span><b>制作参考板</b>　严格正交等距 · 建模体块 + 材质球 + 光照/水面 / 自发光提示</span><span>Seedream 5.5 · 1 次生成</span></figcaption>
      </figure>
      <div class="blender-refs" style="grid-template-columns: repeat(2, minmax(0, 1fr));">
        <figure><img src="${interiorHero}" alt="WebGPU / TSL 渲染的琴韵坊内景" loading="lazy" draggable="false"><figcaption>Blender 内景 · WebGPU / TSL：天空渐变、阴影、Bloom 与 TSL 水面</figcaption></figure>
        <figure><img src="${interiorGate}" alt="琴韵坊内景中的月洞门与提琴湖" loading="lazy" draggable="false"><figcaption>月洞门、提琴湖与小桥：3D 拾取热点和 TSL 涟漪</figcaption></figure>
      </div>
      <p class="notes-insight" style="margin-top:14px;font-size:11.5px;line-height:1.75;color:#7b7b80">七处内景都优先使用 <b>WebGPURenderer</b> 与 TSL 节点（本机 Chromium 为 WebGPU 后端）；缺少 WebGPU 时回退到 WebGL 2，同一套 TSL 节点继续工作。加载阶段只加载本地 GLB 与着色器，不调用图像 API；Seedream API Key 只在本地生成参考图时通过环境变量读取。自动走查共 203 项：72 项基线 + 28 项琴韵坊内景 + 103 项六街区内景，全部通过。</p>
    </section>

    <div class="notes-cta">
      <div>
        <h3>完整版：《我如何向 AI 提问》</h3>
        <p>包含全部对话原文、提示词迭代、图像实验、设计说明与来源清单。</p>
      </div>
      <a class="btn" href="./AI提问与创作手记.pdf" target="_blank" rel="noopener">打开创作手记 PDF →</a>
    </div>

    <p class="notes-foot">泰兴 · 掌心小城 ｜ 电子文创 · 2026 ｜ 图像：Doubao-Seedream-5.5 ｜ 建模：Blender 5.2 + MCP ｜ 渲染：Three.js + TSL / WebGPU（WebGL 2 回退） + 原生 HTML/CSS/JS<br>安全说明：生成接口的 API Key 仅通过本地环境变量使用，未存储在源码、构建产物或本页面中。</p>
  `;
}
