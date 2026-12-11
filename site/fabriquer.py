"""Fabrique les pages HTML du site à partir d'un gabarit commun (en-tête, pied, scripts).
Lancer : python3 site/fabriquer.py  (les pages sont réécrites dans site/).
Le contenu propre à chaque page est dans site/pages/<nom>.html ; le comportement dans site/assets/<nom>.js."""
import os

ICI = os.path.dirname(os.path.abspath(__file__))
PAGES = {
    # fichier : (titre de l'onglet, description, script de la page ou None, classe du <body>)
    "index.html": ("NovaSTEM : les avancées scientifiques du jour, résumées et notées",
                   "Chaque jour, les plus grandes avancées en science et en tech, résumées en français en 30 secondes, notées de 1 à 5 étoiles et reliées à leur source.", "accueil.js", ""),
    "avancees.html": ("Toutes les avancées · NovaSTEM", "Toutes les avancées scientifiques et technologiques, par période, par domaine et par importance.", "avancees.js", ""),
    "avancee.html": ("Une avancée · NovaSTEM", "Une avancée scientifique ou technologique résumée en français par NovaSTEM.", "avancee.js", "avec-barre"),
    "domaine.html": ("Domaine · NovaSTEM", "Les avancées d’un domaine, résumées et notées par NovaSTEM.", "domaine.js", ""),
    "a-venir.html": ("À venir : lancements, éclipses, décisions · NovaSTEM", "Les dates qui comptent pour la science et la tech : lancements de fusées, éclipses, votes, salons.", "avenir.js", ""),
    "recherche.html": ("Rechercher · NovaSTEM", "Rechercher une découverte dans NovaSTEM.", "recherche.js", ""),
    "methode.html": ("Comment NovaSTEM choisit et note les découvertes", "Les sources, le rôle de l’IA, le barème des étoiles et la solidité des preuves.", "methode.js", ""),
    "favoris.html": ("Mes favoris · NovaSTEM", "Les avancées que vous avez gardées sur cet appareil.", "favoris.js", ""),
    "app.html": ("NovaSTEM : l’appli gratuite (Android)", "Les plus grandes avancées scientifiques et technologiques, résumées en 30 secondes et notées de 1 à 5 étoiles. Gratuit sur Google Play.", "appli.js", ""),
}
VERSION = "1"

GABARIT = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{titre}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://jd136413-lab.github.io/Application-science/assets/icone.png">
<meta name="theme-color" content="#F2F1F6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0F0F14" media="(prefers-color-scheme: dark)">
<link rel="icon" href="assets/icone.png">
<link rel="apple-touch-icon" href="assets/icone.png">
<link rel="preload" href="assets/polices/bric.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/polices/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/nova.css?v={v}">
<!-- Adresse et clé PUBLIQUE de Supabase (lecture seule), remplacées à la compilation par app.yml -->
<script>window.NOVA_CONF = {{ url: "__SUPABASE_URL__", cle: "__SUPABASE_KEY__" }};</script>
</head>
<body{classe}>
<a class="cache" href="#contenu">Aller au contenu</a>
<header id="entete"></header>
{contenu}
<footer id="pied"></footer>
<script src="assets/nova.js?v={v}"></script>
{script}
</body>
</html>
"""

for fichier, (titre, desc, script, classe) in PAGES.items():
    contenu = open(os.path.join(ICI, "pages", fichier), encoding="utf-8").read().strip()
    s = f'<script src="assets/{script}?v={VERSION}"></script>' if script else '<script>NOVA.monter("methode");</script>'
    html = GABARIT.format(titre=titre, desc=desc, v=VERSION, contenu=contenu, script=s, classe=f' class="{classe}"' if classe else "")
    open(os.path.join(ICI, fichier), "w", encoding="utf-8").write(html)
    print("écrit", fichier)
