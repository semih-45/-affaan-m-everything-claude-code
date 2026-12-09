const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto(`${url}/index.html?format=h&msaa=4`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
  const t = 7.87;
  for (const cache of [[], [1], [2], [3], ['bloom']]) {
    await pg.evaluate(([t, cache]) => {
      const sc = window.SCENES[1].scene; sc.children.forEach((o, i) => o.userData.cache = cache.includes(i));
      window.__sansHalo = cache.includes('bloom'); renderAt(t);
    }, [t, cache]);
    await pg.screenshot({ path: `rendus/images-test/c4k-${cache.join('_') || 'base'}.jpg`, type: 'jpeg', quality: 85, clip: { x: 960, y: 300, width: 960, height: 540 } });
    console.log('ok', cache);
  }
  await b.close(); srv.close();
})();
