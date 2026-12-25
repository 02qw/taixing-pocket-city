# 六个街区的「走进街区」制作与接入记录

琴韵坊跑通后，银杏里、黄桥镇、江岸、文脉巷、烟火集、根思里复用了同一道工序：

> 1 张可建模 / 可着色的生产参考板 → Blender（MCP）内景 → 一个 GLB → 同一套 WebGPU / TSL 内景引擎。

## 1. 参考板

提示词：[`scripts/district-interior-prompts.mjs`](../../../scripts/district-interior-prompts.mjs)  
生成脚本：[`scripts/generate-district-interiors.mjs`](../../../scripts/generate-district-interiors.mjs)（Key 只从 `ARK_API_KEY` 环境变量读取）

| 街区 | 参考板 | 提示词 | 生成耗时 | output tokens | 输入参考图 |
| --- | --- | --- | --- | --- | --- |
| 银杏里 | `yinxing-board.png` | 406 字符 | 24.0 s | 6,144 | 0 |
| 黄桥镇 | `huangqiao-board.png` | 398 字符 | 20.3 s | 6,144 | 0 |
| 江岸 | `jiangan-board.png` | 366 字符 | 25.6 s | 6,144 | 0 |
| 文脉巷 | `wenmai-board.png` | 393 字符 | 28.1 s | 6,144 | 0 |
| 烟火集 | `yanhuo-board.png` | 370 字符 | 27.0 s | 6,144 | 0 |
| 根思里 | `gensi-board.png` | 337 字符 | 21.9 s | 6,144 | 0 |

六张新参考板的用量记录分别在 `docs/assets/interior/<id>-board.meta.json`；合计 36,864 output tokens，均为 1536×1024，不做变体、不额外生成材质板。

## 2. Blender 内景

共享工具：[`scripts/blender/interior_kit.py`](../../../scripts/blender/interior_kit.py)  
六个脚本均通过 `python scripts/blender/mcp_call.py --code-file scripts/blender/<id>_interior.py` 在本地 Blender MCP 中执行。

| 街区 | 脚本 | 静态网格合并前 | 三角面 | GLB 大小 | MCP 构建 |
| --- | --- | --- | --- | --- | --- |
| 银杏里 | `yinxing_interior.py` | 376 | 74,334 | 1,703 KB | 8.9 s |
| 黄桥镇 | `huangqiao_interior.py` | 479 | 69,280 | 1,555 KB | 14.3 s |
| 江岸 | `jiangan_interior.py` | 229 | 37,376 | 886 KB | 2.6 s |
| 文脉巷 | `wenmai_interior.py` | 392 | 68,660 | 1,488 KB | 12.7 s |
| 烟火集 | `yanhuo_interior.py` | 473 | 78,896 | 1,663 KB | 17.4 s |
| 根思里 | `gensi_interior.py` | 317 | 40,754 | 943 KB | 3.1 s |

有水的场景保留 `Water_<District>Interior`；没有水的场景直接合并为单静态网格。六个场景共用一组落位锚点：

- 前方产物：`(1.15, 0.80)`
- 右侧工作区：`(3.55, -1.15)`
- 左侧景观：`(-2.85, 0.55)`

## 3. WebGPU / TSL 引擎

- 引擎：`src/interior.js`；配置：`src/interior-data.js`
- 每个街区有独立的参考板、加载页文案、光照色板（天空 / 雾 / 地面 / 主光 / 补光 / 暖光）、热点标题、热点 3D 坐标、镜头视角与动作效果。
- 四个水面场景（琴韵坊、银杏里、黄桥镇、江岸）使用 TSL 水材质：`colorNode` / `emissiveNode`，涟漪中心与时间为 uniform；其余场景不创建水面。
- 所有场景共享：TSL 天空渐变、指数雾、阴影、`pass` + `bloom`、InstancedMesh 尘埃 / 粒子、暖光脉冲与 Web Audio 效果。
- `WebGPURenderer` 优先；缺少 WebGPU 时回退 WebGL 2（同一套 TSL 节点）。Playwright 实测内景后端为 `webgpu`。

## 4. 验收

- `python scripts/qa_districts.py`：**103 / 103**（六个街区，逐处的加载页自身参考板、WebGPU 后端、3D 拾取产物、三个热点、四道工序、动态按钮、手机布局与无控制台错误）。
- `python scripts/qa_interior.py`：28 / 28（琴韵坊内景；包含二次点击、WebGL 回退）。
- `python scripts/qa.py all`：72 / 72（基线）。
- 合计 **203 项通过**。

## 5. 新增参考来源

- 新华网江苏频道《寻味金秋 邂逅泰兴 假日美景美食醉游人》（2023-10-04）——江沙蟹美食旅游节与江鲜饮食文化。
- 泰兴市人民政府《根思乡举办名特优农产品展销会》（2026-12-24）——根思乡本土大米、羊肚菌、黑豆、芋头、荞麦面等名特优农产品。
