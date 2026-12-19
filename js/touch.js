// Touch controls: write into G.keys with keyboard codes. Shown only on touch devices.
(function () {
  window.G = window.G || {}; G.keys = G.keys || {};
  if (!('ontouchstart' in window) && !(navigator.maxTouchPoints > 0)) return;
  const css = document.createElement('style');
  css.textContent = `.tc{position:fixed;z-index:50;user-select:none;-webkit-user-select:none;touch-action:none}
  .tb{position:fixed;z-index:50;border-radius:50%;background:rgba(255,255,255,.18);border:2px solid rgba(255,255,255,.5);color:#fff;font:bold 14px sans-serif;display:flex;align-items:center;justify-content:center;touch-action:none;user-select:none;-webkit-user-select:none}
  .tb.on{background:rgba(255,200,60,.55)}`;
  document.head.appendChild(css);
  const held = new Map(); // pointerId -> {codes}
  const press = (id, codes) => { held.set(id, codes); codes.forEach(c => G.keys[c] = true); };
  const release = id => { (held.get(id) || []).forEach(c => G.keys[c] = false); held.delete(id); };
  function btn(label, codes, style, tap) {
    const b = document.createElement('div'); b.className = 'tb'; b.textContent = label;
    Object.assign(b.style, style); document.body.appendChild(b);
    b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); b.classList.add('on'); press(e.pointerId, codes); if (tap) setTimeout(() => release(e.pointerId), 80); });
    const up = e => { b.classList.remove('on'); release(e.pointerId); };
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
  }
  const sz = 'min(18vmin,90px)';
  const big = { width: sz, height: sz };
  btn('JUMP', ['Space'], { ...big, right: '3vmin', bottom: 'calc(3vmin + 20vmin)' });
  btn('ATK', ['KeyJ'], { ...big, right: 'calc(3vmin + 20vmin)', bottom: '3vmin' });
  btn('SPC', ['KeyK'], { ...big, right: '3vmin', bottom: '3vmin' });
  [1, 2, 3].forEach((n, i) => btn(n, ['Digit' + n], { width: '11vmin', height: '11vmin', maxWidth: '56px', maxHeight: '56px', top: '2vmin', left: `calc(50% + ${(i - 1) * 13}vmin - 5.5vmin)` }, true));
  // joystick (left)
  const base = document.createElement('div'); base.className = 'tc';
  Object.assign(base.style, { left: '3vmin', bottom: '3vmin', width: '28vmin', height: '28vmin', maxWidth: '140px', maxHeight: '140px', borderRadius: '50%', background: 'rgba(255,255,255,.12)', border: '2px solid rgba(255,255,255,.4)' });
  const nub = document.createElement('div');
  Object.assign(nub.style, { position: 'absolute', left: '50%', top: '50%', width: '40%', height: '40%', margin: '-20% 0 0 -20%', borderRadius: '50%', background: 'rgba(255,255,255,.5)' });
  base.appendChild(nub); document.body.appendChild(base);
  let jid = null;
  function move(e) {
    const r = base.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    let dx = e.clientX - cx, dy = e.clientY - cy, m = r.width / 2, d = Math.hypot(dx, dy);
    if (d > m) { dx *= m / d; dy *= m / d; }
    nub.style.transform = `translate(${dx}px,${dy}px)`;
    const k = G.keys; k.ArrowLeft = dx < -m * 0.3; k.ArrowRight = dx > m * 0.3; k.ArrowUp = dy < -m * 0.6;
  }
  const stop = e => { if (e.pointerId !== jid) return; jid = null; nub.style.transform = ''; const k = G.keys; k.ArrowLeft = k.ArrowRight = k.ArrowUp = false; };
  base.addEventListener('pointerdown', e => { e.preventDefault(); jid = e.pointerId; base.setPointerCapture(e.pointerId); move(e); });
  base.addEventListener('pointermove', e => { if (e.pointerId === jid) move(e); });
  base.addEventListener('pointerup', stop); base.addEventListener('pointercancel', stop);
  document.addEventListener('gesturestart', e => e.preventDefault());
})();
