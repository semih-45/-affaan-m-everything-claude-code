const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('console', m.text().slice(0, 300)); });
  await pg.goto(`${url}/index.html?format=h&msaa=4&diag=1`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
  for (const t of [7.6, 7.87]) {
    await pg.evaluate(t => renderAt(t), t);
    const r = await pg.evaluate(() => { const gl = document.getElementById('gl').getContext('webgl2'); const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
      let nan = 0, inf = 0, fort = 0; for (let i = 0; i < px.length; i += 4) { if (px[i] === 255 && px[i + 1] === 0 && px[i + 2] === 255) nan++; else if (px[i] === 0 && px[i + 1] === 255 && px[i + 2] === 255) inf++; else if (px[i] === 0 && px[i + 1] === 255 && px[i + 2] === 0) fort++; } return { nan, inf, fort }; });
    console.log('t', t, JSON.stringify(r));
    await pg.screenshot({ path: `rendus/images-test/diag-${t}.jpg`, type: 'jpeg', quality: 85 });
  }
  await b.close(); srv.close();
})();
