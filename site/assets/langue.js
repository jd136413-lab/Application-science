/* Chargé en premier sur les pages françaises (sauf app.html) : un visiteur dont le navigateur n'est pas en français arrive
   sur la même page en anglais (dossier en/). Le choix fait avec le bouton FR / EN passe avant tout.
   Les robots des moteurs de recherche ne sont pas déplacés : ils lisent les deux versions. */
"use strict";
(function () {
  let choix = null;
  try { choix = localStorage.getItem("nova_langue"); } catch (e) {}
  const francais = /^fr/i.test(navigator.language || "fr");   // même règle que app.html
  const robot = /bot|crawl|spider|slurp|preview/i.test(navigator.userAgent || "");
  if (choix === "fr" || (choix !== "en" && (francais || robot))) return;
  const page = location.pathname.split("/").pop();
  let q = location.search;   // origine Product Hunt gardée malgré la redirection
  if (/^https:\/\/([a-z]+\.)?producthunt\.com\//i.test(document.referrer) && !/ref=/.test(q)) q += (q ? "&" : "?") + "ref=producthunt";
  location.replace("en/" + page + q + location.hash);
})();
