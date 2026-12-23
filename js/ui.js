(function () {
  const base = document.currentScript.dataset.base || "", t = document.getElementById("tip") || document.body.appendChild(Object.assign(document.createElement("div"), { id: "tip" }));
  // tooltips
  function put(e) { const h = e.target.closest && e.target.closest("[data-tip]"); if (!h) { t.classList.remove("on"); return; } t.textContent = ""; h.dataset.tip.split("|").forEach((s, i) => { const n = document.createElement(i ? "span" : "b"); n.textContent = s; t.append(n); }); const r = h.getBoundingClientRect(), x = e.clientX ?? r.x + r.width / 2, y = e.clientY ?? r.y; t.style.left = Math.min(innerWidth - 285, Math.max(8, x + 14)) + "px"; t.style.top = (y > innerHeight - 120 ? y - 80 : y + 16) + "px"; t.classList.add("on"); }
  addEventListener("pointermove", put, { passive: true }); addEventListener("focusin", put); addEventListener("focusout", () => t.classList.remove("on"));
  // filters
  const B = [...document.querySelectorAll(".filters button")], W = [...document.querySelectorAll(".work")];
  B.forEach(b => b.onclick = () => { B.forEach(o => o.setAttribute("aria-pressed", o === b)); const [k, v] = (b.dataset.f || ":").split(":"); W.forEach(w => w.hidden = k && !v.split(",").includes(w.dataset[k])); });
  // wide charts start at their busy end
  document.querySelectorAll("[data-end]").forEach(e => { e.scrollLeft = e.scrollWidth; });
  // heavy code only when it is about to be needed
  const chain = L => L.forEach(s => { const e = document.createElement("script"); e.async = false; e.src = base + "js/" + s; e.dataset.base = base; document.head.append(e); });   // fetched together, run in order
  const near = (el, L) => { if (!el) return; let done = 0; const go = () => { if (!done++) { o.disconnect(); chain(L); } }, o = new IntersectionObserver(q => { if (q.some(x => x.isIntersecting)) go(); }, { rootMargin: "400px" }); o.observe(el); addEventListener("load", () => setTimeout(go, 300)); };
  near(document.querySelector("canvas[data-sky]"), ["astronomy.browser.min.js", "sky.js", "case.js"]); near(document.getElementById("stage"), ["astronomy.browser.min.js", "hero.js"]);
  // lazy images can swallow the first jump to #section: repeat it once everything has a size
  addEventListener("load", () => { const h = location.hash && document.getElementById(location.hash.slice(1)); if (h) requestAnimationFrame(() => h.scrollIntoView({ behavior: "instant" })); });
})();
