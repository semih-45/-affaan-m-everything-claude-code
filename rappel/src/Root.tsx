import { Composition } from "remotion";
import { VIDEO } from "./config";
import { Rappel } from "./Rappel";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Rappel"
      component={Rappel}
      width={VIDEO.largeur}
      height={VIDEO.hauteur}
      fps={VIDEO.ips}
      durationInFrames={VIDEO.duree * VIDEO.ips}
    />
  );
};
