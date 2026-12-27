/* Page d'un domaine (maquette S4) : domaine.html?d=space */
"use strict";
(async function (N) {
  const L = N.L;
  const $ = (id) => document.getElementById(id);
  const d = N.FAM[N.param("d")] ? N.param("d") : "space";
  const fil = N.FILS.tech.includes(d) ? "tech" : "science";
  const f = N.fam(d), fonce = f.fg !== "#fff";
  let jours = 31, montrer = 30, toutes = [];
  N.monter(fil);
  document.title = f.nom + " · NovaSTEM";

  function tete(nbMois, nbEvts) {
    const autres = N.FILS[fil].filter((x) => x !== d).map((x) => `<a href="domaine.html?d=${x}">${N.tuile(x, 28, 14)}${N.esc(N.fam(x).nom)}</a>`).join("");
    $("tete").style.background = f.tuile;
    $("tete").classList.toggle("fonce", fonce);
    $("tete").innerHTML = `<div class="conteneur"><span class="grosse" aria-hidden="true">${N.ico(f.ico, 340, fonce ? "#2A1300" : "#fff", 1)}</span>
      <nav class="ariane" aria-label="${L("Fil d’Ariane", "Breadcrumb")}" style="color:inherit;opacity:.9"><a href="./">${L("Accueil", "Home")}</a> › <a href="avancees.html?fil=${fil}">${fil === "tech" ? L("Technologies", "Tech") : L("Sciences", "Science")}</a> › ${N.esc(f.nom)}</nav>
      <div style="display:flex;gap:22px;align-items:center;flex-wrap:wrap"><span class="tuile" style="width:84px;height:84px;border-radius:24px;background:rgba(255,255,255,.2)">${N.ico(f.ico, 50, fonce ? "#2A1300" : "#fff", 2)}</span>
      <div><h1>${N.esc(f.nom)}</h1><p class="desc">${N.esc(N.DESC[d])}</p></div></div>
      <div style="display:flex;gap:32px;flex-wrap:wrap;align-items:center"><div><span style="font:800 34px var(--titres)">${nbMois}</span><span style="margin-left:8px;opacity:.9">${L(`avancée${N.s(nbMois)} ce mois-ci`, nbMois === 1 ? "story this month" : "stories this month")}</span></div>
      ${nbEvts ? `<div><span style="font:800 34px var(--titres)">${nbEvts}</span><span style="margin-left:8px;opacity:.9">${L("rendez-vous à venir", "coming up")}</span></div>` : ""}
      <a class="btn" style="background:#fff;color:${f.encre};border:0" href="${N.appli("domaine")}">${N.ico("bell", 18)}${L("Suivre ce domaine dans l’appli", "Follow this topic in the app")}</a></div>
      <div class="autres"><span style="font-size:13.5px;font-weight:700;opacity:.9">${L("Autres domaines :", "Other topics:")}</span>${autres}</div></div>`;
  }
  function liste() {
    document.querySelectorAll("#choix-periode button").forEach((b) => b.setAttribute("aria-selected", +b.dataset.p === jours));
    const l = toutes.filter((a) => N.joursDepuis(a.published_at) <= jours);
    let html = "", cle = "";
    for (const a of l.slice(0, montrer)) {
      const k = N.jourTitre(a.published_at);
      if (k !== cle) { cle = k; html += `<h2 class="jour">${k}</h2>`; }
      html += N.rangee(a);
    }
    $("liste").innerHTML = html || `<div class="vide">${N.ico("calendar", 22)}<span>${L("Pas encore d’avancée dans ce domaine sur cette période.", "No stories in this topic for this period yet.")} <a href="#" id="annee">${L("Voir toute l’année", "See the whole year")}</a></span></div>`;
    const an = $("annee"); if (an) an.addEventListener("click", (e) => { e.preventDefault(); jours = 366; liste(); });
    $("plus").style.display = l.length > montrer ? "" : "none";
    $("plus").innerHTML = `${L("Voir plus", "Show more")} ${N.ico("chevdown", 18)}`;
  }
  let evts = [];
  try {
    const auj = new Date().toISOString().slice(0, 10);
    [toutes, evts] = await Promise.all([
      N.apiTout("advances", { select: N.COLS, family: "eq." + d, published_at: "gte." + new Date(Date.now() - 366 * 864e5).toISOString(), order: "published_at.desc" }),
      N.api("upcoming_events", { select: "id,title,type,importance,event_date,precision", family: "eq." + d, event_date: "gte." + auj, order: "event_date.asc", limit: "5" }).catch(() => []),
    ]);
  } catch (e) { N.erreur($("liste")); return; }
  tete(toutes.filter((a) => N.joursDepuis(a.published_at) <= 31).length, evts.length);
  $("evts").innerHTML = `<h2 style="margin-bottom:6px">${N.ico("calendar", 20)}${L("À venir dans ce domaine", "Coming up in this topic")}</h2>` + (evts.length ? evts.map((e) => {
    const dt = new Date(e.event_date + "T12:00:00Z");
    return `<a href="a-venir.html#${e.id}" style="display:flex;gap:14px;align-items:flex-start;padding:14px 0;border-top:1px solid var(--bord);text-decoration:none;color:var(--texte)">
      <div style="width:52px;flex-shrink:0;text-align:center;border-radius:12px;background:var(--fond);padding:6px 0"><div style="font-size:10.5px;font-weight:800;color:${N.encre(d)};text-transform:uppercase">${dt.toLocaleDateString(N.LOC, { month: "short", timeZone: "UTC" }).replace(".", "")}</div>
      <div style="font:800 22px/1.1 var(--titres)">${e.precision === "mois" ? "·" : dt.getUTCDate()}</div></div>
      <div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:15px;font-weight:700;line-height:1.3">${N.esc(e.title)}</span>${N.etoiles(e.importance, 12.5)}</div></a>`;
  }).join("") : `<p style="padding:10px 0">${L("Aucun rendez-vous annoncé pour l’instant.", "No events announced for now.")}</p>`) + `<a href="a-venir.html" style="display:block;padding:12px 0;font-size:14.5px;font-weight:700">${L("Tout l’agenda", "Full calendar")}</a>`;
  document.querySelectorAll("#choix-periode button").forEach((b) => b.addEventListener("click", () => { jours = +b.dataset.p; montrer = 30; liste(); }));
  $("plus").addEventListener("click", () => { montrer += 30; liste(); });
  liste();
})(window.NOVA);
