const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  for (const msaa of [4, 0]) {
    const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
    const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
    pg.on('pageerror', e => console.log('ERR', e.message));
    let T = Date.now(); await pg.goto(`${url}/index.html?format=h&msaa=${msaa}`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 }); console.log('msaa', msaa, 'chargement', Date.now() - T, 'ms');
    for (const t of [2.5, 9.6, 10.8, 14.0, 20.5, 27.0]) { T = Date.now(); await pg.evaluate(t => renderAt(t), t); await pg.screenshot({ path: `rendus/images-test/m${msaa}-${t}.jpg`, type: 'jpeg', quality: 94 }); console.log('  t', t, Date.now() - T, 'ms'); }
    const m = await pg.evaluate(() => performance.memory ? performance.memory.usedJSHeapSize / 1e6 : 0); console.log('  tas JS', m.toFixed(0), 'Mo');
    await b.close();
  }
  srv.close();
})();
