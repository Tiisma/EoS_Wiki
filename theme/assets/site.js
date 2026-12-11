/* The Exiles of Shadowland — local wiki (v6).
   build.py writes the whole frame in every page (menu, contents, breadcrumbs, previous and next pages,
   footer): the site can be read without JavaScript. This script only adds behaviour: drop-down menus
   on click, the contents drawer, messages, and the search (index in wiki-data.js). */
(function () {
  "use strict";

  const W = window.WIKI || { lang: document.documentElement.lang, tree: [], text: {} };
  const LANG = W.lang;
  const T = {
    fr: {
      searchShort: "Rechercher", home: "Accueil",
      missing: (t) => `« ${t} » : page absente du site.`, noOther: "Cette page n'a pas de version anglaise.",
      empty: (q) => `Rien dans les archives sur « ${q} ». Essaie un autre mot, ou un mot plus court.`,
      count: (n) => n === 1 ? "1 résultat" : `${n} résultats`
    },
    en: {
      searchShort: "Search", home: "Welcome",
      missing: (t) => `“${t}”: this page is not on this site.`, noOther: "This page has no French version.",
      empty: (q) => `Nothing in the archives about “${q}”. Try another word, or a shorter one.`,
      count: (n) => n === 1 ? "1 result" : `${n} results`
    }
  }[LANG] || {};
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  try { localStorage.setItem("wiki-lang", LANG); } catch (e) { /* private mode */ }

  // ---------- Messages ----------
  const toastEl = document.querySelector(".toast");
  let toastTimer;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2600);
  }
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-missing]");
    if (a) { e.preventDefault(); toast(T.missing(a.textContent.trim())); return; }
    if (e.target.closest("a[data-noother]")) { e.preventDefault(); toast(T.noOther); }
  });

  // ---------- Contents drawer (narrow screens) ----------
  const root = document.body;
  const toggle = document.querySelector(".menu-toggle");
  const sidebar = document.querySelector(".sidebar");
  const behind = [".topbar", ".main", ".site-footer"].map((s) => document.querySelector(s)).filter(Boolean);
  function drawer(open) {
    root.classList.toggle("drawer-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    behind.forEach((el) => { if (open) el.setAttribute("inert", ""); else el.removeAttribute("inert"); });
    if (open) {
      const target = sidebar.querySelector("a.current") || sidebar.querySelector("a");
      if (target) { target.scrollIntoView({ block: "center" }); target.focus({ preventScroll: true }); }
    } else {
      toggle.focus();
    }
  }
  if (toggle && sidebar) {
    toggle.addEventListener("click", () => drawer(!root.classList.contains("drawer-open")));
    const close = sidebar.querySelector(".drawer-close");
    if (close) close.addEventListener("click", () => drawer(false));
    const shade = document.querySelector(".drawer-shade");
    if (shade) shade.addEventListener("click", () => drawer(false));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && root.classList.contains("drawer-open")) drawer(false); });
  }

  // ---------- Drop-down menus: hover, keyboard focus, and click (tablets) ----------
  const dds = [...document.querySelectorAll(".dd")];
  function setOpen(d, v) {
    d.classList.toggle("open", v);
    d.querySelector("button").setAttribute("aria-expanded", String(v));
  }
  dds.forEach((d) => {
    const b = d.querySelector("button");
    b.addEventListener("click", () => { const v = !d.classList.contains("open"); dds.forEach((o) => setOpen(o, false)); setOpen(d, v); });
    d.addEventListener("mouseenter", () => b.setAttribute("aria-expanded", "true"));
    d.addEventListener("mouseleave", () => { if (!d.classList.contains("open")) b.setAttribute("aria-expanded", String(d.contains(document.activeElement))); });
    d.addEventListener("focusout", (e) => { if (!d.contains(e.relatedTarget)) setOpen(d, false); });
    d.addEventListener("keydown", (e) => { if (e.key === "Escape") { setOpen(d, false); b.focus(); d.classList.add("shut"); } });
    d.addEventListener("mouseleave", () => d.classList.remove("shut"));
    b.addEventListener("focus", () => d.classList.remove("shut"));
  });
  document.addEventListener("click", (e) => { dds.forEach((d) => { if (!d.contains(e.target)) setOpen(d, false); }); });
  // Third-level panels open to the left when the right edge is too close.
  document.querySelectorAll(".fly").forEach((f) => {
    const place = () => {
      const menu = f.querySelector(".fly-menu");
      f.classList.remove("left");
      if (f.getBoundingClientRect().right + menu.offsetWidth > window.innerWidth - 8) f.classList.add("left");
    };
    f.addEventListener("mouseenter", place);
    f.addEventListener("focusin", place);
  });

  // ---------- Search: titles, section path and the page text written by build.py ----------
  const input = document.querySelector(".search input");
  const box = document.querySelector(".search-results");
  const status = document.querySelector(".search [role=status]");
  if (!input || !box) return;
  if (window.matchMedia("(max-width: 520px)").matches) input.placeholder = T.searchShort;

  // Folding one character at a time, so that positions map back to the original text.
  const FOLD = { "œ": "oe", "æ": "ae", "’": "'", "‘": "'", "ß": "ss" };
  function fold(s) {
    let t = "";
    const map = [];
    for (let i = 0; i < s.length; i++) {
      const c = s[i].toLowerCase();
      const f = FOLD[c] || c.normalize("NFD").replace(/[̀-ͯ]/g, "");
      for (let k = 0; k < f.length; k++) { t += f[k]; map.push(i); }
    }
    map.push(s.length);
    return { t, map };
  }
  const norm = (s) => fold(String(s)).t;

  const FLAT = [];
  (function walk(list, path) {
    list.forEach((it) => {
      if (it.group) { walk(it.items, path.concat({ title: it.group })); return; }
      FLAT.push(Object.assign({}, it, { path }));
      if (it.children) walk(it.children, path.concat(it));
    });
  })(W.tree, []);
  const INDEX = FLAT.filter((p) => p.url).map((p) => {
    const text = W.text[p.id] || p.desc || "";
    return { p, text, title: norm(p.title), head: norm(p.path.map((x) => x.title).join(" ")), body: fold(text) };
  });
  // More text (the Ilsharan lore, by section) in search-more.js, loaded the first time the search is used.
  let more = 0;
  function loadMore() {
    if (more) return;
    more = 1;
    const s = document.createElement("script");
    s.src = "search-more.js";
    s.onload = () => {
      const byId = new Map(FLAT.map((p) => [p.id, p]));
      (window.WIKI_MORE || []).forEach((r) => {
        const page = byId.get(r.id);
        if (!page) return;
        const p = { id: r.id, title: r.t, url: page.url + "#" + encodeURIComponent(r.a), path: page.path.concat(page) };
        INDEX.push({ p, text: r.x, title: norm(r.t), head: norm(p.path.map((x) => x.title).join(" ")), body: fold(r.x) });
      });
      if (input.value) render(input.value);
    };
    document.head.appendChild(s);
  }
  const count = (hay, w) => { let n = 0, k = 0; while ((k = hay.indexOf(w, k)) >= 0) { n++; k += w.length; } return n; };
  const atWordStart = (hay, w) => { let k = -1; while ((k = hay.indexOf(w, k + 1)) >= 0) { if (k === 0 || !/[a-z0-9]/.test(hay[k - 1])) return true; } return false; };
  function mark(text, words) {
    const f = fold(text), ranges = [];
    words.forEach((w) => { let k = -1; while ((k = f.t.indexOf(w, k + 1)) >= 0) ranges.push([f.map[k], f.map[k + w.length]]); });
    ranges.sort((a, b) => a[0] - b[0]);
    let out = "", at = 0;
    ranges.forEach(([a, b]) => { if (a < at) return; out += esc(text.slice(at, a)) + "<mark>" + esc(text.slice(a, b)) + "</mark>"; at = b; });
    return out + esc(text.slice(at));
  }
  function excerpt(entry, words) {
    const k = words.map((w) => entry.body.t.indexOf(w)).filter((x) => x >= 0).sort((a, b) => a - b)[0];
    if (k === undefined) return "";
    const start = entry.body.map[k];
    const from = Math.max(0, entry.text.lastIndexOf(" ", Math.max(0, start - 50)) + 1);
    const to = Math.min(entry.text.length, (entry.text.indexOf(" ", start + 90) + 1 || entry.text.length + 1) - 1);
    return (from > 0 ? "… " : "") + mark(entry.text.slice(from, to), words) + (to < entry.text.length ? " …" : "");
  }
  let sel = -1;
  function open(v) {
    box.hidden = !v;
    input.setAttribute("aria-expanded", String(v));
    if (!v) { sel = -1; input.removeAttribute("aria-activedescendant"); return; }
    // On a phone the list is fixed under the search field, wherever the page is scrolled.
    if (getComputedStyle(box).position === "fixed") box.style.top = Math.round(input.getBoundingClientRect().bottom + 6) + "px";
  }
  function render(q) {
    const words = norm(q).split(/\s+/).filter(Boolean);
    if (!words.length) { open(false); status.textContent = ""; return; }
    loadMore();
    const hits = INDEX.map((e) => {
      if (!words.every((w) => e.title.includes(w) || e.head.includes(w) || e.body.t.includes(w))) return null;
      let score = 0;
      words.forEach((w) => {
        if (e.title.includes(w)) score += atWordStart(e.title, w) ? 40 : 20;
        if (e.head.includes(w)) score += 6;
        const n = count(e.body.t, w);
        score += Math.min(n, 30) + (n && atWordStart(e.body.t, w) ? 3 : 0);
      });
      return { e, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score);
    box.innerHTML = (hits.length ? `<div class="r-count" aria-hidden="true">${T.count(hits.length)}</div>` : "") + (hits.length
      ? hits.slice(0, 60).map((h, k) => `<a href="${h.e.p.url}" id="sr-${k}" role="option" aria-selected="false"><span class="r-path">${esc([T.home].concat(h.e.p.path.map((x) => x.title)).join(" › "))}</span>${mark(h.e.p.title, words)}${
          h.e.title.includes(words[0]) ? "" : `<span class="r-desc">${excerpt(h.e, words)}</span>`}</a>`).join("")
      : `<div class="empty">${esc(T.empty(q))}</div>`);
    status.textContent = hits.length ? T.count(hits.length) : T.empty(q);
    open(true);
    sel = -1;
  }
  function select(k) {
    const items = [...box.querySelectorAll("a")];
    if (!items.length) return;
    sel = Math.max(0, Math.min(items.length - 1, k));
    items.forEach((a, n) => { a.classList.toggle("active", n === sel); a.setAttribute("aria-selected", String(n === sel)); });
    input.setAttribute("aria-activedescendant", items[sel].id);
    items[sel].scrollIntoView({ block: "nearest" });
  }
  input.addEventListener("input", () => render(input.value));
  input.addEventListener("focus", () => { loadMore(); if (input.value) render(input.value); });
  input.addEventListener("keydown", (e) => {
    const items = box.querySelectorAll("a");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (box.hidden && input.value) render(input.value);
      select(sel + (e.key === "ArrowDown" ? 1 : -1));
    } else if (e.key === "Enter" && items.length && !box.hidden) {
      e.preventDefault();
      items[Math.max(sel, 0)].click();
    } else if (e.key === "Escape") {
      if (!box.hidden) { e.stopPropagation(); open(false); } else { input.value = ""; status.textContent = ""; }
    }
  });
  document.querySelector(".search").addEventListener("focusout", (e) => { if (!e.currentTarget.contains(e.relatedTarget)) open(false); });
  document.addEventListener("click", (e) => { if (!e.target.closest(".search")) open(false); });
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== input && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); input.focus(); }
  });
})();

// Tabs (GitBook {% tabs %}). Without JS every panel stays visible under its title.
(function () {
  document.querySelectorAll(".tabs").forEach((box) => {
    const list = box.querySelector(".tab-list");
    const btns = [...list.querySelectorAll('[role="tab"]')];
    const panels = btns.map((b) => document.getElementById(b.getAttribute("aria-controls")));
    function pick(k, focus) {
      btns.forEach((b, x) => {
        const on = x === k;
        b.setAttribute("aria-selected", on);
        b.tabIndex = on ? 0 : -1;
        panels[x].hidden = !on;
      });
      if (focus) btns[k].focus();
    }
    list.hidden = false;
    box.classList.add("js");
    btns.forEach((b, x) => {
      b.addEventListener("click", () => pick(x, false));
      b.addEventListener("keydown", (e) => {
        const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        if (step) { e.preventDefault(); pick((x + step + btns.length) % btns.length, true); }
        else if (e.key === "Home") { e.preventDefault(); pick(0, true); }
        else if (e.key === "End") { e.preventDefault(); pick(btns.length - 1, true); }
      });
    });
    pick(0, false);
  });
})();
