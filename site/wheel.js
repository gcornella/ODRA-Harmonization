// The dataset wheel: a looping list that turns like a slot machine. The row in the middle is the
// selected dataset. It turns with the mouse wheel, by dragging, with the arrow keys, by clicking
// a row, or with the two arrow buttons.
window.ODRA_WHEEL = (root, { row, onSelect, onCount }) => {
  const reel = root.querySelector(".reel"), line = root.querySelector(".payline");
  const still = matchMedia("(prefers-reduced-motion: reduce)"), STEP = .36, SHOW = 3.4;   // radians between rows, rows shown on each side
  let items = [], els = [], pos = 0, want = 0, rock = 0, drag = null, shown = null, raf = 0, last = 0, idle = 0;
  const mod = (a, n) => ((a % n) + n) % n, high = () => parseFloat(getComputedStyle(reel).getPropertyValue("--row"));

  function place() {
    const n = els.length, H = high(), R = H / STEP * .97;
    els.forEach((el, i) => {
      const d = mod(i - pos - rock + n / 2, n) - n / 2, a = Math.abs(d);
      if (a > SHOW) { el.style.display = "none"; return; }
      const t = d * STEP, s = 1 - .11 * Math.min(1, a) - .05 * Math.max(0, a - 1);
      el.style.display = ""; el.style.zIndex = 10 - Math.round(a);
      el.style.transform = `translateY(${(R * Math.sin(t)).toFixed(2)}px) scaleY(${Math.cos(t).toFixed(4)})`; el.style.setProperty("--s", s.toFixed(4));   // the cells shrink in place, so the columns stay in line
      el.style.opacity = Math.max(0, 1 - .42 * Math.min(1, a) - .24 * Math.max(0, a - 1)).toFixed(3);
      el.style.filter = a > .5 ? `blur(${(.35 * a).toFixed(2)}px)` : "";
      el.classList.toggle("on", a < .5);
    });
  }
  function settle() {
    if (!els.length) return;
    const i = mod(Math.round(pos), els.length), item = items[i % items.length];
    els.forEach((el, k) => el.setAttribute("aria-selected", k === i)); reel.setAttribute("aria-activedescendant", els[i].id);
    if (item === shown) return;
    shown = item; onSelect(item); line.classList.remove("hit"); void line.offsetWidth; line.classList.add("hit");
  }
  function tick(now) {
    const dt = Math.min((now - last) / 1000, .05); last = now; raf = 0;
    if (!drag) pos += (want - pos) * (1 - Math.exp(-dt * 13));
    const done = !drag && Math.abs(want - pos) < .004;
    if (done) pos = want;
    place();
    if (!done) run(); else if (Number.isInteger(want)) settle();
  }
  function run() { if (!raf) { last = last && performance.now() - last < 60 ? last : performance.now(); raf = requestAnimationFrame(tick); } }
  function go(to) { want = to; if (still.matches) { pos = want; place(); if (Number.isInteger(want)) settle(); } else run(); }

  // Mouse wheel. While the page itself is scrolling, or if the pointer has not moved over the
  // reel, the wheel keeps scrolling the page.
  let armed = false, px = 0, py = 0, page = -1e9;
  addEventListener("scroll", () => { page = performance.now(); armed = false; }, { passive: true });
  reel.addEventListener("pointermove", e => { if (e.clientX !== px || e.clientY !== py) armed = true; px = e.clientX; py = e.clientY; });
  reel.addEventListener("pointerleave", () => { armed = false; });
  reel.addEventListener("wheel", e => {
    if (e.ctrlKey || !els.length || !armed || performance.now() - page < 300) return;
    e.preventDefault(); stop();
    const d = e.deltaMode ? e.deltaY / 3 : e.deltaY / 100; go(want + Math.max(-1.5, Math.min(1.5, d)));
    clearTimeout(idle); idle = setTimeout(() => go(Math.round(want)), 130);
  }, { passive: false });

  // Dragging and clicking.
  reel.addEventListener("pointerdown", e => {
    if (e.button || !els.length) return;
    clearTimeout(idle); drag = { y: e.clientY, from: pos, v: 0, py: e.clientY, pt: e.timeStamp, moved: false }; reel.setPointerCapture(e.pointerId); reel.classList.add("held");
  });
  reel.addEventListener("pointermove", e => {
    if (!drag) return; const dt = Math.max(1, e.timeStamp - drag.pt);
    if (Math.abs(e.clientY - drag.y) > 5) drag.moved = true;
    drag.v = .6 * drag.v + .4 * (drag.py - e.clientY) / dt; drag.py = e.clientY; drag.pt = e.timeStamp;
    if (drag.moved) { pos = drag.from + (drag.y - e.clientY) / high(); run(); }
  });
  const drop = e => {
    if (!drag) return; const d = drag; drag = null; reel.classList.remove("held");
    if (d.moved) { const v = e.timeStamp - d.pt > 80 ? 0 : d.v; go(Math.round(pos + Math.max(-9, Math.min(9, v * 260 / high())))); return; }
    const box = reel.getBoundingClientRect(), y = e.clientY - box.top - box.height / 2, R = high() / STEP * .97;
    go(Math.round(pos) + (e.type === "pointerup" ? Math.round(Math.asin(Math.max(-1, Math.min(1, y / R))) / STEP) : 0));
  };
  reel.addEventListener("pointerup", drop); reel.addEventListener("pointercancel", drop);

  const by = k => go(Math.round(want) + k);
  reel.addEventListener("keydown", e => {
    const k = { ArrowDown: 1, ArrowUp: -1, PageDown: 5, PageUp: -5 }[e.key];
    if (k) by(k); else if (e.key === "Home") go(Math.round(want) - mod(Math.round(want), items.length)); else return;
    e.preventDefault();
  });
  root.querySelector("[data-up]").addEventListener("click", () => by(-1));
  root.querySelector("[data-down]").addEventListener("click", () => by(1));

  // Until somebody uses it, the wheel rocks a little up and down each time it comes into view, to
  // show that it moves. It never changes the selected row, and stops after a few times.
  let used = still.matches, seen = false, rocks = 0, timer = 0;
  const stop = () => { used = true; clearTimeout(timer); if (rock) { rock = 0; place(); } };
  const nudge = () => {
    if (used || !seen || rocks <= 0) return;
    rocks--; const t0 = performance.now(), ms = 1500;
    const step = now => {
      if (used) return; const t = Math.min(1, Math.max(0, now - t0) / ms);
      rock = .42 * Math.sin(t * Math.PI * 3) * (1 - t); if (!raf) place();
      if (t < 1) requestAnimationFrame(step); else { rock = 0; place(); timer = setTimeout(nudge, 1900); }
    };
    requestAnimationFrame(step);
  };
  new IntersectionObserver(e => {
    seen = e[e.length - 1].isIntersecting; clearTimeout(timer); if (seen && !used) { rocks = 4; timer = setTimeout(nudge, 500); }
  }, { threshold: .8 }).observe(reel);
  for (const t of ["pointerdown", "keydown", "click"]) root.addEventListener(t, stop);

  addEventListener("resize", place);

  return {
    /** Show these datasets and keep the selected one in the middle if it is still there. */
    set(list) {
      clearTimeout(idle); drag = null; items = list; const n = items.length ? Math.max(1, Math.ceil(8 / items.length)) : 0;   // repeat a short list so that it still loops
      reel.innerHTML = Array.from({ length: n }, (_, c) => items.map((d, i) => `<div class="line" role="option" id="row-${c}-${i}"${c ? ' aria-hidden="true"' : ""}>${row(d)}</div>`).join("")).join("");
      els = [...reel.children]; onCount(items.length);
      root.classList.toggle("none", !items.length); if (!items.length) { shown = null; onSelect(null); return; }
      pos = want = Math.max(0, items.indexOf(shown)); if (!items.includes(shown)) shown = null; place(); settle();
    },
  };
};
