# 泰兴 · 掌心小城

> 一个宣传家乡江苏泰兴的电子文创。  
> 一座可旋转、可放大、可聆听、可寄出的等距 3D 小城；一次关于「如何向 AI 提问」的完整实践。

![首页](./docs/assets/screens/01-overview.png)

---

## 一键打开

**双击 `泰兴·掌心小城.html`（或 `index.html`，两者内容完全相同）。**

- 单文件 HTML，约 27 MB；GLB 资产、图片、字体、着色器与脚本全部内联；
- 不联网、不需要服务器、不需要安装任何依赖；
- 支持现代 Chrome / Edge / Safari / Firefox（需 WebGL 2；七处内景优先 WebGPU，不支持时回退 WebGL 2）。

## 交付物

| 交付物 | 文件 | 说明 |
| --- | --- | --- |
| 电子文创最终产品 | `泰兴·掌心小城.html` / `index.html` | 单文件离线网页 |
| 产品说明文档（Word） | `泰兴·掌心小城_产品说明文档.docx` / `.pdf` | 12 页：产品是什么、消费人群、怎么交互、哪个 AI 生成、静态图片、动态图片（Word 内嵌 2 段真实页 GIF；PDF 为静态预览） |
| 提问聊天文档（设计版） | `AI提问与创作手记.pdf` | 19 页，含对话实录、图像实验、Blender MCP 资产升级、七个进入街区、技术说明、验收与来源 |
| 提问聊天文档（可编辑） | `AI提问对话记录.md` | 对话原文/整理稿 + 提示词 + Blender MCP 记录 + 来源 |
| 项目说明 | `README.md` | 本文件 |
| 主城 3D 资产 | `src/assets/taixing-city.glb` | glTF 2.0 二进制；Blender 5.2 建模，本地 Blender MCP 导出；208,128 三角面 |
| 内景 3D 资产（七个街区） | `src/assets/*-interior.glb` | 琴韵坊 + 其余六街区「走进街区」内景；全部由 Blender MCP 导出 |
| 内景制作参考 | `docs/assets/interior/` | 7 张 1536×1024 Seedream 制作参考板、Blender 预览、制作规格与用量记录 |
| 建模源码 | `scripts/blender/` | 建模辅助库、七个街区、中央广场与公园、导出、渲染与 MCP 客户端 |
| 建模工程 | `scripts/blender/taixing-city.blend`、七个 `*-interior.blend` | 可继续编辑的 Blender 源文件 |
| 建模参考图 | `docs/assets/refs/` | 3 张 Doubao-Seedream-5.5 生成的 1920×1280 美术参考 |
| 源码 | `src/` | 界面、Three.js 场景、着色器、样式、入口 |
| 原始素材 | `assets-src/raw/` | Seedream 生成的原始透明 PNG |
| 成品图 / 文档图 | `src/assets/`、`docs/assets/` | 优化后的 WebP、PNG、GLB、截图与 Blender 渲染 |
| 脚本 | `scripts/` | 生图、优化、字体子集、Blender 建模、构建、截图、自动 QA |

## 怎么玩

- **拖动**：旋转视角（限制在克制的角度内）；
- **滚轮 / 双指**：缩放；
- **点击街区、浮签或底部导航**：聚焦街区，右侧滑动信息面板（手机为底部抽屉）；
- **再次点击已选中的街区，或点击信息卡里的「走进街区」**：进入该街区的内景（七个街区都可以走进；加载页、当地特色产物与交互各不相同）；
- **双击 / 点「全景」**：回到初始视角；
- **← / →**：切换街区；**Esc**：关闭面板或弹窗；
- **顶栏**：切换日 / 暮主题、开启合成环境声音、打开「创作手记」面板；
- **「寄出明信片」**：在本地合成一张 1080 × 1350 的 PNG，可保存、可复制文案（不上传）。

## 作品里有什么

- **七处街区**：银杏里、黄桥镇、琴韵坊、江岸、文脉巷、烟火集、根思里。
- **一座 3 × 3 城市**：七处街区围绕中央银杏广场，东南角江畔公园，南侧长江、斜拉桥、灯塔与渡船。
- **Blender 原生资产**：整座城市由 Blender 5.2 建模，通过本地 **Blender MCP** 执行脚本并导出 `glTF 2.0 (GLB)`；约 **208,128 个三角面、58 个节点、44 个网格、51 种材质**。粉墙黛瓦、起翘屋面、六角亭、提琴湖、石拱桥、斜拉桥、红幕戏台、市集、纪念碑与红绸、银杏与松柏都是真实几何体。
- **GLB 与网页的分工**：静态城市来自 GLB；江水、运河、池、提琴湖与中央水环在加载后替换为自写 GLSL 水面；船只、蒸汽与落叶由 JS 驱动；`WindowWarm` / `LanternWarm` / `LampGlow` 三种 Blender 材质在日暮切换时统一调自发光。
- **图像与着色器结合**：七张 Doubao-Seedream-5.5 生成的 4:5 透明小岛，既做面板插画与明信片，也作为选中街区上方的发光浮卡，用 GLSL 自下而上揭示。
- **建模参考图**：另外 3 张 Seedream 5.5 生成的建模设定图（主视觉、资产分解、材质模块）先确定造型与配色，再进入 Blender 建模。
- **走进街区（七个街区）**：第一次点击街区是聚焦 + 右侧信息卡；再次点击同一街区（或点信息卡里的「走进街区」）会进入加载页，然后展示 Blender 建模的街景与当地特色产物。琴韵坊是**黄桥提琴**，其余六处分别是**银杏茶 · 白果、黄桥烧饼、江沙蟹、泰兴杖头木偶、宣堡小馄饨、根思新米**。每个街区有三个可点击热点，共用一个可环视 / 缩放的内景引擎，并支持手机触控与 Esc 两层返回。
- **WebGPU 内景**：主城仍使用 WebGL 2；七处内景共用 `WebGPURenderer` 与 TSL 节点（天空渐变、阴影、Bloom 后处理，部分场景带 TSL 水面与涟漪 uniform），没有 WebGPU 时自动回退 WebGL 2，同一套 TSL 节点继续工作。加载页只加载本地 GLB 与着色器，**运行时不调用图像 API**。
- **原创角色「银小杏」**：一枚银杏叶精灵，向导、明信片与品牌标识。
- **四支自写 GLSL**：背景（渐变 + 柔光 + 颗粒）、江面（世界坐标波纹 + 高光）、浮卡（扫描揭示 + 珠光）、软影；三套主视觉之外还有一支软影着色器。
- **日 / 暮主题**：光照、水色、窗灯、灯笼、灯罩、背景与 UI 一起过渡。
- **203 项自动走查**：72 项基线 + 28 项琴韵坊内景 + 103 项六街区内景全部通过。

## Blender MCP 资产管线（本轮升级）

### 先测试，再使用

初始环境里没有 Blender MCP 工具、没有 Blender addon，`9876` 端口也未监听。本次实际完成了：

1. 确认本机安装 **Blender 5.2.0 LTS**；
2. `pip install mcp-for-blender` 安装 **mcp-for-blender 2.6.7**（旧名 blender-mcp）；
3. `mcp-for-blender install-addon` 安装 Blender addon 到 Blender 5.2 用户目录；
4. 用 `scripts/blender/mcp_start.py` 启动 Blender GUI 并自动启用 addon / MCP server，监听 `127.0.0.1:9876`；
5. 写 `scripts/blender/mcp_call.py`（Python MCP SDK → stdio server `mcp-for-blender`），验证：
   - `get_scene_info` 返回场景信息；
   - `execute_blender_code` 返回“Code executed successfully”；
6. 之后所有建模与导出都优先走 Blender MCP：`mcp_call.py --code-file scripts/blender/build_city.py`。最终建城约 **87 秒**，导出 `src/assets/taixing-city.glb`（约 **4.99 MB**）并保存 `scripts/blender/taixing-city.blend`。

> MCP 进程当前若未启动，用：
> ```powershell
> Start-Process -FilePath 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -ArgumentList '--python','C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI\scripts\blender\mcp_start.py'
> ```
> 启动后日志在 `scripts/blender/mcp_start.log`，端口为 `127.0.0.1:9876`。

> 完整测试与构建记录见 [`docs/assets/blender/mcp-verification.txt`](./docs/assets/blender/mcp-verification.txt)。

### 建模美术参考

用 **Doubao-Seedream-5.5** 生成 3 张不透明参考图（1920×1280，由 `scripts/generate-references.mjs` 生成，提示词在 `scripts/modeling-reference-prompts.mjs`）：

| 文件 | 内容 |
| --- | --- |
| `docs/assets/refs/ref-01-hero.png` | 主视觉设定：微缩城市与七街区的整体气质 |
| `docs/assets/refs/ref-02-assets.png` | 资产分解板：亭、院落、灯塔桥、戏台、市集、纪念碑、银杏等单体 |
| `docs/assets/refs/ref-03-modules.png` | 材质与模块：陶瓷底座、银杏亭、石拱桥、提琴工坊、红幕戏台、灯塔桥、蒸笼烧饼、红绸纪念碑 |

这些参考只用于确定“粉墙黛瓦、起翘屋面、青瓷水、银杏金、朱砂红”的造型与配色，不直接作为贴图进入 3D 场景。

### Blender 脚本

| 文件 | 作用 |
| --- | --- |
| `scripts/blender/tx_helpers.py` | 材质、圆角盒、管/带、放样、屋面、六角亭、树木、岩石、落叶、基础几何与法线处理 |
| `scripts/blender/tx_common.py` | 陶瓷底座、地块、窗/门、木构、院落墙、亭、石拱桥、船、提琴、湖、幕布等共享构件 |
| `scripts/blender/tx_districts.py` | 七个街区、中央银杏广场、江畔公园的全部布置 |
| `scripts/blender/build_city.py` | 组装城市、按组 join、通过 MCP 导出 GLB 并保存 .blend |
| `scripts/blender/render_preview.py` | 正交相机、灯光、背景与 EEVEE/Cycles 预览渲染 |
| `scripts/blender/mcp_call.py` | 本地 MCP 客户端：`--list-tools` / `--tool` / `--code` / `--code-file` |
| `scripts/blender/mcp_start.py` | 启动 Blender 并注册/开启 MCP server |

坐标约定：Blender glTF 导出为 Y-up，`(x, y, z)` → `(x, z, -y)`；脚本内部用与 Three.js 一致的 `(x, 高度, 朝向镜头)` 书写。导出后命名节点包括：

- `tile_yinxing`、`tile_huangqiao`、`tile_qinyun`、`tile_jiangan`、`tile_wenmai`、`tile_yanhuo`、`tile_gensi`、`tile_center`、`tile_park`；
- `CenterGinkgo`（选中时缩小到 0.74 的独立组）；
- `Water_CenterPool`、`Water_HuangqiaoCanal`、`Water_YinxingPond`、`Water_ParkPond`、`Water_QinyunLake`（加载后统一替换为水面 Shader）；
- `Boat_RiverA`、`Boat_RiverB`（JS 浮动动画）。

### Three.js 集成与 WebGL / WebGPU

- `src/city.js` 用 `GLTFLoader` 解析内联的 GLB（esbuild 把 `.glb` 作为 data URL 打进单文件 HTML）；
- 按名字取回地块组，做抬升、缩放、浮签锚点与点击命中；
- 把 5 个 `Water_*` 对象替换为自写水面着色器；把 `WindowWarm`、`LanternWarm`、`LampGlow` 三种材质的自发光接入主题；
- **GLB 是标准 glTF 2.0 资产**：Three.js 的 `WebGLRenderer` 可直接加载，也可以用 WebGPURenderer 或其他 WebGPU 引擎读取。主城市使用 WebGL 2 / WebGLRenderer；七处内景使用 WebGPURenderer（WebGPU 优先，回退 WebGL 2）。内景的真实 WebGPU 后端会显示在右上角。

## 进入街区：七个街区

这一轮把琴韵坊的完整工序复用到了其余六个街区（银杏里、黄桥镇、江岸、文脉巷、烟火集、根思里）。七处现在都可以走进：

1. **第一次点击 / 选中街区**：相机聚焦，右侧信息卡滑入；此时还没有进入内景。
2. **再次点击同一街区**，或点击信息卡中的「走进街区」按钮：显示该街区的加载页。
3. **加载页**：展示这个街区自己的 Seedream 制作参考板、分阶段进度与提示。加载阶段只加载本地 GLB、初始化 WebGPU 与编译 TSL 着色器；Seedream API 只在制作阶段使用，**运行时不调用、不携带 Key**。
4. **进入内景**：镜头切换为透视内景，可以拖动环视、滚轮 / 双指缩放、双击复位；3D 场景中的三个热点与底部按钮对应三个可交互对象。
5. **交互**：每个街区都有 3 个热点；其中 4 个街区有「四道工序」面板。不同热点的按钮会触发相应的小效果（试琴 / 投石 / 斟茶 / 摇落叶 / 掰烧饼 / 掀蟹笼 / 点桥灯 / 木偶 / 敲花鼓 / 添热汤 / 捧新米 / 添灯油 / 舞红绸），伴随 Web Audio 合成音效、光脉冲或粒子。`Esc` / 关闭 / 返回：面板打开时先关面板，再按一次退出内景。

| 街区 | 当地特色产物 / 核心热点 | 其余热点 | 水 / TSL 水面 | 内景 GLB |
| --- | --- | --- | --- | --- |
| 银杏里 | 银杏茶 · 白果 | 一叶银杏茶（四道茶焙工序）· 古银杏与浅池 | 有 | `yinxing-interior.glb` · 74,334 面 |
| 黄桥镇 | 黄桥烧饼 | 一炉芝麻香（四道工序）· 黄桥古桥 | 有 | `huangqiao-interior.glb` · 69,280 面 |
| 琴韵坊 | 黄桥提琴 | 一把琴的诞生（四道工序）· 提琴湖 | 有 | `qinyun-interior.glb` · 91,736 面 |
| 江岸 | 江沙蟹 | 白色灯塔 · 常泰长江大桥 | 有 | `jiangan-interior.glb` · 37,376 面 |
| 文脉巷 | 泰兴杖头木偶 | 一尊木偶的诞生（四道工序）· 花鼓小戏台 | — | `wenmai-interior.glb` · 68,660 面 |
| 烟火集 | 宣堡小馄饨 | 一张馄饨皮（四道工序）· 早市长街 | — | `yanhuo-interior.glb` · 78,896 面 |
| 根思里 | 根思新米 | 长明灯 · 红绸步道 | — | `gensi-interior.glb` · 40,754 面 |

> 「水 / TSL 水面」为「—」的场景没有水面；它们仍使用 WebGPU / TSL 的天空渐变、阴影、Bloom、粒子与光效。四个水面场景会把 `Water_<街区>Interior` 替换为 TSL 水材质。

### 图像生成：一街一板，一张参考板完成建模 + 着色两份任务

每个街区都只生成 **1 张 1536×1024** 的生产参考板；生成前先给 Seedream 同样的三个约束：

1. **可建模**：严格正交等距、平行投影；固定空间布局（中央前方特色产物、后方主建筑、左侧景观、右侧操作/工艺区、底部材质球）；禁止文字与人物，构件边界清楚；
2. **可着色**：同一张图给出光照方向、阴影、暖色自发光、主要材质高光、水面或蒸汽/尘埃等空气提示；底部六个材质球就是材质标定表；
3. **省 Token**：一个街区一张图，不做海报、不做变体、不额外生成材质板，也不重新生成既有插画。

琴韵坊的 1 张先做试点（6,144 output tokens，408 字符提示词）；其余六张复用同一方法：

| 参考板 | 提示词 | 生成耗时 | output tokens | 生成文件 |
| --- | --- | --- | --- | --- |
| 银杏里 | 406 字符 | 24.0 s | 6,144 | `docs/assets/interior/yinxing-board.png` |
| 黄桥镇 | 398 字符 | 20.3 s | 6,144 | `docs/assets/interior/huangqiao-board.png` |
| 江岸 | 366 字符 | 25.6 s | 6,144 | `docs/assets/interior/jiangan-board.png` |
| 文脉巷 | 393 字符 | 28.1 s | 6,144 | `docs/assets/interior/wenmai-board.png` |
| 烟火集 | 370 字符 | 27.0 s | 6,144 | `docs/assets/interior/yanhuo-board.png` |
| 根思里 | 337 字符 | 21.9 s | 6,144 | `docs/assets/interior/gensi-board.png` |

- 模型：`doubao-seedream-5-5-261028`；六张新参考板合计 **36,864 output tokens**；七个街区总共 7 张、43,008 output tokens；所有参考板输入参考图均为 0 张。
- 提示词：`scripts/district-interior-prompts.mjs`；生成脚本：`scripts/generate-district-interiors.mjs`（`ARK_API_KEY` 只从当前终端环境变量读取）；每张参考板的用量记录在 `docs/assets/interior/<id>-board.meta.json`。
- 造型检查：每张板都可拆出「后方建筑 / 中央产物 / 左侧景观 / 右侧工艺区 / 底部六个材质球」，并顺手给出光照、自发光、水面或蒸汽、颗粒等着色目标。黄桥镇的板里还特意排除了乐器，避免与琴韵坊的提琴主题混淆。

### 参考图 → Blender

六个街区的内景共用 `scripts/blender/interior_kit.py`（地面、圆台、檐廊、敞轩、树、围墙、材质扩展与最终合并/导出），每个街区一个脚本：

| 街区 | 建模脚本 | MCP 构建 | 静态合并 | 三角面 | GLB |
| --- | --- | --- | --- | --- | --- |
| 银杏里 | `yinxing_interior.py` | 约 8.9 秒 | 376 个网格 → 1 个 | 74,334 | 1,703 KB |
| 黄桥镇 | `huangqiao_interior.py` | 约 14.3 秒 | 479 个网格 → 1 个 | 69,280 | 1,555 KB |
| 江岸 | `jiangan_interior.py` | 约 2.6 秒 | 229 个网格 → 1 个 | 37,376 | 886 KB |
| 文脉巷 | `wenmai_interior.py` | 约 12.7 秒 | 392 个网格 → 1 个 | 68,660 | 1,488 KB |
| 烟火集 | `yanhuo_interior.py` | 约 17.4 秒 | 473 个网格 → 1 个 | 78,896 | 1,663 KB |
| 根思里 | `gensi_interior.py` | 约 3.1 秒 | 317 个网格 → 1 个 | 40,754 | 943 KB |

- 全部通过本地 **Blender MCP** 执行：`python scripts/blender/mcp_call.py --code-file scripts/blender/<id>_interior.py`。
- 四个有水面的街区保留独立 `Water_<District>Interior` 对象；没有水面的街区直接合并为单静态网格。
- 每个场景保存 `scripts/blender/<id>-interior.blend`；与城市一样，坐标按 Three.js 风格书写，统一转换到 Blender 后再导出 Y-up glTF 2.0。

### 参考图 → WebGPU / TSL

- 共享引擎：`src/interior.js`；全部配置在 `src/interior-data.js`（加载页文案 / 参考板、GLB、每条街区的光照色板、三个热点的标题 / 坐标 / 视角 / 效果）。
- 渲染：`WebGPURenderer` 优先；缺少 `navigator.gpu` 或初始化失败时使用 `forceWebGL` 回退到 WebGL 2，同一套 TSL 节点保持工作。
- TSL 元素：天空渐变穹顶、指数雾、阴影、`pass` + `bloom` 后处理；有水的街区使用 TSL 水面（`colorNode` / `emissiveNode`，涟漪中心与时间作为 uniform / 动画状态）。
- 光照：每个街区独立的天空 / 雾 / 地面 / 主光 / 补光 / 暖光色板；`WindowWarm` / `LanternWarm` / `LampGlow` / `OvenGlow` / `FlameGlow` 单独控制自发光。
- 交互与动效：JS 驱动的尘埃 / 粒子 InstancedMesh（木屑、茶烟、金叶、烧饼屑、米粒、光点等模式）、暖光脉冲、Web Audio 合成的琴音 / 风铃 / 木鱼 / 鼓 / 蒸汽声等；所有热点交互都走同一套 `runEffect`。
- 切换街区时会重建内景场景并释放上一处几何 / 材质；加载页先绘制参考板再开始 WebGPU/WGSL 编译。
- 实测：Chromium 149 headless 下七处均为 `WebGPUBackend`；禁用 `navigator.gpu` 时回退 `WebGLBackend`，页面无错误。此前的 28 项琴韵坊内景 QA 仍保留并全部通过。
- **边界**：主城市仍然是 WebGL 2 渲染路径；七处内景使用 WebGPU（回退 WebGL 2）。运行时不调用图像 API。

完整制作说明见 [`docs/assets/interior/qinyun-production.md`](./docs/assets/interior/qinyun-production.md) 与 [`docs/assets/interior/district-production.md`](./docs/assets/interior/district-production.md)。

## 目录结构

```text
.
├─ 泰兴·掌心小城.html          ← 最终电子文创（双击打开，约 27 MB）
├─ index.html                  ← 同一文件的通用文件名
├─ 泰兴·掌心小城_产品说明文档.docx ← 12 页产品说明（内嵌 GIF）
├─ 泰兴·掌心小城_产品说明文档.pdf  ← Word 文档的静态预览（12 页）
├─ AI提问与创作手记.pdf         ← 设计版文档（19 页）
├─ AI提问对话记录.md            ← 可编辑的对话记录（含 Blender MCP 追加对话）
├─ README.md
├─ src/
│  ├─ index.template.html      ← 页面结构
│  ├─ main.js                  ← 界面逻辑、选择、主题、声音、弹窗
│  ├─ city.js                  ← GLB 加载、相机、浮卡、水面、动效
│  ├─ interior.js              ← 七街区共享内景引擎：WebGPURenderer + TSL + 交互
│  ├─ interior-data.js         ← 七街区内景文案、参考板、色板、热点与效果配置
│  ├─ shaders.js               ← GLSL：背景、江面、浮卡、软影
│  ├─ postcard.js              ← Canvas 明信片合成与下载
│  ├─ notes.js                 ← 产品内「创作手记」面板
│  ├─ audio.js                 ← Web Audio 合成环境声
│  ├─ content.js               ← 七处街区文案、数字与来源
│  ├─ styles.css               ← 视觉系统与全部响应式
│  ├─ fonts.css                ← 生成的子集字体 @font-face
│  └─ assets/
│     ├─ taixing-city.glb      ← Blender MCP 导出的原生 3D 资产
│     ├─ *-interior.glb        ← 七街区内景（Blender MCP 导出）
│     ├─ interior/             ← 内景参考板（WebP，加载页使用）
│     ├─ notes/                ← 手记面板用 Blender 渲染图
│     └─ 其余                   ← 成品 WebP、字体子集、favicon
├─ scripts/
│  ├─ blender/                 ← Blender 建模源码、MCP 客户端与渲染
│  │  ├─ tx_helpers.py / tx_common.py / tx_districts.py
│  │  ├─ interior_kit.py       ← 六街区共享内景工具（材质、敞轩、檐廊、圆台、树等）
│  │  ├─ build_city.py / render_preview.py
│  │  ├─ qinyun_interior.py / render_interior.py
│  │  ├─ yinxing/huangqiao/jiangan/wenmai/yanhuo/gensi_interior.py
│  │  ├─ mcp_call.py / mcp_start.py
│  │  ├─ taixing-city.blend
│  │  └─ 七个 *-interior.blend
│  ├─ image-prompts.mjs        ← 9 张成品的生成提示词
│  ├─ modeling-reference-prompts.mjs ← 3 张建模参考提示词
│  ├─ generate-images.mjs      ← 调用 Seedream（Key 从环境变量读取）
│  ├─ generate-references.mjs  ← 生成 3 张建模参考
│  ├─ qinyun-interior-prompts.mjs ← 内景制作参考板提示词
│  ├─ generate-interior.mjs    ← 生成 1 张内景参考板（1536×1024）
│  ├─ district-interior-prompts.mjs ← 六个街区的参考板提示词
│  ├─ generate-district-interiors.mjs ← 一次一张生成六个街区参考板
│  ├─ optimize-images.py       ← PNG → WebP、生成文档用图
│  ├─ build-fonts.py           ← 按用字子集化 Inter / Noto Sans SC
│  ├─ build.mjs                ← 打包为单文件 HTML（.glb 以 dataurl 内联）
│  ├─ shoot.py / qa.py         ← 截图与 72 项基线自动走查
│  ├─ qa_interior.py           ← 28 项内景流程自动走查
│  ├─ qa_districts.py          ← 103 项六街区内景 / 手机 / 3D 拾取 / 动态按钮走查
│  ├─ capture_docs.py          ← 文档截图
│  ├─ build_handbook_pdf.py    ← 生成 PDF 与逐页预览
│  ├─ capture_product_gifs.py  ← 真实页面录屏 → 两段 GIF（Word 动态图）
│  ├─ make_product_media.py    ← 七街区内景 / 参考板拼图与交互流程图
│  └─ build_product_doc.py     ← 生成 Word 产品说明（16:10 配图 + GIF）
├─ assets-src/
│  ├─ raw/                     ← Seedream 原始 PNG 与 manifest
│  ├─ fonts/                   ← 原始 Inter / Noto Sans SC 字体
│  └─ preview/                 ← 生成过程的对照拼图
├─ docs/
│  ├─ handbook.html            ← PDF 的源文件（19 页 A4）
│  ├─ assets/
│  │  ├─ blender/              ← Blender 渲染
│  │  ├─ refs/                 ← 3 张 Seedream 建模参考
│  │  ├─ interior/             ← 七个街区的参考板、Blender 预览、制作规格与用量记录
│  │  ├─ screens/              ← 作品截图
│  │  └─ media/                ← Word 用静态图、流程图与 2 段真实页 GIF
│  └─ pdf-preview/             ← PDF 逐页预览
└─ shots/                      ← QA 过程截图与报告
```

## 重新生成与构建（可选）

> 不需要重新构建也能直接使用最终 HTML。以下步骤仅供复查与改造。  
> 环境：Node.js 20+、Python 3.11+、Playwright（Chromium）；若重建 3D 资产还需要 Blender 5.2 + mcp-for-blender 2.6.7。

```powershell
# 1) 安装依赖
npm install
python -m pip install pillow fonttools brotli playwright pymupdf
python -m pip install mcp-for-blender==2.6.7      # 可选，重建 GLB 时才需要

# 2) 重新生成图像（需要你自己的火山方舟 API Key）
#    Key 只进入当前终端的环境变量，不会写入任何文件
$env:ARK_API_KEY = "<你的方舟 API Key>"
node scripts/generate-references.mjs        # 3 张建模参考（已有则跳过，--force 覆盖）
node scripts/generate-interior.mjs          # 1 张内景制作参考板（1536×1024）
node scripts/generate-district-interiors.mjs # 六个街区各 1 张参考板（--only / --force 可选）
node scripts/generate-images.mjs            # 已有图片默认跳过；加 --force 覆盖
node scripts/generate-images.mjs --only yinxing --force

# 3) 优化图片与字体、构建单文件
python scripts/optimize-images.py
python scripts/build-fonts.py
node scripts/build.mjs                      # 会内联七个内景 GLB、城市 GLB 与全部 WebP/字体

# 4) 可选：用 Blender MCP 重建 3D 资产（当前 GLB 已随包提供）
mcp-for-blender install-addon               # 安装/更新 Blender addon
Start-Process -FilePath 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' `
  -ArgumentList '--python','C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI\scripts\blender\mcp_start.py'
python scripts/blender/mcp_call.py --code-file scripts/blender/build_city.py
python scripts/blender/mcp_call.py --code-file scripts/blender/qinyun_interior.py
python scripts/blender/mcp_call.py --code-file scripts/blender/yinxing_interior.py
# 其余五个：huangqiao / jiangan / wenmai / yanhuo / gensi（脚本名 <id>_interior.py）
node scripts/build.mjs

# 5) 重建 PDF 手记
python scripts/build_handbook_pdf.py

# 6) 重建 Word 产品说明（先录 GIF，再生成配图，最后组装 docx）
python scripts/capture_product_gifs.py
python scripts/make_product_media.py
python scripts/build_product_doc.py
```

生成图像的默认参数：模型 `doubao-seedream-5-5-261028`；街区画幅 `1440x1800`（4:5）、角色 `1024x1024`；`output_format=png`、`background=transparent`、`response_format=b64_json`、`watermark=false`。9 张成品（7 街区 + 2 角色）加 3 张建模参考（1920×1280）加 7 张内景制作参考板（1536×1024）共 **19 张定稿**；生成过程有 2 次成品返工，合计 **22 次调用**。七张内景参考板各 1 次调用、每张 6,144 output tokens、0 张输入参考图；六个新街区合计 36,864 output tokens，记录在 `docs/assets/interior/<id>-board.meta.json`。

Blender 资产也可直接后台构建（MCP 是本次首选路径，后台模式用于快速迭代）：

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python scripts/blender/build_city.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background scripts/blender/taixing-city.blend --python scripts/blender/render_preview.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background scripts/blender/qinyun-interior.blend --python scripts/blender/render_interior.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python scripts/blender/yinxing_interior.py
# 其余五个：huangqiao / jiangan / wenmai / yanhuo / gensi（同理，--factory-startup 后台重建）
```

`render_preview.py` 支持环境变量 `BL_RENDER_ENGINE`（`CYCLES` / `BLENDER_EEVEE` / `BLENDER_WORKBENCH`）、`BL_RENDER_VIEWS`（`city,closeup,top,detail,yinxing`）与 `BL_RENDER_SIZE`。

### 自动走查

```powershell
python scripts/qa.py main        # 34 项主流程
python scripts/qa.py responsive  # 7 个视口，28 项
python scripts/qa.py mobile      # 7 项手机触控流程
python scripts/qa.py reduced     # 3 项减少动态效果
python scripts/qa.py all         # 全部（目前 72/72 通过）
python scripts/qa_interior.py    # 内景流程 28 项（目前 28/28 通过）
python scripts/qa_districts.py   # 六个新街区 103 项（目前 103/103 通过；合计 203 项）
```

走查脚本中的浏览器路径是本机 Playwright Chromium；换机器时请改 `scripts/qa.py` / `scripts/qa_interior.py` / `scripts/qa_districts.py`（以及 `shoot.py` / `capture_docs.py` / `build_handbook_pdf.py`）里的 `executable_path`，或改为默认 `p.chromium.launch()`。3D 点击用例已改为按实时相机投影取点，适配 Blender 资产的新取景，不再硬编码像素坐标；内景走查同时覆盖二次点击、3D 拾取、TSL 涟漪、WebGPU 后端与 WebGL 2 回退；`qa_districts.py` 逐街区覆盖加载页、自身参考板、3D 拾取、三个热点、四道工序、动态按钮、手机与无控制台错误。

## 安全说明（重要）

- **图像生成 API Key 未写入**任何源码、脚本默认值、环境文件、素材、文档或最终 HTML。
- 生成脚本只从当前终端环境变量 `ARK_API_KEY` 读取 Key；建模参考生成同样只在内存中使用。
- `scripts/build.mjs` 在输出前会扫描疑似凭证（`ark-...`、`Bearer ...`）；一旦发现则中止构建。
- 本仓库中的图片与 GLB 已生成完毕，运行作品本身不需要任何 API Key。
- 如果曾经把 Key 粘贴进聊天工具或日志，建议在方舟控制台轮换/吊销该 Key；不要将 Key 随作业或成品一起分发。

## 数据与事实核查

正文数据在 2026 年 12 月核对，优先采用官方最新口径；共 13 项来源，完整清单见：

- PDF 第 18 页
- `AI提问对话记录.md` 第 8 节

重点口径：

- 黄桥提琴：泰兴市人民政府 2026 年 6 月发布——220 余家乐器企业，年产提琴 100 万只，占全国 70% 以上、全球 30%；
- 常泰长江大桥：2025 年 9 月 9 日通车，主跨 1208 米；
- 宣堡镇银杏村：2 株千年、108 株五百年以上、140 株三百年以上、510 株百年以上古银杏；聚仙峰主干约 17.3 米；
- 泰兴花鼓为国家级非遗（2021 年入选），泰兴杖头木偶戏为江苏省级非遗。
- 江沙蟹：新华网江苏频道 2023 年 10 月报道中的「江沙蟹美食旅游节」；
- 根思乡名特优农产品：泰兴市人民政府 2026 年 12 月 24 日报道——本土大米、羊肚菌、黑豆、芋头、荞麦面等。

> 数据仅用于文创叙事；出行、参观与展陈信息请以官方最新发布为准。

## 设计说明（简述）

- **视觉系统**：暖白纸感底、深墨正文、单一银杏金强调色；胶囊按钮、大圆角玻璃面板、紧字距标题、克制缓动。
- **字体**：Inter 与 Noto Sans SC，变量字体按页面用字子集化后以 base64 内联（SIL Open Font License）。
- **3D**：Blender 5.2 建模 → glTF 2.0；主城用 Three.js WebGLRenderer 加载，正交相机，方位角 45°，默认极角 54.7°（标准等距），选中后约 36.7°，更俯视以避开遮挡；七处内景共用 WebGPURenderer + TSL 引擎，正交城市与透视内景是两套相机 / 渲染路径。
- **图像与 3D 的关系**：图像不贴在平面上，而是作为选中街区的发光浮卡、面板藏品与明信片插画，分别由 GLSL、玻璃拟态 UI 与 Canvas 2D 承接；建模参考图则先决定 Blender 的造型与材质。
- **单文件**：esbuild 合并 JS、CSS，GLB、WebP 与字体以 data URL 内联，最终一个 HTML。
- **进入街区**：第二下点击（或「走进街区」）经过加载页后进入对应街区；运行时只用本地 GLB + TSL，不调用图像 API。

## 已知限制

- 图像与建模参考为 AI 生成的艺术化表达，不应当作真实建筑测绘或现场照片；
- 3D 场景是写意微缩城市，不代表泰兴实际地理比例；
- 主城 GLB 约 20.8 万三角面，七处内景各自 3.7–9.2 万三角面；单文件 HTML 约 27 MB，首次打开需要多读入七个内景 GLB；桌面端流畅，移动端低端设备或开启 2× 像素比时可能出现帧率偏低；
- 降低动态效果模式下会停用落叶与大部分微动效；
- 声音需要用户点击后才会启动（符合浏览器自动播放策略）；
- 桌面端 Chromium / Edge 测试最充分；Safari、Firefox 与现代移动浏览器基于标准实现，但若设备缺少 WebGL 2 或性能较弱，加载后可能出现帧率偏低；
- 七处街区都可进入内景；切换街区时会重建该街区的内景场景，首次进入某街区需要短暂的加载页；
- 主城市仍使用 WebGL 2；七处内景优先 WebGPU，浏览器不支持时回退 WebGL 2（同一套 TSL 节点）；两者都已在 Chromium 149 headless 环境验证；
- 「走进街区」的加载页不是运行时图像生成 API：Seedream 只在制作阶段用于参考图；要改成运行时生成，需要另行提供不暴露 Key 的后端代理。

## 许可与署名

- 代码与文案：本项目原创；AI 协作完成（DeepSeek）。
- 图像：Doubao-Seedream-5.5（豆包 Seedream）依据 `scripts/image-prompts.mjs`、`scripts/modeling-reference-prompts.mjs`、`scripts/qinyun-interior-prompts.mjs` 与 `scripts/district-interior-prompts.mjs` 中的提示词生成；角色「银小杏」为原创设定。
- 3D 资产：Blender 5.2.0 LTS 建模，`build_city.py` 与七个内景脚本均经本地 Blender MCP（mcp-for-blender 2.6.7）执行并导出 glTF 2.0。
- 第三方：Three.js（MIT，含 WebGPURenderer / TSL）、Blender（GPL，仅作为离线建模工具）、mcp-for-blender（GPL-3.0-or-later，仅作为本地建模工具）、Inter（OFL）、Noto Sans SC（OFL）、Playwright（Apache-2.0）、esbuild（MIT）、Python Pillow / fontTools / PyMuPDF（各自许可）、glTF 2.0（Khronos 标准）。

---

**泰兴。一座刚刚好的城。**
