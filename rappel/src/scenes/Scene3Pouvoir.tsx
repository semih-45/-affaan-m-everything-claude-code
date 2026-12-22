import { Camera } from "../composants/Camera";
import { Fond, Vignette } from "../composants/Fond";
import { ObjetEnPoussiere } from "../composants/Poussiere";
import { Texte } from "../composants/Texte";
import { TombeEnCoupe } from "../composants/TombeEnCoupe";
import { REPERES, SCENES, TEXTES, TRANSITION } from "../config";
import { prog, useTemps, zoom } from "../lib/anim";
import { ZOOM_ARGENT } from "./Scene2Argent";

const R = REPERES.pouvoir;
const S = SCENES.pouvoir;

/** Même décor : la caméra continue d'avancer, sans saut. */
export const ZOOM_POUVOIR = [ZOOM_ARGENT[1], ZOOM_ARGENT[1] * 1.07];

export const Scene3Pouvoir: React.FC = () => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const k = zoom(
    ZOOM_POUVOIR[0],
    ZOOM_POUVOIR[1],
    prog(t, S.debut - demi, S.fin - S.debut + 2 * demi),
  );
  return (
    <>
      <Fond zoom={1 + (k - 1) * 0.45} />
      <Camera zoom={k}>
        <TombeEnCoupe>
          <ObjetEnPoussiere
            nom="couronne"
            x={14}
            y={-142}
            debut={R.poussiere}
            demiLargeur={106}
          />
        </TombeEnCoupe>
      </Camera>
      <Vignette />
      <Texte texte={TEXTES.pouvoir} debut={R.texte} debutMot={R.mot} />
    </>
  );
};
