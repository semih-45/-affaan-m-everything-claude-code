import { noise3D } from "@remotion/noise";
import { getLength, getPointAtLength } from "@remotion/paths";
import { useMemo } from "react";
import { random } from "remotion";
import { POUSSIERE } from "../config";
import { LISSE, prog, useTemps } from "../lib/anim";
import { NomObjet, Objet, OBJETS, Trace } from "./Objets";

/**
 * L'objet s'efface de gauche à droite ; les particules partent exactement des
 * points de son contour, au moment où l'effacement les atteint, puis le vent
 * les emporte et elles s'éteignent.
 */

type Grain = {
  x: number;
  y: number;
  retard: number;
  vie: number;
  rayon: number;
  vitesse: number;
  acceleration: number;
  montee: number;
  eclat: number;
};

const semer = (nom: NomObjet, nombre: number): Grain[] => {
  const traces: Trace[] = OBJETS[nom];
  const longueurs = traces.map((tr) => getLength(tr.d));
  const total = longueurs.reduce((a, b) => a + b, 0);
  const grains: Grain[] = [];
  for (let i = 0; i < nombre; i++) {
    // Réparti le long de tous les contours, avec un peu de hasard
    let cible = ((i + random(`${nom}-pos-${i}`)) / nombre) * total;
    let k = 0;
    while (k < traces.length - 1 && cible > longueurs[k]) {
      cible -= longueurs[k];
      k++;
    }
    const p = getPointAtLength(traces[k].d, Math.min(cible, longueurs[k]));
    if (!p) continue;
    const a = (g: string) => random(`${nom}-${g}-${i}`);
    grains.push({
      x: p.x + (a("dx") - 0.5) * 5,
      y: p.y + (a("dy") - 0.5) * 5,
      retard: a("retard") * 0.09,
      vie: POUSSIERE.vie[0] + a("vie") * (POUSSIERE.vie[1] - POUSSIERE.vie[0]),
      // Les grains fins partent loin et vite, les gros traînent derrière
      rayon: 1.2 + Math.pow(a("rayon"), 2.2) * 3.4,
      vitesse: 24 + (1 - a("rayon")) * 170 + a("vitesse") * 110,
      acceleration: 60 + a("acceleration") * 330,
      montee: 6 + Math.pow(a("montee"), 1.3) * 118,
      eclat: 0.62 + a("eclat") * 0.38,
    });
  }
  return grains;
};

export const ObjetEnPoussiere: React.FC<{
  nom: NomObjet;
  x: number;
  y: number;
  /** Début de l'effacement (s) */
  debut: number;
  /** Demi-largeur de l'objet, pour régler la course de l'effacement */
  demiLargeur: number;
}> = ({ nom, x, y, debut, demiLargeur }) => {
  const t = useTemps();
  const grains = useMemo(() => semer(nom, POUSSIERE.particules), [nom]);
  const trous = useMemo(
    () =>
      Array.from({ length: 340 }, (_, i) => ({
        x: (random(`trou-x-${i}`) - 0.5) * 2 * (demiLargeur + 12),
        y: (random(`trou-y-${i}`) - 0.5) * 230,
        r: 3 + random(`trou-r-${i}`) * 8,
        avance: random(`trou-a-${i}`) * 74,
      })),
    [demiLargeur],
  );

  const bord = 46; // zone où l'objet s'effrite avant de disparaître
  const depart = -demiLargeur - bord - 12;
  const arrivee = demiLargeur + bord + 12;
  const p = prog(t, debut, POUSSIERE.duree);
  const front = depart + (arrivee - depart) * p;
  const id = `effacement-${nom}`;

  return (
    <g transform={`translate(${x} ${y})`}>
      {p <= 0 ? <Objet nom={nom} halo={0.34} /> : null}
      {p > 0 && p < 1 ? (
        <>
          <defs>
            <linearGradient
              id={`${id}-bord`}
              gradientUnits="userSpaceOnUse"
              x1={front - bord * 0.5}
              y1={0}
              x2={front + bord * 0.5}
              y2={0}
            >
              <stop offset="0" stopColor="#000" />
              <stop offset="1" stopColor="#FFF" />
            </linearGradient>
            <mask
              id={`${id}-halo`}
              maskUnits="userSpaceOnUse"
              x={-260}
              y={-220}
              width={520}
              height={440}
            >
              <rect
                x={-260}
                y={-220}
                width={520}
                height={440}
                fill={`url(#${id}-bord)`}
              />
            </mask>
            <mask
              id={id}
              maskUnits="userSpaceOnUse"
              x={-260}
              y={-220}
              width={520}
              height={440}
            >
              <rect
                x={-260}
                y={-220}
                width={520}
                height={440}
                fill={`url(#${id}-bord)`}
              />
              {/* Le bord s'effrite grain par grain */}
              {trous.map((tr, i) => {
                const mord = (front + tr.avance - tr.x) / 40;
                if (mord <= 0 || tr.x < front - bord) return null;
                return (
                  <circle
                    key={i}
                    cx={tr.x}
                    cy={tr.y}
                    r={tr.r * Math.min(1, mord)}
                    fill="#000"
                  />
                );
              })}
            </mask>
          </defs>
          <g mask={`url(#${id}-halo)`}>
            <Objet nom={nom} halo={0.34} contour={false} />
          </g>
          <g mask={`url(#${id})`}>
            <Objet nom={nom} halo={0} />
          </g>
        </>
      ) : null}

      <g fill="#FFF">
        {grains.map((g, i) => {
          const quand =
            debut +
            ((g.x + bord * 0.2 - depart) / (arrivee - depart)) *
              POUSSIERE.duree +
            g.retard;
          const age = t - quand;
          if (age < 0 || age > g.vie) return null;
          const vie = age / g.vie;
          // Le vent accélère ; le grain tremble de plus en plus
          const pousse = g.vitesse * age + g.acceleration * age * age * 0.5;
          const leve = g.montee * age + 8 * age * age;
          const remous = 78 * age;
          const nx = noise3D(
            "remous-x",
            g.x * 0.012,
            g.y * 0.012,
            t * 0.9 + i * 0.013,
          );
          const ny = noise3D(
            "remous-y",
            g.x * 0.012,
            g.y * 0.012,
            t * 0.9 + i * 0.013,
          );
          const apparait = Math.min(1, age / 0.07);
          const eteint = 1 - prog(vie, 0.35, 0.65, LISSE);
          return (
            <circle
              key={i}
              cx={g.x + pousse + nx * remous}
              cy={g.y - leve + ny * remous}
              r={g.rayon * (1 - vie * 0.45)}
              opacity={apparait * eteint * g.eclat}
            />
          );
        })}
      </g>
    </g>
  );
};
