/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);

// Images intermédiaires sans perte, couleurs HD standard
Config.setVideoImageFormat("png");
Config.setColorSpace("bt709");

// La vidéo est presque toute noire : l'encodeur garde plus de détails dans les
// zones sombres, sinon les dégradés se découpent en bandes
Config.overrideFfmpegCommand(({ args }) => {
  const codec = args.indexOf("libx264");
  if (codec === -1) return args;
  return [
    ...args.slice(0, codec + 1),
    "-aq-mode",
    "3",
    ...args.slice(codec + 1),
  ];
});
