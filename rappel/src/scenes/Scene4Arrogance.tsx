import { Camera } from "../composants/Camera";
import { Etiquette } from "../composants/Etiquette";
import { Fond, Vignette } from "../composants/Fond";
import { Texte } from "../composants/Texte";
import { TombeEnCoupe } from "../composants/TombeEnCoupe";
import { REPERES, SCENES, TEXTES, TRANSITION } from "../config";
import { LISSE, melange, prog, useTemps, zoom } from "../lib/anim";
import { ZOOM_POUVOIR } from "./Scene3Pouvoir";

const R = REPERES.arrogance;
const S = SCENES.arrogance;
const TOMBES = [-3, -2, -1, 0, 1, 2, 3];
const ZOOM_RANGEE = 0.288;

/** La caméra recule : la tombe n'est qu'une parmi d'autres, toutes identiques. */
export const Scene4Arrogance: React.FC = () => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const recul = prog(t, R.recul.debut, R.recul.duree, LISSE);
  // Un très lent recul continue après le grand mouvement : jamais d'arrêt
  const lent = prog(t, S.debut - demi, S.fin - S.debut + 2 * demi);
  const k = zoom(ZOOM_POUVOIR[1], ZOOM_RANGEE, recul) * zoom(1, 0.94, lent);
  // Les lignes s'épaississent un peu quand on s'éloigne, pour rester lisibles
  const trait = Math.max(1, Math.pow(1 / k, 0.5));
  return (
    <>
      <Fond zoom={melange(1.065, 0.8, recul) * zoom(1, 0.98, lent)} />
      <Camera zoom={k} ecranY={melange(930, 905, recul)}>
        <TombeEnCoupe
          tombes={TOMBES}
          sol={TOMBES}
          trait={trait}
          profond
          voisines={prog(t, S.debut + 0.2, 0.7, LISSE)}
        />
      </Camera>
      <Vignette force={melange(1, 0.8, recul)} />
      <Texte texte={TEXTES.arrogance} debut={R.texte} debutMot={R.mot} />
      <Etiquette debut={R.etiquette} haut={1122}>
        {TEXTES.egaux}
      </Etiquette>
    </>
  );
};
