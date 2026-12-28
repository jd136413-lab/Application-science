/* Page de l'appli (maquette S8). C'est l'adresse des vidéos : app.html?s=tiktok&v=nom-video&l=en
   - Android : ouvre directement l'application Google Play (même depuis TikTok, Instagram, YouTube)
   - iPhone : propose le site
   - ordinateur : lien Google Play + QR code
   - une statistique anonyme « page_app » (réseau|vidéo|appareil), une fois par session */
"use strict";
(function (N) {
  const $ = (id) => document.getElementById(id);
  const q = new URLSearchParams(location.search);
  const propre = (x, n) => (x || "").toLowerCase().replace(/[^a-z0-9_-]/g, "").slice(0, n);
  const reseau = propre(q.get("s") || q.get("utm_source"), 30) || N.ORIGINE || "direct";
  const video = propre(q.get("v") || q.get("utm_campaign"), 60);
  const anglais = N.EN;   // ?l=en ou langue du navigateur (nova.js)
  N.monter("");

  const FR = {
    raisons: [["bell", "Rien que tes domaines", "Choisis Espace, Santé, IA… et reçois une notification le matin ou le soir, pas plus."],
      ["star", "L’essentiel d’abord", "Chaque avancée notée de 1 à 5 étoiles : trie par importance et ne garde que ce qui compte."],
      ["bookmark", "Favoris et lecture hors ligne", "Garde une fiche pour la relire dans le métro, même sans réseau."],
      ["sparkles", "Votre carnet de vocabulaire", "Les mots difficiles sont expliqués, puis rangés dans un carnet pour réviser."],
      ["calendar", "Les rendez-vous à ne pas rater", "Lancements, éclipses, votes : l’appli te prévient le jour J."],
      ["gamepad", "Jeux du jour et cartes", "De petits jeux de science chaque jour, puis des pochettes gratuites : un million de cartes d’animaux, de molécules, d’étoiles et de savants, tous réels."],
      ["link", "Toujours la source", "Chaque fiche renvoie vers l’étude ou l’annonce d’origine, et un bouton permet de signaler une erreur."],
      ["shield", "Gratuite et sans compte", "Pas d’inscription, pas d’e-mail demandé. Tes réglages restent sur ton téléphone."]],
    faq: [["Et sur iPhone ?", "L’appli n’existe pas encore sur l’App Store. En attendant, ce site fonctionne très bien sur iPhone : dans Safari, touche Partager puis « Sur l’écran d’accueil » pour l’ouvrir comme une appli."],
      ["Combien ça coûte ?", "Rien. NovaSTEM est gratuite, financée par une petite bannière publicitaire. Aucun compte n’est nécessaire."],
      ["Quelles données sont collectées ?", "Aucune donnée personnelle : seulement des statistiques anonymes (par exemple le nombre de fiches lues). Tout est détaillé dans la <a href=\"confidentialite.html\">politique de confidentialité</a>."],
      ["En quelles langues ?", "Les fiches sont écrites en français et traduites en anglais. L’interface existe en 20 langues."]],
  };
  const EN = {
    sous: "Science & tech · free", titre: "The biggest discoveries, in 30 seconds.",
    chapo: "Every day, the essentials of science and tech, clearly summarised, rated from 1 to 5 stars and linked to the source.",
    scan: "On a computer?<br>Scan with your<br>Android phone", secours: "Google Play doesn’t open? Tap here",
    ios: "On iPhone: not on the App Store yet. Use the website and add it to your Home Screen.", web: "Open the website", essai: "Or try it in your browser",
    pourquoi: "Why install it", faqt: "Questions", pret: "Ready to try?", pret2: "30 seconds to install, no account needed.",
    raisons: [["bell", "Only your topics", "Pick Space, Health, AI… and get one notification in the morning or evening, no more."],
      ["star", "What matters first", "Every breakthrough rated from 1 to 5 stars: sort by importance and keep what counts."],
      ["bookmark", "Favourites, offline", "Save a story to read later on the train, even without signal."],
      ["sparkles", "Your vocabulary notebook", "Hard words are explained, then saved in a notebook to review."],
      ["calendar", "Dates not to miss", "Launches, eclipses, votes: the app reminds you on the day."],
      ["gamepad", "Daily games and cards", "Quick science games every day, then free packs to open: a million cards of real animals, molecules, stars and scientists."],
      ["link", "Always the source", "Every story links to the original study or announcement, and a button lets you report an error."],
      ["shield", "Free, no account", "No sign-up, no email. Your settings stay on your phone."]],
    faq: [["What about iPhone?", "The app is not on the App Store yet. Meanwhile, the website works well on iPhone: in Safari, tap Share then “Add to Home Screen”."],
      ["How much does it cost?", "Nothing. NovaSTEM is free, funded by a small ad banner. No account needed."],
      ["What data is collected?", "No personal data: only anonymous statistics (for example how many stories are read). See the <a href=\"privacy.html\">privacy policy</a>."],
      ["Which languages?", "Stories are written in French and translated into English. The app interface is available in 20 languages."]],
  };
  const T = anglais ? EN : FR;
  if (anglais) {
    document.documentElement.lang = "en";
    document.title = "NovaSTEM: science & tech in 30 seconds";
    document.querySelectorAll("[data-t]").forEach((el) => { if (typeof EN[el.dataset.t] === "string") el.innerHTML = EN[el.dataset.t]; });
  }
  if (anglais) document.querySelectorAll(".captures img").forEach((i) => { i.src = i.getAttribute("src").replace("/fr_", "/en_"); });
  $("raisons").innerHTML = T.raisons.map(([i, t, d]) => `<div class="carte"><span class="rond">${N.ico(i, 23)}</span><h3>${t}</h3><p>${d}</p></div>`).join("");
  $("faq").innerHTML = T.faq.map(([qq, r], k) => `<details class="faq" ${k === 0 ? "open" : ""}><summary>${qq}${N.ico("chevdown", 20)}</summary><p>${r}</p></details>`).join("");

  // Lien Google Play avec l'origine : voir N.lienPlay (nova.js)
  const web = N.lienPlay(reseau, video, true), lien = N.lienPlay(reseau, video), android = N.ANDROID, ios = N.IOS;
  for (const [z, clair] of [["zone-play", true], ["zone-play2", false]]) {
    $(z).innerHTML = N.badgePlay(clair, lien);
    const a = $(z).querySelector("a");
    if (!android) { a.target = "_blank"; a.rel = "noopener"; }
    if (android) a.addEventListener("click", () => setTimeout(() => ($("secours").hidden = false), 1500));
  }
  $("l-secours").href = web;
  $("zone-qr").innerHTML = N.qr(108);
  if (android) { $("pc").hidden = true; $("pc").style.display = "none"; $("ios").hidden = true; }
  else if (ios) { $("pc").style.display = "none"; $("b-web").hidden = false; }
  else { $("ios").hidden = false; $("b-web").hidden = false; $("b-web").textContent = anglais ? EN.essai : "Ou essaie dans ton navigateur"; }
  if (anglais) $("b-web").href = "en/";

  // Statistique anonyme : une visite, avec seulement « réseau|vidéo|appareil » (pas d'identifiant)
  try {
    const C = window.NOVA_CONF || {};
    if (C.url && C.url.indexOf("__") !== 0 && !sessionStorage.getItem("novastem_page_app")) {
      sessionStorage.setItem("novastem_page_app", "1");
      fetch(C.url + "/rest/v1/stats", {
        method: "POST", keepalive: true,
        headers: { apikey: C.cle, Authorization: "Bearer " + C.cle, "Content-Type": "application/json", Prefer: "return=minimal" },
        body: JSON.stringify({ evenement: "page_app", valeur: (reseau + (video ? "|" + video : "") + (android ? "|android" : ios ? "|ios" : "|pc")).slice(0, 200) }),
      }).catch(() => {});
    }
  } catch (e) {}
})(window.NOVA);
