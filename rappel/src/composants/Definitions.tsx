import { COULEURS as C } from "../config";

/** Dégradés, halos et flous partagés par toutes les scènes. */
export const Definitions: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      {/* Corps des personnages : blanc vers gris clair */}
      <linearGradient
        id="corps"
        gradientUnits="userSpaceOnUse"
        x1={-52}
        y1={-440}
        x2={44}
        y2={0}
      >
        <stop offset="0" stopColor={C.corpsHaut} />
        <stop offset=".48" stopColor={C.corpsMilieu} />
        <stop offset="1" stopColor={C.corpsBas} />
      </linearGradient>
      <linearGradient
        id="corps-volume"
        gradientUnits="userSpaceOnUse"
        x1={-78}
        y1={0}
        x2={78}
        y2={0}
      >
        <stop offset="0" stopColor="#000" stopOpacity={0.2} />
        <stop offset=".28" stopColor="#000" stopOpacity={0} />
        <stop offset=".55" stopColor="#000" stopOpacity={0.1} />
        <stop offset="1" stopColor="#000" stopOpacity={1} />
      </linearGradient>
      <linearGradient
        id="corps-couche"
        gradientUnits="userSpaceOnUse"
        x1={-240}
        y1={-90}
        x2={236}
        y2={10}
      >
        <stop offset="0" stopColor={C.corpsHaut} />
        <stop offset=".5" stopColor={C.corpsMilieu} />
        <stop offset="1" stopColor={C.corpsBas} />
      </linearGradient>
      <linearGradient id="couche-volume" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#000" stopOpacity={0} />
        <stop offset=".5" stopColor="#000" stopOpacity={0.02} />
        <stop offset="1" stopColor="#000" stopOpacity={0.24} />
      </linearGradient>

      {/* Terre en coupe */}
      <linearGradient
        id="terre"
        gradientUnits="userSpaceOnUse"
        x1={0}
        y1={-10}
        x2={0}
        y2={1250}
      >
        <stop offset="0" stopColor={C.terreHaut} />
        <stop offset=".3" stopColor={C.terreMilieu} />
        <stop offset="1" stopColor={C.terreBas} />
      </linearGradient>
      {/* Le bas du tertre se fond dans le sol, sans ligne de raccord */}
      <linearGradient
        id="tertre"
        gradientUnits="userSpaceOnUse"
        x1={0}
        y1={-90}
        x2={0}
        y2={26}
      >
        <stop offset="0" stopColor={C.tertreHaut} />
        <stop offset=".72" stopColor={C.tertreBas} />
        <stop offset="1" stopColor={C.tertreBas} stopOpacity={0} />
      </linearGradient>
      <linearGradient id="fosse" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#3A3A3A" stopOpacity={0} />
        <stop offset=".2" stopColor="#3A3A3A" stopOpacity={0.5} />
        <stop offset="1" stopColor="#2C2C2C" stopOpacity={0.28} />
      </linearGradient>
      <linearGradient id="lisere-tertre" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#FFF" stopOpacity={0} />
        <stop offset=".22" stopColor="#FFF" stopOpacity={0.35} />
        <stop offset=".5" stopColor="#FFF" stopOpacity={0.7} />
        <stop offset=".78" stopColor="#FFF" stopOpacity={0.35} />
        <stop offset="1" stopColor="#FFF" stopOpacity={0} />
      </linearGradient>
      <linearGradient id="fond-tombe" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#000" />
        <stop offset="1" stopColor="#0C0C0C" />
      </linearGradient>
      <linearGradient id="pierre" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#1C1C1C" />
        <stop offset="1" stopColor="#050505" />
      </linearGradient>

      {/* Lueurs rondes */}
      <radialGradient id="lueur-blanche">
        <stop offset="0" stopColor="#FFF" stopOpacity={0.5} />
        <stop offset=".45" stopColor="#FFF" stopOpacity={0.16} />
        <stop offset="1" stopColor="#FFF" stopOpacity={0} />
      </radialGradient>
      <radialGradient id="lueur-or">
        <stop offset="0" stopColor={C.or} stopOpacity={0.85} />
        <stop offset=".4" stopColor={C.or} stopOpacity={0.32} />
        <stop offset="1" stopColor={C.or} stopOpacity={0} />
      </radialGradient>

      {/* Halos et flous */}
      <filter id="halo" x="-60%" y="-40%" width="220%" height="180%">
        <feGaussianBlur stdDeviation="15" />
      </filter>
      <filter id="flou-6" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur stdDeviation="6" />
      </filter>
      <filter id="flou-14" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur stdDeviation="14" />
      </filter>
      <filter id="flou-34" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="34" />
      </filter>
      <filter id="flou-52" x="-80%" y="-40%" width="260%" height="180%">
        <feGaussianBlur stdDeviation="52" />
      </filter>
    </defs>
  </svg>
);
