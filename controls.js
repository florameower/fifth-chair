// Keyboard and controllers for the Game Boy Advance games on this site, with the Set up controls panel. One copy, used by every page.
// A page loads this file before its own script and calls gbaControls({ running, change, named }):
//   running() says whether the game has started, change() is called when a held button may have changed, named(name) when a controller comes or goes ('').
// It gets back { open, has(button), toGame }. Any button with the class "setup" opens the panel.
// The emulator's own control settings are switched off by the page (EJS_Buttons and EJS_emulator.controls), so there is one place to change buttons.
function gbaControls(page) {
// Keyboard and controllers. Everything a person changes is kept in this browser, for all the games on this site.
const B = 0, SELECT = 2, START = 3, UP = 4, DOWN = 5, LEFT = 6, RIGHT = 7, A = 8, L = 10, R = 11;
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const STORE = 'fifth-chair.controls', ORDER = [UP, DOWN, LEFT, RIGHT, A, B, L, R, START, SELECT];
const TITLE = { [UP]: 'Up', [DOWN]: 'Down', [LEFT]: 'Left', [RIGHT]: 'Right', [A]: 'A', [B]: 'B', [L]: 'L', [R]: 'R', [START]: 'START', [SELECT]: 'SELECT' };
const FIRST_KEYS = { [UP]: [38, 'Up arrow'], [DOWN]: [40, 'Down arrow'], [LEFT]: [37, 'Left arrow'], [RIGHT]: [39, 'Right arrow'], [A]: [88, 'X'], [B]: [90, 'Z'], [L]: [81, 'Q'], [R]: [69, 'E'], [START]: [13, 'Enter'], [SELECT]: [86, 'V'] };
let saved = {};
try { saved = JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { /* start from the defaults */ }
if (typeof saved !== 'object') saved = {};
saved.pads = saved.pads || {};
const store = () => { try { localStorage.setItem(STORE, JSON.stringify(saved)); } catch (e) { hint('This browser is not letting the page remember your controls.'); } };
const keys = () => saved.keys || FIRST_KEYS;
const toGame = () => { if (page.running()) EJS_emulator.elements.parent.focus({ preventScroll: true }); };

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
const held = { keys: new Set(), pad: new Set() };
const setup = document.createElement('dialog');
setup.id = 'setup';
setup.setAttribute('aria-labelledby', 'setup-title');
setup.innerHTML = '<h2 id="setup-title">Set up controls</h2><p id="setup-pad"></p><p id="setup-hint" role="status"></p>'
  + '<table><thead><tr><th scope="col">Button</th><th scope="col">Keyboard</th><th scope="col">Controller</th></tr></thead><tbody>'
  + ORDER.map(k => `<tr data-k="${k}"><th scope="row">${TITLE[k]}</th><td><button type="button" data-set="key"></button></td><td><button type="button" data-set="pad"></button></td></tr>`).join('')
  + '</tbody></table><p class="actions"><button type="button" id="setup-all">Set the controller in one go</button><button type="button" id="setup-swap">Swap A and B</button>'
  + '<button type="button" id="setup-pad0">Reset the controller</button><button type="button" id="setup-key0">Reset the keyboard</button><button type="button" id="setup-done">Done</button></p>';
const look = document.createElement('style');
look.textContent = `
#setup{width:min(94vw,44rem);max-height:94vh;overflow:auto;background:var(--night,var(--marble));color:var(--paper,var(--lamp));border:1px solid var(--rule,#1d4a39);border-top:4px solid var(--chair,var(--brass));padding:1.3rem clamp(1rem,3vw,1.8rem)}
#setup::backdrop{background:#0b070ed9}
#setup p{margin-bottom:.5rem}
#setup-pad{font-weight:700;overflow-wrap:anywhere}
#setup-hint{min-height:3em;color:var(--quiet,#c5cdb4)}
#setup table{width:100%;table-layout:fixed}
#setup th:first-child{width:5.4em;padding-left:.5em}
#setup th,#setup td{padding:.2em .5em .2em 0;vertical-align:middle}
#setup tbody th{padding-left:.5em}
#setup td button{width:100%;min-height:36px;font:400 1.05rem/1.15 var(--body);color:var(--paper,var(--lamp));background:var(--floor,var(--felt));border:1px solid var(--rule,#1d4a39);padding:.3em .6em;text-align:left;cursor:pointer}
#setup td button:hover:enabled{border-color:var(--sun,var(--lamp))}
#setup td button.wait{background:var(--sun,var(--lamp));border-color:var(--sun,var(--lamp));color:var(--night,var(--marble));font-weight:700}
#setup button:disabled{color:var(--quiet,#c5cdb4);cursor:default;opacity:.65}
#setup tr.on th,#setup tr.key th{background:var(--chair,var(--brass));color:var(--night,var(--marble))}
#setup .actions{justify-content:flex-start;margin:1rem 0 0}
#setup .actions button{font-size:1rem;padding:.55em .8em}
#setup h2{margin-top:0}
#setup .actions{display:flex;flex-wrap:wrap;gap:.6rem}
`;
document.head.append(look);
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
    held.keys.clear();
    page.change();
    try { if (page.running() && !EJS_emulator.paused) { EJS_emulator.pause(true); wePaused = true; } } catch (e) { /* the game runs on */ }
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
  if (!page.running() || e.ctrlKey || e.metaKey || e.altKey || !e.target.closest?.('#game') || e.target.matches('input,select,textarea')) return;
  const k = ORDER.find(j => keys()[j][0] === e.keyCode);
  if (k === undefined) return;
  e.preventDefault();
  held.keys.add(k);
  page.change();
}, true);
addEventListener('keyup', e => {
  $$('#setup .key').forEach(r => { if (keys()[r.dataset.k][0] === e.keyCode) r.classList.remove('key'); });
  const k = ORDER.find(j => keys()[j][0] === e.keyCode);
  if (k !== undefined && held.keys.delete(k)) page.change();
}, true);
addEventListener('blur', () => { held.keys.clear(); page.change(); });

let seen = null;
function poll() {
  const now = new Set(), all = pads();
  for (const g of all) {
    const held = padHeld(g);
    if (held.size || g.buttons.some((_, i) => down(g, i))) current = g.index;
    held.forEach(k => now.add(k));
  }
  const g = pad(), name = g ? padName(g) : '';
  if (name !== seen) { seen = name; page.named(name); }
  if (setup.open) {
    if ((g ? g.index + g.id : '') !== shown) draw();
    if (g && asking?.kind === 'pad') listen(g);
    $$('#setup [data-k]').forEach(r => r.classList.toggle('on', !asking && now.has(Number(r.dataset.k))));
  }
  held.pad = now;
  page.change();
  requestAnimationFrame(poll);
}
requestAnimationFrame(poll);
return { get open() { return setup.open; }, has: k => held.keys.has(k) || held.pad.has(k), toGame };
}
