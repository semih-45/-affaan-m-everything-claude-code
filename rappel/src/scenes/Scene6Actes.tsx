import { Camera } from "../composants/Camera";
import { TOMBE } from "../composants/Decor";
import { Fond, Vignette } from "../composants/Fond";
import { LumiereDoree } from "../composants/LumiereDoree";
import { NomObjet, Objet } from "../composants/Objets";
import { Texte } from "../composants/Texte";
import { TombeEnCoupe } from "../composants/TombeEnCoupe";
import { COULEURS, REPERES, SCENES, TEXTES, TRANSITION } from "../config";
import { DOUX, LISSE, melange, onde, prog, useTemps, zoom } from "../lib/anim";

const R = REPERES.actes;
const S = SCENES.actes;

/** Les actes, en arc au-dessus de la tombe. */
const ACTES: { nom: NomObjet; x: number; y: number }[] = [
  { nom: "parole", x: -374, y: -100 },
  { nom: "don", x: -242, y: -270 },
  { nom: "coeur", x: 0, y: -340 },
  { nom: "repas", x: 242, y: -270 },
  { nom: "proches", x: 374, y: -100 },
];
const TAILLE = 0.8;
const DUREE_SORTIE = 1.6;

/**
 * Trajet de la tombe jusqu'à l'arc : l'icône monte d'abord dans la lumière,
 * puis s'écarte en passant au-dessus de la pierre.
 */
const trajet = (i: number, s: number) => {
  const { x, y } = ACTES[i];
  const cote = Math.abs(x) / 374;
  const courbe = (a: number, b: number, c: number, d: number) => {
    const q = 1 - s;
    return (
      q * q * q * a + 3 * q * q * s * b + 3 * q * s * s * c + s * s * s * d
    );
  };
  return {
    x: courbe(x * 0.12, x * 0.14, x * 0.98, x),
    y: courbe(TOMBE.haut + 96, melange(0, -330, cote), y - 230 * cote ** 2, y),
  };
};

const Acte: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const debut = R.icones[i];
  const p = prog(t, debut, DUREE_SORTIE, DOUX);
  if (p <= 0) return null;
  const pos = trajet(i, p);
  const pose = prog(t, debut + DUREE_SORTIE * 0.6, 0.8, LISSE);
  // Traînée de lumière, qui s'efface quand l'icône arrive
  const trainee = Array.from({ length: 22 }, (_, k) =>
    trajet(i, Math.max(0, p - 0.34 + (k / 21) * 0.34)),
  );
  return (
    <>
      <path
        d={`M${trainee.map((q) => `${q.x.toFixed(1)},${q.y.toFixed(1)}`).join(" L")}`}
        fill="none"
        stroke={COULEURS.or}
        strokeWidth={5}
        strokeLinecap="round"
        filter="url(#flou-6)"
        opacity={0.6 * (1 - prog(t, debut + 0.35, 0.6, LISSE))}
      />
      <Objet
        nom={ACTES[i].nom}
        x={pos.x}
        y={pos.y + onde(t, 4.6, i * 0.21) * 5 * pose}
        echelle={TAILLE * melange(0.25, 1, prog(t, debut, 1, DOUX))}
        couleur={COULEURS.or}
        opacite={prog(t, debut, 0.3, LISSE)}
        halo={0.55}
      />
    </>
  );
};

export const Scene6Actes: React.FC = () => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const p = prog(t, S.debut - demi, S.fin - S.debut + 2 * demi);
  const k = zoom(0.97, 1.045, p);
  // Le doré n'existe pas avant « Et tes actes »
  const or = prog(t, R.lumiere, 0.9, DOUX) * (1 + onde(t, 3.4) * 0.04);
  return (
    <>
      <Fond zoom={1 + (k - 0.97) * 0.45} />
      <Camera zoom={k} ecranY={972}>
        <TombeEnCoupe or={Math.min(1, or)}>
          <LumiereDoree t={t} force={or} />
          {ACTES.map((_, i) => (
            <Acte key={i} i={i} t={t} />
          ))}
        </TombeEnCoupe>
      </Camera>
      <Vignette />
      <Texte
        texte={TEXTES.toi}
        debut={R.texte1}
        debutMot={R.mot1}
        fin={R.lumiere - 0.34}
      />
      <Texte
        texte={TEXTES.actes}
        debut={R.texte2}
        debutMot={R.mot2}
        couleurPetit={COULEURS.or}
        couleurMot={COULEURS.or}
      />
    </>
  );
};
