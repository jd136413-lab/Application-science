# Règles de vérification des cartes (22/12/2026, demande de Maxime : « le maître mot est la cohérence »).
# Utilisé par cartes_verifier.py. Trois choses :
#   1. INTRUS_*     : ce qui n'a rien à faire dans une collection de sciences (séries télé, marques, plats, sports, drogues,
#                     complots, criminels…), repéré par le type et la description Wikidata ;
#   2. TYPES_*      : une liste COURTE et FERMÉE de types par album (« Théorème », « Exoplanète »…), à la place des
#                     2 000 types différents de Wikidata ; l'appli sait les traduire dans ses 20 langues ;
#   3. les métiers : tirés de la description de la personne, accordés (« mathématicienne »), jamais « … ou … ».
import re, unicodedata


def plat(s):
    """minuscules, sans accents ni apostrophes courbes : pour comparer."""
    s = unicodedata.normalize('NFD', (s or '').lower().replace('’', "'"))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('œ', 'oe')


def motif(mots):
    """Expression qui trouve un de ces mots entiers (« * » en fin de mot = début de mot)."""
    return re.compile(r'(?<![a-z0-9])(?:' + '|'.join(re.escape(plat(m[:-1])) + r'\w*' if m.endswith('*') else re.escape(plat(m)) + r's?' for m in mots) + r')(?![a-z0-9])')


# ------------------------------------------------------------------ découvertes

# regardé dans le TYPE seulement
INTRUS_TYPE = motif('''série télévisée|mini-série|film|genre télévisuel|classe de fiction|personnage de fiction|être humain de fiction|personnage de bande dessinée
pays de fiction|univers de fiction|langue fictive|robot de fiction|profession fictionnelle|matériau de fiction|drogue de fiction|appareil fictionnel|technologie fictionnelle|franchise médiatique|album illustré|groupe ethnique de fiction
personnage peut-être fictionnel|sortilège dans l'univers de Harry Potter|mème internet|jeu vidéo|single|type de chanson|type de sortie musicale par format|type de groupe musical|sound system|saison sportive|genre musical|style de musique|type de danse|genre des arts de la scène|genre théâtral
rythme percussif|palo|technique d'art dramatique|technique musicale|technique vocale|technique de production musicale|technique d'animation|technique cinématographique|gamme de jouet|jouet|jouet éducatif|poupée mannequin|doudou|jeu de société|jeu de cartes|jeu de table|jeu d'ambiance|jeu de balle|jeu de construction|jeu sur damier|jeu de devinette|règle de jeu|genre de jeu|jeu
sport de l'esprit|discipline sportive|variante du jeu d'échecs|ouverture d'échecs|gambit|type de problème d'échecs|problème mathématique d'échecs|échecs hexagonaux|échecs sur un échiquier triangulaire|jeu d'échecs à plus de deux joueurs|piège d'ouverture|variante du shogi|ouverture du shogi|castel de shirosaku|fuseki|terme du jeu de go|système de tournoi|forme de cricket|trick de skateboard|gymnastique|classe de compétition|matériel d'escalade|piton à expansion|mouche de pêche|spot de kitesurf|billard mathématique|dé à six faces|sabermétrie
marque*|modèle d'arme*|modèle d'artillerie|modèle de munition|classe fonctionnelle d'armes|famille d'artillerie|modèle de véhicule de combat|arme|militaria|doctrine militaire|classe type-taille d'unité militaire|salut militaire|stratégies a2/ad|méthode d'exécution|chargeur|casque de combat|meurtre|affaire criminelle|affaire politico-financière|scandale|bombardement|fuite d'information|journalisme d'enquête|cyberattaque|fraude|politique|politique étrangère|politique sociale|terme politique|théorie politique|doctrine politique|pensée politique|concept politique|philosophie politique|projet de loi|loi du parlement d'australie|statut politique|système électoral|question politique|état tampon|entité territoriale proposée|théorie des relations internationales
plat|plat à base de viande|nourriture|type de préparation culinaire|recette de cuisine|recette de brochette|condiment|sauce|dessert|confiserie|friandise|bonbon|biscuit|gaufrette|cuisine|ingrédient de cuisine|ustensile de cuisine|type de pâte de fromage|cocktail officiel de l'iba|cocktail avec alcool|variété de pomme de culture|variété de poire|cultivar de prunier|variété de cerise douce|cultivar de prunus cerasus|variété de pommes de terre|hybride producteur direct|red delicious|race de poule|race de chevaux|type de chien|type de fruit|verre à vin
théorie du complot*|pseudoscience|discipline pseudoscientifique|médecine alternative|médecine non conventionnelle|charlatanisme|remède|cryptide|globster|canular|observation d'ovni|oopart|chamanisme|méditation|race humaine|traitements alternatifs contre le cancer|thérapie nutritionnelle|titre de marie|prière|concept religieux|expérience de fiction|tradition de noël|branche de la théologie|sacrifice
page d'homonymie de wikimédia|page en doublon|page de catégorie d'un projet wikimédia|page de liste de wikimédia|article de wikimédia couvrant plusieurs sujets|outil wikimedia|united states patent|brevet|savoir libre|projet|projet de recherche|compagnie|identifiant|identifiant unique|standard de facto
technique d'escalade|costume traditionnel|chaussure|couvre-chef|vélo|moto|forme poétique|forme d'art|style artistique|style pictural|genre littéraire|thème artistique|œuvre littéraire|œuvre écrite|texte|lettre|chronique|article scientifique|revue scientifique|journal intime|collection éditoriale|théorie de la littérature|terme littéraire|expression|expression latine|unité phraséologique|slogan|acronyme|mot-valise|salutation|titre de civilité|titre de noblesse|profession|métier manuel|école|musée|musée d'art|type de musée|centre culturel|institution de formation|parc aquatique|gare ferroviaire|aéroport|stade|église*|chapelle|mosquée|synagogue|fort|pont|pont en bois|échangeur autoroutier|rue|hôpital|immeuble de bureaux|maison-musée|couvent franciscain|onsen|spa|source chaude simple|solution de poussière|parc d'état|jardin japonais|arbre remarquable|bosquet|tribu autochtone reconnue par l'état fédéral|territoire dépendant|palmarès universitaires|groupe de hackers|advanced persistent threat|rançongiciel|rootkit|botnet|virus informatique|virus du secteur d'amorçage|logiciel malveillant|cheval de troie|ver informatique|vulnérabilité*|exploit|perdu ou perdue|entité inexistante|ratio financier|produit financier|stratégie d'investissement|monnaie numérique|spoliation des œuvres d'art pendant la seconde guerre mondiale|prix artistique|distinction|méthode de numérotation de généalogie|valve de pneu de vélo|modèle d'automobile|automobile de course|bâtiment|tableau de vue|bougie|briquet|loi épigrammatique|installation ferroviaire|série de locomotives|autorail|classe de bateau|code universel|lusus|alphabet unicaméral|langue pan-slaves|disposition de clavier|codage unicode|caractère unicode|loi linguistique|terme de la linguistique|sources de chlorure|procédure|sténographie'''.replace('\n', '|').split('|'))

# regardé dans la DESCRIPTION (français ou anglais)
INTRUS_TEXTE = motif('''conspiracy|conspirationniste|complotiste|théorie du complot|pseudoscience|pseudoscientifique|pseudoscientific|pseudo-science|occult*|astrolog*|homéopath*|homeopath*|horoscope|paranormal|esoteric*|ésotéri*|tarot|new age|quackery|charlatan*|extraterrestrial life claim|creationis*|créationnis*|alternative medicine|médecine non conventionnelle|médecine alternative|racis*|antisemit*|antisémit*
television series|tv series|tv show|série télévisée|telenovela|soap opera|anime|manga|video game|jeu vidéo|board game|jeu de société|card game|jeu de cartes|chess|échecs|shogi|snooker|cricket|football|basketball|tennis|golf|skateboard*|wrestling|poker|gambling|sitcom|film genre|music genre|genre musical|genre de musique|dance|danse|song|chanson
cocktail|soft drink|boisson|beverage|beer|bière|whisky|vodka|liqueur|wine|vin|dessert|pâtisserie|pastry|sauce|condiment|candy|bonbon|confectionery|snack|fast food|cuisine|dish|recette|cake|gâteau|chocolate bar|cheese|fromage|breakfast|cereal brand|restaurant|apple cultivar|cultivar|cépage|grape variety|variété de pomme
pistol|pistolet|revolver|rifle|fusil|machine gun|mitrailleuse|grenade|missile|firearm|arme à feu|torture|execution method|scandal|scandale
lingerie|underwear|sous-vêtement|swimsuit|maillot de bain|garment|clothing|vêtement|sexual*|sexuel*|pornograph*|erotic*|érotique|fetish*|sex toy
recreational drug|opioid|opioïde|psychedelic|psychédélique|hallucinogen*|stupéfiant|narcotic|street drug|designer drug
wikimedia|wikipedia|wikipédia|disambiguation page|homonymie|fictional|fictif|fictive|fiction'''.replace('\n', '|').split('|'))

# type affiché ← mots cherchés dans le type et la description (le premier qui convient)
TYPES_DECOUVERTES = [(nom, motif(m.split('|'))) for nom, m in [
    ('Théorème', 'théorème*|theorem*|lemme|lemma|corollary|corollaire|postulat|axiome*|axiom*|inégalité*|inequalit*|inéquation|identité trigonométrique|mathematical identity|démonstration|mathematical proof'),
    ('Conjecture', 'conjecture*|problème mathématique|mathematical problem|problèmes non résolus en mathématiques|unsolved problem*|hypothèse de riemann|open problem'),
    ('Paradoxe', 'paradox*|expérience par la pensée|thought experiment'),
    ('Algorithme', 'algorithm*|structure de données|data structure|heuristique|metaheuristic|métaheuristique|automate cellulaire'),
    ('Informatique', 'logiciel*|software|langage de programmation|programming language|cryptosystème|chiffrement*|cipher|cryptograph*|protocole*|protocol|hachage|hash function|terme d\'informatique|computer science|informatique|système d\'exploitation|operating system|format de fichier|file format|machine de turing|codec*|internet|ordinateur*|computer|computing|web|réseau de neurones*|neural network'),
    ('Particule', 'particule*|particle*|quark*|boson*|quasi-particule|neutrino*|antimati*'),
    ('Fossile', 'fossile*|fossil*|hominini|hominin*|hominid*|dinosaur*|squelette|skeleton|crâne|skull|cranium|mandibule|holotype|homme des tourbières|bog body|cromagnon|homme de cro-magnon|site paléontologique|paléontolog*|paleontolog*|mammoth|mammouth|ossement|human remains|restes humains*|momie*|mummy|mummies'),
    ('Grotte', 'grotte*|cave|caves|caverne*|cavern*|gouffre|abri sous roche|rock shelter|tunnel de lave|karst*'),
    ('Site archéologique', 'site archéolog*|archaeological site|archeological site|découverte archéologique|site paléolithique|site préhistorique|site mégalithique|site historique|culture archéologique|archaeological culture|période archéologique|ville antique|ancient city|dolmen|menhir|mégalith*|megalith*|cromlech|tumulus|nécropole|necropolis|tombe*|tomb|tombs|tombe|tombeau|hypogée|villa romaine|roman villa|villa rustica|temple*|pyramide*|pyramid|kofun*|tell|colline fortifiée|hillfort|camp romain|mithréum|mithraeum|ruine*|ruins|thermes*|amphithéâtre*|théâtre romain|roman theat*|cercle de pierres|stone circle|amas coquillier|cimetière|cemetery|burial*|sépult*|domus|castellum|settlement|catacombe*|cippe|structure archéologique romaine|statue-menhir|sanctuaire|palais|mastaba|anta'),
    ('Objet ancien', 'artefact*|artifact*|statu*|sculpture*|buste|bust|figurine*|vénus paléolithique|venus figurine|stèle*|stela|stele|inscription*|manuscri*|tablette*|tablet|papyrus|codex|trésor*|hoard|treasure|dépôt|mosaïque*|mosaic*|fresque*|fresco|peinture*|painting|relief*|vase*|bol|casque*|helmet|sarcophag*|cercueil|coffin|pierre runique*|runestone|épave|shipwreck|bateau viking|viking ship|navire préservé|boat|ship|torque|fibule*|sword|épée|bijou*|jewel*|coin|monnaie|sceau|seal|pétroglyphe*|petroglyph*|art rupestre|rock art|poterie|pottery|céramique*|ceram*|lampe|bouclier|shield|crown|couronne|diadème|calice|chalice|autel|altar|buste|masque|mask|figur*|bague|ring|amulet*|ostracon|palimpseste|volumen|rouleau|scroll*|kudurru|dōtaku|dogū|idole|cône rituel en or|tête colossale|artéfact*|bien culturel|patrimoine culturel*|biface|hachette|canthare|patère|situla|seau|bucket|lur|cong|flûte|flute|œuvre d\'art*|horde'),
    ('Île', 'île*|island*|atoll*|îlot|islet|archipel*|archipelago|récif*|reef'),
    ('Volcan ou montagne', 'montagne*|mountain*|volcan*|mont|peak|colline|hill|caldeira|caldera|massif|mons|glacier|neck'),
    ('Cratère', 'cratère*|crater*|impact structure'),
    ('Gisement', 'mine|mines|champ pétrolifère|champ de gaz|champ pétrolier*|oil field|gas field|gisement*|bassin houiller|coalfield|ore deposit|gold mine|pépite d\'or|nugget|bassin sédimentaire'),
    ('Lieu', 'péninsule|peninsula|cap|cape|baie|bay|détroit|strait|chute d\'eau|waterfall|lac|lake|fleuve*|river|rivière|source|spring|objet géographique|côte|coast|anse|chenal|vallée|valley|gorge|canyon|réserve naturelle|aire protégée*|parc national|national park|oasis|fjord|rocher|rock formation|monument naturel*|monument géologique|geological formation|forêt*|forest|courant marin|ocean current|seamount|volcan sous-marin|faille|fault|désert|desert|glacial|géograph*'),
    ('Astronomie', 'astronom*|objet astronomique|onde gravitationnelle|gravitational wave|événement céleste|pluie de météores|meteor shower|astrophysi*|cosmolog*|galax*|planet*|planète*|mars|lunar|lunaire|télescope*|telescope*|tourbillon extraterrestre|univers|universe|éclipse*|solar|nebula|comet*'),
    ('Maladie', 'maladie*|disease*|syndrome*|disorder*|trouble*|infection*|cancer*|tumor*|tumeur|type de maladie|variant*|virus|bacter*|bactér*|pathologi*|condition|problème de santé|inflammation'),
    ('Médecine', 'signe clinique|medical sign|clinical sign|symptôm*|symptom*|signe radiologique|procédure médicale|procédure chirurgicale|medical procedure|surg*|chirurg*|therap*|thérap*|test*|traitement|treatment|vaccin*|médicament*|medication|drug|médical*|medical*|anatom*|diagnos*|dispositif médical|clinical|triade médicale|réflexe|reflex|milieu de culture|growth medium|health|santé|traumat*|classification system in medicine'),
    ('Biologie', 'biolog*|cellul*|cell|cells|protéine*|protein*|enzym*|gène*|gene|genes|genetic*|génétique|adn|dna|rna|arn|hormon*|evolution*|évolution*|organel*|composant cellulaire|procédé biologique|species|espèce*|plant|animal|ecolog*|écolog*|frontière biogéographique|classe d\'entité anatomique|groupe ou classe de souches|muscle|gland*|neuron*|neurone'),
    ('Chimie', 'réaction*|chemical reaction|reaction|chimi*|chemi*|polymer*|polymère*|matière plastique|plastic|alliage*|alloy*|molécule|molecule|acide|acid|catalys*|procédé de séparation|groupe de stréréoisomères|groupe de stéréoisomères|composé*|compound|pigment|colorant|dye|fibre|résine synthétique|matériau*|material|explosi*|cement|ciment|steel|acier*|allotrope*|anti-élément chimique|reagent|réactif'),
    ('Unité de mesure', 'unité de*|unit of*|préfixe si|préfixe binaire|si prefix|unité|échelle de*|scale|constante*|physical constant|mathematical constant|calendrier|calendar'),
    ('Loi ou principe', 'loi*|law|laws|principe*|principle*|équation*|equation*|formule|formula|règle*|rule'),
    ('Expérience', 'expérience*|experiment*'),
    ('Théorie', 'théorie*|theor*|hypothèse*|hypothes*|modèle*|model|models|interprétation*|interpretation*|doctrine*|école de pensée|paradigm*|cosmologie*'),
    ('Mathématiques', 'mathémati*|mathemati*|nombre*|number*|fonction*|function|graphe*|graph|polynom*|polynôme*|géométr*|geometr*|topolog*|algèbr*|algebra*|fractale*|courbe*|curve|matrice|matrix|groupe sporadique|sporadic group|invariant*|integral*|intégrale*|triangle|statisti*|probabili*|variété|manifold|transform*|identité|suite|sequence|estimat*|logique|logic|set theory|calcul*|projection*|carré magique|test statistique|pavage|tiling|polyhedr*|polyèdre*|quadrilat*|circle|cercle|equation|equality|notation|symbole mathématique|combinator*|combinatoire*|langage formel'),
    ('Instrument de musique', 'instrument* de musique|musical instrument|instrument à clavier|famille d\'instruments de musique|gamme musicale|musical scale|music*|processeur d\'effet|synthesizer|guitar*'),
    ('Écriture ou langue', 'système d\'écriture|writing system|alphabet*|langue*|language|écriture*|script|syllabaire|translittération|romani*|code|forme normale*|test de lisibilité|phonet*|orthograph*'),
    ('Phénomène', 'phénomène*|phenomen*|effet*|effect|processus*|process|résonance|resonance|biais cognitif|cognitive bias|illusion*'),
    ('Invention', 'invention*|machine*|appareil*|dispositif*|device*|instrument*|outil*|tool*|moteur*|engine*|véhicule*|vehicle*|technolog*|locomotive*|train|avion*|aircraft|aéronef*|airplane|télégraphe*|telegraph*|composant*|component|circuit*|transistor|modèle d\'objet manufacturé|catégorie de produits|produit*|product|équipement*|equipment|type de navire|type d\'horloge|clock|horloge|montre|watch|camera|appareil photographique|photograph*|lampe|lamp|batter*|pile électrique|pump|pompe|robot*|calculat*|procédé*|technique*|technical|technological|industr*|engineering|arme|weapon|procédé de fabrication|manufactur*|jauge|boîte|pneu|pen|stylo|usage|utensil|radio*|lens|microscope*|électr*|electr*|construction|bridge|véhicule'),
    ('Méthode', 'méthode*|method*|procédure*|procedure|analys*|système*|system|classification*|standard*|norme*|diagram*|carte|map|type de carte géographique|plan|visualis*'),
    ('Idée', 'concept*|idée|idea|notion|terme*|term|discipline*|branche*|philosoph*|psycholog*|économi*|econom*|sociolog*|argument*|thème|science*|scientific|théologi*|dilemme|phase|unité*'),
]]

# ------------------------------------------------------------------ le ciel

INTRUS_CIEL = motif('''théorie du complot|thème biblique|divinité*|animal légendaire|oiseau légendaire|tétrade|planète de fiction|planètes en astrologie|page d'homonymie*|page en doublon|page de liste*|créature*|symboles mythologiques|mythologi*|animal du zodiaque|fictional|fictif|fictive|fiction|astrolog*|homonymie|hoax|canular|disambiguation|film|novel|roman'''.split('|'))
TYPES_CIEL = [(nom, motif(m.split('|'))) for nom, m in [
    ('Télescope spatial', 'télescope spatial|observatoire spatial|space telescope|space observatory|observatoire solaire|solar observatory'),
    ('Station spatiale', 'station spatiale|space station|laboratoire spatial'),
    ('Rover', 'rover|astromobile'),
    ('Sonde spatiale', 'sonde*|space probe|orbiteur*|orbiter|spacecraft|atterrisseur|lander|mission de retour*|mission spatiale*|véhicule spatial|vaisseau spatial|satellite artificiel du soleil'),
    ('Satellite artificiel', 'satellite artificiel|satellite de télécommunications|satellite de reconnaissance|satellite d\'observation*|satellite espion|satellite militaire|satellite météorologique|satellite de navigation|satellite géostationnaire|artificial satellite|cubesat|communications satellite|weather satellite|navigation satellite|reconnaissance satellite|satellite soviétique|soviet satellite|russian satellite|satellite glonass|satellite gps|biosatellite|nanosatellite|charge utile|satellite à hélice|satellite scientifique|satellite russe|satellite américain|satellite chinois|satellite de*technolog*|earth observation satellite|kosmos satellite'),
    ('Exoplanète', 'exoplan*|planète extrasolaire|extrasolar planet|planete extrasolaire|exomoon|jupiter chaud|sous-neptune|super-terre'),
    ('Lune', 'satellite naturel*|lune de*|lune d\'*|lune asteroidale|moon of*|natural satellite|satellite de (?:jupiter|saturne)|satellite régulier|satellite irrégulier|lune astéroïdale|satellite de masse planétaire|satellite de saturne|satellite de jupiter|satellite d\'uranus|satellite de neptune|satellite de pluton|satellite de mars|satellites naturels de mars|satellite d\'astéroïde|satellite d\'un astéroïde|natural satellites'),
    ('Anneau', 'anneau planétaire|anneaux orbitant*|système d\'anneaux|planetary ring|ring system'),
    ('Planète naine', 'planète naine|dwarf planet|plutoïde'),
    ('Comète', 'comète*|comet|comets'),
    ('Météorite', 'météorite*|meteorite*|chondrite*|shergottite|superbolide|météoroïde|étoile filante|achondrite'),
    ('Astéroïde', 'astéroïde*|asteroid*|planète mineure*|minor planet|objet géocroiseur|near-earth object|troyen de*|troyen*|aréocroiseur|mars-crosser|cybele|damocloïde|centaure|petit corps du système solaire|système astéroïdal|main-belt*|quasi-satellite'),
    ('Objet transneptunien', 'transneptunien|objet transneptunien*|trans-neptunian*|cubewano|plutino|twotino|objet de la ceinture de kuiper|kuiper belt object|objet épars|disque des objets épars|objet détaché|objet en résonance*|classical kuiper*'),
    ('Planète', 'planète tellurique*|planète extérieure|planète supérieure|planète inférieure|géante de glace|planète du système solaire|planète hypothétique|planète au-delà de neptune|protoplanète|planète'),
    ('Trou noir', 'trou noir*|black hole*|trou blanc'),
    ('Quasar', 'quasar*|blazar|objet bl lacertae'),
    ('Pulsar', 'pulsar*|étoile à neutrons|neutron star|magnétar|magnetar'),
    ('Supernova', 'supernova*|rémanent de supernova|hypernova|supernova remnant'),
    ('Nova', 'nova|variable cataclysmique|cataclysmic variable*'),
    ('Sursaut gamma', 'sursaut gamma|gamma-ray burst|évènement astronomique transitoire'),
    ('Amas de galaxies', 'amas de galaxies|groupe de galaxies|galaxy cluster|galaxy group|superamas*|supercluster|cluster of galaxies|filament galactique|mur de galaxies|groupe compact de galaxies|group of galaxies|vide'),
    ('Galaxie', 'galaxi*|galaxy|liner|radiogalaxie|noyau galactique actif|bras spiral|source de raie hi'),
    ('Nébuleuse', 'nébuleuse*|nebula*|région hii|h ii region|nuage moléculaire*|nuage interstellaire|milieu interstellaire|objet herbig-haro|région de formation*|nuage à grande vitesse|molecular cloud|superbulle'),
    ('Amas d’étoiles', "amas d'étoiles|amas ouvert|amas globulaire|amas stellaire|open cluster|globular cluster|star cluster|association stellaire|association ob|courant stellaire|groupe mouvant|stellar association"),
    ('Constellation', 'constellation|liste des constellations disparues|constellation de l\'iau|constellation zodiacale'),
    ('Astérisme', 'astérisme*|asterism|triade|heptade'),
    ('Naine brune', 'naine brune|brown dwarf|objet substellaire'),
    ('Étoile', 'étoile*|star|stars|naine*|géante*|supergéante*|binaire*|binary*|double optique|céphéide*|cepheid|source d\'infrarouge*|source astrophysique*|source radio*|source submillimétrique|sous-géante*|hypergéante|protoétoile|jeune objet stellaire*|polaire*|système stellaire*|système binaire|star system|soleil|variable*|paire d\'étoiles|maser astronomique'),
]]
SATELLITES_NOMMES = motif('11ф625|cosmos|us-k|us-p|us-kmo|dsz*|gorisont|kh-*|radar ocean*|miniaturisation des satellites|orbiting vehicle|ekran*|strela*|meteor|corona|geo-ik|tracking and data relay satellite|programme bion|potok|loutch|okean|jamal|feng-yun|advanced extremely high frequency|proton (satellite)|ds-*|tianlian|météosat*|elektron|solrad|sentinel*|persona|nadezhda*|orlets*|resours*|proposition d\'entité|entité abandonnée|projet avorté|véhicule de rentrée|vol spatial|entité qui n\'existe plus|satellite'.split('|'))
CIEL_AUTRE = 'Objet céleste'

# ------------------------------------------------------------------ Terre et matière

INTRUS_MATIERE = motif('''opioïde|opioid|psychedelic|psychédélique|hallucinogen*|hallucinogène|stupéfiant|narcotic|recreational drug|street drug|designer drug|drogue|cannabinoïde synthétique|synthetic cannabinoid|entheogen|psychotrope|cathinone|marque commerciale|marque|sculpture|pantoufle|sceau|collier|article d'hygiène personnelle|remède secret|charlatanisme|médecine traditionnelle|médecine non conventionnelle|élément scénaristique|page d'homonymie*|homonymie|élément wikidata ambigu|article de wikimédia*|diamants de conflits|fictional|fictif|fictive|conspiracy|homeopath*|homéopath*'''.split('|'))
DROGUES = {plat(x) for x in '''LSD|diméthyltryptamine|mescaline|2C-B|2C-E|2C-I|2C-T-7|2C-C|2C-D|2C-P|DOM|DOB|DOI|MDMA|MDA|MDPV|méphédrone|cocaïne|crack|héroïne|diacétylmorphine|méthamphétamine|amphétamine|dexamphétamine|dexedrine|adderall|lisdexamfétamine|Δ-9-tétrahydrocannabinol|tétrahydrocannabinol|dronabinol|acide gamma-hydroxybutyrique|GHB|gamma-butyrolactone|flunitrazépam|psilocybine|psilocine|phencyclidine|laudanum|oxycodone|hydrocodone|hydromorphone|fentanyl|carfentanil|sufentanil|codéine|tramadol|méthadone|tapentadol|péthidine|buprénorphine|morphine|opium|krokodil|désomorphine|salvinorine A|cathinone|cathine|méthcathinone|bufoténine|5-MeO-DMT|ibogaïne|lysergamide|NBOMe|25I-NBOMe|kétamine|méthaqualone|lean|spice|mitragynine|adrénochrome|dextrométhorphane|alprazolam|poppers|nitrite d'amyle|harmaline|tilidine|loprazolam|bromazolam|étizolam|captagon|fénétylline|cyclohexyl nitrite|muscimol'''.split('|')}
MEDICAMENT = motif('''médicament*|medication|medicine|antidépress*|antidepress*|antibioti*|anti-inflammat*|analgési*|antalgique|anesthési*|antiviral*|antifong*|antifung*|vaccin*|anticorps monoclonal|monoclonal antibody|anticancéreux|chimiothérapie|chemotherapy|antipsychoti*|anxiolyti*|antihista*|statine|bêta-bloquant|beta blocker|traitement*|pharmaceutique|pharmaceutical|médicament biologique|who médicament essentiel|thérapie*|association médicamenteuse|antipaludi*|anticoagulant*|diurétique|antiépileptique|anticonvulsant|drug|spécialité pharmaceutique|spécialité médicamenteuse|substance active|combinaison de médicaments'''.split('|'))
MINERAL = motif('''minéral*|mineral*|espèce minérale|quartz|calcite|feldspath|tourmaline|rubellite|béryl|albite|pyrite|labradorite|malachite|dolomite|azurite|opale|agate|améthyste|spodumène|rhodochrosite|minerai|macle|cristal|géode|roche*|or natif|cuivre natif|soufre natif|phyllosilicate*|silicate*'''.split('|'))
GEMME = motif('''diamant*|diamond|gemme|gemstone|perle|pearl|saphir|sapphire|rubis|ruby|émeraude|emerald|brillant|spinelle|topaze|tsavorite|jade|carbonado|pierre précieuse|joyau*'''.split('|'))
PROTEINE = motif('protéine*|protein*|enzyme*|anticorps|antibod*|glycoprotéine|peptide*'.split('|'))


def type_ciel(t, d, de):
    # la description dit mieux ce que c'est que le type ; les types d'engins soviétiques n'ont pas de description claire
    for texte in (d, de):
        x = plat(texte)
        if x:
            debut = re.split(r"\b(?:de la constellation|dans la constellation|in the constellation|(?:located )?in the [a-z ]+ constellation|en orbite|orbiting|orbitant autour|autour de|qui |that |which )", x)[0]
            for nom, m in TYPES_CIEL:
                if m.search(debut): return nom
    x = plat(t)
    for nom, m in TYPES_CIEL:
        if x and m.search(x): return nom
    if x and SATELLITES_NOMMES.search(x): return 'Satellite artificiel'
    return CIEL_AUTRE


def type_matiere(t, d, de, fo):
    x = plat(' | '.join([t or '', d or '', de or '']))
    if GEMME.search(plat(t)): return 'Pierre précieuse'
    if plat(t) == 'espece minerale' or MINERAL.search(plat(t)) or re.match(r'mineral', plat(d or de)): return 'Minéral'
    if MEDICAMENT.search(x): return 'Médicament'
    if PROTEINE.search(x): return 'Protéine'
    return 'Composé chimique'


def type_decouverte(t, d, de, fr, en):
    for texte in (fr, en):                               # « Théorème de Pythagore » : le nom suffit
        x = plat(texte)
        for nom, m in TYPES_DECOUVERTES[:4]:
            if x and m.match(x) or x and nom == 'Théorème' and re.search(r'\b(?:theorem|lemma|inequality|axiom)s?\b', x): return nom
    for texte in (t, d, de):
        x = plat(texte)
        if not x: continue
        for nom, m in TYPES_DECOUVERTES:
            if m.search(x): return nom
    x = plat(' '.join([fr or '', en or '']))
    for nom, m in TYPES_DECOUVERTES:
        if m.search(x): return nom
    return 'Découverte'


# ------------------------------------------------------------------ les savants

# masculin | féminin | mots anglais (le « * » vaut pour la fin du mot). Ordre : les noms composés d'abord.
_METIERS = '''astrophysicien|astrophysicienne|astrophysicist
physicien théoricien|physicienne théoricienne|theoretical physicist
biophysicien|biophysicienne|biophysicist
géophysicien|géophysicienne|geophysicist
physicien|physicienne|physicist,professor of physics
biochimiste|biochimiste|biochemist
géochimiste|géochimiste|geochemist
chimiste|chimiste|chemist,bio-chemist,radiochemist,chemical scientist
mathématicien|mathématicienne|mathematician,professor of mathematics,geometer,topologist,number theorist
statisticien|statisticienne|statistician,biostatistician
informaticien|informaticienne|computer scientist,computer programmer,computer pioneer,programmer,software engineer,software developer,computer engineer,computer security*,information scientist,data scientist,AI researcher,artificial intelligence researcher,machine learning researcher
cryptologue|cryptologue|cryptographer,cryptologist,cryptanalyst
logicien|logicienne|logician
cosmologiste|cosmologiste|cosmologist
planétologue|planétologue|planetary scientist,planetologist
astronome|astronome|astronomer,astronomist
spationaute|spationaute|astronaut,cosmonaut,taikonaut
météorologue|météorologue|meteorologist,weather*
climatologue|climatologue|climatologist,climate scientist,paleoclimatologist
glaciologue|glaciologue|glaciologist
océanographe|océanographe|oceanographer
volcanologue|volcanologue|volcanologist
sismologue|sismologue|seismologist
hydrologue|hydrologue|hydrologist,hydrogeologist
minéralogiste|minéralogiste|mineralogist,petrologist,crystallographer
paléontologue|paléontologue|paleontologist,palaeontologist,paleobotanist,palaeobotanist,paleoanthropologist
géologue|géologue|geologist,geoscientist,earth scientist
géographe|géographe|geographer,geodesist
cartographe|cartographe|cartographer,surveyor
neurochirurgien|neurochirurgienne|neurosurgeon
chirurgien-dentiste|chirurgienne-dentiste|dentist,dental surgeon
chirurgien|chirurgienne|surgeon
neuroscientifique|neuroscientifique|neuroscientist,neurobiologist,neurophysiologist,neuroanatomist,neuropathologist,neuropsychologist,professor of neuroscience
neurologue|neurologue|neurologist
psychiatre|psychiatre|psychiatrist
psychanalyste|psychanalyste|psychoanalyst,psychotherapist
psychologue|psychologue|psychologist
cardiologue|cardiologue|cardiologist
cancérologue|cancérologue|oncologist,cancer researcher
gynécologue|gynécologue|gynecologist,gynaecologist,obstetrician*
pédiatre|pédiatre|pediatrician,paediatrician
ophtalmologue|ophtalmologue|ophthalmologist
épidémiologiste|épidémiologiste|epidemiologist
immunologiste|immunologiste|immunologist
virologue|virologue|virologist
bactériologiste|bactériologiste|bacteriologist
microbiologiste|microbiologiste|microbiologist
pharmacologue|pharmacologue|pharmacologist,toxicologist
pharmacien|pharmacienne|pharmacist,apothecary
physiologiste|physiologiste|physiologist
anatomiste|anatomiste|anatomist
généticien|généticienne|geneticist,professor of genetics
biologiste|biologiste|biologist,astrobiologist
entomologiste|entomologiste|entomologist,lepidopterist,coleopterist,myrmecologist,dipterist,arachnologist
ornithologue|ornithologue|ornithologist
herpétologue|herpétologue|herpetologist
ichtyologiste|ichtyologiste|ichthyologist
primatologue|primatologue|primatologist
éthologue|éthologue|ethologist
zoologiste|zoologiste|zoologist,mammalogist,malacologist,carcinologist,parasitologist,conchologist
mycologue|mycologue|mycologist
botaniste|botaniste|botanist,ethnobotanist,ethnobiologist,bryologist,lichenologist,phycologist,plant collector,botanical collector,pteridologist,plant scientist,dendrologist
écologue|écologue|ecologist,conservationist,environmental scientist,environmentalist
naturaliste|naturaliste|naturalist,natural historian,natural scientist
agronome|agronome|agronomist,agricultural scientist,soil scientist,horticulturist,horticulturalist,plant breeder,forester
vétérinaire|vétérinaire|veterinarian,veterinary*
infirmier|infirmière|nurse
médecin|médecin|physician,medical doctor,medical researcher,doctor,internist,pathologist,dermatologist,radiologist,urologist,anesthesiologist,hematologist,endocrinologist,medical scientist,physician-scientist,general practitioner,medical practitioner,medical academic,medical missionary,professor of medicine,pulmonologist,rheumatologist,nephrologist,medic
archéologue|archéologue|archaeologist,archeologist,egyptologist,prehistorian,assyriologist
anthropologue|anthropologue|anthropologist,ethnologist,ethnographer
ingénieur|ingénieure|engineer,bioengineer,professor of engineering
architecte|architecte|architect
inventeur|inventrice|inventor
aviateur|aviatrice|aviator,aviation pioneer,balloonist,aeronaut,test pilot
alpiniste|alpiniste|mountaineer,climber
navigateur|navigatrice|navigator
explorateur|exploratrice|explorer,conquistador,adventurer,speleologist,caver,traveller,traveler
alchimiste|alchimiste|alchemist
chercheur|chercheuse|researcher
scientifique|scientifique|scientist,academician,polymath,scholar
philosophe|philosophe|philosopher'''
METIERS = []
for _l in _METIERS.split('\n'):
    _m, _f, _en = _l.split('|')
    METIERS.append((_m, _f, _en.split(',')))
# autres façons françaises de dire le même métier
_SYNONYMES = {'mathématicien': ['géomètre', 'topologue', 'algébriste', 'mathematicien'], 'statisticien': ['biostatisticien'],
              'informaticien': ['programmeur', 'développeur informatique', 'développeur', 'ingénieur informatique', 'ingénieur en informatique', 'ingénieur logiciel', 'hacker', 'chercheur en intelligence artificielle', 'chercheur en ia', 'chercheur en informatique', 'chercheur américain en apprentissage automatique', 'chercheur en apprentissage automatique', 'expert en sécurité informatique', 'expert informatique'],
              'cryptologue': ['cryptographe', 'cryptanalyste'], 'spationaute': ['astronaute', 'cosmonaute', 'taïkonaute', 'astronautes'],
              'astronome': ['astronome amateur'], 'cosmologiste': ['cosmologue'], 'climatologue': ['paléoclimatologue'], 'météorologue': ['météorologiste'],
              'minéralogiste': ['cristallographe', 'pétrographe', 'pétrologue'], 'paléontologue': ['paléobotaniste', 'paléoanthropologue'],
              'hydrologue': ['hydrogéologue'], 'géographe': ['géodésien', 'topographe'], 'cartographe': ['arpenteur', 'hydrographe'],
              'chirurgien-dentiste': ['dentiste'], 'neuroscientifique': ['neurobiologiste', 'neurophysiologiste', 'neuropsychologue'],
              'psychanalyste': ['psychothérapeute'], 'cancérologue': ['oncologue'], 'gynécologue': ['obstétricien', 'gynécologue-obstétricien', 'sage-femme'],
              'ophtalmologue': ['ophtalmologiste'], 'épidémiologiste': ['épidémiologue'], 'immunologiste': ['immunologue'], 'pharmacien': ['apothicaire'],
              'pharmacologue': ['toxicologue'], 'chimiste': ['radio-chimiste', 'physico-chimiste', 'radiochimiste'], 'généticien': ['paléogénéticien'], 'biologiste': ['exobiologiste', 'astrobiologiste', 'microscopiste', 'embryologiste', 'histologiste', 'hydrobiologiste'],
              'entomologiste': ['lépidoptériste', 'arachnologue', 'arachnologiste', 'coléoptériste', 'myrmécologue'], 'ornithologue': ['ornithologiste'],
              'herpétologue': ['herpétologiste'], 'ichtyologiste': ['ichtyologue'], 'zoologiste': ['zoologue', 'malacologiste', 'mammalogiste', 'carcinologiste', 'parasitologue', 'protozoologiste'],
              'mycologue': ['mycologiste'], 'botaniste': ['bryologiste', 'lichénologue', 'phycologue', 'ptéridologue', 'collecteur de plantes', 'horticulteur', 'ethnobotaniste'], 'écologue': ['écologiste', 'environnementaliste'],
              'agronome': ['forestier', 'pépiniériste', 'pédologue'], 'médecin': ['docteur en médecine', 'pathologiste', 'anatomopathologiste', 'dermatologue', 'interniste', 'radiologue', 'urologue', 'endocrinologue', 'hématologue', 'infectiologue', 'anesthésiste', 'neuropsychiatre', 'rhumatologue', 'oto-rhino-laryngologiste', 'professeur de médecine', 'hygiéniste'],
              'psychiatre': ['pédopsychiatre'], 'archéologue': ['égyptologue', 'préhistorien', 'assyriologue'], 'anthropologue': ['ethnologue', 'ethnographe'],
              'ingénieur': ['ingenieur', 'constructeur automobile', 'mécanicien', 'roboticien'], 'aviateur': ['aéronaute', 'pilote', "pionnier de l'aviation", "pionnier allemand de l'aéronautique"],
              'alpiniste': ['grimpeur', 'himalayiste', 'sherpa'], 'navigateur': ['marin'], 'explorateur': ['conquistador', 'aventurier', 'voyageur', 'spéléologue', 'océanaute'],
              'chercheur': ['enseignant-chercheur'], 'scientifique': ['savant', 'savante', 'érudit', 'polymathe', 'encyclopédiste', 'chercheur scientifique']}
_FEMININS = {'programmeur': 'programmeuse', 'développeur': 'développeuse', 'chercheur': 'chercheuse', 'grimpeur': 'grimpeuse', 'aventurier': 'aventurière', 'voyageur': 'voyageuse',
             'pharmacien': 'pharmacienne', 'mécanicien': 'mécanicienne', 'préhistorien': 'préhistorienne', 'obstétricien': 'obstétricienne', 'biostatisticien': 'biostatisticienne',
             'enseignant-chercheur': 'enseignante-chercheuse', 'horticulteur': 'horticultrice', 'forestier': 'forestière', 'marin': 'navigatrice', 'érudit': 'érudite'}
_VAGUES = {'chercheur', 'scientifique', 'philosophe', 'architecte'}      # gardés seulement s'il n'y a rien de plus précis
_FR = []                                                               # (motif, métier masculin, féminin, forme : 'h', 'f' ou None)
for _m, _f, _ in METIERS:
    for _s in [_m] + _SYNONYMES.get(_m, []):
        _t = _FEMININS.get(_s.split(' ')[0])
        _fs = _f if _s == _m else (' '.join([_t] + _s.split(' ')[1:]) if _t else _s)
        _FR.append((plat(_s), _m, _f, 'h' if plat(_fs) != plat(_s) else None))
        if plat(_fs) != plat(_s): _FR.append((plat(_fs), _m, _f, 'f'))
_FR.sort(key=lambda x: -len(x[0]))
_FR_FORMES = {}
for _s, _m, _f, _g in _FR: _FR_FORMES.setdefault(_s, (_m, _f, _g))
_FR_RE = re.compile(r'(?<![a-z0-9-])(' + '|'.join(re.escape(s) for s in _FR_FORMES) + r')s?(?![a-z0-9]|-[a-z])')
_EN_FORMES = {}
for _m, _f, _en in METIERS:
    for _s in _en: _EN_FORMES.setdefault(plat(_s.rstrip('*')), (_m, _f))
_EN_RE = re.compile(r'(?<![a-z0-9-])(' + '|'.join(re.escape(s) for s in sorted(_EN_FORMES, key=lambda x: -len(x))) + r')s?(?![a-z0-9]|-[a-z])')

_PAS_SCIENCE = re.compile(r'(?:ingenieure? (?:du son|du mastering|de mixage)|(?:sound|audio|recording|mixing|mastering) (?:engineer|recordist)s?|(?:game|video game|jeux? video) (?:programmer|developer|designer)|(?:developpeu\w+|programmeu\w+|concepteu\w+|createu\w+) de jeux|landscape architect|architecte paysagiste|naval architect)')
INTRUS_SAVANT = motif('''nazi*|ss|sturm*|tueur en série|tueuse en série|serial killer|criminel|criminelle|criminal|convicted|meurtr*|murder*|assassin|mafia|mafieux|terror*|al-qaida|al-qaïda|al-qaeda|djihadiste|négationniste|holocaust denier|conspiration*|conspiracy|complotiste|pseudo-science*|pseudoscience*|pseudoscientifique|falsificateur|fraud*|escroc|swindler|charlatan|ufolog*|parapsycholog*|naturopath*|homéopath*|homeopath*|médecine alternative|alternative medicine|alternative practitioner|secte|cult leader|guérisseur|faith healer|spiritual*|gourou|guru|télévangéliste|televangelist|prédicateur|voyant|psychic|blackmailer|sex offender|pédophile|slave trader|négrier'''.replace('\n', '|').split('|'))
# sport, spectacle… : la personne est écartée seulement si c'est ce qu'elle est d'abord (et jamais avant 1800, où un
# astronome était souvent aussi astrologue)
INTRUS_LEGER = motif('''mannequin|fashion model|model|influence*|social media*|youtube*|youtubeur|vlogger|streamer
footballeur|footballeuse|football*|rugby*|cricketer|cricket*|basketball*|handball*|hockey*|baseball*|tennis*|cyclist|cycliste|rameur|rameuse|rower|swimmer|nageur|nageuse|athlete|athlète|olympi*|skieur|skieuse|skier|escrimeur|fencer|boxer|boxeur|catcheur|wrestler|judoka|gymnaste|gymnast|patineur|patineuse|figure skater|joueur*|joueuse*|chess player|chess master|golfeur|golfer|racing driver|pilote automobile|pilote de course|pilote de formule*|surfeur*
acteur|actrice|actor|actress|chanteur|chanteuse|singer|musician|musicien|musicienne|rapper|rappeur|guitarist*|pianiste|pianist|violin*|disc jockey|dj|record producer|producteur de musique|producteur de disques|comedian|humoriste|réalisateur|film director|filmmaker|présentateur de jeux|esotericist|ésotériste|occultist*|occultiste|astrologue|astrologer|magicien|magician|medium|théosophe|theosophist'''.replace('\n', '|').split('|'))


def _trouve(texte, regex, formes):
    x = _PAS_SCIENCE.sub(' ', plat(texte))
    return [formes[m.group(1)] for m in regex.finditer(x)]


# un métier précis contient déjà le métier général : « physicien théoricien », pas « physicien et physicien théoricien »
_ANIMAUX = {'entomologiste', 'ornithologue', 'herpétologue', 'ichtyologiste', 'primatologue'}
_COMPRIS = {
    'physicien': {'physicien théoricien'}, 'chimiste': {'biochimiste', 'géochimiste'},
    'chirurgien': {'neurochirurgien', 'chirurgien-dentiste'}, 'zoologiste': _ANIMAUX, 'microbiologiste': {'virologue', 'bactériologiste'},
    'biologiste': _ANIMAUX | {'botaniste', 'zoologiste', 'mycologue', 'microbiologiste', 'virologue', 'bactériologiste'},
    'médecin': {'chirurgien', 'neurochirurgien', 'psychiatre', 'neurologue', 'cardiologue', 'cancérologue', 'gynécologue', 'pédiatre', 'ophtalmologue'},
    'chercheur': {'scientifique'},
}


def metiers(d, de, p, sx=None):
    """Métiers scientifiques d'une personne, dans l'ordre de sa description → ([(masculin, féminin)], 'h' / 'f' / None)."""
    fr = _trouve(d, _FR_RE, _FR_FORMES) if d else []
    en = _trouve(de, _EN_RE, _EN_FORMES) if de else []
    g = sx or next((x[2] for x in fr if x[2]), None)
    if not g and d:
        x = plat(d)[:70]
        if re.search(r'\b(?:femme|autrice|directrice|professeure|ecrivaine|pionniere|militante)\b', x) or (_NAT_F.search(x) and not _NAT_H.search(x)): g = 'f'
    vus, liste = set(), []
    for x in fr + [e for e in en]:
        if x[0] not in vus:
            vus.add(x[0]); liste.append((x[0], x[1]))
    liste = [x for x in liste if x[0] not in _VAGUES] + [x for x in liste if x[0] in _VAGUES]
    if any(x[0] not in ('chercheur', 'scientifique') for x in liste):
        liste = [x for x in liste if x[0] not in ('chercheur', 'scientifique')]
    noms = {x[0] for x in liste}
    return [x for x in liste if not noms & _COMPRIS.get(x[0], set())], g


def metier_wikidata(p):
    """Métier Wikidata « mathématicien ou mathématicienne » → notre liste, ou None."""
    r = _trouve((p or '').split(' ou ')[0], _FR_RE, _FR_FORMES)
    return (r[0][0], r[0][1]) if r else None


# nationalités : anglais → (masculin, féminin) français
NATIONS = {}
for _l in '''American américain américaine;German allemand allemande;British britannique britannique;Russian russe russe;Polish polonais polonaise;Soviet soviétique soviétique;Italian italien italienne;English anglais anglaise;Hungarian hongrois hongroise;Indian indien indienne;Spanish espagnol espagnole;Australian australien australienne;Dutch néerlandais néerlandaise;Canadian canadien canadienne;Czech tchèque tchèque;Chinese chinois chinoise;Japanese japonais japonaise;Ukrainian ukrainien ukrainienne;Scottish écossais écossaise;Swedish suédois suédoise;New_Zealand néo-zélandais néo-zélandaise;Austrian autrichien autrichienne;Norwegian norvégien norvégienne;Swiss suisse suisse;Israeli israélien israélienne;Finnish finlandais finlandaise;French français française;Estonian estonien estonienne;Brazilian brésilien brésilienne;Danish danois danoise;South_African sud-africain sud-africaine;Azerbaijani azerbaïdjanais azerbaïdjanaise;Turkish turc turque;Armenian arménien arménienne;Irish irlandais irlandaise;Belarusian biélorusse biélorusse;Mexican mexicain mexicaine;Romanian roumain roumaine;Nigerian nigérian nigériane;Portuguese portugais portugaise;Belgian belge belge;Iranian iranien iranienne;Greek grec grecque;Chilean chilien chilienne;Croatian croate croate;Bulgarian bulgare bulgare;South_Korean sud-coréen sud-coréenne;Korean coréen coréenne;Argentine argentin argentine;Argentinian argentin argentine;Taiwanese taïwanais taïwanaise;Egyptian égyptien égyptienne;Latvian letton lettone;Georgian géorgien géorgienne;Ugandan ougandais ougandaise;Welsh gallois galloise;Serbian serbe serbe;Lithuanian lituanien lituanienne;Bangladeshi bangladais bangladaise;Kazakhstani kazakh kazakhe;Kazakh kazakh kazakhe;Pakistani pakistanais pakistanaise;Slovak slovaque slovaque;Indonesian indonésien indonésienne;Catalan catalan catalane;Slovene slovène slovène;Slovenian slovène slovène;Peruvian péruvien péruvienne;Persian persan persane;Colombian colombien colombienne;Venezuelan vénézuélien vénézuélienne;Filipino philippin philippine;Ghanaian ghanéen ghanéenne;Uruguayan uruguayen uruguayenne;Kenyan kényan kényane;Sri_Lankan sri-lankais sri-lankaise;Hong_Kong hongkongais hongkongaise;Puerto_Rican portoricain portoricaine;Syrian syrien syrienne;Cuban cubain cubaine;Basque basque basque;Uzbek ouzbek ouzbèke;Icelandic islandais islandaise;Iraqi irakien irakienne;Roman romain romaine;Vietnamese vietnamien vietnamienne;Thai thaïlandais thaïlandaise;Prussian prussien prussienne;Albanian albanais albanaise;Arab arabe arabe;Malaysian malaisien malaisienne;Saudi saoudien saoudienne;Moldovan moldave moldave;Moroccan marocain marocaine;Nepalese népalais népalaise;Bohemian bohémien bohémienne;Bengali bengali bengalie;Ottoman ottoman ottomane;Singaporean singapourien singapourienne;Yugoslav yougoslave yougoslave;Austro-Hungarian austro-hongrois austro-hongroise;Flemish flamand flamande;Palestinian palestinien palestinienne;Lebanese libanais libanaise;Czechoslovak tchécoslovaque tchécoslovaque;Tunisian tunisien tunisienne;Algerian algérien algérienne;Bosnian bosnien bosnienne;Macedonian macédonien macédonienne;Montenegrin monténégrin monténégrine;Luxembourgish luxembourgeois luxembourgeoise;Cypriot chypriote chypriote;Maltese maltais maltaise;Mongolian mongol mongole;Afghan afghan afghane;Jordanian jordanien jordanienne;Kuwaiti koweïtien koweïtienne;Emirati émirien émirienne;Yemeni yéménite yéménite;Sudanese soudanais soudanaise;Ethiopian éthiopien éthiopienne;Tanzanian tanzanien tanzanienne;Zimbabwean zimbabwéen zimbabwéenne;Cameroonian camerounais camerounaise;Senegalese sénégalais sénégalaise;Rwandan rwandais rwandaise;Congolese congolais congolaise;Malian malien malienne;Bolivian bolivien bolivienne;Ecuadorian équatorien équatorienne;Paraguayan paraguayen paraguayenne;Costa_Rican costaricien costaricienne;Guatemalan guatémaltèque guatémaltèque;Panamanian panaméen panaméenne;Dominican dominicain dominicaine;Jamaican jamaïcain jamaïcaine;Kyrgyz kirghize kirghize;Tajik tadjik tadjike;Turkmen turkmène turkmène;Tatar tatar tatare;Jewish juif juive;Baltic_German germano-balte germano-balte;Baltic-German germano-balte germano-balte;Silesian silésien silésienne;African-American afro-américain afro-américaine;African_American afro-américain afro-américaine;Greenlandic groenlandais groenlandaise;Faroese féroïen féroïenne;Burmese birman birmane;Cambodian cambodgien cambodgienne'''.split(';'):
    _k, _h, _f = _l.split(' ')
    NATIONS[_k.replace('_', ' ')] = (_h, _f)
_NAT = '|'.join(re.escape(k) for k in sorted(NATIONS, key=lambda x: -len(x)))
_NAT2 = re.compile(r'\b(' + _NAT + r')(?:[- ]born)?(?:[-–/ ]+(' + _NAT + r'))?\b')
_NAT_F = re.compile(r'\b(?:' + '|'.join(sorted({plat(f) for h, f in NATIONS.values() if h != f})) + r')\b')
_NAT_H = re.compile(r'\b(?:' + '|'.join(sorted({plat(h) for h, f in NATIONS.values() if h != f})) + r')\b')


def description_savant(de, liste, g, y, y2):
    """Phrase française courte pour une personne qui n'a qu'une description anglaise : « botaniste américaine (1850-1920) »."""
    i = 1 if g == 'f' else 0
    noms = [x[i] for x in liste[:3]] or ['scientifique']
    t = noms[0] if len(noms) == 1 else ', '.join(noms[:-1]) + ' et ' + noms[-1]
    m = _NAT2.search(re.sub(r'\bUniversity\b.*', '', de or ''))
    if m:
        a = NATIONS[m.group(1)][i]
        if m.group(2) and m.group(2) != m.group(1):
            a = NATIONS[m.group(2)][i] + ' d’origine ' + NATIONS[m.group(1)][1]
        t += ' ' + a
    if y and y2: t += f' ({y}-{y2})' if y > 0 else ''
    return t


def est_savant(d, de, y=None):
    """La personne est-elle décrite comme scientifique, ingénieure, exploratrice… et sans rien qui la disqualifie ?"""
    if INTRUS_SAVANT.search(plat((d or '') + ' | ' + (de or ''))): return False
    if y is None or y >= 1800:
        for texte, regex in ((d, _FR_RE), (de, _EN_RE)):
            x = _PAS_SCIENCE.sub(' ', plat(texte))
            m = INTRUS_LEGER.search(x)
            if m:
                s = regex.search(x)
                if not s or s.start() > m.start(): return False
    return bool(metiers(d, de, None)[0])


# produits stupéfiants et explosifs reconnus à leur nom chimique
DROGUE_CHIMIQUE = re.compile(r'fentan[iy]l|nitazene|lysergi|\blsd\b|(?:ch|p)minaca|pinaca|butinaca|\bjwh-|\bam-\d|nbome|cathinone|methamphet|amphetamine|amfetamine|\bdmt\b|-m[ie]pt\b|-met\b|-dipt\b|-det\b|pyrrolidino\w*phenone|tryptamine|cannabi|hydromorph|oxymorph|methadone|heroin|cocain|crack|triperoxide|nitroglycerin|trinitro|tetranitr|\brdx\b|\bsarin\b|\btabun\b|\bsoman\b|novichok|nerve agent|mustard gas|trenbol|nandrolone|boldenone|methenolone|stanozol|oxandrol|methandien|dianabol|sarms?\b')
