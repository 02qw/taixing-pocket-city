/**
 * 泰兴 · 掌心小城 — 内容与数据
 * 图像生成提示词只保留在 scripts/image-prompts.mjs 与手记中；
 * 这里仅引用已生成并压缩后的作品。
 */
import yinxingImg from './assets/yinxing.webp';
import huangqiaoImg from './assets/huangqiao.webp';
import qinyunImg from './assets/qinyun.webp';
import jianganImg from './assets/jiangan.webp';
import wenmaiImg from './assets/wenmai.webp';
import yanhuoImg from './assets/yanhuo.webp';
import gensiImg from './assets/gensi.webp';
import mascotWave from './assets/mascot-wave.webp';
import mascotLetter from './assets/mascot-letter.webp';

export const IMAGES = {
  yinxing: yinxingImg,
  huangqiao: huangqiaoImg,
  qinyun: qinyunImg,
  jiangan: jianganImg,
  wenmai: wenmaiImg,
  yanhuo: yanhuoImg,
  gensi: gensiImg,
  mascotWave,
  mascotLetter,
};

export const SITE = {
  name: '泰兴 · 掌心小城',
  shortName: '掌心小城',
  city: '泰兴',
  en: 'TAIXING, JIANGSU',
  eyebrow: '江苏 · 泰兴',
  title: '泰兴。',
  titleSub: '一座刚刚好的城。',
  lede:
    '长江北岸，千年古邑。转动这座掌心小城，穿过银杏、琴声与早茶的蒸汽——七处街区，七种认识泰兴的方式。',
  loading: '正在把银杏叶放回树上…',
  hint: '拖动旋转 · 滚轮缩放 · 点击街区',
  hintTouch: '单指旋转 · 双指缩放 · 轻点街区',
  stats: [
    { value: '1,172', unit: 'km²', label: '城市面积' },
    { value: '1,000+', unit: '年', label: '置县史' },
    { value: '7', unit: '处', label: '掌心街区' },
  ],
};

/** 3x3 九宫格中的坐标（-1 / 0 / 1），真正的世界坐标由 3D 场景决定。 */
export const DISTRICTS = [
  {
    id: 'yinxing',
    index: '01',
    name: '银杏里',
    en: 'GINKGO GROVE',
    category: '银杏 · 自然',
    grid: [0, -1],
    accent: '#C08B2C',
    accentSoft: '#F1D9A7',
    wash: ['#FBF7EE', '#F2E0B8'],
    ink: '#2A2115',
    tagline: '一棵树，把秋天留了一千年。',
    alt: '奶油白陶瓷小岛上的金色银杏树与白色小亭',
    summary:
      '泰兴素有「银杏之乡」的美誉。宣堡镇银杏村藏着 9 处古银杏群落：2 株千年古银杏、108 株五百年以上、140 株三百年以上、510 株百年以上古树，其中「聚仙峰」主干高约 17.3 米。',
    body:
      '深秋时，村庄、河岸与田野被染成金色。银杏果、银杏茶、银杏盆景，也把一棵树的日子，过成了产业与乡愁。',
    stats: [
      { value: '2', unit: '株', label: '千年古银杏' },
      { value: '108', unit: '株', label: '五百年以上古树' },
      { value: '17.3', unit: 'm', label: '「聚仙峰」主干高度' },
    ],
    facts: [
      { k: '最佳时节', v: '深秋，约 11 月' },
      { k: '怎么逛', v: '宣堡镇银杏村 · 古银杏群落' },
      { k: '带回家', v: '泰兴白果、银杏茶、银杏盆景' },
    ],
    image: yinxingImg,
  },
  {
    id: 'huangqiao',
    index: '02',
    name: '黄桥镇',
    en: 'HUANGQIAO OLD TOWN',
    category: '古镇 · 人文',
    grid: [-1, 0],
    accent: '#B44A36',
    accentSoft: '#EBC1B6',
    wash: ['#FAF6F0', '#EADDD2'],
    ink: '#2A1E1B',
    tagline: '青砖黛瓦，藏着一座城的滚烫。',
    alt: '灰砖黛瓦的黄桥古镇、石拱桥、红灯笼与桥头的芝麻烧饼',
    summary:
      '黄桥建镇于北宋元丰年间，距今已有一千多年。镇上保留 2000 余间明清建筑、24 条古街巷；1940 年的黄桥战役，让「黄桥烧饼」名扬天下。',
    body:
      '战役打响时，镇上 12 家磨坊、63 家烧饼店日夜赶做，镇外战火纷飞，镇内炉火通红。今天，新四军黄桥战役纪念馆、古石桥与满街芝麻香，仍把「红、古、绿」讲给来往的人听。',
    stats: [
      { value: '2000', unit: '+ 间', label: '明清建筑' },
      { value: '24', unit: '条', label: '古街巷' },
      { value: '12 + 63', unit: '家', label: '1940 年磨坊与烧饼店' },
    ],
    facts: [
      { k: '看什么', v: '黄桥古镇 · 新四军黄桥战役纪念馆' },
      { k: '尝什么', v: '黄桥烧饼，国家地理标志证明商标' },
      { k: '小知识', v: '《黄桥烧饼歌》至今仍在传唱' },
    ],
    image: huangqiaoImg,
  },
  {
    id: 'qinyun',
    index: '03',
    name: '琴韵坊',
    en: 'VIOLIN ATELIER',
    category: '提琴 · 匠心',
    grid: [1, 0],
    accent: '#A87842',
    accentSoft: '#DCC4A4',
    wash: ['#F9F7F2', '#E2ECEA'],
    ink: '#221E1A',
    tagline: '一座小镇，替世界调音。',
    alt: '提琴造型的浅青色小湖、白色制琴工坊与屋顶上的琥珀色提琴',
    summary:
      '黄桥被誉为「东方克雷莫纳」：220 余家乐器企业，年产提琴 100 万把，提琴产量占全国 70% 以上、全球约 30%。上世纪 60 年代，几位从上海回乡的制琴工人，把这份手艺种在了这里。',
    body:
      '今天的黄桥，有提琴造型的音乐生态湖、琴韵小镇与乐器博物馆；自 2017 年起，「6·21 国际乐器演奏日」中国主会场连续多年落在黄桥。当地几乎每两人里，就有一个与烧饼或提琴打交道。',
    stats: [
      { value: '220', unit: '+ 家', label: '乐器企业' },
      { value: '100', unit: '万把', label: '年产提琴' },
      { value: '70', unit: '%+', label: '全国提琴产量占比' },
    ],
    facts: [
      { k: '怎么逛', v: '琴韵小镇 · 乐器博物馆 · 提琴湖' },
      { k: '听什么', v: '6·21 国际乐器演奏日，每年 6 月' },
      { k: '小知识', v: '全球每 10 把提琴，约 3 把来自黄桥' },
    ],
    image: qinyunImg,
  },
  {
    id: 'jiangan',
    index: '04',
    name: '江岸',
    en: 'YANGTZE RIVERFRONT',
    category: '长江 · 地标',
    grid: [0, 1],
    accent: '#4F8791',
    accentSoft: '#B8D6D8',
    wash: ['#F4F8F6', '#D8E8E9'],
    ink: '#172528',
    tagline: '江流到这里，有了新的速度。',
    alt: '悬浮的江岸小岛、白色灯塔、渡船与跨江斜拉桥',
    summary:
      '泰兴南濒长江。2025 年 9 月 9 日，常泰长江大桥正式通车：主跨 1208 米，是世界最大跨度斜拉桥，也是长江上首座集高速公路、城际铁路、普通公路于一体的过江通道。',
    body:
      '大桥把常州与泰兴的通行时间从 1 小时 20 分钟缩短到约 20 分钟。江边芦苇、渡船与落日，则保留着这座城缓慢的一面：一边是桥，一边是江。',
    stats: [
      { value: '1208', unit: 'm', label: '主跨' },
      { value: '10.03', unit: 'km', label: '跨江段全长' },
      { value: '20', unit: 'min', label: '常泰通行约需' },
    ],
    facts: [
      { k: '看什么', v: '常泰长江大桥 · 长江岸线日落' },
      { k: '小知识', v: '创下最大跨度斜拉桥等两项世界纪录' },
      { k: '通车', v: '2025 年 9 月 9 日' },
    ],
    image: jianganImg,
  },
  {
    id: 'wenmai',
    index: '05',
    name: '文脉巷',
    en: 'LIVING HERITAGE',
    category: '非遗 · 文脉',
    grid: [1, -1],
    accent: '#B34736',
    accentSoft: '#E7C1B7',
    wash: ['#FAF6F1', '#EDE1D9'],
    ink: '#271C19',
    tagline: '戏台不大，故事很长。',
    alt: '白色书院、小戏台、红衣杖头木偶、花鼓与散落的卷轴',
    summary:
      '泰兴置县于南唐昇元元年，一千多年文脉在街巷里生长。泰兴花鼓是泰兴目前唯一的国家级非遗；泰兴杖头木偶戏是江苏省级非遗，鼎盛时全县有一百多个表演队伍。',
    body:
      '泰兴花鼓没有鼓——它以灯、莲湘与「颠三步」跳出热烈喜庆；一方戏台上，杖头木偶水袖一甩，便有了悲喜。泰兴非遗馆里，71 项非遗正被新一代重新看见。丁文江、丁西林、陆文夫，也都从这片水土出发。',
    stats: [
      { value: '71', unit: '项', label: '泰兴非遗项目' },
      { value: '1', unit: '项', label: '国家级非遗 · 泰兴花鼓' },
      { value: '100', unit: '+ 支', label: '杖头木偶戏表演队伍（鼎盛时）' },
    ],
    facts: [
      { k: '看什么', v: '泰兴非遗馆 · 泰兴市博物馆' },
      { k: '听什么', v: '泰兴花鼓 · 杖头木偶戏' },
      { k: '小知识', v: '泰兴市博物馆坐落在古县衙旧址' },
    ],
    image: wenmaiImg,
  },
  {
    id: 'yanhuo',
    index: '06',
    name: '烟火集',
    en: 'TAIXING FLAVORS',
    category: '风物 · 日常',
    grid: [-1, 1],
    accent: '#AE7529',
    accentSoft: '#EDD2A4',
    wash: ['#FCF6EA', '#F2DEBB'],
    ink: '#2B2117',
    tagline: '一座城，从早餐开始醒来。',
    alt: '冒着白雾的早餐铺、竹蒸笼、芝麻烧饼、小馄饨与白果粥',
    summary:
      '泰兴人的早晨，从一只小馄饨、一块烧饼开始。宣堡小馄饨皮薄如纸、汤鲜馅嫩；黄桥烧饼外覆芝麻，色如蟹壳、酥到掉渣；还有粒大饱满的泰兴白果，入粥、入菜、入点心。',
    body:
      '黄桥烧饼有八道工序、近千年流传，2013 年注册为国家地理标志证明商标；宣堡小馄饨讲究手工擀皮，传承近百年。所谓烟火气，不过是一碗热的、一块刚出炉的。',
    stats: [
      { value: '8', unit: '道', label: '黄桥烧饼传统工序' },
      { value: '1000', unit: '+ 家', label: '全国黄桥烧饼店' },
      { value: '近 100', unit: '年', label: '宣堡小馄饨传承' },
    ],
    facts: [
      { k: '吃什么', v: '黄桥烧饼 · 宣堡小馄饨 · 泰兴白果' },
      { k: '小知识', v: '黄桥烧饼有咸、甜、龙虎斗三味' },
      { k: '伴手礼', v: '黄桥烧饼大礼包 · 泰兴白果' },
    ],
    image: yanhuoImg,
  },
  {
    id: 'gensi',
    index: '07',
    name: '根思里',
    en: 'GENSI SPIRIT',
    category: '英雄 · 精神',
    grid: [-1, -1],
    accent: '#A73D2F',
    accentSoft: '#E1BDB6',
    wash: ['#F7F4ED', '#E2E4DC'],
    ink: '#22221E',
    tagline: '不相信有完不成的任务。',
    alt: '松柏环绕的白色纪念碑、朱砂红飘带步道与长明灯',
    summary:
      '泰兴市根思乡，是特级英雄杨根思的故乡。1922 年出生的他，1944 年参加新四军；1950 年 11 月，在长津湖小高岭战斗中，他抱起炸药包冲向敌群，用生命守住阵地。',
    body:
      '「不相信有完不成的任务，不相信有克服不了的困难，不相信有战胜不了的敌人。」这三句话从战场传回家乡，成了泰兴人遇事时的一种倔强。根思乡的杨根思烈士陵园，松柏常青。',
    stats: [
      { value: '3', unit: '个', label: '「不相信」' },
      { value: '1950', unit: '年', label: '长津湖小高岭' },
      { value: '28', unit: '岁', label: '牺牲时年仅' },
    ],
    facts: [
      { k: '看什么', v: '杨根思烈士陵园（根思乡宣泰路 49 号）' },
      { k: '小知识', v: '1952 年被追授「特级英雄」称号' },
      { k: '传承', v: '所在连队被命名为「杨根思连」' },
    ],
    image: gensiImg,
  },
];

export const POSTCARD_LINES = {
  yinxing: '把一整个秋天，夹进信封里。',
  huangqiao: '炉火通红，芝麻正香。',
  qinyun: '替我拉一首曲子，寄给远方。',
  jiangan: '江水很长，桥把距离缩短了。',
  wenmai: '戏台未散，故事还在继续。',
  yanhuo: '记得吃早饭，记得想家。',
  gensi: '有些话，值得一遍遍相信。',
};

export const SOURCES = [
  {
    label: '泰兴市人民政府',
    title: '泰兴概况',
    url: 'https://www.taixing.gov.cn/zjtx/txgk/art/2025/art_f889fba9533c484e9687d701ea3fd87d.html',
    note: '城市名称寓意、置县时间、城市名片与面积。',
  },
  {
    label: '泰州市住房和城乡建设局',
    title: '千年古村 银杏飘香——泰兴市宣堡镇银杏村',
    url: 'https://jsj.taizhou.gov.cn/tstyxc/xcfc/tx/art/2023/art_8a31ea9995d146e293148d23b430617d.html',
    note: '古银杏群落数量、树龄结构与「聚仙峰」主干高度。',
  },
  {
    label: '泰州市人民政府',
    title: '常泰长江大桥正式通车',
    url: 'https://www.taizhou.gov.cn/xwzx/bmdt/art/2025/art_807a6c0646464a108ecc5886fea423d6.html',
    note: '通车日期、主跨、跨江段长度、世界纪录与通行时间。',
  },
  {
    label: '央广网',
    title: '【你好，小镇】江苏黄桥：烟火琴韵',
    url: 'https://js.cnr.cn/yw/20241001/t20241001_526926008.shtml',
    note: '黄桥提琴产业规模、提琴湖、制琴工人返乡历史。',
  },
  {
    label: '泰兴市人民政府',
    title: '黄桥镇：从乐器之都走向爱乐之城',
    url: 'https://www.taixing.gov.cn/xwzx/txxw/art/2026/art_719db97dbb864474986a7942e6229a5d.html',
    note: '2026 年最新提琴产业数据：220 余家企业、年产 100 万只、全国 70% 以上、全球 30%。',
  },
  {
    label: '央广网',
    title: '听黄桥故事，品黄桥烧饼',
    url: 'https://ent.cnr.cn/ylzt/ffpp/feifanbaodao/20250717/t20250717_527267919.shtml',
    note: '黄桥古镇历史与建筑、黄桥战役中的磨坊与烧饼店、八道工序、地理标志与门店数量。',
  },
  {
    label: '中国江苏网',
    title: '江苏泰兴：文化「兴」生代 非遗有新人',
    url: 'https://jsnews.jschina.com.cn/zt2024/ztgk_2024/202408/t20240809_3444630.shtml',
    note: '泰兴花鼓、杖头木偶戏、泰兴非遗馆与 71 项非遗。',
  },
  {
    label: '泰州市人民政府',
    title: '杨根思烈士陵园',
    url: 'http://szb.taizhou.gov.cn/jyxy/hsjy/art/2019/art_076dcd430af64047ad13748dc90567ec.html',
    note: '杨根思生平、长津湖战斗、追授「特级英雄」与连队命名。',
  },
  {
    label: '新华日报',
    title: '杨根思：用生命践行「人在阵地在」',
    url: 'http://xh.xhby.net/pc/con/202105/06/content_918770.html',
    note: '「三个不相信」原文与特级英雄事迹。',
  },
  {
    label: '江苏作家网',
    title: '刘香河：味蕾深处是故乡',
    url: 'https://www.jszjw.com/salon/20220715/1657853758861.shtml',
    note: '宣堡小馄饨的皮薄、馅嫩、汤鲜与近百年传承。',
  },
  {
    label: '泰兴市博物馆（中国江苏网报道）',
    title: '博物知旅｜走进泰兴市博物馆，邂逅「南北交融」的千年古邑',
    url: 'https://www.zgjssw.gov.cn/shixianchuanzhen/taizhou/202410/t20241008_8405531.shtml',
    note: '泰兴市博物馆位于古县衙旧址，由名人馆、非遗馆等组成。',
  },
  {
    label: '新华网江苏频道',
    title: '寻味金秋 邂逅泰兴 假日美景美食醉游人',
    url: 'http://js.news.cn/20231004/1aa80ecbf60b44d9b949f36cbff51b9f/c.html',
    note: '泰兴江沙蟹美食旅游节与长江江鲜饮食文化。',
  },
  {
    label: '泰兴市人民政府',
    title: '根思乡举办名特优农产品展销会',
    url: 'http://www.taixing.gov.cn/xwzx/txxw/art/2026/art_0088f8495d4842de864be30175341e5f.html',
    note: '根思乡本土大米、羊肚菌、黑豆、芋头、荞麦面等名特优农产品。',
  },
];

export const PROMPT_EXAMPLES = [
  {
    stage: '01 · 定题',
    title: '先把「想要的感觉」说清楚',
    quote:
      '我要做一个宣传家乡江苏泰兴的电子文创。不要像旅游宣传册，也不要国潮拼贴。它应该像 Apple 发布的一款城市模型：极简、克制、干净，让人第一眼就想伸手转一转。请先不要写代码，先和我一起把方向想清楚。',
    insight:
      '先对齐气质，而不是先要页面。给 AI 一个明确的「不要」，往往比十个形容词更有用。',
  },
  {
    stage: '02 · 结构',
    title: '让 AI 先提方案，再收敛',
    quote:
      '围绕「等距城市」给我 3 种叙事方案：一种按时间、一种按空间、一种按情绪。每种写清楚首页第一屏、核心交互和最终能带走的东西。不要泛泛而谈，用我可以直接验收的标准来比较。',
    insight:
      '让 AI 做选择题而不是填空题，并提前约定「怎么算好」。最终选中的是「空间 + 可寄出的明信片」：七处街区围绕中心银杏，最后导出电子明信片。',
  },
  {
    stage: '03 · 事实',
    title: '内容先核实，再写文案',
    quote:
      '请核验泰兴的以下事实并给出可靠来源：置县时间、银杏之乡与宣堡古银杏数据、常泰长江大桥通车时间与纪录、黄桥提琴产业数据、泰兴花鼓与杖头木偶戏的非遗级别、杨根思事迹、黄桥烧饼与宣堡小馄饨。数据要标明年份；查不到就直说，不要补全。',
    insight:
      '旅游文案最怕「听起来很对」。我在提示词里明确要求来源与年份，并接受了 2026 年黄桥提琴产业的最新口径（全球约 30%）。',
  },
  {
    stage: '04 · 图像',
    title: '把审美翻译成模型能执行的参数',
    quote:
      '用 Doubao-Seedream-5.5 生成 7 张 4:5 透明背景的等距微缩景观。固定一套系统：奶油白陶瓷小岛、45° 等距、柔和晨光、低饱和暖白 + 银杏金 / 青瓷绿 / 少量朱砂红、无文字无人物。每个街区只保留 2–3 个文化线索，不要把「所有东西」都塞进去。',
    insight:
      '固定变量（材质、光线、视角、输出格式）比堆砌「高级感」有用。透明背景由 API 的 background=transparent 控制，提示词只负责画面。',
  },
  {
    stage: '05 · 实现',
    title: '把「好玩」拆成可测试的动作',
    quote:
      '用 Three.js 做一个单文件可运行的等距城市：可拖动旋转、滚轮/双指缩放、点击街区聚焦。选中时街区抬升，出现用着色器揭示的图像浮卡，右侧滑出信息面板。水面用自定义 ShaderMaterial，不要只用纯色平面。所有资源内联，离线打开可用。',
    insight:
      '把「惊艳」拆成相机动画、阴影、材质、着色器、浮卡、信息层六个可独立验收的点。单文件与离线可用是硬约束，不是加分项。',
  },
  {
    stage: '06 · 验收',
    title: '让 AI 生成验收清单，再逐项挑错',
    quote:
      '这是桌面 1440×900 与手机 390×844 的截图。请以挑剔的设计评审身份检查：第一屏是否拥挤、信息面板是否遮挡城市、标签是否重叠、手机底部面板是否可用、夜间模式是否可读、键盘与减少动态效果是否照顾到。请给出具体修改项，不要夸奖。',
    insight:
      '让 AI 从「创作者」切换到「评审者」，是质量提升最快的一步。每轮只解决最影响体验的三个问题。',
  },
];
