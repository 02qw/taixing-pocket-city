/**
 * 泰兴 · 掌心小城 —— Three.js 场景（Blender 原生资产版）
 *
 * 静态城市来自 Blender 建模并通过 Blender MCP 导出的 glTF 2.0 (GLB)：
 *   src/assets/taixing-city.glb
 * glTF 2.0 同时兼容 WebGL 与 WebGPU 渲染管线（本页面使用 Three.js WebGLRenderer）。
 * 动态/交互元素仍由 Three.js 与自写 GLSL 承担：江面、浮卡、选择框、落叶、蒸汽、船。
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import cityGlbUrl from './assets/taixing-city.glb';
import {
  BG_VERT, BG_FRAG, WATER_VERT, WATER_FRAG, SHADOW_VERT, SHADOW_FRAG, HOLO_VERT, HOLO_FRAG,
} from './shaders.js';
import { DISTRICTS } from './content.js';

const S = 2.36;
const TILE = 2.16;
const HOLO_Y = 3.36;
const BASE_FRUSTUM = 12.2;
const BASE_AZ = Math.PI / 4;
const BASE_POLAR = Math.atan(Math.sqrt(2));
const CAM_DIST = 42;
const WATER_OBJECTS = ['Water_CenterPool', 'Water_HuangqiaoCanal', 'Water_YinxingPond', 'Water_ParkPond', 'Water_QinyunLake'];

/** 画面锚点：街区中心（世界坐标）与浮签高度（相对街区组原点） */
const DISTRICT_META = {
  yinxing: { gx: 0, gz: -1, label: 2.37 },
  huangqiao: { gx: -1, gz: 0, label: 1.4 },
  qinyun: { gx: 1, gz: 0, label: 2.24 },
  jiangan: { gx: 0, gz: 1, label: 2.58, viewDz: 0.52, viewY: 2.1, zoomMul: 0.88 },
  wenmai: { gx: 1, gz: -1, label: 1.58 },
  yanhuo: { gx: -1, gz: 1, label: 1.41 },
  gensi: { gx: -1, gz: -1, label: 1.96 },
};

const THEME_DAY = {
  bgTop: '#F8F6F1',
  bgBottom: '#ECE8E1',
  bgGold: '#F1D5A4',
  bgTeal: '#D2E4E0',
  bgHalo: '#FFF1D6',
  deep: '#5F9FA0',
  shallow: '#A6D1CD',
  glint: '#FFFFFF',
  hemiSky: '#FFFFFF',
  hemiGround: '#D8CEBF',
  hemiIntensity: 1.35,
  keyColor: '#FFF1DC',
  keyIntensity: 2.25,
  fillColor: '#DDE8FF',
  fillIntensity: 0.5,
  pointIntensity: 0,
  windowIntensity: 0.55,
  lanternIntensity: 0.9,
  lampIntensity: 1.1,
  steamColor: '#FFFFFF',
  shadowOpacity: 0.16,
  exposure: 1.02,
};
const THEME_DUSK = {
  bgTop: '#181C29',
  bgBottom: '#090B12',
  bgGold: '#3A3045',
  bgTeal: '#122632',
  bgHalo: '#27314C',
  deep: '#153440',
  shallow: '#2B5967',
  glint: '#F0C080',
  hemiSky: '#A5B4EA',
  hemiGround: '#1E1A24',
  hemiIntensity: 0.6,
  keyColor: '#FFD2A6',
  keyIntensity: 1.95,
  fillColor: '#6F8CDB',
  fillIntensity: 0.75,
  pointIntensity: 28,
  windowIntensity: 2.1,
  lanternIntensity: 2.5,
  lampIntensity: 2.4,
  steamColor: '#B9B3AA',
  shadowOpacity: 0.34,
  exposure: 1.0,
};

function easeInOutCubic(t) {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}
function clamp(v, a, b) {
  return Math.min(b, Math.max(a, v));
}
function defaultMobileLayout() {
  return window.innerWidth <= 860 && !(window.innerHeight <= 520 && window.innerWidth <= 1000);
}
function dataUrlToArrayBuffer(dataUrl) {
  const base64 = dataUrl.slice(dataUrl.indexOf(',') + 1);
  const bin = atob(base64);
  const len = bin.length;
  const bytes = new Uint8Array(len);
  for (let i = 0; i < len; i += 1) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

export function createTaixingScene({ canvas, callbacks = {} }) {
  const { onSelect = () => {}, onPins = () => {}, onReady = () => {} } = callbacks;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const W = () => window.innerWidth;
  const H = () => window.innerHeight;

  // ---------- Renderer ----------
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(W(), H(), false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = THEME_DAY.exposure;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.autoClear = false;

  // ---------- Scenes & cameras ----------
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 120);
  const bgScene = new THREE.Scene();
  const bgCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const bgUniforms = {
    uTime: { value: 0 },
    uAspect: { value: W() / H() },
    uMouse: { value: new THREE.Vector2() },
    uTop: { value: new THREE.Color(THEME_DAY.bgTop) },
    uBottom: { value: new THREE.Color(THEME_DAY.bgBottom) },
    uGold: { value: new THREE.Color(THEME_DAY.bgGold) },
    uTeal: { value: new THREE.Color(THEME_DAY.bgTeal) },
    uHalo: { value: new THREE.Color(THEME_DAY.bgHalo) },
    uMood: { value: 0 },
  };
  const bgMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2),
    new THREE.ShaderMaterial({ vertexShader: BG_VERT, fragmentShader: BG_FRAG, uniforms: bgUniforms, depthTest: false, depthWrite: false }),
  );
  bgMesh.frustumCulled = false;
  bgScene.add(bgMesh);

  // ---------- Lights ----------
  const hemiLight = new THREE.HemisphereLight(THEME_DAY.hemiSky, THEME_DAY.hemiGround, THEME_DAY.hemiIntensity);
  scene.add(hemiLight);
  const keyLight = new THREE.DirectionalLight(THEME_DAY.keyColor, THEME_DAY.keyIntensity);
  keyLight.position.set(7.5, 13, 8.5);
  keyLight.target.position.set(0, 0.4, 0.4);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(W() < 800 ? 1024 : 2048, W() < 800 ? 1024 : 2048);
  keyLight.shadow.camera.left = -8;
  keyLight.shadow.camera.right = 8;
  keyLight.shadow.camera.top = 8.5;
  keyLight.shadow.camera.bottom = -8.5;
  keyLight.shadow.camera.near = 1;
  keyLight.shadow.camera.far = 42;
  keyLight.shadow.bias = -0.0004;
  keyLight.shadow.normalBias = 0.03;
  keyLight.shadow.radius = 3.2;
  scene.add(keyLight, keyLight.target);
  const fillLight = new THREE.DirectionalLight(THEME_DAY.fillColor, THEME_DAY.fillIntensity);
  fillLight.position.set(-8, 6, -7);
  scene.add(fillLight);
  const warmPoint = new THREE.PointLight(0xffb35e, 0, 18, 2);
  warmPoint.position.set(0.5, 3.4, 1.5);
  scene.add(warmPoint);

  // ---------- JS-side materials (water / shadow / selection / steam / leaves) ----------
  const waterUniforms = {
    uTime: { value: 0 },
    uDeep: { value: new THREE.Color(THEME_DAY.deep) },
    uShallow: { value: new THREE.Color(THEME_DAY.shallow) },
    uGlint: { value: new THREE.Color(THEME_DAY.glint) },
  };
  const waterMat = new THREE.ShaderMaterial({ vertexShader: WATER_VERT, fragmentShader: WATER_FRAG, uniforms: waterUniforms });
  const shadowUniforms = { uOpacity: { value: THEME_DAY.shadowOpacity }, uColor: { value: new THREE.Color('#221c15') } };
  const shadowMat = new THREE.ShaderMaterial({ vertexShader: SHADOW_VERT, fragmentShader: SHADOW_FRAG, uniforms: shadowUniforms, transparent: true, depthWrite: false });

  const world = new THREE.Group();
  scene.add(world);
  const shadowPlane = new THREE.Mesh(new THREE.PlaneGeometry(18, 17), shadowMat);
  shadowPlane.rotation.x = -Math.PI / 2;
  shadowPlane.position.set(0, -0.575, 0.55);
  shadowPlane.renderOrder = -2;
  scene.add(shadowPlane);

  // River surface (GLB has the carved channel & banks; shader plane sits inside them)
  const river = new THREE.Mesh(new THREE.PlaneGeometry(7.86, 1.25, 1, 1), waterMat);
  river.rotation.x = -Math.PI / 2;
  river.position.set(0, 0.012, 4.885);
  scene.add(river);

  // Selection ring + glow (box bars around the lifted tile footprint)
  const ringMat = new THREE.MeshBasicMaterial({ color: '#F1C56C', transparent: true, opacity: 0, depthWrite: false });
  const selectionRing = new THREE.Group();
  {
    const barW = TILE + 0.26;
    const off = TILE / 2 + 0.105;
    const makeBar = (w, d, x, z) => {
      const bar = new THREE.Mesh(new RoundedBoxGeometry(w, 0.035, d, 2, 0.026), ringMat);
      bar.position.set(x, 0.047, z);
      selectionRing.add(bar);
    };
    makeBar(barW, 0.055, 0, off);
    makeBar(barW, 0.055, 0, -off);
    makeBar(0.055, barW - 0.12, off, 0);
    makeBar(0.055, barW - 0.12, -off, 0);
  }
  selectionRing.visible = false;
  scene.add(selectionRing);
  const selectionGlowMat = new THREE.MeshBasicMaterial({ color: '#F1C778', transparent: true, opacity: 0, depthWrite: false });
  const selectionGlow = new THREE.Mesh(new RoundedBoxGeometry(TILE + 0.17, 0.022, TILE + 0.17, 2, 0.17), selectionGlowMat);
  selectionGlow.position.y = 0.016;
  selectionGlow.visible = false;
  scene.add(selectionGlow);

  // Steam puffs (Yanhuo tile) – JS animation, anchored to the Blender geometry
  const steamMat = new THREE.MeshBasicMaterial({ color: '#FFFFFF', transparent: true, opacity: 0.3, depthWrite: false });
  const steamPuffs = [];
  const steamRoot = new THREE.Group();
  scene.add(steamRoot);
  {
    const yanTileX = -S;
    const yanTileZ = S;
    const defs = [
      { x: 0.5, y: 0.9, z: 0.22, phase: 0.3, speed: 0.15, size: 0.085 },
      { x: 0.44, y: 0.9, z: 0.16, phase: 1.9, speed: 0.12, size: 0.07 },
      { x: 0.56, y: 0.9, z: 0.26, phase: 3.1, speed: 0.13, size: 0.075 },
      { x: -0.16, y: 0.82, z: -0.04, phase: 4.4, speed: 0.11, size: 0.07 },
      { x: -0.26, y: 0.82, z: 0.0, phase: 2.4, speed: 0.12, size: 0.06 },
    ];
    for (const d of defs) {
      const puff = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), steamMat.clone());
      puff.position.set(yanTileX + d.x, d.y, yanTileZ + d.z);
      puff.scale.setScalar(0.0001);
      steamRoot.add(puff);
      steamPuffs.push({ mesh: puff, base: new THREE.Vector3(yanTileX + d.x, d.y, yanTileZ + d.z), phase: d.phase, speed: d.speed, size: d.size });
    }
  }

  // Falling ginkgo leaves
  const leafMat = new THREE.MeshStandardMaterial({ color: '#E2A235', roughness: 0.78, metalness: 0, side: THREE.DoubleSide });
  let leaves = null;
  {
    const shape = new THREE.Shape();
    shape.moveTo(0, -0.5);
    shape.bezierCurveTo(-0.3, -0.35, -0.64, 0.0, -0.56, 0.33);
    shape.bezierCurveTo(-0.32, 0.5, -0.08, 0.36, 0, 0.18);
    shape.bezierCurveTo(0.08, 0.36, 0.32, 0.5, 0.56, 0.33);
    shape.bezierCurveTo(0.64, 0.0, 0.3, -0.35, 0, -0.5);
    const geo = new THREE.ShapeGeometry(shape, 8);
    const count = W() < 760 ? 14 : 24;
    const inst = new THREE.InstancedMesh(geo, leafMat, count);
    inst.castShadow = false;
    inst.frustumCulled = false;
    scene.add(inst);
    let seed = 1337;
    const rnd = () => {
      seed = (seed * 16807) % 2147483647;
      return seed / 2147483647;
    };
    const data = [];
    for (let i = 0; i < count; i += 1) {
      data.push({
        x: -4.6 + rnd() * 9.2, y: 0.8 + rnd() * 5.4, z: -3.6 + rnd() * 8.6, phase: rnd() * 10,
        speed: 0.28 + rnd() * 0.25, drift: 0.35 + rnd() * 0.55, size: 0.075 + rnd() * 0.065,
        rx: rnd() * Math.PI, ry: rnd() * Math.PI, rz: rnd() * Math.PI, spin: 0.4 + rnd() * 0.8,
      });
    }
    leaves = { mesh: inst, data, dummy: new THREE.Object3D() };
  }

  // ---------- Hologram image card ----------
  const texLoader = new THREE.TextureLoader();
  const textures = {};
  for (const d of DISTRICTS) {
    const tex = texLoader.load(d.image);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
    textures[d.id] = tex;
  }
  const holoUniforms = {
    map: { value: textures[DISTRICTS[0].id] }, uReveal: { value: 0 }, uTime: { value: 0 },
    uOpacity: { value: 0 }, uSheen: { value: new THREE.Color('#FFE6B0') }, uWarm: { value: new THREE.Color('#FFD9A0') },
  };
  const holoMat = new THREE.ShaderMaterial({
    vertexShader: HOLO_VERT, fragmentShader: HOLO_FRAG, uniforms: holoUniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
  const holo = new THREE.Mesh(new THREE.PlaneGeometry(1.34, 1.675), holoMat);
  holo.visible = false;
  holo.renderOrder = 6;
  scene.add(holo);
  const glowCanvas = document.createElement('canvas');
  glowCanvas.width = 128;
  glowCanvas.height = 128;
  const gctx = glowCanvas.getContext('2d');
  const grd = gctx.createRadialGradient(64, 64, 2, 64, 64, 64);
  grd.addColorStop(0, 'rgba(255,255,255,1)');
  grd.addColorStop(0.35, 'rgba(255,255,255,0.55)');
  grd.addColorStop(1, 'rgba(255,255,255,0)');
  gctx.fillStyle = grd;
  gctx.fillRect(0, 0, 128, 128);
  const glowTex = new THREE.CanvasTexture(glowCanvas);
  const glowMat = new THREE.SpriteMaterial({ map: glowTex, color: '#FFE3AF', transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending });
  const holoGlow = new THREE.Sprite(glowMat);
  holoGlow.scale.set(2.5, 2.9, 1);
  holoGlow.visible = false;
  holoGlow.renderOrder = 5;
  scene.add(holoGlow);

  // ---------- GLB city state ----------
  const tiles = new Map();
  const hitboxes = [];
  let importedMats = {};
  let centerGinkgo = null;
  let centerGinkgoBaseScale = 1;
  const boats = [];
  let cityLoaded = false;
  let readyFired = false;

  // ---------- View / theme state ----------
  const pointer = new THREE.Vector2(-1, -1);
  const parallax = { x: 0, y: 0 };
  const view = {
    anchor: new THREE.Vector3(0, 0.8, 0.55), zoom: 1, sx: W() / 2, sy: H() * 0.52, az: BASE_AZ, polar: BASE_POLAR,
  };
  const goal = { anchor: view.anchor.clone(), zoom: 1, sx: view.sx, sy: view.sy, az: BASE_AZ, polar: BASE_POLAR };
  let tween = null;
  let selectedId = null;
  let hoveredId = null;
  let paused = false;
  let theme = 'day';
  let themeProgress = 0;
  let themeTween = null;
  let holoRevealStart = 0;
  let holoOpacityTarget = 0;
  let ringOpacityTarget = 0;
  let lastTime = performance.now();
  let elapsed = 0;
  const layout = { selected: false, mobile: defaultMobileLayout(), panelW: 404, panelRight: 24, sheetH: 0, topBar: 64 };

  const _up = new THREE.Vector3(0, 1, 0);
  const _right = new THREE.Vector3();
  const _camUp = new THREE.Vector3();
  const _dir = new THREE.Vector3();
  const _target = new THREE.Vector3();
  const _v1 = new THREE.Vector3();
  const _v2 = new THREE.Vector3();
  const _v3 = new THREE.Vector3();
  const _q = new THREE.Quaternion();
  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2();

  function baseFrustum() {
    const aspect = W() / H();
    return BASE_FRUSTUM * Math.max(1, 1 / aspect);
  }

  function computeGoal(id) {
    const w = W();
    const h = H();
    const mobile = Boolean(layout.mobile);
    const g = { anchor: new THREE.Vector3(), zoom: 1, sx: w / 2, sy: h / 2, az: BASE_AZ, polar: BASE_POLAR };
    if (!id) {
      if (mobile) {
        g.anchor.set(0, 0.85, 0.45);
        g.zoom = 0.96;
        g.sx = w / 2;
        g.sy = Math.min(h * 0.61, h - 240);
      } else {
        const introW = Math.min(w * 0.36, 540);
        g.anchor.set(0, 0.78, 0.55);
        g.zoom = 0.9;
        g.sx = (w + introW) / 2 - 16;
        g.sy = h * 0.52;
      }
    } else {
      const meta = DISTRICT_META[id];
      const zmul = meta.zoomMul || 1;
      g.anchor.set(meta.gx * S, meta.viewY ?? 2.28, meta.gz * S + (meta.viewDz || 0));
      g.polar = 0.64;
      if (mobile) {
        const sheet = layout.sheetH || h * 0.62;
        const top = layout.topBar || 60;
        g.zoom = 1.62 * zmul;
        g.sx = w / 2;
        g.sy = top + Math.max(0, h - sheet - top) * 0.5 + 6;
      } else {
        const free = w - (layout.panelW + layout.panelRight + 16);
        g.sx = free * 0.5 + 6;
        g.sy = h * 0.5 + 2;
        g.zoom = (free > 720 ? 1.46 : 1.25) * zmul;
      }
    }
    return g;
  }

  function startTween(goalState, duration = 1050) {
    tween = {
      started: performance.now(),
      duration: reducedMotion ? 1 : duration,
      from: { anchor: view.anchor.clone(), zoom: view.zoom, sx: view.sx, sy: view.sy, az: view.az, polar: view.polar },
      to: { anchor: goalState.anchor.clone(), zoom: goalState.zoom, sx: goalState.sx, sy: goalState.sy, az: goalState.az, polar: goalState.polar },
    };
  }
  function applyGoal(duration = 1050) {
    const g = computeGoal(selectedId);
    goal.anchor.copy(g.anchor);
    goal.zoom = g.zoom;
    goal.sx = g.sx;
    goal.sy = g.sy;
    goal.az = g.az;
    goal.polar = g.polar;
    startTween(goal, duration);
  }

  function updateCamera(dt) {
    const tx = reducedMotion ? 0 : pointer.x;
    const ty = reducedMotion ? 0 : pointer.y;
    parallax.x += (tx - parallax.x) * Math.min(1, dt * 2.2);
    parallax.y += (ty - parallax.y) * Math.min(1, dt * 2.2);
    const pAz = -parallax.x * 0.02;
    const pPolar = -parallax.y * 0.01;
    if (tween) {
      const k = clamp((performance.now() - tween.started) / tween.duration, 0, 1);
      const e = easeInOutCubic(k);
      view.anchor.lerpVectors(tween.from.anchor, tween.to.anchor, e);
      view.zoom = tween.from.zoom + (tween.to.zoom - tween.from.zoom) * e;
      view.sx = tween.from.sx + (tween.to.sx - tween.from.sx) * e;
      view.sy = tween.from.sy + (tween.to.sy - tween.from.sy) * e;
      view.az = tween.from.az + (tween.to.az - tween.from.az) * e;
      view.polar = tween.from.polar + (tween.to.polar - tween.from.polar) * e;
      if (k >= 1) tween = null;
    }
    const w = W();
    const h = H();
    const aspect = w / h;
    const az = view.az + pAz;
    const polar = clamp(view.polar + pPolar, 0.72, 1.13);
    _dir.set(Math.sin(polar) * Math.sin(az), Math.cos(polar), Math.sin(polar) * Math.cos(az)).normalize();
    _v1.copy(_dir).negate();
    _right.crossVectors(_v1, _up).normalize();
    _camUp.crossVectors(_right, _v1).normalize();
    const frustumH = baseFrustum() / view.zoom;
    const px = frustumH / h;
    const dx = view.sx - w / 2;
    const dy = view.sy - h / 2;
    _target.copy(view.anchor).addScaledVector(_right, -dx * px).addScaledVector(_camUp, dy * px);
    camera.position.copy(_target).addScaledVector(_dir, CAM_DIST);
    camera.up.set(0, 1, 0);
    camera.lookAt(_target);
    camera.left = (-frustumH * aspect) / 2;
    camera.right = (frustumH * aspect) / 2;
    camera.top = frustumH / 2;
    camera.bottom = -frustumH / 2;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    bgUniforms.uAspect.value = aspect;
    bgUniforms.uMouse.value.set(parallax.x, parallax.y);
  }

  const tmpA = new THREE.Color();
  const tmpB = new THREE.Color();
  function mixColor(key, target, p) {
    tmpA.set(THEME_DAY[key]);
    tmpB.set(THEME_DUSK[key]);
    target.copy(tmpA).lerp(tmpB, p);
  }
  function applyTheme(progress) {
    const p = clamp(progress, 0, 1);
    mixColor('bgTop', bgUniforms.uTop.value, p);
    mixColor('bgBottom', bgUniforms.uBottom.value, p);
    mixColor('bgGold', bgUniforms.uGold.value, p);
    mixColor('bgTeal', bgUniforms.uTeal.value, p);
    mixColor('bgHalo', bgUniforms.uHalo.value, p);
    bgUniforms.uMood.value = p;
    mixColor('deep', waterUniforms.uDeep.value, p);
    mixColor('shallow', waterUniforms.uShallow.value, p);
    mixColor('glint', waterUniforms.uGlint.value, p);
    mixColor('hemiSky', hemiLight.color, p);
    mixColor('hemiGround', hemiLight.groundColor, p);
    mixColor('keyColor', keyLight.color, p);
    mixColor('fillColor', fillLight.color, p);
    hemiLight.intensity = THREE.MathUtils.lerp(THEME_DAY.hemiIntensity, THEME_DUSK.hemiIntensity, p);
    keyLight.intensity = THREE.MathUtils.lerp(THEME_DAY.keyIntensity, THEME_DUSK.keyIntensity, p);
    fillLight.intensity = THREE.MathUtils.lerp(THEME_DAY.fillIntensity, THEME_DUSK.fillIntensity, p);
    warmPoint.intensity = THREE.MathUtils.lerp(THEME_DAY.pointIntensity, THEME_DUSK.pointIntensity, p);
    shadowUniforms.uOpacity.value = THREE.MathUtils.lerp(THEME_DAY.shadowOpacity, THEME_DUSK.shadowOpacity, p);
    renderer.toneMappingExposure = THREE.MathUtils.lerp(THEME_DAY.exposure, THEME_DUSK.exposure, p);
    steamMat.color.set('#FFFFFF').lerp(new THREE.Color('#B9B3AA'), p);
    for (const s of steamPuffs) s.mesh.material.color.copy(steamMat.color);
    // imported Blender materials: window / lantern / lamp glow
    if (importedMats.WindowWarm) importedMats.WindowWarm.emissiveIntensity = THREE.MathUtils.lerp(THEME_DAY.windowIntensity, THEME_DUSK.windowIntensity, p);
    if (importedMats.LanternWarm) importedMats.LanternWarm.emissiveIntensity = THREE.MathUtils.lerp(THEME_DAY.lanternIntensity, THEME_DUSK.lanternIntensity, p);
    if (importedMats.LampGlow) importedMats.LampGlow.emissiveIntensity = THREE.MathUtils.lerp(THEME_DAY.lampIntensity, THEME_DUSK.lampIntensity, p);
    updateGlowColor();
  }

  function updateGlowColor() {
    const base = new THREE.Color('#FFE3AF').lerp(new THREE.Color('#FFB877'), themeProgress);
    if (selectedId && tiles.has(selectedId)) base.lerp(new THREE.Color(tiles.get(selectedId).district.accent), 0.4);
    glowMat.color.copy(base);
  }

  // ---------- Pointer / camera interaction ----------
  const activePointers = new Map();
  let dragInfo = null;
  let pinchInfo = null;

  function updateNdc(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    ndc.x = ((clientX - rect.left) / rect.width) * 2 - 1;
    ndc.y = -((clientY - rect.top) / rect.height) * 2 + 1;
  }
  function pickDistrict(clientX, clientY) {
    if (!hitboxes.length) return null;
    updateNdc(clientX, clientY);
    raycaster.setFromCamera(ndc, camera);
    const hits = raycaster.intersectObjects(hitboxes, false);
    return hits.length ? hits[0].object.userData.id : null;
  }
  function setHovered(id) {
    if (hoveredId === id) return;
    hoveredId = id;
    canvas.style.cursor = id ? 'pointer' : 'grab';
  }
  function onPointerDown(e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (activePointers.size === 1) {
      dragInfo = { id: e.pointerId, startX: e.clientX, startY: e.clientY, lastX: e.clientX, lastY: e.clientY, moved: false, dragging: false };
      pinchInfo = null;
    } else if (activePointers.size === 2) {
      const pts = [...activePointers.values()];
      pinchInfo = { dist: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y), zoom: view.zoom };
      if (dragInfo) dragInfo.dragging = false;
    }
  }
  function onPointerMove(e) {
    pointer.x = (e.clientX / W()) * 2 - 1;
    pointer.y = (e.clientY / H()) * 2 - 1;
    if (activePointers.has(e.pointerId)) {
      activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (activePointers.size === 2 && pinchInfo) {
        const pts = [...activePointers.values()];
        const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
        const nz = clamp(pinchInfo.zoom * (dist / Math.max(10, pinchInfo.dist)), 0.7, 2.1);
        tween = null;
        view.zoom = nz;
        goal.zoom = nz;
        return;
      }
      if (!dragInfo || dragInfo.id !== e.pointerId) return;
      const dx = e.clientX - dragInfo.lastX;
      const dy = e.clientY - dragInfo.lastY;
      const totalX = e.clientX - dragInfo.startX;
      const totalY = e.clientY - dragInfo.startY;
      if (!dragInfo.moved && Math.hypot(totalX, totalY) > 5) {
        dragInfo.moved = true;
        dragInfo.dragging = true;
        tween = null;
        canvas.style.cursor = 'grabbing';
      }
      if (dragInfo.dragging) {
        view.az = clamp(view.az - dx * 0.0042, BASE_AZ - 0.42, BASE_AZ + 0.42);
        view.polar = clamp(view.polar - dy * 0.003, BASE_POLAR - 0.17, BASE_POLAR + 0.14);
        dragInfo.lastX = e.clientX;
        dragInfo.lastY = e.clientY;
        goal.az = view.az;
        goal.polar = view.polar;
      }
      return;
    }
    if (e.pointerType === 'mouse') setHovered(pickDistrict(e.clientX, e.clientY));
  }
  function onPointerUp(e) {
    if (!activePointers.has(e.pointerId)) return;
    activePointers.delete(e.pointerId);
    try { canvas.releasePointerCapture(e.pointerId); } catch { /* ignore */ }
    if (activePointers.size === 0) {
      if (dragInfo && dragInfo.id === e.pointerId) {
        if (!dragInfo.moved) {
          const id = pickDistrict(e.clientX, e.clientY);
          if (id) {
            const next = id === 'overview' ? null : id;
            onSelect(next, { reselect: Boolean(next && next === selectedId) });
          }
        }
        dragInfo = null;
      }
      pinchInfo = null;
      if (canvas.style.cursor === 'grabbing') canvas.style.cursor = hoveredId ? 'pointer' : 'grab';
    } else if (activePointers.size === 1) {
      const remaining = activePointers.entries().next().value;
      if (remaining) {
        dragInfo = { id: remaining[0], startX: remaining[1].x, startY: remaining[1].y, lastX: remaining[1].x, lastY: remaining[1].y, moved: true, dragging: true };
      }
      pinchInfo = null;
    }
  }
  function onWheel(e) {
    e.preventDefault();
    const factor = Math.exp(-e.deltaY * 0.0012);
    const nz = clamp(view.zoom * factor, 0.7, 2.1);
    tween = null;
    view.zoom = nz;
    goal.zoom = nz;
  }
  function onDoubleClick() { applyGoal(700); }
  function onPointerLeave() {
    if (!dragInfo) {
      setHovered(null);
      pointer.x = 0;
      pointer.y = 0;
    }
  }
  canvas.addEventListener('pointerdown', onPointerDown);
  canvas.addEventListener('pointermove', onPointerMove);
  canvas.addEventListener('pointerup', onPointerUp);
  canvas.addEventListener('pointercancel', onPointerUp);
  canvas.addEventListener('wheel', onWheel, { passive: false });
  canvas.addEventListener('dblclick', onDoubleClick);
  canvas.addEventListener('pointerleave', onPointerLeave);
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());

  // ---------- GLB load ----------
  async function loadCity() {
    try {
      const loader = new GLTFLoader();
      const buffer = dataUrlToArrayBuffer(cityGlbUrl);
      const gltf = await loader.parseAsync(buffer, '');
      const root = gltf.scene;
      world.add(root);
      // Shadows + collect materials
      importedMats = {};
      root.traverse((obj) => {
        if (!obj.isMesh) return;
        obj.castShadow = true;
        obj.receiveShadow = true;
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        for (const m of mats) {
          if (!m) continue;
          if (m.name) importedMats[m.name] = m;
          if (m.isMeshStandardMaterial) {
            m.shadowSide = THREE.FrontSide;
            m.envMapIntensity = 0.8;
          }
        }
      });
      // Water objects -> animated GLSL water
      for (const name of WATER_OBJECTS) {
        const obj = root.getObjectByName(name);
        if (!obj) continue;
        obj.traverse((child) => {
          if (child.isMesh) {
            child.material = waterMat;
            child.castShadow = false;
            child.receiveShadow = false;
          }
        });
      }
      // Emissive material colors (intensity handled in applyTheme)
      if (importedMats.WindowWarm) {
        importedMats.WindowWarm.emissive = new THREE.Color('#FFBF69');
        importedMats.WindowWarm.emissiveIntensity = THEME_DAY.windowIntensity;
      }
      if (importedMats.LanternWarm) {
        importedMats.LanternWarm.emissive = new THREE.Color('#FFA347');
        importedMats.LanternWarm.emissiveIntensity = THEME_DAY.lanternIntensity;
      }
      if (importedMats.LampGlow) {
        importedMats.LampGlow.emissive = new THREE.Color('#FFDB99');
        importedMats.LampGlow.emissiveIntensity = THEME_DAY.lampIntensity;
      }
      // Boats
      for (const [name, phase, speed, amp] of [['Boat_RiverA', 0.2, 0.045, 1.0], ['Boat_RiverB', 1.7, 0.032, 0.7]]) {
        const b = root.getObjectByName(name);
        if (!b) continue;
        boats.push({ obj: b, base: b.position.clone(), baseQuat: b.quaternion.clone(), phase, speed, amp });
      }
      // Center ginkgo
      centerGinkgo = root.getObjectByName('CenterGinkgo');
      if (centerGinkgo) centerGinkgoBaseScale = centerGinkgo.scale.x;
      // Districts
      for (const d of DISTRICTS) {
        const meta = DISTRICT_META[d.id];
        const g = root.getObjectByName(`tile_${d.id}`);
        if (!g) {
          console.warn('[city] missing district group', d.id);
          continue;
        }
        const anchor = new THREE.Object3D();
        anchor.position.set(0, meta.label, 0);
        g.add(anchor);
        const hitbox = new THREE.Mesh(
          new RoundedBoxGeometry(TILE + 0.06, 2.3, TILE + 0.06, 2, 0.12),
          new THREE.MeshBasicMaterial({ visible: false }),
        );
        hitbox.position.set(meta.gx * S, 1.2, meta.gz * S);
        hitbox.userData.id = d.id;
        scene.add(hitbox);
        hitboxes.push(hitbox);
        tiles.set(d.id, { group: g, anchor, meta, x: meta.gx * S, z: meta.gz * S, lift: 0, baseY: g.position.y, district: d, hitbox });
      }
      // Center overview hitbox
      {
        const hitbox = new THREE.Mesh(
          new RoundedBoxGeometry(TILE + 0.06, 2.8, TILE + 0.06, 2, 0.12),
          new THREE.MeshBasicMaterial({ visible: false }),
        );
        hitbox.position.set(0, 1.45, 0);
        hitbox.userData.id = 'overview';
        scene.add(hitbox);
        hitboxes.push(hitbox);
      }
      cityLoaded = true;
      applyTheme(themeProgress);
      if (selectedId) updateGlowColor();
    } catch (error) {
      console.error('[city] Blender GLB load failed', error);
    }
    // Ready handshake (wait two frames so the first paint has happened)
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        if (!readyFired) {
          readyFired = true;
          onReady();
        }
      });
    });
  }

  // ---------- Animation loop ----------
  function animate() {
    if (paused) {
      requestAnimationFrame(animate);
      return;
    }
    const now = performance.now();
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;
    elapsed += dt;

    if (themeTween) {
      const k = clamp((now - themeTween.started) / themeTween.duration, 0, 1);
      themeProgress = themeTween.from + (themeTween.to - themeTween.from) * easeInOutCubic(k);
      applyTheme(themeProgress);
      if (k >= 1) themeTween = null;
    }

    for (const [id, tile] of tiles) {
      if (id === 'overview') continue;
      let target = 0;
      if (selectedId && id === selectedId) target = 0.36;
      else if (hoveredId === id) target = 0.055;
      tile.lift += (target - tile.lift) * Math.min(1, dt * 9);
      tile.group.position.y = tile.baseY + tile.lift;
      if (tile.hitbox) tile.hitbox.position.y = 1.2 + tile.lift;
    }
    if (centerGinkgo) {
      const treeTarget = selectedId ? 0.74 : 1.0;
      const s = centerGinkgo.scale.x + (centerGinkgoBaseScale * treeTarget - centerGinkgo.scale.x) * Math.min(1, dt * 5);
      centerGinkgo.scale.setScalar(s);
    }

    if (selectedId && tiles.has(selectedId)) {
      const tile = tiles.get(selectedId);
      selectionRing.position.x = tile.x;
      selectionRing.position.z = tile.z;
      selectionGlow.position.x = tile.x;
      selectionGlow.position.z = tile.z;
      ringOpacityTarget = 1;
    } else {
      ringOpacityTarget = 0;
    }
    ringMat.opacity += (ringOpacityTarget * 0.96 - ringMat.opacity) * Math.min(1, dt * 8);
    selectionGlowMat.opacity += (ringOpacityTarget * 0.22 - selectionGlowMat.opacity) * Math.min(1, dt * 8);
    selectionRing.visible = ringMat.opacity > 0.01;
    selectionGlow.visible = selectionGlowMat.opacity > 0.01;

    if (selectedId) {
      const meta = DISTRICT_META[selectedId];
      const lift = tiles.has(selectedId) ? tiles.get(selectedId).lift : 0.36;
      _v2.set(meta.gx * S, HOLO_Y + lift, meta.gz * S);
      if (!reducedMotion) _v2.y += Math.sin(elapsed * 1.15) * 0.035;
      holo.position.copy(_v2);
      holo.quaternion.copy(camera.quaternion);
      holo.rotateZ(Math.sin(elapsed * 0.5) * 0.008);
      holoGlow.position.copy(_v2);
      holoGlow.position.y += 0.05;
      const rt = (now - holoRevealStart) / 1000;
      holoUniforms.uReveal.value = reducedMotion ? 1.2 : clamp(rt / 0.95, 0, 1.2);
      holoOpacityTarget = 1;
      holo.visible = true;
      holoGlow.visible = true;
    } else {
      holoOpacityTarget = 0;
    }
    holoUniforms.uOpacity.value += (holoOpacityTarget - holoUniforms.uOpacity.value) * Math.min(1, dt * 8);
    holoUniforms.uTime.value = elapsed;
    if (!selectedId && holoUniforms.uOpacity.value < 0.01) holo.visible = false;
    const glowT = selectedId ? 0.32 + (themeProgress > 0.5 ? 0.3 : 0) : 0;
    glowMat.opacity += (glowT - glowMat.opacity) * Math.min(1, dt * 6);
    if (!selectedId && glowMat.opacity < 0.01) holoGlow.visible = false;

    waterUniforms.uTime.value = elapsed;
    bgUniforms.uTime.value = elapsed;

    for (const s of steamPuffs) {
      s.phase += dt * s.speed;
      const cycle = ((s.phase % 1) + 1) % 1;
      s.mesh.position.copy(s.base);
      s.mesh.position.y += cycle * 0.55;
      s.mesh.position.x += Math.sin(cycle * Math.PI * 2 + s.phase * 3) * 0.035;
      const k = Math.sin(cycle * Math.PI);
      s.mesh.scale.setScalar(Math.max(0.0001, s.size * (0.4 + k * 0.9)));
      s.mesh.material.opacity = 0.28 * k;
    }

    for (const b of boats) {
      b.obj.position.x = b.base.x + Math.sin(elapsed * b.speed + b.phase) * b.amp;
      b.obj.position.z = b.base.z + Math.sin(elapsed * 0.35 + b.phase) * 0.08;
      b.obj.position.y = b.base.y + Math.sin(elapsed * 0.9 + b.phase) * 0.016;
      b.obj.quaternion.copy(b.baseQuat);
      _q.setFromEuler(new THREE.Euler(Math.sin(elapsed * 0.8 + b.phase) * 0.025, Math.sin(elapsed * b.speed + b.phase) * 0.06, 0, 'XYZ'));
      b.obj.quaternion.multiply(_q);
    }

    if (leaves && !reducedMotion) {
      const { mesh, data, dummy } = leaves;
      for (let i = 0; i < data.length; i += 1) {
        const l = data[i];
        l.y -= dt * l.speed;
        if (l.y < 0.4) {
          l.y = 5.4 + Math.random() * 0.7;
          l.x = -4.4 + Math.random() * 8.8;
        }
        dummy.position.set(l.x + Math.sin(elapsed * l.drift + l.phase) * 0.45, l.y, l.z + Math.cos(elapsed * l.drift * 0.6 + l.phase) * 0.25);
        dummy.rotation.set(l.rx + elapsed * l.spin * 0.5, l.ry + elapsed * l.spin, l.rz + elapsed * l.spin * 0.7);
        dummy.scale.setScalar(l.size);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);
      }
      mesh.instanceMatrix.needsUpdate = true;
    }

    updateCamera(dt);

    if (cityLoaded) {
      const w = W();
      const h = H();
      const pins = [];
      for (const [id, tile] of tiles) {
        if (!tile.anchor) continue;
        tile.anchor.getWorldPosition(_v3);
        _v3.project(camera);
        const x = (_v3.x * 0.5 + 0.5) * w;
        const y = (-_v3.y * 0.5 + 0.5) * h;
        let visible = _v3.z > -1 && _v3.z < 1 && x > -40 && x < w + 40 && y > 40 && y < h + 20;
        if (layout.selected) visible = false;
        if (layout.mobile && !layout.selected) visible = visible && y > 130;
        pins.push({ id, x, y, visible });
      }
      onPins(pins);
    }

    renderer.clear();
    renderer.render(bgScene, bgCamera);
    renderer.clearDepth();
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }

  // ---------- Resize ----------
  function resize() {
    const w = W();
    const h = H();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    keyLight.shadow.mapSize.set(w < 800 ? 1024 : 2048, w < 800 ? 1024 : 2048);
    applyGoal(500);
  }
  let resizeTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(resize, 80);
  });

  // ---------- API ----------
  function selectDistrict(id, duration = 1050) {
    selectedId = id || null;
    layout.selected = Boolean(selectedId);
    hoveredId = null;
    if (selectedId) {
      holoUniforms.map.value = textures[selectedId];
      holoRevealStart = performance.now();
      holoUniforms.uReveal.value = reducedMotion ? 1.2 : 0;
      holoUniforms.uOpacity.value = 0;
      holo.visible = true;
      updateGlowColor();
    }
    applyGoal(duration);
  }
  function setLayout(next) {
    Object.assign(layout, next);
    applyGoal(500);
  }
  function setTheme(nextTheme) {
    if (nextTheme === theme) return;
    theme = nextTheme === 'dusk' ? 'dusk' : 'day';
    themeTween = { started: performance.now(), duration: reducedMotion ? 1 : 950, from: themeProgress, to: theme === 'dusk' ? 1 : 0 };
    updateGlowColor();
  }
  function setHover(id) { setHovered(id); }
  function forceHover(id) {
    if (!id) {
      hoveredId = null;
      return;
    }
    hoveredId = id;
  }

  // initial camera
  applyGoal(1);
  view.anchor.copy(goal.anchor);
  view.zoom = goal.zoom;
  view.sx = goal.sx;
  view.sy = goal.sy;
  view.az = goal.az;
  view.polar = goal.polar;
  tween = null;
  applyTheme(0);
  updateCamera(1);
  animate();
  if (document.fonts && document.fonts.ready) {
    // If the page background/fonts finish later, no visual dependency here.
  }
  loadCity();

  return {
    selectDistrict,
    setLayout,
    setTheme,
    setHover,
    forceHover,
    resize,
    setPaused(next) {
      paused = Boolean(next);
      if (!paused) lastTime = performance.now();
    },
    getDistrictScreenPoint(id) {
      const meta = DISTRICT_META[id];
      if (!meta) return null;
      const lift = tiles.has(id) ? tiles.get(id).lift : 0;
      const v = new THREE.Vector3(meta.gx * S, 0.8 + lift, meta.gz * S).project(camera);
      return { x: (v.x * 0.5 + 0.5) * W(), y: (-v.y * 0.5 + 0.5) * H() };
    },
    debugState() {
      const hp = holo.position.clone().project(camera);
      const holoScreen = { x: (hp.x * 0.5 + 0.5) * W(), y: (-hp.y * 0.5 + 0.5) * H(), z: hp.z };
      return {
        selectedId, loaded: cityLoaded,
        tiles: [...tiles.entries()].map(([id, t]) => ({ id, lift: +t.lift.toFixed(3), y: +t.group.position.y.toFixed(3), baseY: t.baseY, name: t.group.name, parent: t.group.parent && t.group.parent.name })),
        holo: { pos: holo.position.toArray().map((v) => +v.toFixed(2)), visible: holo.visible, opacity: +holoUniforms.uOpacity.value.toFixed(2), screen: holoScreen },
        viewZoom: +view.zoom.toFixed(2), layout: { ...layout },
        ring: { pos: selectionRing.position.toArray().map((v) => +v.toFixed(2)), opacity: +ringMat.opacity.toFixed(2), visible: selectionRing.visible },
        gltfChildren: world.children.map((c) => c.name),
      };
    },
    dispose() {
      canvas.removeEventListener('pointerdown', onPointerDown);
      canvas.removeEventListener('pointermove', onPointerMove);
      canvas.removeEventListener('pointerup', onPointerUp);
      canvas.removeEventListener('pointercancel', onPointerUp);
      canvas.removeEventListener('wheel', onWheel);
      canvas.removeEventListener('dblclick', onDoubleClick);
      canvas.removeEventListener('pointerleave', onPointerLeave);
      renderer.dispose();
    },
  };
}
