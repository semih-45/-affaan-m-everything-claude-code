const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto(`${url}/index.html?format=h&chrono=1&msaa=4`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
  for (const [t, idx] of [[9.6, 1], [27, 4], [2.5, 0]]) {
    await pg.evaluate(t => renderAt(t), t);
    const base = await pg.evaluate(t => { renderAt(t); return window.CHRONO[0]; }, t);
    const res = await pg.evaluate(([t, idx]) => {
      const sc = window.SCENES[idx].scene, out = [];
      sc.children.forEach((o, i) => {
        o.userData.cache = true; const v = o.visible; renderAt(t); const ms = window.CHRONO[0]; o.userData.cache = false;
        out.push([i, o.type, o.material ? (o.material.type + (o.material.blending === 2 ? '+add' : '')) : '', o.geometry ? (o.geometry.type + ':' + (o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count)) : '', ms]);
      });
      return out;
    }, [t, idx]);
    console.log(`t=${t} scène de base ${base} ms`);
    res.filter(r => base - r[4] > 150).sort((a, b) => a[4] - b[4]).forEach(r => console.log('   sans', JSON.stringify(r.slice(0, 4)), '->', r[4], 'ms (gain', base - r[4], ')'));
  }
  await b.close(); srv.close();
})();
