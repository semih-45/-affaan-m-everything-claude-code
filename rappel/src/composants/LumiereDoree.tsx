import { useMemo } from "react";
import { random } from "remotion";
import { COULEURS } from "../config";
import { onde } from "../lib/anim";
import { TOMBE } from "./Decor";

/** Demi-largeurs en bas et en haut : larges et pâles, étroites et vives. */
const NAPPES = [
  { pied: 250, sommet: 400, opacite: 0.5 },
  { pied: 175, sommet: 270, opacite: 0.5 },
  { pied: 95, sommet: 150, opacite: 0.45 },
];

/** La lumière qui monte de la tombe vers le ciel, avec quelques grains dorés. */
export const LumiereDoree: React.FC<{ t: number; force: number }> = ({
  t,
  force,
}) => {
  const grains = useMemo(
    () =>
      Array.from({ length: 70 }, (_, i) => ({
        u: random(`or-u-${i}`) * 2 - 1,
        v: random(`or-v-${i}`),
        r: 1 + random(`or-r-${i}`) * 2,
        o: 0.25 + random(`or-o-${i}`) * 0.55,
        vitesse: 0.09 + random(`or-s-${i}`) * 0.12,
        phase: random(`or-p-${i}`),
      })),
    [],
  );
  if (force <= 0.003) return null;
  const bas = TOMBE.haut + 20;
  const haut = -470;
  const cadre = {
    x: -700,
    y: haut - 60,
    width: 1400,
    height: bas - haut + 260,
  };
  return (
    <g opacity={force} style={{ mixBlendMode: "screen" }}>
      <defs>
        <linearGradient
          id="montee-or"
          gradientUnits="userSpaceOnUse"
          x1={0}
          y1={bas}
          x2={0}
          y2={haut}
        >
          {/* Décroissance douce, jusqu'à rien juste sous le texte */}
          <stop offset="0" stopColor="#FFF" stopOpacity={0.5} />
          <stop offset=".2" stopColor="#FFF" stopOpacity={0.33} />
          <stop offset=".42" stopColor="#FFF" stopOpacity={0.18} />
          <stop offset=".64" stopColor="#FFF" stopOpacity={0.08} />
          <stop offset=".84" stopColor="#FFF" stopOpacity={0.022} />
          <stop offset="1" stopColor="#FFF" stopOpacity={0} />
        </linearGradient>
        <mask
          id="masque-or"
          maskUnits="userSpaceOnUse"
          style={{ maskType: "alpha" }}
          {...cadre}
        >
          {NAPPES.map(({ pied, sommet, opacite }) => (
            <path
              key={pied}
              d={`M${-pied},${bas} L${pied},${bas} L${sommet},${haut} L${-sommet},${haut} Z`}
              fill="url(#montee-or)"
              filter="url(#flou-52)"
              opacity={opacite}
            />
          ))}
        </mask>
      </defs>
      <rect {...cadre} fill={COULEURS.or} mask="url(#masque-or)" />
      {grains.map((g, i) => {
        const v = (g.v + t * g.vitesse) % 1;
        const y = bas + (haut - bas) * v;
        const demi = 220 + 170 * v;
        return (
          <circle
            key={i}
            cx={g.u * demi * 0.9 + onde(t, 4.2, g.phase) * 10}
            cy={y}
            r={g.r}
            fill={COULEURS.or}
            opacity={g.o * Math.sin(v * Math.PI)}
          />
        );
      })}
    </g>
  );
};
