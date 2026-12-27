/* Toutes les avancées, avec période, tri et filtres (maquette S2). L'état est dans l'adresse et sur l'appareil. */
"use strict";
(async function (N) {
  const L = N.L;
  const $ = (id) => document.getElementById(id);
  const P = new URLSearchParams(location.search);
  const etat = {
    fil: P.get("fil") === "tech" ? "tech" : "science",
    periode: ["jour", "semaine", "mois", "annee"].includes(P.get("periode")) ? P.get("periode") : "semaine",
    tri: P.get("tri") === "important" ? "important" : "recent",
    note: 1, preuves: ["v", "j", "b"], exclus: [], montrer: 30,
  };
  try { Object.assign(etat, JSON.parse(localStorage.getItem("nova_filtres_" + etat.fil) || "{}"), { montrer: 30 }); } catch (e) {}
  const propre = () => {
    if (!Array.isArray(etat.exclus)) etat.exclus = [];
    if (!Array.isArray(etat.preuves)) etat.preuves = ["v", "j", "b"];
    etat.note = Math.max(1, Math.min(4, +etat.note || 1));
  };
  propre();
  const JOURS = { jour: 1, semaine: 7, mois: 31, annee: 366 };
  let toutes = [], couvert = 0;
  N.monter(etat.fil);

  function garder() {
    try { localStorage.setItem("nova_filtres_" + etat.fil, JSON.stringify({ note: etat.note, preuves: etat.preuves, exclus: etat.exclus })); } catch (e) {}
    const u = new URL(location.href);
    u.searchParams.set("fil", etat.fil); u.searchParams.set("periode", etat.periode); u.searchParams.set("tri", etat.tri);
    history.replaceState(null, "", u);
  }

  function filtres() {
    const dansPeriode = toutes.filter((a) => N.joursDepuis(a.published_at) <= JOURS[etat.periode]);
    const nb = (f) => dansPeriode.filter((a) => a.family === f).length;
    const doms = N.FILS[etat.fil].map((f) => `<label><input type="checkbox" data-dom="${f}" ${etat.exclus.includes(f) ? "" : "checked"}>${N.tuile(f, 24)}<span>${N.esc(N.fam(f).nom)}</span><span class="nb">${nb(f)}</span></label>`).join("");
    const notes = (N.EN ? ["All ratings", "★★ Notable and up", "★★★ Important and up", "★★★★ Major and up"] : ["Toutes les notes", "★★ Notable et plus", "★★★ Important et plus", "★★★★ Majeur et plus"])
      .map((t, k) => `<label><input type="radio" name="note" value="${k + 1}" ${etat.note === k + 1 ? "checked" : ""}>${t}</label>`).join("");
    const pr = [["v", L("Essai ou étude chez l’humain, en vente", "Clinical trial, human study, on sale"), "#0B6B53"], ["j", L("Animal, cellules, labo, prototype", "Animals, cells, lab, prototype"), "#7A4B00"], ["b", L("Observation, données, annonce", "Observation, data, announcement"), "#1F4FB8"]]
      .map(([k, t, c]) => `<label><input type="checkbox" data-preuve="${k}" ${etat.preuves.includes(k) ? "checked" : ""}><span style="width:12px;height:12px;border-radius:4px;background:${c};flex-shrink:0"></span><span style="line-height:1.3">${t}</span></label>`).join("");
    $("filtres").innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center"><h2 style="font-size:20px;display:flex;gap:8px;align-items:center">${N.ico("filter", 20)}${L("Filtres", "Filters")}</h2>
      <button type="button" id="effacer" style="border:0;background:none;font:700 14px var(--texte-f);color:var(--discret);cursor:pointer;text-decoration:underline">${L("Tout effacer", "Clear all")}</button></div>
      <fieldset><legend>${L("Domaines", "Topics")}</legend><label style="font-weight:700"><input type="checkbox" id="tous" ${etat.exclus.length ? "" : "checked"}>${L("Tous les domaines", "All topics")}</label>${doms}</fieldset>
      <fieldset><legend>${L("Note minimale", "Minimum rating")}</legend><a href="methode.html" style="font-size:13.5px;color:var(--discret);margin:-2px 0 6px">${L("Ce que veulent dire les étoiles", "What the stars mean")}</a>${notes}</fieldset>
      <fieldset style="border:0;padding:0"><legend>${L("Solidité des preuves", "Strength of evidence")}</legend>${pr}</fieldset>
      <p style="margin:0;font-size:13.5px;line-height:1.45;color:var(--discret)">${L("Vos filtres sont gardés sur cet appareil.", "Your filters are saved on this device.")}</p>`;
    $("filtres").querySelectorAll("[data-dom]").forEach((c) => c.addEventListener("change", () => {
      etat.exclus = c.checked ? etat.exclus.filter((x) => x !== c.dataset.dom) : [...etat.exclus, c.dataset.dom]; maj();
    }));
    $("tous").addEventListener("change", (ev) => { etat.exclus = ev.target.checked ? [] : [...N.FILS[etat.fil]]; maj(); });
    $("filtres").querySelectorAll("[name=note]").forEach((r) => r.addEventListener("change", () => { etat.note = +r.value; maj(); }));
    $("filtres").querySelectorAll("[data-preuve]").forEach((c) => c.addEventListener("change", () => {
      etat.preuves = c.checked ? [...etat.preuves, c.dataset.preuve] : etat.preuves.filter((x) => x !== c.dataset.preuve); maj();
    }));
    $("effacer").addEventListener("click", () => { etat.note = 1; etat.preuves = ["v", "j", "b"]; etat.exclus = []; maj(); });
  }

  function liste() {
    const niveau = (a) => (N.TYPES[a.type_etude] || [0, "b"])[1];
    let l = toutes.filter((a) => N.joursDepuis(a.published_at) <= JOURS[etat.periode] && !etat.exclus.includes(a.family) &&
      a.importance >= etat.note && etat.preuves.includes(niveau(a)));
    if (etat.tri === "important") l.sort((x, y) => y.importance - x.importance || y.published_at.localeCompare(x.published_at));
    const total = l.length;
    $("nb-res").innerHTML = `<strong>${total} ${L(`avancée${N.s(total)}`, total === 1 ? "story" : "stories")}</strong> <span style="color:var(--discret)">${total ? L(total > 1 ? "correspondent à tes filtres" : "correspond à tes filtres", total > 1 ? "match your filters" : "matches your filters") : ""}</span>`;
    if (!total) {
      $("liste").innerHTML = `<div class="vide">${N.ico("calendar", 22)}<span>${etat.periode === "jour" ? L("Rien de nouveau depuis hier avec ces filtres. ", "Nothing new since yesterday with these filters. ") : L("Aucune avancée avec ces filtres. ", "No stories match these filters. ")}
        <a href="#" id="elargir">${etat.periode === "jour" ? L("Voir cette semaine", "See this week") : L("Élargir à toute l’année", "Search the whole year")}</a></span></div>`;
      $("elargir").addEventListener("click", (ev) => { ev.preventDefault(); etat.periode = etat.periode === "jour" ? "semaine" : "annee"; JOURS[etat.periode] > couvert ? charger() : maj(); });
      $("plus").style.display = "none";
      return;
    }
    l = l.slice(0, etat.montrer);
    let html = "", cle = "";
    for (const a of l) {
      if (etat.tri === "recent") {
        const k = etat.periode === "annee" ? new Date(a.published_at).toLocaleDateString(N.LOC, { month: "long", year: "numeric", timeZone: "UTC" }) : N.jourTitre(a.published_at);
        if (k !== cle) { cle = k; html += `<h2 class="jour">${k.charAt(0).toUpperCase() + k.slice(1)}</h2>`; }
      }
      html += N.rangee(a);
    }
    $("liste").innerHTML = html;
    $("plus").style.display = total > etat.montrer ? "" : "none";
    $("plus").innerHTML = `${L("Voir", "Show")} ${Math.min(30, total - etat.montrer)} ${L("avancées de plus", "more stories")} ${N.ico("chevdown", 18)}`;
  }

  function maj() {
    garder();
    const nom = etat.fil === "tech" ? L("Technologies", "Tech") : L("Sciences", "Science");
    $("titre-fil").textContent = nom; $("ariane-fil").textContent = nom; document.title = nom + " · NovaSTEM";
    $("desc-fil").textContent = etat.fil === "tech" ? L("Appareils, puces, IA, transports, espace, énergie, jeux vidéo et industrie : les nouveautés expliquées et notées.", "Devices, chips, AI, transport, space, energy, video games and industry: what’s new, explained and rated.")
      : L("Espace, santé, climat, physique, vivant, Terre : toutes les avancées résumées et notées.", "Space, health, climate, physics, living things, Earth: every advance, summarised and rated.");
    document.querySelectorAll("#choix-fil button").forEach((b) => b.setAttribute("aria-selected", b.dataset.fil === etat.fil));
    document.querySelectorAll("#choix-periode button").forEach((b) => b.setAttribute("aria-selected", b.dataset.p === etat.periode));
    document.querySelectorAll("#choix-tri button").forEach((b) => b.setAttribute("aria-selected", b.dataset.t === etat.tri));
    document.querySelectorAll(".nav a").forEach((a) => a.toggleAttribute("aria-current", a.getAttribute("href").endsWith("fil=" + etat.fil)));
    filtres(); liste();
  }

  async function charger() {
    $("liste").innerHTML = `<div class="squelette" style="height:140px"></div><div class="squelette" style="height:140px"></div>`;
    try {
      // On ne charge l'année entière que si on la demande (plus rapide)
      couvert = etat.periode === "annee" ? 366 : 31;
      const depuis = new Date(Date.now() - couvert * 864e5).toISOString();
      toutes = await N.apiTout("advances", { select: N.COLS, feed: "eq." + etat.fil, published_at: "gte." + depuis, order: "published_at.desc,created_at.desc" });
    } catch (e) { N.erreur($("liste")); return; }
    maj();
  }

  document.querySelectorAll("#choix-fil button").forEach((b) => b.addEventListener("click", () => {
    if (b.dataset.fil === etat.fil) return;
    etat.fil = b.dataset.fil; etat.exclus = []; etat.montrer = 30;
    try { Object.assign(etat, JSON.parse(localStorage.getItem("nova_filtres_" + etat.fil) || "{}")); } catch (e) {}
    propre(); charger();
  }));
  document.querySelectorAll("#choix-periode button").forEach((b) => b.addEventListener("click", () => { etat.periode = b.dataset.p; etat.montrer = 30; JOURS[etat.periode] > couvert ? charger() : maj(); }));
  document.querySelectorAll("#choix-tri button").forEach((b) => b.addEventListener("click", () => { etat.tri = b.dataset.t; etat.montrer = 30; maj(); }));
  $("plus").addEventListener("click", () => { etat.montrer += 30; liste(); });
  // Sur téléphone, les filtres se replient derrière un bouton
  const btn = $("btn-filtres");
  if (matchMedia("(max-width: 900px)").matches) {
    btn.style.display = ""; btn.innerHTML = `${N.ico("filter", 18)}${L("Filtres", "Filters")}`;
    $("filtres").setAttribute("hidden-mobile", "");
    btn.addEventListener("click", () => { const o = $("filtres").toggleAttribute("hidden-mobile"); btn.setAttribute("aria-expanded", !o); });
  }
  charger();
})(window.NOVA);
