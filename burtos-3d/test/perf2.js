const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  for (const q of ['msaa=4', 'msaa=2']) {
    const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
    const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
    pg.on('pageerror', e => console.log('ERR', e.message));
    await pg.goto(`${url}/index.html?format=h&chrono=1&${q}`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
    console.log(q);
    for (const t of [2.5, 9.6, 14.0, 20.5, 27.0]) {
      let T = Date.now(); await pg.evaluate(t => renderAt(t), t); const r = Date.now() - T; const ch = await pg.evaluate('window.CHRONO');
      T = Date.now(); await pg.screenshot({ path: `rendus/images-test/p-${t}.jpg`, type: 'jpeg', quality: 94 }); const sc = Date.now() - T;
      console.log(`  t ${t} : rendu ${r} ms [scène, halo, final] = ${JSON.stringify(ch)} ; capture ${sc} ms`);
    }
    await b.close();
  }
  srv.close();
})();
