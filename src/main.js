/**
 * 泰兴 · 掌心小城 — 应用入口
 */
import { DISTRICTS, IMAGES, SITE } from './content.js';
import { createTaixingScene } from './city.js';
import { createInteriorExperience, canEnterDistrict } from './interior.js';
import { createAmbient } from './audio.js';
import { notesHTML } from './notes.js';
import { drawPostcard, downloadPostcard, copyTextFor } from './postcard.js';

const $ = (id) => document.getElementById(id);
const state = {
  selectedId: null,
  theme: 'day',
  soundOn: false,
  postcardId: 'yinxing',
  modal: null,
  lastFocus: null,
  loadingDone: false,
  initialHash: '',
};
const pinCache = new Map();
const pinEls = new Map();
let sceneApi = null;
let interiorApi = null;
let hintDefault = '';
const ambient = createAmbient();
let toastTimer = null;

/* --------------------------------------------------------------------------
   Small helpers
   -------------------------------------------------------------------------- */

function toast(message) {
  const el = $('toast');
  if (!el) return;
  el.textContent = message;
  el.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('is-visible'), 2800);
}

function districtById(id) {
  return DISTRICTS.find((d) => d.id === id) || null;
}

async function copyToClipboard(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    /* fallback below */
  }
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    ta.style.top = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    ta.remove();
    return ok;
  } catch {
    return false;
  }
}

function isCompactLandscape() {
  return window.innerHeight <= 520 && window.innerWidth <= 1000;
}

function isMobile() {
  return window.innerWidth <= 860 && !isCompactLandscape();
}

/* --------------------------------------------------------------------------
   Build static UI
   -------------------------------------------------------------------------- */

function buildStaticUI() {
  $('eyebrowText').textContent = SITE.eyebrow;
  $('eyebrowEn').textContent = SITE.en;
  $('heroTitleMain').textContent = SITE.title.replace('。', '');
  $('heroTitleSub').textContent = SITE.titleSub;
  $('heroLede').textContent = SITE.lede;
  $('hintText').textContent = window.matchMedia('(pointer: coarse)').matches ? SITE.hintTouch : SITE.hint;
  hintDefault = $('hintText').textContent;
  $('mascotImg').src = IMAGES.mascotWave;
  $('postcardMascot').src = IMAGES.mascotLetter;

  // intro stats
  const stats = $('introStats');
  stats.innerHTML = SITE.stats
    .map(
      (s) =>
        `<div class="stat"><div class="stat-value">${s.value}<small>${s.unit}</small></div><div class="stat-label">${s.label}</div></div>`,
    )
    .join('');

  // dock
  const dock = $('dock');
  dock.innerHTML = `
    <button class="dock-item is-active" type="button" data-id="overview" aria-label="回到全景">
      <span class="dock-icon" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none"><rect x="3.2" y="3.2" width="5.4" height="5.4" rx="1.4" stroke="currentColor" stroke-width="1.4"/><rect x="11.4" y="3.2" width="5.4" height="5.4" rx="1.4" stroke="currentColor" stroke-width="1.4"/><rect x="3.2" y="11.4" width="5.4" height="5.4" rx="1.4" stroke="currentColor" stroke-width="1.4"/><rect x="11.4" y="11.4" width="5.4" height="5.4" rx="1.4" stroke="currentColor" stroke-width="1.4"/></svg></span>
      <span>全景</span>
    </button>
    ${DISTRICTS.map(
      (d) =>
        `<button class="dock-item" type="button" data-id="${d.id}" aria-label="${d.index} ${d.name}"><span class="dock-num">${d.index}</span><span>${d.name}</span></button>`,
    ).join('')}
  `;
  dock.addEventListener('click', (e) => {
    const btn = e.target.closest('.dock-item');
    if (!btn) return;
    const id = btn.dataset.id;
    selectDistrict(id === 'overview' ? null : id);
  });

  // pins
  const pins = $('pinsLayer');
  pins.innerHTML = DISTRICTS.map(
    (d) =>
      `<button class="pin" type="button" data-id="${d.id}" style="--pin-accent:${d.accent}" aria-label="去${d.name}">
        <span class="pin-dot" aria-hidden="true"></span>
        <span class="pin-num">${d.index}</span>
        <span class="pin-name">${d.name}</span>
      </button>`,
  ).join('');
  for (const d of DISTRICTS) {
    const el = pins.querySelector(`.pin[data-id="${d.id}"]`);
    pinEls.set(d.id, el);
    el.addEventListener('click', () => selectDistrict(d.id));
    el.addEventListener('pointerenter', (e) => {
      if (e.pointerType === 'mouse' && sceneApi) sceneApi.forceHover(d.id);
    });
    el.addEventListener('pointerleave', () => {
      if (sceneApi) sceneApi.forceHover(null);
    });
  }

  // postcard picker
  $('postcardPicker').innerHTML = DISTRICTS.map(
    (d) => `<button class="postcard-pick" type="button" role="tab" data-id="${d.id}">${d.name}</button>`,
  ).join('');
  $('postcardPicker').addEventListener('click', (e) => {
    const btn = e.target.closest('.postcard-pick');
    if (!btn) return;
    renderPostcard(btn.dataset.id);
  });

  // notes
  $('notesBody').innerHTML = notesHTML();
}

/* --------------------------------------------------------------------------
   Detail panel
   -------------------------------------------------------------------------- */

function fillDetail(d) {
  const detail = $('detail');
  detail.style.setProperty('--accent', d.accent);
  detail.style.setProperty('--card-wash-a', d.wash[0]);
  detail.style.setProperty('--card-wash-b', d.wash[1]);

  $('detailIndex').textContent = d.index;
  $('detailCategory').textContent = d.category;
  $('detailEn').textContent = d.en;
  $('detailName').textContent = d.name;
  $('detailTagline').textContent = d.tagline;
  $('detailSummary').textContent = d.summary;
  $('detailBody').textContent = d.body;

  const image = $('detailImage');
  if (image.getAttribute('src') !== d.image) {
    image.style.opacity = '0';
    image.style.transform = 'translateY(8px) scale(0.985)';
    image.src = d.image;
    image.alt = d.alt;
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        image.style.opacity = '1';
        image.style.transform = 'none';
      });
    });
  }

  $('detailStats').innerHTML = d.stats
    .map((s) => {
      const long = String(s.value).length > 5 ? ' is-long' : '';
      return `<div class="stat-cell"><div class="stat-value${long}">${s.value}<span class="stat-unit">${s.unit}</span></div><div class="stat-label">${s.label}</div></div>`;
    })
    .join('');

  $('detailFacts').innerHTML = d.facts
    .map((f) => `<li><span class="fact-k">${f.k}</span><span class="fact-v">${f.v}</span></li>`)
    .join('');

  const enterBtn = $('artifactEnterBtn');
  if (enterBtn) {
    enterBtn.hidden = !canEnterDistrict(d.id);
    enterBtn.setAttribute('aria-label', `走进${d.name}的街区内部`);
  }

  $('detailScroll').scrollTop = 0;
  requestAnimationFrame(updateDetailMore);
  setTimeout(updateDetailMore, 120);
}

function updateSceneHint() {
  if (!hintDefault) return;
  const el = $('hintText');
  if (!el) return;
  if (state.selectedId && canEnterDistrict(state.selectedId)) {
    el.textContent = '再次点击街区，或点「走进街区」';
  } else {
    el.textContent = hintDefault;
  }
}

function updateDetailMore() {
  const scroller = $('detailScroll');
  const more = $('detailMore');
  if (!scroller || !more) return;
  const hasMore = scroller.scrollHeight > scroller.clientHeight + 12;
  const atBottom = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 18;
  const show = hasMore && !atBottom && Boolean(state.selectedId);
  more.classList.toggle('is-visible', show);
  $('detail').classList.toggle('has-more', show);
}

function syncSelectionUI() {
  const selected = Boolean(state.selectedId);
  document.body.classList.toggle('has-selection', selected);
  document.body.dataset.view = selected ? 'district' : 'overview';

  document.querySelectorAll('.dock-item').forEach((btn) => {
    const isActive = (btn.dataset.id === 'overview' && !selected) || btn.dataset.id === state.selectedId;
    btn.classList.toggle('is-active', isActive);
    btn.setAttribute('aria-current', isActive ? 'true' : 'false');
  });

  const detail = $('detail');
  detail.setAttribute('aria-hidden', selected ? 'false' : 'true');
  if (!selected) $('detailScroll').scrollTop = 0;
}

function updateHash() {
  try {
    if (state.selectedId) {
      history.replaceState(null, '', `#${state.selectedId}`);
    } else {
      history.replaceState(null, '', `${location.pathname}${location.search}`);
    }
  } catch {
    /* file:// can be restrictive in some browsers */
  }
}

/* --------------------------------------------------------------------------
   Selection / camera
   -------------------------------------------------------------------------- */

function computeLayout() {
  const detail = $('detail');
  const cs = getComputedStyle(detail);
  const rect = detail.getBoundingClientRect();
  const topbar = $('topbar').getBoundingClientRect();
  const mobile = isMobile();
  return {
    selected: Boolean(state.selectedId),
    mobile,
    panelW: parseFloat(cs.width) || 404,
    panelRight: parseFloat(cs.right) || 24,
    sheetH: rect.height || 0,
    topBar: topbar.height || 56,
  };
}

function selectDistrict(id) {
  if (!id) {
    if (!state.selectedId) return;
    state.selectedId = null;
    syncSelectionUI();
    updateSceneHint();
    if (sceneApi) sceneApi.selectDistrict(null);
    updateHash();
    return;
  }
  const d = districtById(id);
  if (!d) return;
  state.selectedId = id;
  fillDetail(d);
  syncSelectionUI();
  updateSceneHint();
  if (sceneApi) {
    sceneApi.selectDistrict(id);
  }
  updateHash();
  if (state.soundOn) ambient.chime();
}

function enterDistrict(id) {
  if (!id) return;
  if (!canEnterDistrict(id)) {
    const d = districtById(id);
    toast(`${d ? d.name : '这处街区'}的内景还在搭建，先去琴韵坊看看吧`);
    return;
  }
  if (interiorApi && (interiorApi.isActive || interiorApi.isOpen)) return;
  if (interiorApi) interiorApi.enter(id);
}

function handleTileSelect(id, options = {}) {
  if (options.reselect && id) {
    enterDistrict(id);
    return;
  }
  selectDistrict(id);
}

function selectNext(direction = 1) {
  if (!state.selectedId) {
    selectDistrict(DISTRICTS[0].id);
    return;
  }
  const i = DISTRICTS.findIndex((d) => d.id === state.selectedId);
  const next = DISTRICTS[(i + direction + DISTRICTS.length) % DISTRICTS.length];
  selectDistrict(next.id);
}

/* --------------------------------------------------------------------------
   Pin positions (called from 3D scene every frame)
   -------------------------------------------------------------------------- */

function updatePins(pins) {
  for (const pin of pins) {
    const el = pinEls.get(pin.id);
    if (!el) continue;
    const x = Math.round(pin.x * 10) / 10;
    const y = Math.round(pin.y * 10) / 10;
    const prev = pinCache.get(pin.id);
    if (!prev || prev.x !== x || prev.y !== y || prev.visible !== pin.visible) {
      el.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -132%)`;
      el.classList.toggle('is-hidden', !pin.visible);
      el.style.pointerEvents = pin.visible ? '' : 'none';
      el.setAttribute('aria-hidden', pin.visible ? 'false' : 'true');
      el.tabIndex = pin.visible ? 0 : -1;
      pinCache.set(pin.id, { x, y, visible: pin.visible });
    }
  }
}

/* --------------------------------------------------------------------------
   Theme & sound
   -------------------------------------------------------------------------- */

function applyTheme(next) {
  state.theme = next === 'dusk' ? 'dusk' : 'day';
  document.documentElement.dataset.theme = state.theme;
  const btn = $('themeBtn');
  const isDusk = state.theme === 'dusk';
  btn.setAttribute('aria-pressed', String(isDusk));
  btn.title = isDusk ? '切换到日光' : '切换到暮色';
  btn.setAttribute('aria-label', isDusk ? '切换到日光模式' : '切换到暮色模式');
  $('themeLabel').textContent = isDusk ? '日光' : '暮色';
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', isDusk ? '#0e0f14' : '#f5f3ee');
  if (sceneApi) sceneApi.setTheme(state.theme);
  if (interiorApi) interiorApi.setTheme(state.theme);
}

async function toggleSound() {
  const btn = $('soundBtn');
  try {
    const on = await ambient.toggle();
    state.soundOn = Boolean(on);
    btn.classList.toggle('is-on', state.soundOn);
    btn.setAttribute('aria-pressed', String(state.soundOn));
    btn.title = state.soundOn ? '关闭环境声音' : '开启环境声音';
    btn.setAttribute('aria-label', state.soundOn ? '关闭环境声音' : '开启环境声音');
    if (state.soundOn) {
      toast('声音已开启：江风、细水，以及偶然的拨弦');
    }
  } catch {
    toast('这台设备暂时无法播放声音');
  }
}

/* --------------------------------------------------------------------------
   Postcard modal
   -------------------------------------------------------------------------- */

async function renderPostcard(id) {
  const d = districtById(id) || DISTRICTS[0];
  state.postcardId = d.id;
  const canvas = $('postcardCanvas');
  document.querySelectorAll('.postcard-pick').forEach((btn) => {
    const active = btn.dataset.id === d.id;
    btn.classList.toggle('is-active', active);
    btn.setAttribute('aria-selected', active ? 'true' : 'false');
  });
  $('postcardDesc').textContent = `一张「${d.name}」的明信片：${d.tagline} 保存成 1080 × 1350 的 PNG，留在你的设备里。`;
  canvas.dataset.district = d.id;
  try {
    await drawPostcard(canvas, d);
  } catch (error) {
    console.error(error);
    toast('明信片暂时没有画出来，请再试一次');
  }
}

async function openPostcard(id) {
  const target = id || state.selectedId || 'yinxing';
  state.lastFocus = document.activeElement;
  await renderPostcard(target);
  openModal($('postcardModal'));
}

function openNotes() {
  state.lastFocus = document.activeElement;
  openModal($('notesModal'));
}

/* --------------------------------------------------------------------------
   Modals
   -------------------------------------------------------------------------- */

function focusableIn(el) {
  return [...el.querySelectorAll('button, a[href], [tabindex]:not([tabindex="-1"])')].filter((node) => {
    if (node.disabled) return false;
    const style = getComputedStyle(node);
    return style.visibility !== 'hidden' && style.display !== 'none';
  });
}

function openModal(el) {
  if (state.modal && state.modal !== el) closeModal(state.modal, false);
  state.modal = el;
  el.classList.add('is-open');
  el.setAttribute('aria-hidden', 'false');
  document.body.classList.add('modal-open');
  setTimeout(() => {
    const focusable = focusableIn(el);
    const first = focusable[0] || el.querySelector('.close-btn');
    if (first) first.focus({ preventScroll: true });
  }, 60);
}

function closeModal(el, restoreFocus = true) {
  if (!el) return;
  el.classList.remove('is-open');
  el.setAttribute('aria-hidden', 'true');
  document.body.classList.remove('modal-open');
  if (state.modal === el) state.modal = null;
  if (restoreFocus && state.lastFocus && typeof state.lastFocus.focus === 'function') {
    try {
      state.lastFocus.focus({ preventScroll: true });
    } catch {
      /* ignore */
    }
  }
}

function bindModals() {
  document.querySelectorAll('.modal').forEach((modal) => {
    modal.addEventListener('click', (e) => {
      if (e.target.closest('[data-close]')) closeModal(modal);
    });
  });
  $('postcardBtn').addEventListener('click', () => openPostcard(state.selectedId));
  $('quickPostcardBtn').addEventListener('click', () => openPostcard(null));
  $('downloadPostcard').addEventListener('click', async () => {
    const d = districtById(state.postcardId) || DISTRICTS[0];
    try {
      await downloadPostcard($('postcardCanvas'), d);
      toast('明信片已保存到你的下载文件夹');
    } catch {
      toast('保存失败，请换一个浏览器或再试一次');
    }
  });
  $('copyPostcard').addEventListener('click', async () => {
    const d = districtById(state.postcardId) || DISTRICTS[0];
    const ok = await copyToClipboard(copyTextFor(d));
    toast(ok ? '文案已复制，去分享给朋友吧' : '复制失败了，请手动选择文案');
  });
  $('notesBtn').addEventListener('click', openNotes);
}

/* --------------------------------------------------------------------------
   Global events
   -------------------------------------------------------------------------- */

function bindGlobalEvents() {
  $('brandBtn').addEventListener('click', () => selectDistrict(null));
  $('detailClose').addEventListener('click', () => selectDistrict(null));
  const artifactEnter = $('artifactEnterBtn');
  if (artifactEnter) artifactEnter.addEventListener('click', () => enterDistrict(state.selectedId));
  $('startBtn').addEventListener('click', () => selectDistrict('yinxing'));
  $('nextBtn').addEventListener('click', () => selectNext(1));
  $('mascotBtn').addEventListener('click', () => {
    const pool = DISTRICTS.filter((d) => d.id !== state.selectedId);
    selectDistrict(pool[Math.floor(Math.random() * pool.length)].id);
  });
  $('themeBtn').addEventListener('click', () => applyTheme(state.theme === 'day' ? 'dusk' : 'day'));
  $('soundBtn').addEventListener('click', toggleSound);

  let moreRaf = null;
  $('detailScroll').addEventListener('scroll', () => {
    if (moreRaf) return;
    moreRaf = requestAnimationFrame(() => {
      moreRaf = null;
      updateDetailMore();
    });
  });

  let resizeTimer = null;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (!sceneApi) return;
      sceneApi.resize();
      sceneApi.setLayout(computeLayout());
    }, 120);
  });

  window.addEventListener('keydown', (e) => {
    if (interiorApi && interiorApi.isActive) return;
    if (e.key === 'Escape') {
      if (state.modal) {
        closeModal(state.modal);
        e.preventDefault();
        return;
      }
      if (state.selectedId) {
        selectDistrict(null);
        e.preventDefault();
      }
      return;
    }
    if (state.modal) {
      if (e.key === 'Tab') {
        const items = focusableIn(state.modal);
        if (!items.length) return;
        const first = items[0];
        const last = items[items.length - 1];
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
      return;
    }
    if (state.selectedId) {
      if (e.key === 'ArrowRight') {
        if (e.target instanceof HTMLElement && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
        selectNext(1);
      } else if (e.key === 'ArrowLeft') {
        if (e.target instanceof HTMLElement && ['INPUT', 'TEXTAREA'].includes(e.target.tagName)) return;
        selectNext(-1);
      }
    }
  });

  window.addEventListener('hashchange', () => {
    const raw = decodeURIComponent(location.hash.replace('#', '')).trim();
    if (raw && districtById(raw)) {
      if (state.selectedId !== raw) selectDistrict(raw);
    } else if (!raw && state.selectedId) {
      selectDistrict(null);
    }
  });
}

/* --------------------------------------------------------------------------
   Loading / init
   -------------------------------------------------------------------------- */

function showSceneError(error) {
  console.error(error);
  const loader = $('loader');
  if (!loader) return;
  const sub = loader.querySelector('.loader-sub');
  if (sub) sub.textContent = '3D 场景没有成功启动。请刷新页面，或换用支持 WebGL 的浏览器。';
  const bar = loader.querySelector('.loader-bar');
  if (bar) bar.style.display = 'none';
}

async function finishLoading() {
  if (state.loadingDone) return;
  state.loadingDone = true;
  try {
    await Promise.race([document.fonts.ready, new Promise((resolve) => setTimeout(resolve, 900))]);
  } catch {
    /* ignore */
  }
  const elapsed = performance.now();
  const wait = Math.max(0, 520 - elapsed);
  if (wait > 0) await new Promise((resolve) => setTimeout(resolve, wait));
  const loader = $('loader');
  loader.classList.add('is-done');
  loader.setAttribute('aria-hidden', 'true');
  document.body.classList.add('is-ready');
  if (state.initialHash) {
    const d = districtById(state.initialHash);
    if (d) {
      setTimeout(() => selectDistrict(d.id), 520);
    }
  }
}

async function init() {
  try {
    buildStaticUI();
    bindModals();
    bindGlobalEvents();

    const hash = decodeURIComponent(location.hash.replace('#', '')).trim();
    if (districtById(hash)) state.initialHash = hash;

    const initialLayout = computeLayout();
    sceneApi = createTaixingScene({
      canvas: $('scene'),
      container: document.querySelector('.stage'),
      callbacks: {
        onSelect: (id, options) => handleTileSelect(id, options),
        onPins: updatePins,
        onReady: finishLoading,
      },
    });
    sceneApi.setLayout(initialLayout);
    sceneApi.setTheme(state.theme);
    window.__TX_SCENE__ = sceneApi;

    interiorApi = createInteriorExperience({
      getTheme: () => state.theme,
      onEnterStart: () => {
        if (sceneApi) sceneApi.setPaused(true);
      },
      onOpen: () => {},
      onClose: () => {
        if (sceneApi) sceneApi.setPaused(false);
        const btn = $('artifactEnterBtn');
        if (btn && !btn.hidden) {
          setTimeout(() => {
            try { btn.focus({ preventScroll: true }); } catch { /* ignore */ }
          }, 60);
        }
      },
    });
    window.__TX_INTERIOR__ = interiorApi;

    // keep pins hidden until first position update
    syncSelectionUI();
  } catch (error) {
    showSceneError(error);
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init, { once: true });
} else {
  init();
}
