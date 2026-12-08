  /* ---------- colour by: winner (default), turnout, swing vs 2022 (Netanyahu-bloc vote share) ---------- */
  var LY = META.layers, ilMode = 'winner', ilLegHTML = null;
  function ilDark() { var m = getComputedStyle(document.body).backgroundColor.match(/\d+/g); return m ? lum([+m[0], +m[1], +m[2]]) < .3 : false; }
  function ilHex(h) { return [parseInt(h.substr(1, 2), 16), parseInt(h.substr(3, 2), 16), parseInt(h.substr(5, 2), 16)]; }
  function ilRamp(stopsHex, t) { t = Math.max(0, Math.min(1, t)); var n = stopsHex.length - 1, k = Math.min(n - 1, Math.floor(t * n)); return mix(ilHex(stopsHex[k]), ilHex(stopsHex[k + 1]), t * n - k); }
  var IL = { tLo: 50, tHi: 88, sMax: 10 };
  function ilSc() { return LY.national.nb26 - LY.national.nb22; }
  function ilTurnoutStops() { return ilDark() ? ['#16222c', '#2f6d93', '#8fd0f2'] : ['#e9f2f8', '#6aa9cc', '#0b3c5d']; }
  function ilSwingStops() { return ilDark() ? ['#c79df0', '#2a2a2a', '#f5a05a'] : ['#4b2b86', '#efece8', '#b85206']; }
  function ilBin(t) { return t < 60 ? 0 : t < 70 ? 1 : t < 80 ? 2 : 3; }
  var IL_BL = ['Under 60%', '60\u201370%', '70\u201380%', '80% or more'];
  function ilSteps() { var st = ilTurnoutStops(); return '<div class="steps">' + IL_BL.map(function (l, i) { return '<span><i style="background:' + css(ilRamp(st, i / 3)) + '"></i>' + l + '</span>'; }).join('') + '</div>'; }
  function ilFill(c) {
    var d = LY && LY.units[c.name]; if (!d) return [150, 150, 150];
    if (ilMode === 'turnout') return ilRamp(ilTurnoutStops(), ilBin(d.t) / 3);
    if (d.s == null) return [150, 150, 150];
    return ilRamp(ilSwingStops(), (Math.max(-IL.sMax, Math.min(IL.sMax, d.s - ilSc())) + IL.sMax) / (2 * IL.sMax));
  }
  function ilGrad(st, k) { var o = [], q; for (q = 0; q <= k; q++) o.push(css(ilRamp(st, q / k)) + ' ' + Math.round(100 * q / k) + '%'); return 'linear-gradient(90deg,' + o.join(',') + ')'; }
  function ilLegend() {
    var kl = document.getElementById('keyline'), lg = document.getElementById('legwin'); if (!lg) return;
    var ex = document.getElementById('layleg');
    if (!ex) { ex = document.createElement('div'); ex.id = 'layleg'; ex.className = 'legend'; lg.parentNode.insertBefore(ex, lg.nextSibling); }
    var on = ilMode !== 'winner'; lg.hidden = on; ex.hidden = !on; if (kl) kl.style.display = on ? 'none' : '';
    if (!on) return;
    var nat = LY.national;
    if (ilMode === 'turnout') ex.innerHTML = '<h2>Turnout</h2>' + ilSteps() + '<p class="sw-note">Share of registered voters who cast a ballot, by municipality. National turnout was ' + nat.turnout.toFixed(1) + '% (double-envelope voters included). The lowest-turnout places are mostly Arab municipalities and a few sparse councils.</p>';
    else ex.innerHTML = '<h2>Swing vs 2022: Netanyahu bloc</h2><div class="ramp" style="background:' + ilGrad(ilSwingStops(), 8) + '"></div><div class="ticks"><span>' + IL.sMax + ' pts worse than nationally</span><span>National change</span><span>' + IL.sMax + ' pts better</span></div><p class="sw-note">Each municipality is coloured by how its change in the bloc\u2019s share of valid votes since 2022 compares with the national change of \u2212' + Math.abs(ilSc()).toFixed(1) + ' points (from ' + nat.nb22.toFixed(1) + '% to ' + nat.nb26.toFixed(1) + '%). Orange: the bloc did better than nationally. Purple: worse. Bloc: Likud, Shas, UTJ, Religious Zionism and Otzma Yehudit (Otzma ran inside the 2022 Religious Zionism list). Grey: no usable 2022 result. Party lists changed a lot, so read this as a bloc trend, not party loyalty.</p>';
  }
  function ilCardExtra(c) {
    var d = LY && LY.units[c.name]; if (!d) return '';
    var sg = function (v) { return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1); };
    return '<span>Turnout <b>' + d.t.toFixed(1) + '%</b></span><span>Netanyahu bloc <b>' + d.nb26.toFixed(1) + '%</b>' + (d.s == null ? '' : ' (2022: ' + d.nb22.toFixed(1) + '%, ' + sg(d.s) + ' pts)') + '</span>';
  }
  if (LY) {
    var ilBox = document.getElementById('colorby');
    if (ilBox) { ilBox.hidden = false; ilBox.addEventListener('click', function (e) { var b = e.target.closest('button[data-cm]'); if (!b) return; ilMode = b.getAttribute('data-cm'); ilBox.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); recolor(); }); }
    var ilRc = recolor; recolor = function () { ilRc(); ilLegend(); };
  }
  (function () { var bm = document.getElementById('briefMore'), bf = document.getElementById('brief'); if (bm) bm.addEventListener('click', function () { var o = bf.classList.toggle('open'); bm.setAttribute('aria-expanded', o); bm.textContent = o ? 'Show less' : 'Show more'; }); })();

  /* ---------- zoom and pan (buttons, wheel, drag when zoomed) ---------- */
  (function () {
    var wrap = document.querySelector('.mapwrap'); if (!wrap || !svg) return;
    var Z = { z: 1, px: .5, py: .5, raw: null }, MAXZ = 6, sa = svg.setAttribute.bind(svg);
    Z.raw = (svg.getAttribute('viewBox') || '').split(/\s+/).map(Number); if (Z.raw.length !== 4) Z.raw = null;
    function win(raw) { var w = raw[2] / Z.z, h = raw[3] / Z.z; return [raw[0] + (raw[2] - w) * Z.px, raw[1] + (raw[3] - h) * Z.py, w, h]; }
    svg.setAttribute = function (k, v) {
      if (k === 'viewBox') { var r = String(v).split(/\s+/).map(Number); if (r.length === 4 && r.every(isFinite)) { Z.raw = r; if (Z.z > 1) v = win(r).join(' '); } }
      sa(k, v);
    };
    function apply() { if (Z.raw) sa('viewBox', win(Z.raw).join(' ')); svg.classList.toggle('zoomed', Z.z > 1); bz.querySelector('[data-z="reset"]').disabled = Z.z === 1; bz.querySelector('[data-z="out"]').disabled = Z.z === 1; bz.querySelector('[data-z="in"]').disabled = Z.z >= MAXZ; }
    function zoomAt(f, fx, fy) {   // fx, fy: where in the visible map (0..1) to keep fixed
      var nz = Math.max(1, Math.min(MAXZ, Z.z * f)); if (nz === Z.z) return;
      if (nz === 1) { Z.px = Z.py = .5; Z.z = 1; apply(); return; }
      var cx = (Z.px * (1 - 1 / Z.z)) + fx / Z.z, cy = (Z.py * (1 - 1 / Z.z)) + fy / Z.z;   // point under the cursor, as a fraction of the full box
      Z.z = nz; var k = 1 - 1 / nz; Z.px = k ? Math.max(0, Math.min(1, (cx - fx / nz) / k)) : .5; Z.py = k ? Math.max(0, Math.min(1, (cy - fy / nz) / k)) : .5; apply();
    }
    var bz = document.createElement('div'); bz.className = 'zoomctl'; bz.setAttribute('role', 'group'); bz.setAttribute('aria-label', 'Zoom the map');
    bz.innerHTML = '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out" disabled>−</button><button type="button" data-z="reset" aria-label="Reset zoom" disabled>↺</button>';
    wrap.appendChild(bz);
    bz.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var k = b.getAttribute('data-z'); if (k === 'in') zoomAt(1.8, .5, .5); else if (k === 'out') zoomAt(1 / 1.8, .5, .5); else { Z.z = 1; Z.px = Z.py = .5; apply(); } });
    function frac(e) { var r = svg.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; }
    svg.addEventListener('wheel', function (e) { if (!(e.ctrlKey || e.metaKey) && Z.z === 1) return; e.preventDefault(); var f = frac(e); zoomAt(e.deltaY < 0 ? 1.25 : .8, f[0], f[1]); }, { passive: false });
    var pts = {}, drag = null, moved = false, pinch = null;
    svg.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; var ids = Object.keys(pts); if (ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]) }; drag = null; moved = true; } else if (Z.z > 1) { drag = { x: e.clientX, y: e.clientY, px: Z.px, py: Z.py }; moved = false; } });
    svg.addEventListener('pointermove', function (e) {
      if (!pts[e.pointerId]) return; pts[e.pointerId] = [e.clientX, e.clientY]; var ids = Object.keys(pts);
      if (pinch && ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch.d > 0 && Math.abs(d / pinch.d - 1) > .04) { var r = svg.getBoundingClientRect(); zoomAt(d / pinch.d, ((a[0] + b[0]) / 2 - r.left) / r.width, ((a[1] + b[1]) / 2 - r.top) / r.height); pinch.d = d; } return; }
      if (!drag) return; var r2 = svg.getBoundingClientRect(), dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 5) moved = true; if (!moved) return;
      var k = 1 - 1 / Z.z; Z.px = Math.max(0, Math.min(1, drag.px - dx / r2.width / Z.z / k)); Z.py = Math.max(0, Math.min(1, drag.py - dy / r2.height / Z.z / k)); apply();
    });
    function up(e) { delete pts[e.pointerId]; if (Object.keys(pts).length < 2) pinch = null; drag = null; }
    svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);
    svg.addEventListener('click', function (e) { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
    var vs = document.querySelector('.seg[aria-label="Map view"]'); if (vs) vs.addEventListener('click', function () { setTimeout(function () { var lensOn = typeof view !== 'undefined' && view === 'lens'; bz.hidden = lensOn; if (lensOn && Z.z > 1) { Z.z = 1; Z.px = Z.py = .5; apply(); } }, 0); });
  })();
