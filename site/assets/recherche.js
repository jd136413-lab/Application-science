/* Recherche (maquette S6) : recherche.html?q=mot */
"use strict";
(async function (N) {
  const L = N.L;
  const $ = (id) => document.getElementById(id);
  N.monter("");
  $("loupe").innerHTML = N.ico("search", 22);
  const q = (N.param("q") || "").trim();
  $("q").value = q;
  const IDEES = N.EN ? ["Mars", "fusion", "Alzheimer", "climate", "batteries", "James Webb", "AI", "vaccine", "dinosaur", "quantum"] : ["Mars", "fusion", "Alzheimer", "climat", "batteries", "James Webb", "IA", "vaccin", "dinosaure", "quantique"];
  $("idees").innerHTML = `<section class="carte"><h2>${N.ico("sparkles", 20)}${L("Idées de recherche", "Search ideas")}</h2><div class="puces">${IDEES.map((m) => `<a class="puce" href="recherche.html?q=${encodeURIComponent(m)}">${m}</a>`).join("")}</div></section>
    <section class="carte"><h2>${L("Par domaine", "By topic")}</h2>${[...N.FILS.science, ...N.FILS.tech].map((f) => `<a href="domaine.html?d=${f}" style="display:flex;gap:10px;align-items:center;text-decoration:none;color:var(--texte);font-weight:600;font-size:15px">${N.tuile(f, 26, 14)}${N.esc(N.fam(f).nom)}</a>`).join("")}</section>`;
  if (q.length < 2) { $("res").innerHTML = `<p style="margin:0;color:var(--discret)">${L("Tape au moins deux lettres pour chercher dans toutes les avancées et dans l’agenda.", "Type at least two letters to search all stories and the calendar.")}</p>`; return; }
  document.title = L(`« ${q} » · Recherche · NovaSTEM`, `“${q}” · Search · NovaSTEM`);
  $("res").innerHTML = `<div class="squelette" style="height:140px"></div><div class="squelette" style="height:140px"></div>`;

  // Chaque mot doit apparaître dans le titre ou le résumé (accents compris)
  const mots = q.replace(/[(),.*%"\\:]/g, " ").split(/\s+/).filter((m) => m.length > 1).slice(0, 5);
  if (!mots.length) { $("res").innerHTML = `<p style="margin:0;color:var(--discret)">${L("Essaie avec des lettres ou des chiffres.", "Try with letters or numbers.")}</p>`; return; }
  const ou = (cols) => mots.map((m) => `or(${cols.map((c) => `${c}.ilike.*${m}*`).join(",")})`);
  const etA = `(${ou(N.EN ? ["traductions->en->>title", "traductions->en->>summary"] : ["title", "summary"]).join(",")})`, etE = `(${ou(N.EN ? ["traductions->>en"] : ["title", "prevu", "pourquoi"]).join(",")})`;
  let av = [], ev = [];
  try {
    [av, ev] = await Promise.all([
      N.api("advances", { select: N.COLS, and: etA, order: "published_at.desc", limit: "120" }),
      N.api("upcoming_events", { select: "id,title,prevu,type,family,importance,event_date,precision", and: etE, event_date: "gte." + new Date().toISOString().slice(0, 10), order: "event_date.asc", limit: "20" }).catch(() => []),
    ]);
  } catch (e) { N.erreur($("res")); return; }
  const sci = av.filter((a) => a.feed !== "tech"), tech = av.filter((a) => a.feed === "tech");
  const ONG = [["tout", L("Tout", "All"), av.length + ev.length], ["science", L("Sciences", "Science"), sci.length], ["tech", L("Technologies", "Tech"), tech.length], ["agenda", L("À venir", "Coming up"), ev.length]];
  let ong = "tout", tri = "pertinent";
  const reQ = new RegExp(mots.map(N.echapRe).join("|"), "gi");
  const surligne = (t) => N.marquer(t, reQ, (x) => `<mark>${x}</mark>`);
  const score = (a) => mots.filter((m) => a.title.toLowerCase().includes(m.toLowerCase())).length * 3 + a.importance - N.joursDepuis(a.published_at) / 60;
  const evLigne = (e) => `<a class="carte ligne-evt" href="a-venir.html#${e.id}" style="flex-direction:row;gap:14px;padding:16px 18px;align-items:center;text-decoration:none;color:var(--texte)">${N.tuile(e.family, 44)}
    <span style="display:flex;flex-direction:column;gap:4px;min-width:0"><b style="font-size:16.5px;line-height:1.3">${surligne(e.title)}</b><span style="font-size:14px;color:var(--discret);display:inline-flex;gap:6px;align-items:center">${N.ico("calendar", 14)}${e.precision === "avant" ? L("au plus tard le ", "at the latest on ") : ""}${N.dateLongue(e.event_date)}</span></span></a>`;
  function rendu() {
    $("onglets").innerHTML = ONG.map(([k, t, n]) => `<button type="button" role="tab" data-o="${k}" aria-selected="${ong === k}">${t} <span style="color:var(--discret);font-weight:600">${n}</span></button>`).join("");
    const l = (ong === "science" ? sci : ong === "tech" ? tech : ong === "agenda" ? [] : av).slice();
    if (tri === "pertinent") l.sort((x, y) => score(y) - score(x));
    let h = `<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px"><p style="margin:0;font-size:15.5px"><strong>${ONG.find((o) => o[0] === ong)[2]} ${L("résultat", "result")}${N.s(ONG.find((o) => o[0] === ong)[2])}</strong> ${L("pour «", "for “")}${N.EN ? "" : " "}${N.esc(q)}${L(" »", "”")}</p>
      ${ong !== "agenda" && l.length > 1 ? `<div class="seg" id="tri"><button type="button" data-t="pertinent" aria-selected="${tri === "pertinent"}">${L("Pertinence", "Relevance")}</button><button type="button" data-t="recent" aria-selected="${tri === "recent"}">${L("Plus récent", "Newest")}</button></div>` : ""}</div>`;
    if ((ong === "tout" || ong === "agenda") && ev.length) h += `<h2 class="jour">${L("À venir", "Coming up")}</h2>` + ev.map(evLigne).join("") + (ong === "tout" && l.length ? `<h2 class="jour">${L("Avancées", "Stories")}</h2>` : "");
    h += l.map((a) => N.rangee(a, surligne)).join("");
    if (!av.length && !ev.length) h = `<div class="vide">${N.ico("search", 22)}<span>${L(`Aucun résultat pour « ${N.esc(q)} ». Essaie un mot plus court ou plus général, ou une idée ci-contre.`, `No results for “${N.esc(q)}”. Try a shorter or more general word, or one of the ideas on this page.`)}</span></div>`;
    $("res").innerHTML = h;
  }
  $("onglets").addEventListener("click", (e) => { const b = e.target.closest("[data-o]"); if (b) { ong = b.dataset.o; rendu(); } });
  $("res").addEventListener("click", (e) => { const b = e.target.closest("#tri [data-t]"); if (b) { tri = b.dataset.t; rendu(); } });
  rendu();
})(window.NOVA);
