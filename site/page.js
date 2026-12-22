// Text and small charts of the page, computed from summary.js so they always match the data.
(() => {
  const S = window.ODRA_SUMMARY, L = window.ODRA_LINKS, $ = id => document.getElementById(id);
  const n = x => x.toLocaleString("en-US"), D = S.datasets, sum = (k, f = () => true) => D.filter(f).reduce((a, d) => a + (d[k] || 0), 0);
  const CLS = [["Fitness", "Fitness"], ["Rehab", "Rehabilitation"], ["ADL", "Daily living"]];
  // The DWC and CaRa people appear in more than one dataset; count each person once.
  const people = sum("participants") - ["DWC-", "CaRa-"].reduce((a, p) => { const v = D.filter(d => d.key.startsWith(p)).map(d => d.participants); return a + v.reduce((x, y) => x + y, 0) - Math.max(...v); }, 0);

  $("links").innerHTML = [["Paper", L.paper], ["Code", L.code], ["Dataset", L.dataset]].map(([t, u]) =>
    u ? `<a class="btn" href="${u}">${t}</a>` : `<span class="btn off">${t} <small>coming soon</small></span>`).join("");
  document.querySelectorAll("[data-reps]").forEach(e => { e.textContent = n(sum("repetitions", d => d.odra_class === e.dataset.reps)) + " repetitions"; });
  $("totals").innerHTML = [[D.length, "datasets"], [people, "people"], [sum("tasks"), "tasks"], [sum("repetitions"), "repetitions"], [Math.round(sum("hours")), "hours of signal"]]
    .map(([v, t]) => `<div class="tot"><b>${n(v)}</b><span>${t}</span></div>`).join("");

  const keys = `<div class="keys">${CLS.map(([c, t]) => `<span class="key ${c}">${t}</span>`).join("")}</div>`;
  $("shares").innerHTML = [["participants", "Participants"], ["tasks", "Tasks"], ["repetitions", "Repetitions"], ["hours", "Hours"]].map(([k, t]) => {
    const all = sum(k), v = CLS.map(([c]) => sum(k, d => d.odra_class === c));
    return `<div class="share"><p><b>${t}</b><span>${n(Math.round(all))}</span></p><div class="stack">${v.map((x, i) => `<div class="${CLS[i][0]}" style="flex:${x}" data-tip="${CLS[i][1]}: ${n(Math.round(x))} (${Math.round(100 * x / all)}%)"></div>`).join("")}</div>
      <div class="vals">${v.map(x => `<span style="flex:${x}">${Math.round(100 * x / all)}%</span>`).join("")}</div></div>`;
  }).join("") + keys + `<p class="note">Participants are added over datasets: the ${n(people)} people count ${n(sum("participants"))} times, because the DWC and CaRa people are in more than one.</p>`;

  $("more").innerHTML = L.dataset ? `To explore ODRA in more depth, <a href="${L.dataset}">get the data</a>.` : `To explore ODRA in more depth, see the <a href="${L.code}">code and the cleaning of every dataset</a>. The data will be released after the paper has been reviewed.`;

  // Same title and authors as the README, CITATION.cff and the data record.
  $("bib").textContent = [L.dataset ? "@dataset{odra," : "@misc{odra,", "  title     = {ODRA: a harmonized collection of public wrist-worn wearable IMU datasets containing repetitive tasks},", "  author    = {Cornella-Barba, Guillem and Hingarh, Shreyas and Kofman, Tobias and Reinkensmeyer, David J.},", "  year      = {2026},", ...(L.dataset ? ["  publisher = {Zenodo},"] : []), `  url       = {${L.dataset || L.code}}`, "}"].join("\n");

  // Light by default; the button in the menu switches to dark and the browser remembers the choice.
  const root = document.documentElement, btn = $("theme"), label = () => btn.setAttribute("aria-label", root.dataset.theme === "dark" ? "Switch to light colors" : "Switch to dark colors");
  btn.addEventListener("click", () => {
    if (root.dataset.theme === "dark") delete root.dataset.theme; else root.dataset.theme = "dark";
    try { localStorage.setItem("odra-theme", root.dataset.theme || "light"); } catch (e) {}
    label(); document.dispatchEvent(new Event("odra-theme"));
  });
  label();

  const tip = Object.assign(document.createElement("div"), { className: "tip", hidden: true }); document.body.append(tip);
  document.addEventListener("pointerover", e => { const t = e.target.closest?.("[data-tip]"); tip.hidden = !t; if (t) { const r = t.getBoundingClientRect(); tip.textContent = t.dataset.tip; tip.style.left = Math.min(Math.max(r.left + r.width / 2, 110), innerWidth - 110) + "px"; tip.style.top = r.top + "px"; } });
})();
