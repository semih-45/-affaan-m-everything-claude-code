import { useMemo } from "react";
import { random } from "remotion";
import { COULEURS } from "../config";
import { onde } from "../lib/anim";

/**
 * Projecteur : le boîtier en haut, le faisceau, la flaque de lumière au sol
 * et quelques poussières en suspension.
 */
export const Projecteur: React.FC<{
  t: number;
  /** 0 = éteint, 1 = allumé */
  force: number;
  couleur: string;
  sol: number; // y du sol
  haut?: number; // y de la lentille
  boitier?: number; // visibilité du boîtier, même éteint
}> = ({ t, force, couleur, sol, haut = 186, boitier = 1 }) => {
  const grains = useMemo(
    () =>
      Array.from({ length: 46 }, (_, i) => ({
        u: random(`faisceau-u-${i}`) * 2 - 1,
        v: random(`faisceau-v-${i}`),
        r: 0.9 + random(`faisceau-r-${i}`) * 1.7,
        o: 0.18 + random(`faisceau-o-${i}`) * 0.4,
        vitesse: 7 + random(`faisceau-s-${i}`) * 13,
        phase: random(`faisceau-p-${i}`),
      })),
    [],
  );
  const h = sol - haut;
  const faisceau = (petit: number, grand: number) =>
    `M${540 - petit},${haut} L${540 + petit},${haut} L${540 + grand},${sol} A${grand},${grand * 0.17} 0 0 1 ${540 - grand},${sol} Z`;

  const cadre = { x: -100, y: haut - 140, width: 1280, height: h + 360 };

  return (
    <g>
      <defs>
        <linearGradient
          id="faisceau"
          gradientUnits="userSpaceOnUse"
          x1={0}
          y1={haut}
          x2={0}
          y2={sol + 40}
        >
          {/* Vif près de la lampe, plus léger derrière le texte */}
          <stop offset="0" stopColor="#FFF" stopOpacity={0.6} />
          <stop offset=".05" stopColor="#FFF" stopOpacity={0.34} />
          <stop offset=".13" stopColor="#FFF" stopOpacity={0.2} />
          <stop offset=".45" stopColor="#FFF" stopOpacity={0.18} />
          <stop offset="1" stopColor="#FFF" stopOpacity={0.11} />
        </linearGradient>
        {/* La couleur passe à travers ce masque : la teinte reste stable */}
        <mask
          id="masque-faisceau"
          maskUnits="userSpaceOnUse"
          style={{ maskType: "alpha" }}
          {...cadre}
        >
          <path
            d={faisceau(34, 372)}
            fill="url(#faisceau)"
            filter="url(#flou-34)"
            opacity={0.75}
          />
          <path
            d={faisceau(26, 300)}
            fill="url(#faisceau)"
            filter="url(#flou-14)"
            opacity={0.7}
          />
        </mask>
        <radialGradient id="flaque">
          <stop offset="0" stopColor={couleur} stopOpacity={0.62} />
          <stop offset=".55" stopColor={couleur} stopOpacity={0.3} />
          <stop offset="1" stopColor={couleur} stopOpacity={0} />
        </radialGradient>
      </defs>

      {force > 0.005 ? (
        <g opacity={force}>
          <rect {...cadre} fill={couleur} mask="url(#masque-faisceau)" />
          <ellipse cx={540} cy={sol + 4} rx={390} ry={70} fill="url(#flaque)" />
          {grains.map((g, i) => {
            const v = (((g.v + (t * g.vitesse) / h) % 1) + 1) % 1;
            const y = haut + 40 + v * (h - 40);
            const demi = 26 + (300 - 26) * v;
            const x = 540 + g.u * demi * 0.86 + onde(t, 5, g.phase) * 9;
            return (
              <circle
                key={i}
                cx={x}
                cy={y}
                r={g.r}
                fill={couleur}
                opacity={g.o * Math.sin(v * Math.PI)}
              />
            );
          })}
        </g>
      ) : null}

      {/* Boîtier du projecteur */}
      {boitier > 0.01 ? (
        <g
          opacity={boitier}
          transform={`translate(540 ${haut})`}
          strokeLinejoin="round"
          strokeLinecap="round"
        >
          <path
            d="M0,-320 L0,-86"
            stroke={couleur}
            strokeWidth={5}
            fill="none"
          />
          <path
            d="M-30,-86 L30,-86 L36,-22 L46,-4 L-46,-4 L-36,-22 Z"
            fill={COULEURS.fond}
            stroke={couleur}
            strokeWidth={5}
          />
          <ellipse
            cx={0}
            cy={-2}
            rx={40}
            ry={7}
            fill={couleur}
            opacity={0.12 + force * 0.88}
          />
          {force > 0.005 ? (
            <ellipse
              cx={0}
              cy={2}
              rx={74}
              ry={26}
              fill={couleur}
              opacity={force * 0.6}
              filter="url(#flou-14)"
            />
          ) : null}
        </g>
      ) : null}
    </g>
  );
};
