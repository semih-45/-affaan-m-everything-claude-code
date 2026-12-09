const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  for (const args of [[], ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'], ['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader-webgl']]) {
    const b = await chromium.launch({ args });
    const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
    pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('console', m.text().slice(0, 200)); });
    await pg.goto(url + '/test/webgl.html');
    try { await pg.waitForFunction('window.READY===true', null, { timeout: 30000 }); } catch (e) { console.log(JSON.stringify(args), 'PAS PRÊT'); await b.close(); continue; }
    console.log(JSON.stringify(args), JSON.stringify(await pg.evaluate('window.INFO')));
    const t0 = Date.now(); for (let i = 0; i < 5; i++) { await pg.evaluate(t => renderAt(t), i * 0.1); }
    const t1 = Date.now(); await pg.screenshot({ path: '/tmp/claude-0/-home-user--affaan-m-everything-claude-code/9dad8776-47b8-5646-a087-deb4af3caac2/scratchpad/webgl.jpg', type: 'jpeg', quality: 90 }); const t2 = Date.now();
    console.log('  rendu 4K x5 :', (t1 - t0) / 5, 'ms/image ; capture :', t2 - t1, 'ms');
    await b.close();
  }
  srv.close();
})();
