import { Pierre, Terre, Tertre, Tombe, ECART } from "./Decor";

const SEULE = [-1, 0, 1];

/**
 * Le décor complet vu en coupe. `derriere` est dessiné derrière la pierre et
 * le tertre, `children` devant.
 */
export const TombeEnCoupe: React.FC<{
  /** Numéros des tombes à dessiner (0 = celle du personnage) */
  tombes?: number[];
  /** Portion de sol à garnir de cailloux */
  sol?: number[];
  /** Épaisseur des lignes, compensée quand la caméra recule */
  trait?: number;
  /** Visibilité des tombes voisines (0 à 1) */
  voisines?: number;
  /** Garnit aussi le sous-sol profond (vue large) */
  profond?: boolean;
  /** Halo blanc du personnage */
  halo?: number;
  /** Lumière dorée dans la tombe (0 à 1) */
  or?: number;
  derriere?: React.ReactNode;
  children?: React.ReactNode;
}> = ({
  tombes = [0],
  sol = SEULE,
  trait = 1,
  voisines = 1,
  profond = false,
  halo = 0.3,
  or = 0,
  derriere,
  children,
}) => (
  <>
    {/* Lueur très douce derrière le tertre, pour le détacher du noir */}
    <ellipse
      cx={0}
      cy={-60}
      rx={560}
      ry={330}
      fill="url(#lueur-blanche)"
      opacity={0.13}
    />
    {derriere}
    {tombes.map((n) => (
      <g key={n} opacity={n === 0 ? 1 : voisines}>
        <Pierre x={n * ECART} trait={trait} />
      </g>
    ))}
    <Terre rangees={sol} tombes={tombes} trait={trait} profond={profond} />
    {tombes.map((n) => (
      <g key={n} opacity={n === 0 ? 1 : voisines}>
        <Tombe x={n * ECART} trait={trait} halo={halo} or={or} />
      </g>
    ))}
    {tombes.map((n) => (
      <g key={n} opacity={n === 0 ? 1 : voisines}>
        <Tertre x={n * ECART} trait={trait} />
      </g>
    ))}
    {children}
  </>
);
