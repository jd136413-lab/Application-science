/* Page « Comment on note » (maquette S7) : icônes, étoiles et un exemple récent pour chaque note */
"use strict";
(async function (N) {
  const L = N.L;
  N.monter("methode");
  document.querySelectorAll("[data-ico]").forEach((e) => (e.innerHTML = N.ico(e.dataset.ico, 24)));
  document.querySelectorAll("[data-etoiles]").forEach((e) => (e.innerHTML = N.etoiles(+e.dataset.etoiles, 20, false)));
  document.querySelectorAll("[data-badges]").forEach((e) => (e.innerHTML = e.dataset.badges.split(",").map(N.badge).join("")));
  try {
    const depuis = new Date(Date.now() - 120 * 864e5).toISOString().slice(0, 10);
    const l = await N.api("advances", { select: "id,title,family,importance,published_at", published_at: "gte." + depuis, order: "published_at.desc", limit: "500" });
    document.querySelectorAll("[data-exemple]").forEach((td) => {
      const a = l.find((x) => x.importance === +td.dataset.exemple);
      td.innerHTML = a ? `<a href="${N.lienFiche(a)}" style="font-size:14.5px;line-height:1.4;color:var(--texte);display:flex;gap:8px;align-items:flex-start">${N.tuile(a.family, 22, 12)}<span>${N.esc(a.title)}</span></a>`
        : `<span style="font-size:14.5px;color:var(--discret)">${L("Aucune ces derniers mois : c’est rare, et c’est voulu.", "None in recent months: it’s rare, and that’s on purpose.")}</span>`;
    });
  } catch (e) { document.querySelectorAll("[data-exemple]").forEach((td) => (td.innerHTML = "")); }
})(window.NOVA);
