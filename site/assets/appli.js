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
  const reseau = propre(q.get("s") || q.get("utm_source"), 30) || "direct";
  const video = propre(q.get("v") || q.get("utm_campaign"), 60);
  const anglais = q.get("l") === "en" || (q.get("l") !== "fr" && !/^fr/i.test(navigator.language || ""));
  N.monter("");

  const FR = {
    raisons: [["bell", "Rien que vos domaines", "Choisissez Espace, Santé, IA… et recevez une notification le matin ou le soir, pas plus."],
      ["star", "L’essentiel d’abord", "Chaque avancée notée de 1 à 5 étoiles : triez par importance et ne gardez que ce qui compte."],
      ["bookmark", "Favoris et lecture hors ligne", "Gardez une fiche pour la relire dans le métro, même sans réseau."],
      ["sparkles", "Votre carnet de vocabulaire", "Les mots difficiles sont expliqués, puis rangés dans un carnet pour réviser."],
      ["calendar", "Les rendez-vous à ne pas rater", "Lancements, éclipses, votes : l’appli vous prévient le jour J."],
      ["shield", "Gratuite et sans compte", "Pas d’inscription, pas d’e-mail demandé. Vos réglages restent sur votre téléphone."]],
    faq: [["Et sur iPhone ?", "L’appli n’existe pas encore sur l’App Store. En attendant, ce site fonctionne très bien sur iPhone : dans Safari, touchez Partager puis « Sur l’écran d’accueil » pour l’ouvrir comme une appli."],
      ["Combien ça coûte ?", "Rien. NovaSTEM est gratuite, financée par une petite bannière publicitaire. Aucun compte n’est nécessaire."],
      ["Quelles données sont collectées ?", "Aucune donnée personnelle : seulement des statistiques anonymes (par exemple le nombre de fiches lues). Tout est détaillé dans la <a href=\"confidentialite.html\">politique de confidentialité</a>."],
      ["En quelles langues ?", "Les fiches sont écrites en français et traduites en anglais. L’interface existe en 20 langues."]],
  };
  const EN = {
    sous: "Science & tech · free", titre: "The biggest discoveries, in 30 seconds.",
    chapo: "Every day, the essentials of science and tech, clearly summarised, rated from 1 to 5 stars and linked to the source.",
    scan: "On a computer?<br>Scan with your<br>Android phone", secours: "Google Play doesn’t open? Tap here",
    ios: "On iPhone: not on the App Store yet. Use the website and add it to your Home Screen.", web: "Open the website",
    pourquoi: "Why install it", faqt: "Questions", pret: "Ready to try?", pret2: "30 seconds to install, no account needed.",
    raisons: [["bell", "Only your topics", "Pick Space, Health, AI… and get one notification in the morning or evening, no more."],
      ["star", "What matters first", "Every breakthrough rated from 1 to 5 stars: sort by importance and keep what counts."],
      ["bookmark", "Favourites, offline", "Save a story to read later on the train, even without signal."],
      ["sparkles", "Your vocabulary notebook", "Hard words are explained, then saved in a notebook to review."],
      ["calendar", "Dates not to miss", "Launches, eclipses, votes: the app reminds you on the day."],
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
  $("raisons").innerHTML = T.raisons.map(([i, t, d]) => `<div class="carte"><span class="rond">${N.ico(i, 23)}</span><h3>${t}</h3><p>${d}</p></div>`).join("");
  $("faq").innerHTML = T.faq.map(([qq, r], k) => `<details class="faq" ${k === 0 ? "open" : ""}><summary>${qq}${N.ico("chevdown", 20)}</summary><p>${r}</p></details>`).join("");

  // Lien Google Play avec l'origine (lue par la Play Console, aucune donnée personnelle)
  const ref = "utm_source=" + reseau + "&utm_medium=" + (reseau === "site" || reseau === "fiche" || reseau === "domaine" || reseau === "agenda" ? "site" : "video") + (video ? "&utm_campaign=" + video : "");
  const web = "https://play.google.com/store/apps/details?id=fr.novum.novum&referrer=" + encodeURIComponent(ref);
  const intent = "intent://details?id=fr.novum.novum&referrer=" + encodeURIComponent(ref) +
    "#Intent;scheme=market;package=com.android.vending;S.browser_fallback_url=" + encodeURIComponent(web) + ";end";
  const ua = navigator.userAgent || "";
  const android = /Android/i.test(ua);
  const ios = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1);
  const lien = android ? intent : web;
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
  else { $("ios").hidden = false; }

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
