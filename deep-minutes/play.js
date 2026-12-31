// The emulator loads only when asked, from this site. Nothing here talks to another one.
// To reuse this page for another game: copy index.html, style.css and play.js to a new folder, change the four data- values
// on #console (the ROM file, a short name for its saves, a number of its own, and where player/ is), and rewrite the words.
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const { rom: ROM, name: NAME, id: ID, player: PLAYER } = $('#console').dataset;
const SLOT = NAME + '.save', SAVES = '/data/saves/mGBA', SRM = SAVES + '/' + ROM.replace(/\.\w+$/, '') + '.srm';
const B = 0, SELECT = 2, START = 3, UP = 4, DOWN = 5, LEFT = 6, RIGHT = 7, A = 8, L = 10, R = 11;
const KEYS = [B, SELECT, START, UP, DOWN, LEFT, RIGHT, A, L, R];
const say = t => { $('#status').textContent = t; };
let running = false;

$('#play').onclick = () => {
  $('#play').disabled = true;
  $('#play span').textContent = 'Loading';
  $('#screen').classList.add('live');
  Object.assign(window, {
    EJS_player: '#game', EJS_core: 'mgba', EJS_gameUrl: ROM, EJS_gameName: NAME, EJS_gameID: Number(ID), EJS_pathtodata: PLAYER,
    EJS_startOnLoaded: true, EJS_CacheLimit: 0, // always the newest build
     EJS_language: 'en-US', EJS_disableAutoLang: false, EJS_color: '#d9694a', EJS_backgroundColor: '#17111d', EJS_volume: 0.8,
    EJS_defaultControls: { 0: {}, 1: {}, 2: {}, 3: {} }, EJS_Buttons: { gamepad: false }, EJS_defaultOptions: { 'virtual-gamepad': 'disabled' },
    EJS_onGameStart() {
      EJS_emulator.controls = { 0: {}, 1: {}, 2: {}, 3: {} }; // buttons are set on this page, under Set up controls
      running = true;
      pace();
      $$('[data-live]').forEach(b => { b.hidden = false; });
      say('Running. The game saves in this browser.');
      $('#console').scrollIntoView({ block: 'nearest' });
      setInterval(keep, 5000);
    },
  });
  const s = document.createElement('script');
  s.src = PLAYER + 'loader.js';
  s.onload = () => {
    $('#play').remove();
    (function hook() {
      if (window.EJS_emulator) EJS_emulator.on('saveDatabaseLoaded', FS => { try { restore(FS); } catch (e) { /* a missing save is a new game */ } });
      else setTimeout(hook, 10);
    })();
  };
  s.onerror = () => {
    $('#play').disabled = false;
    $('#play span').textContent = 'Try again';
    say('The player did not load. Check your connection and try again, or download the game below.');
    s.remove();
  };
  // Ask the site for the newest build first: browsers may keep an old copy for ten minutes.
  fetch(ROM, { cache: 'no-cache' }).then(r => r.arrayBuffer()).catch(() => {}).then(() => document.body.append(s));
};

// Following the screen's refresh is smoothest, but ties game speed to it.
// If the speed is wrong for about 4 seconds, keep time by the clock instead.
function pace() {
  let last = null, t0 = 0, off = 0;
  const reset = () => { last = null; off = 0; };
  addEventListener('visibilitychange', reset);
  const id = setInterval(() => {
    try {
      const g = EJS_emulator.gameManager, n = g.getFrameNum(), t = performance.now();
      const fps = last === null ? 60 : (n - last) * 1000 / (t - t0);
      last = n; t0 = t;
      if (document.hidden || EJS_emulator.paused || fps < 0.4) { reset(); return; }
      off = fps < 54 || fps > 66 ? off + 1 : 0;
      if (off > 1) { g.setVSync(0); clearInterval(id); }
    } catch (e) { /* not ready yet */ }
  }, 2000);
}

// The cartridge save (32 KB) is kept by this page and put back before the game starts.
function keep() {
  try {
    const d = EJS_emulator.gameManager.getSaveFile();
    if (!d || d.every(b => b === 255)) return; // never store a blank cartridge
    let t = '';
    for (let i = 0; i < d.length; i += 4096) t += String.fromCharCode(...d.subarray(i, i + 4096));
    localStorage.setItem(SLOT, btoa(t));
  } catch (e) { say('This browser is not letting the page save. Use the download to keep your progress.'); }
}
function restore(FS) {
  const t = localStorage.getItem(SLOT);
  if (!t) return;
  if (!FS.analyzePath(SAVES).exists) FS.mkdir(SAVES);
  FS.writeFile(SRM, Uint8Array.from(atob(t), c => c.charCodeAt(0)));
}
addEventListener('pagehide', () => { if (running) keep(); });
addEventListener('visibilitychange', () => { if (document.hidden && running) keep(); });

// Buttons can be held by a finger, a controller or the page itself. Each source has its own set.
const src = { keys: new Set(), touch: new Set(), pad: new Set(), combo: new Set() }, was = new Set();
function send() {
  for (const k of KEYS) {
    const on = !setup.open && (src.keys.has(k) || src.touch.has(k) || src.pad.has(k) || src.combo.has(k));
    if (on === was.has(k)) continue;
    if (on) was.add(k); else was.delete(k);
    if (running) try { EJS_emulator.gameManager.simulateInput(0, k, on ? 1 : 0); } catch (e) { /* the game has closed */ }
  }
}

// Touch: the buttons appear with the first tap after Play. A finger may slide from one button to the next.
addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && $('#screen').classList.contains('live') || e.pointerType === 'touch' && e.target.closest('#play')) $('#console').classList.add('touch'); });
const fingers = new Map(), since = new Map(), padEl = $('#pad');
function touch(e) {
  const el = document.elementFromPoint(e.clientX, e.clientY)?.closest('[data-b]');
  fingers.set(e.pointerId, el ? Number(el.dataset.b) : -1);
  refresh();
}
function refresh() {
  src.touch = new Set([...fingers.values()].filter(k => k >= 0));
  $$('#pad [data-b]').forEach(b => b.classList.toggle('on', src.touch.has(Number(b.dataset.b))));
  send();
}
padEl.addEventListener('pointerdown', e => {
  if (!e.target.closest('[data-b]')) return;
  e.preventDefault();
  if (e.target.hasPointerCapture?.(e.pointerId)) e.target.releasePointerCapture(e.pointerId);
  since.set(e.pointerId, performance.now());
  touch(e);
});
addEventListener('pointermove', e => { if (fingers.has(e.pointerId)) touch(e); });
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => {
  if (!fingers.has(e.pointerId)) return;
  const id = e.pointerId, left = 50 - (performance.now() - since.get(id)); // a very quick tap still lasts three pictures
  const up = () => { fingers.delete(id); refresh(); };
  if (left > 0) setTimeout(up, left); else up();
});
padEl.addEventListener('contextmenu', e => e.preventDefault());

// The four-button combo, for people with fewer than four spare fingers.
$('#combo').onclick = () => {
  src.combo = new Set([A, B, SELECT, START]);
  send();
  setTimeout(() => { src.combo.clear(); send(); }, 250);
  toGame();
};
$('#full').onclick = () => {
  const g = $('#console'), go = g.requestFullscreen || g.webkitRequestFullscreen;
  if (go) { go.call(g); toGame(); } else say('This browser has no full screen for games. Turn the phone sideways instead.');
};
$('#pic').onclick = async () => {
  try {
    const png = await EJS_emulator.gameManager.screenshot(), im = await createImageBitmap(new Blob([png]));
    const c = document.createElement('canvas');
    c.width = 1200; c.height = 800;
    const x = c.getContext('2d', { alpha: false });
    x.imageSmoothingEnabled = false;
    x.drawImage(im, 0, 0, 1200, 800);
    c.toBlob(b => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = NAME + '-' + new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-') + '.png';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 9000);
      say('Picture saved.');
    });
  } catch (e) { say('The picture could not be saved. Try again while the game is running.'); }
};

// Keyboard and controllers. Everything a person changes is kept in this browser, for all the games on this site.
const STORE = 'fifth-chair.controls', ORDER = [UP, DOWN, LEFT, RIGHT, A, B, L, R, START, SELECT];
const TITLE = { [UP]: 'Up', [DOWN]: 'Down', [LEFT]: 'Left', [RIGHT]: 'Right', [A]: 'A', [B]: 'B', [L]: 'L', [R]: 'R', [START]: 'START', [SELECT]: 'SELECT' };
const FIRST_KEYS = { [UP]: [38, 'Up arrow'], [DOWN]: [40, 'Down arrow'], [LEFT]: [37, 'Left arrow'], [RIGHT]: [39, 'Right arrow'], [A]: [88, 'X'], [B]: [90, 'Z'], [L]: [81, 'Q'], [R]: [69, 'E'], [START]: [13, 'Enter'], [SELECT]: [86, 'V'] };
let saved = {};
try { saved = JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { /* start from the defaults */ }
if (typeof saved !== 'object') saved = {};
saved.pads = saved.pads || {};
const store = () => { try { localStorage.setItem(STORE, JSON.stringify(saved)); } catch (e) { hint('This browser is not letting the page remember your controls.'); } };
const keys = () => saved.keys || FIRST_KEYS;
const toGame = () => { if (running) EJS_emulator.elements.parent.focus({ preventScroll: true }); };

// A controller input is a button {b}, one end of an axis {a, d} or a direction on a hat switch {h}.
// Defaults go by place, as on a real Game Boy Advance: A is the right-hand button and B the lower one.
// Browsers call a layout "standard" when they know the controller. Plain USB pads often come through raw,
// usually with the four face buttons numbered top, right, bottom, left.
const STICK = { [UP]: { a: 1, d: -1 }, [DOWN]: { a: 1, d: 1 }, [LEFT]: { a: 0, d: -1 }, [RIGHT]: { a: 0, d: 1 } };
const HAT = [UP, RIGHT, DOWN, LEFT];
function firstPad(g) {
  const std = g.mapping === 'standard', few = !std && g.buttons.length < 10, b = (...n) => n.map(i => ({ b: i })), m = {};
  m[A] = b(1); m[B] = b(std ? 0 : 2);
  m[L] = few ? b(4) : b(4, 6); m[R] = few ? b(5) : b(5, 7);
  m[SELECT] = b(few ? 6 : 8); m[START] = b(few ? 7 : 9);
  [UP, DOWN, LEFT, RIGHT].forEach((k, i) => { m[k] = [...(std || g.buttons.length > 15 ? b(12 + i) : []), ...(std ? [] : [{ h: HAT.indexOf(k) }]), STICK[k]]; });
  return m;
}
const padMap = g => saved.pads[g.id] || firstPad(g);
const same = (x, y) => x.b === y.b && x.a === y.a && x.d === y.d && x.h === y.h;
const down = (g, i, t = 0.5) => !!g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > t);
function hat(g) { // eight directions share one axis on raw controllers; at rest it reads outside -1 to 1, or 0
  const v = g.axes[9], n = (v + 1) * 3.5, i = Math.round(n);
  if (g.mapping === 'standard' || v === undefined || Math.abs(v) > 1.01 || Math.abs(n - i) > 0.06) return [];
  return i % 2 ? [(i - 1) / 2, (i + 1) / 2 % 4] : [i / 2];
}
const pressed = (g, x) => x.h !== undefined ? hat(g).includes(x.h) : x.a !== undefined ? (g.axes[x.a] || 0) * x.d > 0.6 : down(g, x.b, g.mapping === 'standard' && (x.b === 6 || x.b === 7) ? 0.25 : 0.5);
function padHeld(g) {
  const m = padMap(g), now = new Set(ORDER.filter(k => (m[k] || []).some(x => pressed(g, x))));
  // The stick keeps steering after the D-pad has been set by hand, unless it was given another job.
  if (!Object.values(m).flat().some(x => x.a === 0 || x.a === 1)) for (const k in STICK) if (pressed(g, STICK[k])) now.add(Number(k));
  return now;
}
const padName = g => g.id.replace(/\s*\((standard gamepad|vendor:|[^)]*product:)[^)]*\)?\s*\)?/gi, '').replace(/^[0-9a-f]{1,4}-[0-9a-f]{1,4}-/i, '').trim() || 'Controller';
const PLACES = ['Bottom button', 'Right button', 'Left button', 'Top button', 'Left bumper', 'Right bumper', 'Left trigger', 'Right trigger', 'Select or View', 'Start or Menu', 'Left stick press', 'Right stick press', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right', 'Home'];
function inputName(g, k, list) {
  if (list.some(x => x.a !== undefined && STICK[k] && same(x, STICK[k])) && (list.length > 1 || g.mapping !== 'standard')) return 'D-pad or stick';
  return list.slice(0, 1).map(x => x.h !== undefined ? 'D-pad ' + ['up', 'right', 'down', 'left'][x.h]
    : x.a !== undefined ? (x.a < 2 ? 'Stick ' + (x.a ? (x.d < 0 ? 'up' : 'down') : (x.d < 0 ? 'left' : 'right')) : 'Axis ' + (x.a + 1) + (x.d < 0 ? ' back' : ' forward'))
      : g.mapping === 'standard' && PLACES[x.b] || 'Button ' + (x.b + 1))[0] || 'Not set';
}

// The panel.
const setup = document.createElement('dialog');
setup.id = 'setup';
setup.setAttribute('aria-labelledby', 'setup-title');
setup.innerHTML = '<h2 id="setup-title">Set up controls</h2><p id="setup-pad"></p><p id="setup-hint" role="status"></p>'
  + '<table><thead><tr><th scope="col">Button</th><th scope="col">Keyboard</th><th scope="col">Controller</th></tr></thead><tbody>'
  + ORDER.map(k => `<tr data-k="${k}"><th scope="row">${TITLE[k]}</th><td><button type="button" data-set="key"></button></td><td><button type="button" data-set="pad"></button></td></tr>`).join('')
  + '</tbody></table><p class="actions"><button type="button" id="setup-all">Set the controller in one go</button><button type="button" id="setup-swap">Swap A and B</button>'
  + '<button type="button" id="setup-pad0">Reset the controller</button><button type="button" id="setup-key0">Reset the keyboard</button><button type="button" id="setup-done">Done</button></p>';
document.body.append(setup);
const hint = t => { $('#setup-hint').textContent = t; };
const IDLE = 'Choose a box, then press the button or key you want there. Rows light up as you press.';
let asking = null, rest = null, queue = [], current = null, shown = '', wePaused = false;
const pads = () => [...(navigator.getGamepads?.() || [])].filter(g => g?.connected);
const pad = () => { const all = pads(); return all.find(g => g.index === current) || all[0]; };

function draw() {
  const g = pad(), m = g && padMap(g);
  shown = g ? g.index + g.id : '';
  $('#setup-pad').textContent = g ? 'Controller: ' + padName(g) : 'No controller yet. Plug one in and press any button on it.';
  $$('#setup [data-k]').forEach(row => {
    const k = Number(row.dataset.k), [key, box] = row.querySelectorAll('button'), wait = kind => asking && asking.k === k && asking.kind === kind;
    key.textContent = wait('key') ? 'Press a key' : keys()[k][1];
    box.textContent = wait('pad') ? 'Press a button' : g ? inputName(g, k, m[k] || []) : 'No controller';
    box.disabled = !g;
    key.setAttribute('aria-label', TITLE[k] + ', keyboard: ' + key.textContent);
    box.setAttribute('aria-label', TITLE[k] + ', controller: ' + box.textContent);
    key.classList.toggle('wait', !!wait('key'));
    box.classList.toggle('wait', !!wait('pad'));
  });
  for (const id of ['all', 'swap', 'pad0']) $('#setup-' + id).disabled = !g;
}
function ask(k, kind) {
  asking = { k, kind };
  rest = null;
  hint(kind === 'key' ? 'Press the key for ' + TITLE[k] + '. Escape leaves it as it was.'
    : 'Press ' + TITLE[k] + ' on the controller.' + (queue.length ? ' Any key on the keyboard skips it.' : ' Escape leaves it as it was.'));
  draw();
}
function next() {
  asking = null;
  if (queue.length) ask(queue.shift(), 'pad'); else { hint(IDLE); draw(); }
}
// Giving an input to one button takes it from any other, which gets the old one in return.
function setPad(g, k, x) {
  const m = structuredClone(padMap(g)), old = (m[k] || []).filter(y => !same(x, y));
  for (const j of ORDER) if (j !== k && (m[j] || []).some(y => same(x, y))) {
    m[j] = m[j].filter(y => !same(x, y));
    if (!m[j].length) m[j] = old;
  }
  m[k] = [x];
  saved.pads[g.id] = m;
  store();
}
function setKey(k, code, name) {
  const m = structuredClone(keys()), old = m[k];
  for (const j of ORDER) if (j !== k && m[j][0] === code) m[j] = old;
  m[k] = [code, name];
  saved.keys = m;
  store();
}
function inputs(g) {
  const all = g.buttons.map((_, i) => ({ b: i })).filter(x => pressed(g, x));
  hat(g).forEach(h => all.push({ h }));
  g.axes.forEach((v, i) => { if ((i !== 9 || g.mapping === 'standard') && Math.abs(v - rest.axes[i]) > 0.6 && Math.abs(v) > 0.6) all.push({ a: i, d: Math.sign(v) }); });
  return all;
}
function listen(g) {
  if (!rest || rest.index !== g.index) { rest = { index: g.index, axes: [...g.axes], clear: false }; return; }
  const all = inputs(g);
  if (!rest.clear) { // wait until everything is let go first
    if (!g.buttons.some((_, i) => down(g, i)) && !hat(g).length && !all.length) rest.clear = true;
    else rest.axes = [...g.axes];
    return;
  }
  if (all.length) { setPad(g, asking.k, all[0]); next(); }
}

setup.addEventListener('click', e => {
  const box = e.target.closest('[data-set]');
  if (box) { queue = []; ask(Number(box.closest('[data-k]').dataset.k), box.dataset.set); }
});
$('#setup-all').onclick = () => { queue = [...ORDER]; next(); };
$('#setup-swap').onclick = () => { const g = pad(), m = structuredClone(padMap(g)); [m[A], m[B]] = [m[B], m[A]]; saved.pads[g.id] = m; store(); queue = []; next(); hint('A and B are swapped.'); };
$('#setup-pad0').onclick = () => { delete saved.pads[pad().id]; store(); queue = []; next(); hint('The controller is back to the usual buttons.'); };
$('#setup-key0').onclick = () => { delete saved.keys; store(); queue = []; next(); hint('The keyboard is back to the usual keys.'); };
$('#setup-done').onclick = () => setup.close();
$$('.setup').forEach(b => {
  b.hidden = false;
  b.onclick = () => {
    queue = [];
    next();
    setup.showModal();
    src.keys.clear();
    send();
    try { if (running && !EJS_emulator.paused) { EJS_emulator.pause(true); wePaused = true; } } catch (e) { /* the game runs on */ }
  };
});
setup.addEventListener('close', () => {
  asking = null;
  queue = [];
  if (wePaused) try { EJS_emulator.play(true); } catch (e) { /* it was closed meanwhile */ }
  wePaused = false;
  toGame();
});

const keyName = e => ({ ' ': 'Space', ArrowUp: 'Up arrow', ArrowDown: 'Down arrow', ArrowLeft: 'Left arrow', ArrowRight: 'Right arrow' })[e.key] || (e.key.length === 1 ? e.key.toUpperCase() : e.key);
addEventListener('keydown', e => {
  if (setup.open) {
    if (asking) {
      e.preventDefault();
      e.stopImmediatePropagation();
      if (e.repeat) return;
      if (asking.kind === 'key' && e.key !== 'Escape') setKey(asking.k, e.keyCode, keyName(e));
      else if (e.key === 'Escape') queue = [];
      next();
    } else $$('#setup [data-k]').forEach(r => { if (keys()[r.dataset.k][0] === e.keyCode) r.classList.add('key'); });
    return;
  }
  if (!running || e.ctrlKey || e.metaKey || e.altKey || !e.target.closest?.('#game') || e.target.matches('input,select,textarea')) return;
  const k = ORDER.find(j => keys()[j][0] === e.keyCode);
  if (k === undefined) return;
  e.preventDefault();
  src.keys.add(k);
  send();
}, true);
addEventListener('keyup', e => {
  $$('#setup .key').forEach(r => { if (keys()[r.dataset.k][0] === e.keyCode) r.classList.remove('key'); });
  const k = ORDER.find(j => keys()[j][0] === e.keyCode);
  if (k !== undefined && src.keys.delete(k)) send();
}, true);
addEventListener('blur', () => { src.keys.clear(); send(); });

let seen = null;
function poll() {
  const now = new Set(), all = pads();
  for (const g of all) {
    const held = padHeld(g);
    if (held.size || g.buttons.some((_, i) => down(g, i))) current = g.index;
    held.forEach(k => now.add(k));
  }
  const g = pad(), name = g ? padName(g) : '';
  if (name !== seen) { seen = name; $('#gp').textContent = g ? 'Controller ready: ' + name + '.' : 'Controllers work too. Plug one in and press any button.'; }
  if (setup.open) {
    if ((g ? g.index + g.id : '') !== shown) draw();
    if (g && asking?.kind === 'pad') listen(g);
    $$('#setup [data-k]').forEach(r => r.classList.toggle('on', !asking && now.has(Number(r.dataset.k))));
  }
  src.pad = now;
  send();
  requestAnimationFrame(poll);
}
poll();
