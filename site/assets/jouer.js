/* Page « Jouer » : l'écran Jouer de l'appli (dossier jouer/, fabriqué par site.yml), dans la page du site */
"use strict";
window.NOVA.monter("jouer");
(function (N) {
  // Les jeux parlent la langue du navigateur (20 langues). Mais un lecteur français qui a choisi le site en anglais, ou
  // l'inverse, garde la langue du site : pas de jeux en français dans une page en anglais.
  const francais = /^fr/i.test(navigator.language || "fr"), cadre = document.querySelector("iframe[data-src]");
  if (cadre) cadre.src = cadre.dataset.src + (N.EN === francais ? "?l=" + (N.EN ? "en" : "fr") : "");
})(window.NOVA);
