/* Accueil du site (maquette S1). */
"use strict";
const lire = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
(async function (N) {
  const L = N.L;
  N.monter("accueil");
  const $ = (id) => document.getElementById(id);
  // Sur Android, un visiteur de Product Hunt arrive directement sur la fiche Google Play, une seule fois par
  // visite : « retour » le ramène à Product Hunt, et s'il revient sur le site, il le voit normalement, avec le bandeau.
  if (N.ORIGINE === "producthunt" && N.ANDROID) {
    try {
      if (!sessionStorage.getItem("nova_play_ouvert")) { sessionStorage.setItem("nova_play_ouvert", "1"); location.href = N.lienPlay("producthunt", "", true); }
    } catch (e) {}
  }
  // Bandeau de l'appli, pour tous les visiteurs (28/12/2026) : bouton Google Play, QR code sur ordinateur
  $("contenu").insertAdjacentHTML("afterbegin", `<section class="accueil-appli" aria-label="${L("L’appli NovaSTEM", "The NovaSTEM app")}">
    <div class="txt"><h2>${N.IOS ? L("NovaSTEM sur ton iPhone", "NovaSTEM on your iPhone") : L("NovaSTEM dans ta poche, gratuitement", "Get NovaSTEM free on your phone")}</h2><p>${N.IOS
      ? L("L’appli est sur Android. Sur iPhone, tout se lit ici : touche Partager, puis « Sur l’écran d’accueil ».", "The app is on Android. On iPhone, read everything right here: tap Share, then “Add to Home Screen”.")
      : L("L’appli Android, avec les notifications, les jeux du jour et les cartes à collectionner. Sans compte.", "The Android app, with notifications, daily games and collectible cards. No account.")}</p></div>
    ${N.IOS ? "" : N.badgePlay(true, N.lienPlay(N.ORIGINE || "site")) + `<div class="scan">${N.qr(104)}<span>${L("Sur ordinateur ?<br>Scanne avec ton<br>téléphone Android", "On a computer?<br>Scan with your<br>Android phone")}</span></div>`}</section>`);
  const lienAppli = document.querySelector(".accueil-appli .badge-play");
  if (lienAppli && !N.ANDROID) { lienAppli.target = "_blank"; lienAppli.rel = "noopener"; }
  let fil = N.param("fil") === "tech" ? "tech" : (lire("nova_fil") === "tech" ? "tech" : "science");

  $("date-jour").textContent = new Date().toLocaleDateString(N.LOC, { weekday: "long", day: "numeric", month: "long", year: "numeric" }).replace(/^./, (c) => c.toUpperCase());

  function visuelDomaine(a) {
    const f = N.fam(a.family), fonce = f.fg !== "#fff";
    return `<div class="visuel" style="background:${f.tuile}" aria-hidden="true">
      <span class="anneau" style="right:-60px;top:-80px;width:420px;height:420px"></span><span class="anneau" style="right:20px;top:0;width:260px;height:260px"></span>
      <span class="etiquette" style="color:${f.encre}">${L("À la une", "Top story")} · ${N.joursDepuis(a.published_at) < 1 ? L("aujourd’hui", "today") : L("cette semaine", "this week")}</span>
      <span class="grande-ico">${N.ico(f.ico, 110, fonce ? "rgba(42,19,0,.85)" : "rgba(255,255,255,.9)", 1.4)}</span></div>`;
  }
  function une(a) {
    const visuel = N.url(a.image_url)
      ? `<div class="visuel"><img src="${N.esc(N.url(a.image_url))}" alt="">${N.credit(a)}<span class="etiquette" style="color:${N.fam(a.family).encre}">${L("À la une", "Top story")}</span></div>`
      : visuelDomaine(a);
    return `<a class="une" href="${N.lienFiche(a)}">${visuel}<div class="corps"><div class="meta">${N.chipFam(a.family, 14.5, 24)}${N.badge(a.type_etude)}</div>
      <h1>${N.esc(a.title)}</h1><p>${N.esc(N.resumeCourt(a, 320))}</p>
      <div class="intro">${N.meta(a, 14.5)}<span class="btn plein">${N.ico("arrow", 17)}${L("Lire la fiche", "Read the story")}</span></div></div></a>`;
  }

  async function charger() {
    try { localStorage.setItem("nova_fil", fil); } catch (e) {}
    $("ico-cloche").innerHTML = N.ico("bell", 22, "#F2F1F6"); $("ico-favori").innerHTML = N.ico("bookmark", 22, "#F2F1F6"); $("ico-mots").innerHTML = N.ico("sparkles", 22, "#F2F1F6");
  $("zone-play").insertAdjacentHTML("afterbegin", N.badgePlay(true));
  document.querySelectorAll("#choix-fil button").forEach((b) => b.setAttribute("aria-selected", b.dataset.fil === fil));
    let liste;
    try {
      const depuis = new Date(Date.now() - 40 * 864e5).toISOString().slice(0, 10);
      liste = await N.api("advances", { select: N.COLS, feed: "eq." + fil, published_at: "gte." + depuis, order: "published_at.desc,created_at.desc", limit: "1000" });
    } catch (e) { N.erreur($("zone-une")); return; }
    if (!liste.length) { N.erreur($("zone-une"), L("Aucune avancée pour le moment.", "No stories yet.")); return; }
    const semaine = liste.filter((a) => N.joursDepuis(a.published_at) <= 7);
    const parImportance = (l) => [...l].sort((x, y) => y.importance - x.importance || y.published_at.localeCompare(x.published_at));
    // À la une : la plus importante des 3 derniers jours (sinon de la semaine)
    const recents3 = liste.filter((a) => N.joursDepuis(a.published_at) <= 3);
    const laUne = parImportance(recents3.length ? recents3 : semaine.length ? semaine : liste)[0];
    const autres = liste.filter((a) => a.id !== laUne.id);
    $("zone-une").innerHTML = une(laUne) + `<aside class="recentes"><div style="display:flex;flex-direction:column;gap:2px;padding-bottom:12px"><h2>${L("Les plus récentes", "Latest")}</h2>
      <span style="font-size:13.5px;color:var(--discret)">${L("Nouvelles avancées chaque jour vers 8 h 30 et 18 h 30", "New stories every day, morning and evening")}</span></div>
      ${autres.slice(0, 5).map(N.ligne).join("")}<a class="btn" style="margin-top:12px;border:0;background:var(--fond)" href="avancees.html?fil=${fil}&periode=jour">${L("Toutes les avancées du jour", "All of today’s stories")} ${N.ico("arrow", 16)}</a></aside>`;
    // Top de la semaine
    const top = parImportance(semaine).slice(0, 5);
    $("zone-top").innerHTML = top.map((a, k) => `<a class="carte" href="${N.lienFiche(a)}"><div class="haut"><span class="rang" style="color:${N.fam(a.family).tuile}">${k + 1}</span>${N.tuile(a.family, 30)}</div>
      <h3>${N.esc(a.title)}</h3><div class="bas">${N.etoiles(a.importance, 14)}</div></a>`).join("");
    // Nouveau cette semaine : celle avec la plus belle image en grand, puis les suivantes
    const deja = new Set([laUne.id]);
    const nouv = semaine.filter((a) => !deja.has(a.id));
    const avecImg = nouv.find((a) => N.url(a.image_url));
    const reste = nouv.filter((a) => a !== avecImg).slice(0, avecImg ? 4 : 6);
    $("nb-semaine").textContent = L(`${semaine.length} avancée${N.s(semaine.length)} ces 7 derniers jours, de la plus récente à la plus ancienne`, `${semaine.length} ${semaine.length > 1 ? "stories" : "story"} in the last 7 days, newest first`);
    $("zone-nouveau").innerHTML = (avecImg ? `<div class="span2">${N.carteLarge(avecImg)}</div>` : "") + reste.map((a) => N.carte(a)).join("");
    $("lien-nouveau").href = `avancees.html?fil=${fil}&periode=semaine`;
    $("lien-top").href = `avancees.html?fil=${fil}&periode=semaine&tri=important`;
    // Domaines
    const mois = liste.filter((a) => N.joursDepuis(a.published_at) <= 31);
    $("zone-doms").innerHTML = N.FILS[fil].map((f) => {
      const l = mois.filter((a) => a.family === f);
      const d = N.fam(f);
      return `<a class="carte" href="domaine.html?d=${f}">${N.tuile(f, 52, 16)}<div style="display:flex;flex-direction:column;gap:6px;min-width:0">
        <div style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap"><span class="nom" style="color:${N.encre(f)}">${N.esc(d.nom)}</span><span style="font-size:13.5px;color:var(--discret)">${l.length} ${L("ce mois-ci", "this month")}</span></div>
        <span style="font-size:14.5px;line-height:1.4;color:var(--corps)">${l[0] ? L("Dernière : ", "Latest: ") + N.esc(l[0].title) : N.esc(N.DESC[f])}</span></div></a>`;
    }).join("");
  }

  async function aVenir() {
    try {
      const auj = new Date().toISOString().slice(0, 10);
      const evts = await N.api("upcoming_events", { select: "id,title,type,family,importance,event_date,precision", event_date: "gte." + auj, statut: "neq.annule", order: "event_date.asc,importance.desc", limit: "4" });
      $("zone-evts").innerHTML = evts.map((e) => {
        const d = new Date(e.event_date + "T12:00:00Z");
        const m = d.toLocaleDateString(N.LOC, { month: "short", timeZone: "UTC" }).replace(".", "");
        const js = e.precision === "avant" ? L("au plus tard", "at the latest") : e.precision === "mois" ? L("dans le mois", "this month") : d.toLocaleDateString(N.LOC, { weekday: "short", timeZone: "UTC" });
        const t = N.EVT[e.type] || [L("Événement", "Event"), "calendar"];
        return `<a class="carte" href="a-venir.html#${e.id}"><div class="date-bloc"><span class="m" style="color:${N.encre(e.family)}">${m}</span><span class="j">${e.precision === "mois" ? "·" : d.getUTCDate()}</span><span class="js">${js}</span></div>
          <div style="display:flex;flex-direction:column;gap:8px;min-width:0"><span style="font-size:12.5px;font-weight:800;color:${N.encre(e.family)};text-transform:uppercase;letter-spacing:.05em">${t[0]}</span>
          <h3 style="font-size:16.5px;font-weight:700;line-height:1.25">${N.esc(e.title)}</h3>${N.etoiles(e.importance, 13)}</div></a>`;
      }).join("") || `<div class="vide">${L("Aucun rendez-vous annoncé pour le moment.", "No events announced for now.")}</div>`;
    } catch (e) { N.erreur($("zone-evts"), L("Impossible de charger l’agenda pour le moment.", "The calendar can’t be loaded right now.")); }
  }

  document.querySelectorAll("#choix-fil button").forEach((b) => b.addEventListener("click", () => { fil = b.dataset.fil; charger(); }));
  charger();
  aVenir();
})(window.NOVA);
