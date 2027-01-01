/* ============================================================
   BURTOS — LE DRONE : contenu et minutage de la publicité
   Après modification : node outils/apercu.js x0.5 5 12 20   (images d'essai)
                        node outils/rendu.js                 (rendu 4K vertical)
   ============================================================ */
window.BURTOS = {
  ips: 30,
  obturateur: .5,            // ouverture de l'obturateur (fraction de l'image) pour le flou de mouvement

  // ---- Musique : tout le montage est calé sur cette grille ----
  // « Sem Tempo » (super slowed) : 97,469 battements par minute, drop à 19,732 s dans le morceau.
  // La vidéo commence à 11,063 s du morceau, sur un coup de basse : le drop tombe à 8,669 s dans la vidéo.
  musique: { bpm: 97.469, drop: 8.669, debutDansLeMorceau: 11.063 },
  dureeTemps: 42,            // la vidéo s'arrête 42 temps après le drop (≈ 34,5 s)

  // accents du morceau : [temps musical, force] -> coup de zoom, secousse, aberration, lumière
  accents: [[-14, .6], [-12, .8], [-8.5, .6], [-8, .8], [-5, .6],
            [0, 1], [4, 1], [7.5, .6], [8, 1], [12, 1], [15, .6], [15.5, .6], [16, 1], [20, 1], [23.5, .6], [24, 1], [28, 1], [31, .7], [31.5, .7], [32, 1], [36, 1], [39.5, .5], [40, .8]],
  pulsations: [[-14, -5, .7], [0, 41, 1]],        // petite pulsation sur chaque temps : [premier, dernier, force]

  // ---- Burgers : [identifiant, nom (une ligne par élément), couche au-dessus de laquelle la caméra passe] ----
  burgers: [
    { id: 'le-big-states', nom: ['LE BIG', 'STATES'], fond: 'times' },
    { id: 'le-spicy', nom: ['LE', 'SPICY'], fond: 'braise' },
    { id: 'le-montagnard', nom: ['LE', 'MONTAGNARD'], fond: 'neige' },
    { id: 'le-mac-10', nom: ['LE', 'MAC-10'], fond: 'or' },
  ],
  // ---- Tacos : [identifiant, décor flou derrière] (titres, positions et légendes : src/scenes/tacos.js) ----
  tacos: [
    { id: 'poulet-merguez', fond: 'rose' },
    { id: 'steak-poulet', fond: 'bleu' },
    { id: 'cordon-bleu-tenders', fond: 'violet' },
    { id: 'steak-tenders', fond: 'jaune' },
  ],
};
