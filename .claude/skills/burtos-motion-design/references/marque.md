# Identité BURTOS

Source de vérité pour les textes : `burtos-3d/config/contenu.js`. Si l'utilisateur donne une autre
information (horaires, prix, zone), suivez-le et mettez la config à jour.

## L'entreprise

- Livraison de nuit de tacos et de burgers, à Orléans et dans son agglomération, jusqu'à 30 km.
- Ouvert tous les soirs de 20h à 5h du matin. Un minimum de commande peut être demandé selon la distance.
- Commandes par messages ; l'équipe livre « d'ici 10 à 15 minutes » (conversation de la pub).
- Écran final : téléphone **06 42 55 24 72**, Snapchat **BUR-TOS45**.

## Apparence

- Logo : `assets/logo/logo-disque.png` (disque jaune « BUR-TOS — LIVRAISON DE NUIT »).
  Le nom s'écrit BURTOS dans les phrases et BUR-TOS sur le logo, les pains et le contact.
- Couleurs (`src/style.css`) : jaune `#FFD21A`, ambre `#FFB300`, orange `#FF7A00`, sur un noir profond ;
  lumières chaudes dorées (flash d'accent `0xffc640`), nuit bleutée dans l'espace.
- Polices (`assets/polices/`) : Montserrat 900 italique pour les titres (`Mont`), Rajdhani pour les
  éléments d'interface (`Raj`), Inter pour les écrans de téléphone, Bangers disponible.
- Textes à l'écran en capitales ; dans la config, `|` force un retour à la ligne et `*mot*` met le mot en
  jaune lumineux (ex. `'DE *20H* JUSQU\'À *5H* | DU MATIN'`).
- Ambiance : la nuit à Orléans, premium, gourmand, énergique ; la Terre de nuit, la ville en 3D (vrais
  bâtiments IGN), des burgers qui volent au ralenti, des écrans soignés.

## Produits (`assets/produits/<id>.png`, détourés, fond transparent)

Les photos montrent des burgers « éclatés » (étages séparés), pains marqués BUR-TOS.

| id | Nom | Type | Ce qu'on voit / composition |
|---|---|---|---|
| le-burtos | LE BURTOS | burger | cornichons, cheddar fondu, double steak, sauce |
| le-big-states | LE BIG STATES | burger | double steak cheddar, bacon de bœuf, oignons frits en rondelles (onion rings), sauce |
| le-spicy | LE SPICY | burger | steaks 2 × 65 g, jalapeños, oignons frits, bacon de bœuf |
| le-montagnard | LE MONTAGNARD | burger | — |
| le-mac-10 | LE MAC-10 | burger | — |
| steak-tenders | STEAK TENDERS | tacos | steak 90 g, 2 tenders, sauce fromagère maison, algérienne et Biggy |
| poulet-merguez | POULET MERGUEZ | tacos | — |
| cordon-bleu-tenders | CORDON BLEU TENDERS | tacos | — |
| steak-poulet | STEAK POULET | tacos | — |

Prix affichés dans l'interface : 8 € (config `produits`). Pour un nouveau produit : photo détourée avec
`outils/detourer.py` (BiRefNet), même nom de fichier que l'`id`, puis ajout dans `produits`.

## Voix off actuelle (enregistrement de l'utilisateur)

1. « La nuit tombe sur Orléans, mais chez Burtos, la gourmandise ne dort jamais. » — espace
2. « Tacos généreux et burgers gourmands, » — la tour, avant le drop
3. « il y a de quoi satisfaire toutes les envies, même au milieu de la nuit. » — menu
4. « Une petite faim, quelques messages suffisent, notre équipe s'occupe du reste. » — téléphone
5. « Livraison également disponible sur Orléans et ses agglomérations, jusqu'à 30 km, un minimum de
   commande selon la distance. » — carte
6. « Burtos, disponible de 20h jusqu'à 5h tous les soirs. » — final

Pour une nouvelle vidéo, l'utilisateur enregistre lui-même sa voix off ; recaler le tableau `VOIX` de
`outils/audio.py` (début, fin dans l'enregistrement, position dans la vidéo) sur les nouvelles scènes.
