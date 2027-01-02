// Copies the save of the Deep Minutes page into this page's own. The other page's save is only read, never changed.
(() => {
  const FROM = 'deep-minutes.save', TO = 'deep-minutes-build-37.save', b = document.querySelector('#bring'), t = document.querySelector('#brought');
  let sure = false;
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  if (!get(FROM)) return;
  b.hidden = false;
  b.onclick = () => {
    if (running || document.querySelector('#play')?.disabled || !document.querySelector('#play')) { t.textContent = 'The game is already running. Reload this page, then copy the save before you press Play.'; return; }
    if (get(TO) && !sure) { sure = true; b.textContent = 'Yes, replace it'; t.textContent = 'Build 37 already has a save here. Copying replaces that one.'; return; }
    try { localStorage.setItem(TO, get(FROM)); t.textContent = 'Copied. Your Deep Minutes save is still where it was. Press Play, then Continue.'; b.hidden = true; }
    catch (e) { t.textContent = 'This browser is not letting the page save, so nothing was copied.'; }
  };
})();
