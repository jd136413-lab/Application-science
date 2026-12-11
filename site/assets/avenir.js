/* Agenda (maquette S5) : a-venir.html, ancres #id pour chaque rendez-vous */
"use strict";
(async function (N) {
  const $ = (id) => document.getElementById(id);
  N.monter("a-venir");
  const PL = { lancement: "Lancements", ciel: "Ciel", salon: "Salons", decision: "Décisions", sortie: "Sorties", presentation: "Présentations",
    prix: "Prix", mise_en_service: "Mises en service", essai: "Essais", arrivee: "Arrivées" };
  let evts = [], type = "", fil = "", montrer = 15;
  const auj = new Date().toISOString().slice(0, 10);
  try {
    evts = await N.api("upcoming_events", { select: "*", event_date: "gte." + auj, statut: "neq.annule", order: "event_date.asc,importance.desc", limit: "200" });
  } catch (e) { N.erreur($("liste")); return; }

  const jourDe = (e) => new Date(e.event_date + "T12:00:00Z");
  const heure = (e) => {
    if (e.event_utc) return new Date(e.event_utc).toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" }).replace(":", " h ");
    return e.event_time ? String(e.event_time).slice(0, 5).replace(":", " h ") : "";
  };

  // Fichier .ics pour ajouter un ou tous les rendez-vous à son agenda
  function ics(liste) {
    const pad = (s) => String(s).replace(/[\;,]/g, (c) => "\\" + c).replace(/\n/g, "\\n");
    const l = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//NovaSTEM//Agenda//FR", "CALSCALE:GREGORIAN"];
    for (const e of liste) {
      const d = e.event_date.replace(/-/g, "");
      const fin = new Date(jourDe(e).getTime() + 864e5).toISOString().slice(0, 10).replace(/-/g, "");
      l.push("BEGIN:VEVENT", "UID:" + e.id + "@novastem", "DTSTAMP:" + new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z");
      if (e.event_utc) {
        const t = new Date(e.event_utc).toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
        const t2 = new Date(new Date(e.event_utc).getTime() + 36e5).toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
        l.push("DTSTART:" + t, "DTEND:" + t2);
      } else l.push("DTSTART;VALUE=DATE:" + d, "DTEND;VALUE=DATE:" + fin);
      l.push("SUMMARY:" + pad((e.precision === "avant" ? "(au plus tard) " : e.precision === "mois" ? "(dans le mois) " : "") + e.title),
        "DESCRIPTION:" + pad([e.prevu, e.pourquoi, N.url(e.source_url)].filter(Boolean).join("\n")), "END:VEVENT");
    }
    l.push("END:VCALENDAR");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([l.join("\r\n")], { type: "text/calendar" }));
    a.download = liste.length === 1 ? "novastem-rendez-vous.ics" : "novastem-agenda.ics";
    a.click();
  }

  function evenement(e) {
    const f = N.fam(e.family), t = N.EVT[e.type] || ["Rendez-vous", "calendar"], d = jourDe(e);
    const quand = e.precision === "mois" ? `<span class="m">${d.toLocaleDateString("fr-FR", { month: "short", timeZone: "UTC" }).replace(".", "")}</span><span class="j" style="font-size:22px;margin-top:8px">mois</span><span class="js">date à préciser</span>`
      : `<span class="m">${d.toLocaleDateString("fr-FR", { month: "short", timeZone: "UTC" }).replace(".", "")}</span><span class="j">${d.getUTCDate()}</span><span class="js">${e.precision === "avant" ? "au plus tard" : d.toLocaleDateString("fr-FR", { weekday: "long", timeZone: "UTC" })}</span>`;
    const h = heure(e);
    const pratique = Array.isArray(e.pratique) && e.pratique.length ? `<dl class="pratique">${e.pratique.map((p) => `<dt style="font-weight:700">${N.esc(p.t)}</dt><dd style="margin:0;color:var(--corps)">${N.esc(p.v)}</dd>`).join("")}</dl>` : "";
    return `<article class="evt" id="${N.esc(e.id)}"><div class="quand">${quand}</div><div class="carte">
      <div class="meta"><span class="type-evt" style="color:${f.encre}">${N.ico(t[1], 15, f.encre)}${t[0]}</span>${N.chipFam(e.family, 13, 20)}<span style="margin-left:auto">${N.etoiles(e.importance, 14)}</span></div>
      <h3>${N.esc(e.title)}</h3>
      ${e.previous_date ? `<span class="report">${N.ico("info", 15)}Reporté : prévu au départ le ${N.dateLongue(e.previous_date)}</span>` : ""}
      ${e.prevu ? `<p>${N.esc(e.prevu)}</p>` : ""}
      ${e.pourquoi ? `<p><strong style="color:var(--texte)">Pourquoi c’est important :</strong> ${N.esc(e.pourquoi)}</p>` : ""}
      ${pratique}
      <div class="meta" style="font-size:14px">${h ? `<span>${N.ico("clock", 15)} ${h} (heure de Paris)</span>` : ""}${e.lieu ? `<span>${N.ico("pin", 15)} ${N.esc(e.lieu)}</span>` : ""}${N.url(e.source_url) ? `<a href="${N.esc(N.url(e.source_url))}" target="_blank" rel="noopener">Source : ${N.esc(e.source_name || "voir")}</a>` : ""}</div>
      <div class="actions"><button type="button" class="btn" data-ics="${N.esc(e.id)}">${N.ico("calendar", 16)}Ajouter à mon agenda</button>
      ${N.url(e.lien_direct) ? `<a class="btn" href="${N.esc(N.url(e.lien_direct))}" target="_blank" rel="noopener">${N.ico("eye", 16)}${N.esc(e.lien_direct_nom || "Suivre en direct")}</a>` : ""}
      <a class="btn" href="app.html?s=agenda">${N.ico("bell", 16)}Me prévenir le jour J</a></div></div></article>`;
  }

  function cote() {
    const ciel = evts.find((e) => e.type === "ciel" && (jourDe(e) - Date.now()) / 864e5 < 10);
    $("cote").innerHTML = (ciel ? `<section class="ciel"><span style="font-size:12.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#B3AAFF">Dans le ciel bientôt</span>
      <h2>${N.esc(ciel.title.replace(/^Ciel\s*:\s*/i, ""))}</h2><p>${N.dateLongue(ciel.event_date).replace(/ \d{4}$/, "")}. ${N.esc(ciel.prevu || "")}</p>
      <a class="btn" style="background:#fff;color:#16141F;border:0;align-self:flex-start" href="#${ciel.id}">${N.ico("eye", 17)}Comment l’observer</a></section>` : "") +
      `<section class="carte"><h2>Tout l’agenda dans votre calendrier</h2><p>Téléchargez les ${evts.length} rendez-vous d’un coup et ouvrez le fichier : ils s’ajoutent à Google Agenda, Apple Calendrier ou Outlook.</p>
      <button type="button" class="btn plein" data-ics="tout">${N.ico("calendar", 17)}Télécharger l’agenda</button>
      <p style="font-size:13.5px;color:var(--discret)">Pour être prévenu des reports, installez l’appli : elle met les dates à jour toute seule.</p></section>`;
  }

  function liste() {
    const types = [...new Set(evts.map((e) => e.type))].sort((a, b) => evts.filter((e) => e.type === b).length - evts.filter((e) => e.type === a).length);
    $("types").innerHTML = `<button type="button" class="puce" data-type="" aria-pressed="${!type}">Tout</button>` +
      types.map((t) => `<button type="button" class="puce" data-type="${t}" aria-pressed="${type === t}">${N.ico((N.EVT[t] || ["", "calendar"])[1], 17)}${PL[t] || t}</button>`).join("");
    document.querySelectorAll("#choix-fil button").forEach((b) => b.setAttribute("aria-selected", b.dataset.fil === fil));
    const l = evts.filter((e) => (!type || e.type === type) && (!fil || e.feed === fil));
    let html = "", cle = "";
    for (const e of l.slice(0, montrer)) {
      const k = jourDe(e).toLocaleDateString("fr-FR", { month: "long", year: "numeric", timeZone: "UTC" });
      if (k !== cle) { cle = k; html += `<h2 class="mois">${k.charAt(0).toUpperCase() + k.slice(1)}</h2>`; }
      html += evenement(e);
    }
    if (l.length > montrer) html += `<button type="button" class="btn grand" id="plus" style="align-self:center;margin-top:8px">Voir les ${l.length - montrer} rendez-vous suivants ${N.ico("chevdown", 18)}</button>`;
    $("liste").innerHTML = html || `<div class="vide">${N.ico("calendar", 22)}<span>Aucun rendez-vous de ce type pour l’instant.</span></div>`;
    const p = $("plus"); if (p) p.addEventListener("click", () => { montrer += 20; liste(); });
  }

  $("types").addEventListener("click", (ev) => { const b = ev.target.closest("[data-type]"); if (b) { type = b.dataset.type; montrer = 15; liste(); } });
  document.querySelectorAll("#choix-fil button").forEach((b) => b.addEventListener("click", () => { fil = b.dataset.fil; montrer = 15; liste(); }));
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-ics]"); if (!b) return;
    ics(b.dataset.ics === "tout" ? evts : evts.filter((e) => e.id === b.dataset.ics));
  });
  if (location.hash) { const i = evts.findIndex((e) => e.id === location.hash.slice(1)); if (i >= montrer) montrer = i + 5; }
  liste(); cote();
  if (location.hash) { const c = document.getElementById(location.hash.slice(1)); if (c) { c.scrollIntoView({ block: "center" }); c.classList.add("eclaire"); } }
})(window.NOVA);
