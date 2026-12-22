import { AbsoluteFill } from "remotion";
import { Camera } from "../composants/Camera";
import { Fond, Vignette } from "../composants/Fond";
import { Personnage } from "../composants/Personnage";
import { Projecteur } from "../composants/Projecteur";
import { Texte } from "../composants/Texte";
import { COULEURS, REPERES, TEXTES, VIDEO } from "../config";
import { DOUX, LISSE, onde, prog, useTemps, zoom } from "../lib/anim";

const R = REPERES.fin;
const SOL = 1450;

/** Le texte seul, puis le noir. */
const Avertissement: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: COULEURS.fond }}>
    <Texte
      texte={TEXTES.previent}
      debut={R.texte1}
      debutMot={R.mot1}
      fin={R.noir - 0.1}
      dureeSortie={0.1}
      haut={786}
    />
  </AbsoluteFill>
);

/** Le projecteur se rallume, doré : il est debout, vivant. */
const Vivant: React.FC = () => {
  const t = useTemps();
  const lumiere = prog(t, R.lumiere, 0.9, DOUX);
  const k = zoom(1, 1.07, prog(t, R.lumiere, VIDEO.duree - R.lumiere));
  // Il relève la tête et respire
  const releve = prog(t, R.lumiere + 0.25, 1.5, LISSE);
  return (
    <>
      <Fond zoom={1 + (k - 1) * 0.45} grille={prog(t, R.lumiere, 1.2, LISSE)} />
      <Camera zoom={k} x={540} y={1130} ecranX={540} ecranY={1130}>
        <Projecteur
          t={t}
          force={lumiere * (1 + onde(t, 3.8) * 0.03)}
          couleur={COULEURS.or}
          sol={SOL}
          boitier={lumiere}
        />
        <Personnage
          x={540}
          y={SOL}
          echelle={1.06}
          souffle={onde(t, 3.2) * 1.5}
          recueillement={0.75 * (1 - releve)}
          lumiere={lumiere}
          or={lumiere * (0.8 + onde(t, 3.8) * 0.06)}
          halo={0.3}
        />
      </Camera>
      <Vignette />
      <Texte
        texte={TEXTES.prevenus}
        debut={R.texte2}
        debutMot={R.mot2}
        couleurMot={COULEURS.or}
      />
    </>
  );
};

export const Scene7Fin: React.FC = () => {
  const t = useTemps();
  if (t < R.noir) return <Avertissement />;
  if (t < R.lumiere) {
    // Noir complet et silence total
    return <AbsoluteFill style={{ backgroundColor: COULEURS.noirComplet }} />;
  }
  return <Vivant />;
};
