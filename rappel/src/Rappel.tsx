import { loadFont } from "@remotion/fonts";
import { AbsoluteFill, Sequence, staticFile, useVideoConfig } from "remotion";
import { Definitions } from "./composants/Definitions";
import { FonduFlou } from "./composants/FonduFlou";
import { Grain } from "./composants/Grain";
import { Sons } from "./composants/Sons";
import { COULEURS, SCENES, TRANSITION, TYPO } from "./config";
import { Scene1Projecteur } from "./scenes/Scene1Projecteur";
import { Scene2Argent } from "./scenes/Scene2Argent";
import { Scene3Pouvoir } from "./scenes/Scene3Pouvoir";
import { Scene4Arrogance } from "./scenes/Scene4Arrogance";
import { Scene5Famille } from "./scenes/Scene5Famille";
import { Scene6Actes } from "./scenes/Scene6Actes";
import { Scene7Fin } from "./scenes/Scene7Fin";

// Police variable : un seul fichier pour SemiBold et ExtraBold
loadFont({
  family: TYPO.police,
  url: staticFile("fonts/Montserrat-latin.woff2"),
  weight: "100 900",
});

const LISTE = [
  {
    nom: "1 · Le projecteur",
    temps: SCENES.projecteur,
    Scene: Scene1Projecteur,
  },
  { nom: "2 · L'argent", temps: SCENES.argent, Scene: Scene2Argent },
  { nom: "3 · Le pouvoir", temps: SCENES.pouvoir, Scene: Scene3Pouvoir },
  { nom: "4 · L'arrogance", temps: SCENES.arrogance, Scene: Scene4Arrogance },
  {
    nom: "5 · La famille, les amis",
    temps: SCENES.famille,
    Scene: Scene5Famille,
  },
  { nom: "6 · Les actes", temps: SCENES.actes, Scene: Scene6Actes },
  { nom: "7 · Prévenus", temps: SCENES.fin, Scene: Scene7Fin },
];

export const Rappel: React.FC = () => {
  const { fps, durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: COULEURS.fond }}>
      <Definitions />
      {LISTE.map(({ nom, temps, Scene }, i) => {
        // Chaque scène déborde d'une demi-transition de chaque côté
        const demi = TRANSITION.duree / 2;
        const de = Math.max(0, Math.round((temps.debut - demi) * fps));
        const a = Math.min(
          durationInFrames,
          Math.round((temps.fin + demi) * fps),
        );
        return (
          // from = trimBefore : à l'intérieur, le temps reste celui de la vidéo
          <Sequence
            key={nom}
            name={nom}
            from={de}
            trimBefore={de}
            durationInFrames={a - de}
          >
            <FonduFlou
              debut={temps.debut}
              fin={temps.fin}
              premiere={i === 0}
              derniere={i === LISTE.length - 1}
            >
              <Scene />
            </FonduFlou>
          </Sequence>
        );
      })}
      <Grain />
      <Sons />
    </AbsoluteFill>
  );
};
