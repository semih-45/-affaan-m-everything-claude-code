/* ============================================================
   BURTOS 3D — CONTENU DE LA PUBLICITÉ
   Textes, produits, conversation, communes, coordonnées et minutage.
   Après modification : node outils/apercu.js h 5 12 20   (images d'essai)
                        node outils/rendu.js h            (rendu 4K)
   ============================================================ */
window.BURTOS3D = {
  ips: 30,

  // ---- Musique : tout le montage est calé sur cette grille ----
  // BRODYAGA FUNK (Eternxlkz) : 129,2 BPM, drop à 19,958 s dans le morceau.
  // La vidéo commence à 9,558 s du morceau, donc le drop tombe à 10,40 s dans la vidéo.
  musique: { bpm: 129.933, drop: 10.40, debutDansLeMorceau: 9.568 },   // tempo mesuré sur le morceau (et non 129,2)
  dureeTemps: 52,            // la vidéo s'arrête 52 temps après le drop (≈ 34,4 s au total)

  // ---- Effets calés sur la musique (positions en temps musicaux, 0 = drop) ----
  // accents du morceau : [temps, force] -> coup de zoom, secousse, aberration chromatique, éclat
  accents: [[-19.94, .6], [-8.4, .5], [-0.5, .7], [0, 1], [0.5, .5], [1, .9], [5, .85], [8.5, .5], [9, .85], [13, .85], [17, .85], [21, .85], [24.5, .5], [25, .85],
            [31.5, 1], [32, .85], [32.5, .8], [33, .85], [37, .85], [40.5, .5], [41, 1], [45, .85], [48.5, .5], [49, .85]],
  pulsations: { debut: 1, fin: 51, sauf: [[28.6, 31.4]], force: .14 },   // petite pulsation sur chaque temps (sauf pendant la coupure)
  // ralentis rythmiques : [premier temps, dernier temps, vitesse au moment du temps (1 = normal)]
  // l'image ralentit juste après chaque temps puis accélère pour retomber pile sur le suivant
  ralentis: [[4, 6, .4, 'doux'], [9, 16, .45, 'doux'], [16, 28, .5, 'doux'], [40, 52, .35]],   // 'doux' : vitesse continue, sans à-coup
  attenuation: [[4, 28, 0, .5]],   // menu et téléphone : pas de coup de zoom / rotation / secousse (aucun effet de coupure), lumière adoucie
  // coupes de cadrage sur les temps : [premier temps, dernier temps, [[échelle, décalage x, décalage y] (en fraction de l'image), ...]]
  coupes: [],   // aucune : pendant le bullet time, la caméra suit le burger en continu (un recadrage sec casserait le ralenti)

  marque: {
    logo: 'assets/logo/logo-disque.png',
    nom: 'BURTOS',
  },

  // ---- Scène 1 : dans l'espace ----
  intro: [
    'BURTOS VOUS ACCOMPAGNE',
    'TOUTES LES NUITS | *DE* *20H* *À* *5H*',
    'AVEC UN LARGE CHOIX | DE *TACOS* & *BURGERS*',
  ],
  orleans: { nom: 'ORLÉANS', coord: '47.90° N · 1.91° E' },

  // ---- Tour de burgers (de bas en haut) puis explosion sur le drop ----
  // le 3e (au milieu de la tour) est le burger que la caméra suit au ralenti pendant l'explosion : le Big States
  tour: ['le-montagnard', 'le-burtos', 'le-big-states', 'le-spicy', 'le-mac-10'],

  // ---- Interface de sélection ----
  produits: [
    { id: 'steak-tenders',       nom: 'STEAK TENDERS',        type: 'TACOS',  prix: 8 },
    { id: 'le-spicy',            nom: 'LE SPICY',             type: 'BURGER', prix: 8 },
    { id: 'le-big-states',       nom: 'LE BIG STATES',        type: 'BURGER', prix: 8 },
    { id: 'poulet-merguez',      nom: 'POULET MERGUEZ',       type: 'TACOS',  prix: 8 },
    { id: 'le-montagnard',       nom: 'LE MONTAGNARD',        type: 'BURGER', prix: 8 },
    { id: 'cordon-bleu-tenders', nom: 'CORDON BLEU TENDERS',  type: 'TACOS',  prix: 8 },
    { id: 'le-mac-10',           nom: 'LE MAC-10',            type: 'BURGER', prix: 8 },
    { id: 'steak-poulet',        nom: 'STEAK POULET',         type: 'TACOS',  prix: 8 },
    { id: 'le-burtos',           nom: 'LE BURTOS',            type: 'BURGER', prix: 8 },
  ],
  selection: ['steak-tenders', 'le-spicy'],   // ajoutés au panier, dans cet ordre
  details: {                                   // composition affichée dans l'interface (d'après le menu)
    'steak-tenders': 'Steak 90 g, 2 tenders, sauce fromagère maison, algérienne et Biggy',
    'le-spicy': 'Steaks 2 × 65 g, jalapeños, oignons frits, bacon de bœuf',
  },
  interface: { titre: 'MENU DE NUIT', horaires: '20H — 5H', ajouter: 'AJOUTER AU PANIER', commander: 'COMMANDER', panier: 'PANIER' },
  devise: '€',

  // ---- Conversation (téléphone) ----
  contact: { nom: 'BUR-TOS', statut: 'En ligne · livraison de nuit', heure: '23:47' },
  conversation: [
    { de: 'client', texte: "Bonjour, j'aimerais commander sur Orléans 🙏" },
    { de: 'burtos', texte: "Bonsoir ! Oui bien sûr 😁 Je vous laisse m'envoyer votre adresse, notre équipe sera là d'ici 10 à 15 minutes 🛵" },
    { de: 'client', position: { titre: 'Position partagée', lieu: 'Place du Martroi, Orléans' } },
  ],

  // ---- Carte des livraisons ----
  carte: {
    titre: 'LIVRAISON SUR ORLÉANS',
    sousTitre: 'ET SES AGGLOMÉRATIONS',
    proches: ['ORLÉANS', 'SAINT-JEAN-DE-LA-RUELLE', 'SARAN', 'FLEURY-LES-AUBRAIS', 'SAINT-JEAN-DE-BRAYE', 'LA SOURCE'],
    loin: ['BOULAY-LES-BARRES', 'PATAY', 'ARTENAY', 'JARGEAU', 'CHÂTEAUNEUF-SUR-LOIRE', "SAINT-MARTIN-D'ABBAT", 'SANDILLON', 'LA FERTÉ-SAINT-AUBIN'],
    rayon: "JUSQU'À *30* *KM*",
    // position des étiquettes : [angle en degrés (0 = à droite, 90 = au-dessus), longueur du trait en px]
    etiquettes: {
      'ORLÉANS': [90, 34], 'SARAN': [150, 46], 'FLEURY-LES-AUBRAIS': [62, 54], 'SAINT-JEAN-DE-BRAYE': [8, 42],
      'SAINT-JEAN-DE-LA-RUELLE': [195, 52], 'LA SOURCE': [-35, 46],
      'BOULAY-LES-BARRES': [185, 40], 'PATAY': [150, 46], 'ARTENAY': [70, 44], 'JARGEAU': [-60, 52],
      'CHÂTEAUNEUF-SUR-LOIRE': [62, 58], "SAINT-MARTIN-D'ABBAT": [-28, 44], 'SANDILLON': [-125, 50], 'LA FERTÉ-SAINT-AUBIN': [-25, 40],
    },
    etiquettesVertical: {   // format 9:16 (écran étroit) : étiquettes plutôt au-dessus / en dessous
      'SAINT-JEAN-DE-BRAYE': [-60, 60], 'FLEURY-LES-AUBRAIS': [90, 60], 'SARAN': [150, 50], 'SAINT-JEAN-DE-LA-RUELLE': [200, 40], 'LA SOURCE': [-90, 40],
      'PATAY': [180, 40], 'BOULAY-LES-BARRES': [180, 40], 'ARTENAY': [90, 40], 'JARGEAU': [-90, 60], 'CHÂTEAUNEUF-SUR-LOIRE': [90, 90],
      "SAINT-MARTIN-D'ABBAT": [-90, 112], 'SANDILLON': [-150, 50], 'LA FERTÉ-SAINT-AUBIN': [-90, 30],
    },
    minimum: 'Un minimum de commande peut vous être demandé selon la distance.',
    source: 'Données cartographiques © IGN – BD TOPO',
  },

  // ---- Final ----
  final: [
    'BURTOS VOUS ACCOMPAGNE',
    'POUR VOS | *ENVIES* *DE* *NUIT*',
    'DE *20H* JUSQU\'À *5H* | DU MATIN',
  ],
  coordonnees: { telephone: '06 42 55 24 72', snapchat: 'BUR-TOS45' },
  credits: 'Terre : Solar System Scope (CC BY 4.0)',
};
