/**
 * Data for all seven "enter the district" experiences.
 *
 * Every district follows the same production route:
 *   one Seedream production board → Blender interior (MCP) → WebGPU / TSL.
 * The web engine is shared; only content, lighting palette, spot copy,
 * hotspot coordinates and GLB / board URLs differ.
 */
import qinyunGlb from './assets/qinyun-interior.glb';
import yinxingGlb from './assets/yinxing-interior.glb';
import huangqiaoGlb from './assets/huangqiao-interior.glb';
import jianganGlb from './assets/jiangan-interior.glb';
import wenmaiGlb from './assets/wenmai-interior.glb';
import yanhuoGlb from './assets/yanhuo-interior.glb';
import gensiGlb from './assets/gensi-interior.glb';

import qinyunBoard from './assets/interior/qinyun-board.webp';
import yinxingBoard from './assets/interior/yinxing-board.webp';
import huangqiaoBoard from './assets/interior/huangqiao-board.webp';
import jianganBoard from './assets/interior/jiangan-board.webp';
import wenmaiBoard from './assets/interior/wenmai-board.webp';
import yanhuoBoard from './assets/interior/yanhuo-board.webp';
import gensiBoard from './assets/interior/gensi-board.webp';

export const ENTERABLE_DISTRICTS = new Set([
  'yinxing', 'huangqiao', 'qinyun', 'jiangan', 'wenmai', 'yanhuo', 'gensi',
]);

export function canEnterDistrict(id) {
  return ENTERABLE_DISTRICTS.has(id);
}

const product = (markerY, hitY, targetY, dist) => ({
  marker: [1.15, markerY, 0.86],
  hit: [1.15, hitY, 0.82],
  radius: 1.55,
  view: { target: [1.05, targetY, 0.82], az: 0.64, polar: 1.06, dist },
});

const right = (markerY, hitY, targetY, dist = 6.2, az = 0.02, polar = 1.45) => ({
  marker: [3.55, markerY, -1.15],
  hit: [3.55, hitY, -1.45],
  radius: 1.85,
  view: { target: [3.45, targetY, -1.4], az, polar, dist },
});

const left = (marker, hit, target, dist, polar = 1.12) => ({
  marker,
  hit,
  radius: 2.15,
  view: { target, az: 0.8, polar, dist },
});

export const INTERIORS = {
  qinyun: {
    id: 'qinyun',
    index: '03',
    name: '琴韵坊',
    glb: qinyunGlb,
    board: qinyunBoard,
    loadingKicker: '03 / 琴韵坊 · VIOLIN ATELIER',
    loadingLead: '把一张制作参考，变成可以走进去的街。',
    brandKicker: '03 / 琴韵坊 · 街区内部',
    title: '提琴工坊街',
    scene: { rootName: 'QinyunInterior', setName: 'QinyunInteriorSet', waterName: 'Water_QinyunInterior' },
    look: {},
    warmLights: [
      { pos: [0.2, 1.5, -2.0], base: 10, dist: 8 },
      { pos: [3.5, 1.35, -1.4], base: 5, dist: 6 },
      { pos: [-4.4, 1.65, -3.7], base: 3, dist: 4.5 },
    ],
    spots: {
      violin: {
        id: 'violin', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '黄桥提琴', en: 'A VIOLIN FROM HUANGQIAO',
        marker: [1.15, 2.72, 0.86], hit: [1.15, 1.55, 0.82], radius: 1.55,
        view: { target: [1.05, 1.55, 0.82], az: 0.64, polar: 1.1, dist: 8.7 },
        body: '黄桥被誉为「东方克雷莫纳」：220 余家乐器企业、年产提琴 100 万把，提琴产量占全国 70% 以上、全球约 30%。上世纪 60 年代，几位从上海回乡的制琴工人，把这份手艺种在了这里。',
        points: [['220+ 家', '乐器企业'], ['100 万把', '年产提琴'], ['≈ 30%', '全球提琴来自黄桥']],
        action: '拨动琴弦', effect: 'pluck', short: '试琴', shortEn: 'PLUCK',
      },
      workbench: {
        id: 'workbench', code: '02', kicker: 'WORKBENCH · 制琴工坊',
        title: '一把琴的诞生', en: 'SELECT · BUILD · VARNISH · STRING',
        marker: [3.55, 2.95, -1.15], hit: [3.55, 1.0, -1.45], radius: 1.85,
        view: { target: [3.45, 1.15, -1.4], az: 0.02, polar: 1.45, dist: 6.2 },
        body: '从一块枫木到一把能登台的提琴，要经过选料、拼板、合琴、油漆、装配与调音。檐廊下挂着未上漆的琴身、木料和漆罐，等待最后一次打磨。',
        steps: [['01 选料', '纹理与密度，决定琴的声音底色'], ['02 拼板', '把弧面与厚度留给手工'], ['03 油漆', '琥珀色清漆，一层层叠出光泽'], ['04 装配', '琴弦、琴码与音柱，最后调音']],
        action: '看下一道工序', effect: 'steps', short: '看工序', shortEn: 'CRAFT',
      },
      lake: {
        id: 'lake', code: '03', kicker: 'LAKE · 城市的水面',
        title: '提琴湖', en: 'A LAKE SHAPED LIKE A VIOLIN',
        marker: [-2.75, 0.62, 0.7], hit: [-2.95, 0.15, 0.72], radius: 2.15,
        view: { target: [-2.85, 0.55, 0.55], az: 0.8, polar: 1.12, dist: 9.4 },
        body: '今天的黄桥，有提琴造型的音乐生态湖、琴韵小镇与乐器博物馆；自 2017 年起，「6·21 国际乐器演奏日」中国主会场连续多年落在黄桥。',
        points: [['提琴轮廓', '湖岸写成了琴身的弧线'], ['实时水波', 'TSL / WGSL 在水面上计算涟漪与菲涅尔色'], ['6·21', '国际乐器演奏日，每年 6 月']],
        action: '再投一颗石子', effect: 'ripple', short: '看湖面', shortEn: 'LAKE',
      },
    },
  },

  yinxing: {
    id: 'yinxing', index: '01', name: '银杏里', glb: yinxingGlb, board: yinxingBoard,
    loadingKicker: '01 / 银杏里 · GINKGO GROVE',
    loadingLead: '把一片银杏叶，变成可以走进去的深秋。',
    brandKicker: '01 / 银杏里 · 街区内部', title: '银杏茶院',
    scene: { rootName: 'YinxingInterior', setName: 'YinxingInteriorSet', waterName: 'Water_YinxingInterior' },
    look: {
      skyTop: '#9DBDDC', skyHorizon: '#F7E4B7', background: '#E9DCC2', fog: '#F0E0C2', ground: '#BCAE96',
      hemiSky: '#FFF3DC', hemiGround: '#7D6A4D', hemi: 0.58, sunColor: '#FFDFA0', sun: 3.1, fillColor: '#BCD5FF', fill: 0.3,
      sunPos: [-8, 13, -6], moteColor: '#F3CB76', chipColor: '#E8B44C', sparkColor: '#FFD27D', warmColor: '#FFB766',
      waterDeep: '#234F4A', waterLight: '#9FD5C0', waterGlint: '#D9FFF0',
    },
    warmLights: [
      { pos: [0.2, 1.6, -2.1], base: 9, dist: 8 },
      { pos: [4.05, 1.45, -1.55], base: 6.5, dist: 6 },
      { pos: [-4.4, 1.8, -2.4], base: 3, dist: 5 },
    ],
    spots: {
      tea: {
        id: 'tea', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '银杏茶 · 白果', en: 'GINKGO TEA & WHITE NUTS',
        ...product(2.12, 0.97, 0.97, 7.2),
        body: '泰兴素有「银杏之乡」的美誉。宣堡镇银杏村藏着 9 处古银杏群落：2 株千年古银杏、108 株五百年以上、140 株三百年以上、510 株百年以上古树。银杏果、银杏茶、银杏盆景，也把一棵树的日子，过成了产业与乡愁。',
        points: [['9 处', '古银杏群落'], ['108 株', '五百年以上古树'], ['带回家', '泰兴白果、银杏茶、银杏盆景']],
        action: '斟一盏银杏茶', effect: 'tea', short: '看茶席', shortEn: 'TEA',
      },
      roast: {
        id: 'roast', code: '02', kicker: 'TEA ROAST · 茶焙檐廊',
        title: '一叶银杏茶', en: 'PICK · WITHER · ROAST · DRY',
        ...right(2.95, 1.18, 1.18),
        body: '檐廊下，竹匾摊开金黄的银杏叶；炭火上，铁锅里的叶片慢慢收去水分。采叶、摊晾、炒青、烘焙，最后把一整个秋天装进茶罐。',
        steps: [['01 采叶', '取当年生、色泽匀净的银杏新叶'], ['02 摊晾', '薄薄摊开，让风带走叶面的水汽'], ['03 炒青', '小锅慢炒，把草木气炒成清香'], ['04 烘焙', '低温收干，让清香留得更久']],
        action: '看下一道工序', effect: 'steps', short: '看茶焙', shortEn: 'ROAST',
      },
      tree: {
        id: 'tree', code: '03', kicker: 'OLD GINKGO · 千年银杏',
        title: '古银杏与浅池', en: 'THE OLD GINKGO AND ITS POND',
        ...left([-3.35, 3.95, -1.22], [-3.35, 1.45, -1.22], [-3.0, 1.65, -0.8], 9.8, 1.1),
        body: '宣堡镇银杏村古银杏群落里，「聚仙峰」主干高约 17.3 米。深秋时，村庄、河岸与田野被染成金色；树下的浅池接住落叶，也接住一整个村庄的秋天。',
        points: [['2 株', '千年古银杏'], ['108 株', '五百年以上古树'], ['17.3 米', '「聚仙峰」主干高约']],
        action: '摇一树金叶', effect: 'leaves', short: '看银杏', shortEn: 'GINKGO',
      },
    },
  },

  huangqiao: {
    id: 'huangqiao', index: '02', name: '黄桥镇', glb: huangqiaoGlb, board: huangqiaoBoard,
    loadingKicker: '02 / 黄桥镇 · HUANGQIAO OLD TOWN',
    loadingLead: '把一炉芝麻香，变成可以走进去的街。',
    brandKicker: '02 / 黄桥镇 · 街区内部', title: '黄桥老街 · 炉火',
    scene: { rootName: 'HuangqiaoInterior', setName: 'HuangqiaoInteriorSet', waterName: 'Water_HuangqiaoInterior' },
    look: {
      skyTop: '#A7C0D3', skyHorizon: '#F1D7B5', background: '#E6D9C8', fog: '#EADDCB', ground: '#B2A690',
      hemiSky: '#FFF2DE', hemiGround: '#796956', hemi: 0.6, sunColor: '#FFD9A8', sun: 2.95, fillColor: '#BCD4FF', fill: 0.3,
      sunPos: [-8, 13, -6], moteColor: '#E4C58A', chipColor: '#D6A454', sparkColor: '#FFC678', warmColor: '#FFB45E',
      waterDeep: '#1F4C54', waterLight: '#9DD4CA', waterGlint: '#D8FFF5',
    },
    warmLights: [
      { pos: [0.25, 1.5, -2.0], base: 8, dist: 8 },
      { pos: [4.1, 1.3, -1.7], base: 7.5, dist: 6 },
      { pos: [-2.9, 1.3, 0.7], base: 2.5, dist: 4 },
    ],
    spots: {
      cake: {
        id: 'cake', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '黄桥烧饼', en: 'HUANGQIAO SESAME CAKE',
        ...product(2.25, 1.08, 1.05, 7.6),
        body: '1940 年，黄桥战役打响时，镇上 12 家磨坊、63 家烧饼店日夜赶做；镇外战火纷飞，镇内炉火通红。今天，黄桥烧饼外覆芝麻、色如蟹壳、酥到掉渣，是这座古镇最滚烫的名片。',
        points: [['1940', '战役中的 12 家磨坊与 63 家烧饼店'], ['8 道', '传统工序'], ['2013', '国家地理标志证明商标']],
        action: '掰开一只烧饼', effect: 'crumbs', short: '看烧饼', shortEn: 'CAKE',
      },
      oven: {
        id: 'oven', code: '02', kicker: 'OVEN · 老炉起酥',
        title: '一炉芝麻香', en: 'DOUGH · LARD · SESAME · BAKE',
        ...right(2.95, 1.22, 1.2),
        body: '黄桥烧饼有八道工序、近千年流传；咸、甜、龙虎斗三味，各有各的酥。面团在案板上被擀开、擦酥、包馅、撒满芝麻，再贴进炭火通红的炉膛。',
        steps: [['01 和面', '温水与面粉，揉到光洁有筋'], ['02 擦酥', '猪油与面粉擦成油酥，层层起酥'], ['03 包馅撒麻', '包入咸、甜、龙虎斗三味馅心，表面撒满芝麻'], ['04 入炉烘烤', '老炉炭火逼出蟹壳色']],
        action: '看下一道工序', effect: 'steps', short: '看炉火', shortEn: 'OVEN',
      },
      bridge: {
        id: 'bridge', code: '03', kicker: 'OLD BRIDGE · 古镇水巷',
        title: '黄桥古桥', en: 'CANAL · STONE BRIDGE · LANTERN',
        ...left([-2.9, 2.0, 0.3], [-2.9, 0.85, 0.22], [-2.8, 0.95, 0.25], 9.0, 1.12),
        body: '黄桥建镇于北宋元丰年间，至今已有一千多年。镇上保留 2000 余间明清建筑、24 条古街巷；一条小河道穿过镇子，石拱桥、红灯笼与满街芝麻香一起，把「红、古、绿」讲给来往的人听。',
        points: [['北宋元丰', '建镇已有一千多年'], ['2000+ 间', '明清建筑'], ['24 条', '古街巷']],
        action: '点亮桥头灯', effect: 'lantern', short: '看古桥', shortEn: 'BRIDGE',
      },
    },
  },

  jiangan: {
    id: 'jiangan', index: '04', name: '江岸', glb: jianganGlb, board: jianganBoard,
    loadingKicker: '04 / 江岸 · YANGTZE RIVERFRONT',
    loadingLead: '把一江晨雾，变成可以走进去的岸。',
    brandKicker: '04 / 江岸 · 街区内部', title: '江岸 · 灯塔渡口',
    scene: { rootName: 'JianganInterior', setName: 'JianganInteriorSet', waterName: 'Water_JianganInterior' },
    look: {
      skyTop: '#6D9BC2', skyHorizon: '#F1E0BF', background: '#DCE3E4', fog: '#E3E8E4', fogDensity: 0.011, ground: '#AEB1A8',
      hemiSky: '#F4FAFF', hemiGround: '#7B8180', hemi: 0.66, sunColor: '#FFF3D9', sun: 3.0, fillColor: '#BBD8FF', fill: 0.36,
      sunPos: [-7, 14, -6], moteColor: '#F7F1DC', chipColor: '#E7B56A', sparkColor: '#FFF0C8', warmColor: '#FFC27A',
      waterDeep: '#16516B', waterLight: '#8DC9D6', waterGlint: '#E6F9FF',
    },
    warmLights: [
      { pos: [0.2, 1.6, -2.6], base: 8, dist: 8 },
      { pos: [4.0, 2.4, -1.25], base: 7, dist: 7 },
      { pos: [-2.95, 1.7, -1.35], base: 2.5, dist: 5 },
    ],
    spots: {
      crab: {
        id: 'crab', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '江沙蟹', en: 'RIVER CRAB BY THE YANGTZE',
        ...product(1.95, 0.95, 0.97, 7.5),
        body: '泰兴南濒长江，江岸的秋风里有一口鲜甜。江沙蟹美食旅游节把江边的时令风味摆上桌：蟹笼、姜醋、蒸汽与一江晨雾，都是这座城关于江岸的记忆。',
        points: [['时令', '秋风起，蟹脚痒'], ['江岸', '江沙蟹美食旅游节'], ['江蟹', '蟹笼、姜醋与清蒸']],
        action: '掀开蟹笼', effect: 'steam', short: '看江蟹', shortEn: 'CRAB',
      },
      light: {
        id: 'light', code: '02', kicker: 'LIGHTHOUSE · 江岸灯塔',
        title: '白色灯塔', en: 'A LIGHTHOUSE ON THE QUAY',
        ...right(3.9, 1.95, 1.65, 8.2, 0.12, 1.25),
        body: '江边的芦苇、渡船与落日，保留着这座城缓慢的一面。白色灯塔立在石基上，傍晚时灯室亮起暖光；一边是桥，一边是江。',
        points: [['看什么', '白色灯塔、江岸日落'], ['听什么', '渡船汽笛与江风'], ['怎么逛', '江堤、芦苇、灯塔']],
        action: '旋转灯塔光束', effect: 'beam', short: '看灯塔', shortEn: 'LIGHT',
      },
      bridge: {
        id: 'bridge', code: '03', kicker: 'BRIDGE · 跨江大桥',
        title: '常泰长江大桥', en: 'CHANGTAI YANGTZE RIVER BRIDGE',
        ...left([-2.95, 3.55, -1.35], [-2.95, 1.35, -1.35], [-2.9, 1.35, -1.25], 9.2, 1.12),
        body: '2025 年 9 月 9 日，常泰长江大桥正式通车：主跨 1208 米，是世界最大跨度斜拉桥，也是长江上首座集高速公路、城际铁路、普通公路于一体的过江通道。它把常州与泰兴的通行时间从 1 小时 20 分钟缩短到约 20 分钟。',
        points: [['1208 米', '主跨'], ['10.03 公里', '跨江段全长'], ['约 20 分钟', '常州—泰兴通行']],
        action: '点亮桥灯', effect: 'bridgeLights', short: '看大桥', shortEn: 'BRIDGE',
      },
    },
  },

  wenmai: {
    id: 'wenmai', index: '05', name: '文脉巷', glb: wenmaiGlb, board: wenmaiBoard,
    loadingKicker: '05 / 文脉巷 · LIVING HERITAGE',
    loadingLead: '把一方小戏台，变成可以走进去的街。',
    brandKicker: '05 / 文脉巷 · 街区内部', title: '文脉巷 · 木偶戏台',
    scene: { rootName: 'WenmaiInterior', setName: 'WenmaiInteriorSet', waterName: null },
    look: {
      skyTop: '#9CB7CD', skyHorizon: '#F4DCC2', background: '#E7D7C7', fog: '#EADBC9', ground: '#B4A796',
      hemiSky: '#FFF0E0', hemiGround: '#7D6555', hemi: 0.6, sunColor: '#FFE2B8', sun: 2.95, fillColor: '#BED4FF', fill: 0.32,
      sunPos: [-8, 13, -6], moteColor: '#F0CE90', chipColor: '#D77A5F', sparkColor: '#FFC27D', warmColor: '#FFB25F',
    },
    warmLights: [
      { pos: [0.2, 1.6, -2.0], base: 8, dist: 8 },
      { pos: [3.5, 1.4, -1.5], base: 5, dist: 6 },
      { pos: [-2.95, 1.7, -0.8], base: 6, dist: 6 },
    ],
    spots: {
      puppet: {
        id: 'puppet', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '泰兴杖头木偶', en: 'A ROD PUPPET FROM TAIXING',
        ...product(2.25, 1.2, 1.2, 8.0),
        body: '泰兴杖头木偶戏是江苏省级非遗，鼎盛时全县有一百多个表演队伍。一方戏台上，杖头木偶水袖一甩，便有了悲喜；泰兴非遗馆里，71 项非遗正被新一代重新看见。',
        points: [['省级非遗', '泰兴杖头木偶戏'], ['100+ 支', '鼎盛时表演队伍'], ['71 项', '泰兴非遗项目']],
        action: '让木偶作个揖', effect: 'puppet', short: '看木偶', shortEn: 'PUPPET',
      },
      work: {
        id: 'work', code: '02', kicker: 'WORKSHOP · 木偶工坊',
        title: '一尊木偶的诞生', en: 'CARVE · PAINT · ROD · COSTUME',
        ...right(2.95, 1.18, 1.18),
        body: '工坊的长桌上，放着还没上色的木偶头、刻刀、彩绘碟与绸布。一尊杖头木偶，从选木、雕头，到装上手杆、缝上水袖红袄，要等很多道手工慢慢把它唤醒。',
        steps: [['01 选木', '挑一块纹理细、不开裂的木头'], ['02 雕头', '先雕出眉眼，再修圆脸颊'], ['03 彩绘', '一层层上色，让木偶有了神情'], ['04 装杆缝衣', '装上手杆与机关，缝上水袖与红袄']],
        action: '看下一道工序', effect: 'steps', short: '看工坊', shortEn: 'WORKSHOP',
      },
      stage: {
        id: 'stage', code: '03', kicker: 'STAGE · 花鼓戏台',
        title: '花鼓小戏台', en: 'FLOWER DRUM · RED CURTAIN · STAGE',
        ...left([-2.95, 2.85, -0.8], [-2.95, 1.45, -0.5], [-2.85, 1.5, -0.7], 9.2, 1.12),
        body: '泰兴花鼓是泰兴目前唯一的国家级非遗；它没有鼓——民间艺人以红灯照明，用莲湘和「颠三步」跳出热烈喜庆。小戏台上，红幕、花鼓与莲湘灯，把一百多年的故事讲给今天听。',
        points: [['国家级非遗', '泰兴花鼓'], ['没有鼓', '灯、莲湘与「颠三步」'], ['三四百年', '泰兴花鼓的历史']],
        action: '敲一段花鼓', effect: 'beat', short: '看戏台', shortEn: 'STAGE',
      },
    },
  },

  yanhuo: {
    id: 'yanhuo', index: '06', name: '烟火集', glb: yanhuoGlb, board: yanhuoBoard,
    loadingKicker: '06 / 烟火集 · TAIXING FLAVORS',
    loadingLead: '把一碗热汤，变成可以走进去的清晨。',
    brandKicker: '06 / 烟火集 · 街区内部', title: '烟火集 · 早市长街',
    scene: { rootName: 'YanhuoInterior', setName: 'YanhuoInteriorSet', waterName: null },
    look: {
      skyTop: '#B7B7BD', skyHorizon: '#F8D9A5', background: '#EBDCC4', fog: '#F3E2C7', fogDensity: 0.016, ground: '#B8AC98',
      hemiSky: '#FFF1D9', hemiGround: '#8C6F51', hemi: 0.62, sunColor: '#FFE0AC', sun: 2.95, fillColor: '#CFD8F0', fill: 0.28,
      sunPos: [-8, 13, -6], moteColor: '#F7E3B6', chipColor: '#E6C086', sparkColor: '#FFD07A', warmColor: '#FFB158',
    },
    warmLights: [
      { pos: [0.25, 1.5, -2.0], base: 9, dist: 8 },
      { pos: [3.5, 1.4, -1.5], base: 5, dist: 6 },
      { pos: [-3.0, 1.45, -0.8], base: 6, dist: 7 },
    ],
    spots: {
      wonton: {
        id: 'wonton', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '宣堡小馄饨', en: 'XUANBAO WONTON',
        ...product(2.05, 1.02, 1.0, 7.6),
        body: '泰兴人的早晨，从一只小馄饨、一块烧饼开始。宣堡小馄饨皮薄如纸、汤鲜馅嫩；讲究手工擀皮，传承近百年。所谓烟火气，不过是一碗热的、一块刚出炉的。',
        points: [['近 100 年', '宣堡小馄饨传承'], ['皮薄如纸', '手工擀皮'], ['一城三味', '烧饼、馄饨、白果']],
        action: '添一勺热汤', effect: 'steam', short: '看馄饨', shortEn: 'WONTON',
      },
      wrap: {
        id: 'wrap', code: '02', kicker: 'ROLLING TABLE · 擀皮案板',
        title: '一张馄饨皮', en: 'ROLL · FILL · FOLD · BOIL',
        ...right(2.9, 1.15, 1.15),
        body: '长案上，擀面杖压过一层又一层薄面皮，薄到能透出灯影。肉馅、清汤、葱花与虾皮已经就位；再等一只刚包好的小馄饨，跳进滚开的水里。',
        steps: [['01 擀皮', '反复擀压，薄到能透出灯影'], ['02 制馅', '鲜肉剁细，调出弹嫩的口感'], ['03 包馅', '皮薄馅小，一捏即合'], ['04 下锅', '清汤滚起，撒上葱花与虾皮']],
        action: '看下一道工序', effect: 'steps', short: '看擀皮', shortEn: 'WRAP',
      },
      market: {
        id: 'market', code: '03', kicker: 'MORNING MARKET · 早市长街',
        title: '早市长街', en: 'STEAM · LANTERNS · MORNING STREET',
        ...left([-2.95, 2.35, -0.82], [-2.95, 1.35, -0.82], [-2.85, 1.25, -0.7], 9.1, 1.13),
        body: '一碗热的、一块刚出炉的，让一座城从早餐开始醒来。黄桥烧饼有八道工序、近千年流传；还有粒大饱满的泰兴白果，入粥、入菜、入点心。早市上，蒸笼掀开，白雾就是一天的序言。',
        points: [['8 道', '黄桥烧饼传统工序'], ['1000+ 家', '全国黄桥烧饼店'], ['白果入粥', '泰兴人的早晨']],
        action: '看一盏灯亮起', effect: 'lantern', short: '看早市', shortEn: 'MARKET',
      },
    },
  },

  gensi: {
    id: 'gensi', index: '07', name: '根思里', glb: gensiGlb, board: gensiBoard,
    loadingKicker: '07 / 根思里 · GENSI SPIRIT',
    loadingLead: '把一盏长明灯，变成可以走进去的纪念。',
    brandKicker: '07 / 根思里 · 街区内部', title: '根思里 · 松柏庭院',
    scene: { rootName: 'GensiInterior', setName: 'GensiInteriorSet', waterName: null },
    look: {
      skyTop: '#B8C9D4', skyHorizon: '#EEE3D2', background: '#E3E0D8', fog: '#E8E4DC', ground: '#C9C3B4',
      hemiSky: '#F4F7FF', hemiGround: '#6E7468', hemi: 0.64, sunColor: '#FFF1D4', sun: 2.85, fillColor: '#C5D7FF', fill: 0.34,
      sunPos: [-8, 13, -6], moteColor: '#EEE3C7', chipColor: '#B94A36', sparkColor: '#FFD08A', warmColor: '#FFBC75',
    },
    warmLights: [
      { pos: [0.2, 1.6, -3.4], base: 4, dist: 7 },
      { pos: [3.55, 1.8, -1.25], base: 6.5, dist: 6 },
      { pos: [-4.35, 1.8, -2.2], base: 2.5, dist: 5 },
    ],
    spots: {
      rice: {
        id: 'rice', code: '01', kicker: 'LOCAL CRAFT · 当地特色产物',
        title: '根思新米', en: 'NEW RICE FROM GENSI',
        ...product(2.1, 1.02, 1.02, 7.7),
        body: '根思乡把红色记忆与土地的味道放在同一张桌上。2026 年 12 月，根思乡名特优农产品展销会上，本土大米、羊肚菌、黑豆、芋头、荞麦面等一起亮相。根思新米，是这片土地朴素而踏实的收成。',
        points: [['本土大米', '根思乡名特优农产品'], ['羊肚菌 · 黑豆 · 芋头', '山野与田间的搭配'], ['2026 · 12', '根思乡农产品展销会']],
        action: '捧一捧新米', effect: 'grains', short: '看新米', shortEn: 'RICE',
      },
      lamp: {
        id: 'lamp', code: '02', kicker: 'LONG-LIFE LAMP · 长明灯',
        title: '长明灯', en: 'AN EVER-BURNING LAMP',
        ...right(3.3, 1.7, 1.55, 8.2, 0.12, 1.27),
        body: '长明灯守着一座城的记忆。杨根思 1922 年出生于根思乡，1950 年 11 月在长津湖小高岭战斗中牺牲，年仅 28 岁；1952 年被追授「特级英雄」称号。',
        points: [['3 个「不相信」', '不相信有完不成的任务…'], ['1950 · 长津湖', '小高岭战斗'], ['28 岁', '牺牲时年仅']],
        action: '添一盏灯油', effect: 'flame', short: '长明灯', shortEn: 'LAMP',
      },
      ribbon: {
        id: 'ribbon', code: '03', kicker: 'RED RIBBON · 红绸步道',
        title: '红绸步道', en: 'A RED RIBBON THROUGH THE PINES',
        ...left([-3.0, 2.0, 0.8], [-3.0, 0.8, 0.7], [-2.9, 0.95, 0.4], 8.8, 1.13),
        body: '「不相信有完不成的任务，不相信有克服不了的困难，不相信有战胜不了的敌人。」这三句话从战场传回家乡，成了泰兴人遇事时的一种倔强。松柏之间，红绸起伏如路。',
        points: [['看什么', '杨根思烈士陵园（根思乡宣泰路 49 号）'], ['1952 年', '追授「特级英雄」'], ['传承', '所在连队被命名为「杨根思连」']],
        action: '让红绸起舞', effect: 'ribbon', short: '看红绸', shortEn: 'RIBBON',
      },
    },
  },
};

export const DEFAULT_INTERIOR = INTERIORS.qinyun;
