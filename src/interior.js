/**
 * 七个街区「走进街区」—— 共享的 Blender 内景 + WebGPU / TSL 交互引擎
 *
 * 数据流（每个街区完全相同）：
 *   1 张 Seedream 制作参考板 → Blender / MCP 建模 → 每街区一个 GLB
 *   → WebGPURenderer（WebGPU 优先，WebGL2 回退）→ TSL / Bloom / 交互。
 *
 * 场景配置在 interior-data.js：加载页文案、参考板、GLB、光照色板、
 * 三个热点的文案/坐标/视角与交互效果。本文件只保留一套共享引擎。
 */
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import {
  pass, time, color, positionWorld, positionLocal, sin, cos, mix, uniform, vec3, vec2, float,
  smoothstep, exp, abs, clamp, max,
} from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { INTERIORS, ENTERABLE_DISTRICTS, canEnterDistrict } from './interior-data.js';

export { ENTERABLE_DISTRICTS, canEnterDistrict };

const $ = (id) => document.getElementById(id);
const clampNum = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

const DAY_LOOK = {
  skyTop: '#8fb8d1', skyHorizon: '#f2dfc2', background: '#dfd4c1', fog: '#e4d6c0', fogDensity: 0.0135,
  ground: '#b7ab98', hemiSky: '#fff7e8', hemiGround: '#786b5c', hemi: 0.62,
  sunColor: '#ffe6bf', sun: 3.0, fillColor: '#bcd4ff', fill: 0.34, sunPos: [-8, 13, -7],
  exposure: 1.0, moteColor: '#f1ca7b', chipColor: '#d9ad64', sparkColor: '#ffcf86', warmColor: '#ffbd73',
  waterDeep: '#1a4d59', waterLight: '#9bd8ce', waterGlint: '#d6fff3',
};
const DUSK_LOOK = {
  skyTop: '#172132', skyHorizon: '#3e3343', background: '#22242c', fog: '#262830',
  ground: '#24252c', hemiSky: '#a5b4ee', hemiGround: '#1e1a25', hemi: 0.46,
  sunColor: '#ffc08a', sun: 1.65, fillColor: '#6d86d8', fill: 0.62, exposure: 0.95,
  warmMultiplier: 1.8, windowEmissive: 2.0, lanternEmissive: 2.4, lampEmissive: 2.5,
};
const DAY_EMISSIVE = { WindowWarm: 1.0, LanternWarm: 1.65, LampGlow: 1.8, OvenGlow: 1.8, FlameGlow: 2.0, GlassCool: 0.55 };
const DUSK_EMISSIVE = { WindowWarm: 2.0, LanternWarm: 2.4, LampGlow: 2.5, OvenGlow: 2.7, FlameGlow: 2.8, GlassCool: 0.9 };

const CHIP_MODES = {
  chips: { spread: 0.8, spreadZ: 0.5, up: 0.95, upVar: 0.15, vx: 2.2, vy: 1.0, vyVar: 1.7, vz: 1.7, gravity: 2.6, life: 1.2, lifeVar: 0.6, size: 0.035, sizeVar: 0.055, color: null },
  steam: { spread: 0.5, spreadZ: 0.4, up: 0.25, upVar: 0.1, vx: 0.5, vy: 0.45, vyVar: 0.85, vz: 0.5, gravity: -0.7, life: 1.35, lifeVar: 0.4, size: 0.045, sizeVar: 0.06, color: '#f7f4ec' },
  leaves: { spread: 1.5, spreadZ: 1.3, up: 0.7, upVar: 0.3, vx: 2.5, vy: 0.55, vyVar: 1.5, vz: 1.8, gravity: 1.15, life: 1.5, lifeVar: 0.5, size: 0.055, sizeVar: 0.06, color: null },
  grains: { spread: 0.6, spreadZ: 0.5, up: 0.15, upVar: 0.08, vx: 1.25, vy: 0.45, vyVar: 0.95, vz: 1.0, gravity: 2.3, life: 1.0, lifeVar: 0.4, size: 0.026, sizeVar: 0.024, color: '#f1e7cf' },
  spark: { spread: 0.75, spreadZ: 0.55, up: 0.25, upVar: 0.12, vx: 0.9, vy: 0.35, vyVar: 0.85, vz: 0.7, gravity: 0.5, life: 0.9, lifeVar: 0.7, size: 0.025, sizeVar: 0.038, color: null },
};
const EFFECTS = {
  pluck: { sound: 'violin', mode: 'spark' },
  steps: { sound: 'tap', mode: 'chips' },
  ripple: { sound: 'water', mode: null },
  tea: { sound: 'steam', mode: 'steam' },
  steam: { sound: 'steam', mode: 'steam' },
  crumbs: { sound: 'tap', mode: 'chips' },
  leaves: { sound: 'chime', mode: 'leaves' },
  grains: { sound: 'shaker', mode: 'grains' },
  lantern: { sound: 'chime', mode: 'spark' },
  bridgeLights: { sound: 'chord', mode: 'spark' },
  beam: { sound: 'chord', mode: 'spark' },
  flame: { sound: 'lowChime', mode: 'spark' },
  ribbon: { sound: 'chime', mode: 'leaves' },
  puppet: { sound: 'woodblock', mode: 'spark' },
  beat: { sound: 'drum', mode: 'spark' },
};

export function createInteriorExperience(callbacks = {}) {
  const {
    onEnterStart = () => {},
    onOpen = () => {},
    onClose = () => {},
    getTheme = () => 'day',
  } = callbacks;

  const loadingEl = $('interiorLoading');
  const overlayEl = $('interiorExperience');
  const canvas = $('interiorCanvas');
  const loadingImg = $('interiorLoadingImg');
  const loadingBar = $('interiorLoadingBar');
  const loadingPct = $('interiorLoadingPct');
  const loadingStage = $('interiorLoadingStage');
  const loadingNote = $('interiorLoadingNote');
  const loadingKicker = $('interiorLoadingKicker');
  const loadingLead = $('interiorLoadingLead');
  const loadingTitle = $('interiorLoadingTitle');
  const brandKicker = $('interiorBrandKicker');
  const interiorTitle = $('interiorTitle');
  const actionsEl = $('interiorActions');
  const panelEl = $('interiorPanel');
  const panelKicker = $('interiorPanelKicker');
  const panelCode = $('interiorPanelCode');
  const panelTitle = $('interiorPanelTitle');
  const panelEn = $('interiorPanelEn');
  const panelBody = $('interiorPanelBody');
  const panelPoints = $('interiorPanelPoints');
  const panelAction = $('interiorPanelAction');
  const markersEl = $('interiorMarkers');
  const backendBadge = $('interiorBackend');
  const backendNote = $('interiorBackendNote');

  const state = {
    entering: false,
    open: false,
    error: false,
    built: false,
    building: null,
    token: 0,
    activeSpot: null,
    activeStep: 0,
    pulseSpot: null,
    theme: getTheme() === 'dusk' ? 'dusk' : 'day',
    backend: 'unknown',
    sceneInited: false,
    entryId: null,
    sceneId: null,
  };

  const cfgOf = (id = state.entryId) => INTERIORS[id] || INTERIORS.qinyun;
  const spotsOf = (id = state.entryId) => cfgOf(id).spots;
  function lookFor(theme = state.theme, id = state.entryId) {
    const base = { ...DAY_LOOK, ...(cfgOf(id).look || {}) };
    if (theme === 'dusk') return { ...base, ...DUSK_LOOK };
    return { ...base, warmMultiplier: 1, windowEmissive: 1.0, lanternEmissive: 1.65, lampEmissive: 1.8 };
  }

  // three.js / WebGPU scene objects
  let renderer = null;
  let post = null;
  let scene = null;
  let camera = null;
  let interiorRoot = null;
  let interiorSet = null;
  let waterMesh = null;
  let waterMaterial = null;
  let hemiLight = null;
  let sunLight = null;
  let fillLight = null;
  let warmLights = [];
  let sparkLight = null;
  let groundMat = null;
  let skyMat = null;
  let skyTop = null;
  let skyHorizon = null;
  let materials = {};
  let raycaster = null;
  let markerButtons = new Map();
  let motes = null;
  let chips = null;
  let loopRunning = false;

  const waterU = {
    rippleOrigin: uniform(new THREE.Vector2(0, 0)),
    rippleAge: uniform(10.0),
  };

  // camera
  const HOME = { target: new THREE.Vector3(0.15, 1.55, -0.35), az: 0.78, polar: 1.1, dist: 15.8 };
  const cam = {
    target: HOME.target.clone(),
    az: HOME.az,
    polar: HOME.polar,
    dist: HOME.dist,
    goalTarget: HOME.target.clone(),
    goalAz: HOME.az,
    goalPolar: HOME.polar,
    goalDist: HOME.dist,
  };
  let panelOpen = false;
  let pan = 0;

  // pointer
  const activePointers = new Map();
  let dragInfo = null;
  let pinchInfo = null;
  let hoverCheckAt = 0;
  let hoverSpot = null;

  // effects
  let pulseLight = 0;
  let pulseKind = '';
  let chipClock = 0;
  let chipSeed = 1;
  let audioCtx = null;
  let lastFrame = performance.now();
  let elapsed = 0;

  // -------------------------------------------------------------------------
  // Panel content
  // -------------------------------------------------------------------------
  function spotMarkup(spot) {
    panelCode.textContent = spot.code;
    panelKicker.textContent = spot.kicker;
    panelTitle.textContent = spot.title;
    panelEn.textContent = spot.en;
    panelBody.textContent = spot.body;
    if (spot.steps && spot.steps.length) {
      panelPoints.innerHTML = spot.steps
        .map(
          (p, i) =>
            `<button type="button" class="interior-step${i === state.activeStep ? ' is-active' : ''}" data-step="${i}"><span>${p[0]}</span><small>${p[1]}</small></button>`,
        )
        .join('');
      panelAction.textContent = spot.action || '看下一道工序';
      panelPoints.querySelectorAll('.interior-step').forEach((btn) => {
        btn.addEventListener('click', () => {
          state.activeStep = Number(btn.dataset.step);
          updateStepsPanel();
          const active = spotsOf()[state.activeSpot];
          if (active) runEffect(active, { withSound: true, manual: false });
        });
      });
    } else {
      panelPoints.innerHTML = (spot.points || [])
        .map((p) => `<div class="interior-fact"><b>${p[0]}</b><span>${p[1]}</span></div>`)
        .join('');
      panelAction.textContent = spot.action || '';
    }
  }

  function updateStepsPanel() {
    panelPoints.querySelectorAll('.interior-step').forEach((btn) => {
      btn.classList.toggle('is-active', Number(btn.dataset.step) === state.activeStep);
    });
  }

  function openPanel(spotId) {
    const spot = spotsOf()[spotId];
    if (!spot) return;
    state.activeSpot = spotId;
    state.activeStep = 0;
    spotMarkup(spot);
    panelOpen = true;
    panelEl.classList.add('is-open');
    panelEl.setAttribute('aria-hidden', 'false');
    overlayEl.classList.add('has-panel');
    if (actionsEl) actionsEl.querySelectorAll('.interior-action[data-spot]').forEach((btn) => {
      btn.classList.toggle('is-active', btn.dataset.spot === spotId);
    });
    cam.goalTarget.set(...spot.view.target);
    cam.goalAz = spot.view.az;
    cam.goalPolar = spot.view.polar;
    cam.goalDist = spot.view.dist * (window.innerWidth <= 760 ? 1.55 : 1);
    playForSpot(spotId, true);
  }

  function closePanel(resetView = true) {
    panelOpen = false;
    state.activeSpot = null;
    panelEl.classList.remove('is-open');
    panelEl.setAttribute('aria-hidden', 'true');
    overlayEl.classList.remove('has-panel');
    if (actionsEl) actionsEl.querySelectorAll('.interior-action[data-spot]').forEach((btn) => btn.classList.remove('is-active'));
    if (resetView) {
      cam.goalTarget.copy(HOME.target);
      cam.goalAz = HOME.az;
      cam.goalPolar = HOME.polar;
      cam.goalDist = HOME.dist;
    }
  }

  // -------------------------------------------------------------------------
  // Audio (only after a user gesture)
  // -------------------------------------------------------------------------
  function ensureAudio() {
    try {
      if (!audioCtx) {
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return null;
        audioCtx = new Ctx();
      }
      if (audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});
      return audioCtx;
    } catch {
      return null;
    }
  }

  function violinTone(freq, when = 0, dur = 1.35, gainValue = 0.075) {
    const ctx = ensureAudio();
    if (!ctx) return;
    const t0 = ctx.currentTime + when;
    const amp = ctx.createGain();
    amp.gain.setValueAtTime(0.0001, t0);
    amp.gain.exponentialRampToValueAtTime(gainValue, t0 + 0.08);
    amp.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(2600, t0);
    filter.frequency.exponentialRampToValueAtTime(1500, t0 + dur);
    filter.Q.value = 0.8;
    // bowed string: two slightly detuned saw/triangle oscillators
    const o1 = ctx.createOscillator();
    o1.type = 'sawtooth';
    o1.frequency.setValueAtTime(freq, t0);
    const o2 = ctx.createOscillator();
    o2.type = 'triangle';
    o2.frequency.setValueAtTime(freq * 1.003, t0);
    const vib = ctx.createOscillator();
    vib.type = 'sine';
    vib.frequency.value = 5.4;
    const vibGain = ctx.createGain();
    vibGain.gain.value = freq * 0.0045;
    vib.connect(vibGain);
    vibGain.connect(o1.frequency);
    vibGain.connect(o2.frequency);
    const g2 = ctx.createGain();
    g2.gain.value = 0.42;
    o1.connect(filter);
    o2.connect(g2);
    g2.connect(filter);
    filter.connect(amp);
    amp.connect(ctx.destination);
    const start = t0;
    const end = t0 + dur + 0.05;
    [o1, o2, vib].forEach((o) => o.start(start));
    [o1, o2, vib].forEach((o) => o.stop(end));
  }

  function playViolinPhrase() {
    const notes = [329.63, 392.0, 440.0, 587.33]; // E4 G4 A4 D5
    notes.forEach((f, i) => violinTone(f, i * 0.16, 1.35, 0.072));
  }

  function playTap() {
    const ctx = ensureAudio();
    if (!ctx) return;
    const t0 = ctx.currentTime;
    const o = ctx.createOscillator();
    o.type = 'sine';
    o.frequency.setValueAtTime(220, t0);
    o.frequency.exponentialRampToValueAtTime(92, t0 + 0.12);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.05, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.18);
    o.connect(g);
    g.connect(ctx.destination);
    o.start(t0);
    o.stop(t0 + 0.2);
  }

  function playWaterPlink() {
    const ctx = ensureAudio();
    if (!ctx) return;
    const t0 = ctx.currentTime;
    for (const [delay, freq] of [[0, 760], [0.055, 980]]) {
      const o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.setValueAtTime(freq, t0 + delay);
      o.frequency.exponentialRampToValueAtTime(freq * 1.35, t0 + delay + 0.06);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t0 + delay);
      g.gain.exponentialRampToValueAtTime(0.028, t0 + delay + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + delay + 0.55);
      o.connect(g);
      g.connect(ctx.destination);
      o.start(t0 + delay);
      o.stop(t0 + delay + 0.6);
    }
  }

  function playSoftChime(freqs = [523.25, 659.25, 783.99], gap = 0.09, dur = 1.25, gainValue = 0.027) {
    const ctx = ensureAudio();
    if (!ctx) return;
    freqs.forEach((freq, i) => {
      const t0 = ctx.currentTime + i * gap;
      const o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.setValueAtTime(freq, t0);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.exponentialRampToValueAtTime(gainValue, t0 + 0.025);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g);
      g.connect(ctx.destination);
      o.start(t0);
      o.stop(t0 + dur + 0.05);
    });
  }

  function noiseBurst(duration = 0.4, gainValue = 0.022, freq = 1400, type = 'highpass', q = 0.7) {
    const ctx = ensureAudio();
    if (!ctx) return;
    const len = Math.max(1, Math.floor(ctx.sampleRate * duration));
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i += 1) data[i] = Math.random() * 2 - 1;
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const filter = ctx.createBiquadFilter();
    filter.type = type;
    filter.frequency.value = freq;
    filter.Q.value = q;
    const g = ctx.createGain();
    const t0 = ctx.currentTime;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(gainValue, t0 + 0.025);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    src.connect(filter);
    filter.connect(g);
    g.connect(ctx.destination);
    src.start(t0);
    src.stop(t0 + duration + 0.02);
  }

  function playWoodblock() {
    const ctx = ensureAudio();
    if (!ctx) return;
    for (const [delay, freq] of [[0, 430], [0.11, 610]]) {
      const t0 = ctx.currentTime + delay;
      const o = ctx.createOscillator();
      o.type = 'triangle';
      o.frequency.setValueAtTime(freq, t0);
      o.frequency.exponentialRampToValueAtTime(freq * 0.72, t0 + 0.06);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.045, t0);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.16);
      o.connect(g);
      g.connect(ctx.destination);
      o.start(t0);
      o.stop(t0 + 0.18);
    }
  }

  function playDrum() {
    const ctx = ensureAudio();
    if (!ctx) return;
    const t0 = ctx.currentTime;
    for (const [delay, freq] of [[0, 130], [0.16, 108]]) {
      const o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.setValueAtTime(freq, t0 + delay);
      o.frequency.exponentialRampToValueAtTime(58, t0 + delay + 0.2);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t0 + delay);
      g.gain.exponentialRampToValueAtTime(0.08, t0 + delay + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + delay + 0.32);
      o.connect(g);
      g.connect(ctx.destination);
      o.start(t0 + delay);
      o.stop(t0 + delay + 0.34);
    }
    noiseBurst(0.12, 0.022, 500, 'lowpass', 0.7);
  }

  function playEffectSound(kind) {
    switch (kind) {
      case 'violin': playViolinPhrase(); break;
      case 'tap': playTap(); break;
      case 'water': playWaterPlink(); break;
      case 'steam': noiseBurst(0.55, 0.018, 1200, 'bandpass', 0.6); playSoftChime([392.0], 0, 0.8, 0.014); break;
      case 'chime': playSoftChime(); break;
      case 'shaker': noiseBurst(0.14, 0.022, 2600, 'highpass', 0.7); noiseBurst(0.1, 0.015, 2200, 'highpass', 0.7); break;
      case 'chord': playSoftChime([261.63, 329.63, 392.0], 0.1, 1.5, 0.022); break;
      case 'lowChime': playSoftChime([220.0, 261.63], 0.14, 1.4, 0.026); break;
      case 'woodblock': playWoodblock(); break;
      case 'drum': playDrum(); break;
      default: break;
    }
  }

  // -------------------------------------------------------------------------
  // Effects
  // -------------------------------------------------------------------------
  function triggerRipple(x, z, withSound = true) {
    if (!waterMesh || !waterMaterial) return false;
    waterU.rippleOrigin.value.set(x, z);
    waterU.rippleAge.value = 0.0;
    if (withSound) playWaterPlink();
    return true;
  }

  function burstChips(power = 1, mode = 'chips') {
    if (!chips) return;
    const spec = CHIP_MODES[mode] || CHIP_MODES.chips;
    const spot = spotsOf()[state.pulseSpot || state.activeSpot];
    const base = spot ? spot.hit : [1.15, 1.0, 0.82];
    const cfg = cfgOf();
    chipClock = Math.max(1.1, spec.life + spec.lifeVar);
    chipSeed += 1;
    const src = chips.userData;
    const rng = (() => {
      let s = chipSeed * 9301 + 49297;
      return () => {
        s = (s * 9301 + 49297) % 233280;
        return s / 233280;
      };
    })();
    const lift = mode === 'steam' ? 0.15 : mode === 'leaves' ? 0.55 : 0.08;
    for (const chip of src.parts) {
      chip.pos.set(base[0] + (rng() - 0.5) * spec.spread, base[1] + lift + rng() * spec.upVar, base[2] + (rng() - 0.5) * spec.spreadZ);
      chip.vel.set((rng() - 0.5) * spec.vx, spec.vy + rng() * spec.vyVar, (rng() - 0.5) * spec.vz);
      chip.life = spec.life + rng() * spec.lifeVar;
      chip.max = chip.life;
      chip.gravity = spec.gravity;
      chip.rot.set(rng() * 3, rng() * 3, rng() * 3);
      chip.spin = (rng() - 0.5) * 8;
      chip.size = (spec.size + rng() * spec.sizeVar) * power;
    }
    if (src.mat) {
      const c = spec.color || (mode === 'spark' ? cfg.look.sparkColor : null) || cfg.look.chipColor || DAY_LOOK.chipColor;
      src.mat.color.set(c);
    }
  }

  function runEffect(spot, { withSound = false, manual = false } = {}) {
    if (!spot) return;
    state.pulseSpot = spot.id;
    pulseKind = spot.effect || 'spark';
    const cfg = cfgOf();
    if (spot.effect === 'steps') {
      if (manual && spot.steps && spot.steps.length) {
        state.activeStep = (state.activeStep + 1) % spot.steps.length;
        updateStepsPanel();
      }
      burstChips(1, 'chips');
      if (withSound) playEffectSound('tap');
      pulseLight = 0.85;
      ringRippleAround(spot.id);
      return;
    }
    if (spot.effect === 'ripple') {
      const hit = spot.hit;
      const ok = triggerRipple(hit[0] + (Math.random() - 0.5) * 0.7, hit[2] + (Math.random() - 0.5) * 0.5, withSound);
      if (!ok && withSound) playEffectSound('chime');
      pulseLight = 0.9;
      ringRippleAround(spot.id);
      return;
    }
    const fx = EFFECTS[spot.effect] || { sound: null, mode: 'spark' };
    if (fx.mode) burstChips(spot.effect === 'pluck' ? 1.1 : 1, fx.mode);
    if (withSound && fx.sound) playEffectSound(fx.sound);
    pulseLight = spot.effect === 'pluck' ? 1.25 : 0.95;
    ringRippleAround(spot.id);
  }

  function playForSpot(spotId, withSound) {
    runEffect(spotsOf()[spotId], { withSound, manual: false });
  }

  function ringRippleAround(spotId) {
    const btn = markerButtons.get(spotId);
    if (!btn) return;
    btn.classList.remove('is-pinging');
    // restart the CSS animation
    void btn.offsetWidth;
    btn.classList.add('is-pinging');
  }

  // -------------------------------------------------------------------------
  // Scene setup
  // -------------------------------------------------------------------------
  function dataUrlToArrayBuffer(dataUrl) {
    const base64 = dataUrl.slice(dataUrl.indexOf(',') + 1);
    const bin = atob(base64);
    const len = bin.length;
    const bytes = new Uint8Array(len);
    for (let i = 0; i < len; i += 1) bytes[i] = bin.charCodeAt(i);
    return bytes.buffer;
  }

  function updateTheme(name) {
    const dusk = name === 'dusk';
    state.theme = dusk ? 'dusk' : 'day';
    overlayEl.dataset.theme = state.theme;
    if (!scene) return;
    const lk = lookFor(state.theme);
    if (scene.background && scene.background.isColor) scene.background.set(lk.background);
    if (scene.fog) {
      scene.fog.color.set(lk.fog);
      scene.fog.density = lk.fogDensity;
    }
    if (skyTop && skyHorizon) {
      skyTop.value.set(lk.skyTop);
      skyHorizon.value.set(lk.skyHorizon);
    }
    if (groundMat) groundMat.color.set(lk.ground);
    if (hemiLight) {
      hemiLight.color.set(lk.hemiSky);
      hemiLight.groundColor.set(lk.hemiGround);
      hemiLight.intensity = lk.hemi;
    }
    if (sunLight) {
      sunLight.color.set(lk.sunColor);
      sunLight.intensity = lk.sun;
    }
    if (fillLight) {
      fillLight.color.set(lk.fillColor);
      fillLight.intensity = lk.fill;
    }
    const warmMultiplier = dusk ? (lk.warmMultiplier || 1.8) : 1;
    warmLights.forEach((l) => {
      l.intensity = (l.userData.base || 10) * warmMultiplier;
      l.color.set(dusk ? '#ffb066' : lk.warmColor);
    });
    if (sparkLight) sparkLight.color.set(lk.sparkColor);
    if (renderer) renderer.toneMappingExposure = lk.exposure;
    const emissive = dusk ? DUSK_EMISSIVE : DAY_EMISSIVE;
    const overrides = {
      WindowWarm: lk.windowEmissive,
      LanternWarm: lk.lanternEmissive,
      LampGlow: lk.lampEmissive,
    };
    Object.entries(emissive).forEach(([matName, value]) => {
      const m = materials[matName];
      if (m) m.emissiveIntensity = overrides[matName] ?? value;
    });
    Object.values(materials).forEach((m) => {
      if (m && 'needsUpdate' in m) m.needsUpdate = true;
    });
  }

  async function initRenderer() {
    if (renderer) return;
    let useWebGL = !navigator.gpu;
    const make = (forceWebGL) => {
      const r = new THREE.WebGPURenderer({ canvas, antialias: true, forceWebGL });
      r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      r.setSize(window.innerWidth, window.innerHeight, false);
      r.toneMapping = THREE.ACESFilmicToneMapping;
      r.toneMappingExposure = 1.0;
      r.shadowMap.enabled = true;
      return r;
    };
    let r;
    try {
      r = make(useWebGL);
      await r.init();
    } catch (error) {
      if (useWebGL) throw error;
      console.warn('[interior] WebGPU 初始化失败，回退到 WebGL 2。', error);
      useWebGL = true;
      try {
        r = make(true);
        await r.init();
      } catch (fallbackError) {
        console.error('[interior] renderer init failed', fallbackError);
        throw fallbackError;
      }
    }
    renderer = r;
    state.backend = renderer.backend?.isWebGPUBackend ? 'webgpu' : 'webgl';
    if (backendBadge) backendBadge.textContent = state.backend === 'webgpu' ? 'WebGPU · TSL' : 'WebGL 2 · TSL';
    if (backendNote) {
      backendNote.textContent =
        state.backend === 'webgpu'
          ? '渲染：WebGPU / WGSL（Three.js TSL）'
          : '渲染：WebGL 2 回退（同一套 TSL 节点）';
    }
    renderer.setAnimationLoop(frame);
  }

  function disposeScene() {
    if (!scene) return;
    if (post && typeof post.dispose === 'function') {
      try { post.dispose(); } catch { /* optional API */ }
    }
    scene.traverse((obj) => {
      if (obj.geometry) obj.geometry.dispose();
      const mats = Array.isArray(obj.material) ? obj.material : obj.material ? [obj.material] : [];
      mats.forEach((m) => {
        if (!m) return;
        Object.values(m).forEach((value) => {
          if (value && value.isTexture) value.dispose();
        });
        m.dispose();
      });
    });
    scene.clear();
    scene = null;
    post = null;
    camera = null;
    interiorRoot = null;
    interiorSet = null;
    waterMesh = null;
    waterMaterial = null;
    hemiLight = null;
    sunLight = null;
    fillLight = null;
    warmLights = [];
    sparkLight = null;
    groundMat = null;
    skyMat = null;
    skyTop = null;
    skyHorizon = null;
    materials = {};
    markerButtons.clear();
    if (markersEl) markersEl.innerHTML = '';
    motes = null;
    chips = null;
    state.sceneInited = false;
    state.built = false;
  }

  async function initScene(id) {
    const c = INTERIORS[id];
    if (!c) throw new Error(`Unknown interior: ${id}`);
    if (state.building) return state.building;
    state.building = (async () => {
      await initRenderer();
      disposeScene();
      const lk = lookFor(state.theme, id);
      scene = new THREE.Scene();
      scene.background = new THREE.Color(lk.background);
      scene.fog = new THREE.FogExp2(lk.fog, lk.fogDensity);

      camera = new THREE.PerspectiveCamera(31, window.innerWidth / window.innerHeight, 0.1, 160);

      // Sky dome: TSL gradient of the production board
      skyTop = uniform(new THREE.Color(lk.skyTop));
      skyHorizon = uniform(new THREE.Color(lk.skyHorizon));
      skyMat = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false });
      skyMat.fog = false;
      skyMat.colorNode = mix(skyHorizon, skyTop, clamp(positionLocal.y.div(120).add(0.5), 0, 1));
      const sky = new THREE.Mesh(new THREE.SphereGeometry(75, 32, 18), skyMat);
      sky.renderOrder = -10;
      sky.frustumCulled = false;
      scene.add(sky);

      // Lights
      hemiLight = new THREE.HemisphereLight(lk.hemiSky, lk.hemiGround, lk.hemi);
      scene.add(hemiLight);
      sunLight = new THREE.DirectionalLight(lk.sunColor, lk.sun);
      sunLight.position.set(...lk.sunPos);
      sunLight.target.position.set(0, 0.6, -0.5);
      sunLight.castShadow = true;
      sunLight.shadow.mapSize.set(2048, 2048);
      sunLight.shadow.camera.left = -9.5;
      sunLight.shadow.camera.right = 9.5;
      sunLight.shadow.camera.top = 10;
      sunLight.shadow.camera.bottom = -10;
      sunLight.shadow.camera.near = 1;
      sunLight.shadow.camera.far = 40;
      sunLight.shadow.bias = -0.0005;
      sunLight.shadow.normalBias = 0.04;
      sunLight.shadow.radius = 3;
      sunLight.shadow.camera.updateProjectionMatrix();
      scene.add(sunLight, sunLight.target);
      fillLight = new THREE.DirectionalLight(lk.fillColor, lk.fill);
      fillLight.position.set(9, 6, 8);
      scene.add(fillLight);

      // Warm practical lights (lanterns / workshop) — correspond to TSL emissive cues
      const warmDefs = c.warmLights || [];
      warmLights = warmDefs.map((d) => {
        const l = new THREE.PointLight(lk.warmColor, d.base, d.dist, 2);
        l.position.set(...d.pos);
        l.userData.base = d.base;
        scene.add(l);
        return l;
      });
      sparkLight = new THREE.PointLight(lk.sparkColor, 0, 7, 2);
      sparkLight.position.set(1.15, 1.7, 0.85);
      scene.add(sparkLight);

      // Big seamless ground just below the paving top (hides the diorama base)
      groundMat = new THREE.MeshStandardNodeMaterial({ color: lk.ground, roughness: 0.96, metalness: 0 });
      const ground = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), groundMat);
      ground.rotation.x = -Math.PI / 2;
      ground.position.set(0, 0.058, 0);
      ground.receiveShadow = true;
      ground.name = 'InteriorFarGround';
      scene.add(ground);

      // Dust motes and wood shavings (JS-driven, rendered through WebGPU)
      const moteMat = new THREE.MeshBasicNodeMaterial({ color: lk.moteColor, transparent: true, opacity: 0.50, depthWrite: false });
      motes = new THREE.InstancedMesh(new THREE.SphereGeometry(0.022, 6, 4), moteMat, 46);
      motes.frustumCulled = false;
      const motesData = [];
      let ms = 7;
      const mrnd = () => {
        ms = (ms * 16807) % 2147483647;
        return ms / 2147483647;
      };
      for (let i = 0; i < 46; i += 1) {
        motesData.push({
          x: -5.6 + mrnd() * 11.2,
          y: 0.3 + mrnd() * 4.2,
          z: -4.4 + mrnd() * 8.8,
          phase: mrnd() * 10,
          speed: 0.08 + mrnd() * 0.16,
          size: 0.6 + mrnd() * 1.5,
        });
      }
      motes.userData.data = motesData;
      motes.userData.dummy = new THREE.Object3D();
      scene.add(motes);

      const chipMat = new THREE.MeshStandardNodeMaterial({ color: lk.chipColor, roughness: 0.82, metalness: 0 });
      chips = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(1, 0), chipMat, 18);
      chips.frustumCulled = false;
      chips.userData.mat = chipMat;
      chips.userData.parts = [];
      chips.userData.dummy = new THREE.Object3D();
      for (let i = 0; i < 18; i += 1) {
        chips.userData.parts.push({ pos: new THREE.Vector3(0, -10, 0), vel: new THREE.Vector3(), life: 0, max: 1, rot: new THREE.Euler(), spin: 0, size: 0, gravity: 2.6 });
      }
      scene.add(chips);

      // Load the Blender interior GLB
      const loader = new GLTFLoader();
      const gltf = await loader.parseAsync(dataUrlToArrayBuffer(c.glb), '');
      interiorRoot = gltf.scene;
      scene.add(interiorRoot);
      materials = {};
      interiorRoot.traverse((obj) => {
        if (!obj.isMesh) return;
        obj.castShadow = true;
        obj.receiveShadow = true;
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach((m) => {
          if (m && m.name) materials[m.name] = m;
        });
      });
      interiorSet = interiorRoot.getObjectByName(c.scene.setName);
      if (!interiorSet) {
        interiorSet = null;
        interiorRoot.traverse((obj) => {
          if (!interiorSet && obj.isMesh && !obj.name.startsWith('Water_')) interiorSet = obj;
        });
        interiorSet = interiorSet || interiorRoot;
      }
      waterMesh = c.scene.waterName ? interiorRoot.getObjectByName(c.scene.waterName) : null;
      if (waterMesh) {
        waterMesh.castShadow = false;
        waterMesh.receiveShadow = false;
        waterMaterial = makeWaterMaterial(c);
        waterMesh.material = waterMaterial;
      }

      // TSL postprocessing: bloom around warm windows / lanterns / lake highlight
      post = new THREE.PostProcessing(renderer);
      const scenePass = pass(scene, camera);
      const sceneColor = scenePass.getTextureNode('output');
      post.outputNode = sceneColor.add(bloom(sceneColor, 0.24, 0.42, 0.84));

      // Interaction setup
      raycaster = new THREE.Raycaster();
      buildMarkers(c);
      renderActions(c);
      updateTheme(getTheme());
      bindPointer();
      resize();
      state.sceneInited = true;
      state.built = true;
      state.sceneId = id;
      lastFrame = performance.now();
      // Run one warm-up render so WGSL compilation happens behind the loading page.
      renderFrame(0.016);
    })();
    try {
      await state.building;
    } finally {
      state.building = null;
    }
  }

  function makeWaterMaterial(c) {
    const wm = new THREE.MeshStandardNodeMaterial({ roughness: 0.12, metalness: 0.2, transparent: true, opacity: 0.94 });
    const worldXZ = vec2(positionWorld.x, positionWorld.z);
    const rippleDist = worldXZ.sub(waterU.rippleOrigin).length();
    const rippleWave = sin(rippleDist.mul(9.5).sub(waterU.rippleAge.mul(15.0)))
      .mul(exp(rippleDist.mul(-0.75)))
      .mul(exp(waterU.rippleAge.mul(-1.35)))
      .mul(smoothstep(0.0, 0.35, waterU.rippleAge));
    const w1 = sin(positionWorld.x.mul(2.6).add(time.mul(1.05))).mul(sin(positionWorld.z.mul(3.1).sub(time.mul(0.8))));
    const w2 = sin(positionWorld.x.mul(5.4).sub(positionWorld.z.mul(2.4)).add(time.mul(1.4)));
    const waveMix = w1.mul(0.5).add(0.5);
    const glint = smoothstep(0.82, 0.99, waveMix.mul(w2.mul(0.5).add(0.5)));
    const rippleHi = max(rippleWave, 0.0);
    const deep = c.look?.waterDeep || DAY_LOOK.waterDeep;
    const light = c.look?.waterLight || DAY_LOOK.waterLight;
    const glintColor = c.look?.waterGlint || DAY_LOOK.waterGlint;
    wm.colorNode = mix(color(deep), color(light), clamp(waveMix.mul(0.62).add(rippleWave.mul(0.45)), 0, 1));
    wm.emissiveNode = color(glintColor).mul(glint.mul(0.32)).add(color(glintColor).mul(rippleHi.mul(0.62)));
    return wm;
  }

  // -------------------------------------------------------------------------
  // Hotspot markers
  // -------------------------------------------------------------------------
  function buildMarkers(c) {
    if (!markersEl) return;
    markerButtons.clear();
    markersEl.innerHTML = Object.values(c.spots)
      .map(
        (s) => `<button type="button" class="interior-marker" data-spot="${s.id}" aria-label="查看${s.title}">
          <span class="interior-marker-halo" aria-hidden="true"></span>
          <span class="interior-marker-dot" aria-hidden="true"></span>
          <span class="interior-marker-label"><b>${s.title}</b><small>${s.en}</small></span>
        </button>`,
      )
      .join('');
    markersEl.querySelectorAll('.interior-marker').forEach((btn) => {
      markerButtons.set(btn.dataset.spot, btn);
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        openPanel(btn.dataset.spot);
      });
      btn.addEventListener('pointerenter', () => btn.classList.add('is-hover'));
      btn.addEventListener('pointerleave', () => btn.classList.remove('is-hover'));
    });
  }

  function renderActions(c) {
    if (!actionsEl) return;
    actionsEl.setAttribute('aria-label', `${c.name}内景操作`);
    actionsEl.innerHTML =
      Object.values(c.spots)
        .map(
          (s) => `<button class="interior-action" data-spot="${s.id}" type="button"><span>${s.short || s.title}</span><small>${s.shortEn || s.code}</small></button>`,
        )
        .join('') +
      `<button class="interior-action interior-action--back" id="interiorBack" type="button"><span>返回街区</span><small>BACK</small></button>`;
  }

  function updateMarkers() {
    if (!markersEl || !camera) return;
    const w = window.innerWidth;
    const h = window.innerHeight;
    for (const [id, btn] of markerButtons) {
      const spot = spotsOf()[id];
      if (!spot) continue;
      const v = new THREE.Vector3(...spot.marker).project(camera);
      const x = (v.x * 0.5 + 0.5) * w;
      const y = (-v.y * 0.5 + 0.5) * h;
      const behind = v.z < -1 || v.z > 1;
      btn.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`;
      btn.classList.toggle('is-offscreen', behind || x < -30 || x > w + 30 || y < 50 || y > h + 30);
      btn.classList.toggle('is-active', state.activeSpot === id);
    }
  }

  // -------------------------------------------------------------------------
  // Camera / pointer
  // -------------------------------------------------------------------------
  function resize() {
    if (!renderer || !camera) return;
    const w = window.innerWidth;
    const h = window.innerHeight;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function cameraPosition() {
    const dir = new THREE.Vector3(
      Math.sin(cam.polar) * Math.sin(cam.az),
      Math.cos(cam.polar),
      Math.sin(cam.polar) * Math.cos(cam.az),
    );
    const right = new THREE.Vector3(Math.cos(cam.az), 0, -Math.sin(cam.az));
    const w = window.innerWidth;
    const h = window.innerHeight;
    const aspect = w / h;
    const pxWorld = (2 * cam.dist * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)) * aspect) / w;
    let shiftRight = 0;
    let shiftDown = 0;
    if (panelOpen && pan > 0.001) {
      const rect = panelEl.getBoundingClientRect();
      if (w <= 760) {
        const covered = Math.max(0, h - rect.top) + 56;
        shiftDown = (covered * 0.5) * pxWorld * pan;
      } else {
        const covered = rect.width + Math.max(16, w - rect.right) + 18;
        shiftRight = (covered * 0.5) * pxWorld * pan;
      }
    }
    const shiftedTarget = cam.target.clone().addScaledVector(right, shiftRight);
    shiftedTarget.y -= shiftDown;
    camera.position.copy(shiftedTarget).addScaledVector(dir, cam.dist);
    camera.position.y -= 0;
    camera.up.set(0, 1, 0);
    camera.lookAt(shiftedTarget);
    camera.updateMatrixWorld();
  }

  function resetView(animated = true) {
    if (!animated) {
      cam.target.copy(HOME.target);
      cam.az = HOME.az;
      cam.polar = HOME.polar;
      cam.dist = HOME.dist;
    }
    cam.goalTarget.copy(HOME.target);
    cam.goalAz = HOME.az;
    cam.goalPolar = HOME.polar;
    cam.goalDist = HOME.dist;
  }

  function updateCamera(dt) {
    if (!camera) return;
    const k = 1 - Math.exp(-dt * (dragInfo && dragInfo.dragging ? 16 : 3.6));
    cam.target.lerp(cam.goalTarget, k);
    cam.az = lerp(cam.az, cam.goalAz, k);
    cam.polar = lerp(cam.polar, cam.goalPolar, k);
    cam.dist = lerp(cam.dist, cam.goalDist, k);
    const panGoal = panelOpen ? 1 : 0;
    pan += (panGoal - pan) * Math.min(1, dt * 4.2);
    cameraPosition();
  }

  function ndcFromEvent(e) {
    const rect = canvas.getBoundingClientRect();
    return new THREE.Vector2(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
  }

  function pickSpot(clientX, clientY) {
    if (!raycaster || !camera) return null;
    const rect = canvas.getBoundingClientRect();
    const nx = ((clientX - rect.left) / rect.width) * 2 - 1;
    const ny = -((clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(new THREE.Vector2(nx, ny), camera);
    const targets = [interiorSet, waterMesh].filter(Boolean);
    const hits = raycaster.intersectObjects(targets, true);
    if (!hits.length) return null;
    const p = hits[0].point;
    let best = null;
    let bestD = Infinity;
    for (const spot of Object.values(spotsOf())) {
      const d = Math.hypot(p.x - spot.hit[0], p.y - spot.hit[1], p.z - spot.hit[2]);
      if (d < spot.radius && d < bestD) {
        best = spot.id;
        bestD = d;
      }
    }
    return best;
  }

  function bindPointer() {
    if (canvas.__interiorBound) return;
    canvas.__interiorBound = true;
    canvas.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      try { canvas.setPointerCapture(e.pointerId); } catch { /* ignore */ }
      activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (activePointers.size === 1) {
        dragInfo = { id: e.pointerId, startX: e.clientX, startY: e.clientY, lastX: e.clientX, lastY: e.clientY, moved: false, dragging: false };
        pinchInfo = null;
      } else if (activePointers.size === 2) {
        const pts = [...activePointers.values()];
        pinchInfo = { dist: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y), distGoal: cam.goalDist };
        if (dragInfo) dragInfo.dragging = false;
      }
    });
    canvas.addEventListener('pointermove', (e) => {
      if (activePointers.has(e.pointerId)) {
        activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
        if (activePointers.size === 2 && pinchInfo) {
          const pts = [...activePointers.values()];
          const d = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
          cam.goalDist = clampNum(pinchInfo.distGoal * (pinchInfo.dist / Math.max(20, d)), 6.4, 23);
          return;
        }
        if (!dragInfo || dragInfo.id !== e.pointerId) return;
        const dx = e.clientX - dragInfo.lastX;
        const dy = e.clientY - dragInfo.lastY;
        if (!dragInfo.moved && Math.hypot(e.clientX - dragInfo.startX, e.clientY - dragInfo.startY) > 5) {
          dragInfo.moved = true;
          dragInfo.dragging = true;
          canvas.style.cursor = 'grabbing';
        }
        if (dragInfo.dragging) {
          cam.goalAz = clampNum(cam.goalAz - dx * 0.0045, -0.25, 1.72);
          cam.goalPolar = clampNum(cam.goalPolar - dy * 0.003, 0.92, 1.5);
          dragInfo.lastX = e.clientX;
          dragInfo.lastY = e.clientY;
        }
        return;
      }
      if (e.pointerType === 'mouse') {
        const now = performance.now();
        if (now - hoverCheckAt > 90) {
          hoverCheckAt = now;
          hoverSpot = pickSpot(e.clientX, e.clientY);
          canvas.style.cursor = hoverSpot ? 'pointer' : 'grab';
        }
      }
    });
    const endPointer = (e) => {
      if (!activePointers.has(e.pointerId)) return;
      activePointers.delete(e.pointerId);
      try { canvas.releasePointerCapture(e.pointerId); } catch { /* ignore */ }
      if (activePointers.size === 0) {
        if (dragInfo && dragInfo.id === e.pointerId) {
          if (!dragInfo.moved) {
            const spot = pickSpot(e.clientX, e.clientY);
            if (spot) openPanel(spot);
          }
          dragInfo = null;
          canvas.style.cursor = hoverSpot ? 'pointer' : 'grab';
        }
        pinchInfo = null;
      } else if (activePointers.size === 1) {
        const [id, pt] = activePointers.entries().next().value;
        dragInfo = { id, startX: pt.x, startY: pt.y, lastX: pt.x, lastY: pt.y, moved: true, dragging: true };
        pinchInfo = null;
      }
    };
    canvas.addEventListener('pointerup', endPointer);
    canvas.addEventListener('pointercancel', endPointer);
    canvas.addEventListener('pointerleave', () => {
      if (!dragInfo) {
        hoverSpot = null;
        canvas.style.cursor = 'grab';
      }
    });
    canvas.addEventListener(
      'wheel',
      (e) => {
        e.preventDefault();
        cam.goalDist = clampNum(cam.goalDist * Math.exp(e.deltaY * 0.0009), 6.4, 23);
      },
      { passive: false },
    );
    canvas.addEventListener('dblclick', () => {
      closePanel(false);
      resetView(true);
    });
  }

  // -------------------------------------------------------------------------
  // Render loop
  // -------------------------------------------------------------------------
  function updateParticles(dt, tNow) {
    if (motes) {
      const { data, dummy } = motes.userData;
      for (let i = 0; i < data.length; i += 1) {
        const m = data[i];
        const y = 0.3 + ((m.y + tNow * m.speed) % 4.4);
        dummy.position.set(m.x + Math.sin(tNow * 0.25 + m.phase) * 0.45, y, m.z + Math.cos(tNow * 0.21 + m.phase) * 0.35);
        dummy.rotation.set(m.phase, m.phase + tNow * 0.2, 0);
        dummy.scale.setScalar(m.size * 0.045);
        dummy.updateMatrix();
        motes.setMatrixAt(i, dummy.matrix);
      }
      motes.instanceMatrix.needsUpdate = true;
    }
    if (chips) {
      chipClock = Math.max(0, chipClock - dt);
      const { parts, dummy } = chips.userData;
      for (let i = 0; i < parts.length; i += 1) {
        const p = parts[i];
        if (chipClock <= 0) {
          dummy.position.set(0, -10, 0);
          dummy.scale.setScalar(0.00001);
        } else {
          p.life -= dt;
          p.vel.y -= dt * (p.gravity ?? 2.6);
          p.pos.addScaledVector(p.vel, dt);
          p.rot.x += p.spin * dt;
          p.rot.y += p.spin * 0.7 * dt;
          dummy.position.copy(p.pos);
          dummy.rotation.copy(p.rot);
          dummy.scale.setScalar(Math.max(0.0001, p.size * clampNum(p.life / p.max, 0, 1)));
        }
        dummy.updateMatrix();
        chips.setMatrixAt(i, dummy.matrix);
      }
      chips.instanceMatrix.needsUpdate = true;
    }
  }

  function frame() {
    const now = performance.now();
    const dt = Math.min(0.05, (now - lastFrame) / 1000);
    lastFrame = now;
    if (!state.open) return;
    elapsed += dt;
    updateCamera(dt);
    updateParticles(dt, elapsed);
    waterU.rippleAge.value = Math.min(12, waterU.rippleAge.value + dt);
    if (sparkLight) {
      pulseLight = Math.max(0, pulseLight - dt * 1.8);
      const targetIntensity = pulseLight * (pulseKind === 'pluck' ? 18 : 10);
      sparkLight.intensity += (targetIntensity - sparkLight.intensity) * Math.min(1, dt * 9);
      const spot = spotsOf()[state.pulseSpot || state.activeSpot] || Object.values(spotsOf())[0];
      if (spot) sparkLight.position.set(spot.hit[0], spot.hit[1] + 0.45, spot.hit[2]);
    }
    updateMarkers();
    renderFrame(dt);
  }

  function renderFrame() {
    if (renderer && scene && camera && post) post.render();
  }

  // -------------------------------------------------------------------------
  // Loading / entry lifecycle
  // -------------------------------------------------------------------------
  let progressRaf = 0;
  let progressToken = 0;

  function setProgress(p, stageOverride = '') {
    const pct = Math.round(clampNum(p, 0, 1) * 100);
    if (loadingBar) loadingBar.style.transform = `scaleX(${clampNum(p, 0, 1).toFixed(4)})`;
    if (loadingPct) loadingPct.textContent = `${pct}%`;
    let stage = stageOverride;
    if (!stage) {
      if (p < 0.32) stage = '展开制作参考板';
      else if (p < 0.68) stage = '装配 Blender 街区';
      else if (p < 0.98) stage = '编译 WebGPU / TSL 着色器';
      else stage = '街区已就绪';
    }
    if (loadingStage) loadingStage.textContent = stage;
    if (loadingNote) {
      loadingNote.textContent =
        state.backend === 'webgl'
          ? 'Seedream 5.5 参考 → Blender 建模 → WebGL 2 回退 / TSL'
          : 'Seedream 5.5 参考 → Blender 建模 → WebGPU / TSL 着色器';
    }
  }

  function animateProgress(token, started, minWait) {
    if (token !== progressToken) return;
    const t = (performance.now() - started) / minWait;
    const p = Math.min(0.93, Math.max(0.03, t * 0.93));
    setProgress(p);
    if (t < 1.05) progressRaf = requestAnimationFrame(() => animateProgress(token, started, minWait));
  }

  function stopProgress() {
    progressToken += 1;
    if (progressRaf) cancelAnimationFrame(progressRaf);
    progressRaf = 0;
  }

  function showBodyMode() {
    document.body.classList.add('interior-mode');
  }

  function clearBodyMode() {
    document.body.classList.remove('interior-mode', 'interior-loading-mode', 'interior-open');
  }

  function hideLoading() {
    loadingEl.classList.remove('is-open');
    loadingEl.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('interior-loading-mode');
  }

  function showPanelOnOverlay() {
    overlayEl.classList.add('is-open');
    overlayEl.setAttribute('aria-hidden', 'false');
    document.body.classList.remove('interior-loading-mode');
    document.body.classList.add('interior-open');
  }

  function prepareEntryUi(id) {
    const c = INTERIORS[id];
    if (!c) return;
    state.theme = getTheme() === 'dusk' ? 'dusk' : 'day';
    overlayEl.dataset.district = id;
    loadingEl.dataset.district = id;
    if (loadingImg) {
      loadingImg.src = c.board;
      loadingImg.alt = `${c.name}制作参考板`;
    }
    if (loadingKicker) loadingKicker.innerHTML = `<span></span>${c.loadingKicker}`;
    if (loadingLead) loadingLead.textContent = c.loadingLead;
    if (loadingTitle) loadingTitle.textContent = `走进${c.name}`;
    if (brandKicker) brandKicker.innerHTML = `<i aria-hidden="true"></i>${c.brandKicker}`;
    if (interiorTitle) interiorTitle.textContent = c.title;
    if (canvas) canvas.setAttribute('aria-label', `${c.name}街区 3D 内景`);
    renderActions(c);
  }

  function enter(id = 'qinyun') {
    if (!canEnterDistrict(id) || state.entering || state.open) return;
    state.entryId = id;
    state.entering = true;
    state.error = false;
    const token = ++state.token;
    showBodyMode();
    document.body.classList.add('interior-loading-mode');
    loadingEl.classList.add('is-open');
    loadingEl.setAttribute('aria-hidden', 'false');
    prepareEntryUi(id);
    const firstTime = !state.built;
    const started = performance.now();
    setProgress(0.03, '展开制作参考板');
    progressToken = token;
    animateProgress(token, started, firstTime ? 2800 : 1100);
    onEnterStart(id);
    (async () => {
      // Let the loading page paint before WebGPU / WGSL compilation blocks the main thread.
      await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      await new Promise((resolve) => setTimeout(resolve, 620));
      if (token !== state.token) return;
      try {
        if (!renderer) await initRenderer();
        if (!state.built || state.sceneId !== id) await initScene(id);
        else {
          updateTheme(getTheme());
          resize();
        }
        if (renderer) {
          renderer.setAnimationLoop(frame);
          loopRunning = true;
        }
        updateTheme(getTheme());
        lastFrame = performance.now();
        if (token !== state.token) return;
        // Keep the loading page on screen long enough to read after the scene is ready.
        await new Promise((resolve) => setTimeout(resolve, firstTime ? 1000 : 720));
        if (token !== state.token) return;
        stopProgress();
        setProgress(1, '街区已就绪');
        await new Promise((resolve) => setTimeout(resolve, 380));
        if (token !== state.token) return;
        hideLoading();
        state.entering = false;
        state.open = true;
        showPanelOnOverlay();
        resetView(false);
        if (panelEl) {
          panelEl.classList.remove('is-open');
          panelEl.setAttribute('aria-hidden', 'true');
        }
        panelOpen = false;
        state.activeSpot = null;
        state.activeStep = 0;
        state.pulseSpot = null;
        clearMarksOnOpen();
        lastFrame = performance.now();
        // enable scrolling? overlay fixes body overflow; no.
        const closeBtn = $('interiorClose');
        if (closeBtn) closeBtn.focus({ preventScroll: true });
        onOpen(id);
      } catch (error) {
        if (token !== state.token) return;
        state.entering = false;
        state.error = true;
        stopProgress();
        console.error('[interior] enter failed', error);
        setProgress(0.93, '进入失败，请返回重试');
        if (loadingNote) loadingNote.textContent = 'Blender / WebGPU 场景未能启动。可返回城市，或刷新后再试。';
      }
    })();
  }

  function clearMarksOnOpen() {
    for (const btn of markerButtons.values()) {
      btn.classList.remove('is-pinging', 'is-active');
    }
  }

  function cancelEntering() {
    if (!state.entering && !state.error) return;
    state.token += 1;
    stopProgress();
    state.entering = false;
    state.error = false;
    loadingEl.classList.remove('is-open');
    loadingEl.setAttribute('aria-hidden', 'true');
    clearBodyMode();
    onClose(state.entryId);
  }

  function close() {
    if (state.entering || state.error) {
      cancelEntering();
      return;
    }
    if (!state.open) return;
    state.open = false;
    state.token += 1;
    closePanel(false);
    overlayEl.classList.remove('is-open', 'has-panel');
    overlayEl.setAttribute('aria-hidden', 'true');
    clearBodyMode();
    if (renderer) renderer.setAnimationLoop(null);
    loopRunning = false;
    canvas.style.cursor = 'grab';
    onClose(state.entryId);
  }

  // -------------------------------------------------------------------------
  // Static UI bindings
  // -------------------------------------------------------------------------
  function bindUi() {
    const closeBtn = $('interiorClose');
    const panelClose = $('interiorPanelClose');
    const panelClose2 = $('interiorPanelClose2');
    const cancelBtn = $('interiorCancel');
    const panelActionBtn = panelAction;
    if (closeBtn) closeBtn.addEventListener('click', close);
    if (panelClose) panelClose.addEventListener('click', () => closePanel(true));
    if (panelClose2) panelClose2.addEventListener('click', () => closePanel(true));
    if (cancelBtn) cancelBtn.addEventListener('click', cancelEntering);
    if (panelActionBtn) {
      panelActionBtn.addEventListener('click', () => {
        if (!state.activeSpot) return;
        runEffect(spotsOf()[state.activeSpot], { withSound: true, manual: true });
      });
    }
    if (actionsEl) {
      actionsEl.addEventListener('click', (e) => {
        const btn = e.target.closest('.interior-action');
        if (!btn) return;
        if (btn.id === 'interiorBack') {
          close();
          return;
        }
        if (btn.dataset.spot && state.open) openPanel(btn.dataset.spot);
      });
    }
    loadingEl.addEventListener('click', (e) => {
      if (e.target.closest('[data-interior-cancel]')) cancelEntering();
    });
  }

  function bindGlobal() {
    window.addEventListener('resize', () => {
      if (state.open) resize();
    });
    window.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      if (state.entering || state.error) {
        e.preventDefault();
        cancelEntering();
        return;
      }
      if (!state.open) return;
      e.preventDefault();
      if (panelOpen) closePanel(true);
      else close();
    });
  }

  bindUi();
  bindGlobal();

  return {
    enter,
    close,
    setTheme: updateTheme,
    resize,
    isEnterable: canEnterDistrict,
    get isOpen() { return state.open; },
    get isActive() { return state.open || state.entering || state.error; },
    get state() { return { ...state }; },
    getSpotScreenPoint(id) {
      if (!camera || !spotsOf()[id]) return null;
      const v = new THREE.Vector3(...spotsOf()[id].hit).project(camera);
      return { x: (v.x * 0.5 + 0.5) * window.innerWidth, y: (-v.y * 0.5 + 0.5) * window.innerHeight };
    },
    debugState() {
      return {
        open: state.open, entering: state.entering, built: state.built, backend: state.backend,
        district: state.entryId, sceneId: state.sceneId, activeSpot: state.activeSpot,
        activeStep: state.activeStep, panelOpen, theme: state.theme, water: Boolean(waterMesh),
        spots: Object.keys(spotsOf()),
        camera: { az: cam.az, polar: cam.polar, dist: cam.dist },
        ripple: { age: waterU.rippleAge.value, origin: waterU.rippleOrigin.value.toArray() },
      };
    },
  };
}
