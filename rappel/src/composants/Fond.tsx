import { AbsoluteFill } from "remotion";
import { COULEURS, GRILLE } from "../config";

/**
 * Fond noir et grille de points blancs.
 * La grille suit la caméra de loin (parallaxe) pour donner de la profondeur.
 */
export const Fond: React.FC<{
  zoom?: number;
  x?: number;
  y?: number;
  grille?: number; // 0 = pas de grille, 1 = grille normale
}> = ({ zoom = 1, x = 0, y = 0, grille = 1 }) => {
  const pas = GRILLE.pas;
  return (
    <AbsoluteFill style={{ backgroundColor: COULEURS.fond }}>
      <svg
        width="1080"
        height="1920"
        viewBox="0 0 1080 1920"
        style={{ position: "absolute", opacity: grille }}
      >
        <defs>
          <pattern
            id="grille"
            width={pas}
            height={pas}
            patternUnits="userSpaceOnUse"
            patternTransform={`translate(${540 + x} ${960 + y}) scale(${zoom}) translate(${-pas / 2} ${-pas / 2})`}
          >
            <circle
              cx={pas / 2}
              cy={pas / 2}
              r={GRILLE.rayon}
              fill="#FFF"
              fillOpacity={GRILLE.opacite}
            />
          </pattern>
        </defs>
        <rect width="1080" height="1920" fill="url(#grille)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Bords assombris, posés sur l'image mais sous le texte. */
export const Vignette: React.FC<{ force?: number }> = ({ force = 1 }) => (
  <AbsoluteFill
    style={{
      opacity: force,
      background:
        "radial-gradient(ellipse 78% 66% at 50% 47%, rgba(0,0,0,0) 45%, rgba(0,0,0,.42) 74%, rgba(0,0,0,.9) 112%)",
    }}
  />
);
