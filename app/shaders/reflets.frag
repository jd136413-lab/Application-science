#version 460 core
// Reflets des cartes à collectionner (22/12/2026, demande de Maxime : « des reflets dynamiques, très beaux, réalistes »).
// La carte est traitée comme un vrai objet : une lampe et une fenêtre fixes dans la pièce, la carte s'incline.
//  • vernis : le reflet doux de la fenêtre glisse sur la carte (toutes les cartes) ;
//  • métal brossé : le cadre brille là où il renvoie la lampe (à partir de Rare) ;
//  • film holographique : couleurs de diffraction calculées comme sur un CD (réseau de traits, formule d·u = m·λ),
//    à partir de Super rare ; en éclats de glace pour Supernova ;
//  • paillettes : grains tournés au hasard, chacun s'allume quand il est bien orienté (à partir de Mythique).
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

  float d = -bord(px - 0.5 * uTaille, 0.5 * uTaille, uRayon);          // distance au bord, vers l'intérieur
  float cadre = 1.0 - smoothstep(uCadre - 0.7, uCadre + 0.7, d);
  float interieur = 1.0 - cadre;
  float texte = mix(1.0, 0.45, smoothstep(0.52, 0.72, px.y / uTaille.y));   // moins fort sous le texte : il reste lisible
  vec3 c = vec3(0.0);

  if (uPasse < 0.5) {
    // ---------------------------------------------------------------- film holographique
    float force = uRarete < 5.0 ? 0.0 : (uRarete > 9.5 ? 0.62 : 0.27 + 0.045 * (uRarete - 5.0));
    float onde = bruit(p * 5.0 + 3.0) - 0.5;
    vec3 f;
    if (uRarete > 9.5) {
      // éclats de glace : chaque éclat a sa propre orientation
      vec2 q = p * 6.5, id = vec2(0.0); float mini = 9.0, second = 9.0;
      for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 g = floor(q) + vec2(float(x), float(y));
        float e = length(g + 0.15 + 0.7 * h2(g) - q);
        if (e < mini) { second = mini; mini = e; id = g; } else if (e < second) { second = e; }
      }
      float t = h1(id) * 6.2832;
      vec3 l2 = normalize(L + 0.16 * vec3(h2(id + 5.0) - 0.5, 0.0));
      f = diffraction(l2, V, vec2(cos(t), sin(t)), 3000.0) * (0.55 + 1.35 * h1(id + 9.0));
      f += 0.35 * (1.0 - smoothstep(0.0, 0.05, second - mini));
    } else {
      vec2 dir = normalize(vec2(0.80, 0.60));
      f = diffraction(normalize(L + vec3(0.055 * onde, 0.055 * onde, 0.0)), V, dir, 2700.0);
      // bandes en diagonale, comme un film collé par rouleaux
      float bande = 0.5 + 0.5 * sin(dot(p, dir) * 26.0 + onde * 1.5);
      float traits = 0.5 + 0.5 * sin(dot(px, vec2(-dir.y, dir.x)) * 2.1);
      f *= (0.62 + 0.55 * smoothstep(0.15, 0.85, bande)) * (0.90 + 0.14 * traits);
      if (uRarete > 6.5) f += 0.40 * diffraction(L, V, normalize(vec2(-0.55, 0.83)), 2100.0);
      if (uRarete > 8.5) f = mix(f, f * vec3(1.15, 0.98, 0.62) + vec3(0.10, 0.07, 0.0), 0.55);   // Légendaire : or
    }
    float env = 0.20 + 1.05 * pow(max(H.z, 0.0), 22.0);                 // plus vif près du reflet de la lampe
    c = clamp(f, 0.0, 1.3) * force * env * interieur * texte;
    c = min(c, vec3(0.82));
    if (uPasse > 0.1) c *= 0.55;
  } else {
    // ---------------------------------------------------------------- vernis : la fenêtre se reflète
    vec3 R = transpose(r) * vec3(-V.xy, V.z);                            // rayon renvoyé, dans la pièce
    vec2 q = R.xy / max(R.z, 0.15) - vec2(-0.16, -0.30);
    q = mat2(0.940, 0.342, -0.342, 0.940) * q;
    float fen = smoothstep(0.24, 0.09, abs(q.x)) * smoothstep(0.52, 0.16, abs(q.y));
    fen *= 0.82 + 0.18 * smoothstep(0.012, 0.035, abs(q.x));             // le montant de la fenêtre
    float fresnel = pow(1.0 - max(V.z, 0.0), 3.0);
    float doux = pow(max(H.z, 0.0), 36.0);
    float vernis = (0.20 * fen + 0.15 * doux + 0.5 * fresnel) * mix(0.75, 1.0, texte);
    c += vernis * interieur * vec3(1.0, 0.985, 0.96);

    // ---------------------------------------------------------------- cadre en métal brossé
    if (uRarete > 2.5) {
      float brosse = bruit(vec2(p.x * 9.0, p.y * 260.0)) * 0.6 + bruit(vec2(p.x * 260.0, p.y * 9.0)) * 0.4;
      vec2 pente = vec2(smoothstep(0.38, 0.5, abs(p.x)) * sign(p.x), p.y / (uTaille.y / uTaille.x));
      float s = pow(max(dot(normalize(vec3(pente * 0.35 + (brosse - 0.5) * 0.16, 1.0)), H), 0.0), 26.0);
      vec3 metal = mix(uCouleur, vec3(1.0), 0.62) * s * (0.55 + 0.06 * uRarete);
      if (uRarete > 6.5) metal += 0.45 * diffraction(L, V, normalize(vec2(0.6, 0.8)), 1500.0) * s;
      c += cadre * metal * (0.75 + 0.5 * brosse);
      c += 0.35 * s * smoothstep(1.6, 0.0, abs(d - uCadre)) * vec3(1.0);  // arête brillante entre le cadre et la photo
    }

    // ---------------------------------------------------------------- paillettes
    if (uRarete > 7.5) {
      float taille = max(uTaille.x / 74.0, 1.6);
      for (int k = 0; k < 2; k++) {
        vec2 g = px / (taille * (1.0 + 0.8 * float(k))) + float(k) * 31.7;
        vec2 id = floor(g), f = fract(g) - 0.5 - 0.5 * (h2(id + 3.0) - 0.5);
        if (h1(id + 7.0) > 0.60) {
          vec3 n = normalize(vec3((h2(id) - 0.5) * 0.85, 1.0));
          float s = pow(max(dot(n, H), 0.0), 380.0);
          s *= 0.75 + 0.25 * sin(uTemps * 2.2 + 40.0 * h1(id + 1.0));
          vec3 teinte = uRarete > 9.5 ? 0.45 + 0.9 * spectre(420.0 + 260.0 * h1(id + 2.0)) : mix(vec3(1.0), uCouleur, 0.35) + 0.12;
          c += teinte * s * smoothstep(0.42, 0.05, length(f)) * 1.25 * mix(1.0, texte, 0.8);
        }
      }
    }
    c = clamp(c, 0.0, 1.0);
  }
  // la grande carte mélange le film avec la photo (opaque) ; partout ailleurs la lumière est un simple voile transparent
  fragColor = vec4(c, uPasse < 0.1 ? 1.0 : max(c.r, max(c.g, c.b)));
}
