const { chromium } = require('playwright'); const path = require('path'); const serveur = require('../outils/serveur.js');
(async () => {
  const { srv, url } = await serveur(path.join(__dirname, '..'));
  const b = await chromium.launch({ args: ['--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: .5 });
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto(`${url}/index.html?format=h&msaa=0`); await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
  for (const t of [7.6, 7.87]) {
    await pg.evaluate(t => renderAt(t), t);
    await pg.screenshot({ path: `rendus/images-test/c-${t}.png` });
    const res = await pg.evaluate(t => {
      const gl = document.getElementById('gl').getContext('webgl2');
      const mesure = () => { renderAt(t); const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); let n = 0; for (let i = 0; i < px.length; i += 4) if (px[i] > 245 && px[i + 1] > 235 && px[i + 2] > 200) n++; return n; };
      const sc = window.SCENES[1].scene, base = mesure(), out = [];
      sc.children.forEach((o, i) => { o.userData.cache = true; const n = mesure(); o.userData.cache = false; out.push([i, o.type, o.material ? o.material.type : '', o.geometry ? o.geometry.type : '', n]); });
      return { base, out: out.filter(r => r[4] < base * .6) };
    }, t);
    console.log('t', t, 'pixels blancs :', res.base); res.out.forEach(r => console.log('   sans', JSON.stringify(r)));
  }
  await b.close(); srv.close();
})();
