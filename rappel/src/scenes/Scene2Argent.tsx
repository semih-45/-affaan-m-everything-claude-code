import { Camera } from "../composants/Camera";
import { Fond, Vignette } from "../composants/Fond";
import { ObjetEnPoussiere } from "../composants/Poussiere";
import { Texte } from "../composants/Texte";
import { TombeEnCoupe } from "../composants/TombeEnCoupe";
import { REPERES, SCENES, TEXTES, TRANSITION } from "../config";
import { prog, useTemps, zoom } from "../lib/anim";

const R = REPERES.argent;
const S = SCENES.argent;

/** Zoom de départ et d'arrivée : la scène 3 reprend exactement là. */
export const ZOOM_ARGENT = [1, 1.07];

export const Scene2Argent: React.FC = () => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const k = zoom(
    ZOOM_ARGENT[0],
    ZOOM_ARGENT[1],
    prog(t, S.debut - demi, S.fin - S.debut + 2 * demi),
  );
  return (
    <>
      <Fond zoom={1 + (k - 1) * 0.45} />
      <Camera zoom={k}>
        <TombeEnCoupe>
          <ObjetEnPoussiere
            nom="pile"
            x={22}
            y={-144}
            debut={R.poussiere}
            demiLargeur={130}
          />
        </TombeEnCoupe>
      </Camera>
      <Vignette />
      <Texte texte={TEXTES.argent} debut={R.texte} debutMot={R.mot} />
    </>
  );
};
