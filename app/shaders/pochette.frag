#version 460 core
// La pochette de cartes en sachet métallisé (22/12/2026, Maxime : « une très belle animation comme TCG Pocket… mets le
// paquet »). Passe 0 : le relief du sachet (gonflé, plis, soudures, bord des cartes dedans), calculé une seule fois et
// gardé dans une image. Passe 1 : la lumière d'un studio qui glisse sur ce relief quand la pochette bouge.
#include <flutter/runtime_effect.glsl>
precision highp float;

uniform vec2 uTaille;
uniform vec2 uIncl;    // orientation de la pochette, -1..1
uniform float uTemps;
uniform float uPasse;  // 0 : relief, 1 : entière, 2 : le corps déchiré, 3 : la languette
uniform float uLum;    // force de la lumière
uniform vec2 uDechire; // partie déchirée, de x à x (0..1)
uniform sampler2D uDessin;
uniform sampler2D uRelief;

out vec4 fragColor;

float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float bruit(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y);
}
float crete(vec2 p) { float d = bruit(p) * 2.0 - 1.0; return 1.0 - sqrt(d * d + 0.012); }  // arête adoucie, comme un vrai pli

float hauteur(vec2 uv) {
  float r = uTaille.y / uTaille.x;
  vec2 p = vec2(uv.x, uv.y * r);
  float bx = 1.0 - pow(abs(2.0 * uv.x - 1.0), 3.0), by = 1.0 - pow(abs(2.0 * uv.y - 1.0), 7.0);
  float h = 0.095 * sqrt(clamp(bx * by, 0.0004, 1.0));                       // l'air dans le sachet
  float bout = min(uv.y, 1.0 - uv.y);
  float pres = smoothstep(0.34, 0.045, bout);
  float f = crete(vec2(uv.x * 11.0 + 1.6 * bruit(p * 3.0), uv.y * 2.6 + 5.0));
  h += 0.016 * pres * f * f;                                                  // plis qui partent des soudures
  vec2 q = mat2(0.80, 0.60, -0.60, 0.80) * p;
  float g = crete(q * vec2(2.2, 4.6) + bruit(p * 2.3) * 1.5);
  h += 0.0085 * g * g * g + 0.0035 * crete(q.yx * vec2(5.0, 9.0) + 3.0);       // froissures
  vec2 d = abs(uv - vec2(0.5, 0.515)) - vec2(0.405, 0.385);                   // le paquet de cartes se devine
  h += 0.007 * smoothstep(0.012, -0.012, max(d.x, d.y * r));
  if (bout < 0.052) h = 0.012 + 0.0011 * sin(uv.x * 6.2831 * 44.0);           // soudures striées
  return h;
}

float forme(vec2 uv) {
  float creux = 0.005 + 0.013 * pow(sin(3.14159 * clamp(uv.y, 0.0, 1.0)), 0.6);
  float dent = abs(fract(uv.x * 30.0) - 0.5) * 0.013;
  float bx = min(uv.x, 1.0 - uv.x) - creux, by = min(uv.y, 1.0 - uv.y) - dent;
  return smoothstep(0.0, 0.006, bx) * smoothstep(0.0, 0.004, by);
}

// bord déchiré : dents irrégulières autour de la ligne
float dechirure(float x) {
  float a = x * 46.0, i = floor(a), f = fract(a);
  return 0.092 + (mix(h1(vec2(i, 3.0)), h1(vec2(i + 1.0, 3.0)), f) - 0.5) * 0.011;
}

void main() {
  vec2 uv = FlutterFragCoord().xy / uTaille;
  if (uPasse < 0.5) {
    float e = 0.0022;
    float r = uTaille.y / uTaille.x;
    float dx = hauteur(uv + vec2(e, 0.0)) - hauteur(uv - vec2(e, 0.0));
    float dy = hauteur(uv + vec2(0.0, e / r)) - hauteur(uv - vec2(0.0, e / r));
    vec2 n = clamp(-vec2(dx, dy) / (2.0 * e), -1.0, 1.0);
    fragColor = vec4(n * 0.5 + 0.5, forme(uv), 1.0);
    return;
  }
  vec4 t = texture(uRelief, uv);
  float a = t.b;
  if (a < 0.004) { fragColor = vec4(0.0); return; }
  float bordD = uv.y - dechirure(uv.x), blanc = 0.0;
  if (uPasse > 2.5) {
    a *= smoothstep(0.0015, -0.0015, bordD);
    blanc = smoothstep(-0.007, 0.0, bordD);
  } else if (uPasse > 1.5 && uv.x > uDechire.x && uv.x < uDechire.y) {
    a *= smoothstep(-0.0015, 0.0015, bordD);
    blanc = smoothstep(0.007, 0.0, bordD);
  }
  if (a < 0.004) { fragColor = vec4(0.0); return; }
  vec2 n = (t.rg * 2.0 - 1.0);
  vec3 art = texture(uDessin, uv).rgb;
  // direction du reflet dans la pièce : deux grandes lampes souples, une fenêtre haute et un contre-jour
  vec2 e = n * 1.25 + uIncl * vec2(1.15, 0.75) + (uv - 0.5) * vec2(0.55, 0.45);
  float lampe = smoothstep(0.30, 0.02, abs(e.x + 0.34 + 0.30 * e.y));
  float fine = smoothstep(0.085, 0.0, abs(e.x - 0.40 + 0.22 * e.y));
  float haut = smoothstep(0.12, 0.85, -e.y);
  float bord = smoothstep(0.55, 1.15, abs(e.x));
  float diffus = clamp(0.62 - 0.55 * n.y - 0.32 * n.x + 0.16 * uIncl.x, 0.0, 1.3);
  float lum = dot(art, vec3(0.3, 0.59, 0.11));
  vec3 metal = mix(art, vec3(1.0), 0.55);
  vec3 c = art * (0.40 + 0.85 * diffus);
  c += metal * (0.50 * lampe * lampe + 0.80 * fine + 0.30 * haut);
  // film irisé, plus fort dans la lumière
  vec3 iris = 0.5 + 0.5 * cos(6.2831 * (vec3(0.0, 0.33, 0.67) + e.x * 1.25 + e.y * 0.85 + uv.y * 0.9));
  c += iris * (0.05 + 0.32 * lampe + 0.22 * bord + 0.16 * haut) * (0.35 + 0.9 * lum);
  // paillettes prises dans le film
  vec2 g = uv * vec2(70.0, 70.0 * uTaille.y / uTaille.x), gi = floor(g);
  float al = h1(gi), ecl = pow(max(0.0, cos(6.2831 * (al + e.x * 1.7 + e.y * 1.1))), 40.0);
  c += vec3(1.0, 0.96, 0.86) * ecl * step(0.80, h1(gi + 9.0)) * smoothstep(0.42, 0.05, length(fract(g) - 0.5)) * (0.25 + 0.9 * lampe);
  c *= mix(0.62, 1.0, smoothstep(0.0, 0.05, min(uv.x, 1.0 - uv.x)));
  c = c / (1.0 + 0.18 * c) * 1.08 * uLum + vec3(1.0, 0.95, 0.82) * blanc;
  fragColor = vec4(clamp(c, 0.0, 1.0) * a, a);
}
