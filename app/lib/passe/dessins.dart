// Dessins de l'onglet « Passé » (28/12/2026) : un par sujet, en trois couleurs (blanc, jaune, couleur du domaine).
// Celui qui écrit le résumé en choisit un par son nom (agent/bilans.py, DESSINS : garder les deux listes identiques).
// {b} = blanc, {j} = jaune, {c} = couleur du fond. Dessin dans un carré de 120 sur 120.

import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

const Map<String, String> dessins = {
  // ------ espace
  'fusee': '<path d="M60 8c17 13 23 30 23 48 0 10-2 18-5 26H42c-3-8-5-16-5-26 0-18 6-35 23-48z" fill="{b}"/><circle cx="60" cy="46" r="9" fill="{c}"/><path d="M37 60L21 80v20l20-11zM83 60l16 20v20L79 89z" fill="{b}" opacity=".65"/><path d="M48 86h24l-12 28z" fill="{j}"/>',
  'tour': '<path d="M92 8h12v104H92z" fill="{b}"/><path d="M52 14c11 8 15 18 15 30v50H37V44c0-12 4-22 15-30z" fill="{b}" opacity=".8"/><path d="M28 48h66M28 60h66" stroke="{j}" stroke-width="6" stroke-linecap="round"/><path d="M42 97h20l-10 17z" fill="{j}"/>',
  'capsule': '<path d="M14 44c0-22 20-36 46-36s46 14 46 36z" fill="{j}"/><path d="M16 46l34 34M104 46L70 80M46 46l8 34M74 46l-8 34" stroke="{b}" stroke-width="3"/><path d="M48 78h24l12 26c-14 10-34 10-48 0z" fill="{b}"/><circle cx="60" cy="92" r="5" fill="{c}"/>',
  'satellite': '<g transform="rotate(-35 60 60)"><rect x="46" y="42" width="28" height="36" rx="5" fill="{b}"/><path d="M4 48h34v24H4zM82 48h34v24H82z" fill="{j}"/><path d="M21 48v24M99 48v24" stroke="{c}" stroke-width="3"/><path d="M38 60h8M74 60h8" stroke="{b}" stroke-width="5"/></g><path d="M84 92a22 22 0 01-22 20M96 94a34 34 0 01-32 26" fill="none" stroke="{b}" stroke-width="4" stroke-linecap="round"/>',
  'planete': '<circle cx="60" cy="60" r="32" fill="{b}"/><circle cx="50" cy="50" r="7" fill="{c}" opacity=".35"/><circle cx="72" cy="66" r="9" fill="{c}" opacity=".35"/><circle cx="54" cy="76" r="4" fill="{c}" opacity=".35"/><ellipse cx="60" cy="60" rx="56" ry="17" fill="none" stroke="{j}" stroke-width="5" transform="rotate(-22 60 60)"/>',
  'lune': '<path d="M78 14a48 48 0 100 92 52 52 0 010-92z" fill="{b}"/><circle cx="44" cy="52" r="6" fill="{c}" opacity=".3"/><circle cx="52" cy="78" r="8" fill="{c}" opacity=".3"/><path d="M96 26l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="{j}"/>',
  'eclipse': '<circle cx="60" cy="60" r="38" fill="{j}"/><circle cx="60" cy="60" r="31" fill="{c}"/><path d="M60 6v10M60 104v10M6 60h10M104 60h10M22 22l7 7M91 91l7 7M98 22l-7 7M29 91l-7 7" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'soleil': '<circle cx="60" cy="60" r="26" fill="{j}"/><path d="M60 8v14M60 98v14M8 60h14M98 60h14M23 23l10 10M87 87l10 10M97 23L87 33M33 87L23 97" stroke="{b}" stroke-width="7" stroke-linecap="round"/>',
  'meteores': '<path d="M102 12L52 62" stroke="{b}" stroke-width="7" stroke-linecap="round"/><circle cx="50" cy="64" r="8" fill="{j}"/><path d="M112 52L84 80M66 10L32 44" stroke="{b}" stroke-width="4.500" stroke-linecap="round" opacity=".75"/><circle cx="82" cy="82" r="5" fill="{j}"/><circle cx="30" cy="46" r="5" fill="{j}"/><g fill="{b}"><circle cx="18" cy="84" r="3"/><circle cx="44" cy="102" r="3"/><circle cx="104" cy="104" r="3"/><circle cx="14" cy="20" r="3"/></g>',
  'comete': '<path d="M112 8L44 60l14 16z" fill="{b}" opacity=".45"/><path d="M104 34L50 62l10 12z" fill="{b}" opacity=".7"/><circle cx="42" cy="76" r="21" fill="{b}"/><circle cx="36" cy="72" r="5" fill="{c}" opacity=".35"/><circle cx="48" cy="84" r="4" fill="{c}" opacity=".35"/><path d="M96 84l2 7 7 2-7 2-2 7-2-7-7-2 7-2z" fill="{j}"/>',
  'etoile': '<path d="M12 36l18 28 34 18 32-22 12-34" fill="none" stroke="{b}" stroke-width="3" opacity=".6"/><g fill="{b}"><circle cx="12" cy="36" r="5"/><circle cx="30" cy="64" r="5"/><circle cx="96" cy="60" r="5"/><circle cx="108" cy="26" r="5"/></g><path d="M64 58l6 17 17 7-17 6-6 18-7-18-17-6 17-7z" fill="{j}"/>',
  'telescope': '<path d="M12 50l66-32 12 24-66 32z" fill="{b}"/><path d="M80 14l12-5 16 32-12 5z" fill="{j}"/><path d="M52 62v14M52 74L32 112M52 74l20 38" stroke="{b}" stroke-width="7" stroke-linecap="round"/><circle cx="52" cy="66" r="7" fill="{j}"/>',
  'astronaute': '<path d="M60 10c21 0 34 14 34 34v8c0 20-13 32-34 32S26 72 26 52v-8c0-20 13-34 34-34z" fill="{b}"/><rect x="36" y="28" width="48" height="34" rx="16" fill="{c}"/><path d="M46 38c4-4 8-5 13-5" stroke="{j}" stroke-width="5" stroke-linecap="round"/><path d="M20 112c4-16 18-24 40-24s36 8 40 24z" fill="{b}" opacity=".8"/><rect x="50" y="96" width="20" height="9" rx="4" fill="{j}"/>',
  'trou_noir': '<ellipse cx="60" cy="60" rx="54" ry="19" fill="{j}"/><circle cx="60" cy="58" r="33" fill="none" stroke="{b}" stroke-width="7"/><circle cx="60" cy="58" r="24" fill="{c}"/><path d="M10 64c14 14 86 14 100 0" fill="none" stroke="{j}" stroke-width="8" stroke-linecap="round"/>',
  // ------ appareils, logiciels
  'telephone': '<rect x="34" y="8" width="52" height="104" rx="11" fill="{b}"/><rect x="41" y="20" width="38" height="74" rx="4" fill="{c}"/><circle cx="60" cy="103" r="4" fill="{c}"/><path d="M50 46h20M50 58h20M50 70h12" stroke="{j}" stroke-width="5" stroke-linecap="round"/>',
  'ordinateur': '<rect x="18" y="20" width="84" height="58" rx="8" fill="{b}"/><rect x="26" y="28" width="68" height="42" rx="3" fill="{c}"/><path d="M6 86h108l-8 14H14z" fill="{b}" opacity=".85"/><path d="M42 40l-10 9 10 9M78 40l10 9-10 9M64 38l-8 22" fill="none" stroke="{j}" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"/>',
  'puce': '<path d="M40 10v100M60 10v100M80 10v100M10 40h100M10 60h100M10 80h100" stroke="{b}" stroke-width="6" stroke-linecap="round" opacity=".65"/><rect x="26" y="26" width="68" height="68" rx="10" fill="{b}"/><rect x="42" y="42" width="36" height="36" rx="5" fill="{j}"/>',
  'ia': '<path d="M56 16l11 30 30 11-30 11-11 30-11-30-30-11 30-11z" fill="{b}"/><path d="M96 12l4 11 11 4-11 4-4 11-4-11-11-4 11-4zM92 82l4 9 9 4-9 4-4 9-4-9-9-4 9-4z" fill="{j}"/>',
  'robot': '<path d="M60 8v16" stroke="{b}" stroke-width="5"/><circle cx="60" cy="9" r="6" fill="{j}"/><rect x="24" y="24" width="72" height="50" rx="16" fill="{b}"/><circle cx="45" cy="48" r="8" fill="{c}"/><circle cx="75" cy="48" r="8" fill="{c}"/><path d="M50 63h20" stroke="{c}" stroke-width="4" stroke-linecap="round"/><path d="M34 80h52v30H34z" fill="{b}" opacity=".75"/><circle cx="60" cy="95" r="7" fill="{j}"/><path d="M14 40v18M106 40v18" stroke="{b}" stroke-width="7" stroke-linecap="round"/>',
  'lunettes': '<path d="M10 44h100" stroke="{b}" stroke-width="7" stroke-linecap="round"/><rect x="12" y="42" width="42" height="36" rx="15" fill="{b}"/><rect x="66" y="42" width="42" height="36" rx="15" fill="{b}"/><path d="M54 54q6-6 12 0" fill="none" stroke="{b}" stroke-width="6"/><path d="M22 60l12-10M76 60l12-10" stroke="{c}" stroke-width="5" stroke-linecap="round"/><circle cx="100" cy="40" r="6" fill="{j}"/>',
  'manette': '<path d="M34 34h52c14 0 22 18 25 40 2 15-14 20-22 9L79 70H41L31 83c-8 11-24 6-22-9 3-22 11-40 25-40z" fill="{b}"/><path d="M39 44v18M30 53h18" stroke="{c}" stroke-width="6" stroke-linecap="round"/><circle cx="78" cy="47" r="5" fill="{j}"/><circle cx="89" cy="57" r="5" fill="{j}"/>',
  'ecran': '<rect x="8" y="22" width="104" height="64" rx="9" fill="{b}"/><path d="M50 38v32l27-16z" fill="{c}"/><path d="M40 100h40" stroke="{j}" stroke-width="7" stroke-linecap="round"/>',
  'cadenas': '<path d="M38 52V38c0-13 9-22 22-22s22 9 22 22v14" fill="none" stroke="{b}" stroke-width="9"/><rect x="24" y="50" width="72" height="56" rx="11" fill="{b}"/><circle cx="60" cy="74" r="8" fill="{c}"/><path d="M60 78v14" stroke="{c}" stroke-width="7" stroke-linecap="round"/><circle cx="96" cy="26" r="7" fill="{j}"/>',
  'antenne': '<path d="M60 54L36 112M60 54l24 58M46 88h28" stroke="{b}" stroke-width="7" stroke-linecap="round"/><circle cx="60" cy="46" r="9" fill="{j}"/><path d="M42 28a25 25 0 000 36M78 28a25 25 0 010 36M28 14a45 45 0 000 64M92 14a45 45 0 010 64" fill="none" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'quantique': '<g fill="none" stroke="{b}" stroke-width="5"><ellipse cx="60" cy="60" rx="52" ry="20"/><ellipse cx="60" cy="60" rx="52" ry="20" transform="rotate(60 60 60)"/><ellipse cx="60" cy="60" rx="52" ry="20" transform="rotate(120 60 60)"/></g><circle cx="60" cy="60" r="11" fill="{j}"/>',
  // ------ transports
  'voiture': '<path d="M26 34c2-7 7-10 14-10h40c7 0 12 3 14 10l8 22v36H18V56z" fill="{b}"/><path d="M30 54l7-19h46l7 19z" fill="{c}"/><circle cx="33" cy="72" r="7" fill="{j}"/><circle cx="87" cy="72" r="7" fill="{j}"/><path d="M22 90h18v14H22zM80 90h18v14H80z" fill="{b}" opacity=".7"/>',
  'avion': '<path d="M60 6c6 0 9 8 9 18v22l43 26v11L69 71v23l14 10v9l-23-6-23 6v-9l14-10V71L8 83V72l43-26V24c0-10 3-18 9-18z" fill="{b}"/><circle cx="60" cy="24" r="4" fill="{j}"/>',
  'helicoptere': '<path d="M12 22h84" stroke="{j}" stroke-width="6" stroke-linecap="round"/><path d="M54 22v14" stroke="{b}" stroke-width="6"/><path d="M24 62c0-17 13-27 32-27 19 0 26 13 30 22l28-5v10L84 74c-5 9-14 12-28 12-20 0-32-9-32-24z" fill="{b}"/><path d="M32 60c1-10 9-15 20-15v15z" fill="{c}"/><path d="M28 100h56M42 86v14M70 86v14" stroke="{b}" stroke-width="5" stroke-linecap="round"/>',
  'train': '<path d="M34 8h52c10 0 16 8 16 18v48c0 12-8 18-18 18H36c-10 0-18-6-18-18V26c0-10 6-18 16-18z" fill="{b}"/><rect x="28" y="24" width="64" height="28" rx="6" fill="{c}"/><circle cx="38" cy="72" r="7" fill="{j}"/><circle cx="82" cy="72" r="7" fill="{j}"/><path d="M36 94l-14 18M84 94l14 18M30 104h60" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'bateau': '<path d="M58 8v58H18z" fill="{b}"/><path d="M66 24l32 42H66z" fill="{j}"/><path d="M10 74h100l-15 26H25z" fill="{b}"/><path d="M6 110c9-6 18-6 27 0s18 6 27 0 18-6 27 0 18 6 27 0" fill="none" stroke="{b}" stroke-width="5" opacity=".7"/>',
  'velo': '<circle cx="28" cy="78" r="22" fill="none" stroke="{b}" stroke-width="7"/><circle cx="92" cy="78" r="22" fill="none" stroke="{b}" stroke-width="7"/><path d="M28 78l20-36h32l12 36M48 42l14 36H28M62 78l18-36M40 34h16M80 42l-4-12h12" fill="none" stroke="{b}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="62" cy="78" r="6" fill="{j}"/>',
  'drone': '<path d="M28 34l64 52M92 34L28 86" stroke="{b}" stroke-width="7"/><rect x="42" y="44" width="36" height="32" rx="10" fill="{b}"/><circle cx="60" cy="60" r="7" fill="{j}"/><g fill="none" stroke="{b}" stroke-width="5"><ellipse cx="26" cy="30" rx="20" ry="7"/><ellipse cx="94" cy="30" rx="20" ry="7"/><ellipse cx="26" cy="90" rx="20" ry="7"/><ellipse cx="94" cy="90" rx="20" ry="7"/></g>',
  // ------ énergie, industrie
  'eclair': '<path d="M70 6L24 68h30l-8 46 50-64H64z" fill="{j}"/><path d="M12 34h16M8 52h14M96 78h16M88 96h16" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'batterie': '<rect x="10" y="34" width="90" height="52" rx="11" fill="{b}"/><rect x="102" y="49" width="10" height="22" rx="4" fill="{b}"/><rect x="19" y="43" width="72" height="34" rx="5" fill="{c}"/><path d="M59 44L42 63h12l-4 14 18-19H56z" fill="{j}"/>',
  'reacteur': '<path d="M14 108c10-28 10-54 5-80h38c-5 26-5 52 5 80z" fill="{b}"/><path d="M66 108V78c0-15 10-24 22-24s22 9 22 24v30z" fill="{b}" opacity=".75"/><path d="M26 18c0-8 10-12 16-6 4-8 18-6 18 4" fill="none" stroke="{j}" stroke-width="6" stroke-linecap="round"/><circle cx="88" cy="82" r="8" fill="{j}"/>',
  'eolienne': '<path d="M56 56h8l5 56H51z" fill="{b}"/><g fill="{b}"><path d="M60 50C52 36 54 18 60 6c6 12 8 30 0 44z"/><path d="M60 50c16-1 31 9 39 20-14 1-31-5-39-20z"/><path d="M60 50c-8 15-25 21-39 20 8-11 23-21 39-20z"/></g><circle cx="60" cy="50" r="7" fill="{j}"/>',
  'panneau': '<circle cx="92" cy="24" r="14" fill="{j}"/><path d="M26 44h62l20 48H10z" fill="{b}"/><path d="M47 44l-6 48M68 44l8 48M20 60h74M15 76h86" stroke="{c}" stroke-width="4"/><path d="M58 92v18M40 111h38" stroke="{b}" stroke-width="7" stroke-linecap="round"/>',
  'usine': '<path d="M8 108V56l28 16V56l28 16V56l28 16V16h18v92z" fill="{b}"/><path d="M24 84h12v12H24zM52 84h12v12H52zM80 84h12v12H80z" fill="{j}"/>',
  'engrenage': '<path d="M52 8h16l3 14 10 4 12-8 11 11-8 12 4 10 14 3v16l-14 3-4 10 8 12-11 11-12-8-10 4-3 14H52l-3-14-10-4-12 8-11-11 8-12-4-10-14-3V54l14-3 4-10-8-12 11-11 12 8 10-4z" fill="{b}"/><circle cx="60" cy="62" r="17" fill="{j}"/>',
  'pont': '<path d="M4 78h112" stroke="{b}" stroke-width="9"/><path d="M34 18v90M86 18v90" stroke="{b}" stroke-width="9"/><path d="M4 66Q22 58 34 22q26 60 52 0 12 36 30 44" fill="none" stroke="{j}" stroke-width="5"/><path d="M48 52v24M60 56v20M72 52v24" stroke="{b}" stroke-width="3"/>',
  // ------ santé, vivant
  'pilule': '<g transform="rotate(-35 60 60)"><rect x="8" y="38" width="104" height="44" rx="22" fill="{b}"/><path d="M60 38h30a22 22 0 010 44H60z" fill="{j}"/></g>',
  'seringue': '<g transform="rotate(45 60 60)"><rect x="42" y="26" width="36" height="58" rx="6" fill="{b}"/><rect x="48" y="50" width="24" height="28" rx="3" fill="{j}"/><path d="M60 84v30M60 26V8M44 8h32" stroke="{b}" stroke-width="6" stroke-linecap="round"/></g>',
  'coeur': '<path d="M60 106C28 82 10 64 10 42c0-16 12-28 27-28 10 0 18 5 23 13 5-8 13-13 23-13 15 0 27 12 27 28 0 22-18 40-50 64z" fill="{b}"/><path d="M14 58h26l8-16 14 32 9-16h35" fill="none" stroke="{j}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
  'adn': '<path d="M36 8c0 34 48 34 48 52S36 78 36 112" fill="none" stroke="{b}" stroke-width="9" stroke-linecap="round"/><path d="M84 8c0 34-48 34-48 52s48 18 48 52" fill="none" stroke="{b}" stroke-width="9" stroke-linecap="round" opacity=".7"/><path d="M42 20h36M46 32h28M46 88h28M42 100h36M40 60h40" stroke="{j}" stroke-width="5" stroke-linecap="round"/>',
  'cerveau': '<path d="M56 18c-10-10-26-4-27 9-13 2-18 16-11 25-9 9-5 25 7 28 1 15 20 21 31 12z" fill="{b}"/><path d="M64 18c10-10 26-4 27 9 13 2 18 16 11 25 9 9 5 25-7 28-1 15-20 21-31 12z" fill="{b}" opacity=".8"/><path d="M34 42c8-1 12 4 12 11M36 72c7 2 12-2 13-9M86 42c-8-1-12 4-12 11M84 72c-7 2-12-2-13-9" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/><circle cx="60" cy="108" r="6" fill="{j}"/>',
  'virus': '<g stroke="{b}" stroke-width="6" stroke-linecap="round"><path d="M60 8v22M60 90v22M8 60h22M90 60h22M23 23l16 16M81 81l16 16M97 23L81 39M39 81L23 97"/></g><circle cx="60" cy="60" r="31" fill="{b}"/><circle cx="50" cy="52" r="7" fill="{j}"/><circle cx="71" cy="58" r="5" fill="{j}"/><circle cx="57" cy="74" r="6" fill="{j}"/>',
  'microscope': '<g transform="rotate(-25 56 42)"><rect x="44" y="6" width="24" height="58" rx="6" fill="{b}"/><rect x="48" y="64" width="16" height="12" fill="{j}"/></g><path d="M78 40c22 10 24 44 2 58" fill="none" stroke="{b}" stroke-width="9" stroke-linecap="round"/><path d="M18 106h84M36 86h38" stroke="{b}" stroke-width="9" stroke-linecap="round"/>',
  'fiole': '<path d="M46 10h28v32l28 52c4 9-1 16-10 16H28c-9 0-14-7-10-16l28-52z" fill="{b}"/><path d="M38 72h44l12 23c2 4 0 7-4 7H30c-4 0-6-3-4-7z" fill="{j}"/><path d="M40 10h40" stroke="{b}" stroke-width="8" stroke-linecap="round"/><circle cx="54" cy="86" r="4" fill="{c}"/><circle cx="68" cy="92" r="3" fill="{c}"/>',
  'os': '<g transform="rotate(-40 60 60)"><path d="M30 50h60v20H30z" fill="{b}"/><g fill="{b}"><circle cx="24" cy="48" r="14"/><circle cx="24" cy="72" r="14"/><circle cx="96" cy="48" r="14"/><circle cx="96" cy="72" r="14"/></g></g><path d="M20 104h30" stroke="{j}" stroke-width="7" stroke-linecap="round"/>',
  'patte': '<g fill="{b}"><ellipse cx="24" cy="54" rx="11" ry="15"/><ellipse cx="46" cy="28" rx="12" ry="17"/><ellipse cx="75" cy="28" rx="12" ry="17"/><ellipse cx="97" cy="54" rx="11" ry="15"/></g><path d="M60 54c17 0 32 21 32 36 0 12-11 16-20 13-8-3-16-3-24 0-9 3-20-1-20-13 0-15 15-36 32-36z" fill="{j}"/>',
  'poisson': '<path d="M8 60c16-26 48-34 74-14l28-18c-7 21-7 43 0 64L82 74C56 94 24 86 8 60z" fill="{b}"/><circle cx="32" cy="55" r="6" fill="{c}"/><path d="M50 44c7 10 7 22 0 32" fill="none" stroke="{j}" stroke-width="6" stroke-linecap="round"/>',
  'feuille': '<path d="M104 14C48 10 14 36 18 78c1 8 4 14 8 18 42 12 82-20 78-82z" fill="{b}"/><path d="M12 110c14-30 34-50 66-68M44 74l-2-24M58 60l24 2" fill="none" stroke="{j}" stroke-width="6" stroke-linecap="round"/>',
  // ------ Terre, climat
  'globe': '<circle cx="60" cy="60" r="48" fill="{b}"/><g fill="none" stroke="{c}" stroke-width="4.500"><ellipse cx="60" cy="60" rx="20" ry="48"/><path d="M12 60h96M19 36h82M19 84h82"/></g><circle cx="88" cy="28" r="9" fill="{j}"/>',
  'nuage': '<circle cx="82" cy="34" r="19" fill="{j}"/><path d="M34 86a23 23 0 01-1-46 29 29 0 0155 5 21 21 0 01-2 41z" fill="{b}"/><path d="M38 96l-5 13M60 96l-5 13M82 96l-5 13" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'cyclone': '<circle cx="60" cy="60" r="12" fill="{j}"/><path d="M60 34a26 26 0 0126 26c0 22-18 42-46 46 14-7 22-14 25-20a26 26 0 01-5-52z" fill="{b}" opacity=".75"/><path d="M60 86a26 26 0 01-26-26c0-22 18-42 46-46-14 7-22 14-25 20a26 26 0 015 52z" fill="{b}"/><circle cx="60" cy="60" r="12" fill="{j}"/>',
  'seisme': '<path d="M6 62h20l8-20 12 50 14-76 14 88 12-54 8 12h20" fill="none" stroke="{b}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="60" cy="16" r="7" fill="{j}"/>',
  'volcan': '<path d="M44 48h32l36 62H8z" fill="{b}"/><path d="M44 48h32l8 14c-6 8-10-2-15 5s-9 12-14 2-11 2-17-7z" fill="{j}"/><path d="M60 38V16M44 36L34 20M76 36l10-16" stroke="{j}" stroke-width="7" stroke-linecap="round"/>',
  'goutte': '<path d="M60 8s34 37 34 64a34 34 0 01-68 0C26 45 60 8 60 8z" fill="{b}"/><path d="M42 72a18 18 0 0018 18" fill="none" stroke="{j}" stroke-width="7" stroke-linecap="round"/>',
  'flamme': '<path d="M64 6c4 22 32 34 32 66 0 24-16 40-36 40S24 96 24 74c0-16 9-26 16-36 2 10 6 14 10 16 2-18 4-34 14-48z" fill="{b}"/><path d="M61 62c2 11 15 16 15 30 0 10-7 16-16 16s-16-6-16-16c0-13 13-17 17-30z" fill="{j}"/>',
  'thermometre': '<path d="M46 22a14 14 0 0128 0v46a24 24 0 11-28 0z" fill="{b}"/><circle cx="60" cy="88" r="14" fill="{j}"/><path d="M60 84V38" stroke="{j}" stroke-width="8" stroke-linecap="round"/><path d="M84 28h16M84 44h12M84 60h16" stroke="{b}" stroke-width="5" stroke-linecap="round"/>',
  'montagne': '<path d="M4 104l40-72 20 34 12-18 40 56z" fill="{b}"/><path d="M44 32l15 26-10-3-8 7-9-9z" fill="{j}"/>',
  // ------ société, culture
  'vote': '<rect x="14" y="58" width="92" height="50" rx="9" fill="{b}"/><rect x="34" y="68" width="52" height="7" rx="3" fill="{c}"/><path d="M42 10h36v58H42z" fill="{j}"/><path d="M50 34l8 8 13-16" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
  'balance': '<path d="M60 12v92M34 106h52M22 30h76" stroke="{b}" stroke-width="8" stroke-linecap="round"/><path d="M6 70l16-38 16 38a16 13 0 01-32 0zM82 70l16-38 16 38a16 13 0 01-32 0z" fill="{b}"/><circle cx="60" cy="16" r="8" fill="{j}"/>',
  'coupe': '<path d="M30 12h60v32c0 20-13 32-30 32S30 64 30 44z" fill="{j}"/><path d="M30 22H12c0 20 7 32 22 34M90 22h18c0 20-7 32-22 34" fill="none" stroke="{j}" stroke-width="7"/><path d="M54 74h12v20H54zM36 94h48v14H36z" fill="{b}"/>',
  'medaille': '<path d="M34 6h22l12 32-18 8zM86 6H64L52 38l18 8z" fill="{b}"/><circle cx="60" cy="76" r="34" fill="{j}"/><path d="M60 55l6 14 15 1-12 10 4 15-13-8-13 8 4-15-12-10 15-1z" fill="{c}"/>',
  'ballon': '<circle cx="60" cy="60" r="50" fill="{b}"/><path d="M60 38l21 15-8 25H47l-8-25z" fill="{j}"/><path d="M60 38V12M81 53l25-9M73 78l15 21M47 78L32 99M39 53l-25-9" stroke="{c}" stroke-width="5"/>',
  'echecs': '<path d="M42 96c0-24 14-26 14-40-9 7-18 8-24 4 0-22 12-42 38-46 16 12 22 34 16 54-3 11-4 18-3 28z" fill="{b}"/><circle cx="58" cy="36" r="5" fill="{c}"/><rect x="30" y="98" width="62" height="13" rx="5" fill="{j}"/>',
  'livre': '<path d="M58 28C44 16 26 14 8 18v76c18-4 36-2 50 10zM62 28c14-12 32-14 50-10v76c-18-4-36-2-50 10z" fill="{b}"/><path d="M20 38c10-1 18 0 26 5M20 54c10-1 18 0 26 5" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/><path d="M86 14v34l9-8 9 8V14z" fill="{j}"/>',
  'musee': '<path d="M60 8l52 28H8z" fill="{b}"/><path d="M20 46h12v44H20zM42 46h12v44H42zM66 46h12v44H66zM88 46h12v44H88z" fill="{b}"/><path d="M8 96h104v12H8z" fill="{b}"/><circle cx="60" cy="26" r="6" fill="{j}"/>',
  'micro': '<rect x="42" y="8" width="36" height="62" rx="18" fill="{b}"/><path d="M50 28h20M50 42h20" stroke="{c}" stroke-width="5" stroke-linecap="round"/><path d="M26 54c0 22 14 34 34 34s34-12 34-34M60 88v22M40 111h40" fill="none" stroke="{j}" stroke-width="7" stroke-linecap="round"/>',
  'accord': '<path d="M4 38l26-12 26 10-20 24c6 7 14 5 20-2l10-8 34 32c4 5-2 12-8 8 2 7-6 11-11 6-1 7-9 8-13 3-3 5-10 4-13-1L26 74H4z" fill="{b}"/><path d="M116 38L92 26 64 32 42 58c5 6 12 3 17-3l8-7 32 28h17z" fill="{j}"/>',
  'argent': '<ellipse cx="44" cy="92" rx="36" ry="14" fill="{b}"/><path d="M8 74v18M80 74v18" stroke="{b}" stroke-width="2"/><ellipse cx="44" cy="74" rx="36" ry="14" fill="{b}" stroke="{c}" stroke-width="4"/><ellipse cx="44" cy="56" rx="36" ry="14" fill="{b}" stroke="{c}" stroke-width="4"/><circle cx="84" cy="36" r="27" fill="{j}"/><path d="M84 22v28M75 29h13a6 6 0 010 12H76" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/>',
  'maths': '<path d="M12 28h40M32 8v40" stroke="{b}" stroke-width="9" stroke-linecap="round"/><path d="M70 14l28 28M98 14L70 42" stroke="{j}" stroke-width="9" stroke-linecap="round"/><path d="M12 82h40" stroke="{j}" stroke-width="9" stroke-linecap="round"/><path d="M68 74h38M68 94h38" stroke="{b}" stroke-width="9" stroke-linecap="round"/>',
  'loupe': '<circle cx="50" cy="50" r="36" fill="none" stroke="{b}" stroke-width="11"/><path d="M78 78l30 30" stroke="{j}" stroke-width="14" stroke-linecap="round"/><path d="M34 46a18 18 0 0114-14" fill="none" stroke="{b}" stroke-width="6" stroke-linecap="round"/>',
  'alerte': '<path d="M60 10l52 94H8z" fill="{j}" stroke="{j}" stroke-width="8" stroke-linejoin="round"/><path d="M60 42v28" stroke="{c}" stroke-width="10" stroke-linecap="round"/><circle cx="60" cy="87" r="6" fill="{c}"/>',
  'sablier': '<path d="M28 10h64M28 110h64" stroke="{b}" stroke-width="10" stroke-linecap="round"/><path d="M36 16h48c0 26-18 32-18 44s18 18 18 44H36c0-26 18-32 18-44S36 42 36 16z" fill="{b}"/><path d="M44 34h32c-4 10-12 14-16 24-4-10-12-14-16-24zM42 100c2-14 12-18 18-20 6 2 16 6 18 20z" fill="{j}"/>',
  'calendrier': '<rect x="12" y="20" width="96" height="90" rx="13" fill="{b}"/><path d="M12 46h96" stroke="{c}" stroke-width="6"/><path d="M36 8v22M84 8v22" stroke="{b}" stroke-width="9" stroke-linecap="round"/><path d="M42 78l13 13 25-30" fill="none" stroke="{j}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>',
};

/// Dessin de secours quand le résumé n'en donne pas (ou en donne un que cette version ne connaît pas).
String dessinDeSecours(String type, String? famille) {
  final parType = switch (type) {
    'lancement' => famille == 'space' || famille == 'aerospace' || famille == null ? 'fusee' : null,
    'arrivee' => famille == 'space' || famille == 'aerospace' ? 'planete' : null,
    'ciel' => 'etoile',
    'decision' => 'balance',
    'prix' => 'coupe',
    'sommet' => 'globe',
    _ => null,
  };
  return parType ??
      const {
        'space': 'planete', 'environment': 'feuille', 'health': 'coeur', 'technology': 'puce', 'physics': 'quantique',
        'life': 'patte', 'earth': 'montagne', 'other': 'calendrier', 'mobile': 'telephone', 'computing': 'puce',
        'ai_software': 'ia', 'mobility': 'voiture', 'aerospace': 'avion', 'energy_home': 'eclair', 'gaming': 'manette',
        'tech_other': 'engrenage',
      }[famille] ??
      'calendrier';
}

String _hexa(Color c) => '#${(c.toARGB32() & 0xFFFFFF).toRadixString(16).padLeft(6, '0')}';

class Dessin extends StatelessWidget {
  final String nom;
  final Color fond;
  final double taille;
  const Dessin(this.nom, {super.key, required this.fond, this.taille = 92});

  @override
  Widget build(BuildContext context) {
    final trait = (dessins[nom] ?? dessins['calendrier']!)
        .replaceAll('{b}', '#ffffff')
        .replaceAll('{j}', '#ffc857')
        .replaceAll('{c}', _hexa(fond));
    return ExcludeSemantics(
      child: SvgPicture.string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">$trait</svg>', width: taille, height: taille),
    );
  }
}
