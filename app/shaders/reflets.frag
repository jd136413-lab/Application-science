#version 460 core
// Reflets des cartes à collectionner (22/12/2026, demande de Maxime : « des reflets dynamiques, très beaux, réalistes »).
// La carte est traitée comme un vrai objet : une lampe et une fenêtre fixes dans la pièce, la carte s'incline.
// Une échelle très marquée (Maxime : « pour les premières pas de reflets du tout, pour les dernières des reflets de fou ») :
//  • Commune, Peu commune, Assez rare : rien (le programme n'est même pas appelé) ;
//  • Rare : cadre en métal brossé ; Très rare : + vernis, le reflet d'une fenêtre glisse sur la photo ;
//  • Super rare : + film holographique (couleurs de diffraction calculées comme sur un CD, d·u = m·λ) ; Épique : plus fort ;
//    Ultra rare : deux films croisés, cadre arc-en-ciel ;
//  • Mythique : disques « cosmos », paillettes, éclair le long du cadre ;
//  • Légendaire : soleil d'or gravé dont les rayons tournent, étoiles ;
//  • Supernova : éclats de glace, soleil arc-en-ciel, étoiles colorées, deux éclairs.
#include <flutter/runtime_effect.glsl>
precision highp float;

uniform vec2 uTaille;       // largeur, hauteur de la carte
uniform vec2 uInclinaison;  // -1..1 : gauche/droite, haut/bas
uniform float uTemps;       // secondes
uniform float uRarete;      // 0..10
uniform vec3 uCouleur;      // couleur de la rareté
uniform float uCadre;       // épaisseur du cadre
uniform float uRayon;       // arrondi de la carte
uniform float uPasse;       // 0 : film holographique (0,25 : version légère des petites cartes), 1 : lumière posée dessus

out vec4 fragColor;

float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 h2(vec2 p) { return vec2(h1(p), h1(p + 17.7)); }
float bruit(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y);
}
vec3 bosse(vec3 x, vec3 y) { return clamp(1.0 - x * x - y, 0.0, 1.0); }
// couleur d'une longueur d'onde (nm), noire hors du visible
vec3 spectre(float nm) {
  float x = (nm - 400.0) / 300.0;
  return bosse(vec3(3.54585104, 2.93225262, 2.41593945) * (x - vec3(0.69549072, 0.49228336, 0.27699880)), vec3(0.02312639, 0.15225084, 0.52607955))
       + bosse(vec3(3.90307140, 3.21182957, 3.96587128) * (x - vec3(0.11748627, 0.86755042, 0.66077860)), vec3(0.84897130, 0.88445281, 0.73949448));
}
vec3 diffraction(vec3 l, vec3 v, vec2 trait, float pas) {
  float u = abs(dot((l + v).xy, trait));
  vec3 c = vec3(0.0);
  for (int m = 1; m <= 6; m++) c += spectre(u * pas / float(m)) / (0.8 + 0.16 * float(m));
  // vernis épais par-dessus : les couleurs se lavent un peu (nacre), au lieu d'un arc-en-ciel de dessin
  float gris = dot(c, vec3(0.34));
  return mix(vec3(gris), c, 0.62);
}
float bord(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }

// film « cosmos » : des disques gravés de cercles, chacun fait tourner son propre arc-en-ciel comme un petit CD
vec3 cosmos(vec2 p, vec3 l, vec3 v, float echelle, float graine) {
  vec2 q = p * echelle + graine; vec3 c = vec3(0.0);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 g = floor(q) + vec2(float(x), float(y));
    vec2 e = q - (g + 0.2 + 0.6 * h2(g + graine));
    float rayon = 0.28 + 0.62 * h1(g + 4.0 + graine), dist = length(e);
    if (dist < rayon) {
      float net = smoothstep(rayon, rayon - 0.05, dist) * (0.55 + 0.45 * smoothstep(0.0, 0.2, dist));
      float cercle = 0.78 + 0.22 * sin(dist * 60.0);
      c += diffraction(l, v, e / max(dist, 0.001), 3300.0) * net * cercle * (0.45 + 0.75 * h1(g + 8.0));
    }
  }
  return c;
}
// étoile à quatre branches
float etoile(vec2 f, float t) {
  f = abs(f) / t;
  return exp(-dot(f, f) * 9.0) + 0.75 * exp(-f.x * 34.0) * exp(-f.y * 4.2) + 0.75 * exp(-f.y * 34.0) * exp(-f.x * 4.2);
}

void main() {
  vec2 px = FlutterFragCoord().xy;
  vec2 p = (px - 0.5 * uTaille) / uTaille.x;            // -0,5..0,5 en largeur
  float a = uInclinaison.x * 0.30, b = uInclinaison.y * 0.34;
  // lampe et œil vus depuis la carte (tourner la carte = tourner la pièce dans l'autre sens)
  mat3 ry = mat3(cos(a), 0.0, sin(a), 0.0, 1.0, 0.0, -sin(a), 0.0, cos(a));
  mat3 rx = mat3(1.0, 0.0, 0.0, 0.0, cos(b), -sin(b), 0.0, sin(b), cos(b));
  mat3 r = ry * rx;
  vec3 P = vec3(p, 0.0);
  vec3 L = normalize(r * vec3(-0.28, -0.52, 1.75) - P);
  vec3 V = normalize(r * vec3(0.0, 0.0, 2.6) - P);
  vec3 H = normalize(L + V);
  float R = uRarete;

  float d = -bord(px - 0.5 * uTaille, 0.5 * uTaille, uRayon);          // distance au bord, vers l'intérieur
  float cadre = 1.0 - smoothstep(uCadre - 0.7, uCadre + 0.7, d);
  float interieur = 1.0 - cadre;
  float texte = mix(1.0, 0.42, smoothstep(0.54, 0.72, px.y / uTaille.y));   // moins fort sous le texte : il reste lisible
  vec3 c = vec3(0.0);

  if (uPasse < 0.5) {
    // ---------------------------------------------------------------- film holographique (à partir de Super rare)
    float onde = bruit(p * 5.0 + 3.0) - 0.5;
    vec2 dir = normalize(vec2(0.80, 0.60));
    vec3 f; float force; float env;
    float eclat = pow(max(H.z, 0.0), 22.0);
    if (R < 7.5) {
      // Super rare, Épique, Ultra rare : bandes en diagonale, comme un film collé par rouleaux
      f = diffraction(normalize(L + vec3(0.055 * onde, 0.055 * onde, 0.0)), V, dir, 2700.0);
      float bande = 0.5 + 0.5 * sin(dot(p, dir) * 26.0 + onde * 1.5);
      f *= (0.62 + 0.55 * smoothstep(0.15, 0.85, bande)) * (0.90 + 0.14 * sin(dot(px, vec2(-dir.y, dir.x)) * 2.1));
      if (R > 6.5) f += 0.75 * diffraction(L, V, normalize(vec2(-0.55, 0.83)), 2300.0);   // second film, croisé
      force = R < 5.5 ? 0.20 : (R < 6.5 ? 0.38 : 0.50);
      env = (R < 5.5 ? 0.05 : 0.18) + 1.05 * eclat;
    } else if (R < 8.5) {
      // Mythique : cosmos, deux tailles de disques superposées
      f = cosmos(p, L, V, 2.6, 0.0);
      if (uPasse < 0.1) f += 0.6 * cosmos(p, L, V, 6.0, 13.0);            // petites cartes : une seule couche, plus léger
      force = 0.62; env = 0.34 + 0.95 * eclat;
    } else if (R < 9.5) {
      // Légendaire : un soleil gravé. Les rayons tournent autour du sujet quand la carte bouge, et virent à l'or
      vec2 e = p - vec2(0.0, -0.24); float dist = length(e), an = atan(e.y, e.x);
      float rayons = 0.60 + 0.40 * sin(an * 36.0 + 2.0 * bruit(vec2(an * 5.0, 1.0)));
      f = diffraction(L, V, e / max(dist, 0.001), 3600.0) * (0.35 + 0.95 * rayons);
      if (uPasse < 0.1) f += 0.45 * cosmos(p, L, V, 7.0, 5.0);
      vec3 or = vec3(1.30, 0.92, 0.38) * dot(f, vec3(0.36));
      f = mix(f, or, 0.50);
      force = 0.72; env = (0.42 + 0.95 * eclat) * smoothstep(0.02, 0.24, dist);
    } else {
      // Supernova : éclats de glace taillés, chacun orienté à sa façon, devant un soleil arc-en-ciel
      vec2 q = p * 5.6, id = vec2(0.0); float mini = 9.0, second = 9.0;
      for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 g = floor(q) + vec2(float(x), float(y));
        float e = length(g + 0.15 + 0.7 * h2(g) - q);
        if (e < mini) { second = mini; mini = e; id = g; } else if (e < second) { second = e; }
      }
      float t = h1(id) * 6.2832;
      vec3 l2 = normalize(L + 0.20 * vec3(h2(id + 5.0) - 0.5, 0.0));
      f = diffraction(l2, V, vec2(cos(t), sin(t)), 2600.0) * (0.60 + 1.20 * h1(id + 9.0));
      vec3 n = normalize(vec3((h2(id + 21.0) - 0.5) * 0.55, 1.0));       // facettes qui s'embrasent tour à tour
      f += 1.5 * pow(max(dot(n, H), 0.0), 240.0);
      f += 0.7 * (1.0 - smoothstep(0.0, 0.05, second - mini)) * (0.5 + 0.8 * spectre(420.0 + 250.0 * fract(dot(p, vec2(1.3, 0.9)) + uInclinaison.x * 0.6 + uInclinaison.y * 0.4)));
      vec2 e = p - vec2(0.0, -0.24); float dist = length(e), an = atan(e.y, e.x);
      f += 0.55 * diffraction(L, V, e / max(dist, 0.001), 3900.0) * (0.55 + 0.45 * sin(an * 28.0));
      force = 0.66; env = 0.42 + 0.95 * eclat;
    }
    c = clamp(f, 0.0, 1.6) * force * env * interieur * texte;
    c = min(c, vec3(0.82));
    if (uPasse > 0.1) c *= 0.55;
  } else {
    // ---------------------------------------------------------------- vernis : la fenêtre se reflète (à partir de Très rare)
    float gloire = clamp((R - 7.0) / 3.0, 0.0, 1.0);                      // 0 jusqu'à Ultra rare, 1 pour Supernova
    if (R > 3.5) {
      vec3 Rv = transpose(r) * vec3(-V.xy, V.z);                           // rayon renvoyé, dans la pièce
      vec2 q = Rv.xy / max(Rv.z, 0.15) - vec2(-0.16, -0.30);
      q = mat2(0.940, 0.342, -0.342, 0.940) * q;
      float fen = smoothstep(0.24, 0.09, abs(q.x)) * smoothstep(0.52, 0.16, abs(q.y));
      fen *= 0.82 + 0.18 * smoothstep(0.012, 0.035, abs(q.x));             // le montant de la fenêtre
      float fresnel = pow(1.0 - max(V.z, 0.0), 3.0);
      float doux = pow(max(H.z, 0.0), 36.0);
      c += (0.18 * fen + (0.12 + 0.14 * gloire) * doux + 0.5 * fresnel) * mix(0.75, 1.0, texte) * interieur * vec3(1.0, 0.985, 0.96);
    }

    // ---------------------------------------------------------------- cadre en métal brossé (à partir de Rare)
    float brosse = bruit(vec2(p.x * 9.0, p.y * 260.0)) * 0.6 + bruit(vec2(p.x * 260.0, p.y * 9.0)) * 0.4;
    vec2 pente = vec2(smoothstep(0.38, 0.5, abs(p.x)) * sign(p.x), p.y / (uTaille.y / uTaille.x));
    float s = pow(max(dot(normalize(vec3(pente * 0.35 + (brosse - 0.5) * 0.16, 1.0)), H), 0.0), 26.0);
    vec3 metal = mix(uCouleur, vec3(1.0), 0.62) * s * (0.55 + 0.05 * R);
    if (R > 6.5) metal += (0.45 + 0.6 * gloire) * diffraction(L, V, normalize(vec2(0.6, 0.8)), 1500.0) * (s + 0.35 * gloire);
    c += cadre * metal * (0.75 + 0.5 * brosse);
    c += 0.35 * s * smoothstep(1.6, 0.0, abs(d - uCadre)) * vec3(1.0);    // arête brillante entre le cadre et la photo
    if (R > 7.5) {                                                         // un éclair court le long du cadre
      float tour = fract(atan(p.y, p.x) / 6.2832 - uTemps * (0.10 + 0.05 * gloire));
      float eclair = pow(max(1.0 - 9.0 * min(tour, 1.0 - tour), 0.0), 2.0);
      if (R > 9.5) { float t2 = fract(tour + 0.5); eclair += pow(max(1.0 - 9.0 * min(t2, 1.0 - t2), 0.0), 2.0); }
      vec3 teinte = R > 9.5 ? 0.35 + 1.1 * spectre(420.0 + 240.0 * fract(tour * 3.0 + uTemps * 0.2)) : mix(vec3(1.0), uCouleur, 0.25);
      c += eclair * teinte * (cadre * 0.95 + interieur * 0.40 * smoothstep(uTaille.x * 0.07, 0.0, d - uCadre));
    }

    // ---------------------------------------------------------------- paillettes, puis étoiles à quatre branches
    if (R > 7.5) {
      float taille = max(uTaille.x / 74.0, 1.6);
      for (int k = 0; k < 2; k++) {
        vec2 g = px / (taille * (1.0 + 0.8 * float(k))) + float(k) * 31.7;
        vec2 id = floor(g), f = fract(g) - 0.5 - 0.5 * (h2(id + 3.0) - 0.5);
        if (h1(id + 7.0) > 0.66 - 0.22 * gloire) {
          vec3 n = normalize(vec3((h2(id) - 0.5) * 0.85, 1.0));
          float e = pow(max(dot(n, H), 0.0), 380.0) * (0.75 + 0.25 * sin(uTemps * 2.2 + 40.0 * h1(id + 1.0)));
          vec3 teinte = R > 9.5 ? 0.45 + 0.9 * spectre(420.0 + 260.0 * h1(id + 2.0)) : mix(vec3(1.0), uCouleur, 0.35) + 0.12;
          c += teinte * e * smoothstep(0.42, 0.05, length(f)) * 1.25 * mix(1.0, texte, 0.8);
        }
      }
    }
    if (R > 8.5) {
      for (int k = 0; k < 2; k++) {
        vec2 g = p * (R > 9.5 ? 6.5 : 5.2) + float(k) * 7.3;
        vec2 id = floor(g), f = fract(g) - 0.5 - 0.42 * (h2(id + 3.0) - 0.5);
        vec3 n = normalize(vec3((h2(id + 11.0) - 0.5) * 0.62, 1.0));
        float e = pow(max(dot(n, H), 0.0), 150.0) * (0.55 + 0.45 * sin(uTemps * 1.7 + 30.0 * h1(id)));
        if (h1(id + 19.0) > 0.42)
          c += (R > 9.5 ? 0.55 + 0.8 * spectre(430.0 + 240.0 * h1(id + 2.0)) : vec3(1.0, 0.90, 0.62)) * e * etoile(f, 0.30 + 0.22 * h1(id + 6.0)) * mix(1.0, texte, 0.75);
      }
    }
    c = clamp(c, 0.0, 1.0);
  }
  // la grande carte mélange le film avec la photo (opaque) ; partout ailleurs la lumière est un simple voile transparent
  fragColor = vec4(c, uPasse < 0.1 ? 1.0 : max(c.r, max(c.g, c.b)));
}
