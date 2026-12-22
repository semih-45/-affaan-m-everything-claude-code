import { Audio } from "@remotion/media";
import { interpolate, staticFile, useVideoConfig } from "remotion";
import { PROCHES, REPERES, SONS, VOIX } from "../config";

const TENU = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

/** Une phrase de la voix, jouée telle quelle à sa place. */
const Phrase: React.FC<{
  nom: string;
  source: number[];
  place: number;
}> = ({ nom, source, place }) => {
  const { fps } = useVideoConfig();
  const duree = Math.round((source[1] - source[0]) * fps);
  return (
    <Audio
      name={`Voix · ${nom}`}
      src={staticFile(SONS.voix.fichier)}
      from={Math.round(place * fps)}
      trimBefore={Math.round(source[0] * fps)}
      durationInFrames={duree}
      // Bords adoucis : le fond de la pièce n'apparaît pas d'un coup
      volume={(image) =>
        interpolate(image, [0, 1, duree - 4, duree - 1], [0.4, 1, 1, 0], TENU) *
        SONS.voix.volume
      }
    />
  );
};

/** Un bruitage lancé à un moment précis. */
const Bruitage: React.FC<{
  nom: string;
  fichier: string;
  volume: number;
  debut: number;
}> = ({ nom, fichier, volume, debut }) => {
  const { fps } = useVideoConfig();
  return (
    <Audio
      name={nom}
      src={staticFile(fichier)}
      from={Math.round(debut * fps)}
      volume={volume}
    />
  );
};

/** Toute la bande-son. Aucune musique, et plus aucun bruitage après le noir. */
export const Sons: React.FC = () => {
  const { fps } = useVideoConfig();
  const { vent, rafale, coupSourd, pas } = SONS;
  return (
    <>
      {Object.values(VOIX).map(({ texte, source, place }) => (
        <Phrase key={texte} nom={texte} source={source} place={place} />
      ))}

      <Audio
        name="Vent"
        src={staticFile(vent.fichier)}
        durationInFrames={Math.round(vent.fin * fps)}
        volume={(image) =>
          interpolate(
            image / fps,
            vent.force.map(([t]) => t),
            vent.force.map(([, niveau]) => niveau),
            TENU,
          ) * vent.volume
        }
      />
      {/* Le souffle se lève juste avant que la poussière parte */}
      <Bruitage
        nom="Rafale · argent"
        {...rafale}
        debut={REPERES.argent.poussiere - 0.2}
      />
      <Bruitage
        nom="Rafale · pouvoir"
        {...rafale}
        debut={REPERES.pouvoir.poussiere - 0.2}
      />
      <Bruitage
        nom="Coup sourd"
        {...coupSourd}
        debut={REPERES.projecteur.noir}
      />
      {PROCHES.map(({ depart }, i) => (
        <Bruitage
          key={depart}
          nom={`Pas · ${i + 1}`}
          fichier={pas.fichier.replace("{n}", String(i + 1))}
          volume={pas.volume}
          debut={depart}
        />
      ))}
    </>
  );
};
