# Raretés relues à la main (25/12/2026) : .github/cartes/legendaires.txt.
#
# La rareté d'une carte vient du nombre de lectures de sa page Wikipédia. Une romancière ou une vedette de télévision qui a
# aussi un diplôme scientifique passait donc devant de vrais savants. Ici, les cartes de la liste descendent à « Rare » et la
# carte la plus lue du niveau juste en dessous monte à chaque place libérée : le nombre de cartes de chaque rareté (et donc
# les chances de tirage) ne change pas. Seules des cartes avec une image montent dans les deux plus hautes raretés.
# Utilisé par cartes_verifier.py et cartes_voir.py au moment de publier. Refaire le calcul deux fois ne change rien.
import os

LISTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cartes', 'legendaires.txt')
RARE = 3


def lire_liste():
    """→ (ids à descendre, {id: {champ: valeur}})."""
    descendre, champs = set(), {}
    for l in open(LISTE, encoding='utf-8'):
        if not l.strip() or l[0] == '#': continue
        q, _, raison = (x.strip() for x in l.split(' | '))
        if '=' in raison:
            k, v = raison.split('=', 1)
            champs.setdefault(q, {})[k] = v
        else: descendre.add(q)
    return descendre, champs


def reranger(cartes):
    """[(album, carte)] : change c['r'] sur place. Renvoie ([descendues], [(montée, ancienne rareté)])."""
    descendre, champs = lire_liste()
    par_rarete = {}
    for _, c in cartes:
        c.update(champs.get(c['q'], {}))
        par_rarete.setdefault(c.get('r', 0), []).append(c)
    descendues = [c for r in range(RARE + 1, 10) for c in par_rarete.get(r, []) if c['q'] in descendre]
    places = [0] * 10                                         # places[r] : cartes à faire monter vers la rareté r
    for c in descendues:
        for r in range(RARE + 1, c['r'] + 1): places[r] += 1
        c['r'] = RARE
    montees = []
    for r in range(9, RARE, -1):                               # de haut en bas : une carte ne monte que d'un cran
        possibles = [c for c in par_rarete.get(r - 1, []) if c.get('r', 0) == r - 1 and c['q'] not in descendre and (r < 8 or c.get('img') or c.get('mol'))]
        possibles.sort(key=lambda c: (-(c.get('lu') or 0), c['q']))
        for c in possibles[:places[r]]: c['r'] = r; montees.append((c, r - 1))
    return descendues, montees


def nom(c): return c.get('fr') or c.get('en') or c.get('sc') or c['q']


def refaire_morceaux(tout, index, taille):
    """[(fichier, album, cartes)] publiés → les mêmes, chaque carte rangée dans les fichiers de sa nouvelle rareté ; index à jour."""
    # les 118 éléments (Supernova) ne bougent pas
    descendues, montees = reranger([(a, c) for _, a, cs in tout if a != 'elements' for c in cs])
    groupes, sortie = {}, [x for x in tout if x[1] == 'elements']
    for _, a, cs in tout:
        if a != 'elements':
            for c in cs: groupes.setdefault((a, c.get('r', 0)), []).append(c)
    for a in {a for a, _ in groupes}: index['albums'][a] = {}
    for (a, r), l in sorted(groupes.items(), key=lambda x: (x[0][0], -x[0][1])):
        l.sort(key=lambda c: c['n'])                            # l'appli cherche une carte par son numéro
        parts = [l[i:i + taille] for i in range(0, len(l), taille)]
        index['albums'][a][str(r)] = {'cartes': len(l), 'morceaux': len(parts)}
        sortie += [(f'{a}-{r}-{i}.json.gz', a, p) for i, p in enumerate(parts)]
    return sortie, descendues, montees
