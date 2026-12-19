// PIXEL: Three.js renderer (side view, slight tilt). Falls back to render.js if WebGL fails.
(function () {
  var G = window.G = window.G || {};
  if (!window.THREE) return;
  var T = THREE, U = 40, GY = 460;
  var gl = document.getElementById('gl'), hud = document.getElementById('game');
  var R;
  try { R = new T.WebGLRenderer({ canvas: gl, antialias: true }); } catch (e) { return; }
  if (!R || !R.getContext()) return;
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  document.body.classList.add('gl3d');

  var scene = new T.Scene(); scene.background = new T.Color(0x0b0620); scene.fog = new T.Fog(0x1a0b33, 28, 70);
  var cam = new T.PerspectiveCamera(40, 16 / 9, 0.1, 200);
  scene.add(new T.HemisphereLight(0x9a8cff, 0x2a1048, 0.9));
  var sun = new T.DirectionalLight(0xffffff, 0.9); sun.position.set(-6, 14, 12); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); var sc = sun.shadow.camera; sc.left = -18; sc.right = 18; sc.top = 12; sc.bottom = -4; sc.far = 50;
  scene.add(sun);
  var rim = new T.DirectionalLight(0xb060ff, 1.1); rim.position.set(6, 8, -10); scene.add(rim);
  var rim2 = new T.DirectionalLight(0x40d0ff, 0.6); rim2.position.set(-8, 5, -8); scene.add(rim2);

  function mat(col, em) { return new T.MeshStandardMaterial({ color: col, roughness: 0.55, metalness: 0.25, emissive: em || 0x000000 }); }
  var outMat = new T.MeshBasicMaterial({ color: 0x050010, side: T.BackSide });
  function add(par, geo, col, x, y, z, o) {
    var m = new T.Mesh(geo, mat(col, o && o.em)); m.position.set(x, y, z); m.castShadow = true;
    if (!o || o.line !== false) { var l = new T.Mesh(geo, outMat); l.scale.setScalar(1.09); m.add(l); }
    if (o && o.rot) m.rotation.set(o.rot[0], o.rot[1], o.rot[2]);
    if (o && o.sc) m.scale.set(o.sc[0], o.sc[1], o.sc[2]);
    par.add(m); return m;
  }
  var box = function (w, h, d) { return new T.BoxGeometry(w, h, d); }, sph = function (r) { return new T.SphereGeometry(r, 12, 10); },
    cone = function (r, h) { return new T.ConeGeometry(r, h, 6); }, cyl = function (a, b, h) { return new T.CylinderGeometry(a, b, h, 10); };

  // ---- heroes (feet at origin, face +x) ----
  function makeHero(id) {
    var g = new T.Group(), parts = {};
    var main = id === 'bulwark' ? 0x2f6bff : id === 'voltra' ? 0xf4d41f : 0xe0402a;
    var sec = id === 'bulwark' ? 0xf2f6ff : id === 'voltra' ? 0x7a2fd0 : 0xff9a2e;
    var big = id === 'titanfist' ? 1.25 : 1;
    parts.lleg = add(g, box(0.28, 0.7, 0.3), 0x222233, 0, 0.35, -0.16); parts.rleg = add(g, box(0.28, 0.7, 0.3), 0x222233, 0, 0.35, 0.16);
    add(g, box(0.5 * big, 0.75, 0.7 * big), main, 0, 1.08, 0);
    add(g, box(0.52 * big, 0.14, 0.72 * big), sec, 0, 0.78, 0);
    add(g, sph(0.24), id === 'voltra' ? 0xe8d0ff : 0xe6b99a, 0.02, 1.7, 0);
    add(g, box(0.06, 0.1, 0.1), 0x000000, 0.22, 1.72, 0, { line: false });
    add(g, cone(0.17, 0.24), sec, 0.27, 1.1, 0, { em: sec, line: false, rot: [0, 0, -Math.PI / 2] }).scale.set(0.5, 0.3, 0.5); // chest emblem
    var cape = add(g, box(0.06, 1.0, 0.6 * big), sec, -0.3 * big, 1.15, 0, { rot: [0, 0, 0.15] }); parts.cape = cape;
    parts.arm = add(g, box(0.2, 0.6, 0.2), main, 0.05, 1.2, 0.42 * big);
    add(g, box(0.2, 0.6, 0.2), main, 0.05, 1.2, -0.42 * big);
    if (id === 'bulwark') { add(g, cyl(0.55, 0.55, 0.1), sec, 0.35, 1.15, 0.5, { rot: [Math.PI / 2, 0, Math.PI / 2], em: 0x1030a0 }); add(g, cyl(0.38, 0.38, 0.12), main, 0.36, 1.15, 0.5, { rot: [Math.PI / 2, 0, Math.PI / 2], line: false });
      add(g, cyl(0.27, 0.3, 0.2), main, 0.02, 1.88, 0); add(g, box(0.06, 0.3, 0.1), sec, 0.02, 2.1, 0); }
    else if (id === 'voltra') { for (var i = -1; i <= 1; i++) add(g, cone(0.1, 0.4), sec, 0 - i * 0.05, 2.02, i * 0.14, { em: 0x401080, rot: [i * 0.5, 0, 0] });
      parts.orb = add(g, sph(0.2), 0xffe84a, 0.45, 1.3, -0.45, { em: 0xffe030, line: false }); }
    else { var f1 = add(g, sph(0.34), sec, 0.45, 0.85, 0.65, { em: 0x802000 }), f2 = add(g, sph(0.34), sec, 0.45, 0.85, -0.65, { em: 0x802000 }); add(g, box(0.5, 0.12, 0.3), 0x802010, 0, 1.95, 0); }
    g.scale.setScalar(1.0); g.userData = parts; return g;
  }
  // ---- boss ----
  var boss = new T.Group(), crown = new T.Group(), bossParts = {};
  (function () {
    var A = 0x3a1a6e, B = 0x22103f, C = 0x6a30c8;
    add(boss, box(1.3, 2.0, 1.1), B, 0, 1.0, -0.6); add(boss, box(1.3, 2.0, 1.1), B, 0, 1.0, 0.6);
    add(boss, box(1.9, 2.6, 2.4), A, 0, 3.2, 0); add(boss, box(2.0, 0.3, 2.5), C, 0, 4.4, 0);
    for (var s = -1; s <= 1; s += 2) { add(boss, sph(0.9), C, 0, 4.4, s * 1.7); add(boss, cone(0.4, 1.5), C, 0, 5.4, s * 1.8, { em: 0x300060 }); add(boss, box(0.8, 2.2, 0.8), A, 0.1, 3.0, s * 1.75); add(boss, sph(0.65), B, 0.3, 1.8, s * 1.75); }
    bossParts.core = add(boss, sph(0.4), 0xe0a8ff, 1.0, 3.5, 0, { em: 0xb040ff, line: false });
    add(boss, box(1.1, 1.2, 1.3), B, 0, 5.2, 0); bossParts.eyes = add(boss, box(0.1, 0.18, 0.9), 0xff3cf0, 0.58, 5.3, 0, { em: 0xff3cf0, line: false });
    // crown (floating)
    for (var i = 0; i < 7; i++) { var a = i / 7 * Math.PI * 2; add(crown, cone(0.16, 0.8 + (i % 2) * 0.4), 0x9a40ff, Math.cos(a) * 0.7, 0, Math.sin(a) * 0.7, { em: 0x7a20e0, line: false }); }
    add(crown, new T.TorusGeometry(0.7, 0.08, 6, 14), 0xd8a0ff, 0, -0.35, 0, { em: 0xb050ff, line: false, rot: [Math.PI / 2, 0, 0] });
    bossParts.gem = add(crown, sph(0.2), 0xffffff, 0, 0.1, 0, { em: 0xff80ff, line: false });
    boss.add(crown); crown.position.y = 6.9;
  })();
  scene.add(boss);
  var heroM = {};
  function heroModel(h) { var id = h.def.id; if (!heroM[id]) { heroM[id] = makeHero(id); scene.add(heroM[id]); } return heroM[id]; }

  // ---- environment ----
  var ground = new T.Mesh(new T.BoxGeometry(80, 1, 24), mat(0x2b1a47)); ground.position.set(0, -0.5, -4); ground.receiveShadow = true; scene.add(ground);
  var edge = new T.Mesh(new T.BoxGeometry(80, 0.06, 0.2), new T.MeshBasicMaterial({ color: 0x9a60ff })); edge.position.set(0, 0.02, 0.9); scene.add(edge);
  for (var i = 0; i < 26; i++) {
    var h = 3 + (i * 37 % 9), w = 1.5 + (i * 13 % 3), z = -8 - (i % 3) * 7;
    var b = new T.Mesh(box(w, h, 2), mat(i % 2 ? 0x150a2e : 0x1c0e3a)); b.position.set(-34 + i * 2.7, h / 2, z); b.rotation.z = (i % 5 - 2) * 0.03; scene.add(b);
    if (i % 3 == 0) { var wn = new T.Mesh(box(0.3, 0.4, 0.1), new T.MeshBasicMaterial({ color: 0x9a50ff })); wn.position.set(b.position.x, h * 0.7, z + 1.05); scene.add(wn); }
  }
  var moon = new T.Mesh(new T.SphereGeometry(4, 20, 16), new T.MeshBasicMaterial({ color: 0x5a20a0 })); moon.position.set(12, 14, -40); scene.add(moon);
  var sg = new T.BufferGeometry(), sp = []; for (i = 0; i < 300; i++) sp.push((Math.random() - 0.5) * 120, 8 + Math.random() * 40, -45 - Math.random() * 20);
  sg.setAttribute('position', new T.Float32BufferAttribute(sp, 3)); scene.add(new T.Points(sg, new T.PointsMaterial({ color: 0xffffff, size: 0.25 })));

  // ---- telegraphs, projectiles, particles ----
  var warnMat = new T.MeshBasicMaterial({ color: 0xff3030, transparent: true, opacity: 0.4, depthWrite: false });
  var floorWarn = new T.Mesh(box(1, 0.05, 3), warnMat); scene.add(floorWarn);
  var orbWarn = new T.Mesh(sph(1), new T.MeshBasicMaterial({ color: 0xb060ff, transparent: true, opacity: 0.35, depthWrite: false })); scene.add(orbWarn);
  var cols = []; for (i = 0; i < 6; i++) { var cm = new T.Mesh(box(1, 14, 2), new T.MeshBasicMaterial({ color: 0xff40f0, transparent: true, opacity: 0.35, depthWrite: false })); cm.visible = false; scene.add(cm); cols.push(cm); }
  var K = { shield: [0x6aa0ff, 'cyl'], bolt: [0xffe84a], chain: [0xffe84a], spark: [0xffe84a], punch: [0xff7a2e, 'sph'], smash: [0xff7a2e, 'sph'], wall: [0x78aaff], orb: [0xc45cff, 'sph'], wave: [0xff3cf0], rift: [0x7a20c0] };
  var pools = {};
  function projMesh(k) {
    var d = K[k] || [k === 'x' ? 0 : 0xff5cf4], m = new T.MeshStandardMaterial({ color: d[0], emissive: d[0], emissiveIntensity: 0.9, transparent: k === 'wall', opacity: k === 'wall' ? 0.6 : 1 });
    var me = new T.Mesh(d[1] === 'sph' ? sph(0.5) : d[1] === 'cyl' ? cyl(0.5, 0.5, 0.2) : box(1, 1, 1), m); me.scale.set(1, 1, 1); scene.add(me); return me;
  }
  var N = 500, pg = new T.BufferGeometry(), ppos = new Float32Array(N * 3), pcol = new Float32Array(N * 3);
  pg.setAttribute('position', new T.BufferAttribute(ppos, 3)); pg.setAttribute('color', new T.BufferAttribute(pcol, 3));
  var pts = new T.Points(pg, new T.PointsMaterial({ size: 0.3, vertexColors: true })); pts.frustumCulled = false; scene.add(pts);
  var tmpC = new T.Color();

  var lastT = performance.now(), W0 = 0, H0 = 0;
  function resize() {
    var w = gl.clientWidth || 960, h = gl.clientHeight || 540;
    if (w !== W0 || h !== H0) { W0 = w; H0 = h; R.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5)); R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  }
  function flash(g, on) { g.traverse(function (o) { if (o.material && o.material.emissive && o.material.userData.e === undefined) o.material.userData.e = o.material.emissive.getHex(); if (o.material && o.material.userData && o.material.userData.e !== undefined) o.material.emissive.setHex(on ? 0xffffff : o.material.userData.e); }); }
  var flashed = new WeakMap();
  function setFlash(g, on) { if (flashed.get(g) !== on) { flashed.set(g, on); flash(g, on); } }

  G.render3d = function (s) {
    resize();
    var now = performance.now(), dt = Math.min(0.05, (now - lastT) / 1000); lastT = now; var t = now / 1000;
    var playing = s.scene !== 'title';
    // camera
    var asp = cam.aspect, d = 19.5 * Math.max(1, (16 / 9) / asp);
    var sh = (s.shake || 0) * 0.03;
    cam.position.set((Math.random() - 0.5) * sh, 6.6 + (Math.random() - 0.5) * sh, d); cam.lookAt(0, 4.4, 0);
    // heroes
    var act = s.heroes ? s.heroes[s.active] : null;
    (s.heroes || []).forEach(function (h, i) {
      var m = heroModel(h), isA = h === act;
      m.visible = true; m.position.set((h.x + (h.w || 40) / 2 - 480) / U, (GY - h.y - (h.h || 70)) / U, isA ? 0 : -0.9 - i * 0.2);
      m.rotation.set(0, (h.facing || 1) > 0 ? 0 : Math.PI, h.ko ? 1.5 : 0);
      var moving = Math.abs(h.vx || 0) > 10 && h.onGround, sw = moving ? Math.sin(t * 14) * 0.5 : 0, p = m.userData;
      p.lleg.rotation.z = sw; p.rleg.rotation.z = -sw; p.cape.rotation.z = 0.15 + (moving ? 0.25 : 0) + Math.sin(t * 5 + i) * 0.05 + (h.onGround ? 0 : 0.4);
      if (p.orb) p.orb.position.y = 1.3 + Math.sin(t * 6) * 0.1;
      setFlash(m, h.hurt > 0 && Math.floor(t * 30) % 2 === 1);
    });
    // boss
    var b = s.boss; boss.visible = !!b;
    if (b) {
      boss.position.set((b.x + (b.w || 150) / 2 - 480) / U, (GY - b.y - (b.h || 220)) / U, -0.2);
      boss.rotation.y = (b.facing || -1) > 0 ? 0 : Math.PI;
      crown.position.y = 6.9 + Math.sin(t * 2) * 0.25; crown.rotation.y = t * 1.2; crown.scale.setScalar(1 + (b.phase || 1) * 0.1);
      bossParts.core.material.emissiveIntensity = 0.6 + 0.4 * Math.sin(t * 5);
      bossParts.eyes.scale.y = 1 + ((b.phase || 1) - 1) * 0.5;
      setFlash(boss, b.hurt > 0 && Math.floor(t * 30) % 2 === 1);
      // telegraphs
      var tel = b.tell && b.tellT > 0, pulse = 0.25 + 0.2 * Math.sin(t * 25);
      floorWarn.visible = tel && b.tell === 'shockwave';
      if (floorWarn.visible) { floorWarn.position.set(boss.position.x, 0.05, 0.3); floorWarn.scale.x = 16; warnMat.opacity = pulse + 0.15; }
      orbWarn.visible = tel && b.tell === 'orbs';
      if (orbWarn.visible) { orbWarn.position.set(boss.position.x, 5.3, 0.4); orbWarn.scale.setScalar(1.2 + Math.sin(t * 20) * 0.3); }
      var rf = b.rifts || [];
      cols.forEach(function (c, j) { var r = rf[j]; c.visible = !!r; if (r) { c.position.set((r.x - 480) / U, 7, 0); c.scale.set(1.7, 1, 1.5); c.material.opacity = pulse + 0.1; } });
    }
    // projectiles
    var used = {};
    (s.projectiles || []).forEach(function (p) {
      var k = K[p.kind] ? p.kind : 'x', pl = pools[k] || (pools[k] = []), n = used[k] = (used[k] || 0) + 1, m = pl[n - 1] || (pl[n - 1] = projMesh(k));
      m.visible = true; m.position.set((p.x + p.w / 2 - 480) / U, (GY - p.y - p.h / 2) / U, 0.2);
      var w = p.w / U, h = p.h / U; if (k === 'shield') { m.scale.set(w, w, w); m.rotation.set(Math.PI / 2, t * 12, 0); } else if (k === 'wave') { m.scale.set(w, h, 1.4); } else m.scale.set(w, h, Math.min(w, h, 1.2) + 0.2);
    });
    for (var k2 in pools) pools[k2].forEach(function (m, j) { if (j >= (used[k2] || 0)) m.visible = false; });
    // particles
    var ps = s.particles || [], n = 0;
    for (i = ps.length - 1; i >= 0; i--) { var q = ps[i]; q.life -= dt; if (q.life <= 0) { ps.splice(i, 1); continue; } q.x += q.vx * dt; q.y += q.vy * dt; q.vy += 500 * dt; }
    for (i = 0; i < ps.length && n < N; i++, n++) { q = ps[i]; ppos[n * 3] = (q.x - 480) / U; ppos[n * 3 + 1] = (GY - q.y) / U; ppos[n * 3 + 2] = 0.5; tmpC.set(q.col); pcol[n * 3] = tmpC.r; pcol[n * 3 + 1] = tmpC.g; pcol[n * 3 + 2] = tmpC.b; }
    pg.setDrawRange(0, n); pg.attributes.position.needsUpdate = true; pg.attributes.color.needsUpdate = true;
    // title: slow cinematic hero line-up
    if (s.scene === 'title') { (s.heroes || []).forEach(function (h) { var m = heroM[h.def.id]; if (m) m.visible = false; }); }
    R.render(scene, cam);
    if (G.renderHud) { var c2 = hud.getContext('2d'); G.renderHud(c2, s); }
  };
})();
