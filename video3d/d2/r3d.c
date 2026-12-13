/* Petit moteur 3D NovaSTEM : rendu exact (lancer de rayons analytique) de sphères et de capsules, avec matières
 * procédurales (Soleil, Terre, Lune, étoile à neutrons, plastique brillant, lumière pure). Pas de maillage, pas de
 * texture à télécharger, pas d'aléatoire d'une image à l'autre : les motifs dépendent seulement de la position sur
 * l'objet, donc rien ne clignote. Anticrénelage par sous-échantillons (SS × SS) pour la couverture des bords, la
 * matière est calculée une fois par objet et par pixel.
 *
 * Compilation : gcc -O3 -march=native -ffast-math -o r3d r3d.c -lm
 * Entrée (stdin), une commande par ligne :
 *   CADRE  largeur hauteur focale          (image complète, focale en pixels ; caméra en 0,0,0 qui regarde +z, y vers le bas)
 *   ZONE   x0 y0 l h                       (partie de l'image à calculer)
 *   SS     n                               (sous-échantillons par côté, 1 à 4)
 *   LUMIERE lx ly lz                       (direction VERS la lumière)
 *   TEMPS  t                               (secondes, anime le bouillonnement du Soleil, etc.)
 *   S x y z r mat R G B p1 p2 p3 m00 m01 m02 m10 m11 m12 m20 m21 m22   (sphère ; m = rotation de la matière)
 *   C ax ay az bx by bz r mat R G B p1 p2 p3                           (capsule : segment arrondi)
 *   B cx cy cz hx hy hz mat R G B p1 p2 p3 m00 … m22                   (boîte : demi-côtés h, rotation m)
 * Sortie (stdout) : l × h pixels RGBA 8 bits (alpha non prémultiplié).
 * Matières : 0 plastique (p1 = brillance 0-1, p2 = lueur de bord), 1 Soleil (p1 = échelle des grains),
 *            2 Terre (p1 = nuages 0-1, p2 = lumières des villes 0-1), 3 Lune (p1 = densité de cratères),
 *            4 étoile à neutrons, 5 lumière pure (couleur × p1), 6 verre (p1 = opacité),
 *            7 planète gazeuse (p1 = nombre de bandes), 8 sucre (cristaux, arêtes brillantes ; pour les boîtes).
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float k) { return V(a.x * k, a.y * k, a.z * k); }
static inline v3 hadamard(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 norm(v3 a) { float l = len(a); return l > 0 ? mul(a, 1.0f / l) : a; }
static inline v3 mixv(v3 a, v3 b, float t) { return add(a, mul(sub(b, a), t)); }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float smooth(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }

typedef struct {
    int type;              /* 0 sphère, 1 capsule, 2 boîte */
    v3 a, b;               /* centre (sphère, boîte) ou extrémités (capsule) ; b = demi-côtés pour la boîte */
    float r;
    int mat;
    v3 col;                /* couleur linéaire */
    float p1, p2, p3;
    float m[9];            /* rotation de la matière (monde → objet) */
    int bx0, by0, bx1, by1;/* boîte écran (pixels de la zone) */
} Prim;

static int FW = 1080, FH = 1920, X0 = 0, Y0 = 0, ZW = 1080, ZH = 1920, SS = 2;
static float FOC = 1600, TEMPS = 0;
static v3 LUM = {-0.5f, -0.6f, -0.6f};
static Prim *P = NULL;
static int NP = 0, CAP = 0;

/* ---------------------------------------------------------------- bruit (gradient 3D, déterministe) */
static inline unsigned hash3(int x, int y, int z) {
    unsigned h = (unsigned)x * 374761393u + (unsigned)y * 668265263u + (unsigned)z * 2147483647u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return h ^ (h >> 16);
}
static inline float grad(unsigned h, float x, float y, float z) {
    switch (h & 15) {
        case 0: return x + y; case 1: return -x + y; case 2: return x - y; case 3: return -x - y;
        case 4: return x + z; case 5: return -x + z; case 6: return x - z; case 7: return -x - z;
        case 8: return y + z; case 9: return -y + z; case 10: return y - z; case 11: return -y - z;
        case 12: return x + y; case 13: return -x + y; case 14: return -y + z; default: return -y - z;
    }
}
static inline float fade(float t) { return t * t * t * (t * (t * 6 - 15) + 10); }
static float bruit(v3 p) {
    int ix = (int)floorf(p.x), iy = (int)floorf(p.y), iz = (int)floorf(p.z);
    float fx = p.x - ix, fy = p.y - iy, fz = p.z - iz;
    float u = fade(fx), v = fade(fy), w = fade(fz);
    float n000 = grad(hash3(ix, iy, iz), fx, fy, fz), n100 = grad(hash3(ix + 1, iy, iz), fx - 1, fy, fz);
    float n010 = grad(hash3(ix, iy + 1, iz), fx, fy - 1, fz), n110 = grad(hash3(ix + 1, iy + 1, iz), fx - 1, fy - 1, fz);
    float n001 = grad(hash3(ix, iy, iz + 1), fx, fy, fz - 1), n101 = grad(hash3(ix + 1, iy, iz + 1), fx - 1, fy, fz - 1);
    float n011 = grad(hash3(ix, iy + 1, iz + 1), fx, fy - 1, fz - 1), n111 = grad(hash3(ix + 1, iy + 1, iz + 1), fx - 1, fy - 1, fz - 1);
    return mixf(mixf(mixf(n000, n100, u), mixf(n010, n110, u), v), mixf(mixf(n001, n101, u), mixf(n011, n111, u), v), w) * 0.9f;
}
static float fbm(v3 p, int oct) {
    float s = 0, a = 0.5f, n = 0;
    for (int i = 0; i < oct; i++) { s += a * bruit(p); n += a; p = mul(p, 2.03f); p = add(p, V(1.7f, 9.2f, 3.1f)); a *= 0.5f; }
    return s / n;          /* environ -0,6 … 0,6 */
}
/* nombre d'octaves utile selon la taille de l'objet à l'écran (évite le fourmillement) */
static int octaves(float rayon_px, float freq) {
    int o = (int)(log2f(fmaxf(2.0f, rayon_px / (3.0f * freq))));
    return o < 2 ? 2 : (o > 7 ? 7 : o);
}

static int oct_min(int o) { return o > 7 ? 7 : o; }

/* cratères : cellules, chacune avec un point et un rayon ; renvoie une hauteur (creux négatif, bord positif) */
static float crateres(v3 p) {
    int ix = (int)floorf(p.x), iy = (int)floorf(p.y), iz = (int)floorf(p.z);
    float h = 0;
    for (int dz = -1; dz <= 1; dz++) for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) {
        unsigned k = hash3(ix + dx, iy + dy, iz + dz);
        if ((k & 3) == 0) continue;                          /* pas de cratère dans une cellule sur quatre */
        v3 c = V(ix + dx + ((k >> 4) & 255) / 255.0f, iy + dy + ((k >> 12) & 255) / 255.0f, iz + dz + ((k >> 20) & 255) / 255.0f);
        float r = 0.18f + 0.3f * ((k >> 28) & 15) / 15.0f;
        float d = len(sub(p, c)) / r;
        if (d < 1.6f) {
            float bol = d < 1 ? (d * d - 1) : 0;
            float bord = 0.45f * expf(-((d - 1) * (d - 1)) / 0.03f);
            h += (bol + bord) * r;
        }
    }
    return h;
}

/* ---------------------------------------------------------------- matières */
static inline v3 rot(const float *m, v3 p) {
    return V(m[0] * p.x + m[1] * p.y + m[2] * p.z, m[3] * p.x + m[4] * p.y + m[5] * p.z, m[6] * p.x + m[7] * p.y + m[8] * p.z);
}
static inline v3 rot_t(const float *m, v3 p) {   /* rotation inverse (transposée) */
    return V(m[0] * p.x + m[3] * p.y + m[6] * p.z, m[1] * p.x + m[4] * p.y + m[7] * p.z, m[2] * p.x + m[5] * p.y + m[8] * p.z);
}
static inline v3 srgb_lin(v3 c) { return V(powf(c.x, 2.2f), powf(c.y, 2.2f), powf(c.z, 2.2f)); }

/* éclairage commun : lumière douce enveloppante + ciel + reflet + bord */
static v3 eclaire(v3 base, v3 n, v3 vue, float brillance, float bord, float envel) {
    v3 L = norm(LUM);
    float nl = dot(n, L);
    float diff = clampf((nl + envel) / (1 + envel), 0, 1);
    v3 ciel = mixv(V(0.05f, 0.05f, 0.09f), V(0.16f, 0.18f, 0.28f), clampf(-n.y * 0.5f + 0.5f, 0, 1));
    v3 c = add(mul(base, diff * 1.05f), hadamard(base, ciel));
    if (brillance > 0) {
        v3 h = norm(add(L, vue));
        float sp = powf(clampf(dot(n, h), 0, 1), 20 + 140 * brillance) * brillance * (nl > 0 ? 1 : 0);
        c = add(c, V(sp, sp, sp));
    }
    if (bord > 0) {
        float f = powf(1 - clampf(dot(n, vue), 0, 1), 3);
        c = add(c, mul(V(0.55f, 0.7f, 1.0f), f * bord));
    }
    return c;
}

static v3 matiere(const Prim *q, v3 pt, v3 n, v3 vue, float rayon_px) {
    switch (q->mat) {
    case 1: {   /* Soleil : grains qui bouillonnent, assombrissement du bord, lumière propre */
        v3 o = rot(q->m, n);
        float f = q->p1 > 0 ? q->p1 : 7.0f;
        int oc = octaves(rayon_px, f);
        v3 dec = V(TEMPS * 0.13f, TEMPS * 0.07f, -TEMPS * 0.11f);
        float g = fbm(add(mul(o, f), dec), oc);
        float g2 = fbm(add(mul(o, f * 0.35f), mul(dec, 0.5f)), 3);
        float mu = clampf(dot(n, vue), 0, 1);
        float limbe = 0.3f + 0.7f * powf(mu, 0.6f);
        v3 chaud = V(0.95f, 0.22f, 0.02f), clair = V(1.3f, 0.78f, 0.22f);
        float k = clampf(0.5f + g * 2.2f + g2 * 0.9f, 0, 1);
        v3 c = mixv(chaud, clair, k);
        c = mixv(c, V(1.15f, 0.9f, 0.55f), powf(mu, 4) * 0.35f);   /* centre plus blanc */
        return mul(c, limbe);
    }
    case 2: {   /* Terre : continents, glaces, océans brillants, nuages, villes la nuit, atmosphère */
        v3 o = rot(q->m, n);
        int oc = octaves(rayon_px, 2.0f);
        v3 w = V(fbm(mul(o, 1.3f), 3), fbm(add(mul(o, 1.3f), V(5.2f, 1.3f, 2.8f)), 3), fbm(add(mul(o, 1.3f), V(2.1f, 7.7f, 4.4f)), 3));
        float t = fbm(add(mul(o, 1.6f), mul(w, 1.2f)), oc) + 0.05f;
        float glace = smooth(0.78f, 0.86f, fabsf(o.y) + 0.06f * fbm(mul(o, 6), 3));
        float terre_m = smooth(0.0f, 0.03f, t);
        v3 ocean = mixv(V(0.01f, 0.06f, 0.22f), V(0.02f, 0.16f, 0.38f), smooth(-0.15f, 0.0f, t));
        float sec = fbm(add(mul(o, 3.0f), V(9, 9, 9)), 4);
        v3 sol = mixv(V(0.06f, 0.22f, 0.05f), V(0.42f, 0.32f, 0.14f), smooth(-0.05f, 0.2f, sec + fabsf(o.y) * -0.3f + 0.1f));
        v3 base = mixv(ocean, sol, terre_m);
        base = mixv(base, V(0.9f, 0.93f, 0.97f), glace);
        v3 L = norm(LUM);
        float nl = dot(n, L);
        v3 c = eclaire(base, n, vue, (1 - terre_m) * (1 - glace) * 0.8f, 0, 0.05f);
        /* nuages (tournent un peu plus vite que le sol) */
        if (q->p1 > 0) {
            float a = TEMPS * 0.02f, ca = cosf(a), sa = sinf(a);
            v3 oc2 = V(ca * o.x + sa * o.z, o.y, -sa * o.x + ca * o.z);
            float nu = fbm(add(mul(oc2, 2.6f), mul(w, 0.8f)), oct_min(oc + 1));
            float couv = smooth(0.02f, 0.22f, nu) * q->p1;
            float jour = clampf((nl + 0.1f) / 1.1f, 0, 1);
            c = mixv(c, mul(V(1, 1, 1), 0.08f + 0.95f * jour), couv);
        }
        /* lumières des villes sur la face de nuit */
        if (q->p2 > 0 && nl < 0.05f && terre_m > 0.5f && glace < 0.5f) {
            float v = fbm(mul(o, 40), 2);
            float l = smooth(0.18f, 0.32f, v) * smooth(0.05f, -0.15f, nl) * q->p2;
            c = add(c, mul(V(1.0f, 0.7f, 0.3f), l * 0.9f));
        }
        /* atmosphère : bord bleu, plus fort côté jour */
        float f = powf(1 - clampf(dot(n, vue), 0, 1), 2.5f);
        float jour = clampf(nl * 0.8f + 0.35f, 0, 1);
        c = add(c, mul(V(0.25f, 0.5f, 1.0f), f * (0.25f + 1.1f * jour)));
        return c;
    }
    case 3: {   /* Lune : mers sombres, cratères en relief (normale perturbée) */
        v3 o = rot(q->m, n);
        float dens = q->p1 > 0 ? q->p1 : 3.0f;
        float mer = smooth(-0.02f, 0.12f, fbm(add(mul(o, 1.4f), V(3, 1, 2)), 4));
        float ep = 0.012f;
        v3 t1 = norm(fabsf(o.y) < 0.9f ? V(-o.z, 0, o.x) : V(1, 0, 0));
        v3 t2 = V(o.y * t1.z - o.z * t1.y, o.z * t1.x - o.x * t1.z, o.x * t1.y - o.y * t1.x);
        #define HAUT(p) (crateres(mul(p, dens)) / dens * 1.0f + crateres(mul(p, dens * 3.1f)) / (dens * 3.1f) * 0.6f \
                         + (rayon_px > 150 ? crateres(mul(p, dens * 8.3f)) / (dens * 8.3f) * 0.35f : 0))
        float h0 = HAUT(o);
        float h1 = HAUT(add(o, mul(t1, ep)));
        float h2 = HAUT(add(o, mul(t2, ep)));
        #undef HAUT
        float force = 7.0f;
        v3 no = norm(sub(o, add(mul(t1, (h1 - h0) / ep * force * 0.1f), mul(t2, (h2 - h0) / ep * force * 0.1f))));
        v3 nw = rot_t(q->m, no);
        float poussiere = fbm(mul(o, 6), 4);
        v3 base = mul(q->col, (0.84f + 0.3f * poussiere) * mixf(1.0f, 0.5f, mer));
        base = mul(base, 1.0f + clampf(h0 * 6, -0.15f, 0.25f));
        return eclaire(base, nw, vue, 0.0f, 0.15f, 0.08f);
    }
    case 4: {   /* étoile à neutrons : boule bleu-blanc éblouissante, taches chaudes qui tournent */
        v3 o = rot(q->m, n);
        float g = fbm(add(mul(o, 5), V(0, TEMPS * 0.4f, 0)), 4);
        float pole = powf(fabsf(o.y), 6);
        float mu = clampf(dot(n, vue), 0, 1);
        v3 c = mixv(V(0.12f, 0.35f, 1.1f), V(0.9f, 1.15f, 1.5f), clampf(0.45f + g * 2.4f + pole, 0, 1));
        return mul(c, 0.55f + 0.6f * mu);
    }
    case 7: {   /* planète gazeuse : bandes ondulées */
        v3 o = rot(q->m, n);
        float nb = q->p1 > 0 ? q->p1 : 7.0f;
        float tur = fbm(add(mul(o, 3.0f), V(0, 0, TEMPS * 0.02f)), 4);
        float b = sinf((o.y + tur * 0.18f) * nb * 3.14159f);
        float b2 = sinf((o.y + tur * 0.1f) * nb * 7.1f);
        v3 base = mul(q->col, 0.78f + 0.22f * b + 0.08f * b2);
        base = mixv(base, V(0.95f, 0.92f, 0.85f), clampf(b * 0.25f, 0, 0.25f));
        return eclaire(base, n, vue, 0.0f, 0.35f, 0.05f);
    }
    case 8: {   /* sucre : blanc cristallin, grains, arêtes brillantes (la boîte transmet la proximité des arêtes en p3) */
        v3 o = mul(rot(q->m, sub(pt, q->a)), 5.0f / q->r);
        float g = fbm(mul(o, 1.0f), 3);
        float paillettes = smooth(0.3f, 0.4f, fbm(mul(o, 3.5f), 2));
        v3 base = mul(q->col, 0.86f + 0.2f * g);
        v3 c = eclaire(base, n, vue, 0.25f, 0.0f, 0.35f);
        c = add(c, mul(V(1, 1, 1), paillettes * 0.35f));
        return c;
    }
    case 5:     /* lumière pure */
        return mul(q->col, q->p1 > 0 ? q->p1 : 1.0f);
    default: {  /* plastique brillant */
        return eclaire(q->col, n, vue, q->p1, q->p2, 0.25f);
    }
    }
}

/* ---------------------------------------------------------------- intersections */
static float touche_sphere(v3 o, v3 d, v3 c, float r) {
    v3 oc = sub(o, c);
    float b = dot(oc, d), cc = dot(oc, oc) - r * r, h = b * b - cc;
    if (h < 0) return -1;
    h = sqrtf(h);
    float t = -b - h;
    return t > 0 ? t : -1;
}
/* capsule (formule d'Inigo Quilez) */
static float touche_capsule(v3 ro, v3 rd, v3 pa, v3 pb, float r, v3 *nrm) {
    v3 ba = sub(pb, pa), oa = sub(ro, pa);
    float baba = dot(ba, ba), bard = dot(ba, rd), baoa = dot(ba, oa), rdoa = dot(rd, oa), oaoa = dot(oa, oa);
    float a = baba - bard * bard, b = baba * rdoa - baoa * bard, c = baba * oaoa - baoa * baoa - r * r * baba;
    float h = b * b - a * c;
    if (h >= 0) {
        float t = (-b - sqrtf(h)) / a;
        float y = baoa + t * bard;
        if (y > 0 && y < baba && t > 0) {
            v3 p = add(ro, mul(rd, t));
            *nrm = norm(sub(sub(p, pa), mul(ba, y / baba)));
            return t;
        }
        v3 oc = (y <= 0) ? oa : sub(ro, pb);
        b = dot(rd, oc); c = dot(oc, oc) - r * r; h = b * b - c;
        if (h > 0) {
            t = -b - sqrtf(h);
            if (t > 0) { v3 p = add(ro, mul(rd, t)); *nrm = norm(sub(p, y <= 0 ? pa : pb)); return t; }
        }
    }
    return -1;
}

/* boîte orientée : on passe le rayon dans le repère de la boîte (méthode des plans) */
static float touche_boite(v3 rd, const Prim *q, v3 *nrm, float *arete) {
    v3 o = rot(q->m, mul(q->a, -1.0f)), d = rot(q->m, rd);
    v3 h = q->b;
    float t0 = -1e30f, t1 = 1e30f; int axe = 0; float sg = 1;
    float oo[3] = {o.x, o.y, o.z}, dd[3] = {d.x, d.y, d.z}, hh[3] = {h.x, h.y, h.z};
    for (int i = 0; i < 3; i++) {
        if (fabsf(dd[i]) < 1e-9f) { if (fabsf(oo[i]) > hh[i]) return -1; continue; }
        float ta = (-hh[i] - oo[i]) / dd[i], tb = (hh[i] - oo[i]) / dd[i];
        float s0 = -1;
        if (ta > tb) { float x = ta; ta = tb; tb = x; s0 = 1; }
        if (ta > t0) { t0 = ta; axe = i; sg = s0; }
        if (tb < t1) t1 = tb;
        if (t0 > t1) return -1;
    }
    if (t0 <= 0) return -1;
    v3 nl = V(axe == 0 ? sg : 0, axe == 1 ? sg : 0, axe == 2 ? sg : 0);
    *nrm = rot_t(q->m, nl);
    v3 p = add(o, mul(d, t0));
    float pp[3] = {p.x, p.y, p.z};
    float m = 1e30f;                  /* distance à l'arête la plus proche (en unités de la boîte) */
    for (int i = 0; i < 3; i++) if (i != axe) { float e = hh[i] - fabsf(pp[i]); if (e < m) m = e; }
    *arete = m;
    return t0;
}

static void boite(Prim *q) {
    /* boîte écran prudente : on projette la sphère englobante */
    v3 c = q->type == 1 ? mul(add(q->a, q->b), 0.5f) : q->a;
    float R = q->type == 0 ? q->r : (q->type == 2 ? len(q->b) : len(sub(q->b, q->a)) * 0.5f + q->r);
    if (c.z - R <= 1) { q->bx0 = 0; q->by0 = 0; q->bx1 = ZW - 1; q->by1 = ZH - 1; return; }
    float zmin = c.z - R;
    float sx = FW * 0.5f + FOC * c.x / c.z - X0, sy = FH * 0.5f + FOC * c.y / c.z - Y0;
    float rp = FOC * R / zmin * 1.15f + 2;
    q->bx0 = (int)floorf(sx - rp); q->bx1 = (int)ceilf(sx + rp);
    q->by0 = (int)floorf(sy - rp); q->by1 = (int)ceilf(sy + rp);
    if (q->bx0 < 0) q->bx0 = 0; if (q->by0 < 0) q->by0 = 0;
    if (q->bx1 > ZW - 1) q->bx1 = ZW - 1; if (q->by1 > ZH - 1) q->by1 = ZH - 1;
}

static void lire(void) {
    char mot[32];
    while (scanf("%31s", mot) == 1) {
        if (!strcmp(mot, "CADRE")) scanf("%d %d %f", &FW, &FH, &FOC);
        else if (!strcmp(mot, "ZONE")) scanf("%d %d %d %d", &X0, &Y0, &ZW, &ZH);
        else if (!strcmp(mot, "SS")) { scanf("%d", &SS); if (SS < 1) SS = 1; if (SS > 4) SS = 4; }
        else if (!strcmp(mot, "LUMIERE")) scanf("%f %f %f", &LUM.x, &LUM.y, &LUM.z);
        else if (!strcmp(mot, "TEMPS")) scanf("%f", &TEMPS);
        else if (!strcmp(mot, "S") || !strcmp(mot, "C") || !strcmp(mot, "B")) {
            if (NP == CAP) { CAP = CAP ? CAP * 2 : 64; P = realloc(P, CAP * sizeof(Prim)); }
            Prim *q = &P[NP]; memset(q, 0, sizeof(Prim));
            q->m[0] = q->m[4] = q->m[8] = 1;
            if (mot[0] == 'S') {
                q->type = 0;
                scanf("%f %f %f %f %d %f %f %f %f %f %f", &q->a.x, &q->a.y, &q->a.z, &q->r, &q->mat,
                      &q->col.x, &q->col.y, &q->col.z, &q->p1, &q->p2, &q->p3);
                for (int i = 0; i < 9; i++) scanf("%f", &q->m[i]);
            } else if (mot[0] == 'B') {
                q->type = 2;
                scanf("%f %f %f %f %f %f %d %f %f %f %f %f %f", &q->a.x, &q->a.y, &q->a.z, &q->b.x, &q->b.y, &q->b.z,
                      &q->mat, &q->col.x, &q->col.y, &q->col.z, &q->p1, &q->p2, &q->p3);
                for (int i = 0; i < 9; i++) scanf("%f", &q->m[i]);
                q->r = len(q->b);
            } else {
                q->type = 1;
                scanf("%f %f %f %f %f %f %f %d %f %f %f %f %f %f", &q->a.x, &q->a.y, &q->a.z, &q->b.x, &q->b.y, &q->b.z,
                      &q->r, &q->mat, &q->col.x, &q->col.y, &q->col.z, &q->p1, &q->p2, &q->p3);
            }
            q->col = srgb_lin(q->col);
            NP++;
        }
    }
}

static inline float ton(float x) {          /* linéaire → écran, avec un genou doux pour les fortes lumières */
    if (x > 0.8f) x = 0.8f + 0.2f * (1 - expf(-(x - 0.8f) / 0.2f));
    if (x < 0) x = 0;
    return powf(x, 1 / 2.2f);
}

int main(void) {
    lire();
    for (int i = 0; i < NP; i++) boite(&P[i]);
    unsigned char *img = calloc((size_t)ZW * ZH * 4, 1);
    int ns = SS * SS;
    int *qui = malloc(ns * sizeof(int));
    float *ar = malloc(ns * sizeof(float));
    float *tt = malloc(ns * sizeof(float));
    v3 *nn = malloc(ns * sizeof(v3));
    int *liste = malloc((NP + 1) * sizeof(int));
    for (int py = 0; py < ZH; py++) {
        /* primitives qui touchent cette ligne */
        int nl = 0;
        for (int i = 0; i < NP; i++) if (py >= P[i].by0 && py <= P[i].by1) liste[nl++] = i;
        if (!nl) continue;
        for (int px = 0; px < ZW; px++) {
            int touche = 0;
            for (int s = 0; s < ns; s++) {
                float fx = X0 + px + (s % SS + 0.5f) / SS, fy = Y0 + py + (s / SS + 0.5f) / SS;
                v3 rd = norm(V((fx - FW * 0.5f) / FOC, (fy - FH * 0.5f) / FOC, 1));
                float best = 1e30f, ba = 1e30f; int bi = -1; v3 bn = V(0, 0, -1);
                for (int k = 0; k < nl; k++) {
                    Prim *q = &P[liste[k]];
                    if (px < q->bx0 || px > q->bx1) continue;
                    float t, a = 1e30f; v3 n;
                    if (q->type == 0) { t = touche_sphere(V(0, 0, 0), rd, q->a, q->r); if (t > 0) n = norm(sub(mul(rd, t), q->a)); }
                    else if (q->type == 2) t = touche_boite(rd, q, &n, &a);
                    else t = touche_capsule(V(0, 0, 0), rd, q->a, q->b, q->r, &n);
                    if (t > 0 && t < best) { best = t; bi = liste[k]; bn = n; ba = a; }
                }
                qui[s] = bi; tt[s] = best; nn[s] = bn; ar[s] = ba;
                if (bi >= 0) touche++;
            }
            if (!touche) continue;
            /* une couleur par primitive présente dans le pixel, pondérée par sa couverture */
            v3 somme = V(0, 0, 0);
            float alpha_verre = 0;
            int fait[16]; int nf = 0;
            for (int s = 0; s < ns; s++) {
                int id = qui[s]; if (id < 0) continue;
                int deja = 0; for (int j = 0; j < nf; j++) if (fait[j] == id) deja = 1;
                if (deja) continue;
                fait[nf++] = id;
                int cpt = 0; v3 nm = V(0, 0, 0); float tm = 0, am = 0;
                for (int s2 = 0; s2 < ns; s2++) if (qui[s2] == id) { cpt++; nm = add(nm, nn[s2]); tm += tt[s2]; am += ar[s2]; }
                nm = norm(nm); tm /= cpt; am /= cpt;
                Prim *q = &P[id];
                if (q->type == 2) {
                    /* une boîte : on ombre chaque face séparément puis on mélange (les arêtes restent franches) */
                    v3 cs = V(0, 0, 0); int nfa = 0; v3 vues[16]; int cnts[16];
                    for (int s2 = 0; s2 < ns; s2++) if (qui[s2] == id) {
                        int j = 0; for (; j < nfa; j++) if (dot(vues[j], nn[s2]) > 0.99f) break;
                        if (j == nfa) { vues[nfa] = nn[s2]; cnts[nfa] = 0; nfa++; }
                        cnts[j]++;
                    }
                    float fx2 = X0 + px + 0.5f, fy2 = Y0 + py + 0.5f;
                    v3 rd2 = norm(V((fx2 - FW * 0.5f) / FOC, (fy2 - FH * 0.5f) / FOC, 1));
                    float rayon_px2 = FOC * q->r / fmaxf(q->a.z, 1);
                    float largeur_arete = q->p2 > 0 ? q->p2 : 0.06f * len(q->b);
                    for (int j = 0; j < nfa; j++) {
                        v3 c = matiere(q, mul(rd2, tm), vues[j], mul(rd2, -1), rayon_px2);
                        float ed = 1 - smooth(0, largeur_arete, am);
                        c = add(c, mul(V(1, 1, 1), ed * 0.35f));
                        cs = add(cs, mul(c, (float)cnts[j] / cpt));
                    }
                    somme = add(somme, mul(cs, (float)cpt / ns));
                    continue;
                }
                float fx = X0 + px + 0.5f, fy = Y0 + py + 0.5f;
                v3 rd = norm(V((fx - FW * 0.5f) / FOC, (fy - FH * 0.5f) / FOC, 1));
                v3 pt = mul(rd, tm);
                float zc = q->type == 0 ? q->a.z : (q->a.z + q->b.z) * 0.5f;
                float rayon_px = FOC * q->r / fmaxf(zc, 1);
                v3 c = matiere(q, pt, nm, mul(rd, -1), rayon_px);
                float w = (float)cpt / ns;
                if (q->mat == 6) { float op = q->p1 > 0 ? q->p1 : 0.35f; float fres = 0.15f + 0.85f * powf(1 - clampf(-dot(nm, rd), 0, 1), 3);
                                   op = clampf(op + fres * 0.6f, 0, 1); c = eclaire(q->col, nm, mul(rd, -1), 1.0f, 0.3f, 0.3f);
                                   alpha_verre += w * (1 - op); }
                somme = add(somme, mul(c, w));
            }
            float cov = (float)touche / ns;
            float a = cov - alpha_verre; if (a < 0) a = 0;
            unsigned char *o = img + ((size_t)py * ZW + px) * 4;
            float inv = 1.0f / cov;
            o[0] = (unsigned char)(255 * ton(somme.x * inv) + 0.5f);
            o[1] = (unsigned char)(255 * ton(somme.y * inv) + 0.5f);
            o[2] = (unsigned char)(255 * ton(somme.z * inv) + 0.5f);
            o[3] = (unsigned char)(255 * clampf(a, 0, 1) + 0.5f);
        }
    }
    fwrite(img, 1, (size_t)ZW * ZH * 4, stdout);
    return 0;
}
