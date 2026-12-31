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
  const key = value => ({ value, value2: '' }), p = {};
  for (let i = 0; i < 30; i++) p[i] = key('');
  Object.assign(p, { [B]: key('z'), [SELECT]: key('v'), [START]: key('enter'), [UP]: key('up arrow'), [DOWN]: key('down arrow'), [LEFT]: key('left arrow'), [RIGHT]: key('right arrow'), [A]: key('x'), [L]: key('q'), [R]: key('e') });
  Object.assign(window, {
    EJS_player: '#game', EJS_core: 'mgba', EJS_gameUrl: ROM, EJS_gameName: NAME, EJS_gameID: Number(ID), EJS_pathtodata: PLAYER,
    EJS_startOnLoaded: true, EJS_CacheLimit: 0, // always the newest build
     EJS_language: 'en-US', EJS_disableAutoLang: false, EJS_color: '#d9694a', EJS_backgroundColor: '#17111d', EJS_volume: 0.8,
    EJS_defaultControls: { 0: p, 1: {}, 2: {}, 3: {} }, EJS_defaultOptions: { 'virtual-gamepad': 'disabled' },
    EJS_onGameStart() {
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
  document.body.append(s);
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
const src = { touch: new Set(), pad: new Set(), combo: new Set() }, was = new Set();
function send() {
  for (const k of KEYS) {
    const on = src.touch.has(k) || src.pad.has(k) || src.combo.has(k);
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
};
$('#full').onclick = () => {
  const g = $('#console'), go = g.requestFullscreen || g.webkitRequestFullscreen;
  if (go) go.call(g); else say('This browser has no full screen for games. Turn the phone sideways instead.');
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

// Controllers, standard layout. The stick and the triggers both work.
const down = (g, i, t = 0.5) => !!g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > t);
let seen = false;
function poll() {
  const now = new Set();
  let any = false;
  for (const g of navigator.getGamepads?.() || []) {
    if (!g?.connected) continue;
    any = true;
    const x = g.axes[0] || 0, y = g.axes[1] || 0, on = (k, v) => { if (v) now.add(k); };
    on(A, down(g, 0)); on(B, down(g, 1) || down(g, 2));
    on(L, down(g, 4) || down(g, 6, 0.25)); on(R, down(g, 5) || down(g, 7, 0.25));
    on(SELECT, down(g, 8)); on(START, down(g, 9));
    on(UP, down(g, 12) || y < -0.6); on(DOWN, down(g, 13) || y > 0.6); on(LEFT, down(g, 14) || x < -0.6); on(RIGHT, down(g, 15) || x > 0.6);
  }
  if (any !== seen) { seen = any; $('#gp').textContent = any ? 'Controller ready.' : 'Controllers work too. Plug one in and press any button.'; }
  src.pad = now;
  send();
  requestAnimationFrame(poll);
}
poll();
