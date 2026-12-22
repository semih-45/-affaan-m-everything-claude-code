import { useId } from "react";
import { COULEURS as C } from "../config";

/**
 * Le personnage : tête ronde, corps arrondi, sans visage.
 * Origine au sol, entre les pieds ; 440 px de haut à l'échelle 1.
 */

const BUSTE =
  "M0,-342 C45,-342 77,-321 77,-271 C77,-236 75,-201 72,-172 C69,-150 49,-151 49.5,-174 L47.8,-118 L-47.8,-118 L-49.5,-174 C-49,-151 -69,-150 -72,-172 C-75,-201 -77,-236 -77,-271 C-77,-321 -45,-342 0,-342 Z";
const JAMBE_DROITE =
  "M2.6,-150 L48.8,-150 L45,-26 C44.4,-8 37,0 27,0 L18,0 C8.5,0 3.4,-7 3.4,-18 Z";
const JAMBE_GAUCHE =
  "M-2.6,-150 L-48.8,-150 L-45,-26 C-44.4,-8 -37,0 -27,0 L-18,0 C-8.5,0 -3.4,-7 -3.4,-18 Z";
const TETE = { x: 0, y: -396, r: 42 };

type Props = {
  x: number;
  y: number;
  echelle?: number;
  /** Balancement du corps, en degrés, autour des pieds */
  rotation?: number;
  /** 0 = tête droite, 1 = tête baissée */
  recueillement?: number;
  /** Côté vers lequel la tête se penche */
  sens?: number;
  /** Marche : nombre de pas (0,5 · 1,5 · 2,5… = un pied vient de se poser) */
  pas?: number;
  /** Ampleur de la marche : 0 = immobile, 1 = allure normale */
  elan?: number;
  /** Respiration, entre -1 et 1 */
  souffle?: number;
  /** 0 = dans le noir, 1 = pleine lumière */
  lumiere?: number;
  halo?: number;
  /** Lumière dorée venue du dessus (0 à 1) */
  or?: number;
  opacite?: number;
};

export const Personnage: React.FC<Props> = ({
  x,
  y,
  echelle = 1,
  rotation = 0,
  recueillement = 0,
  sens = 1,
  pas = 0,
  elan = 0,
  souffle = 0,
  lumiere = 1,
  halo = 0.34,
  or = 0,
  opacite = 1,
}) => {
  const masque = useId();
  if (opacite <= 0) return null;

  // Les jambes s'ouvrent à chaque pas ; entre deux, l'une se lève et passe
  // devant pendant que le corps se penche sur l'autre
  const ouverture = Math.abs(Math.sin(pas * Math.PI)) * elan;
  const passage = Math.cos(pas * Math.PI) * elan;
  const jambe = (cote: 1 | -1) => (
    <path
      d={cote === 1 ? JAMBE_DROITE : JAMBE_GAUCHE}
      transform={`translate(0 ${-Math.max(0, passage * cote) * 10}) rotate(${-cote * ouverture * 9.5} ${cote * 25} -140)`}
    />
  );

  const tete = {
    x: TETE.x + sens * recueillement * 13,
    y: TETE.y + recueillement * 11 - souffle * 2.2,
  };
  const buste = `translate(0 -112) scale(${1 + souffle * 0.006} ${1 + souffle * 0.009}) translate(0 112)`;

  const forme = (
    <>
      {jambe(1)}
      {jambe(-1)}
      <path d={BUSTE} transform={buste} />
      <circle cx={tete.x} cy={tete.y} r={TETE.r} />
    </>
  );

  return (
    <g
      transform={`translate(${x} ${y}) scale(${echelle}) translate(0 ${ouverture * 2}) rotate(${rotation - passage * 3})`}
      opacity={opacite}
    >
      {halo * lumiere > 0.01 ? (
        <g fill="#FFF" opacity={halo * lumiere} filter="url(#halo)">
          {forme}
        </g>
      ) : null}
      {or > 0.01 ? (
        <g fill={C.or} opacity={or * 0.75} filter="url(#halo)">
          {forme}
        </g>
      ) : null}

      <g fill="url(#corps)">{forme}</g>
      {/* Volume : un seul calque pour tout le corps, sans raccord à la taille */}
      <g opacity={0.2}>
        <mask
          id={`corps-${masque}`}
          maskUnits="userSpaceOnUse"
          x={-140}
          y={-450}
          width={280}
          height={470}
        >
          <g fill="#FFF">{forme}</g>
        </mask>
        <rect
          x={-140}
          y={-450}
          width={280}
          height={470}
          fill="url(#corps-volume)"
          mask={`url(#corps-${masque})`}
        />
      </g>

      {/* Bras, à peine suggérés */}
      <path
        d="M-49,-178 C-50,-208 -50,-236 -48,-262 M49,-178 C50,-208 50,-236 48,-262"
        transform={buste}
        fill="none"
        stroke={C.fond}
        strokeOpacity={0.42}
        strokeWidth={4}
        strokeLinecap="round"
      />

      {/* Reflet doré : la lumière vient du dessus */}
      {or > 0.01 ? (
        <g fill={C.or} opacity={or * 0.34}>
          {forme}
        </g>
      ) : null}

      {/* Extinction : le personnage plonge dans le noir */}
      {lumiere < 0.999 ? (
        <g fill={C.fond} opacity={1 - lumiere}>
          {forme}
        </g>
      ) : null}
    </g>
  );
};

const COUCHE =
  "M-142,-54 C-142,-88 -112,-107 -70,-107 C-8,-107 62,-94 150,-83 C186,-79 208,-79 220,-70 C231,-62 234,-50 234,-38 L234,-26 C234,-9 224,0 207,0 L-96,0 C-126,0 -142,-20 -142,-54 Z";

/**
 * Le même personnage, allongé, vu de côté.
 * Origine au centre du fond de la tombe, tête à gauche (sous la pierre).
 */
export const PersonnageCouche: React.FC<{
  x: number;
  y: number;
  halo?: number;
  or?: number;
}> = ({ x, y, halo = 0.3, or = 0 }) => {
  const forme = (
    <>
      <circle cx={-197} cy={-48} r={44} />
      <path d={COUCHE} />
    </>
  );
  return (
    <g transform={`translate(${x} ${y})`}>
      {halo > 0.01 ? (
        <g fill="#FFF" opacity={halo} filter="url(#halo)">
          {forme}
        </g>
      ) : null}
      {or > 0.01 ? (
        <g fill={C.or} opacity={or * 0.8} filter="url(#halo)">
          {forme}
        </g>
      ) : null}
      <g fill="url(#corps-couche)">{forme}</g>
      <g fill="url(#couche-volume)">{forme}</g>
      <path
        d="M-78,-62 C-36,-71 14,-67 56,-52"
        fill="none"
        stroke={C.fond}
        strokeOpacity={0.4}
        strokeWidth={4}
        strokeLinecap="round"
      />
      {or > 0.01 ? (
        <g fill={C.or} opacity={or * 0.4}>
          {forme}
        </g>
      ) : null}
    </g>
  );
};
