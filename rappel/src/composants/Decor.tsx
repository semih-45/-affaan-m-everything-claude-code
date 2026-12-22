import { useMemo } from "react";
import { random } from "remotion";
import { COULEURS as C } from "../config";
import { PersonnageCouche } from "./Personnage";

/**
 * La tombe vue en coupe. Repère du décor : x = 0 au milieu de la tombe,
 * y = 0 au niveau du sol, y positif sous la terre.
 */
export const TOMBE = { largeur: 600, haut: 232, hauteur: 200, rayon: 34 };
export const TERTRE = { demi: 262, hauteur: 86 };
/** Distance entre deux tombes de la rangée */
export const ECART = 700;

const LARGEUR_SOL = 3400;

/** Relief léger du sol, pour éviter une ligne de règle. */
export const relief = (x: number) =>
  Math.sin(x / 97 + 1.3) * 3.2 +
  Math.sin(x / 41 + 0.4) * 1.6 +
  Math.sin(x / 233) * 3.4;

const ligneSol = (de: number, a: number) => {
  const pts: string[] = [];
  for (let x = de; x < a; x += 20) pts.push(`${x},${relief(x).toFixed(2)}`);
  pts.push(`${a},${relief(a).toFixed(2)}`);
  return pts.join(" L");
};
const LIGNE_SOL = ligneSol(-LARGEUR_SOL, LARGEUR_SOL);

/** Contour visible du sol : interrompu sous chaque tertre. */
const contourSol = (tombes: number[]) => {
  const demi = TERTRE.demi - 16;
  const bords = [...tombes].sort((a, b) => a - b).map((n) => n * ECART);
  const morceaux: string[] = [];
  let x = -LARGEUR_SOL;
  for (const c of bords) {
    morceaux.push(`M${ligneSol(x, c - demi)}`);
    x = c + demi;
  }
  morceaux.push(`M${ligneSol(x, LARGEUR_SOL)}`);
  return morceaux.join(" ");
};

type Caillou = {
  x: number;
  y: number;
  rx: number;
  ry: number;
  rot: number;
  teinte: string;
  clair: number;
};

/** Petits cailloux, jamais sur une tombe ni les uns sur les autres. */
const cailloux = (rangees: number[], profond: boolean): Caillou[] => {
  const liste: Caillou[] = [];
  for (const rang of rangees) {
    const centre = rang * ECART;
    // `profond` ajoute une couche plus bas, de plus en plus clairsemée
    for (let i = 0; i < (profond ? 170 : 92); i++) {
      const g = `caillou-${rang}-${i}`;
      const x = centre + (random(g + "x") - 0.5) * ECART;
      const y =
        i < 92
          ? 26 + Math.pow(random(g + "y"), 0.85) * 1080
          : 1060 + Math.pow(random(g + "y"), 1.7) * 2200;
      const rx = 3 + Math.pow(random(g + "r"), 2.4) * 17;
      const marge = rx + 20;
      const dansTombe =
        Math.abs(x - centre) < TOMBE.largeur / 2 + marge &&
        y > TOMBE.haut - marge &&
        y < TOMBE.haut + TOMBE.hauteur + marge;
      if (dansTombe) continue;
      if (liste.some((c) => Math.hypot(c.x - x, c.y - y) < c.rx + rx + 9)) {
        continue;
      }
      liste.push({
        x,
        y,
        rx,
        ry: rx * (0.62 + random(g + "e") * 0.24),
        rot: (random(g + "a") - 0.5) * 70,
        teinte: C.cailloux[Math.floor(random(g + "t") * C.cailloux.length)],
        clair: 0.1 + random(g + "c") * 0.16,
      });
    }
  }
  return liste;
};

export const Terre: React.FC<{
  /** Portions de sol à garnir de cailloux */
  rangees?: number[];
  /** Numéros des tombes : le contour du sol s'interrompt sous leur tertre */
  tombes?: number[];
  /** Épaisseur des lignes, compensée quand la caméra recule */
  trait?: number;
  /** Garnit aussi le sous-sol profond (vue large) */
  profond?: boolean;
}> = ({ rangees = [-1, 0, 1], tombes = [0], trait = 1, profond = false }) => {
  const pierres = useMemo(() => cailloux(rangees, profond), [rangees, profond]);
  return (
    <g>
      <path
        d={`M${LIGNE_SOL} L${LARGEUR_SOL},5200 L${-LARGEUR_SOL},5200 Z`}
        fill="url(#terre)"
      />
      {/* Couches de terre */}
      <g fill="none" stroke="#FFF" strokeLinecap="round">
        {[96, 520, 742, 1010].map((y, i) => (
          <path
            key={y}
            d={`M${Array.from({ length: 86 }, (_, k) => {
              const x = -LARGEUR_SOL + k * 80;
              return `${x},${(y + Math.sin(x / (190 + i * 60) + i * 2) * 11 + Math.sin(x / 83 + i) * 4).toFixed(1)}`;
            }).join(" L")}`}
            strokeWidth={2.4 * trait}
            strokeOpacity={0.05 - i * 0.008}
          />
        ))}
      </g>
      {pierres.map((c, i) => (
        <g key={i} transform={`translate(${c.x} ${c.y}) rotate(${c.rot})`}>
          <ellipse rx={c.rx} ry={c.ry} fill={c.teinte} />
          <path
            d={`M${-c.rx * 0.62},${-c.ry * 0.36} Q0,${-c.ry * 1.05} ${c.rx * 0.62},${-c.ry * 0.36}`}
            fill="none"
            stroke="#FFF"
            strokeOpacity={c.clair}
            strokeWidth={Math.max(1.2, c.rx * 0.14)}
            strokeLinecap="round"
          />
        </g>
      ))}
      {/* Ligne du sol */}
      <path
        d={contourSol(tombes)}
        fill="none"
        stroke="#FFF"
        strokeOpacity={0.3}
        strokeWidth={3 * trait}
        strokeLinejoin="round"
      />
    </g>
  );
};

/** Terre retournée au-dessus de la tombe, puis la tombe elle-même. */
export const Tombe: React.FC<{
  x?: number;
  trait?: number;
  halo?: number;
  /** Lumière dorée dans la tombe (0 à 1) */
  or?: number;
}> = ({ x = 0, trait = 1, halo = 0.3, or = 0 }) => {
  const { largeur, haut, hauteur, rayon } = TOMBE;
  const mottes = useMemo(
    () =>
      Array.from({ length: 34 }, (_, i) => ({
        x: (random(`motte-x-${i}`) - 0.5) * (largeur - 50),
        y: 24 + random(`motte-y-${i}`) * (haut - 48),
        r: 2 + random(`motte-r-${i}`) * 4.5,
        o: 0.05 + random(`motte-o-${i}`) * 0.1,
      })),
    [largeur, haut],
  );
  return (
    <g transform={`translate(${x} 0)`}>
      <path
        d={`M${-largeur / 2 + 6},4 L${largeur / 2 - 6},4 L${largeur / 2},${haut + 30} L${-largeur / 2},${haut + 30} Z`}
        fill="url(#fosse)"
      />
      {mottes.map((m, i) => (
        <circle
          key={i}
          cx={m.x}
          cy={m.y}
          r={m.r}
          fill="#FFF"
          fillOpacity={m.o}
        />
      ))}
      <path
        d={`M${-largeur / 2 + 6},16 L${-largeur / 2},${haut} M${largeur / 2 - 6},16 L${largeur / 2},${haut}`}
        stroke="#FFF"
        strokeOpacity={0.13}
        strokeWidth={2.6 * trait}
        strokeDasharray="10 14"
        strokeLinecap="round"
      />

      <rect
        x={-largeur / 2}
        y={haut}
        width={largeur}
        height={hauteur}
        rx={rayon}
        fill="url(#fond-tombe)"
      />
      {or > 0.01 ? (
        <ellipse
          cx={0}
          cy={haut + hauteur * 0.62}
          rx={largeur * 0.5}
          ry={hauteur * 0.62}
          fill="url(#lueur-or)"
          opacity={or}
        />
      ) : null}
      <PersonnageCouche x={2} y={haut + hauteur - 5} halo={halo} or={or} />
      <rect
        x={-largeur / 2}
        y={haut}
        width={largeur}
        height={hauteur}
        rx={rayon}
        fill="none"
        stroke={C.contourTombe}
        strokeWidth={5 * trait}
      />
      {or > 0.01 ? (
        <rect
          x={-largeur / 2}
          y={haut}
          width={largeur}
          height={hauteur}
          rx={rayon}
          fill="none"
          stroke={C.or}
          strokeWidth={5 * trait}
          opacity={or}
        />
      ) : null}
    </g>
  );
};

/** Hauteur du tertre à la position u (-1 à 1) : sommet large, bords doux. */
const bosse = (u: number) => {
  const c = Math.cos((u * Math.PI) / 2);
  return Math.pow(c, 1.7 - 0.8 * c);
};

/** Profil du tertre, un peu irrégulier. */
const PROFIL_TERTRE = (() => {
  const { demi, hauteur } = TERTRE;
  const pts: string[] = [];
  for (let i = 0; i <= 64; i++) {
    const u = -1 + (2 * i) / 64;
    const h = bosse(u);
    const grain =
      (Math.sin(u * 19 + 1) * 1.8 + Math.sin(u * 41) * 1.1) *
      Math.min(1, h * 2.4);
    pts.push(
      `${(u * demi).toFixed(1)},${(-h * hauteur + grain + 2).toFixed(1)}`,
    );
  }
  return pts;
})();

/** Pierre simple, sans inscription ni symbole. */
export const Pierre: React.FC<{ x?: number; trait?: number }> = ({
  x = 0,
  trait = 1,
}) => (
  <g transform={`translate(${x - 206} 0)`}>
    <path
      d="M-39,12 L-39,-92 A39,41 0 0 1 39,-92 L39,12 Z"
      fill="url(#pierre)"
      stroke="#FFF"
      strokeWidth={5 * trait}
      strokeLinejoin="round"
    />
    <path
      d="M-24,-88 A24,26 0 0 1 -4,-111"
      fill="none"
      stroke="#FFF"
      strokeOpacity={0.3}
      strokeWidth={3 * trait}
      strokeLinecap="round"
    />
  </g>
);

export const Tertre: React.FC<{ x?: number; trait?: number }> = ({
  x = 0,
  trait = 1,
}) => {
  const grains = useMemo(
    () =>
      Array.from({ length: 30 }, (_, i) => {
        const u = (random(`grain-x-${i}`) - 0.5) * 1.72;
        const haut = bosse(u) * TERTRE.hauteur;
        return {
          x: u * TERTRE.demi,
          y: -haut * random(`grain-y-${i}`) * 0.86 + 2,
          r: 1.6 + random(`grain-r-${i}`) * 3.4,
          o: 0.08 + random(`grain-o-${i}`) * 0.16,
        };
      }),
    [],
  );
  return (
    <g transform={`translate(${x} 0)`}>
      {/* Base opaque : rien de ce qui est derrière ne transparaît au raccord */}
      <path
        d={`M${PROFIL_TERTRE.join(" L")} L${TERTRE.demi},6 L${-TERTRE.demi},6 Z`}
        fill={C.terreHaut}
      />
      <path
        d={`M${PROFIL_TERTRE.join(" L")} L${TERTRE.demi},26 L${-TERTRE.demi},26 Z`}
        fill="url(#tertre)"
      />
      {grains.map((g, i) => (
        <circle
          key={i}
          cx={g.x}
          cy={g.y}
          r={g.r}
          fill="#FFF"
          fillOpacity={g.o}
        />
      ))}
      <path
        d={`M${PROFIL_TERTRE.join(" L")}`}
        fill="none"
        stroke="url(#lisere-tertre)"
        strokeWidth={3.6 * trait}
        strokeLinejoin="round"
      />
    </g>
  );
};
