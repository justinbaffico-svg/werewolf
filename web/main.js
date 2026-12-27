'use strict';
(() => {
const UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, JUMP = 16, ATTACK = 32, SHIFT = 64, SPECIAL = 128, POUNCE = 256, MAP = 512, START = 1024;
const UI_WOLF = 2, UI_SHIFT = 4, UI_FIRE = 8, UI_POUNCE = 16, UI_HOWL = 32, UI_MENU = 64, UI_USE = 128, UI_TITLE = 256;
const KEYBOARD = 1, TOUCH = 2, GAMEPAD = 3;
const H = 240, RATE = 22050, STEP = 1000 / 60;
const SAVE_KEY = 'wintermere.save', MUTE_KEY = 'wintermere.mute';
const VERSION = '__VERSION__';
const DEBUG = new URLSearchParams(location.search).has('debug');

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const canvas = $('#screen'), ctx = canvas.getContext('2d', { alpha: false });
const app = $('#app'), touch = $('#touch'), stickEl = $('#stick'), tools = $('#tools'), veil = $('#veil');
const playBtn = $('#play'), bar = $('#bar'), errorEl = $('#error');
const pads = {};
for (const el of $$('.pad')) pads[el.dataset.n] = el;

const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); return true; } catch { return false; } },
};

let wasm = null, width = 320, ui = 0, started = false, dead = false;
let platform = matchMedia('(pointer: coarse)').matches ? TOUCH : KEYBOARD;
let latch = 0;                       // presses shorter than one step still count
let muted = store.get(MUTE_KEY) === '1';

/* ---------- wasm ---------- */

function wasiStubs(module, mem) {
  const view = () => new DataView(mem().buffer);
  const named = {
    fd_write(fd, iovs, n, out) {
      let total = 0;
      for (let i = 0; i < n; i++) total += view().getUint32(iovs + i * 8 + 4, true);
      view().setUint32(out, total, true);
      return 0;
    },
    fd_read(fd, iovs, n, out) { view().setUint32(out, 0, true); return 0; },
    fd_close: () => 0,
    fd_prestat_get: () => 8,
    environ_sizes_get(a, b) { view().setUint32(a, 0, true); view().setUint32(b, 0, true); return 0; },
    args_sizes_get(a, b) { view().setUint32(a, 0, true); view().setUint32(b, 0, true); return 0; },
    environ_get: () => 0,
    args_get: () => 0,
    clock_time_get(id, precision, out) { view().setBigUint64(out, BigInt(Math.round(performance.now() * 1e6)), true); return 0; },
    random_get(ptr, len) {
      for (let o = 0; o < len; o += 65536) crypto.getRandomValues(new Uint8Array(mem().buffer, ptr + o, Math.min(65536, len - o)));
      return 0;
    },
    proc_exit(code) { throw new Error('the game exited (' + code + ')'); },
  };
  const imports = {};
  for (const imp of WebAssembly.Module.imports(module)) {
    if (imp.kind !== 'function') continue;
    (imports[imp.module] ||= {})[imp.name] = named[imp.name] || (() => 8);
  }
  return imports;
}

async function fetchWasm() {
  const res = await fetch('game.wasm?v=' + VERSION);
  if (!res.ok) throw new Error('could not download the game (HTTP ' + res.status + ')');
  const total = +res.headers.get('content-length') || 0;
  if (!res.body || !total) { bar.removeAttribute('value'); return res.arrayBuffer(); }
  const reader = res.body.getReader(), parts = [];
  let got = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value); got += value.length;
    bar.value = Math.min(1, got / total);
    playBtn.textContent = 'Loading ' + Math.min(100, Math.round(got / total * 100)) + '%';
  }
  return new Blob(parts).arrayBuffer();
}

async function load() {
  if (typeof WebAssembly !== 'object') throw new Error('this browser does not support WebAssembly');
  const module = await WebAssembly.compile(await fetchWasm());
  let exports;
  const instance = await WebAssembly.instantiate(module, wasiStubs(module, () => exports.memory));
  exports = instance.exports;
  if (exports._initialize) exports._initialize();
  wasm = exports;
  layout();
  wasm.ww_init(width);
  loadSave();
  wasm.ww_platform(platform);
  ui = wasm.ww_ui();
  updatePads();
}

function fail(err) {
  console.error(err);
  dead = true;
  veil.hidden = false;
  errorEl.hidden = false;
  errorEl.textContent = 'The game could not run: ' + (err && err.message || err) + '. Reload the page, or try a current version of Chrome, Safari or Firefox.';
  playBtn.textContent = 'Reload';
  playBtn.disabled = false;
  bar.hidden = true;
}

/* ---------- save ---------- */

function loadSave() {
  const s = store.get(SAVE_KEY);
  if (!s) return;
  let bytes;
  try { bytes = Uint8Array.from(atob(s), (c) => c.charCodeAt(0)); } catch { return; }
  if (!bytes.length || bytes.length > wasm.ww_save_size()) return;
  new Uint8Array(wasm.memory.buffer, wasm.ww_save_ptr(), bytes.length).set(bytes);
  wasm.ww_load(bytes.length);
}

function persist() {
  if (!wasm || !wasm.ww_save_dirty()) return;
  const bytes = new Uint8Array(wasm.memory.buffer, wasm.ww_save_ptr(), wasm.ww_save_size());
  let s = '';
  for (let i = 0; i < bytes.length; i += 8192) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
  store.set(SAVE_KEY, btoa(s));
}

/* ---------- layout ---------- */

const safeEl = $('#safe');
let L = { u: 1 };                    // touch geometry

function layout() {
  const cs = getComputedStyle(safeEl);
  const sa = { t: parseFloat(cs.paddingTop) || 0, r: parseFloat(cs.paddingRight) || 0, b: parseFloat(cs.paddingBottom) || 0, l: parseFloat(cs.paddingLeft) || 0 };
  const vw = app.clientWidth || innerWidth, vh = app.clientHeight || innerHeight;
  const isTouch = platform === TOUCH, portrait = vh > vw;
  const aw = Math.max(1, vw - sa.l - sa.r);
  let ah = Math.max(1, vh - sa.t - sa.b);
  // portrait touch: keep a thumb zone under the picture
  if (isTouch && portrait) ah = Math.max(120, ah - 270);

  const w = Math.min(428, Math.max(320, Math.round(H * aw / ah / 2) * 2));
  if (w !== width || canvas.width !== w) {
    width = w;
    canvas.width = w; canvas.height = H;
    if (wasm) wasm.ww_resize(w);
  }
  const dpr = window.devicePixelRatio || 1;
  let scale = Math.min(aw / width, ah / H);
  const whole = Math.floor(scale * dpr + 1e-6);
  if (whole >= 1 && whole / (scale * dpr) >= 0.92) scale = whole / dpr;
  const cw = width * scale, ch = H * scale;
  const snap = (v) => Math.round(v * dpr) / dpr;
  const left = snap(sa.l + (aw - cw) / 2);
  const top = snap(isTouch && portrait ? sa.t : sa.t + (vh - sa.t - sa.b - ch) / 2);
  Object.assign(canvas.style, { width: cw + 'px', height: ch + 'px', left: left + 'px', top: top + 'px' });

  touch.hidden = !(isTouch && started);
  tools.hidden = !(!isTouch && started);
  if (isTouch) layoutTouch(vw, vh, sa, portrait, top + ch, left);
  if (started) draw();
}

function place(el, cx, cy, size) {
  Object.assign(el.style, { left: (cx - size / 2) + 'px', top: (cy - size / 2) + 'px', width: size + 'px', height: size + 'px' });
}

function layoutTouch(vw, vh, sa, portrait, picBottom, gutter) {
  const short = Math.min(vw, vh);
  let u = short >= 700 ? 1.3 : Math.min(1.08, Math.max(.84, short / 385));
  if (portrait) u = Math.min(u, (vw - sa.l - sa.r) / 372, Math.max(.78, (vh - sa.b - picBottom - 56) / 200));
  const lift = short >= 700 ? vh * .1 : portrait ? Math.max(0, Math.min(60, (vh - sa.b - picBottom - 300) * .5)) : 0;
  const R = 72 * u;
  const restX = sa.l + 14 + R, restY = vh - sa.b - 16 - lift - R;
  // cluster box 204 x 196 units, anchored bottom right
  const bx = vw - sa.r - 8 - 204 * u, by = vh - sa.b - 10 - lift - 196 * u;
  const at = (name, x, y, d) => place(pads[name], bx + x * u, by + y * u, Math.max(44, d * u));
  at('jump', 160, 138, 82);
  at('attack', 68, 154, 80);
  at('shift', 170, 42, 56);
  at('special', 100, 62, 58);
  at('pounce', 33, 76, 56);
  const corners = !portrait && gutter - sa.l >= 54;
  const topY = portrait ? picBottom + 30 : Math.max(sa.t, 4) + 24;
  if (corners) {
    place(pads.map, sa.l + 27, topY, 44);
    place(pads.start, vw - sa.r - 27, topY, 44);
    place(pads.mute, vw - sa.r - 27, topY + 52, 44);
  } else {
    place(pads.map, vw / 2 - 52, topY, 44);
    place(pads.start, vw / 2, topY, 44);
    place(pads.mute, vw / 2 + 52, topY, 44);
  }
  L = { u, R, restX, restY, vw, vh, sa, portrait, picBottom };
  if (stick.id === null) moveStick(restX, restY);
}

function updatePads() {
  const wolf = !!(ui & UI_WOLF);
  const show = {
    shift: !!(ui & UI_SHIFT),
    special: !!(ui & (wolf ? UI_HOWL : UI_FIRE)),
    pounce: !!(ui & UI_POUNCE),
  };
  for (const n in show) {
    const el = pads[n];
    if (show[n] && el.hidden && started && !(ui & UI_TITLE)) {
      el.classList.add('new');
      setTimeout(() => el.classList.remove('new'), 2200);
    }
    el.hidden = !show[n];
  }
  pads.pounce.classList.toggle('dim', !wolf);
  pads.shift.classList.toggle('wolf', wolf);
  pads.shift.querySelector('use').setAttribute('href', wolf ? '#i-shift-wolf' : '#i-shift');
  pads.shift.setAttribute('aria-label', wolf ? 'Shapeshift to man' : 'Shapeshift to wolf');
  pads.special.querySelector('use').setAttribute('href', wolf ? '#i-howl' : '#i-fire');
  pads.special.setAttribute('aria-label', wolf ? 'Howl' : 'Firebrand');
  stickEl.classList.toggle('can-use', !!(ui & UI_USE));
}

/* ---------- platform ---------- */

const TABLES = {
  [KEYBOARD]: ['Keyboard', [['Move, climb', 'Arrows or WASD'], ['Jump', 'Z, K or Space'], ['Attack', 'X or J'], ['Fire / Howl', 'C or L'], ['Shapeshift', 'V, I or Shift'], ['Pounce', 'F or U'], ['Map', 'M or Tab'], ['Pause', 'Enter or Esc'], ['Sound', 'N']]],
  [TOUCH]: ['Touch', [['Move, climb', 'Left thumb, anywhere'], ['Talk, enter', 'Push up'], ['Jump, confirm', 'Boot arrows'], ['Attack', 'Billhook'], ['Shapeshift', 'Moon'], ['Fire / Howl', 'Flame / Wolf'], ['Pounce', 'Claws'], ['Map, pause', 'Top of screen']]],
  [GAMEPAD]: ['Gamepad', [['Move, climb', 'D-pad or left stick'], ['Jump', 'South (A / Cross)'], ['Attack', 'West (X / Square)'], ['Shapeshift', 'North (Y / Triangle)'], ['Fire / Howl', 'East (B / Circle)'], ['Pounce', 'R1 or R2'], ['Map', 'Select'], ['Pause', 'Start']]],
};

function showControls() {
  const [name, rows] = TABLES[platform];
  $('#device').textContent = name + ' controls';
  $('#controls').replaceChildren(...rows.map(([a, b]) => {
    const tr = document.createElement('tr'), th = document.createElement('th'), td = document.createElement('td');
    th.scope = 'row'; th.textContent = a; td.textContent = b;
    tr.append(th, td);
    return tr;
  }));
}

function setPlatform(p) {
  if (p === platform) return;
  platform = p;
  if (p !== TOUCH) releasePointers();
  if (wasm) wasm.ww_platform(p);
  showControls();
  layout();
}

/* ---------- keyboard ---------- */

const KEYS = {
  ArrowUp: UP, KeyW: UP, ArrowDown: DOWN, KeyS: DOWN, ArrowLeft: LEFT, KeyA: LEFT, ArrowRight: RIGHT, KeyD: RIGHT,
  KeyZ: JUMP, KeyK: JUMP, Space: JUMP, KeyX: ATTACK, KeyJ: ATTACK, KeyC: SPECIAL, KeyL: SPECIAL,
  KeyV: SHIFT, KeyI: SHIFT, ShiftLeft: SHIFT, ShiftRight: SHIFT, KeyF: POUNCE, KeyU: POUNCE,
  KeyM: MAP, Tab: MAP, Enter: START, NumpadEnter: START, Escape: START,
};
const held = new Set();

addEventListener('keydown', (e) => {
  if (!started || dead) return;              // the veil keeps normal browser keys
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  unlockAudio();
  if (e.code === 'KeyN') { if (!e.repeat) toggleMute(); e.preventDefault(); return; }
  // a focused tool button keeps Enter and Space
  if (e.target.closest?.('.tool') && (e.code === 'Enter' || e.code === 'Space')) return;
  const bit = KEYS[e.code];
  if (!bit) return;
  e.preventDefault();
  setPlatform(KEYBOARD);
  if (!e.repeat) { held.add(e.code); latch |= bit; }
});
addEventListener('keyup', (e) => {
  if (held.delete(e.code)) e.preventDefault();
});
const keyBits = () => { let b = 0; for (const c of held) b |= KEYS[c]; return b; };

/* ---------- touch ---------- */

const stick = { id: null, x: 0, y: 0, bits: 0 };
const fingers = new Map();           // pointerId -> {type, name, x, y, t}
const arms = [[UP, '.up'], [DOWN, '.down'], [LEFT, '.left'], [RIGHT, '.right']].map(([b, s]) => [b, stickEl.querySelector('.arm' + s)]);
const nub = stickEl.querySelector('.nub');

function moveStick(x, y) {
  stick.x = x; stick.y = y;
  place(stickEl, x, y, (L.R || 72) * 2);
}

function steer(x, y) {
  const u = L.u;
  let dx = x - stick.x, dy = y - stick.y, d = Math.hypot(dx, dy);
  const reach = L.R * .85;
  if (d > reach) {                   // the pad follows a wandering thumb
    const k = (d - reach) / d;
    moveStick(stick.x + dx * k, stick.y + dy * k);
    dx -= dx * k; dy -= dy * k; d = reach;
  }
  let bits = 0;
  if (d > 11 * u) {
    const ax = Math.abs(dx), ay = Math.abs(dy);
    if (ax > ay * .42) bits |= dx < 0 ? LEFT : RIGHT;       // +-67 degrees from level
    if (dy > 17 * u && dy > ax * .7) bits |= DOWN;
    if (-dy > 27 * u && -dy > ax * 1.25) bits |= UP;        // narrow and deliberate
  }
  latch |= bits & ~stick.bits;
  stick.bits = bits;
  for (const [b, el] of arms) el.classList.toggle('on', !!(bits & b));
  nub.setAttribute('cx', 70 + dx / (L.R / 70));
  nub.setAttribute('cy', 70 + dy / (L.R / 70));
}

function dropStick() {
  stick.id = null; stick.bits = 0;
  for (const [, el] of arms) el.classList.remove('on');
  nub.setAttribute('cx', 70); nub.setAttribute('cy', 70);
  if (L.R) moveStick(L.restX, L.restY);
}

function padAt(x, y) {
  let best = null, bestD = Infinity;
  for (const name in pads) {
    const el = pads[name];
    if (el.hidden) continue;
    const r = el.getBoundingClientRect(), rad = el.offsetWidth / 2;
    const d = Math.hypot(x - (r.left + r.width / 2), y - (r.top + r.height / 2)) - rad;
    if (d < (el.classList.contains('top') ? 4 : 16) && d < bestD) { best = name; bestD = d; }
  }
  return best;
}

function syncPads() {
  const down = new Set();
  for (const f of fingers.values()) if (f.type === 'btn' && f.name) down.add(f.name);
  for (const n in pads) pads[n].classList.toggle('down', down.has(n));
}

function press(name) {
  const bit = +pads[name].dataset.b || 0;
  latch |= bit;
  if (bit && navigator.vibrate) try { navigator.vibrate(8); } catch {}
}

const inPicture = (x, y) => {
  const r = canvas.getBoundingClientRect();
  return x >= r.left && x <= r.right && y >= r.top && y <= r.bottom;
};

app.addEventListener('pointerdown', (e) => {
  if (!started || dead || e.target.closest('#tools')) return;
  if (e.pointerType === 'mouse') {
    if ((ui & (UI_MENU | UI_TITLE)) && e.button === 0 && inPicture(e.clientX, e.clientY)) latch |= JUMP;
    return;
  }
  e.preventDefault();
  unlockAudio();
  if (platform !== TOUCH) setPlatform(TOUCH);
  try { app.setPointerCapture(e.pointerId); } catch {}
  const x = e.clientX, y = e.clientY;
  const f = { type: 'none', name: null, x, y, t: performance.now() };
  fingers.set(e.pointerId, f);
  const name = padAt(x, y);
  const menu = ui & (UI_MENU | UI_TITLE);
  const nearRest = Math.hypot(x - L.restX, y - L.restY) < L.R * 1.3;
  const stickZone = x < L.vw * .46 && y > (L.portrait ? L.picBottom + 54 : L.vh * .24);
  if (name) {
    f.type = 'btn'; f.name = name;
    if (name === 'mute') toggleMute(); else press(name);
    syncPads();
  } else if (stick.id === null && (menu ? nearRest : stickZone || nearRest)) {
    f.type = 'stick';
    stick.id = e.pointerId;
    if (!nearRest) moveStick(x, y);
    steer(x, y);
  } else if (menu && inPicture(x, y)) {
    f.type = 'tap';
  } else if (x > L.vw * .5) {
    f.type = 'btn';                  // may slide onto a button
  }
});

app.addEventListener('pointermove', (e) => {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  if (f.type === 'stick') steer(e.clientX, e.clientY);
  else if (f.type === 'btn') {
    let name = padAt(e.clientX, e.clientY);
    if (name && pads[name].classList.contains('top')) name = null;
    if (name !== f.name && !(f.name && pads[f.name].classList.contains('top'))) {
      f.name = name;
      if (name) press(name);
      syncPads();
    }
  }
});

function lift(e) {
  const f = fingers.get(e.pointerId);
  if (!f) return;
  fingers.delete(e.pointerId);
  if (f.type === 'stick') dropStick();
  if (f.type === 'tap' && e.type === 'pointerup' && Math.hypot(e.clientX - f.x, e.clientY - f.y) < 16) {
    const r = canvas.getBoundingClientRect();   // the game decides which menu row was touched
    if (wasm.ww_tap((e.clientX - r.left) / r.width * width | 0, (e.clientY - r.top) / r.height * H | 0)) latch |= JUMP;
  }
  syncPads();
}
for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) app.addEventListener(t, lift);

function releasePointers() {
  fingers.clear();
  dropStick();
  syncPads();
}
function touchBits() {
  let b = stick.bits;
  for (const f of fingers.values()) if (f.type === 'btn' && f.name) b |= +pads[f.name].dataset.b || 0;
  return b;
}
// screen readers and switch access activate buttons with a synthetic click
for (const name in pads) pads[name].addEventListener('click', (e) => {
  if (e.detail !== 0) return;
  if (name === 'mute') toggleMute(); else press(name);
});

/* ---------- gamepad ---------- */

const PAD_MAP = [[0, JUMP], [1, SPECIAL], [2, ATTACK], [3, SHIFT], [5, POUNCE], [7, POUNCE], [8, MAP], [9, START], [12, UP], [13, DOWN], [14, LEFT], [15, RIGHT]];
let padPrev = 0, padIndex = null;

function padBits() {
  let bits = 0;
  let list = [];
  try { list = navigator.getGamepads ? navigator.getGamepads() : []; } catch {}
  for (const g of list) {
    if (!g || !g.connected) continue;
    let b = 0;
    for (const [i, bit] of PAD_MAP) if (g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > .5)) b |= bit;
    const ax = g.axes[0] || 0, ay = g.axes[1] || 0;
    if (ax < -.35) b |= LEFT; if (ax > .35) b |= RIGHT;
    if (ay < -.65) b |= UP; if (ay > .5) b |= DOWN;
    if (b) padIndex = g.index;
    bits |= b;
  }
  const fresh = bits & ~padPrev;
  padPrev = bits;
  if (fresh) {
    setPlatform(GAMEPAD);
    if (!started && !playBtn.disabled && (fresh & (JUMP | START))) { play(); return 0; }
    if (started) unlockAudio();
    latch |= fresh;
  }
  return bits;
}
addEventListener('gamepadconnected', () => { if (!started) setPlatform(GAMEPAD); });
addEventListener('gamepaddisconnected', (e) => {
  if (e.gamepad.index !== padIndex) return;
  padIndex = null; padPrev = 0;
  if (started && wasm && platform === GAMEPAD) { wasm.ww_pause(); setPlatform(matchMedia('(pointer: coarse)').matches ? TOUCH : KEYBOARD); }
});

function rumble() {
  const s = wasm.ww_rumble();
  if (!s) return;
  const ms = 30 + Math.round(s / 255 * 130);
  if (platform === GAMEPAD) {
    const g = navigator.getGamepads?.()[padIndex ?? 0];
    g?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: s / 255, weakMagnitude: Math.min(1, s / 180) })?.catch?.(() => {});
  } else if (platform === TOUCH && navigator.vibrate) {
    try { navigator.vibrate(ms); } catch {}
  }
}

/* ---------- audio ---------- */

let ac = null, gain = null, node = null;

function renderAudio(n) {
  const out = new Int16Array(n);
  if (wasm && !dead) out.set(new Int16Array(wasm.memory.buffer, wasm.ww_audio(n), n));
  return out;
}

function scriptFallback() {
  const sp = ac.createScriptProcessor(1024, 0, 1), ratio = RATE / ac.sampleRate;
  let chunk = renderAudio(512), pos = 0, a = 0, b = 0, frac = 1;
  sp.onaudioprocess = (e) => {
    const out = e.outputBuffer.getChannelData(0);
    for (let i = 0; i < out.length; i++) {
      while (frac >= 1) {
        if (pos >= chunk.length) { chunk = renderAudio(512); pos = 0; }
        a = b; b = chunk[pos++] / 32768; frac -= 1;
      }
      out[i] = a + (b - a) * frac;
      frac += ratio;
    }
  };
  sp.connect(gain);
  node = sp;
}

async function startWorklet() {
  try {
    if (!ac.audioWorklet) throw new Error('no worklet');
    await ac.audioWorklet.addModule('audio-worklet.js?v=' + VERSION);
    const w = new AudioWorkletNode(ac, 'wintermere', { numberOfInputs: 0, outputChannelCount: [1], processorOptions: { rate: RATE } });
    w.port.onmessage = (e) => {
      const n = Math.min(2048, e.data);
      const s = renderAudio(n);
      w.port.postMessage(s, [s.buffer]);
    };
    w.connect(gain);
    node = w;
  } catch {
    scriptFallback();
  }
}

/* Must be reached from a user gesture; safe to call on every one. */
function unlockAudio() {
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC || document.hidden) return;
  try {
    if (ac && ac.state === 'closed') ac = null;
    if (!ac) {
      try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {}
      ac = new AC({ latencyHint: 'interactive' });
      gain = ac.createGain();
      gain.gain.value = muted ? 0 : 1;
      gain.connect(ac.destination);
      const tick = ac.createBufferSource();     // old iOS wants a source started in the gesture
      tick.buffer = ac.createBuffer(1, 1, 22050);
      tick.connect(ac.destination);
      tick.start(0);
      startWorklet();
    }
    if (ac.state !== 'running') ac.resume().catch(() => {});
  } catch (e) { console.warn('audio unavailable', e); }
}
for (const t of ['touchend', 'pointerup', 'click']) addEventListener(t, () => { if (started) unlockAudio(); }, { capture: true, passive: true });

function showMute() {
  for (const el of $$('.mute')) {
    el.setAttribute('aria-pressed', String(!muted));
    const use = el.querySelector('use');
    if (use) use.setAttribute('href', muted ? '#i-mute' : '#i-sound');
    else el.textContent = muted ? 'Sound off' : 'Sound on';
  }
}
function toggleMute() {
  muted = !muted;
  store.set(MUTE_KEY, muted ? '1' : '0');
  if (gain) gain.gain.value = muted ? 0 : 1;
  showMute();
}

/* ---------- full screen ---------- */

const root = document.documentElement;
const canFull = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
async function toggleFull() {
  try {
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    } else {
      await (root.requestFullscreen || root.webkitRequestFullscreen).call(root, { navigationUI: 'hide' });
      if (platform === TOUCH) await screen.orientation?.lock?.('landscape');
    }
  } catch {}                          // refused or unsupported: keep playing in the page
}

/* ---------- loop ---------- */

function draw() {
  if (!wasm || dead) return;
  const px = new Uint8ClampedArray(wasm.memory.buffer, wasm.ww_frame(), width * H * 4);
  ctx.putImageData(new ImageData(px, width, H), 0, 0);
}

function step(buttons) {
  wasm.ww_tick(buttons);
  rumble();
  const now = wasm.ww_ui();
  if (now !== ui) { ui = now; updatePads(); }
}

let last = 0, acc = 0;
function frame(t) {
  if (dead) return;
  requestAnimationFrame(frame);
  try {
    const pad = padBits();
    if (!started || document.hidden) { last = t; return; }
    let dt = last ? t - last : STEP;
    last = t;
    if (Math.abs(dt - STEP) < 1) dt = STEP;           // steady cadence on 60 Hz screens
    acc += Math.min(dt, 100);
    let n = 0;
    while (acc >= STEP - .5 && n < 5) {
      step(keyBits() | touchBits() | pad | latch);
      latch = 0; acc -= STEP; n++;
    }
    if (n === 5) acc = 0;
    if (n) { draw(); persist(); }
  } catch (e) { fail(e); }
}

/* ---------- start, pause ---------- */

function play() {
  if (dead) { location.reload(); return; }
  if (!wasm || started) return;
  started = true;
  unlockAudio();
  veil.hidden = true;
  document.activeElement?.blur?.();
  try { window.focus(); } catch {}
  last = 0; acc = 0; latch = 0;
  layout();
  updatePads();
  wake();
}
playBtn.addEventListener('click', play);
for (const el of $$('button.mute:not(.pad)')) el.addEventListener('click', toggleMute);
for (const el of $$('button.full')) { el.hidden = !canFull; el.addEventListener('click', toggleFull); }

let idleTimer = 0;
function wake() {
  tools.classList.remove('idle');
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => tools.classList.add('idle'), 2200);
}
addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') wake(); });
veil.addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch') setPlatform(TOUCH); });

function releaseAll() {
  held.clear(); latch = 0; padPrev = 0;
  releasePointers();
}
addEventListener('blur', () => {
  releaseAll();
  if (started && wasm && !dead) { try { wasm.ww_pause(); } catch (e) { fail(e); } }
});
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    releaseAll();
    if (started && wasm && !dead) { try { wasm.ww_pause(); persist(); } catch (e) { fail(e); } }
    ac?.suspend().catch(() => {});
  } else {
    last = 0; acc = 0;
    if (started) ac?.resume().catch(() => {});       // iOS may need the next touch instead
  }
});
addEventListener('pagehide', () => { try { persist(); } catch {} });

// no scrolling, zooming, selection or callouts over the game
document.addEventListener('touchmove', (e) => { if (!veil.contains(e.target)) e.preventDefault(); }, { passive: false });
app.addEventListener('touchstart', (e) => { if (!e.target.closest('#tools')) e.preventDefault(); }, { passive: false });
for (const t of ['gesturestart', 'dblclick', 'contextmenu', 'selectstart', 'dragstart']) document.addEventListener(t, (e) => e.preventDefault());

let pending = 0;
const relayout = () => { cancelAnimationFrame(pending); pending = requestAnimationFrame(layout); };
addEventListener('resize', relayout);
addEventListener('orientationchange', () => { releaseAll(); relayout(); setTimeout(relayout, 300); });
window.visualViewport?.addEventListener('resize', relayout);
new ResizeObserver(relayout).observe(app);

if (DEBUG) {
  window.ww = {
    get exports() { return wasm; },
    press(bits, frames = 1) {
      for (let i = 0; i < frames; i++) step(bits);
      draw(); persist();
    },
    get state() {
      return { ready: !!wasm, started, dead, width, ui, platform, muted, held: keyBits() | touchBits() | padPrev,
        audio: ac ? ac.state : null, audioNode: node ? node.constructor.name : null };
    },
  };
}

showControls();
showMute();
layout();
load().then(() => {
  if (dead) return;
  playBtn.textContent = 'Play';
  playBtn.disabled = false;
  bar.hidden = true;
  playBtn.focus({ preventScroll: true });
  requestAnimationFrame(frame);
}).catch(fail);

if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
