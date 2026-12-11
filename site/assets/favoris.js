/* Mes favoris : gardés dans le navigateur (localStorage), sans compte */
"use strict";
(async function (N) {
  const $ = (id) => document.getElementById(id);
  N.monter("favoris");
  const ids = N.favoris().filter((x) => /^[0-9a-f-]{36}$/i.test(x)).slice(0, 200);
  if (!ids.length) {
    $("liste").innerHTML = `<div class="vide">${N.ico("bookmark", 22)}<span>Aucun favori pour l’instant. Touchez ${N.ico("bookmark", 16)} sur une avancée pour la garder ici. <a href="avancees.html">Voir les avancées</a></span></div>`;
    return;
  }
  let l;
  try { l = await N.api("advances", { select: N.COLS, id: `in.(${ids.join(",")})` }); } catch (e) { N.erreur($("liste")); return; }
  l.sort((a, b) => ids.indexOf(a.id) - ids.indexOf(b.id));
  $("liste").innerHTML = `<p style="margin:0;font-size:15.5px"><strong>${l.length} avancée${l.length > 1 ? "s" : ""}</strong> gardée${l.length > 1 ? "s" : ""}</p>` + l.map((a) => N.rangee(a)).join("");
})(window.NOVA);
