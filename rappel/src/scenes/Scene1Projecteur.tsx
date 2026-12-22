import { interpolate } from "remotion";
import { Camera } from "../composants/Camera";
import { Fond, Vignette } from "../composants/Fond";
import { NomObjet, Objet } from "../composants/Objets";
import { Personnage } from "../composants/Personnage";
import { Projecteur } from "../composants/Projecteur";
import { Texte } from "../composants/Texte";
import { COULEURS, REPERES, SCENES, TEXTES } from "../config";
import { DOUX, LISSE, melange, onde, prog, useTemps, zoom } from "../lib/anim";

const R = REPERES.projecteur;
const SOL = 1450;
const GRAVITE = 3000;

/** Billet, couronne, étoile, proches : place autour du personnage, puis au sol. */
const ICONES: {
  nom: NomObjet;
  x: number;
  y: number;
  solX: number;
  bas: number;
  rotation: number;
}[] = [
  { nom: "billet", x: 214, y: 1088, solX: 158, bas: 48, rotation: -9 },
  { nom: "couronne", x: 288, y: 782, solX: 370, bas: 58, rotation: 13 },
  { nom: "etoile", x: 792, y: 782, solX: 702, bas: 62, rotation: 22 },
  { nom: "proches", x: 866, y: 1088, solX: 904, bas: 60, rotation: -7 },
];

/** Le projecteur vacille de plus en plus, puis s'éteint d'un coup. */
const force = (t: number) => {
  if (t >= R.noir) return 0;
  const allumage = interpolate(t, [0, 0.45], [0.72, 1], {
    extrapolateRight: "clamp",
  });
  const d = R.noir - R.vacille;
  const vacille = interpolate(
    t,
    [0, 0.09, 0.16, 0.26, 0.34, 0.44, 0.5, 0.6, 0.66, 0.78, 0.84, 0.93, 1].map(
      (u) => R.vacille + u * d,
    ),
    [1, 0.42, 0.95, 0.88, 0.26, 0.8, 1, 0.34, 0.12, 0.74, 0.9, 0.3, 0.55],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  return allumage * vacille;
};

const Icone: React.FC<{ i: number; t: number; lumiere: number }> = ({
  i,
  t,
  lumiere,
}) => {
  const ic = ICONES[i];
  const p = prog(t, R.icones[i], 0.6, DOUX);
  if (p <= 0) return null;
  const chute = Math.max(0, t - R.noir - i * 0.055);
  const flotte = onde(t, 4.4, i * 0.27) * 8;
  const y0 = ic.y + (1 - p) * 38 + flotte;
  const arrivee = SOL + 14 - ic.bas;
  const duree = Math.sqrt((2 * (arrivee - y0)) / GRAVITE);

  // Chute libre, un petit rebond, puis l'icône s'éteint au sol
  let y = y0;
  if (chute > 0) {
    if (chute < duree) y = y0 + 0.5 * GRAVITE * chute * chute;
    else {
      const r = chute - duree;
      const v = GRAVITE * duree * 0.2;
      y = arrivee - Math.max(0, v * r - 0.5 * GRAVITE * r * r);
    }
  }
  const tombe = Math.min(1, chute / (duree * 1.25));
  const eteint = 1 - prog(chute, duree + 0.25, 0.9, LISSE);
  const eclat = chute > 0 ? 0.5 * eteint : 0.3 + 0.7 * lumiere;
  return (
    <Objet
      nom={ic.nom}
      x={melange(ic.x, ic.solX, tombe)}
      y={y}
      echelle={melange(0.78, 1, p) * (1 - 0.14 * tombe)}
      rotation={
        ic.rotation * tombe + onde(t, 5.6, i * 0.31) * 1.6 * (1 - tombe)
      }
      opacite={prog(t, R.icones[i], 0.45, LISSE) * eclat}
      halo={0.42 * (chute > 0 ? 0.3 : lumiere)}
    />
  );
};

export const Scene1Projecteur: React.FC = () => {
  const t = useTemps();
  const p = prog(t, 0, SCENES.projecteur.fin + 0.2);
  const k = zoom(1, 1.07, p);
  const lumiere = force(t);
  const dansLeNoir = prog(t, R.noir, 0.9, LISSE);
  // Après l'extinction, il reste une silhouette à peine visible
  const visible = lumiere * 0.76 + 0.24 + dansLeNoir * 0.06;

  return (
    <>
      <Fond zoom={1 + (k - 1) * 0.45} />
      <Camera zoom={k} x={540} y={1130} ecranX={540} ecranY={1130}>
        <Projecteur
          t={t}
          force={lumiere}
          couleur={COULEURS.projecteurGris}
          sol={SOL}
          boitier={0.35 + 0.65 * lumiere}
        />
        <Personnage
          x={540}
          y={SOL}
          echelle={1.06}
          souffle={onde(t, 3.6)}
          lumiere={Math.min(1, visible)}
          recueillement={prog(t, R.noir + 0.3, 1.3, LISSE) * 0.5}
        />
        {ICONES.map((ic, i) => (
          <Icone key={ic.nom} i={i} t={t} lumiere={lumiere} />
        ))}
      </Camera>
      <Vignette />
      <Texte
        texte={TEXTES.arreter}
        debut={R.texte1}
        debutMot={R.mot1}
        fin={R.noir}
        dureeSortie={0.14}
      />
      <Texte texte={TEXTES.quoi} debut={R.texte2} debutMot={R.mot2} />
    </>
  );
};
