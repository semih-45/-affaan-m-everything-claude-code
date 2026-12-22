import { COULEURS } from "../config";

/**
 * Les objets : contour de 5 px, intérieur noir.
 * Chaque objet est une liste de tracés, réutilisée par la poussière pour
 * faire partir les particules exactement du contour.
 */

export type Trace = {
  d: string;
  /** Épaisseur en px (5 par défaut ; les détails intérieurs sont plus fins) */
  epaisseur?: number;
  opacite?: number;
  /** Petit point plein */
  plein?: boolean;
};

const cercle = (x: number, y: number, r: number) =>
  `M${x - r},${y} A${r},${r} 0 1 1 ${x + r},${y} A${r},${r} 0 1 1 ${x - r},${y} Z`;

/** Cercle vu en perspective : demi-axes (ax, ay) et (bx, by). */
const ellipse = (
  x: number,
  y: number,
  ax: number,
  ay: number,
  bx: number,
  by: number,
) => {
  const k = 0.5523;
  const p = (a: number, b: number) =>
    `${(x + a * ax + b * bx).toFixed(2)},${(y + a * ay + b * by).toFixed(2)}`;
  return `M${p(1, 0)} C${p(1, k)} ${p(k, 1)} ${p(0, 1)} C${p(-k, 1)} ${p(-1, k)} ${p(-1, 0)} C${p(-1, -k)} ${p(-k, -1)} ${p(0, -1)} C${p(k, -1)} ${p(1, -k)} ${p(1, 0)} Z`;
};

/* Pile de billets : dessus en perspective, tranches en dessous */
const U = [94, -2]; // demi-longueur du billet
const V = [33, -27]; // demi-largeur du billet, en fuyante
const EPAISSEUR = 15;
const COUCHES = 5;
const coin = (u: number, v: number, z = 0) =>
  `${(u * U[0] + v * V[0]).toFixed(1)},${(-34 + u * U[1] + v * V[1] + z).toFixed(1)}`;
const cadre = (r: number, s: number) =>
  `M${coin(-r, -s)} L${coin(-r, s)} L${coin(r, s)} L${coin(r, -s)} Z`;
const pile: Trace[] = [
  {
    d: `M${coin(-1, -1)} L${coin(-1, 1)} L${coin(1, 1)} L${coin(1, 1, EPAISSEUR * COUCHES)} L${coin(1, -1, EPAISSEUR * COUCHES)} L${coin(-1, -1, EPAISSEUR * COUCHES)} Z`,
  },
  ...Array.from({ length: COUCHES - 1 }, (_, i) => ({
    d: `M${coin(-1, -1, EPAISSEUR * (i + 1))} L${coin(1, -1, EPAISSEUR * (i + 1))} L${coin(1, 1, EPAISSEUR * (i + 1))}`,
    epaisseur: 3.2,
    opacite: 0.85,
  })),
  { d: cadre(1, 1) },
  { d: cadre(0.82, 0.74), epaisseur: 3, opacite: 0.7 },
  {
    d: ellipse(0, -34, U[0] * 0.27, U[1] * 0.27, V[0] * 0.46, V[1] * 0.46),
    epaisseur: 4,
  },
  {
    d: ellipse(
      U[0] * 0.56,
      -34 + U[1] * 0.56,
      U[0] * 0.04,
      U[1] * 0.04,
      V[0] * 0.07,
      V[1] * 0.07,
    ),
    plein: true,
  },
  {
    d: ellipse(
      -U[0] * 0.56,
      -34 - U[1] * 0.56,
      U[0] * 0.04,
      U[1] * 0.04,
      V[0] * 0.07,
      V[1] * 0.07,
    ),
    plein: true,
  },
];

export const OBJETS = {
  billet: [
    {
      d: "M-82,-54 L82,-54 A14,14 0 0 1 96,-40 L96,40 A14,14 0 0 1 82,54 L-82,54 A14,14 0 0 1 -96,40 L-96,-40 A14,14 0 0 1 -82,-54 Z",
    },
    {
      d: "M-58,-34 L58,-34 A20,20 0 0 0 78,-14 L78,14 A20,20 0 0 0 58,34 L-58,34 A20,20 0 0 0 -78,14 L-78,-14 A20,20 0 0 0 -58,-34 Z",
      epaisseur: 3.2,
      opacite: 0.75,
    },
    { d: cercle(0, 0, 20) },
    { d: cercle(-49, 0, 4), plein: true },
    { d: cercle(49, 0, 4), plein: true },
  ],
  couronne: [
    { d: "M-74,34 L-92,-40 L-44,0 L0,-62 L44,0 L92,-40 L74,34 Z" },
    {
      d: "M-68,34 L68,34 A8,8 0 0 1 76,42 L76,54 A8,8 0 0 1 68,62 L-68,62 A8,8 0 0 1 -76,54 L-76,42 A8,8 0 0 1 -68,34 Z",
    },
    { d: cercle(-92, -52, 10) },
    { d: cercle(0, -75, 11) },
    { d: cercle(92, -52, 10) },
    { d: "M0,40.5 L9,48 L0,55.5 L-9,48 Z", epaisseur: 3 },
    { d: cercle(-40, 48, 3.6), plein: true },
    { d: cercle(40, 48, 3.6), plein: true },
  ],
  etoile: [
    {
      d: "M0,-84 L24.7,-34 L79.9,-26 L40,13 L49.4,68 L0,42 L-49.4,68 L-40,13 L-79.9,-26 L-24.7,-34 Z",
    },
  ],
  proches: [
    { d: cercle(-64, -28, 19) },
    { d: "M-100,58 L-100,32 A36,36 0 0 1 -28,32 L-28,58 Z" },
    { d: cercle(64, -28, 19) },
    { d: "M28,58 L28,32 A36,36 0 0 1 100,32 L100,58 Z" },
    { d: cercle(0, -46, 25) },
    { d: "M-47,66 L-47,30 A47,47 0 0 1 47,30 L47,66 Z" },
  ],
  pile,
  parole: [
    {
      d: "M-46,-62 L46,-62 A32,32 0 0 1 78,-30 L78,8 A32,32 0 0 1 46,40 L-6,40 L-42,68 L-38,40 L-46,40 A32,32 0 0 1 -78,8 L-78,-30 A32,32 0 0 1 -46,-62 Z",
    },
    { d: "M-42,-23 L42,-23" },
    { d: "M-42,1 L14,1" },
  ],
  don: [
    { d: "M-88,10 L-64,10 L-64,64 L-88,64 Z" },
    {
      d: "M-64,20 C-48,6 -30,4 -14,8 L20,15 C37,18 35,38 19,37 L62,16 C78,9 90,27 76,38 L38,62 C28,68 18,70 6,68 L-64,56 Z",
    },
    { d: "M19,37 L-10,34" },
    { d: cercle(12, -40, 26) },
    { d: "M12,-51 L12,-29" },
  ],
  coeur: [
    {
      d: "M0,68 C-30,44 -80,12 -80,-24 C-80,-48 -62,-64 -40,-64 C-22,-64 -8,-54 0,-38 C8,-54 22,-64 40,-64 C62,-64 80,-48 80,-24 C80,12 30,44 0,68 Z",
    },
  ],
  repas: [
    { d: cercle(-66, -38, 18) },
    { d: "M-96,58 L-96,18 A30,30 0 0 1 -40,4 L-40,58 Z" },
    { d: cercle(66, -38, 18) },
    { d: "M96,58 L96,18 A30,30 0 0 0 40,4 L40,58 Z" },
    { d: "M-42,16 L42,16 C40,36 24,48 0,48 C-24,48 -40,36 -42,16 Z" },
    { d: "M-104,58 L104,58" },
    { d: "M-12,0 C-20,-10 -4,-18 -12,-30" },
    { d: "M12,0 C4,-10 20,-18 12,-30" },
  ],
} satisfies Record<string, Trace[]>;

export type NomObjet = keyof typeof OBJETS;

const Traces: React.FC<{
  traces: Trace[];
  couleur: string;
  interieur: string;
  echelle: number;
}> = ({ traces, couleur, interieur, echelle }) => (
  <g strokeLinejoin="round" strokeLinecap="round">
    {traces.map((tr, i) => (
      <path
        key={i}
        d={tr.d}
        // Un tracé ouvert n'a pas d'intérieur
        fill={
          tr.plein ? couleur : tr.d.trim().endsWith("Z") ? interieur : "none"
        }
        stroke={tr.plein ? "none" : couleur}
        strokeOpacity={tr.opacite ?? 1}
        // Le contour reste à 5 px à l'écran, quelle que soit la taille de l'objet
        strokeWidth={(tr.epaisseur ?? 5) / echelle}
      />
    ))}
  </g>
);

export const Objet: React.FC<{
  nom: NomObjet;
  x?: number;
  y?: number;
  echelle?: number;
  rotation?: number;
  couleur?: string;
  opacite?: number;
  halo?: number;
  /** false : ne dessine que le halo */
  contour?: boolean;
}> = ({
  nom,
  x = 0,
  y = 0,
  echelle = 1,
  rotation = 0,
  couleur = COULEURS.blanc,
  opacite = 1,
  halo = 0.4,
  contour = true,
}) => {
  if (opacite <= 0) return null;
  const traces: Trace[] = OBJETS[nom];
  return (
    <g
      transform={`translate(${x} ${y}) rotate(${rotation}) scale(${echelle})`}
      opacity={opacite}
    >
      {halo > 0.01 ? (
        <g opacity={halo} filter="url(#flou-14)">
          <Traces
            traces={traces.filter((tr) => !tr.epaisseur && !tr.plein)}
            couleur={couleur}
            interieur="none"
            echelle={echelle * 0.7}
          />
        </g>
      ) : null}
      {contour ? (
        <Traces
          traces={traces}
          couleur={couleur}
          interieur={COULEURS.fond}
          echelle={echelle}
        />
      ) : null}
    </g>
  );
};
