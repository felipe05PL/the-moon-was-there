// Opening: the real Moon of every evening, worked out beforehand (web/noches_portada.py). Each night is [local time, degrees from the painted Moon, % lit, dark enough, fits]
(function () {
  const st = document.getElementById("stage"); if (!st) return;
  const h = JSON.parse(st.dataset.hero), N = JSON.parse(st.dataset.nights), sv = st.querySelector("svg"), R = document.getElementById("night"), D = document.getElementById("d"), S = document.getElementById("s"), t0 = Date.parse(h.start + "T00:00:00Z");
  const M = "January February March April May June July August September October November December".split(" "), X = d => h.mx + Math.tan(d * Math.PI / 180) * h.ppd * 180 / Math.PI;
  function draw() {
    const n = +R.value, r = N[n], L = new Date(t0 + n * 864e5); let s = "";
    for (let k = 7; k >= 0; k--) { const q = N[n - k]; if (!q || Math.abs(q[1]) > 60) continue; const x = X(q[1]); s += k ? `<circle cx="${x}" cy="${h.my}" r="${h.mr * .55}" fill="none" stroke="#fff" stroke-opacity="${.62 - k * .075}" stroke-width="${h.w / 520}"/>` : `<circle cx="${x}" cy="${h.my}" r="${h.mr * 1.32}" fill="${q[4] ? "none" : "#fff4"}" stroke="${q[4] ? "#fff3c4" : "#fff"}" stroke-width="${h.w / (q[4] ? 170 : 300)}"/>`; }
    sv.innerHTML = s; D.textContent = `${L.getUTCDate()} ${M[L.getUTCMonth()]} ${L.getUTCFullYear()}`; S.className = r && r[4] ? "ok" : "";
    S.textContent = !r ? "The Moon does not reach this height tonight" : r[4] ? `${r[0]}. The Moon is where it was painted` : Math.abs(r[1]) > h.tol ? `${r[0]}. ${Math.abs(r[1]).toFixed(0)}° too far ${r[1] > 0 ? "right" : "left"}, ${r[2]}% lit` : !r[3] ? `${r[0]}. Right place, but in daylight` : `${r[0]}. Right place, but only ${r[2]}% lit`;
  }
  let run = 0; R.oninput = () => { run = 0; draw(); }; R.onpointerdown = R.onkeydown = () => { run = 0; };
  // the Moon looks for its night once, then the slider belongs to the reader
  if (matchMedia("(prefers-reduced-motion:reduce)").matches || scrollY > innerHeight * .6) return draw();
  run = 1; let n = Math.max(0, h.first - 44); const step = () => { if (!run) return; R.value = n; draw(); if (n++ < h.first) setTimeout(step, 75 + Math.max(0, n - h.first + 7) * 45); }; step();
})();
