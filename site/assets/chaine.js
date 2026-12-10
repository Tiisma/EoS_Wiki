/* Chaîne des ateliers : les onze métiers en cercle, reliés par ce qu'ils s'achètent.
   Données : assets/chaine-data.js (généré depuis les fiches métiers publiées). */
(function () {
  "use strict";
  const D = window.CHAINE;
  const root = document.querySelector(".chaine");
  if (!D || !root) return;
  const roue = root.querySelector(".chaine-roue");
  const svg = root.querySelector(".chaine-liens");
  const tete = root.querySelector(".chaine-tete");
  const colA = root.querySelector(".chaine-achats");
  const colV = root.querySelector(".chaine-ventes");
  const NS = "http://www.w3.org/2000/svg";
  const L = document.documentElement.lang === "en" ? {
    lire: "Read the trade page", sep: "; ", pour: "for", achete: (n) => `Buys from ${n} trade${n > 1 ? "s" : ""}`,
    vend: (n) => `Sells to ${n} trade${n > 1 ? "s" : ""}`, rienA: "No purchases noted.", rienV: "No sales noted.",
    annonce: (m, a, v) => `${m}: buys from ${a} trade${a > 1 ? "s" : ""}, sells to ${v}.`
  } : {
    lire: "Lire la fiche du métier", sep: "\u202f; ", pour: "pour", achete: (n) => `Il achète à ${n} métier${n > 1 ? "s" : ""}`,
    vend: (n) => `Il vend à ${n} métier${n > 1 ? "s" : ""}`, rienA: "Aucun achat noté.", rienV: "Aucune vente notée.",
    annonce: (m, a, v) => `${m} : achète à ${a} métier${a > 1 ? "s" : ""}, vend à ${v}.`
  };
  // One announcement for screen readers, written when a trade is chosen (not on every hover).
  const annonce = root.querySelector(".chaine-annonce");
  const n = D.metiers.length, R = 40;
  const pos = {}, nom = {};
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  D.metiers.forEach((m, i) => {
    const a = (-90 + (360 / n) * i) * Math.PI / 180;
    pos[m.id] = [50 + R * Math.cos(a), 50 + R * Math.sin(a)];
    nom[m.id] = m.nom;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chaine-metier";
    b.dataset.id = m.id;
    b.style.left = pos[m.id][0] + "%";
    b.style.top = pos[m.id][1] + "%";
    b.setAttribute("aria-pressed", "false");
    b.innerHTML = `<img src="../assets/svg/sceaux/${m.id}.svg" alt="" width="56" height="56"><span>${esc(m.nom)}</span>`;
    roue.appendChild(b);
  });

  // Un lien = une courbe du vendeur vers l'acheteur, légèrement décalée selon le sens.
  const traits = D.liens.map((l) => {
    const [x1, y1] = pos[l.de], [x2, y2] = pos[l.vers];
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
    const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy) || 1;
    const cx = 50 + (mx - 50) * 0.3 + (-dy / len) * 2.2, cy = 50 + (my - 50) * 0.3 + (dx / len) * 2.2;
    const p = document.createElementNS(NS, "path");
    p.setAttribute("d", `M${x1.toFixed(2)} ${y1.toFixed(2)} Q${cx.toFixed(2)} ${cy.toFixed(2)} ${x2.toFixed(2)} ${y2.toFixed(2)}`);
    svg.appendChild(p);
    return { l, p };
  });

  const vide = [tete.innerHTML, colA.innerHTML, colV.innerHTML];
  let epingle = null;

  function groupe(liste, cle) {
    const g = {};
    liste.forEach((l) => (g[l[cle]] = g[l[cle]] || []).push(...l.objets));
    return Object.keys(g).sort((a, b) => nom[a].localeCompare(nom[b], document.documentElement.lang)).map((k) =>
      `<li><strong>${esc(nom[k])}</strong><span>${g[k].map(([o, pour]) => esc(o) + (pour ? ` <em>${L.pour} ${esc(pour.charAt(0).toLowerCase() + pour.slice(1))}</em>` : "")).join(L.sep)}</span></li>`).join("");
  }

  function montre(id) {
    root.classList.toggle("actif", !!id);
    root.querySelectorAll(".chaine-metier").forEach((b) => {
      const lie = id && D.liens.some((l) => (l.de === id && l.vers === b.dataset.id) || (l.vers === id && l.de === b.dataset.id));
      b.classList.toggle("choisi", b.dataset.id === id);
      b.classList.toggle("lie", !!lie);
      b.setAttribute("aria-pressed", String(b.dataset.id === epingle));
    });
    traits.forEach(({ l, p }) => {
      p.setAttribute("class", !id ? "" : l.vers === id ? "achete" : l.de === id ? "vend" : "eteint");
    });
    if (!id) { [tete.innerHTML, colA.innerHTML, colV.innerHTML] = vide; return; }
    const achats = D.liens.filter((l) => l.vers === id), ventes = D.liens.filter((l) => l.de === id);
    const lien = D.metiers.find((m) => m.id === id).fiche + ".html";
    tete.innerHTML = `
      <div class="chaine-titre"><img src="../assets/svg/sceaux/${id}.svg" alt="" width="52" height="52"><div><h2>${esc(nom[id])}</h2>
      <a href="${lien}">${L.lire}</a></div></div>`;
    colA.innerHTML = `<h3 class="achete">${L.achete(achats.length)}</h3>` +
      (achats.length ? `<ul>${groupe(achats, "de")}</ul>` : `<p class="chaine-vide">${L.rienA}</p>`);
    colV.innerHTML = `<h3 class="vend">${L.vend(ventes.length)}</h3>` +
      (ventes.length ? `<ul>${groupe(ventes, "vers")}</ul>` : `<p class="chaine-vide">${L.rienV}</p>`);
    return [achats.length, ventes.length];
  }

  roue.addEventListener("click", (e) => {
    const b = e.target.closest(".chaine-metier");
    if (!b) return;
    epingle = epingle === b.dataset.id ? null : b.dataset.id;
    const n = montre(epingle);
    if (annonce) annonce.textContent = epingle && n ? L.annonce(nom[epingle], n[0], n[1]) : "";
  });
  roue.addEventListener("mouseover", (e) => {
    const b = e.target.closest(".chaine-metier");
    if (b && matchMedia("(hover: hover)").matches) montre(b.dataset.id);
  });
  roue.addEventListener("mouseleave", () => montre(epingle));
  root.addEventListener("keydown", (e) => { if (e.key === "Escape" && epingle) { epingle = null; montre(null); } });

  // Pour les captures et les liens partagés : chaine-ateliers.html#forgeron ouvre ce métier.
  const h = decodeURIComponent(location.hash.slice(1));
  if (pos[h]) { epingle = h; montre(h); }
})();
