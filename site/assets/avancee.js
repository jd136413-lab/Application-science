/* Fiche d'une avancée (maquette S3). Adresse partagée par l'appli : avancee.html?id=… */
"use strict";
/* Les « mots à connaître » d'une fiche lue servent au jeu « Mots en vrac » de la page Jouer (même mémoire que l'appli,
   voir MotAppris dans app/lib/etat.dart). Ils restent dans ce navigateur, sans compte. */
function retenirMots(a) {
  const CLE = "flutter.vocabulaire";
  try {
    const brut = localStorage.getItem(CLE);
    const liste = brut ? JSON.parse(JSON.parse(brut)) : [];
    if (!Array.isArray(liste)) return;
    const connus = new Set(liste.map((v) => String(v.mot).toLowerCase()));
    let ajout = false;
    for (const m of Array.isArray(a.mots) ? a.mots : []) {
      if (!m || !m.mot || !m.definition || connus.has(m.mot.toLowerCase())) continue;
      connus.add(m.mot.toLowerCase());
      liste.push({ mot: m.mot, def: m.definition, id: a.id, titre: a.title, famille: a.family, appris: new Date().toISOString(), statut: "nouveau" });
      ajout = true;
    }
    if (ajout) localStorage.setItem(CLE, JSON.stringify(JSON.stringify(liste.slice(-2000))));
  } catch (e) {}
}

(async function (N) {
  const $ = (id) => document.getElementById(id);
  const id = N.param("id");
  N.monter("");
  const NOTE = ["", "Un résultat utile mais très spécialisé, ou une étape modeste.", "Un progrès réel dans son domaine, à suivre.",
    "Une avancée solide et notable dans son domaine.", "Une avancée majeure : une première mondiale qui peut toucher beaucoup de monde.",
    "Une rupture exceptionnelle, comme il y en a quelques-unes par an au plus."];
  const NIVEAU = { v: "le niveau de preuve le plus solide", j: "étape intermédiaire", b: "observation ou annonce, à confirmer" };

  if (!id) { N.erreur($("fiche"), `Cette adresse ne mène à aucune fiche. <a href="./">Retour à l’accueil</a>`); return; }
  let a;
  try { [a] = await N.api("advances", { select: "*", id: "eq." + id }); } catch (e) { N.erreur($("fiche")); return; }
  if (!a) { N.erreur($("fiche"), `Cette avancée n’existe plus. <a href="./">Voir les avancées du jour</a>`); return; }

  const tech = a.feed === "tech", fil = tech ? "tech" : "science";
  const src = N.url(a.source_url);
  N.monter(fil);
  document.title = a.title + " · NovaSTEM";
  document.querySelector('meta[name="description"]').setAttribute("content", N.resumeCourt(a, 160));
  const f = N.fam(a.family);
  retenirMots(a);
  const mots = Array.isArray(a.mots) ? a.mots.filter((m) => m && m.mot) : [];
  // Les mots à connaître sont soulignés là où ils apparaissent (comme dans l'appli)
  // (une seule fois par mot et par paragraphe, sans jamais toucher au HTML)
  const reMots = mots.length ? new RegExp(`(?<![\\p{L}])(?:${mots.map((m) => N.echapRe(m.mot)).join("|")})\\p{L}*`, "giu") : null;
  const souligner = (t) => {
    if (!reMots) return N.esc(t);
    const vus = new Set();
    return N.marquer(t, reMots, (x, m) => {
      const def = mots.find((d) => m[0].toLowerCase().startsWith(d.mot.toLowerCase()));
      if (!def || vus.has(def.mot)) return x;
      vus.add(def.mot);
      return `<span class="souligne" style="text-decoration-color:${f.tuile}" title="${N.esc(def.definition)}">${x}</span>`;
    });
  };

  // ---- article
  let corps = "", texte = "";
  const blocs = Array.isArray(a.blocs) ? a.blocs : [];
  if (blocs.length) {
    for (const b of blocs) {
      if (b.cle === "chapo" && b.texte) { corps += `<p class="chapo">${souligner(b.texte)}</p>`; texte += b.texte; }
      else if (b.cle === "en_chiffres" && Array.isArray(b.items) && b.items.length) {
        corps += `<section style="display:flex;flex-direction:column;gap:14px"><h2 class="mini-titre">En chiffres</h2><div class="chiffres">${b.items.filter((c) => c.valeur).map((c) =>
          `<div class="carte"><span class="v" style="color:${N.encre(a.family)}">${N.esc(c.valeur)}</span><span class="s">${N.esc(c.sens || "")}</span></div>`).join("")}</div></section>`;
      } else if (Array.isArray(b.puces) && b.puces.length) {
        corps += `<section style="display:flex;flex-direction:column;gap:10px"><h2>${N.esc(b.question || (N.LIBELLES[b.cle] || ["Ce qu’on ne sait pas encore"])[0])}</h2><ul>${b.puces.map((p) => `<li>${N.esc(p)}</li>`).join("")}</ul></section>`;
      } else if (b.texte) {
        const q = b.question || (N.LIBELLES[b.cle] || ["", ""])[tech ? 1 : 0];
        corps += `<section style="display:flex;flex-direction:column;gap:10px">${q ? `<h2>${N.esc(q)}</h2>` : ""}<p>${souligner(b.texte)}</p></section>`;
        texte += b.texte;
      }
    }
  } else {
    corps += `<p class="chapo">${souligner(a.summary || "")}</p>`;
    texte = a.summary || "";
    for (const [t, v] of [["Avant", a.avant], [tech ? "La nouveauté" : "La découverte", a.decouverte], ["Et après ?", a.apres]])
      if (v) { corps += `<section style="display:flex;flex-direction:column;gap:10px"><h2>${t}</h2><p>${souligner(v)}</p></section>`; texte += v; }
  }
  if (N.url(a.video_url)) corps += `<a class="carte" href="${N.esc(N.url(a.video_url))}" target="_blank" rel="noopener" style="padding:18px 20px;flex-direction:row;gap:14px;align-items:center">${N.ico("eye", 24)}<span style="display:flex;flex-direction:column"><b>Voir la vidéo du sujet</b><span style="color:var(--discret);font-size:14px">${N.esc(a.video_titre || "")}</span></span></a>`;
  corps += `<div class="mention">${N.ico("info", 20)}<span>Ce résumé a été écrit par une IA à partir de l’article de <strong>${N.esc(a.source_name || "la source")}</strong>, puis relu automatiquement. En cas de doute, l’article source fait foi. Une erreur ? <a href="contact.html?sujet=${encodeURIComponent("Erreur : " + a.title)}">Signalez-la</a>.</span></div>`;
  const minutes = Math.max(1, Math.round(texte.split(/\s+/).length / 200));

  // ---- colonne
  const niv = (N.TYPES[a.type_etude] || [0, "b"])[1];
  const autres = (Array.isArray(a.autres_sources) ? a.autres_sources : []).filter((s) => s && s.nom && N.url(s.url));
  const source = `<section class="carte"><h2>${N.ico("doc", 20)}La source</h2><p>Article publié par <strong>${N.esc(a.source_name || "")}</strong>.</p>
    <a class="btn plein" href="${N.esc(src)}" target="_blank" rel="noopener">Lire l’article source ${N.ico("external", 17)}</a>
    ${autres.length ? `<p style="margin-top:4px"><b>En parlent aussi :</b></p>${autres.map((s) => `<a href="${N.esc(N.url(s.url))}" target="_blank" rel="noopener" style="font-size:14.5px">${N.esc(s.nom)}${s.langue && s.langue !== "fr" ? ` (${N.esc(s.langue)})` : ""}</a>`).join("")}` : ""}</section>`;
  const note = `<section class="carte"><h2>La note NovaSTEM</h2><div style="display:flex;align-items:center;gap:10px">${N.etoiles(a.importance, 22, false)}<span style="font:800 20px var(--titres)">${N.MOTS[a.importance]}</span></div>
    <p>${NOTE[a.importance] || ""}</p>${a.type_etude ? `<div class="meta">${N.badge(a.type_etude)}<span>${NIVEAU[niv]}</span></div>` : ""}<a href="methode.html" style="font-size:14px;font-weight:700">Comment on note les avancées</a></section>`;
  const motsCarte = mots.length ? `<section class="carte"><h2>${N.ico("sparkles", 20)}${mots.length > 1 ? "Les mots à connaître" : "Mot à connaître"}</h2>${mots.map((m) => `<div class="mot"><b>${N.esc(m.mot)}</b><span>${N.esc(m.definition)}</span></div>`).join("")}</section>` : "";
  const partage = `<section class="carte"><h2>${N.ico("share", 20)}Partager</h2><div style="display:flex;gap:8px;flex-wrap:wrap">
    <button type="button" class="btn" data-copier>${N.ico("link", 16)}Copier le lien</button>${navigator.share ? `<button type="button" class="btn" data-partager>${N.ico("share", 16)}Partager</button>` : ""}
    <a class="btn" href="mailto:?subject=${encodeURIComponent(a.title)}&body=${encodeURIComponent(location.href)}">${N.ico("doc", 16)}E-mail</a></div></section>`;
  const promo = `<section class="promo"><div style="display:flex;flex-direction:column;gap:8px;flex:1"><span class="t">Recevez les avancées de ${N.esc(f.nom)}</span>
    <span class="d">Une notification par jour, rien que vos domaines. Appli gratuite, Android.</span><a href="app.html?s=fiche">Installer NovaSTEM</a></div>${N.qr(96)}</section>`;

  const img = N.url(a.image_url) ? `<figure class="fiche-img" style="margin:0"><img src="${N.esc(N.url(a.image_url))}" alt="">${N.credit(a)}</figure>` : "";
  $("fiche").outerHTML = `<header class="fiche-tete">
    <nav class="ariane" aria-label="Fil d’Ariane"><a href="./">Accueil</a> › <a href="avancees.html?fil=${fil}">${tech ? "Technologies" : "Sciences"}</a> › <a href="domaine.html?d=${a.family}">${N.esc(f.nom)}</a></nav>
    <div class="meta">${N.chipFam(a.family, 15, 28)}${N.badge(a.type_etude)}</div>
    <h1>${N.esc(a.title)}</h1>
    <div class="meta" style="font-size:15px">${N.etoiles(a.importance, 18)}<span>·</span><span>${N.esc(a.source_name || "")}</span><span>·</span><span>${N.dateLongue(a.published_at)}</span><span>·</span><span>Lecture : ${minutes} min</span></div>
    <div style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn plein" href="${N.esc(src)}" target="_blank" rel="noopener">${N.ico("external", 17)}Lire l’article source</a>
    <button type="button" class="btn" data-fav="${N.esc(a.id)}" aria-pressed="${N.estFavori(a.id)}">${N.ico("bookmark", 17)}Favori</button>
    <button type="button" class="btn" data-copier>${N.ico("share", 17)}Partager</button></div></header>
    ${img}
    <div class="deux-col" style="gap:56px"><article class="article">${corps}</article>
    <aside class="cote" style="margin-left:auto">${source}${note}${motsCarte}${partage}${promo}</aside></div>`;

  // Barre du bas sur téléphone
  const barre = $("barre-source");
  barre.hidden = false;
  barre.innerHTML = `<a class="btn plein" href="${N.esc(src)}" target="_blank" rel="noopener">Lire l’article source ${N.ico("external", 16)}</a>
    <button type="button" class="favori" style="width:50px;height:50px;border-radius:25px" data-fav="${N.esc(a.id)}" aria-pressed="${N.estFavori(a.id)}" aria-label="Favori">${N.ico("bookmark", 20)}</button>
    <button type="button" class="favori" style="width:50px;height:50px;border-radius:25px" data-copier aria-label="Partager">${N.ico("share", 20)}</button>`;

  document.addEventListener("click", async (ev) => {
    if (ev.target.closest("[data-partager]") || (ev.target.closest("[data-copier]") && navigator.share && matchMedia("(pointer:coarse)").matches)) {
      try { await navigator.share({ title: a.title, text: a.title + " (NovaSTEM)", url: location.href }); } catch (e) {}
      return;
    }
    const c = ev.target.closest("[data-copier]");
    if (c) {
      try { await navigator.clipboard.writeText(location.href); const t = c.innerHTML; c.innerHTML = `${N.ico("check", 16)}Lien copié`; setTimeout(() => (c.innerHTML = t), 1800); } catch (e) {}
    }
  });

  // À lire aussi : même domaine, sinon même fil
  try {
    let l = await N.api("advances", { select: N.COLS, family: "eq." + a.family, id: "neq." + a.id, order: "published_at.desc", limit: "3" });
    if (l.length < 3) l = l.concat(await N.api("advances", { select: N.COLS, feed: "eq." + a.feed, id: "neq." + a.id, family: "neq." + a.family, order: "importance.desc,published_at.desc", limit: String(3 - l.length) }));
    if (l.length) {
      $("a-lire").style.display = "";
      $("a-lire").innerHTML = N.secTitre("À lire aussi", `D’autres avancées en ${N.esc(f.nom)}`, "Tout le domaine", `domaine.html?d=${a.family}`) +
        `<div class="grille" style="align-items:start">${l.map((x) => N.carte(x)).join("")}</div>`;
    }
  } catch (e) {}
})(window.NOVA);
