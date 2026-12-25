/**
 * 泰兴 · 掌心小城 — 环境声音
 * 纯 Web Audio 合成：江风、细水、五声音阶的偶然拨弦。没有外部音频文件。
 * 默认关闭；首次开启必须发生在用户点击之后。
 */
export function createAmbient() {
  let ctx = null;
  let master = null;
  let delaySend = null;
  let on = false;
  let timer = null;
  let noiseSrcA = null;
  let noiseSrcB = null;

  const NOTES = [392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5];

  function makeNoiseBuffer(seconds = 6) {
    const length = Math.floor(ctx.sampleRate * seconds);
    const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    let last = 0;
    for (let i = 0; i < length; i += 1) {
      const white = Math.random() * 2 - 1;
      last = (last + 0.02 * white) / 1.02;
      data[i] = last * 3.2;
    }
    // fade edges to avoid clicks at loop points
    const edge = Math.floor(ctx.sampleRate * 0.25);
    for (let i = 0; i < edge; i += 1) {
      const w = i / edge;
      data[i] *= w;
      data[length - 1 - i] *= w;
    }
    return buffer;
  }

  function ensure() {
    if (ctx) return true;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return false;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = 0;
    master.connect(ctx.destination);

    // gentle room-ish echo for plucks
    const delay = ctx.createDelay(1.2);
    delay.delayTime.value = 0.46;
    const feedback = ctx.createGain();
    feedback.gain.value = 0.28;
    const delayFilter = ctx.createBiquadFilter();
    delayFilter.type = 'lowpass';
    delayFilter.frequency.value = 1700;
    delaySend = ctx.createGain();
    delaySend.gain.value = 0.3;
    delaySend.connect(delay);
    delay.connect(delayFilter);
    delayFilter.connect(feedback);
    feedback.connect(delay);
    delayFilter.connect(master);

    // A. river wind
    const buffer = makeNoiseBuffer(7);
    noiseSrcA = ctx.createBufferSource();
    noiseSrcA.buffer = buffer;
    noiseSrcA.loop = true;
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 460;
    lp.Q.value = 0.3;
    const windGain = ctx.createGain();
    windGain.gain.value = 0.24;
    noiseSrcA.connect(lp).connect(windGain).connect(master);
    noiseSrcA.start();

    // slow breathing motion on the wind filter
    const lfo = ctx.createOscillator();
    lfo.frequency.value = 0.055;
    const lfoGain = ctx.createGain();
    lfoGain.gain.value = 150;
    lfo.connect(lfoGain).connect(lp.frequency);
    lfo.start();

    // B. water shimmer
    noiseSrcB = ctx.createBufferSource();
    noiseSrcB.buffer = buffer;
    noiseSrcB.loop = true;
    noiseSrcB.playbackRate.value = 1.37;
    const bp = ctx.createBiquadFilter();
    bp.type = 'bandpass';
    bp.frequency.value = 1500;
    bp.Q.value = 0.65;
    const waterGain = ctx.createGain();
    waterGain.gain.value = 0.028;
    noiseSrcB.connect(bp).connect(waterGain).connect(master);
    noiseSrcB.start();

    return true;
  }

  function pluck(force = false, freqOverride = null) {
    if (!ctx || (!on && !force)) return;
    const now = ctx.currentTime;
    const freq = freqOverride || NOTES[Math.floor(Math.random() * NOTES.length)];
    const gain = ctx.createGain();
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.055, now + 0.04);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 3.6);
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(Math.min(3200, freq * 4), now);
    filter.frequency.exponentialRampToValueAtTime(1000, now + 2.4);

    const osc1 = ctx.createOscillator();
    osc1.type = 'sine';
    osc1.frequency.value = freq;
    const osc2 = ctx.createOscillator();
    osc2.type = 'triangle';
    osc2.frequency.value = freq * 2.003;
    const g2 = ctx.createGain();
    g2.gain.value = 0.16;
    osc1.connect(filter);
    osc2.connect(g2).connect(filter);
    filter.connect(gain);
    gain.connect(master);
    gain.connect(delaySend);
    osc1.start(now);
    osc2.start(now);
    osc1.stop(now + 4);
    osc2.stop(now + 4);
  }

  function scheduleLoop() {
    if (timer) clearTimeout(timer);
    const wait = 3200 + Math.random() * 4200;
    timer = setTimeout(() => {
      if (on) {
        pluck();
        if (Math.random() > 0.55) {
          setTimeout(() => pluck(), 430 + Math.random() * 500);
        }
      }
      scheduleLoop();
    }, wait);
  }

  async function enable() {
    if (!ensure()) return false;
    try {
      await ctx.resume();
    } catch {
      /* ignore */
    }
    on = true;
    const now = ctx.currentTime;
    master.gain.cancelScheduledValues(now);
    master.gain.setValueAtTime(Math.max(0.0001, master.gain.value), now);
    master.gain.linearRampToValueAtTime(0.17, now + 1.4);
    scheduleLoop();
    setTimeout(() => pluck(true, 523.25), 520);
    return true;
  }

  function disable() {
    if (!ctx) return;
    on = false;
    if (timer) {
      clearTimeout(timer);
      timer = null;
    }
    const now = ctx.currentTime;
    master.gain.cancelScheduledValues(now);
    master.gain.setValueAtTime(master.gain.value, now);
    master.gain.linearRampToValueAtTime(0.0001, now + 0.5);
    setTimeout(() => {
      if (!on && ctx) ctx.suspend().catch(() => {});
    }, 620);
  }

  return {
    async toggle() {
      if (on) {
        disable();
        return false;
      }
      const ok = await enable();
      return ok ? true : false;
    },
    chime() {
      if (ctx && on) pluck(false);
    },
    get isOn() {
      return on;
    },
  };
}
