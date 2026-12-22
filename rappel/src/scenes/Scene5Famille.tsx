import { Camera } from "../composants/Camera";
import { relief } from "../composants/Decor";
import { Fond, Vignette } from "../composants/Fond";
import { Personnage } from "../composants/Personnage";
import { Texte } from "../composants/Texte";
import { TombeEnCoupe } from "../composants/TombeEnCoupe";
import {
  MARCHE,
  PROCHES,
  REPERES,
  SCENES,
  TEXTES,
  TRANSITION,
} from "../config";
import { LISSE, melange, onde, prog, useTemps, zoom } from "../lib/anim";

const R = REPERES.famille;
const S = SCENES.famille;

/** Une personne : recueillie devant la tombe, puis elle s'en va à pied. */
const Proche: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const p = PROCHES[i];
  const dt = t - p.depart;
  const versTombe = p.x < 10 ? 1 : -1;

  // La famille s'éclaire quand on la nomme, puis les amis
  const famille = p.derriere || i === 3;
  const nomme = prog(t, (famille ? R.mot1 : R.mot2) - 0.1, 0.5, LISSE);

  if (dt <= 0) {
    return (
      <Personnage
        x={p.x}
        y={relief(p.x) + 2}
        echelle={1.06 * p.taille}
        recueillement={1}
        sens={versTombe}
        souffle={onde(t, 4, i * 0.23)}
        rotation={versTombe * 0.8 + onde(t, 6.4, i * 0.31) * 0.4}
        lumiere={melange(0.58, 1, nomme)}
        halo={0.26}
      />
    );
  }

  const avance = prog(dt, 0, MARCHE.duree);
  // Départ progressif, puis allure régulière
  const chemin = avance < 0.3 ? (avance * avance) / 0.6 : avance - 0.15;
  const x = p.x + (p.sens * MARCHE.distance * chemin) / 0.85;
  const elan = prog(dt, 0, 0.3, LISSE);
  const seRetourne = prog(dt, 0, 0.4, LISSE);
  return (
    <Personnage
      x={x}
      y={relief(x) + 2}
      // Elle s'éloigne : un peu plus petite, un peu plus sombre
      echelle={1.06 * p.taille * (1 - 0.06 * avance)}
      recueillement={melange(1, 0.45, seRetourne)}
      sens={melange(versTombe, p.sens, seRetourne)}
      rotation={melange(versTombe * 0.8, p.sens * 1.6, seRetourne)}
      // Le pied se pose tous les MARCHE.pas, en même temps que son bruit
      pas={dt / MARCHE.pas + 0.5}
      elan={elan}
      lumiere={1 - 0.35 * avance}
      halo={0.26}
      opacite={1 - prog(avance, 0.24, 0.5, LISSE)}
    />
  );
};

export const Scene5Famille: React.FC = () => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const p = prog(t, S.debut - demi, S.fin - S.debut + 2 * demi);
  const k = zoom(0.78, 0.84, p);
  const indices = PROCHES.map((_, i) => i);
  return (
    <>
      <Fond zoom={0.9 + (k - 0.78) * 0.5} />
      <Camera zoom={k}>
        <TombeEnCoupe
          derriere={indices
            .filter((i) => PROCHES[i].derriere)
            .map((i) => (
              <Proche key={i} i={i} t={t} />
            ))}
        >
          {indices
            .filter((i) => !PROCHES[i].derriere)
            .map((i) => (
              <Proche key={i} i={i} t={t} />
            ))}
        </TombeEnCoupe>
      </Camera>
      <Vignette />
      <Texte
        texte={TEXTES.famille}
        debut={R.texte1}
        debutMot={R.mot1}
        fin={R.texte2 - 0.32}
      />
      <Texte
        texte={TEXTES.amis}
        debut={R.texte2}
        debutMot={R.mot2}
        fin={R.finTexte2}
      />
      <Texte texte={TEXTES.repartis} debut={R.texte3} debutMot={R.mot3} />
    </>
  );
};
