/* Draws the real sky for one place and one instant. Positions: astronomy-engine (MIT). Stars: Yale Bright Star Catalogue. */
(function () {
  "use strict";
  const A = window.Astronomy, D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
  let STARS = null, starsReady = null;
  const base = document.currentScript.dataset.base || "";
  function loadStars() { return starsReady || (starsReady = fetch(base + "data/stars.json").then(r => r.json()).then(s => (STARS = s))); }

  // sun altitude -> [zenith, mid, horizon away from sun, horizon under sun]
  const TINT = [
    [8, [58, 104, 158], [112, 150, 190], [170, 192, 208], [240, 222, 180]], [0, [44, 72, 122], [96, 118, 156], [158, 150, 166], [247, 178, 108]],
    [-4, [28, 46, 92], [62, 80, 124], [110, 106, 136], [232, 138, 88]], [-8, [15, 26, 60], [32, 46, 86], [54, 62, 98], [150, 92, 86]],
    [-12, [8, 15, 38], [17, 27, 56], [28, 38, 68], [62, 54, 78]], [-18, [5, 9, 24], [9, 16, 36], [16, 24, 46], [18, 26, 48]]];
  function tint(s) {
    if (s >= TINT[0][0]) return TINT[0].slice(1); if (s <= -18) return TINT[5].slice(1);
    for (let i = 0; i < 5; i++) if (s <= TINT[i][0] && s >= TINT[i + 1][0]) { const t = (TINT[i][0] - s) / (TINT[i][0] - TINT[i + 1][0]); return [1, 2, 3, 4].map(k => TINT[i][k].map((v, c) => lerp(v, TINT[i + 1][k][c], t))); }
  }
  const starRGB = k => { const t = clamp((k - 3500) / 7500, 0, 1); return t < .5 ? [255, Math.round(lerp(205, 246, t * 2)), Math.round(lerp(160, 235, t * 2))] : [Math.round(lerp(255, 205, t * 2 - 1)), Math.round(lerp(246, 222, t * 2 - 1)), 255]; };
  const vec = (az, alt) => [Math.cos(alt * D) * Math.sin(az * D), Math.cos(alt * D) * Math.cos(az * D), Math.sin(alt * D)];
  function camera(az, alt, fov, w, h) {
    const f = vec(az, alt), r = [Math.cos(az * D), -Math.sin(az * D), 0], u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
    const k = w / 4 / Math.tan(fov * D / 4); // stereographic: keeps discs round and copes with wide views
    return { k, project(v) { const z = v[0] * f[0] + v[1] * f[1] + v[2] * f[2], x = v[0] * r[0] + v[1] * r[1], y = v[0] * u[0] + v[1] * u[1] + v[2] * u[2]; if (z < -.3) return null; const s = 2 * k / (1 + z); return [w / 2 + x * s, h / 2 - y * s, z]; },
      unproject(px, py) { const x = (px - w / 2) / (2 * k), y = (h / 2 - py) / (2 * k), q = x * x + y * y, z = (1 - q) / (1 + q), m = 2 / (1 + q); return [0, 1, 2].map(i => x * m * (r[i] || 0) + y * m * u[i] + z * f[i]); } };
  }
  function body(name, t, o) { const e = A.Equator(name, t, o, true, true), h = A.Horizon(t, o, e.ra, e.dec, "normal"); return { az: h.azimuth, alt: h.altitude, r: Math.asin((name === "Moon" ? 1737.4 : 695700) / 149597870.7 / e.dist) / D }; }
  function state(date, lat, lon) {
    const t = A.MakeTime(date), o = new A.Observer(lat, lon, 0), s = { t, o, sun: body("Sun", t, o), moon: body("Moon", t, o) };
    // eclipse of the Sun: share of its disc behind the Moon, and how dark that makes the day (only near totality)
    { const a = vec(s.sun.az, s.sun.alt), b = vec(s.moon.az, s.moon.alt), d = Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)) / D, R = s.sun.r, q = s.moon.r; s.cover = 0;
      if (d < R + q) { if (d <= Math.abs(q - R)) s.cover = q >= R ? 1 : q * q / R / R; else { const x = (d * d + R * R - q * q) / (2 * d), y = d - x; s.cover = (R * R * Math.acos(clamp(x / R, -1, 1)) + q * q * Math.acos(clamp(y / q, -1, 1)) - d * Math.sqrt(Math.max(0, R * R - x * x))) / (Math.PI * R * R); } } }
    s.dark = clamp((s.cover - .985) / .014, 0, 1); s.moon.phase = A.MoonPhase(t); s.moon.illum = (1 - Math.cos(s.moon.phase * D)) / 2;
    s.planets = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"].map(n => Object.assign(body(n, t, o), { name: n, mag: A.Illumination(n, t).mag })); return s;
  }
  function moonDisc(g, x, y, r, phase, toSun, dim) {
    g.save(); g.translate(x, y); g.rotate(toSun); // +x points to the Sun
    const halo = g.createRadialGradient(0, 0, r * .8, 0, 0, r * 9), lit = (1 - Math.cos(phase * D)) / 2, a = .34 * Math.sqrt(lit) * dim;
    halo.addColorStop(0, `rgba(255,240,205,${a})`); halo.addColorStop(.25, `rgba(240,225,200,${a * .3})`); halo.addColorStop(1, "rgba(240,225,200,0)"); g.fillStyle = halo; g.beginPath(); g.arc(0, 0, r * 9, 0, 7); g.fill();
    g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = `rgba(92,100,122,${.16 + .3 * dim * (1 - lit)})`; g.fill();
    const c = Math.cos(phase * D); g.beginPath(); g.arc(0, 0, r, -Math.PI / 2, Math.PI / 2); g.ellipse(0, 0, r * Math.abs(c), r, 0, Math.PI / 2, -Math.PI / 2, c > 0); g.closePath();
    const q = g.createRadialGradient(r * .3, 0, 0, 0, 0, r * 1.1); q.addColorStop(0, "#fffdf2"); q.addColorStop(1, "#f3e6c4"); g.fillStyle = q; g.fill();
    if (r > 9) { g.clip(); g.fillStyle = "rgba(150,140,120,.22)"; for (const [a, b, d] of [[-.3, -.35, .26], [.05, -.42, .2], [.3, -.2, .17], [-.42, .05, .28], [.38, .12, .13], [-.12, .4, .18]]) { g.beginPath(); g.arc(a * r, b * r, d * r, 0, 7); g.fill(); } }
    g.restore();
  }
  function draw(cv, p) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), w = cv.clientWidth || cv.width, h = cv.clientHeight || cv.height;
    if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const s = state(p.date, p.lat, p.lon), cam = camera(p.az, p.alt, p.fov, w, h), sa = lerp(s.sun.alt, Math.min(s.sun.alt, -7), s.dark), T = tint(sa), W = 72, H = Math.max(24, Math.round(72 * h / w));
    const off = draw.off || (draw.off = document.createElement("canvas")); off.width = W; off.height = H; const og = off.getContext("2d"), im = og.createImageData(W, H), mv = vec(s.moon.az, s.moon.alt), ml = s.moon.alt > 0 ? s.moon.illum * clamp((-s.sun.alt) / 8, 0, 1) : 0;
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const v = cam.unproject((i + .5) * w / W, (j + .5) * h / H), alt = Math.asin(clamp(v[2], -1, 1)) / D, az = Math.atan2(v[0], v[1]) / D, da = Math.cos((az - s.sun.az) * D), side = lerp(Math.pow(clamp((da + 1) / 2, 0, 1), 3), .6, s.dark), a = clamp(alt, 0, 90), t1 = Math.pow(clamp(a / 70, 0, 1), .55), k = (j * W + i) * 4, m = Math.pow(clamp(v[0] * mv[0] + v[1] * mv[1] + v[2] * mv[2], 0, 1), 6) * ml;
      for (let c = 0; c < 3; c++) { const hz = lerp(T[2][c], T[3][c], side), col = t1 < .5 ? lerp(hz, T[1][c], t1 * 2) : lerp(T[1][c], T[0][c], t1 * 2 - 1); im.data[k + c] = col + m * [26, 30, 38][c]; } im.data[k + 3] = 255;
    }
    og.putImageData(im, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(off, 0, 0, w, h);
    // stars
    const lim = clamp(lerp(-1.5, 5.6, (-sa - 3) / 13), -2, 5.6) - 1.6 * ml, px = cam.k * D, labels = [];
    if (STARS && lim > -1.5) { const R = A.Rotation_EQJ_HOR(s.t, s.o).rot;
      for (const q of STARS) { if (q[2] > lim) break; const x = Math.cos(q[1] * D) * Math.cos(q[0] * D), y = Math.cos(q[1] * D) * Math.sin(q[0] * D), z = Math.sin(q[1] * D), n = x * R[0][0] + y * R[1][0] + z * R[2][0], wv = x * R[0][1] + y * R[1][1] + z * R[2][1], up = x * R[0][2] + y * R[1][2] + z * R[2][2]; if (up < 0) continue;
        const c = cam.project([-wv, n, up]); if (!c || c[0] < -5 || c[1] < -5 || c[0] > w + 5 || c[1] > h + 5) continue; const b = clamp((lim - q[2]) / 3.5, .12, 1), r = clamp(2.5 - .42 * q[2], .55, 3.1), col = starRGB(q[3]); g.fillStyle = `rgba(${col},${b})`; g.beginPath(); g.arc(c[0], c[1], r, 0, 7); g.fill(); if (p.labels && q[4]) labels.push([q[4], c[0] + 6, c[1] - 5, .62]); } }
    for (const q of s.planets) { if (q.alt < 0 || (p.body === "sun" && sa > -6) || q.mag > (sa > -1 ? -3.5 : lim + 2)) continue; const c = cam.project(vec(q.az, q.alt)); if (!c) continue; g.fillStyle = "#fff6dc"; g.beginPath(); g.arc(c[0], c[1], clamp(3 - .4 * q.mag, 1.4, 4.4), 0, 7); g.fill(); if (p.labels) labels.push([q.name, c[0] + 7, c[1] - 6, .9]); }
    // sun and moon, true scale times `moonScale`
    const sc = p.moonScale || 1, mr = Math.max(1.6, .26 * px * sc), sp = cam.project(vec(s.sun.az, s.sun.alt)), mp = cam.project(mv);
    const ecl = sp && mp && s.cover > 0 && s.sun.alt > -1;
    if (ecl) { const sr = Math.max(2, s.sun.r * px * sc), qr = sr * s.moon.r / s.sun.r, mx = sp[0] + (mp[0] - sp[0]) * sc, my = sp[1] + (mp[1] - sp[1]) * sc, disc = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); };
      if (s.dark) { const c = g.createRadialGradient(sp[0], sp[1], sr * .9, sp[0], sp[1], sr * 3.6); c.addColorStop(0, `rgba(255,250,235,${.95 * s.dark})`); c.addColorStop(.18, `rgba(235,240,245,${.5 * s.dark})`); c.addColorStop(1, "rgba(200,215,230,0)"); g.fillStyle = c; disc(sp[0], sp[1], sr * 3.6); g.fill(); }
      if (s.cover < .9999) { g.fillStyle = "#ffe9b0"; g.shadowColor = "#ffb45e"; g.shadowBlur = 40 * (1 - s.dark); disc(sp[0], sp[1], sr); g.fill(); g.shadowBlur = 0; }
      g.save(); disc(sp[0], sp[1], sr + (s.dark ? 1 : 0)); g.clip(); g.fillStyle = s.dark > .5 ? "#04080d" : `rgb(${T[1].map(Math.round).join()})`; disc(mx, my, qr); g.fill(); g.restore(); if (s.dark > .5) { g.fillStyle = "#04080d"; disc(mx, my, qr); g.fill(); }
      if (p.labels) labels.push([s.cover > .9999 ? "Sun, hidden by the Moon" : "Sun, " + Math.floor(s.cover * 100) + "% covered", sp[0] + sr * 1.5 + 8, sp[1] - 6, .95]); }
    else if (sp && s.sun.alt > -1) { g.fillStyle = "#ffe9b0"; g.shadowColor = "#ffb45e"; g.shadowBlur = 40; g.beginPath(); g.arc(sp[0], sp[1], Math.max(2, .266 * px * sc), 0, 7); g.fill(); g.shadowBlur = 0; if (p.labels && p.body === "sun") labels.push(["Sun", sp[0] + Math.max(2, .266 * px * sc) + 6, sp[1] - 6, .95]); }
    if (mp && !ecl && s.moon.alt > -1) { const e = 1e-3, sv = vec(s.sun.az, s.sun.alt), d = [0, 1, 2].map(i => mv[i] + e * sv[i]), n = Math.hypot(...d), q = cam.project(d.map(v => v / n)); moonDisc(g, mp[0], mp[1], mr, s.moon.phase, Math.atan2(q[1] - mp[1], q[0] - mp[0]), clamp((6 - s.sun.alt) / 14, .25, 1)); if (p.labels) labels.push(["Moon", mp[0] + mr + 6, mp[1] - 6, .95]); }
    // ground
    g.beginPath(); let first = true; for (let i = -4; i <= 104; i++) { const a = p.az + (i / 100 - .5) * p.fov * 1.5, c = cam.project(vec(a, 0)); if (!c) continue; first ? g.moveTo(c[0], c[1]) : g.lineTo(c[0], c[1]); first = false; } g.lineTo(w + 400, h + 400); g.lineTo(-400, h + 400); g.closePath();
    const hy = cam.project(vec(p.az, 0)); if (hy) { const gr = g.createLinearGradient(0, hy[1], 0, h), wt = p.ground === "water", H0 = T[2].map(v => v * (wt ? .62 : .26)), H1 = T[0].map(v => v * (wt ? .5 : .12)); gr.addColorStop(0, `rgb(${H0.map(Math.round)})`); gr.addColorStop(1, `rgb(${H1.map(Math.round)})`); g.fillStyle = gr; g.fill();
      const lt = s.sun.alt > 0 ? sp : s.moon.alt > 0 && s.moon.illum > .02 ? mp : null, li = s.sun.alt > 0 ? 1 : s.moon.illum; if (wt && lt) { g.save(); g.clip(); const n = 46; for (let i = 0; i < n; i++) { const y = hy[1] + 2 + (h - hy[1]) * Math.pow(i / n, 1.5), wd = mr * (1.2 + 5 * i / n) * (.6 + .5 * Math.abs(Math.sin(i * 12.9))); g.fillStyle = `rgba(255,236,190,${(.5 - .36 * i / n) * li})`; g.fillRect(lt[0] - wd + 5 * Math.sin(i * 7.7), y, wd * 2, 1.4); } g.restore(); } }
    if (p.compass !== false) { g.font = "500 12px system-ui, sans-serif"; g.textAlign = "center"; const N = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]; for (let a = 0; a < 360; a += 7.5) { const dd = ((a - p.az + 540) % 360) - 180; if (Math.abs(dd) > p.fov * .56) continue; const c = cam.project(vec(a, 0)); if (!c) continue; const mj = a % 22.5 === 0; g.fillStyle = `rgba(255,255,255,${mj ? .55 : .25})`; g.fillRect(c[0] - .5, c[1], 1, mj ? 9 : 5); if (mj) { g.fillStyle = "rgba(255,255,255,.78)"; g.fillText(N[a / 22.5], c[0], c[1] + 23); } } g.textAlign = "left"; }
    g.font = "500 12px system-ui, sans-serif"; for (const [t, x, y, a] of labels) { g.fillStyle = `rgba(255,255,255,${a})`; g.fillText(t, x, y); }
    // where the painter put it, and which way the real one is when it is out of the frame
    const nm = p.body ? p.body[0].toUpperCase() + p.body.slice(1) : "Moon", b = nm === "Moon" ? s.moon : nm === "Sun" ? s.sun : s.planets.find(q => q.name === nm) || s.moon, bp = cam.project(vec(b.az, b.alt)); s.body = b; s.bodyName = nm;
    if (p.ring) { const x = p.ring[0] * w, y = p.ring[1] * h, r = Math.max(14, mr * 1.9); g.save(); g.strokeStyle = "rgba(243,220,154,.95)"; g.lineWidth = 1.6; g.setLineDash([5, 4]); g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); g.restore();
      if (p.labels) { g.fillStyle = "rgba(243,220,154,.95)"; const tw = g.measureText("Painted here").width, ty = y + r + 16, below = ty < h && !(hy && ty > hy[1] - 3 && ty < hy[1] + 36); const lf = x - r - 8 - tw > 6 && !(bp && bp[0] < x - r); if (below) g.fillText("Painted here", clamp(x - tw / 2, 6, w - tw - 6), ty); else g.fillText("Painted here", lf ? x - r - 8 - tw : clamp(x + r + 8, 6, w - tw - 6), y + r * .9); } }
    if (p.labels && p.body !== "none" && b.alt > -1 && (!bp || bp[0] < 0 || bp[0] > w || bp[1] < 0 || bp[1] > h)) { const da = ((b.az - p.az + 540) % 360) - 180, side = !bp || bp[0] < 0 || bp[0] > w || Math.abs(da) > 90, dh = b.alt - Math.asin(clamp(cam.unproject(w / 2, 0)[2], -1, 1)) / D;
      const rv = p.ring && side ? cam.unproject(p.ring[0] * w, p.ring[1] * h) : null, gap = rv ? Math.abs(((b.az - Math.atan2(rv[0], rv[1]) / D + 540) % 360) - 180) : Math.abs(da);
      const right = da > 0, t = side ? `${right ? "" : "← "}${nm}, ${Math.round(gap)}° to the ${right ? "right →" : "left"}` : `↑ ${nm}, ${Math.max(1, Math.round(dh))}° above the picture`, tw = g.measureText(t).width; g.font = "600 13px system-ui, sans-serif"; g.fillStyle = "#fff"; const x = side ? (right ? w - tw - 18 : 12) : clamp((bp ? bp[0] : w / 2) - tw / 2, 12, w - tw - 18); let X = x; if (!side && p.ring) { const rx = p.ring[0] * w, ry = p.ring[1] * h, R = Math.max(14, mr * 1.9) + 8; if (ry - R < 26 && X < rx + R && X + tw > rx - R) X = rx + R + tw + 12 < w ? rx + R : Math.max(8, rx - R - tw); } let Y = side ? h * .5 : 22; if (side && p.ring) { const ry = p.ring[1] * h, R = Math.max(14, mr * 1.9); if (Y - 14 < ry + R + 24 && Y + 6 > ry - R - 6) Y = ry - R - 16 > 20 ? ry - R - 16 : Math.min(h - 10, ry + R + 42); } g.fillStyle = "rgba(12,18,38,.78)"; g.fillRect(X - 5, Y - 14, tw + 10, 20); g.fillStyle = "#fff"; g.fillText(t, X, Y); }
    return s;
  }
  window.PaintedSky = { draw, loadStars, state };
})();
