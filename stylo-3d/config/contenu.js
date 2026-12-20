/* VENDEZ-MOI CE STYLO — tout le contenu modifiable : durée, couleurs, textes et minutage (secondes). */
window.STYLO = {
  duree: 35,
  couleurs: { creme: '#F4EDE2', menthe: '#3EE6B0', encre: '#1F2A33' },

  // sous-titres en bas de l'écran : [mot, instant où il apparaît], fin = disparition de la phrase
  soustitres: [
    { mots: [['VENDEZ-MOI', .45], ['CE', 1.05], ['STYLO.', 1.35]], fin: 3.7 },
    { mots: [['C’EST', 5.6], ['UN', 5.84], ['SUPER', 6.0], ['STYLO', 6.22]], fin: 6.47 },
    { mots: [['POUR', 6.5], ['LES', 6.72], ['PROFESSIONNELS', 6.9]], fin: 7.37 },
    { mots: [['ENCRE', 7.4], ['HAUT', 7.66], ['DE', 7.86], ['GAMME', 7.98]], fin: 8.45 },
    { mots: [['ÉCRIS-MOI', 14.65], ['TON', 15.08], ['NOM', 15.32]], fin: 15.78 },
    { mots: [['SUR', 15.82], ['CETTE', 16.02], ['SERVIETTE.', 16.3]], fin: 17.05 },
  ],

  // bulles de dialogue dans la 3D
  bulles: {
    vendeur: [[['C’EST UN', 'SUPER STYLO'], 5.6], [['POUR LES', 'PROFESSIONNELS'], 6.5], [['ENCRE', 'HAUT DE GAMME'], 7.4]],
    gris: [8.35, 8.5, 8.65], eclats: [8.9, 9.1, 9.3],
    ami: [['ÉCRIS-MOI TON NOM', 'SUR CETTE SERVIETTE.'], 14.6, 17.05],
    question: 18.15,
  },

  // typographie animée (scène 5) : [mot, instant, classe]
  typo: [
    { debut: 26.35, fin: 29.15, lignes: [[['ON', 26.4], ['NE', 26.62]], [['VEND', 26.84], ['PAS', 27.1]], [['UN', 27.45], ['STYLO.', 27.7]]], barre: [28.35, 2] },
    { debut: 29.55, fin: 32.2, lignes: [[['ON', 29.6], ['CRÉE', 29.88]], [['LE', 30.3]], [['BESOIN.', 30.6, 'grand fort']]] },
  ],

  temps: {
    urgence: { sablier: 19.55, carte: 20.25, courbe: 20.6, puces: [21.0, 21.65], titre: 23.0, souligne: 23.85, sortie: 25.75 },
    logo: 32.45,
  },
};
