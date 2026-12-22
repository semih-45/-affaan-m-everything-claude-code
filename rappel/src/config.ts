/**
 * RAPPEL — tout ce qui se règle est ici : textes, couleurs, minutage, sons.
 *
 * Tous les temps sont en secondes, comptés depuis le début de la vidéo :
 * ce sont les mêmes que ceux affichés dans l'aperçu (npm run dev).
 */

/* ------------------------------------------------------------------ */
/* FORMAT                                                              */
/* ------------------------------------------------------------------ */

export const VIDEO = { largeur: 1080, hauteur: 1920, ips: 30, duree: 43 };

/** Zone sûre du texte (px). */
export const MARGES = { cotes: 60, haut: 240, bas: 380 };

/* ------------------------------------------------------------------ */
/* COULEURS                                                            */
/* ------------------------------------------------------------------ */

export const COULEURS = {
  fond: "#030303",
  noirComplet: "#000000",
  blanc: "#FFFFFF",

  // Personnages : dégradé blanc vers gris clair
  corpsHaut: "#FFFFFF",
  corpsMilieu: "#F1F1F1",
  corpsBas: "#B9B9B9",

  // Terre en coupe : gris très foncé
  terreHaut: "#2A2A2A",
  terreMilieu: "#181818",
  terreBas: "#090909",
  tertreHaut: "#474747",
  tertreBas: "#2C2C2C",
  cailloux: ["#2E2E2E", "#383838", "#444444"],

  contourTombe: "#808080",
  projecteurGris: "#BDBDBD",

  // Interdit avant « Et tes actes », puis réservé à cette phrase et à la fin
  or: "#E2BA6E",
};

/** Grain très léger : évite les bandes dans les dégradés sombres (0 = aucun). */
export const GRAIN = 5;

/** Grille de points blancs du fond. */
export const GRILLE = { pas: 48, rayon: 1.7, opacite: 0.09 };

/* ------------------------------------------------------------------ */
/* TEXTES À L'ÉCRAN                                                    */
/* ------------------------------------------------------------------ */

export const TYPO = {
  police: "Montserrat",
  petiteLigne: { taille: 64, graisse: 600, interlettrage: "0.02em" },
  // Taille de 110 à 170 px, donnée texte par texte (960 px de large au maximum)
  motCle: { graisse: 800, interlettrage: "0.02em" },
  etiquette: { taille: 64, graisse: 800 },
};

export const TEXTES = {
  arreter: { petit: "UN JOUR, TOUT VA", mot: "S'ARRÊTER.", taille: 150 },
  quoi: { petit: "IL TE RESTERA", mot: "QUOI ?", taille: 170 },
  argent: { petit: "OÙ EST TON", mot: "ARGENT ?", taille: 166 },
  pouvoir: { petit: "OÙ EST TON", mot: "POUVOIR ?", taille: 154 },
  arrogance: { petit: "OÙ EST TON", mot: "ARROGANCE ?", taille: 118 },
  egaux: "TOUS ÉGAUX",
  famille: { petit: "OÙ EST TA", mot: "FAMILLE ?", taille: 166 },
  amis: { petit: "OÙ SONT TES", mot: "AMIS ?", taille: 170 },
  repartis: { petit: "ILS SONT", mot: "REPARTIS.", taille: 164 },
  toi: { petit: "IL NE RESTE QUE", mot: "TOI.", taille: 170 },
  actes: { petit: "ET TES", mot: "ACTES.", taille: 170 },
  previent: { petit: "LA MORT NE", mot: "PRÉVIENT PAS.", taille: 114 },
  prevenus: { petit: "MAIS ALLAH NOUS A", mot: "PRÉVENUS.", taille: 150 },
};

/* ------------------------------------------------------------------ */
/* VOIX                                                                */
/* ------------------------------------------------------------------ */

/**
 * public/voix.mp3, transcrite mot par mot.
 *
 * Chaque phrase est jouée telle quelle ; seuls les silences ENTRE les phrases
 * ont été ouverts pour laisser vivre les images (et tenir le noir de 1,5 s).
 *
 *  source : début et fin de la phrase dans voix.mp3
 *  place  : moment où elle démarre dans la vidéo  ← pour la déplacer, changer ici
 *  mots   : début de chaque mot utile dans voix.mp3
 */
export const VOIX = {
  jour: {
    texte: "Un jour, tout va s'arrêter.",
    source: [0, 2.3],
    place: 0.5,
    mots: { un: 0.11, tout: 1.065, arreter: 1.36, fin: 1.96 },
  },
  quoi: {
    texte: "Et là, il te restera quoi ?",
    source: [2.8, 5.1],
    place: 3.5,
    mots: { et: 2.98, il: 3.6, quoi: 4.2, fin: 4.7 },
  },
  argent: {
    texte: "Où est ton argent ?",
    source: [5.55, 7.0],
    place: 6.2,
    mots: { ou: 5.71, argent: 6.12, fin: 6.655 },
  },
  pouvoir: {
    texte: "Où est ton pouvoir ?",
    source: [7.35, 9.05],
    place: 10.2,
    mots: { ou: 7.52, pouvoir: 7.98, fin: 8.765 },
  },
  arrogance: {
    texte: "Où est ton arrogance ?",
    source: [9.1, 11.3],
    place: 14.2,
    mots: { ou: 9.23, arrogance: 9.9, fin: 10.935 },
  },
  famille: {
    texte: "Où est ta famille ?",
    source: [11.4, 13.35],
    place: 18.7,
    mots: { ou: 11.56, famille: 12.3, fin: 13.09 },
  },
  amis: {
    texte: "Où sont tes amis ?",
    source: [13.36, 15.45],
    place: 20.75,
    mots: { ou: 13.485, amis: 14.36, fin: 14.995 },
  },
  accompagne: {
    texte: "Ils t'ont accompagné jusqu'ici.",
    source: [15.55, 17.9],
    place: 22.9,
    mots: { ils: 15.695, jusquici: 16.66, fin: 17.425 },
  },
  repartis: {
    texte: "Puis ils sont repartis.",
    source: [18.05, 20.4],
    place: 25.4,
    mots: { puis: 18.2, ils: 18.905, repartis: 19.26, fin: 20.025 },
  },
  toi: {
    texte: "Il ne reste que toi.",
    source: [20.42, 22.45],
    place: 29.3,
    mots: { il: 20.54, toi: 21.47, fin: 21.955 },
  },
  actes: {
    texte: "Et tes actes.",
    source: [22.52, 24.3],
    place: 31.4,
    mots: { et: 22.67, actes: 23.02, fin: 23.765 },
  },
  previent: {
    texte: "La mort ne prévient pas.",
    source: [24.46, 26.27],
    place: 35.25,
    mots: { la: 24.61, previent: 25.35, fin: 26.2 },
  },
  prevenus: {
    texte: "Mais Allah nous a prévenus.",
    source: [26.8, 29.2],
    place: 38.57,
    mots: { mais: 26.835, prevenus: 28.02, fin: 28.7 },
  },
};

/** Moment de la vidéo où un mot est prononcé. */
const dit = (
  phrase: { source: number[]; place: number },
  instantSource: number,
) => phrase.place + (instantSource - phrase.source[0]);

/* ------------------------------------------------------------------ */
/* SCÈNES                                                              */
/* ------------------------------------------------------------------ */

export const SCENES = {
  projecteur: { debut: 0, fin: 6 },
  argent: { debut: 6, fin: 10 },
  pouvoir: { debut: 10, fin: 14 },
  arrogance: { debut: 14, fin: 18.5 },
  famille: { debut: 18.5, fin: 29 },
  actes: { debut: 29, fin: 35 },
  fin: { debut: 35, fin: 43 },
};

/** Fondu flou entre deux scènes. */
export const TRANSITION = { duree: 0.4, flou: 22 };

/** Entrée et sortie des textes. */
export const TEXTE_ANIM = { entree: 0.5, montee: 34, sortie: 0.3 };

/** L'objet s'efface de gauche à droite, les particules s'envolent. */
export const POUSSIERE = { duree: 1.3, particules: 300, vie: [0.8, 1.55] };

/** Repères à l'intérieur des scènes, calés sur la voix. */
export const REPERES = {
  projecteur: {
    // billet, couronne, étoile, proches
    icones: [0.3, 0.68, 1.06, 1.44],
    vacille: 2.42,
    noir: 3.06, // le projecteur s'éteint : bruit sourd, les icônes tombent
    texte1: dit(VOIX.jour, VOIX.jour.mots.un),
    mot1: dit(VOIX.jour, VOIX.jour.mots.arreter),
    texte2: dit(VOIX.quoi, VOIX.quoi.mots.il),
    mot2: dit(VOIX.quoi, VOIX.quoi.mots.quoi),
  },
  argent: {
    texte: dit(VOIX.argent, VOIX.argent.mots.ou),
    mot: dit(VOIX.argent, VOIX.argent.mots.argent),
    poussiere: dit(VOIX.argent, VOIX.argent.mots.fin) - 0.1,
  },
  pouvoir: {
    texte: dit(VOIX.pouvoir, VOIX.pouvoir.mots.ou),
    mot: dit(VOIX.pouvoir, VOIX.pouvoir.mots.pouvoir),
    poussiere: dit(VOIX.pouvoir, VOIX.pouvoir.mots.fin) - 0.2,
  },
  arrogance: {
    texte: dit(VOIX.arrogance, VOIX.arrogance.mots.ou),
    mot: dit(VOIX.arrogance, VOIX.arrogance.mots.arrogance),
    recul: { debut: 14.25, duree: 2.9 },
    etiquette: dit(VOIX.arrogance, VOIX.arrogance.mots.fin) + 0.25,
  },
  famille: {
    texte1: dit(VOIX.famille, VOIX.famille.mots.ou),
    mot1: dit(VOIX.famille, VOIX.famille.mots.famille),
    texte2: dit(VOIX.amis, VOIX.amis.mots.ou),
    mot2: dit(VOIX.amis, VOIX.amis.mots.amis),
    finTexte2: dit(VOIX.accompagne, VOIX.accompagne.mots.ils) + 0.1,
    texte3: dit(VOIX.repartis, VOIX.repartis.mots.ils),
    mot3: dit(VOIX.repartis, VOIX.repartis.mots.repartis),
  },
  actes: {
    texte1: dit(VOIX.toi, VOIX.toi.mots.il),
    mot1: dit(VOIX.toi, VOIX.toi.mots.toi),
    lumiere: dit(VOIX.actes, VOIX.actes.mots.et), // premier doré de la vidéo
    texte2: dit(VOIX.actes, VOIX.actes.mots.et),
    mot2: dit(VOIX.actes, VOIX.actes.mots.actes),
    // parole, don, cœur, repas partagé, proches : les bords sortent d'abord,
    // le cœur en dernier, pour que les icônes ne se croisent pas
    icones: [0.4, 0.8, 1.2, 1, 0.6].map(
      (delai) => dit(VOIX.actes, VOIX.actes.mots.et) + delai,
    ),
  },
  fin: {
    texte1: dit(VOIX.previent, VOIX.previent.mots.la),
    mot1: dit(VOIX.previent, VOIX.previent.mots.previent),
    noir: 37.05, // noir complet et silence total pendant 1,5 s
    lumiere: 38.55, // le projecteur doré s'allume
    texte2: dit(VOIX.prevenus, VOIX.prevenus.mots.mais),
    mot2: dit(VOIX.prevenus, VOIX.prevenus.mots.prevenus),
  },
};

/* ------------------------------------------------------------------ */
/* LES CINQ PROCHES (scène 5)                                          */
/* ------------------------------------------------------------------ */

/** Rythme de la marche : sert à l'image ET au bruit des pas. */
export const MARCHE = { pas: 0.34, duree: 1.45, distance: 290 };

/**
 * x : position autour de la tombe · taille : 1 = adulte
 * depart : moment où la personne s'en va · sens : -1 gauche, 1 droite
 * derriere : debout derrière le tertre
 */
export const PROCHES = [
  { x: -462, taille: 1.0, depart: 25.15, sens: -1, derriere: false },
  { x: -92, taille: 0.95, depart: 26.95, sens: -1, derriere: true },
  { x: 108, taille: 1.02, depart: 26.35, sens: 1, derriere: true },
  { x: 312, taille: 0.92, depart: 25.75, sens: 1, derriere: false },
  { x: 496, taille: 0.98, depart: 24.55, sens: 1, derriere: false },
];

/* ------------------------------------------------------------------ */
/* SONS                                                                */
/* ------------------------------------------------------------------ */

/**
 * Fichiers et volumes (1 = niveau d'origine). Tous fabriqués par : npm run sons
 * Leurs places suivent les repères ci-dessus : rien d'autre à recaler.
 */
export const SONS = {
  voix: { fichier: "voix-mix.wav", volume: 1 },
  coupSourd: { fichier: "coup-sourd.wav", volume: 1 },
  pas: { fichier: "pas-{n}.wav", volume: 1 },
  rafale: { fichier: "rafale.wav", volume: 1 },
  vent: {
    fichier: "vent.wav",
    volume: 1,
    /** Force du vent au fil de la vidéo : [seconde, niveau] */
    force: [
      [0, 0],
      [1.4, 0.55],
      [3, 0.55],
      [3.5, 0.35],
      [6.2, 1],
      [18.5, 0.85],
      [24.6, 0.7],
      [28.4, 1],
      [31.5, 0.75],
      [33, 0.5],
      [35.4, 0.4],
      [36.2, 0.32],
      [37, 0],
    ],
    /** Ensuite, silence total : plus aucun bruitage jusqu'à la fin. */
    fin: 37,
  },
};
