# 琴韵坊「走进街区」制作参考与实现说明

这一轮只新增一个街区体验（琴韵坊），但先把「怎样用一张图同时指导 Blender 建模与 WebGPU 着色器」想清楚，再开始生成。

## 1. 生图前的三条约束

1. **图要能拆成建模体块，而不是只提供氛围**：严格正交等距 / 平行投影；固定「中央偏右工坊、前方提琴与圆形石台、左侧提琴湖与石桥、右侧木棚」的布局；构件之间边界清楚，便于拆成 Blender 对象；禁止文字、人物和品牌标志。
2. **同一张图要能读出着色目标**：固定左上晨光方向、柔和阴影、暖窗/灯笼自发光、琥珀清漆与湿润石面的高光、池水的青色渐变 / 涟漪 / 菲涅尔反射、空气中的尘埃光束。底部六个材质球分别对应白瓷、灰瓦、清漆木、青瓷水、黄铜和暖光灯罩，可直接换算成粗糙度 / 金属度 / 自发光参数。
3. **节省生图 token**：只生成 **1 张 1536×1024** 参考板，不生成海报、不生成多张候选；复用之前 3 张建模参考的视觉系统，只做文字提示，不加参考图输入，不重新生成前 12 张资产。底部的材质球同时承担「材质标定表」，不再单独生成材质板。

## 2. 实际生成记录（Doubao-Seedream-5.5）

- 模型：`doubao-seedream-5-5-261028`
- 请求：`scripts/generate-interior.mjs`（`ARK_API_KEY` 只从本地环境变量读取）
- 提示词：`scripts/qinyun-interior-prompts.mjs`，408 字符，仅一次成功调用
- 输出：`docs/assets/interior/qinyun-board.png`（1536×1024，约 2.6 MB）
- API 用量：`generated_images: 1`，`output_tokens: 6144`，`total_tokens: 6144`，输入参考图 0 张；耗时约 21.6 秒
- 记录：`docs/assets/interior/qinyun-board.meta.json`

为什么不是 2–3 张：

- 建模最需要的是**体块关系 + 材质分解**，一张正交等距设定足够提取。
- 着色最需要的是**光照方向 + 材质响应 + 高光/自发光/水面行为**，其中材质球与水面已经同框。
- 多生成一张材质板，预计至少再增加 6,144 输出 token，而且会带来「材质球与主画面不一致」的风险。

## 3. 参考图 → Blender 建模规格

建模脚本：`scripts/blender/qinyun_interior.py`。场景最终在 Blender 5.2 里以 **496 个静态网格** 开始，合并为 2 个网格（静态场景 + 可替换水面）。

| 参考图中的区域 | Blender 实现 | 备注 |
| --- | --- | --- |
| 两层白墙灰瓦工坊 | 4.35 × 2.25 的墙体和带翘角 / 屋脊的弧形瓦屋面；一层敞开，二层带栏杆阳台和木格窗 | 两层：1.35 + 1.15 高；暖光橱窗用 `WindowWarm` |
| 前方大提琴 | `add_violin`，2.05 倍尺度，立在双层圆形石台上 | 屋顶和吊挂的琴使用同一材质系列 |
| 左侧提琴轮廓湖 | `add_violin_lake`，3.05 倍尺度、`scale_x=1.85` | 水面对象名为 `Water_QinyunInterior`，加载后换成 TSL 水材质 |
| 湖上小石桥 | `add_arch_bridge`，青石拱圈与白色栏杆 | 位于湖的上半部 |
| 右侧木棚工作台 | 木柱、单坡灰瓦顶、未上漆琴身、木料堆、漆罐、工具 | 对应「看工序」交互 |
| 白墙月洞门 | 带真实圆洞的墙体（Boolean）+ 双层圆环饰边 + 瓦顶压条 | 位于场景左后 |
| 树木与庭院 | 2 株放大银杏、阔叶树、柏、盆栽、岩石、落叶、石铺地 | 树用缩放组复用已有生成函数 |

补充的可拆命名：

- 根：`QinyunInterior`
- 静态合并：`QinyunInteriorSet`
- 可替换水面：`Water_QinyunInterior`

最终统计（通过 Blender MCP 构建）：

- 构建耗时约 6.3 秒
- 91,736 三角面，2.23 MB GLB（`src/assets/qinyun-interior.glb`）
- 静态对象合并为一个网格；水面独立保留，方便替换材质

## 4. 参考图 → WebGPU / TSL 规格

实现：`src/interior.js`，使用 `WebGPURenderer`（优先 WebGPU，缺失时 `forceWebGL` 回退到 WebGL 2），所有材质 / 后处理使用同一套 TSL 节点。

| 参考图提示 | TSL / 渲染实现 |
| --- | --- |
| 左上暖晨光、长阴影 | 方向光 (-8, 13, -7)、暖色；Hemisphere 冷色补光 + 从左前方来的蓝色 Fill；`shadowMap.enabled`，2048 阴影 |
| 暖窗、灯笼、灯罩自发光 | GLB 材质 `WindowWarm` / `LanternWarm` / `LampGlow` 单独提高 `emissiveIntensity`；暖色 PointLight 补光 |
| 池水：浅青、细波、涟漪、菲涅尔感 | `MeshStandardNodeMaterial`；`colorNode` 混合深青/浅青 + 波纹；`emissiveNode` 高光细线；`positionWorld.xz` 与 uniform 涟漪中心/年龄形成同心环 |
| 自发光与高光的柔和扩散 | `PostProcessing` + `bloom(sceneColor, 0.24, 0.42, 0.84)` |
| 暖色空气 | TSL 天空穹顶：`mix(horizon, zenith, y)`；指数雾 |
| 尘埃与木屑 | JS 驱动的 InstancedMesh；点击「看工序」时爆出木屑，点击提琴时暖光脉冲 |
| 材质球 | 作为材质标定：白瓷（哑光陶瓷）、灰瓦（Slate）、琥珀清漆木（ViolinAmber）、青瓷水、黄铜、暖光灯罩 |

实际运行验收：

- Chromium 149 headless 下 `WebGPURenderer` 后端为 `WebGPUBackend`，显示「WebGPU · TSL」
- 禁用 `navigator.gpu` 后回退到 WebGL 2，使用同一套 TSL 节点，页面无错误

## 5. 「走进街区」交互流程

1. 第一次点击 / 选中琴韵坊：城市相机聚焦，右侧信息卡滑入。
2. 再次点击同一街区，或点击信息卡里的「走进街区」：进入加载页。
3. 加载页展示制作参考板、进度条与阶段文案；加载阶段由**本地 GLB + TSL 场景**完成。Seedream API 只在制作阶段使用，运行时不调用、不携带 Key。
4. 进入内景后可以：
   - 拖动 / 滚轮 / 双指环视（双击复位）；
   - 点击 3D 场景中的提琴、工作台、湖面，或底部三个按钮，打开对应的当地特色产物卡；
   - 「拨动琴弦」播放合成的提琴四音句；「看下一道工序」切换 4 道制琴步骤并触发木屑；「再投一颗石子」触发 TSL 水波；
   - 用关闭 / 返回 / Esc 回到城市。

## 6. 测试

- 基线走查：`python scripts/qa.py all` → 72 / 72
- 新增内景走查：`python scripts/qa_interior.py` → 28 / 28
- 合计：**100 项检查通过**

内景走查覆盖：二次点击进入、加载页、WebGPU 后端、三个热点、3D 拾取提琴、工序步骤、TSL 涟漪、Esc 两层关闭、WebGL 2 回退、手机进入 / 返回与无控制台错误。
